import uuid
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.adapters.khqr_adapter import generate_bakong_khqr_payload
from app.core.config import settings
from app.core.exceptions import AppError, conflict, forbidden, not_found, unprocessable
from app.core.security import today_local, utcnow
from app.models.adm import AcademySetting, ExchangeRate, TaxCode
from app.models.catalog import Course
from app.models.commerce import (
    BankTransferProof, Coupon, CouponRedemption, KhqrTransaction, Order, OrderItem, Refund
)
from app.models.comms_rpt import Notification, NotificationDelivery
from app.models.iam import User
from app.models.learning import Enrollment, EnrollmentEvent
from app.services.audit_service import next_document_number, write_audit_log


def r2(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def r4(val: Decimal) -> Decimal:
    return val.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)


def round_khr_100(raw_khr: Decimal) -> tuple[Decimal, Decimal]:
    rounded = (raw_khr / Decimal("100")).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * Decimal("100")
    diff = rounded - raw_khr
    return r4(rounded), r4(diff)


async def get_active_exchange_rate(db: AsyncSession) -> Decimal:
    today = today_local()
    res = await db.execute(
        select(ExchangeRate.rate)
        .where(
            ExchangeRate.from_currency == "USD",
            ExchangeRate.to_currency == "KHR",
            ExchangeRate.effective_from <= today,
        )
        .order_by(ExchangeRate.effective_from.desc())
        .limit(1)
    )
    rate = res.scalar_one_or_none()
    if rate:
        return Decimal(rate)
    s_res = await db.execute(select(AcademySetting.default_exchange_rate).limit(1))
    return Decimal(s_res.scalar_one_or_none() or settings.DEFAULT_EXCHANGE_RATE_KHR)


def compute_order_totals(
    price_usd: Decimal,
    rate: Decimal,
    coupon: Coupon | None = None,
    tax_rate_pct: Decimal = Decimal("0.00"),
    tax_inclusive: bool = False,
) -> dict[str, Decimal]:
    subtotal = r2(Decimal(price_usd))
    discount = Decimal("0.00")
    if coupon:
        if coupon.discount_type == "percent":
            discount = r2(subtotal * Decimal(coupon.discount_value) / Decimal("100"))
        else:
            discount = r2(Decimal(coupon.discount_value))
        discount = min(discount, subtotal)

    net = subtotal - discount
    if tax_inclusive and tax_rate_pct > 0:
        base = r2(net / (Decimal("1") + tax_rate_pct / Decimal("100")))
        tax = net - base
        total_usd = net
    else:
        tax = r2(net * tax_rate_pct / Decimal("100"))
        total_usd = net + tax

    raw_khr = total_usd * Decimal(rate)
    amount_khr, rounding_diff = round_khr_100(raw_khr)
    return {
        "subtotal_usd": r4(subtotal),
        "discount_usd": r4(discount),
        "tax_usd": r4(tax),
        "amount_usd": r4(total_usd),
        "amount_khr": amount_khr,
        "rounding_diff_khr": rounding_diff,
        "exchange_rate": Decimal(rate),
    }


async def validate_coupon_code(db: AsyncSession, code: str, course_id: uuid.UUID) -> Coupon:
    now = utcnow()
    res = await db.execute(select(Coupon).where(Coupon.code == code.strip().upper()))
    coupon = res.scalar_one_or_none()
    if not coupon or not coupon.is_active:
        raise unprocessable("COUPON_INVALID", "Coupon code is invalid or inactive")
    vf = coupon.valid_from if coupon.valid_from.tzinfo else coupon.valid_from.replace(tzinfo=now.tzinfo)
    vu = coupon.valid_until if coupon.valid_until.tzinfo else coupon.valid_until.replace(tzinfo=now.tzinfo)
    if not (vf <= now <= vu):
        raise unprocessable("COUPON_INVALID", "Coupon code has expired or is not yet active")
    if coupon.max_uses is not None and coupon.used_count >= coupon.max_uses:
        raise unprocessable("COUPON_INVALID", "Coupon usage limit has been reached")
    if coupon.course_id is not None and coupon.course_id != course_id:
        raise unprocessable("COUPON_INVALID", "Coupon is not valid for this course")
    return coupon


