import io
import uuid
from decimal import Decimal
from fastapi import APIRouter, Depends, Header, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, get_current_user, require_permission
from app.core.exceptions import forbidden, not_found, unauthorized
from app.core.security import utcnow, verify_khqr_webhook_signature
from app.models.adm import IntegrationConfig
from app.models.catalog import Course
from app.models.commerce import BankTransferProof, Coupon, KhqrTransaction, Order, Refund
from app.models.iam import User
from app.services.payment_service import (
    approve_bank_proof, confirm_order_payment_atomic, create_and_process_refund,
    create_checkout_order, get_active_exchange_rate, process_refund,
    reject_bank_proof, round_khr_100, submit_bank_proof, validate_coupon_code, r2,
)

router = APIRouter(tags=["Orders & Bakong KHQR"])


class CheckoutIn(BaseModel):
    course_id: uuid.UUID
    payment_method: str = "khqr"
    coupon_code: str | None = None
    currency: str = "USD"
    tax_code: str | None = None


class CouponValidateIn(BaseModel):
    code: str
    course_id: uuid.UUID


class CouponIn(BaseModel):
    code: str = Field(min_length=2, max_length=40)
    discount_type: str = "percent"
    discount_value: Decimal
    max_uses: int | None = None
    is_active: bool = True


class CouponPatchIn(BaseModel):
    is_active: bool | None = None
    max_uses: int | None = None


class BankProofIn(BaseModel):
    order_id: uuid.UUID
    bank_name: str
    transfer_ref: str
    transfer_amount: Decimal
    transfer_currency: str = "USD"
    proof_attachment_id: uuid.UUID | None = None


class ReasonIn(BaseModel):
    reason: str


class RefundIn(BaseModel):
    order_id: uuid.UUID
    amount_usd: Decimal
    reason: str
    revoke_enrollment: bool = True


async def _is_khqr_sandbox(db: AsyncSession) -> bool:
    res = await db.execute(select(IntegrationConfig.mode).where(IntegrationConfig.provider_type == "khqr", IntegrationConfig.is_active.is_(True)))
    mode = res.scalar_one_or_none() or settings.KHQR_MODE
    return mode.lower() == "sandbox"


