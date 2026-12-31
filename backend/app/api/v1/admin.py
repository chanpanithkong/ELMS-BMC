import calendar
import os
import uuid
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_user, require_permission, require_staff
from app.core.exceptions import conflict, forbidden, not_found, unprocessable
from app.core.rbac import ACTION_LABELS, MODULES
from app.core.security import hash_password, today_local, utcnow
from app.models import (
    AcademySetting, Announcement, ArqJob, Attachment, AuditLog, BankTransferProof,
    Category, Certificate, CohortGroup, CohortMember, Course, Enrollment, ExchangeRate,
    InstructorPayout, InstructorPayoutItem, InstructorProfile, IntegrationConfig,
    NumberingSequence, Order, Permission, Refund, Role, RolePermission, SupportTicket,
    SupportTicketMessage, TaxCode, User, UserRole, VideoTranscodeJob,
)
from app.models.comms_rpt import Notification
from app.services.audit_service import next_document_number, verify_audit_chain, write_audit_log
from app.services.payment_service import get_active_exchange_rate, r2, round_khr_100
from app.services.report_service import (
    REPORT_CATALOG, build_accounting_journal, build_pdf_bytes, build_xlsx_bytes, run_report,
)
from app.services.storage_service import build_object_key, generate_presigned_url, put_object_bytes, validate_upload

router = APIRouter(tags=["Admin, Dashboard, Reports & Settings"])


# ---------------- Executive Dashboard ----------------
@router.get("/dashboard/summary")
async def dashboard_summary(
    period: str = Query("MTD"),
    principal: Principal = Depends(require_permission("DSH", "V")),
    db: AsyncSession = Depends(get_db),
):
    today = today_local()
    p = period.upper()
    if p == "TODAY":
        start_d = today
    elif p == "7D":
        start_d = today - timedelta(days=6)
    elif p == "YTD":
        start_d = date(today.year, 1, 1)
    else:
        start_d = date(today.year, today.month, 1)

    rate = await get_active_exchange_rate(db)
    total_students = (await db.execute(select(func.count(User.id)).where(User.role == "student"))).scalar_one()
    enrs = (await db.execute(select(Enrollment))).scalars().all()
    active_enrollments = sum(1 for e in enrs if e.status in ("active", "completed"))
    completed_enrollments = sum(1 for e in enrs if e.status == "completed")
    completion_rate = round((completed_enrollments / active_enrollments * 100.0), 1) if active_enrollments else 0.0
    certs_issued = (await db.execute(select(func.count(Certificate.id)).where(Certificate.status == "issued"))).scalar_one()
    pending_proofs = (await db.execute(select(func.count(BankTransferProof.id)).where(BankTransferProof.status == "pending"))).scalar_one()

    all_orders = (await db.execute(select(Order).order_by(Order.doc_date.asc()))).scalars().all()
    period_paid = [o for o in all_orders if o.status == "paid" and o.doc_date >= start_d]
    rev_usd = sum(Decimal(o.amount_usd) for o in period_paid)
    rev_khr = sum(Decimal(o.amount_khr) for o in period_paid)

    # Trend series for Recharts AreaChart
    trend_map: dict[str, dict] = {}
    for o in all_orders:
        if o.status != "paid":
            continue
        key = str(o.doc_date)[:7] if p == "YTD" else str(o.doc_date)
        bucket = trend_map.setdefault(key, {"label": key, "usd": 0.0, "khr": 0.0, "orders": 0})
        bucket["usd"] = round(bucket["usd"] + float(o.amount_usd), 2)
        bucket["khr"] = round(bucket["khr"] + float(o.amount_khr), 0)
        bucket["orders"] += 1
    trend = list(trend_map.values())[-12:]

    # Mix Donut for Recharts PieChart
    method_mix: dict[str, float] = {}
    for o in all_orders:
        if o.status == "paid":
            method_mix[o.payment_method] = round(method_mix.get(o.payment_method, 0.0) + float(o.amount_usd), 2)
    donut = [{"name": k.upper(), "value": v} for k, v in method_mix.items()] or [{"name": "KHQR", "value": 1}]

    courses = (await db.execute(select(Course).order_by(Course.enrolled_count.desc()).limit(5))).scalars().all()
    recent_orders = sorted(all_orders, key=lambda x: x.created_at, reverse=True)[:8]
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    failed_jobs = (await db.execute(select(func.count(ArqJob.id)).where(ArqJob.status == "failed"))).scalar_one()

    return {
        "period": p,
        "exchange_rate_khr": str(int(rate)),
        "kpis": {
            "total_students": total_students,
            "active_enrollments": active_enrollments,
            "revenue_usd": f"{rev_usd:.2f}",
            "revenue_khr": str(int(rev_khr)),
            "completion_rate_pct": f"{completion_rate:.1f}",
            "certificates_issued": certs_issued,
            "pending_bank_proofs": pending_proofs,
            "failed_jobs": failed_jobs,
        },
        "trend": trend,
        "payment_mix": donut,
        "top_courses": [
            {"id": str(c.id), "title_en": c.title_en, "title_kh": c.title_kh, "enrolled_count": c.enrolled_count, "price_usd": f"{c.price_usd:.2f}", "avg_rating": f"{c.avg_rating:.2f}"}
            for c in courses
        ],
        "recent_orders": [
            {"id": str(o.id), "doc_no": o.doc_no, "student_name": users.get(o.user_id, "—"), "payment_method": o.payment_method, "amount_usd": f"{o.amount_usd:.2f}", "amount_khr": str(int(o.amount_khr)), "status": o.status}
            for o in recent_orders
        ],
    }


