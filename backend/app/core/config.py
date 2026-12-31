from functools import lru_cache
from decimal import Decimal
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_ENV: str = "development"
    APP_NAME: str = "ICT BMC Digital Academy ELMS"
    APP_TIMEZONE: str = "Asia/Phnom_Penh"

    DATABASE_URL: str = "postgresql+asyncpg://elms_user:elms_strong_password_2026@postgres:5432/elms"
    REDIS_URL: str = "redis://:elms_redis_password_2026@redis:6379/0"

    S3_ENDPOINT_URL: str = "http://minio:9000"
    S3_PUBLIC_ENDPOINT_URL: str = "http://localhost:9010"
    S3_BUCKET: str = "elms-media"
    S3_REGION: str = "ap-southeast-1"
    MINIO_ACCESS_KEY: str = "elms_minio_admin"
    MINIO_SECRET_KEY: str = "elms_minio_secret_2026"
    LOCAL_STORAGE_DIR: str = "/app/local_storage"
    BACKUP_DIR: str = "/backups"

    JWT_SECRET_KEY: str = "8f2a9c4d1e7b3a5f6082c4e6d9a1b3c5e7f90123456789abcdef0123456789ab"
    JWT_REFRESH_SECRET_KEY: str = "1a3c5e7f902468ace13579bdf02468ace13579bdf02468ace13579bdf02468ac"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TTL_MINS: int = 15
    JWT_REFRESH_TTL_DAYS: int = 7
    FIELD_ENCRYPTION_KEY: str = "MDEyMzQ1Njc4OWFiY2RlZjAxMjM0NTY3ODlhYmNkZWY="
    HLS_SIGNING_SECRET: str = "elms-hls-local-signing-secret-2026-ictbmc"

    VIDEO_ADAPTER: str = "local_minio"  # local_minio | cloudflare_stream | bunny_net
    SIGNED_URL_TTL_SECS: int = 900
    CLOUDFLARE_ACCOUNT_ID: str = ""
    CLOUDFLARE_STREAM_TOKEN: str = ""
    BUNNY_LIBRARY_ID: str = ""
    BUNNY_API_KEY: str = ""
    BUNNY_CDN_HOSTNAME: str = ""

    KHQR_MODE: str = "sandbox"  # sandbox | production
    BAKONG_MERCHANT_ID: str = "ICTBMCDIGITAL"
    BAKONG_MERCHANT_NAME: str = "ICT BMC Digital Academy"
    BAKONG_MERCHANT_CITY: str = "Phnom Penh"
    BAKONG_WEBHOOK_SECRET: str = "elms-khqr-webhook-secret-2026"

    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_BOT_USERNAME: str = "ICTBMCAcademyBot"
    TELEGRAM_WEBHOOK_SECRET: str = "elms-telegram-webhook-secret-2026"
    TELEGRAM_MINI_APP_URL: str = "http://localhost:8080/km/my-learning"

    DEFAULT_LOCALE: str = "km"
    DEFAULT_EXCHANGE_RATE_KHR: Decimal = Decimal("4100")
    VIDEO_COMPLETE_THRESHOLD_PCT: Decimal = Decimal("90.00")
    STREAK_REMINDER_HOUR_LOCAL: int = 19

    PUBLIC_WEB_URL: str = "http://localhost:8080"
    ADMIN_WEB_URL: str = "http://localhost:8081"
    CORS_ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:3001,http://localhost:8080,http://localhost:8081"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.CORS_ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
