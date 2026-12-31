import uuid
from datetime import date, datetime
from decimal import Decimal
from sqlalchemy import (
    BigInteger, Boolean, CheckConstraint, Date, DateTime, ForeignKey,
    Integer, LargeBinary, SmallInteger, String, Text, UniqueConstraint, Uuid
)
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.types import JSON

from app.models.base import AuditColumnsMixin, Base, LedgerMixin, Money, Pct, Rate, TimestampMixin, UUIDMixin


class Currency(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "currencies"

    code: Mapped[str] = mapped_column(String(3), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(60), nullable=False)
    symbol: Mapped[str] = mapped_column(String(10), nullable=False)
    decimal_places: Mapped[int] = mapped_column(SmallInteger, default=2, nullable=False)
    rounding_unit: Mapped[Decimal] = mapped_column(Money, default=Decimal("0.0100"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class AcademySetting(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "academy_settings"

    academy_name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    academy_name_kh: Mapped[str | None] = mapped_column(String(200), nullable=True)
    tax_id: Mapped[str | None] = mapped_column(String(30), nullable=True)
    vat_registered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    base_currency: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.code"), default="USD", nullable=False)
    display_secondary_currency: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.code"), default="KHR", nullable=False)
    default_exchange_rate: Mapped[Decimal] = mapped_column(Rate, default=Decimal("4100.00000000"), nullable=False)
    time_zone: Mapped[str] = mapped_column(String(40), default="Asia/Phnom_Penh", nullable=False)
    video_complete_threshold_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("90.00"), nullable=False)
    signed_url_ttl_secs: Mapped[int] = mapped_column(Integer, default=900, nullable=False)
    streak_reminder_hour_local: Mapped[int] = mapped_column(SmallInteger, default=19, nullable=False)
    support_email: Mapped[str | None] = mapped_column(String(150), nullable=True)
    support_telegram: Mapped[str | None] = mapped_column(String(80), nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(500), nullable=True)


class ExchangeRate(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "exchange_rates"
    __table_args__ = (
        UniqueConstraint("from_currency", "to_currency", "effective_from", name="uq_fx_pair_date"),
        CheckConstraint("rate > 0", name="ck_fx_positive"),
    )

    from_currency: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.code"), default="USD", index=True, nullable=False)
    to_currency: Mapped[str] = mapped_column(String(3), ForeignKey("currencies.code"), default="KHR", nullable=False)
    rate: Mapped[Decimal] = mapped_column(Rate, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    source: Mapped[str] = mapped_column(String(40), default="manual", nullable=False)


class TaxCode(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "tax_codes"
    __table_args__ = (
        UniqueConstraint("code", "effective_from", name="uq_tax_code_date"),
        CheckConstraint("rate_pct >= 0 AND rate_pct <= 100", name="ck_tax_rate_range"),
    )

    code: Mapped[str] = mapped_column(String(20), nullable=False)
    name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    name_kh: Mapped[str | None] = mapped_column(String(100), nullable=True)
    rate_pct: Mapped[Decimal] = mapped_column(Pct, default=Decimal("0.00"), nullable=False)
    is_inclusive: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class NumberingSequence(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "numbering_sequences"
    __table_args__ = (UniqueConstraint("doc_type", "period_key", name="uq_num_seq"),)

    doc_type: Mapped[str] = mapped_column(String(20), nullable=False)
    pattern: Mapped[str] = mapped_column(String(60), nullable=False)
    period_key: Mapped[str] = mapped_column(String(10), default="GLOBAL", nullable=False)
    next_value: Mapped[int] = mapped_column(BigInteger, default=1, nullable=False)


class PaymentMethod(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "payment_methods"

    code: Mapped[str] = mapped_column(String(30), unique=True, nullable=False)
    name_en: Mapped[str] = mapped_column(String(80), nullable=False)
    name_kh: Mapped[str | None] = mapped_column(String(80), nullable=True)
    requires_manual_approval: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    bank_account_info: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class IntegrationConfig(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "integration_configs"
    __table_args__ = (
        UniqueConstraint("provider_type", "adapter_name", name="uq_integration_adapter"),
        CheckConstraint("provider_type IN ('video_hls','khqr','telegram','smtp','sms','s3')", name="ck_int_provider"),
        CheckConstraint("mode IN ('sandbox','production')", name="ck_int_mode"),
    )

    provider_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    adapter_name: Mapped[str] = mapped_column(String(50), nullable=False)
    mode: Mapped[str] = mapped_column(String(20), default="sandbox", nullable=False)
    config_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    secrets_encrypted: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_tested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ArqJob(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "arq_jobs"
    __table_args__ = (CheckConstraint("status IN ('queued','running','succeeded','failed','cancelled')", name="ck_arq_status"),)

    job_key: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    job_type: Mapped[str] = mapped_column(String(50), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="queued", index=True, nullable=False)
    payload_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
    result_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    attempts: Mapped[int] = mapped_column(SmallInteger, default=0, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ImportJob(Base, UUIDMixin, AuditColumnsMixin):
    __tablename__ = "import_jobs"
    __table_args__ = (CheckConstraint("status IN ('uploaded','validated','committed','failed','cancelled')", name="ck_import_status"),)

    doc_no: Mapped[str | None] = mapped_column(String(40), unique=True, nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="uploaded", index=True, nullable=False)
    import_type: Mapped[str] = mapped_column(String(30), index=True, nullable=False)
    file_key: Mapped[str] = mapped_column(String(400), nullable=False)
    total_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    valid_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    errors_json: Mapped[list | None] = mapped_column(JSON, nullable=True)
    committed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class BackupRun(Base, UUIDMixin, LedgerMixin):
    __tablename__ = "backup_runs"
    __table_args__ = (
        CheckConstraint("backup_type IN ('full','wal','minio_sync','restore_test')", name="ck_backup_type"),
        CheckConstraint("status IN ('running','succeeded','failed')", name="ck_backup_status"),
    )

    backup_type: Mapped[str] = mapped_column(String(20), default="full", index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="running", nullable=False)
    storage_uri: Mapped[str | None] = mapped_column(String(500), nullable=True)
    size_bytes: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    checksum_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