async def _unlock_enrollment_atomic(
    db: AsyncSession,
    order: Order,
    source: str,
    actor_id: uuid.UUID | None = None,
) -> Enrollment:
    existing = await db.execute(
        select(Enrollment).where(Enrollment.user_id == order.user_id, Enrollment.course_id == order.course_id)
    )
    enr = existing.scalar_one_or_none()
    if enr:
        if enr.status == "revoked":
            enr.status = "active"
            enr.order_id = order.id
            enr.enrolled_at = utcnow()
            enr.source = source
            db.add(EnrollmentEvent(enrollment_id=enr.id, event_type="reactivated", actor_user_id=actor_id, note=f"Order {order.doc_no}"))
        return enr

    enr = Enrollment(
        user_id=order.user_id,
        course_id=order.course_id,
        order_id=order.id,
        source=source,
        status="active",
        enrolled_at=utcnow(),
        progress_pct=Decimal("0.00"),
    )
    db.add(enr)
    await db.flush()
    db.add(EnrollmentEvent(enrollment_id=enr.id, event_type="granted", actor_user_id=actor_id, note=f"Unlocked via {source} ({order.doc_no})"))

    c_res = await db.execute(select(Course).where(Course.id == order.course_id))
    course = c_res.scalar_one_or_none()
    if course:
        course.enrolled_count = (course.enrolled_count or 0) + 1

    # Queue in-app + Telegram welcome notification
    u_res = await db.execute(select(User).where(User.id == order.user_id))
    user = u_res.scalar_one_or_none()
    course_title_en = course.title_en if course else "your course"
    course_title_kh = course.title_kh if course else "វគ្គសិក្សារបស់អ្នក"
    db.add(
        Notification(
            user_id=order.user_id,
            type="enrollment",
            title_en=f"Enrolled in {course_title_en}",
            title_kh=f"បានចុះឈ្មោះចូលរៀន {course_title_kh}",
            body_en=f"Your enrollment via {source.upper()} is active. Start learning now!",
            body_kh="ការចុះឈ្មោះរបស់អ្នកត្រូវបានបើកដំណើរការ។ ចាប់ផ្តើមរៀនឥឡូវនេះ!",
            link_url=f"/learn/{course.slug}" if course else "/my-learning",
        )
    )
    if user and user.telegram_user_id:
        db.add(
            NotificationDelivery(
                template_code="welcome_enrollment",
                user_id=user.id,
                channel="telegram",
                recipient_addr=str(user.telegram_user_id),
                status="queued",
            )
        )
    return enr


async def create_checkout_order(
    db: AsyncSession,
    user_id: uuid.UUID,
    course_id: uuid.UUID,
    payment_method: str = "khqr",
    coupon_code: str | None = None,
    currency: str = "USD",
    tax_code_override: str | None = None,
    ip_address: str | None = None,
) -> tuple[Order, KhqrTransaction | None, Enrollment | None]:
    c_res = await db.execute(select(Course).where(Course.id == course_id))
    course = c_res.scalar_one_or_none()
    if not course or course.status != "published":
        raise not_found("COURSE_NOT_FOUND", "Published course not found")

    enr_check = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == user_id,
            Enrollment.course_id == course_id,
            Enrollment.status.in_(["active", "completed"]),
        )
    )
    if enr_check.scalar_one_or_none():
        raise conflict("ALREADY_ENROLLED", "You are already enrolled in this course")

    rate = await get_active_exchange_rate(db)
    coupon = None
    if coupon_code:
        coupon = await validate_coupon_code(db, coupon_code, course_id)

    tax_rate = Decimal("0.00")
    tax_incl = False
    tax_id = course.tax_code_id
    if tax_code_override:
        t_res = await db.execute(select(TaxCode).where(TaxCode.code == tax_code_override, TaxCode.is_active.is_(True)))
        tc = t_res.scalar_one_or_none()
        if tc:
            tax_rate = Decimal(tc.rate_pct)
            tax_incl = tc.is_inclusive
            tax_id = tc.id
    elif tax_id:
        t_res = await db.execute(select(TaxCode).where(TaxCode.id == tax_id))
        tc = t_res.scalar_one_or_none()
        if tc:
            tax_rate = Decimal(tc.rate_pct)
            tax_incl = tc.is_inclusive

    is_free_checkout = course.is_free or Decimal(course.price_usd) == Decimal("0")
    method = "free" if is_free_checkout else payment_method
    totals = compute_order_totals(course.price_usd, rate, coupon=coupon, tax_rate_pct=tax_rate, tax_inclusive=tax_incl)
    doc_no = await next_document_number(db, "ORD")
    now = utcnow()

    order = Order(
        doc_no=doc_no,
        doc_date=today_local(),
        status="paid" if is_free_checkout else "pending",
        currency_code=currency.upper() if currency.upper() in ("USD", "KHR") else "USD",
        exchange_rate=totals["exchange_rate"],
        user_id=user_id,
        course_id=course.id,
        coupon_id=coupon.id if coupon else None,
        subtotal_usd=totals["subtotal_usd"],
        discount_usd=totals["discount_usd"],
        tax_usd=totals["tax_usd"],
        amount_usd=totals["amount_usd"],
        amount_khr=totals["amount_khr"],
        rounding_diff_khr=totals["rounding_diff_khr"],
        payment_method=method,
        paid_at=now if is_free_checkout else None,
        expires_at=None if is_free_checkout else now + timedelta(minutes=15),
        created_by=user_id,
    )
    db.add(order)
    await db.flush()

    db.add(
        OrderItem(
            parent_id=order.id,
            line_no=1,
            course_id=course.id,
            qty=1,
            unit_price_usd=totals["subtotal_usd"],
            discount_usd=totals["discount_usd"],
            tax_code_id=tax_id,
            tax_usd=totals["tax_usd"],
            line_total_usd=totals["amount_usd"],
            created_by=user_id,
        )
    )

    khqr_tx = None
    enr = None
    if is_free_checkout:
        enr = await _unlock_enrollment_atomic(db, order, source="free", actor_id=user_id)
        await write_audit_log(db, "order.free_enrolled", user_id=user_id, entity_type="orders", entity_id=order.id, after_json={"doc_no": doc_no, "course_id": str(course.id)}, ip_address=ip_address)
    elif method == "khqr":
        qr_amt = totals["amount_khr"] if order.currency_code == "KHR" else totals["amount_usd"]
        qr_payload, khqr_md5 = generate_bakong_khqr_payload(doc_no, qr_amt, currency=order.currency_code)
        order.khqr_ref = khqr_md5
        khqr_tx = KhqrTransaction(
            order_id=order.id,
            khqr_md5=khqr_md5,
            qr_payload=qr_payload,
            currency=order.currency_code,
            amount=qr_amt,
            webhook_status="generated",
            created_by=user_id,
        )
        db.add(khqr_tx)
        await write_audit_log(db, "order.khqr_created", user_id=user_id, entity_type="orders", entity_id=order.id, after_json={"doc_no": doc_no, "amount_usd": str(order.amount_usd), "amount_khr": str(order.amount_khr)}, ip_address=ip_address)

    await db.commit()
    await db.refresh(order)
    if khqr_tx:
        await db.refresh(khqr_tx)
    if enr:
        await db.refresh(enr)
    return order, khqr_tx, enr


