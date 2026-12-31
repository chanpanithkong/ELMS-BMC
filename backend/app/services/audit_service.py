import hashlib
import json
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import today_local
from app.models.adm import NumberingSequence
from app.models.iam import AuditLog


def _compute_audit_hash(
    prev_hash: str | None,
    event_type: str,
    entity_type: str | None,
    entity_id: str | None,
    after_json: dict | None,
) -> str:
    payload = json.dumps(
        {
            "prev": prev_hash or "",
            "event_type": event_type,
            "entity_type": entity_type or "",
            "entity_id": entity_id or "",
            "after": after_json or {},
        },
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


async def write_audit_log(
    db: AsyncSession,
    event_type: str,
    user_id: uuid.UUID | None = None,
    entity_type: str | None = None,
    entity_id: uuid.UUID | None = None,
    before_json: dict[str, Any] | None = None,
    after_json: dict[str, Any] | None = None,
    ip_address: str | None = None,
    request_id: str | None = None,
) -> AuditLog:
    res = await db.execute(select(AuditLog.row_hash).order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(1))
    prev_hash = res.scalar_one_or_none()
    eid_str = str(entity_id) if entity_id else None
    row_hash = _compute_audit_hash(prev_hash, event_type, entity_type, eid_str, after_json)

    entry = AuditLog(
        user_id=user_id,
        event_type=event_type,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=ip_address,
        request_id=request_id,
        before_json=before_json,
        after_json=after_json,
        prev_hash=prev_hash,
        row_hash=row_hash,
    )
    db.add(entry)
    await db.flush()
    return entry


async def verify_audit_chain(db: AsyncSession) -> dict[str, Any]:
    res = await db.execute(select(AuditLog).order_by(AuditLog.created_at.asc(), AuditLog.id.asc()))
    rows = res.scalars().all()
    prev_hash: str | None = None
    for idx, row in enumerate(rows):
        if row.prev_hash != prev_hash:
            return {"valid": False, "checked": idx + 1, "broken_id": str(row.id), "reason": "prev_hash_mismatch"}
        expected = _compute_audit_hash(
            row.prev_hash, row.event_type, row.entity_type, str(row.entity_id) if row.entity_id else None, row.after_json
        )
        if row.row_hash != expected:
            return {"valid": False, "checked": idx + 1, "broken_id": str(row.id), "reason": "row_hash_mismatch"}
        prev_hash = row.row_hash
    return {"valid": True, "checked": len(rows), "broken_id": None, "reason": None}


async def next_document_number(db: AsyncSession, doc_type: str, year: int | None = None) -> str:
    yr = str(year or today_local().year)
    default_patterns = {
        "ORD": "{DT}-{YYYY}-{SEQ:6}",
        "CRT": "ELMS-{YYYY}-{SEQ:6}",
        "RFD": "{DT}-{YYYY}-{SEQ:5}",
        "PAY": "{DT}-{YYYY}-{SEQ:5}",
        "TKT": "{DT}-{YYYY}-{SEQ:6}",
        "PRF": "{DT}-{YYYY}-{SEQ:5}",
        "TXN": "{DT}-{YYYY}-{SEQ:5}",
    }
    stmt = (
        select(NumberingSequence)
        .where(NumberingSequence.doc_type == doc_type, NumberingSequence.period_key == yr)
        .with_for_update()
    )
    res = await db.execute(stmt)
    seq = res.scalar_one_or_none()
    if not seq:
        seq = NumberingSequence(
            doc_type=doc_type,
            period_key=yr,
            pattern=default_patterns.get(doc_type, "{DT}-{YYYY}-{SEQ:6}"),
            next_value=1,
        )
        db.add(seq)
        await db.flush()

    val = seq.next_value
    seq.next_value = val + 1
    await db.flush()

    pat = seq.pattern.replace("{DT}", doc_type).replace("{YYYY}", yr)
    for width in (3, 4, 5, 6):
        token = f"{{SEQ:{width}}}"
        if token in pat:
            pat = pat.replace(token, str(val).zfill(width))
            break
    return pat