@router.post("/orders/checkout", status_code=201)
async def checkout(body: CheckoutIn, request: Request, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    order, khqr_tx, enr = await create_checkout_order(
        db=db,
        user_id=principal.user_id,
        course_id=body.course_id,
        payment_method=body.payment_method,
        coupon_code=body.coupon_code,
        currency=body.currency,
        tax_code_override=body.tax_code,
        ip_address=request.client.host if request.client else None,
    )
    return {
        "order_id": str(order.id),
        "doc_no": order.doc_no,
        "status": order.status,
        "payment_method": order.payment_method,
        "currency_code": order.currency_code,
        "subtotal_usd": f"{Decimal(order.subtotal_usd):.4f}",
        "discount_usd": f"{Decimal(order.discount_usd):.4f}",
        "tax_usd": f"{Decimal(order.tax_usd):.4f}",
        "amount_usd": f"{Decimal(order.amount_usd):.4f}",
        "exchange_rate": f"{Decimal(order.exchange_rate):.8f}",
        "amount_khr": str(int(order.amount_khr)),
        "rounding_diff_khr": str(int(order.rounding_diff_khr)),
        "khqr_ref": order.khqr_ref,
        "qr_payload": khqr_tx.qr_payload if khqr_tx else None,
        "expires_at": order.expires_at.isoformat() if order.expires_at else None,
        "unlocked": enr is not None,
        "enrollment_id": str(enr.id) if enr else None,
        "sandbox_mode": await _is_khqr_sandbox(db),
    }


@router.get("/orders")
async def list_orders(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    stmt = select(Order).order_by(Order.created_at.desc()).limit(200)
    if not (principal.is_super_admin or principal.has_perm("ORD", "A") or principal.has_perm("ORD", "E") or principal.portal_role == "admin"):
        stmt = stmt.where(Order.user_id == principal.user_id)
    orders = (await db.execute(stmt)).scalars().all()
    courses = {c.id: c.title_en for c in (await db.execute(select(Course))).scalars().all()}
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    return [
        {
            "id": str(o.id), "doc_no": o.doc_no, "doc_date": str(o.doc_date), "status": o.status,
            "payment_method": o.payment_method, "currency_code": o.currency_code,
            "user_id": str(o.user_id), "student_name": users.get(o.user_id, "—"),
            "course_id": str(o.course_id), "course_title": courses.get(o.course_id, "—"),
            "subtotal_usd": f"{Decimal(o.subtotal_usd):.2f}", "discount_usd": f"{Decimal(o.discount_usd):.2f}",
            "tax_usd": f"{Decimal(o.tax_usd):.2f}", "amount_usd": f"{Decimal(o.amount_usd):.2f}",
            "amount_khr": str(int(o.amount_khr)), "rounding_diff_khr": str(int(o.rounding_diff_khr)),
            "khqr_ref": o.khqr_ref, "paid_at": o.paid_at.isoformat() if o.paid_at else None,
        }
        for o in orders
    ]


@router.get("/orders/{order_id}/pdf")
async def download_order_receipt_pdf(order_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    o = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not o:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    if o.user_id != principal.user_id and principal.portal_role not in ("admin", "instructor") and not principal.is_super_admin:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    course = (await db.execute(select(Course).where(Course.id == o.course_id))).scalar_one_or_none()
    student = (await db.execute(select(User).where(User.id == o.user_id))).scalar_one_or_none()

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(0, h - 100, w, 100, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(48, h - 46, "ICT BMC Digital Academy")
    c.setFont("Helvetica", 12)
    c.drawString(48, h - 68, "Official Payment Receipt (USD / KHR)")
    c.drawRightString(w - 48, h - 46, f"{o.doc_no or str(o.id)[:8]}")
    c.drawRightString(w - 48, h - 68, f"Status: {o.status.upper()}")

    y = h - 140
    c.setFillColor(colors.HexColor("#1e293b"))
    rows = [
        ("Order Date", str(o.doc_date)),
        ("Student", f"{student.full_name if student else '-'} ({student.email if student else '-'})"),
        ("Course", course.title_en if course else "-"),
        ("Payment Method", o.payment_method.upper()),
        ("Reference", o.khqr_ref or "-"),
        ("Paid At", o.paid_at.isoformat()[:19].replace("T", " ") + " UTC" if o.paid_at else "-"),
    ]
    for label, val in rows:
        c.setFont("Helvetica-Bold", 10.5)
        c.drawString(48, y, f"{label}:")
        c.setFont("Helvetica", 10.5)
        c.drawString(170, y, str(val)[:85])
        y -= 20

    y -= 16
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.line(48, y, w - 48, y)
    y -= 26
    totals = [
        ("Subtotal (USD)", f"${Decimal(o.subtotal_usd):.2f}"),
        ("Discount (USD)", f"-${Decimal(o.discount_usd):.2f}"),
        ("Tax (USD)", f"${Decimal(o.tax_usd):.2f}"),
        ("Total (USD)", f"${Decimal(o.amount_usd):.2f}"),
        ("Exchange Rate", f"1 USD = {int(o.exchange_rate):,} KHR"),
        ("Total (KHR)", f"{int(o.amount_khr):,} KHR"),
    ]
    for label, val in totals:
        is_bold = label.startswith("Total")
        c.setFont("Helvetica-Bold" if is_bold else "Helvetica", 12 if is_bold else 10.5)
        c.drawString(48, y, label)
        c.drawRightString(w - 48, y, val)
        y -= 22

    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont("Helvetica", 9)
    c.drawString(48, 44, "Thank you for learning with ICT BMC Digital Academy. This receipt is computer-generated.")
    c.showPage()
    c.save()
    fname = f"{o.doc_no or 'receipt'}.pdf"
    return Response(content=buf.getvalue(), media_type="application/pdf", headers={"Content-Disposition": f'attachment; filename="{fname}"'})


@router.get("/payments/khqr/{order_id}/payload")
async def get_khqr_payload(order_id: uuid.UUID, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    o = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not o:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    if o.user_id != principal.user_id and principal.portal_role != "admin":
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    tx = (await db.execute(select(KhqrTransaction).where(KhqrTransaction.order_id == o.id))).scalar_one_or_none()
    return {
        "order_id": str(o.id), "doc_no": o.doc_no, "status": o.status, "khqr_ref": o.khqr_ref,
        "qr_payload": tx.qr_payload if tx else None, "amount_usd": f"{o.amount_usd:.2f}",
        "amount_khr": str(int(o.amount_khr)), "currency": o.currency_code,
        "sandbox_mode": await _is_khqr_sandbox(db),
    }


@router.post("/payments/khqr/webhook")
async def khqr_webhook(
    request: Request,
    x_khqr_signature: str | None = Header(None),
    db: AsyncSession = Depends(get_db),
):
    raw = await request.body()
    if not verify_khqr_webhook_signature(raw, x_khqr_signature):
        raise unauthorized("INVALID_KHQR_SIGNATURE", "Invalid Bakong KHQR webhook signature")
    payload = await request.json()
    return await confirm_order_payment_atomic(
        db=db,
        khqr_ref=payload.get("khqr_ref"),
        reported_amount=Decimal(str(payload["amount"])) if payload.get("amount") is not None else None,
        reported_currency=payload.get("currency"),
        bakong_hash=payload.get("bakong_hash"),
        raw_payload=payload,
        source="khqr",
        ip_address=request.client.host if request.client else None,
    )


@router.post("/payments/khqr/{order_id}/sandbox-confirm")
async def khqr_sandbox_confirm(order_id: uuid.UUID, request: Request, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    if not await _is_khqr_sandbox(db):
        raise forbidden("SANDBOX_DISABLED", "KHQR sandbox confirmation is disabled in production mode")
    o = (await db.execute(select(Order).where(Order.id == order_id))).scalar_one_or_none()
    if not o:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    if o.user_id != principal.user_id and not principal.has_perm("ORD", "P") and principal.portal_role != "admin":
        raise forbidden("PERMISSION_DENIED", "Cannot confirm another student's order")
    return await confirm_order_payment_atomic(
        db=db, order_id=order_id, source="khqr", actor_id=principal.user_id,
        ip_address=request.client.host if request.client else None,
    )


# ---------------- Coupons ----------------
@router.get("/coupons")
async def list_coupons(principal: Principal = Depends(require_permission("ORD", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Coupon).order_by(Coupon.created_at.desc()))).scalars().all()
    return [
        {"id": str(c.id), "code": c.code, "discount_type": c.discount_type, "discount_value": f"{c.discount_value:.2f}", "max_uses": c.max_uses, "used_count": c.used_count, "is_active": c.is_active, "valid_until": c.valid_until.isoformat()}
        for c in rows
    ]


@router.post("/coupons", status_code=201)
async def create_coupon(body: CouponIn, principal: Principal = Depends(require_permission("ORD", "C")), db: AsyncSession = Depends(get_db)):
    from datetime import timedelta
    c = Coupon(
        code=body.code.strip().upper(),
        discount_type=body.discount_type if body.discount_type in ("percent", "fixed_usd") else "percent",
        discount_value=body.discount_value,
        max_uses=body.max_uses,
        valid_from=utcnow() - timedelta(days=1),
        valid_until=utcnow() + timedelta(days=365),
        is_active=body.is_active,
        created_by=principal.user_id,
    )
    db.add(c)
    await db.commit()
    await db.refresh(c)
    return {"id": str(c.id), "code": c.code}


@router.patch("/coupons/{coupon_id}")
async def update_coupon(coupon_id: uuid.UUID, body: CouponPatchIn, principal: Principal = Depends(require_permission("ORD", "U")), db: AsyncSession = Depends(get_db)):
    c = (await db.execute(select(Coupon).where(Coupon.id == coupon_id))).scalar_one_or_none()
    if not c:
        raise not_found("NOT_FOUND", "Coupon not found")
    if body.is_active is not None:
        c.is_active = body.is_active
    if body.max_uses is not None:
        c.max_uses = body.max_uses
    await db.commit()
    return {"id": str(c.id), "code": c.code, "is_active": c.is_active, "max_uses": c.max_uses}


@router.post("/coupons/validate")
async def validate_coupon(body: CouponValidateIn, db: AsyncSession = Depends(get_db)):
    coupon = await validate_coupon_code(db, body.code, body.course_id)
    course = (await db.execute(select(Course).where(Course.id == body.course_id))).scalar_one()
    rate = await get_active_exchange_rate(db)
    sub = r2(Decimal(course.price_usd))
    disc = r2(sub * Decimal(coupon.discount_value) / Decimal("100")) if coupon.discount_type == "percent" else min(sub, r2(Decimal(coupon.discount_value)))
    net = sub - disc
    khr, diff = round_khr_100(net * rate)
    return {
        "valid": True, "code": coupon.code, "discount_type": coupon.discount_type,
        "discount_value": f"{coupon.discount_value:.2f}", "subtotal_usd": f"{sub:.2f}",
        "discount_usd": f"{disc:.2f}", "amount_usd": f"{net:.2f}", "amount_khr": str(int(khr)),
        "rounding_diff_khr": str(int(diff)),
    }


# ---------------- Manual Bank Transfer Proofs ----------------
@router.get("/payments/bank-proofs")
async def list_bank_proofs(principal: Principal = Depends(require_permission("ORD", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(BankTransferProof).order_by(BankTransferProof.created_at.desc()).limit(200))).scalars().all()
    users = {u.id: u.full_name for u in (await db.execute(select(User))).scalars().all()}
    return [
        {
            "id": str(p.id), "doc_no": p.doc_no, "status": p.status, "order_id": str(p.order_id),
            "student_name": users.get(p.user_id, "—"), "bank_name": p.bank_name,
            "transfer_ref": p.transfer_ref, "transfer_amount": f"{p.transfer_amount:.2f}",
            "transfer_currency": p.transfer_currency, "reject_reason": p.reject_reason,
            "created_at": p.created_at.isoformat(),
        }
        for p in rows
    ]


@router.post("/payments/bank-proofs", status_code=201)
async def create_bank_proof(body: BankProofIn, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    p = await submit_bank_proof(db, principal.user_id, body.order_id, body.bank_name, body.transfer_ref, body.transfer_amount, body.transfer_currency, body.proof_attachment_id)
    return {"id": str(p.id), "doc_no": p.doc_no, "status": p.status}


@router.post("/payments/bank-proofs/{proof_id}/approve")
async def approve_proof(proof_id: uuid.UUID, principal: Principal = Depends(require_permission("ORD", "A")), db: AsyncSession = Depends(get_db)):
    return await approve_bank_proof(db, proof_id, principal.user_id)


@router.post("/payments/bank-proofs/{proof_id}/reject")
async def reject_proof(proof_id: uuid.UUID, body: ReasonIn, principal: Principal = Depends(require_permission("ORD", "J")), db: AsyncSession = Depends(get_db)):
    p = await reject_bank_proof(db, proof_id, principal.user_id, body.reason)
    return {"id": str(p.id), "status": p.status, "reject_reason": p.reject_reason}


# ---------------- Refunds ----------------
@router.get("/payments/refunds")
async def list_refunds(principal: Principal = Depends(require_permission("ORD", "V")), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(Refund).order_by(Refund.created_at.desc()).limit(200))).scalars().all()
    return [
        {"id": str(r.id), "doc_no": r.doc_no, "order_id": str(r.order_id), "status": r.status, "amount_usd": f"{r.amount_usd:.2f}", "amount_khr": str(int(r.amount_khr)), "reason": r.reason, "revoke_enrollment": r.revoke_enrollment}
        for r in rows
    ]


@router.post("/payments/refunds", status_code=201)
async def create_refund(body: RefundIn, principal: Principal = Depends(require_permission("ORD", "X")), db: AsyncSession = Depends(get_db)):
    r = await create_and_process_refund(db, body.order_id, body.amount_usd, body.reason, body.revoke_enrollment, principal.user_id, auto_process=False)
    return {"id": str(r.id), "doc_no": r.doc_no, "status": r.status, "amount_usd": f"{r.amount_usd:.2f}"}


@router.post("/payments/refunds/{refund_id}/process")
async def run_process_refund(refund_id: uuid.UUID, principal: Principal = Depends(require_permission("ORD", "X")), db: AsyncSession = Depends(get_db)):
    r = await process_refund(db, refund_id, principal.user_id)
    return {"id": str(r.id), "status": r.status}