async def confirm_order_payment_atomic(
    db: AsyncSession,
    order_id: uuid.UUID | None = None,
    khqr_ref: str | None = None,
    reported_amount: Decimal | None = None,
    reported_currency: str | None = None,
    bakong_hash: str | None = None,
    raw_payload: dict | None = None,
    source: str = "khqr",
    actor_id: uuid.UUID | None = None,
    ip_address: str | None = None,
) -> dict:
    """Atomic payment confirmation and enrollment unlock inside one DB transaction."""
    if order_id:
        stmt = select(Order).where(Order.id == order_id).with_for_update()
    elif khqr_ref:
        stmt = select(Order).where(Order.khqr_ref == khqr_ref).with_for_update()
    else:
        raise unprocessable("MISSING_REF", "order_id or khqr_ref is required")

    res = await db.execute(stmt)
    order = res.scalar_one_or_none()
    if not order:
        raise not_found("ORDER_NOT_FOUND", "Order not found")

    # Idempotent replay
    if order.status == "paid":
        enr_res = await db.execute(
            select(Enrollment).where(Enrollment.user_id == order.user_id, Enrollment.course_id == order.course_id)
        )
        enr = enr_res.scalar_one_or_none()
        return {"status": "paid", "idempotent_replay": True, "order_id": str(order.id), "enrollment_id": str(enr.id) if enr else None}

    if order.status != "pending":
        raise conflict("INVALID_STATE", f"Cannot confirm order in status '{order.status}'")

    # Verify reported amount/currency if supplied by webhook
    tx_res = await db.execute(select(KhqrTransaction).where(KhqrTransaction.order_id == order.id).limit(1))
    khqr_tx = tx_res.scalar_one_or_none()
    if reported_amount is not None:
        expected_amt = order.amount_khr if (reported_currency or order.currency_code).upper() == "KHR" else order.amount_usd
        if r2(Decimal(reported_amount)) != r2(Decimal(expected_amt)):
            if khqr_tx:
                khqr_tx.webhook_status = "mismatch"
                khqr_tx.raw_callback_json = raw_payload or {"reported_amount": str(reported_amount), "expected": str(expected_amt)}
            await write_audit_log(
                db,
                "order.khqr_mismatch",
                user_id=actor_id,
                entity_type="orders",
                entity_id=order.id,
                after_json={"reported": str(reported_amount), "expected": str(expected_amt)},
                ip_address=ip_address,
            )
            await db.commit()
            return {"status": "mismatch", "unlocked": False, "order_id": str(order.id)}

    order.status = "paid"
    order.paid_at = utcnow()
    if khqr_tx:
        khqr_tx.webhook_status = "confirmed"
        khqr_tx.bakong_hash = bakong_hash or f"BK-{uuid.uuid4().hex[:16].upper()}"
        khqr_tx.raw_callback_json = raw_payload or {"confirmed_via": source}
        khqr_tx.confirmed_at = order.paid_at

    if order.coupon_id:
        c_res = await db.execute(select(Coupon).where(Coupon.id == order.coupon_id).with_for_update())
        coupon = c_res.scalar_one_or_none()
        if coupon:
            coupon.used_count = (coupon.used_count or 0) + 1
            db.add(
                CouponRedemption(
                    coupon_id=coupon.id,
                    order_id=order.id,
                    user_id=order.user_id,
                    discount_usd=order.discount_usd,
                )
            )

    enr = await _unlock_enrollment_atomic(db, order, source=source, actor_id=actor_id)
    await write_audit_log(
        db,
        f"order.{source}_confirmed",
        user_id=actor_id,
        entity_type="orders",
        entity_id=order.id,
        after_json={"doc_no": order.doc_no, "amount_usd": str(order.amount_usd), "enrollment_id": str(enr.id)},
        ip_address=ip_address,
    )
    await db.commit()
    return {
        "status": "paid",
        "idempotent_replay": False,
        "unlocked": True,
        "order_id": str(order.id),
        "doc_no": order.doc_no,
        "enrollment_id": str(enr.id),
    }