# ---------------- Reports & Balanced Journal ----------------
@router.get("/reports/catalogue")
async def get_report_catalogue(principal: Principal = Depends(require_permission("RPT", "V"))):
    return [{"code": c, "title": t, "domain": d} for c, t, d in REPORT_CATALOG]


@router.get("/reports/run/{code}")
async def execute_report(
    code: str,
    fmt: str = Query("json"),
    date_from: date | None = None,
    date_to: date | None = None,
    principal: Principal = Depends(require_permission("RPT", "V")),
    db: AsyncSession = Depends(get_db),
):
    data = await run_report(db, code, date_from, date_to)
    if fmt == "xlsx":
        return Response(
            content=build_xlsx_bytes(data),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{code}.xlsx"'},
        )
    if fmt == "pdf":
        return Response(
            content=build_pdf_bytes(data),
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{code}.pdf"'},
        )
    return data


@router.get("/reports/journal")
async def get_journal(principal: Principal = Depends(require_permission("RPT", "V")), db: AsyncSession = Depends(get_db)):
    return await build_accounting_journal(db)


# ---------------- Instructors & Payouts ----------------
class PayoutCalcIn(BaseModel):
    period_ym: str = Field(pattern=r"^\d{4}-\d{2}$")


class PayoutPayIn(BaseModel):
    payment_ref: str = Field(min_length=2, max_length=100)


class AnnouncementIn(BaseModel):
    course_id: uuid.UUID | None = None
    title_en: str = Field(min_length=2, max_length=200)
    title_kh: str | None = None
    body_en: str = Field(min_length=2)
    body_kh: str | None = None
    send_telegram: bool = False


class TicketIn(BaseModel):
    subject: str = Field(min_length=3, max_length=200)
    category: str = "general"
    priority: str = "normal"
    body: str = Field(min_length=2)


class TicketReplyIn(BaseModel):
    body: str = Field(min_length=1)
    is_internal_note: bool = False


class TicketStatusIn(BaseModel):
    status: str


class CohortIn(BaseModel):
    course_id: uuid.UUID
    name: str = Field(min_length=2, max_length=120)
    start_date: date | None = None
    end_date: date | None = None


