import uuid
from datetime import datetime
from decimal import Decimal
from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, DateTime, ForeignKey,
    Integer, Numeric, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Pct, UUIDMixin


class MediaAsset(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "media_assets"
    __table_args__ = (
        CheckConstraint("asset_type IN ('video','pdf','image','archive')", name="ck_media_type"),
        CheckConstraint("provider IN ('local_minio','cloudflare_stream','bunny_net')", name="ck_media_provider"),
    )

    course_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("courses.id", ondelete="SET NULL"), index=True, nullable=True)
    asset_type: Mapped[str] = mapped_column(String(20), default="video", index=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(30), default="local_minio", nullable=False)
    raw_object_key: Mapped[str] = mapped_column(String(500), nullable=False)
    hls_manifest_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    external_video_id: Mapped[str | None] = mapped_column(String(150), nullable=True)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, default=0, nullable=False)
    duration_secs: Mapped[int | None] = mapped_column(Integer, nullable=True)
    resolution_max: Mapped[str | None] = mapped_column(String(20), nullable=True)
    ready_for_playback: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class VideoTranscodeJob(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "video_transcode_jobs"
    __table_args__ = (
        CheckConstraint("status IN ('queued','processing','ready','failed')", name="ck_transcode_status"),
    )

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True, nullable=False)
    media_asset_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("media_assets.id", ondelete="CASCADE"), index=True, nullable=False)
    provider: Mapped[str] = mapped_column(String(30), default="local_ffmpeg", nullable=False)
    target_renditions: Mapped[list] = mapped_column(JSON, default=lambda: ["360p", "720p", "1080p"], nullable=False)
    progress_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("0.00"), nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class VideoPlaybackToken(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "video_playback_tokens"

    user_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), index=True, nullable=True)
    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    is_preview: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    ip_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True, nullable=False)


class VideoWatchEvent(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "video_watch_events"
    __table_args__ = (CheckConstraint("event_type IN ('play','pause','seek','heartbeat','complete')", name="ck_watch_event_type"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), index=True, nullable=False)
    session_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    position_secs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    playback_rate: Mapped[Decimal] = mapped_column(Numeric(3, 2), default=Decimal("1.00"), nullable=False)
    rendition: Mapped[str | None] = mapped_column(String(10), nullable=True)
    event_type: Mapped[str] = mapped_column(String(20), default="heartbeat", nullable=False)


class Quiz(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "quizzes"
    __table_args__ = (CheckConstraint("passing_score_pct >= 1 AND passing_score_pct <= 100", name="ck_quiz_pass_pct"),)

    lesson_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("lessons.id", ondelete="CASCADE"), unique=True, nullable=False)
    passing_score_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("80.00"), nullable=False)
    time_limit_mins: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_attempts: Mapped[int] = mapped_column(SmallInteger, default=3, nullable=False)
    shuffle_questions: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_required_for_cert: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class QuizQuestion(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "quiz_questions"

    quiz_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("quizzes.id", ondelete="CASCADE"), index=True, nullable=False)
    question_en: Mapped[str] = mapped_column(Text, nullable=False)
    question_kh: Mapped[str] = mapped_column(Text, nullable=False)
    options_json: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    correct_option_index: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    explanation_en: Mapped[str | None] = mapped_column(Text, nullable=True)
    explanation_kh: Mapped[str | None] = mapped_column(Text, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)


class QuizAttempt(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "quiz_attempts"
    __table_args__ = (UniqueConstraint("user_id", "quiz_id", "attempt_no", name="uq_quiz_attempt_no"),)

    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    quiz_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("quizzes.id", ondelete="CASCADE"), index=True, nullable=False)
    attempt_no: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    answers_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    correct_count: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    total_questions: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    score_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("0.00"), nullable=False)
    passed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    attempted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class QuizAttemptAnswer(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "quiz_attempt_answers"

    attempt_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("quiz_attempts.id", ondelete="CASCADE"), index=True, nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), ForeignKey("quiz_questions.id", ondelete="CASCADE"), index=True, nullable=False)
    selected_index: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    is_correct: Mapped[bool] = mapped_column(Boolean, nullable=False)
