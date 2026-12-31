import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import time
from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import parse_qsl
from zoneinfo import ZoneInfo

import jwt
import pyotp
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from app.core.config import settings

ph = PasswordHasher(time_cost=2, memory_cost=65536, parallelism=1)
PHNOM_PENH = ZoneInfo(settings.APP_TIMEZONE)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def today_local():
    return utcnow().astimezone(PHNOM_PENH).date()


def normalize_cambodian_phone(phone: str | None) -> str | None:
    if not phone:
        return None
    cleaned = re.sub(r"[\s\-().]", "", phone.strip())
    if cleaned.startswith("+855"):
        digits = cleaned[4:]
    elif cleaned.startswith("855"):
        digits = cleaned[3:]
    elif cleaned.startswith("0"):
        digits = cleaned[1:]
    else:
        digits = cleaned
    if not digits.isdigit() or not (8 <= len(digits) <= 9):
        return None
    return f"+855{digits}"


def hash_password(password: str) -> str:
    return ph.hash(password)


def verify_password(password: str, hashed: str | None) -> bool:
    if not hashed:
        return False
    try:
        return ph.verify(hashed, password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _encryption_key() -> bytes:
    raw = settings.FIELD_ENCRYPTION_KEY.encode("utf-8")
    try:
        decoded = base64.b64decode(raw)
        if len(decoded) == 32:
            return decoded
    except Exception:
        pass
    return hashlib.sha256(raw).digest()


def encrypt_field(plaintext: str) -> bytes:
    aes = AESGCM(_encryption_key())
    nonce = os.urandom(12)
    ct = aes.encrypt(nonce, plaintext.encode("utf-8"), None)
    return nonce + ct


def decrypt_field(blob: bytes | None) -> str | None:
    if not blob or len(blob) < 13:
        return None
    aes = AESGCM(_encryption_key())
    nonce, ct = blob[:12], blob[12:]
    return aes.decrypt(nonce, ct, None).decode("utf-8")


def create_access_token(user_id: str, role: str, email: str, rbac_roles: list[str] | None = None, mfa_verified: bool = True) -> str:
    now = utcnow()
    payload = {
        "sub": str(user_id),
        "role": role,
        "email": email,
        "roles": rbac_roles or [],
        "mfa": mfa_verified,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.JWT_ACCESS_TTL_MINS)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_mfa_challenge_token(user_id: str) -> str:
    now = utcnow()
    payload = {
        "sub": str(user_id),
        "type": "mfa_challenge",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=5)).timestamp()),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> dict[str, Any]:
    return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])


def generate_refresh_token() -> tuple[str, str]:
    raw = secrets.token_urlsafe(48)
    return raw, sha256_hex(raw)


def generate_totp_secret() -> str:
    return pyotp.random_base32()


def verify_totp_code(secret: str, code: str) -> bool:
    if not secret or not code:
        return False
    totp = pyotp.TOTP(secret)
    return totp.verify(code.strip(), valid_window=1)


def totp_uri(secret: str, email: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="ICT BMC ELMS")


def sign_hls_token(lesson_id: str, user_id: str | None, expires_at_ts: int, is_preview: bool = False) -> str:
    payload = f"{lesson_id}:{user_id or 'anon'}:{expires_at_ts}:{1 if is_preview else 0}"
    sig = hmac.new(settings.HLS_SIGNING_SECRET.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
    raw = f"{payload}:{sig}"
    return base64.urlsafe_b64encode(raw.encode("utf-8")).decode("utf-8").rstrip("=")


def verify_hls_token(token: str, lesson_id: str) -> dict[str, Any] | None:
    try:
        padded = token + "=" * (-len(token) % 4)
        decoded = base64.urlsafe_b64decode(padded.encode("utf-8")).decode("utf-8")
        parts = decoded.split(":")
        if len(parts) != 5:
            return None
        tok_lesson, tok_user, exp_str, preview_str, tok_sig = parts
        if tok_lesson != str(lesson_id):
            return None
        payload = f"{tok_lesson}:{tok_user}:{exp_str}:{preview_str}"
        expected = hmac.new(settings.HLS_SIGNING_SECRET.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(tok_sig, expected):
            return None
        exp_ts = int(exp_str)
        if int(time.time()) > exp_ts:
            return None
        return {"lesson_id": tok_lesson, "user_id": None if tok_user == "anon" else tok_user, "exp": exp_ts, "is_preview": preview_str == "1"}
    except Exception:
        return None


def verify_telegram_init_data(init_data: str, bot_token: str | None = None, max_age_secs: int = 300) -> dict[str, Any] | None:
    token = bot_token if bot_token is not None else settings.TELEGRAM_BOT_TOKEN
    if not token or not init_data:
        return None
    pairs = dict(parse_qsl(init_data, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        return None
    auth_date_str = pairs.get("auth_date")
    if not auth_date_str or not auth_date_str.isdigit():
        return None
    if abs(int(time.time()) - int(auth_date_str)) > max_age_secs:
        return None
    data_check_string = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret_key = hmac.new(b"WebAppData", token.encode("utf-8"), hashlib.sha256).digest()
    calc_hash = hmac.new(secret_key, data_check_string.encode("utf-8"), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc_hash, received_hash):
        return None
    user_raw = pairs.get("user")
    user_obj = json.loads(user_raw) if user_raw else {}
    return {"user": user_obj, "auth_date": int(auth_date_str), "query_id": pairs.get("query_id")}


def verify_khqr_webhook_signature(raw_body: bytes, signature: str | None) -> bool:
    if not signature:
        return False
    expected = hmac.new(settings.BAKONG_WEBHOOK_SECRET.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature.strip().lower(), expected.lower()) or hmac.compare_digest(
        signature.strip(), settings.BAKONG_WEBHOOK_SECRET
    )