async def submit_bank_proof(
    db: AsyncSession,
    user_id: uuid.UUID,
    order_id: uuid.UUID,
    bank_name: str,
    transfer_ref: str,
    transfer_amount: Decimal,
    transfer_currency: str,
    proof_attachment_id: uuid.UUID | None = None,
) -> BankTransferProof:
    o_res = await db.execute(select(Order).where(Order.id == order_id, Order.user_id == user_id))
    order = o_res.scalar_one_or_none()
    if not order:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    if order.status != "pending":
        raise conflict("INVALID_STATE", "Bank proof can only be submitted for pending orders")

    dup = await db.execute(select(BankTransferProof).where(BankTransferProof.transfer_ref == transfer_ref.strip()))
    if dup.scalar_one_or_none():
        raise conflict("DUPLICATE_REFERENCE", "Bank transfer reference number already exists")

    order.payment_method = "manual_bank"
    proof = BankTransferProof(
        doc_no=await next_document_number(db, "PRF"),
        status="pending",
        order_id=order.id,
        user_id=user_id,
        bank_name=bank_name.strip(),
        transfer_ref=transfer_ref.strip(),
        transfer_amount=r4(Decimal(transfer_amount)),
        transfer_currency=transfer_currency.upper(),
        proof_attachment_id=proof_attachment_id,
        created_by=user_id,
    )
    db.add(proof)
    await db.commit()
    await db.refresh(proof)
    return proof


async def approve_bank_proof(db: AsyncSession, proof_id: uuid.UUID, approver_id: uuid.UUID) -> dict:
    p_res = await db.execute(select(BankTransferProof).where(BankTransferProof.id == proof_id).with_for_update())
    proof = p_res.scalar_one_or_none()
    if not proof:
        raise not_found("PROOF_NOT_FOUND", "Bank proof not found")
    if proof.status != "pending":
        raise conflict("INVALID_STATE", "Proof is already reviewed")
    if proof.user_id == approver_id:
        raise forbidden("SOD_VIOLATION", "You cannot approve your own bank transfer proof")

    proof.status = "approved"
    proof.reviewed_by = approver_id
    proof.reviewed_at = utcnow()
    return await confirm_order_payment_atomic(
        db, order_id=proof.order_id, source="manual_bank", actor_id=approver_id
    )


