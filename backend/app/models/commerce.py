import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean, CheckConstraint, Date, DateTime, ForeignKey,
    Integer, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Money, Pct, Rate, UUIDMixin


class Coupon(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "coupons"
    __table_args__ = (CheckConstraint("discount_type IN ('percent','fixed_usd')", name="ck_coupon_type"),)

    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    discount_type: Mapped[str] = mapped_column(String(15), default="percent", nullable=False)
    discount_value: Mapped[Decimal] = mapped_column(Money, nullable=False)
    course_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    max_uses: Mapped[int | None] = mapped_column(Integer, nullable=True)
    used_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    valid_from: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    valid_until: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Order(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "orders"
    __table_args__ = (
        CheckConstraint("payment_method IN ('khqr','free','manual_bank')", name="ck_orders_method"),
        CheckConstraint("status IN ('pending','paid','failed','refunded')", name="ck_orders_status"),
        CheckConstraint("amount_usd >= 0", name="ck_orders_amt_nonneg"),
    )

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    doc_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True, nullable=False)
    currency_code: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    exchange_rate: Mapped[Decimal] = mapped_column(Rate, default=Decimal("4100.00000000"), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False)
    coupon_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("coupons.id"), nullable=True)
    subtotal_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    discount_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    tax_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    amount_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    amount_khr: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    rounding_diff_khr: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    payment_method: Mapped[str] = mapped_column(String(20), default="khqr", index=True, nullable=False)
    khqr_ref: Mapped[str | None] = mapped_column(String(100), unique=True, nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class OrderItem(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "order_items"
    __table_args__ = (
        UniqueConstraint("parent_id", "line_no", name="uq_order_item_line"),
        CheckConstraint("qty >= 1", name="ck_order_item_qty"),
    )

    parent_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), index=True, nullable=False)
    line_no: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False)
    qty: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    unit_price_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    discount_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    tax_code_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("tax_codes.id"), nullable=True)
    tax_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    line_total_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)


class CouponRedemption(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "coupon_redemptions"

    coupon_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("coupons.id"), index=True, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id"), unique=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    discount_usd: Mapped[Decimal] = mapped_column(Money, nullable=False)


class KhqrTransaction(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "khqr_transactions"
    __table_args__ = (
        CheckConstraint("webhook_status IN ('generated','confirmed','expired','mismatch','failed')", name="ck_khqr_status"),
    )

    order_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), index=True, nullable=False)
    khqr_md5: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    qr_payload: Mapped[str] = mapped_column(Text, nullable=False)
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    amount: Mapped[Decimal] = mapped_column(Money, nullable=False)
    bakong_hash: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    webhook_status: Mapped[str] = mapped_column(String(20), default="generated", nullable=False)
    raw_callback_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BankTransferProof(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "bank_transfer_proofs"
    __table_args__ = (CheckConstraint("status IN ('pending','approved','rejected')", name="ck_proof_status"),)

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="pending", index=True, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    bank_name: Mapped[str] = mapped_column(String(80), nullable=False)
    transfer_ref: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    transfer_amount: Mapped[Decimal] = mapped_column(Money, nullable=False)
    transfer_currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)
    proof_attachment_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reject_reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class Refund(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "refunds"
    __table_args__ = (CheckConstraint("status IN ('draft','approved','processed','rejected','cancelled')", name="ck_refund_status"),)

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    doc_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id"), index=True, nullable=False)
    amount_usd: Mapped[Decimal] = mapped_column(Money, nullable=False)
    amount_khr: Mapped[Decimal] = mapped_column(Money, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    revoke_enrollment: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