class UserCreateIn(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = None
    password: str = Field(min_length=8, max_length=128)
    role: str = "student"
    rbac_role_code: str | None = None


class UserPatchIn(BaseModel):
    full_name: str | None = None
    role: str | None = None
    is_active: bool | None = None


@router.get("/instructors")
async def list_instructors(principal: Principal = Depends(require_permission("INS", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(User, InstructorProfile).outerjoin(InstructorProfile, InstructorProfile.user_id == User.id).where(User.role == "instructor"))).all()
    return [
        {"id": str(u.id), "full_name": u.full_name, "email": u.email, "headline_en": p.headline_en if p else None, "headline_kh": p.headline_kh if p else None, "revenue_share_pct": f"{p.revenue_share_pct:.2f}" if p else "30.00"}
        for u, p in rows
    ]


@router.get("/instructors/payouts")
async def list_instructor_payouts(principal: Principal = Depends(require_permission("INS", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(InstructorPayout).order_by(InstructorPayout.doc_date.desc(), InstructorPayout.created_at.desc()).limit(100))).scalars().all()
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    return [
        {
            "id": str(p.id), "doc_no": p.doc_no, "doc_date": str(p.doc_date), "status": p.status,
            "instructor_id": str(p.instructor_id), "instructor_name": users.get(p.instructor_id, "—"),
            "period_start": str(p.period_start), "period_end": str(p.period_end),
            "gross_sales_usd": f"{Decimal(p.gross_sales_usd):.2f}",
            "share_pct": f"{Decimal(p.share_pct):.2f}",
            "payout_amount_usd": f"{Decimal(p.payout_amount_usd):.2f}",
            "payout_amount_khr": str(int(p.payout_amount_khr)),
            "payment_ref": p.payment_ref,
            "paid_at": p.paid_at.isoformat() if p.paid_at else None,
        }
        for p in rows
    ]


@router.post("/instructors/payouts/calculate", status_code=201)
async def calculate_instructor_payouts(body: PayoutCalcIn, principal: Principal = Depends(require_permission("INS", "C")), db: AsyncSession = Depends(get_db)):
    year, month = int(body.period_ym[:4]), int(body.period_ym[5:7])
    last_day = calendar.monthrange(year, month)[1]
    p_start = date(year, month, 1)
    p_end = date(year, month, last_day)
    rate = await get_active_exchange_rate(db)

    instructors = (await db.execute(select(User, InstructorProfile).outerjoin(InstructorProfile, InstructorProfile.user_id == User.id).where(User.role == "instructor"))).all()
    created: list[dict] = []
    for u, prof in instructors:
        share_pct = Decimal(prof.revenue_share_pct) if prof else Decimal("30.00")
        c_ids = [r[0] for r in (await db.execute(select(Course.id).where(Course.instructor_id == u.id))).all()]
        if not c_ids:
            continue
        orders = (
            await db.execute(
                select(Order).where(
                    Order.course_id.in_(c_ids),
                    Order.status == "paid",
                    Order.doc_date >= p_start,
                    Order.doc_date <= p_end,
                )
            )
        ).scalars().all()
        gross = r2(sum((Decimal(o.amount_usd) for o in orders), Decimal("0.00")))
        payout_usd = r2(gross * share_pct / Decimal("100"))
        payout_khr, _ = round_khr_100(payout_usd * rate)

        existing = (
            await db.execute(
                select(InstructorPayout).where(
                    InstructorPayout.instructor_id == u.id,
                    InstructorPayout.period_start == p_start,
                    InstructorPayout.period_end == p_end,
                )
            )
        ).scalar_one_or_none()
        if existing:
            if existing.status == "draft":
                existing.gross_sales_usd = gross
                existing.share_pct = share_pct
                existing.payout_amount_usd = payout_usd
                existing.payout_amount_khr = payout_khr
            p = existing
        else:
            doc_no = await next_document_number(db, "PAY")
            p = InstructorPayout(
                doc_no=doc_no,
                doc_date=today_local(),
                status="draft",
                instructor_id=u.id,
                period_start=p_start,
                period_end=p_end,
                gross_sales_usd=gross,
                share_pct=share_pct,
                payout_amount_usd=payout_usd,
                payout_amount_khr=payout_khr,
                created_by=principal.user_id,
            )
            db.add(p)
            await db.flush()
            for idx, o in enumerate(orders, start=1):
                net_o = r2(Decimal(o.amount_usd))
                db.add(InstructorPayoutItem(parent_id=p.id, line_no=idx, order_id=o.id, course_id=o.course_id, net_amount_usd=net_o, share_usd=r2(net_o * share_pct / Decimal("100"))))
        created.append({"id": str(p.id), "doc_no": p.doc_no, "instructor_name": u.full_name, "gross_sales_usd": f"{gross:.2f}", "payout_amount_usd": f"{payout_usd:.2f}", "status": p.status})

    await write_audit_log(db, "payout.calculated", user_id=principal.user_id, entity_type="instructor_payouts", after_json={"period": body.period_ym, "count": len(created)})
    await db.commit()
    return {"period": body.period_ym, "payouts": created}


@router.post("/instructors/payouts/{payout_id}/approve")
async def approve_instructor_payout(payout_id: uuid.UUID, principal: Principal = Depends(require_permission("INS", "A")), db: AsyncSession = Depends(get_db)):
    p = (await db.execute(select(InstructorPayout).where(InstructorPayout.id == payout_id))).scalar_one_or_none()
    if not p:
        raise not_found("NOT_FOUND", "Payout not found")
    p.status = "approved"
    await write_audit_log(db, "payout.approved", user_id=principal.user_id, entity_type="instructor_payouts", entity_id=p.id)
    await db.commit()
    return {"id": str(p.id), "status": p.status}


@router.post("/instructors/payouts/{payout_id}/pay")
async def pay_instructor_payout(payout_id: uuid.UUID, body: PayoutPayIn, principal: Principal = Depends(require_permission("INS", "P")), db: AsyncSession = Depends(get_db)):
    p = (await db.execute(select(InstructorPayout).where(InstructorPayout.id == payout_id))).scalar_one_or_none()
    if not p:
        raise not_found("NOT_FOUND", "Payout not found")
    if p.status not in ("approved", "draft"):
        raise conflict("INVALID_STATE", "Only draft or approved payouts may be marked paid")
    p.status = "paid"
    p.payment_ref = body.payment_ref.strip()
    p.paid_at = utcnow()
    await write_audit_log(db, "payout.paid", user_id=principal.user_id, entity_type="instructor_payouts", entity_id=p.id, after_json={"payment_ref": p.payment_ref})
    await db.commit()
    return {"id": str(p.id), "status": p.status, "payment_ref": p.payment_ref}


# ---------------- Announcements & Support Tickets ----------------
@router.get("/announcements")
async def list_announcements(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Announcement).order_by(Announcement.created_at.desc()).limit(50))).scalars().all()
    return [{"id": str(a.id), "doc_no": a.doc_no, "title_en": a.title_en, "title_kh": a.title_kh, "body_en": a.body_en, "body_kh": a.body_kh, "status": a.status, "created_at": a.created_at.isoformat()} for a in rows]


@router.post("/announcements", status_code=201)
async def create_announcement(body: AnnouncementIn, principal: Principal = Depends(require_permission("ENG", "C")), db: AsyncSession = Depends(get_db)):
    ann = Announcement(
        doc_no=f"ANN-{uuid.uuid4().hex[:6].upper()}",
        status="published",
        course_id=body.course_id,
        title_en=body.title_en.strip(),
        title_kh=body.title_kh.strip() if body.title_kh else None,
        body_en=body.body_en.strip(),
        body_kh=body.body_kh.strip() if body.body_kh else None,
        publish_at=utcnow(),
        send_telegram=body.send_telegram,
        created_by=principal.user_id,
    )
    db.add(ann)
    await db.commit()
    await db.refresh(ann)
    return {"id": str(ann.id), "doc_no": ann.doc_no, "status": ann.status}


@router.get("/support/tickets")
async def list_tickets(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(SupportTicket).order_by(SupportTicket.created_at.desc()).limit(100)
    if principal.portal_role == "student" and not principal.is_super_admin:
        stmt = stmt.where(SupportTicket.user_id == principal.user_id)
    rows = (await db.execute(stmt)).scalars().all()
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    return [
        {"id": str(t.id), "doc_no": t.doc_no, "subject": t.subject, "category": t.category, "priority": t.priority, "status": t.status, "student_name": users.get(t.user_id, "—"), "created_at": t.created_at.isoformat()}
        for t in rows
    ]


@router.post("/support/tickets", status_code=201)
async def create_ticket(body: TicketIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    cat = body.category if body.category in ("payment", "video", "quiz", "certificate", "account", "general") else "general"
    prio = body.priority if body.priority in ("low", "normal", "high", "urgent") else "normal"
    doc_no = await next_document_number(db, "TKT")
    tkt = SupportTicket(
        doc_no=doc_no, status="open", user_id=principal.user_id,
        category=cat, priority=prio, subject=body.subject.strip(),
        created_by=principal.user_id,
    )
    db.add(tkt)
    await db.flush()
    db.add(SupportTicketMessage(ticket_id=tkt.id, sender_id=principal.user_id, body=body.body.strip(), is_internal_note=False))
    await db.commit()
    await db.refresh(tkt)
    return {"id": str(tkt.id), "doc_no": tkt.doc_no, "status": tkt.status}


@router.get("/support/tickets/{ticket_id}")
async def get_ticket_detail(ticket_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    tkt = (await db.execute(select(SupportTicket).where(SupportTicket.id == ticket_id))).scalar_one_or_none()
    if not tkt:
        raise not_found("TICKET_NOT_FOUND", "Ticket not found")
    is_staff = principal.portal_role in ("admin", "instructor") or principal.is_super_admin
    if tkt.user_id != principal.user_id and not is_staff:
        raise not_found("TICKET_NOT_FOUND", "Ticket not found")

    stmt = (
        select(SupportTicketMessage, User.full_name, User.role)
        .join(User, User.id == SupportTicketMessage.sender_id)
        .where(SupportTicketMessage.ticket_id == tkt.id)
        .order_by(SupportTicketMessage.created_at.asc())
    )
    if not is_staff:
        stmt = stmt.where(SupportTicketMessage.is_internal_note.is_(False))
    msgs = (await db.execute(stmt)).all()
    student = (await db.execute(select(User).where(User.id == tkt.user_id))).scalar_one_or_none()
    return {
        "id": str(tkt.id), "doc_no": tkt.doc_no, "subject": tkt.subject,
        "category": tkt.category, "priority": tkt.priority, "status": tkt.status,
        "student_name": student.full_name if student else "—",
        "created_at": tkt.created_at.isoformat(),
        "messages": [
            {
                "id": str(m.id), "sender_name": sname, "sender_role": srole,
                "body": m.body, "is_internal_note": m.is_internal_note,
                "created_at": m.created_at.isoformat(),
            }
            for m, sname, srole in msgs
        ],
    }


@router.post("/support/tickets/{ticket_id}/reply", status_code=201)
async def reply_ticket(ticket_id: uuid.UUID, body: TicketReplyIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    tkt = (await db.execute(select(SupportTicket).where(SupportTicket.id == ticket_id))).scalar_one_or_none()
    if not tkt:
        raise not_found("TICKET_NOT_FOUND", "Ticket not found")
    is_staff = principal.portal_role in ("admin", "instructor") or principal.is_super_admin
    if tkt.user_id != principal.user_id and not is_staff:
        raise not_found("TICKET_NOT_FOUND", "Ticket not found")

    msg = SupportTicketMessage(
        ticket_id=tkt.id,
        sender_id=principal.user_id,
        body=body.body.strip(),
        is_internal_note=(body.is_internal_note if is_staff else False),
    )
    db.add(msg)
    if is_staff and not body.is_internal_note and tkt.status == "open":
        tkt.status = "in_progress"
    await db.commit()
    await db.refresh(msg)
    return {"id": str(msg.id), "is_internal_note": msg.is_internal_note, "status": tkt.status}


@router.post("/support/tickets/{ticket_id}/status")
async def update_ticket_status(ticket_id: uuid.UUID, body: TicketStatusIn, principal: Principal = Depends(require_permission("ENG", "U")), db: AsyncSession = Depends(get_db)):
    tkt = (await db.execute(select(SupportTicket).where(SupportTicket.id == ticket_id))).scalar_one_or_none()
    if not tkt:
        raise not_found("TICKET_NOT_FOUND", "Ticket not found")
    if body.status not in ("open", "in_progress", "resolved", "closed"):
        raise unprocessable("INVALID_STATUS", "Invalid ticket status")
    tkt.status = body.status
    if body.status in ("resolved", "closed"):
        tkt.resolved_at = utcnow()
    await db.commit()
    return {"id": str(tkt.id), "status": tkt.status}


# ---------------- Cohorts ----------------
@router.get("/cohorts")
async def list_cohorts(principal: Principal = Depends(require_permission("ENR", "V")), db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(
            select(CohortGroup, Course.title_en)
            .join(Course, Course.id == CohortGroup.course_id)
            .order_by(CohortGroup.created_at.desc())
        )
    ).all()
    out = []
    for ch, ctitle in rows:
        cnt = (await db.execute(select(func.count(CohortMember.id)).where(CohortMember.cohort_id == ch.id))).scalar_one()
        out.append({
            "id": str(ch.id), "course_id": str(ch.course_id), "course_title": ctitle,
            "name": ch.name, "start_date": str(ch.start_date) if ch.start_date else None,
            "end_date": str(ch.end_date) if ch.end_date else None, "member_count": cnt,
        })
    return out


@router.post("/cohorts", status_code=201)
async def create_cohort(body: CohortIn, principal: Principal = Depends(require_permission("ENR", "C")), db: AsyncSession = Depends(get_db)):
    ch = CohortGroup(
        course_id=body.course_id, name=body.name.strip(),
        start_date=body.start_date, end_date=body.end_date,
        created_by=principal.user_id,
    )
    db.add(ch)
    await db.commit()
    await db.refresh(ch)
    return {"id": str(ch.id), "name": ch.name}


# ---------------- Global Search (Admin Ctrl+K) ----------------
@router.get("/search")
async def global_search(q: str = Query(""), principal: Principal = Depends(require_staff), db: AsyncSession = Depends(get_db)):
    term = f"%{q.strip()}%"
    if not q.strip():
        return {"courses": [], "users": [], "orders": []}
    courses = (
        await db.execute(
            select(Course).where(or_(Course.title_en.ilike(term), Course.title_kh.ilike(term), Course.slug.ilike(term))).limit(5)
        )
    ).scalars().all()
    users = (
        await db.execute(
            select(User).where(or_(User.full_name.ilike(term), User.email.ilike(term))).limit(5)
        )
    ).scalars().all()
    orders = (
        await db.execute(
            select(Order).where(or_(Order.doc_no.ilike(term), Order.khqr_ref.ilike(term))).limit(5)
        )
    ).scalars().all()
    return {
        "courses": [{"id": str(c.id), "title": c.title_en, "status": c.status, "href": f"/courses/{c.id}"} for c in courses],
        "users": [{"id": str(u.id), "name": u.full_name, "email": u.email, "role": u.role, "href": "/settings"} for u in users],
        "orders": [{"id": str(o.id), "doc_no": o.doc_no, "amount_usd": f"{Decimal(o.amount_usd):.2f}", "status": o.status, "href": "/orders"} for o in orders],
    }


# ---------------- IAM, Users & 3-View RBAC Matrix ----------------
@router.get("/users")
async def list_users(principal: Principal = Depends(require_permission("IAM", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(User).order_by(User.created_at.desc()).limit(200))).scalars().all()
    roles_by_user: dict[uuid.UUID, list[str]] = {}
    for uid, rcode in (await db.execute(select(UserRole.user_id, Role.code).join(Role, Role.id == UserRole.role_id))).all():
        roles_by_user.setdefault(uid, []).append(rcode)
    return [
        {
            "id": str(u.id), "full_name": u.full_name, "email": u.email, "phone": u.phone,
            "role": u.role, "rbac_roles": roles_by_user.get(u.id, []),
            "preferred_locale": u.preferred_locale, "streak_days": u.streak_days,
            "is_active": u.is_active, "mfa_enabled": u.mfa_enabled,
            "locked": bool(u.locked_until),
        }
        for u in rows
    ]


@router.post("/users", status_code=201)
async def create_user_admin(body: UserCreateIn, principal: Principal = Depends(require_permission("IAM", "C")), db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    dup = (await db.execute(select(User).where(User.email == email))).scalar_one_or_none()
    if dup:
        raise conflict("DUPLICATE_EMAIL", "Email already exists")
    portal = body.role if body.role in ("admin", "instructor", "student") else "student"
    u = User(
        full_name=body.full_name.strip(),
        email=email,
        phone=body.phone,
        hashed_password=hash_password(body.password),
        role=portal,
        is_active=True,
    )
    db.add(u)
    await db.flush()
    rcode = body.rbac_role_code or {"admin": "AD", "instructor": "IN", "student": "ST"}.get(portal, "ST")
    role_obj = (await db.execute(select(Role).where(Role.code == rcode))).scalar_one_or_none()
    if role_obj:
        scope = "all" if portal == "admin" else ("assigned" if portal == "instructor" else "own")
        db.add(UserRole(user_id=u.id, role_id=role_obj.id, record_scope=scope))
    if portal == "instructor":
        db.add(InstructorProfile(user_id=u.id, revenue_share_pct=Decimal("30.00")))
    await write_audit_log(db, "user.created", user_id=principal.user_id, entity_type="users", entity_id=u.id, after_json={"email": email, "role": portal})
    await db.commit()
    return {"id": str(u.id), "email": u.email, "role": u.role}


@router.patch("/users/{user_id}")
async def update_user_admin(user_id: uuid.UUID, body: UserPatchIn, principal: Principal = Depends(require_permission("IAM", "U")), db: AsyncSession = Depends(get_db)):
    u = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not u:
        raise not_found("USER_NOT_FOUND", "User not found")
    if body.full_name is not None:
        u.full_name = body.full_name.strip()
    if body.role is not None and body.role in ("admin", "instructor", "student"):
        u.role = body.role
    if body.is_active is not None:
        u.is_active = body.is_active
    await write_audit_log(db, "user.updated", user_id=principal.user_id, entity_type="users", entity_id=u.id, after_json={"is_active": u.is_active, "role": u.role})
    await db.commit()
    return {"id": str(u.id), "full_name": u.full_name, "role": u.role, "is_active": u.is_active}


@router.post("/users/{user_id}/unlock")
async def unlock_user_admin(user_id: uuid.UUID, principal: Principal = Depends(require_permission("IAM", "U")), db: AsyncSession = Depends(get_db)):
    u = (await db.execute(select(User).where(User.id == user_id))).scalar_one_or_none()
    if not u:
        raise not_found("USER_NOT_FOUND", "User not found")
    u.locked_until = None
    u.failed_login_count = 0
    await write_audit_log(db, "user.unlocked", user_id=principal.user_id, entity_type="users", entity_id=u.id)
    await db.commit()
    return {"id": str(u.id), "locked": False}


@router.get("/rbac/matrix")
async def get_rbac_matrix(principal: Principal = Depends(require_permission("IAM", "V")), db: AsyncSession = Depends(get_db)):
    roles = (await db.execute(select(Role).order_by(Role.code.asc()))).scalars().all()
    rp_rows = (
        await db.execute(
            select(Role.code, Permission.module_code, Permission.action)
            .join(RolePermission, RolePermission.role_id == Role.id)
            .join(Permission, Permission.id == RolePermission.permission_id)
        )
    ).all()
    matrix: dict[str, dict[str, str]] = {r.code: {} for r in roles}
    for rcode, mod, act in rp_rows:
        cur = matrix.setdefault(rcode, {}).get(mod, "")
        if act not in cur:
            matrix[rcode][mod] = "".join(sorted(cur + act))
    return {
        "modules": [{"code": c, "name": n} for c, n in MODULES],
        "actions": [{"code": k, "label": v} for k, v in ACTION_LABELS.items()],
        "roles": [{"id": str(r.id), "code": r.code, "name": r.name, "description": r.description, "is_system": r.is_system} for r in roles],
        "matrix": matrix,
    }


class MatrixUpdateIn(BaseModel):
    role_code: str
    module_code: str
    actions: str  # e.g. "VCU"


@router.put("/rbac/matrix")
async def update_rbac_cell(body: MatrixUpdateIn, principal: Principal = Depends(require_permission("IAM", "U")), db: AsyncSession = Depends(get_db)):
    role = (await db.execute(select(Role).where(Role.code == body.role_code))).scalar_one_or_none()
    if not role:
        raise not_found("ROLE_NOT_FOUND", "Role not found")
    mod_perms = (await db.execute(select(Permission).where(Permission.module_code == body.module_code))).scalars().all()
    mod_perm_ids = {p.id for p in mod_perms}
    existing = (await db.execute(select(RolePermission).where(RolePermission.role_id == role.id, RolePermission.permission_id.in_(mod_perm_ids)))).scalars().all()
    for e in existing:
        await db.delete(e)
    for p in mod_perms:
        if p.action in body.actions:
            db.add(RolePermission(role_id=role.id, permission_id=p.id))
    await write_audit_log(db, "rbac.updated", user_id=principal.user_id, entity_type="roles", entity_id=role.id, after_json={"module": body.module_code, "actions": body.actions})
    await db.commit()
    return {"status": "ok"}


# ---------------- Settings, FX, Integrations, Jobs & Audit ----------------
@router.get("/settings")
async def get_settings_data(principal: Principal = Depends(require_permission("ADM", "V")), db: AsyncSession = Depends(get_db)):
    s = (await db.execute(select(AcademySetting).limit(1))).scalar_one_or_none()
    fx = (await db.execute(select(ExchangeRate).order_by(ExchangeRate.effective_from.desc()).limit(10))).scalars().all()
    taxes = (await db.execute(select(TaxCode))).scalars().all()
    ints = (await db.execute(select(IntegrationConfig))).scalars().all()
    jobs = (await db.execute(select(ArqJob).order_by(ArqJob.created_at.desc()).limit(25))).scalars().all()
    return {
        "academy": {
            "academy_name_en": s.academy_name_en, "academy_name_kh": s.academy_name_kh,
            "default_exchange_rate": str(int(s.default_exchange_rate)), "time_zone": s.time_zone,
            "video_complete_threshold_pct": f"{s.video_complete_threshold_pct:.2f}",
            "signed_url_ttl_secs": s.signed_url_ttl_secs, "streak_reminder_hour_local": s.streak_reminder_hour_local,
            "support_email": s.support_email, "support_telegram": s.support_telegram,
        } if s else {},
        "exchange_rates": [{"id": str(r.id), "rate": str(int(r.rate)), "effective_from": str(r.effective_from), "source": r.source} for r in fx],
        "tax_codes": [{"id": str(t.id), "code": t.code, "name_en": t.name_en, "rate_pct": f"{t.rate_pct:.2f}", "is_active": t.is_active} for t in taxes],
        "integrations": [{"id": str(i.id), "provider_type": i.provider_type, "adapter_name": i.adapter_name, "mode": i.mode, "is_active": i.is_active} for i in ints],
        "arq_jobs": [{"id": str(j.id), "job_key": j.job_key, "job_type": j.job_type, "status": j.status, "attempts": j.attempts, "error_message": j.error_message} for j in jobs],
    }


class ExchangeRateIn(BaseModel):
    rate: Decimal
    effective_from: date | None = None


@router.post("/settings/exchange-rates", status_code=201)
async def add_exchange_rate(body: ExchangeRateIn, principal: Principal = Depends(require_permission("ADM", "C")), db: AsyncSession = Depends(get_db)):
    if body.rate <= 0:
        raise unprocessable("INVALID_RATE", "Exchange rate must be positive")
    eff = body.effective_from or today_local()
    er = (await db.execute(select(ExchangeRate).where(ExchangeRate.from_currency == "USD", ExchangeRate.to_currency == "KHR", ExchangeRate.effective_from == eff))).scalar_one_or_none()
    if er:
        er.rate = body.rate
    else:
        er = ExchangeRate(from_currency="USD", to_currency="KHR", rate=body.rate, effective_from=eff, source="manual")
        db.add(er)
    s = (await db.execute(select(AcademySetting).limit(1))).scalar_one_or_none()
    if s:
        s.default_exchange_rate = body.rate
    await write_audit_log(db, "exchange_rate.updated", user_id=principal.user_id, after_json={"rate": str(body.rate)})
    await db.commit()
    return {"status": "ok", "rate": str(int(body.rate))}


@router.get("/audit-logs")
async def list_audit_logs(principal: Principal = Depends(require_permission("IAM", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(AuditLog).order_by(AuditLog.created_at.desc()).limit(100))).scalars().all()
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    return [
        {"id": str(a.id), "event_type": a.event_type, "entity_type": a.entity_type, "actor": users.get(a.user_id, "System"), "row_hash": a.row_hash[:16], "after_json": a.after_json, "created_at": a.created_at.isoformat()}
        for a in rows
    ]


@router.post("/audit-logs/verify")
async def verify_audit_logs(principal: Principal = Depends(require_permission("IAM", "V")), db: AsyncSession = Depends(get_db)):
    return await verify_audit_chain(db)


@router.get("/notifications")
async def my_notifications(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Notification).where(Notification.user_id == principal.user_id).order_by(Notification.created_at.desc()).limit(30))).scalars().all()
    return [
        {"id": str(n.id), "type": n.type, "title_en": n.title_en, "title_kh": n.title_kh, "body_en": n.body_en, "link_url": n.link_url, "read_at": n.read_at.isoformat() if n.read_at else None, "created_at": n.created_at.isoformat()}
        for n in rows
    ]


@router.post("/notifications/read-all")
async def mark_all_notifications_read(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Notification).where(Notification.user_id == principal.user_id, Notification.read_at.is_(None)))).scalars().all()
    now = utcnow()
    for n in rows:
        n.read_at = now
    await db.commit()
    return {"marked_read": len(rows)}


@router.post("/attachments", status_code=201)
async def upload_attachment(
    file: UploadFile = File(...),
    owner_entity: str = Form("bank_transfer_proofs"),
    owner_id: str | None = Form(None),
    principal: Principal = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    data = await file.read()
    safe_name, mime = validate_upload(file.filename or "file.png", data)
    obj_key = build_object_key(owner_entity, safe_name)
    put_object_bytes(obj_key, data, content_type=mime)
    att = Attachment(
        owner_entity=owner_entity,
        owner_id=uuid.UUID(owner_id) if owner_id else principal.user_id,
        object_key=obj_key,
        file_name=safe_name,
        mime_type=mime,
        size_bytes=len(data),
        visibility="private",
        scan_status="clean",
        created_by=principal.user_id,
    )
    db.add(att)
    await db.commit()
    await db.refresh(att)
    return {"id": str(att.id), "file_name": att.file_name, "mime_type": att.mime_type, "presigned_url": generate_presigned_url(att.object_key, 900)}


@router.get("/system/health")
async def system_health(principal: Principal = Depends(require_permission("ADM", "V")), db: AsyncSession = Depends(get_db)):
    backup_dir = Path(settings.BACKUP_DIR)
    backups = sorted(backup_dir.glob("*.dump.gz"), key=lambda p: p.stat().st_mtime, reverse=True) if backup_dir.exists() else []
    latest_backup = backups[0].name if backups else None
    return {
        "status": "ok",
        "counts": {
            "users": (await db.execute(select(func.count(User.id)))).scalar_one(),
            "courses": (await db.execute(select(func.count(Course.id)))).scalar_one(),
            "enrollments": (await db.execute(select(func.count(Enrollment.id)))).scalar_one(),
            "orders": (await db.execute(select(func.count(Order.id)))).scalar_one(),
            "certificates": (await db.execute(select(func.count(Certificate.id)))).scalar_one(),
        },
        "integrations": {
            "VIDEO_ADAPTER": settings.VIDEO_ADAPTER,
            "KHQR_MODE": settings.KHQR_MODE,
            "PG_BACKUP": {"ok": bool(latest_backup), "latest": latest_backup, "count": len(backups)},
            "REDIS": "configured",
            "MINIO": settings.S3_ENDPOINT_URL,
        },
    }
