import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    Boolean, CheckConstraint, DateTime, ForeignKey, Index, Integer,
    Numeric, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Money, UUIDMixin


class Category(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "categories"

    slug: Mapped[str] = mapped_column(String(80), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(120), nullable=False)
    name_kh: Mapped[str] = mapped_column(String(120), nullable=False)
    icon: Mapped[str | None] = mapped_column(String(60), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, index=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Course(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "courses"
    __table_args__ = (
        CheckConstraint("level IN ('beginner','intermediate','advanced')", name="ck_courses_level"),
        CheckConstraint("status IN ('draft','published','archived')", name="ck_courses_status"),
        CheckConstraint("price_usd >= 0", name="ck_courses_price_nonneg"),
        Index("ix_courses_catalog", "status", "category_id", "level"),
    )

    category_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("categories.id"), index=True, nullable=False)
    instructor_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), index=True, nullable=False)
    slug: Mapped[str] = mapped_column(String(140), unique=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_kh: Mapped[str] = mapped_column(String(200), nullable=False)
    summary_en: Mapped[str] = mapped_column(Text, default="", nullable=False)
    summary_kh: Mapped[str] = mapped_column(Text, default="", nullable=False)
    description_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    description_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    level: Mapped[str] = mapped_column(String(20), default="beginner", index=True, nullable=False)
    price_usd: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0000"), nullable=False)
    is_free: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    thumbnail_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    promo_video_key: Mapped[str | None] = mapped_column(String(300), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True, nullable=False)
    certificate_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    avg_rating: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("0.00"), nullable=False)
    enrolled_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_duration_secs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tax_code_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("tax_codes.id"), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class CourseTag(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "course_tags"

    slug: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(80), nullable=False)
    name_kh: Mapped[str | None] = mapped_column(String(80), nullable=True)


class CourseTagLink(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "course_tag_links"
    __table_args__ = (UniqueConstraint("course_id", "tag_id", name="uq_course_tag"),)

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    tag_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("course_tags.id", ondelete="CASCADE"), index=True, nullable=False)


class CoursePrerequisite(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "course_prerequisites"
    __table_args__ = (
        UniqueConstraint("course_id", "prerequisite_course_id", name="uq_course_prereq"),
        CheckConstraint("course_id <> prerequisite_course_id", name="ck_prereq_not_self"),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    prerequisite_course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)


class CourseReview(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "course_reviews"
    __table_args__ = (
        UniqueConstraint("course_id", "user_id", name="uq_course_review_user"),
        CheckConstraint("rating BETWEEN 1 AND 5", name="ck_review_rating"),
    )

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    rating: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_published: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Module(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "modules"
    __table_args__ = (Index("ix_modules_course_sort", "course_id", "sort_order"),)

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_kh: Mapped[str] = mapped_column(String(200), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class Lesson(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "lessons"
    __table_args__ = (
        CheckConstraint("type IN ('video','article','quiz','download')", name="ck_lessons_type"),
        CheckConstraint("duration_secs >= 0", name="ck_lessons_dur_nonneg"),
        Index("ix_lessons_module_sort", "module_id", "sort_order"),
    )

    module_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("modules.id", ondelete="CASCADE"), index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(200), nullable=False)
    title_kh: Mapped[str] = mapped_column(String(200), nullable=False)
    type: Mapped[str] = mapped_column(String(20), default="video", index=True, nullable=False)
    video_url_or_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    media_asset_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True)
    duration_secs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    content_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    content_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    attachment_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_free_preview: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class LessonResource(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "lesson_resources"
    __table_args__ = (CheckConstraint("resource_type IN ('file','external_link')", name="ck_lres_type"),)

    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    title_en: Mapped[str] = mapped_column(String(150), nullable=False)
    title_kh: Mapped[str | None] = mapped_column(String(150), nullable=True)
    resource_type: Mapped[str] = mapped_column(String(20), default="file", nullable=False)
    url_or_key: Mapped[str] = mapped_column(String(500), nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class CourseVersion(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "course_versions"
    __table_args__ = (UniqueConstraint("course_id", "version_no", name="uq_course_version"),)

    course_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), index=True, nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    snapshot_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    published_by: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id"), nullable=True)
