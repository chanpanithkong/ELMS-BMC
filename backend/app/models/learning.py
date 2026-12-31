import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey,
    Integer, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Pct, UUIDMixin


class Enrollment(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "enrollments"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="uq_enrollment_user_course"),
        CheckConstraint("source IN ('khqr','free','manual_bank','admin_grant')", name="ck_enr_source"),
        CheckConstraint("status IN ('active','completed','revoked')", name="ck_enr_status"),
        CheckConstraint("progress_pct >= 0 AND progress_pct <= 100", name="ck_enr_pct"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False)
    order_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("orders.id"), nullable=True)
    source: Mapped[str] = mapped_column(String(20), default="khqr", nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="active", index=True, nullable=False)
    enrolled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    progress_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("0.00"), nullable=False)


class StudentProfile(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "student_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    province: Mapped[str | None] = mapped_column(String(80), nullable=True)
    occupation: Mapped[str | None] = mapped_column(String(100), nullable=True)
    education_level: Mapped[str | None] = mapped_column(String(60), nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    reminders_opt_in: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class EnrollmentEvent(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "enrollment_events"

    enrollment_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("enrollments.id", ondelete="CASCADE"), index=True, nullable=False)
    event_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    actor_user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)


class CohortGroup(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "cohort_groups"
    __table_args__ = (UniqueConstraint("course_id", "name", name="uq_cohort_name"),)

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    end_date: Mapped[date | None] = mapped_column(Date, nullable=True)


class CohortMember(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "cohort_members"
    __table_args__ = (UniqueConstraint("cohort_id", "user_id", name="uq_cohort_member"),)

    cohort_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("cohort_groups.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)


class LessonProgress(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_lesson_progress_user"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    watched_secs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, index=True, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class StudyStreakLog(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "study_streak_logs"
    __table_args__ = (UniqueConstraint("user_id", "study_date", name="uq_streak_user_date"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    study_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    lessons_touched: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    minutes_studied: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    streak_value: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class LessonNote(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "lesson_notes"

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    video_timestamp_secs: Mapped[int | None] = mapped_column(Integer, nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)


class LessonBookmark(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "lesson_bookmarks"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id", name="uq_lesson_bookmark"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), nullable=False)


class LessonDiscussion(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "lesson_discussions"

    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("lesson_discussions.id", ondelete="CASCADE"), nullable=True)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    is_instructor_answer: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class CertificateTemplate(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "certificate_templates"

    code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    html_template: Mapped[str] = mapped_column(Text, default="", nullable=False)
    background_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    signatory_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    signatory_title: Mapped[str | None] = mapped_column(String(150), nullable=True)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Certificate(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "certificates"
    __table_args__ = (
        UniqueConstraint("user_id", "course_id", name="uq_cert_user_course"),
        CheckConstraint("status IN ('queued','issued','revoked')", name="ck_cert_status"),
    )

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id"), index=True, nullable=False)
    template_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("certificate_templates.id"), nullable=True)
    certificate_code: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    qr_verify_url: Mapped[str] = mapped_column(String(500), nullable=False)
    pdf_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    student_name_snapshot: Mapped[str] = mapped_column(String(150), nullable=False)
    course_title_en_snapshot: Mapped[str] = mapped_column(String(200), nullable=False)
    course_title_kh_snapshot: Mapped[str] = mapped_column(String(200), nullable=False)
    issued_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CertificateVerification(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "certificate_verifications"

    certificate_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("certificates.id", ondelete="CASCADE"), index=True, nullable=False)
    locale: Mapped[str] = mapped_column(String(5), default="en", nullable=False)
    ip_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    user_agent: Mapped[str | None] = mapped_column(String(300), nullable=True)


class CertificateRevocation(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "certificate_revocations"

    certificate_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("certificates.id", ondelete="CASCADE"), unique=True, nullable=False)
    revoked_by: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
