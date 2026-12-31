import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey,
    Integer, LargeBinary, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Money, Pct, UUIDMixin


class TelegramLink(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "telegram_links"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    telegram_user_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    chat_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    username: Mapped[str | None] = mapped_column(String(80), nullable=True)
    link_token_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class TelegramWebhookEvent(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "telegram_webhook_events"

    update_id: Mapped[int] = mapped_column(BigInteger, unique=True, nullable=False)
    update_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    processed_status: Mapped[str] = mapped_column(String(20), default="processed", nullable=False)


class TelegramBotCommand(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "telegram_bot_commands"

    command: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    description_en: Mapped[str] = mapped_column(String(120), nullable=False)
    description_kh: Mapped[str] = mapped_column(String(120), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class StudyReminderSchedule(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "study_reminder_schedules"
    __table_args__ = (UniqueConstraint("user_id", "scheduled_date", name="uq_reminder_user_date"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    scheduled_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    unfinished_courses: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    next_lesson_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="SET NULL"), nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class InstructorProfile(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "instructor_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    headline_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    headline_kh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    bio_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    bio_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    revenue_share_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("30.00"), nullable=False)
    bank_details_encrypted: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)


class CourseInstructor(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "course_instructors"
    __table_args__ = (
        UniqueConstraint("course_id", "user_id", name="uq_course_instructor"),
        CheckConstraint("role_label IN ('lead','co_instructor','teaching_assistant')", name="ck_ci_role"),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role_label: Mapped[str] = mapped_column(String(30), default="co_instructor", nullable=False)
    split_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("100.00"), nullable=False)


class InstructorPayout(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "instructor_payouts"
    __table_args__ = (CheckConstraint("status IN ('draft','approved','paid','cancelled')", name="ck_payout_status"),)

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    doc_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True, nullable=False)
    instructor_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    period_start: Mapped[date] = mapped_column(Date, nullable=False)
    period_end: Mapped[date] = mapped_column(Date, nullable=False)
    gross_sales_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    share_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("30.00"), nullable=False)
    payout_amount_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    payout_amount_khr: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    payment_ref: Mapped[str | None] = mapped_column(String(100), nullable=True)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class InstructorPayoutItem(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "instructor_payout_items"
    __table_args__ = (UniqueConstraint("parent_id", "line_no", name="uq_payout_item_line"),)

    parent_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("instructor_payouts.id", ondelete="CASCADE"), index=True, nullable=False)
    line_no: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    order_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id"), index=True, nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), nullable=False)
    net_amount_usd: Mapped[Decimal] = mapped_column(Money, nullable=False)
    share_usd: Mapped[Decimal] = mapped_column(Money, nullable=False)


class Announcement(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "announcements"
    __table_args__ = (CheckConstraint("status IN ('draft','scheduled','published','archived')", name="ck_ann_status"),)

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True, nullable=False)
    course_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=True)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_kh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)
    body_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    publish_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    send_telegram: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class AnnouncementRead(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "announcement_reads"
    __table_args__ = (UniqueConstraint("announcement_id", "user_id", name="uq_ann_read"),)

    announcement_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("announcements.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)


class CourseFaq(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "course_faqs"

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    question_en: Mapped[str] = mapped_column(String(300), nullable=False)
    question_kh: Mapped[str | None] = mapped_column(String(300), nullable=True)
    answer_en: Mapped[str] = mapped_column(Text, nullable=False)
    answer_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class SupportTicket(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "support_tickets"
    __table_args__ = (
        CheckConstraint("status IN ('open','in_progress','resolved','closed')", name="ck_ticket_status"),
        CheckConstraint("category IN ('payment','video','quiz','certificate','account','general')", name="ck_ticket_cat"),
        CheckConstraint("priority IN ('low','normal','high','urgent')", name="ck_ticket_prio"),
    )

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="open", index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    category: Mapped[str] = mapped_column(String(30), default="general", nullable=False)
    priority: Mapped[str] = mapped_column(String(15), default="normal", nullable=False)
    subject: Mapped[str] = mapped_column(String(200), nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SupportTicketMessage(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "support_ticket_messages"

    ticket_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("support_tickets.id", ondelete="CASCADE"), index=True, nullable=False)
    sender_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_internal_note: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class ReportRun(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "report_runs"
    __table_args__ = (CheckConstraint("format IN ('json','xlsx','csv','pdf')", name="ck_rpt_fmt"),)

    report_code: Mapped[str] = mapped_column(String(20), index=True, nullable=False)
    requested_by: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    format: Mapped[str] = mapped_column(String(10), default="json", nullable=False)
    params_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="completed", nullable=False)
    file_key: Mapped[str | None] = mapped_column(String(400), nullable=True)
    row_count: Mapped[int | None] = mapped_column(Integer, nullable=True)


class SavedReportFilter(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "saved_report_filters"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    report_code: Mapped[str] = mapped_column(String(20), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    params_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)


class Notification(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "notifications"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    type: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_kh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)
    body_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    link_url: Mapped[str | None] = mapped_column(String(400), nullable=True)
    read_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class NotificationTemplate(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "notification_templates"
    __table_args__ = (
        UniqueConstraint("code", "channel", name="uq_ntf_tpl"),
        CheckConstraint("channel IN ('in_app','email','telegram','sms')", name="ck_ntf_channel"),
    )

    code: Mapped[str] = mapped_column(String(50), nullable=False)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    subject_en: Mapped[str | None] = mapped_column(String(200), nullable=True)
    subject_kh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    body_en: Mapped[str] = mapped_column(Text, nullable=False)
    body_kh: Mapped[str] = mapped_column(Text, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class NotificationDelivery(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "notification_deliveries"
    __table_args__ = (
        CheckConstraint("channel IN ('email','telegram','sms')", name="ck_deliv_channel"),
        CheckConstraint("status IN ('queued','sent','failed','skipped')", name="ck_deliv_status"),
    )

    template_code: Mapped[str | None] = mapped_column(String(50), index=True, nullable=True)
    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    channel: Mapped[str] = mapped_column(String(20), nullable=False)
    recipient_addr: Mapped[str] = mapped_column(String(200), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True, nullable=False)
    provider_msg_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    error_detail: Mapped[str | None] = mapped_column(Text, nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Attachment(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "attachments"
    __table_args__ = (
        CheckConstraint("visibility IN ('public','private','signed')", name="ck_att_vis"),
        CheckConstraint("scan_status IN ('pending','clean','infected')", name="ck_att_scan"),
    )

    owner_entity: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    owner_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), index=True, nullable=False)
    object_key: Mapped[str] = mapped_column(String(500), unique=True, nullable=False)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    visibility: Mapped[str] = mapped_column(String(15), default="private", nullable=False)
    scan_status: Mapped[str] = mapped_column(String(20), default="clean", nullable=False)
