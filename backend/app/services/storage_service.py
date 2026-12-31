import os
import re
import uuid
from pathlib import Path
from typing import Tuple

import boto3
from botocore.client import Config

from app.core.config import settings
from app.core.exceptions import AppError

ALLOWED_MIME_BY_EXT = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".pdf": "application/pdf",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".zip": "application/zip",
}

MAX_SIZE_BY_EXT = {
    ".jpg": 10 * 1024 * 1024,
    ".jpeg": 10 * 1024 * 1024,
    ".png": 10 * 1024 * 1024,
    ".webp": 10 * 1024 * 1024,
    ".pdf": 50 * 1024 * 1024,
    ".zip": 100 * 1024 * 1024,
    ".mp4": 2 * 1024 * 1024 * 1024,
    ".mov": 2 * 1024 * 1024 * 1024,
}


def matches_magic_bytes(ext: str, data: bytes) -> bool:
    ext = ext.lower()
    if len(data) < 4:
        return False
    if ext in (".jpg", ".jpeg"):
        return data[:3] == b"\xff\xd8\xff"
    if ext == ".png":
        return data[:8] == b"\x89PNG\r\n\x1a\n"
    if ext == ".webp":
        return len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP"
    if ext == ".pdf":
        return data[:5] == b"%PDF-"
    if ext == ".zip":
        return data[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08")
    if ext in (".mp4", ".mov"):
        return len(data) >= 8 and (data[4:8] in (b"ftyp", b"moov", b"mdat", b"free", b"wide"))
    return False


def sanitize_filename(filename: str) -> str:
    base = os.path.basename(filename or "file")
    return re.sub(r"[^A-Za-z0-9._-]", "_", base)[:180]


def validate_upload(filename: str, data: bytes) -> Tuple[str, str]:
    safe = sanitize_filename(filename)
    ext = Path(safe).suffix.lower()
    if ext not in ALLOWED_MIME_BY_EXT:
        raise AppError("ERR_INVALID_FILE_SIGNATURE", f"Unsupported file extension: {ext}", status_code=400)
    if len(data) > MAX_SIZE_BY_EXT[ext]:
        raise AppError("FILE_TOO_LARGE", f"File exceeds max allowed size for {ext}", status_code=413)
    if not matches_magic_bytes(ext, data):
        raise AppError("ERR_INVALID_FILE_SIGNATURE", "File contents do not match declared file extension", status_code=400)
    return safe, ALLOWED_MIME_BY_EXT[ext]


def _s3_client():
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.MINIO_ACCESS_KEY,
        aws_secret_access_key=settings.MINIO_SECRET_KEY,
        region_name=settings.S3_REGION,
        config=Config(signature_version="s3v4"),
    )


def ensure_bucket_exists() -> bool:
    try:
        s3 = _s3_client()
        buckets = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
        if settings.S3_BUCKET not in buckets:
            s3.create_bucket(Bucket=settings.S3_BUCKET)
        return True
    except Exception:
        return False


def put_object_bytes(object_key: str, data: bytes, content_type: str = "application/octet-stream") -> str:
    # Always persist locally for fast fallback & testability
    local_path = Path(settings.LOCAL_STORAGE_DIR) / object_key
    local_path.parent.mkdir(parents=True, exist_ok=True)
    local_path.write_bytes(data)

    # Best-effort sync to MinIO/S3
    try:
        ensure_bucket_exists()
        s3 = _s3_client()
        s3.put_object(Bucket=settings.S3_BUCKET, Key=object_key, Body=data, ContentType=content_type)
    except Exception:
        pass
    return object_key


def get_object_bytes(object_key: str) -> bytes | None:
    local_path = Path(settings.LOCAL_STORAGE_DIR) / object_key
    if local_path.exists():
        return local_path.read_bytes()
    try:
        s3 = _s3_client()
        obj = s3.get_object(Bucket=settings.S3_BUCKET, Key=object_key)
        return obj["Body"].read()
    except Exception:
        return None


def generate_presigned_url(object_key: str, expires_seconds: int = 900) -> str:
    try:
        s3 = boto3.client(
            "s3",
            endpoint_url=settings.S3_PUBLIC_ENDPOINT_URL,
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            region_name=settings.S3_REGION,
            config=Config(signature_version="s3v4"),
        )
        return s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": settings.S3_BUCKET, "Key": object_key},
            ExpiresIn=expires_seconds,
        )
    except Exception:
        return f"/api/v1/attachments/local/{object_key}?exp={expires_seconds}"


def build_object_key(prefix: str, filename: str) -> str:
    safe = sanitize_filename(filename)
    return f"{prefix}/{uuid.uuid4().hex}_{safe}"