async def reject_bank_proof(db: AsyncSession, proof_id: uuid.UUID, approver_id: uuid.UUID, reason: str) -> BankTransferProof:
    if not reason or not reason.strip():
        raise unprocessable("REASON_REQUIRED", "Rejection reason is mandatory")
    p_res = await db.execute(select(BankTransferProof).where(BankTransferProof.id == proof_id).with_for_update())
    proof = p_res.scalar_one_or_none()
    if not proof:
        raise not_found("PROOF_NOT_FOUND", "Bank proof not found")
    if proof.status != "pending":
        raise conflict("INVALID_STATE", "Proof is already reviewed")
    proof.status = "rejected"
    proof.reviewed_by = approver_id
    proof.reviewed_at = utcnow()
    proof.reject_reason = reason.strip()
    await write_audit_log(db, "bank_proof.rejected", user_id=approver_id, entity_type="bank_transfer_proofs", entity_id=proof.id, after_json={"reason": proof.reject_reason})
    await db.commit()
    await db.refresh(proof)
    return proof


async def create_and_process_refund(
    db: AsyncSession,
    order_id: uuid.UUID,
    amount_usd: Decimal,
    reason: str,
    revoke_enrollment: bool,
    actor_id: uuid.UUID,
    auto_process: bool = False,
) -> Refund:
    o_res = await db.execute(select(Order).where(Order.id == order_id).with_for_update())
    order = o_res.scalar_one_or_none()
    if not order:
        raise not_found("ORDER_NOT_FOUND", "Order not found")
    if order.status != "paid":
        raise conflict("INVALID_STATE", "Only paid orders can be refunded")

    prior_sum_res = await db.execute(
        select(func.coalesce(func.sum(Refund.amount_usd), 0)).where(
            Refund.order_id == order.id, Refund.status.in_(["approved", "processed"])
        )
    )
    prior_sum = Decimal(prior_sum_res.scalar_one() or 0)
    remaining = Decimal(order.amount_usd) - prior_sum
    req_amt = r2(Decimal(amount_usd))
    if req_amt <= 0 or req_amt > remaining:
        raise unprocessable("REFUND_EXCEEDS_PAID", f"Refund must be between 0.01 and {remaining:.2f} USD")

    amt_khr, _ = round_khr_100(req_amt * Decimal(order.exchange_rate))
    refund = Refund(
        doc_no=await next_document_number(db, "RFD"),
        doc_date=today_local(),
        status="processed" if auto_process else "draft",
        order_id=order.id,
        amount_usd=r4(req_amt),
        amount_khr=amt_khr,
        reason=reason.strip(),
        revoke_enrollment=revoke_enrollment,
        approved_by=actor_id if auto_process else None,
        processed_at=utcnow() if auto_process else None,
        created_by=actor_id,
    )
    db.add(refund)
    await db.flush()

    if auto_process:
        await _apply_refund_side_effects(db, refund, order, actor_id)

    await db.commit()
    await db.refresh(refund)
    return refund


async def _apply_refund_side_effects(db: AsyncSession, refund: Refund, order: Order, actor_id: uuid.UUID) -> None:
    paid_sum_res = await db.execute(
        select(func.coalesce(func.sum(Refund.amount_usd), 0)).where(
            Refund.order_id == order.id, Refund.status == "processed"
        )
    )
    total_refunded = Decimal(paid_sum_res.scalar_one() or 0)
    if total_refunded >= Decimal(order.amount_usd):
        order.status = "refunded"
    if refund.revoke_enrollment:
        enr_res = await db.execute(
            select(Enrollment).where(Enrollment.user_id == order.user_id, Enrollment.course_id == order.course_id)
        )
        enr = enr_res.scalar_one_or_none()
        if enr and enr.status != "revoked":
            enr.status = "revoked"
            db.add(EnrollmentEvent(enrollment_id=enr.id, event_type="revoked", actor_user_id=actor_id, note=f"Refund {refund.doc_no}: {refund.reason}"))
    await write_audit_log(db, "refund.processed", user_id=actor_id, entity_type="refunds", entity_id=refund.id, after_json={"amount_usd": str(refund.amount_usd), "revoke": refund.revoke_enrollment})


async def process_refund(db: AsyncSession, refund_id: uuid.UUID, actor_id: uuid.UUID) -> Refund:
    r_res = await db.execute(select(Refund).where(Refund.id == refund_id).with_for_update())
    refund = r_res.scalar_one_or_none()
    if not refund:
        raise not_found("REFUND_NOT_FOUND", "Refund not found")
    if refund.status not in ("draft", "approved"):
        raise conflict("INVALID_STATE", f"Cannot process refund in status '{refund.status}'")

    o_res = await db.execute(select(Order).where(Order.id == refund.order_id).with_for_update())
    order = o_res.scalar_one()
    refund.status = "processed"
    refund.approved_by = actor_id
    refund.processed_at = utcnow()
    await _apply_refund_side_effects(db, refund, order, actor_id)
    await db.commit()
    await db.refresh(refund)
    return refund
