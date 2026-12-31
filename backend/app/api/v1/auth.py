import uuid
from datetime import timedelta
from fastapi import APIRouter, Depends, Request, Response
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import Principal, _load_permissions_for_user, get_current_user
from app.core.exceptions import AppError, conflict, unauthorized, unprocessable
from app.core.security import (
    create_access_token, create_mfa_challenge_token, decode_token, decrypt_field,
    encrypt_field, generate_refresh_token, generate_totp_secret, hash_password,
    normalize_cambodian_phone, sha256_hex, totp_uri, utcnow, verify_password,
    verify_telegram_init_data, verify_totp_code,
)
from app.models.comms_rpt import TelegramLink
from app.models.iam import LoginAttempt, RefreshToken, Role, User, UserRole, UserSession
from app.models.learning import StudentProfile
from app.services.audit_service import write_audit_log

router = APIRouter(prefix="/auth", tags=["Authentication"])


class LoginReq(BaseModel):
    email: EmailStr
    password: str
    client_app: str = "web"


class RegisterReq(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: EmailStr
    phone: str | None = None
    password: str = Field(min_length=8, max_length=128)
    preferred_locale: str = "km"


class TelegramLoginReq(BaseModel):
    init_data: str


class MfaVerifyReq(BaseModel):
    challenge_token: str
    code: str


class RefreshReq(BaseModel):
    refresh_token: str | None = None


class PasswordChangeReq(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class ProfileUpdateReq(BaseModel):
    full_name: str | None = None
    phone: str | None = None
    preferred_locale: str | None = None
    reminders_opt_in: bool | None = None


async def _issue_session_tokens(
    db: AsyncSession,
    user: User,
    client_app: str,
    ip: str | None,
    ua: str | None,
    response: Response,
) -> dict:
    role_codes, perms, scope = await _load_permissions_for_user(db, user)
    now = utcnow()
    sess = UserSession(
        user_id=user.id,
        client_app=client_app if client_app in ("web", "admin", "telegram_mini_app") else "web",
        ip_address=ip,
        user_agent=(ua or "")[:380],
        expires_at=now + timedelta(days=settings.JWT_REFRESH_TTL_DAYS),
    )
    db.add(sess)
    await db.flush()

    raw_rt, hash_rt = generate_refresh_token()
    family_id = uuid.uuid4()
    db.add(
        RefreshToken(
            session_id=sess.id,
            token_hash=hash_rt,
            family_id=family_id,
            expires_at=now + timedelta(days=settings.JWT_REFRESH_TTL_DAYS),
        )
    )
    access = create_access_token(str(user.id), user.role, user.email, rbac_roles=role_codes)
    user.last_login_at = now
    user.failed_login_count = 0
    user.locked_until = None
    await write_audit_log(db, "auth.login", user_id=user.id, entity_type="users", entity_id=user.id, after_json={"client": client_app}, ip_address=ip)
    await db.commit()

    response.set_cookie(
        key="elms_refresh",
        value=raw_rt,
        httponly=True,
        samesite="lax",
        max_age=settings.JWT_REFRESH_TTL_DAYS * 86400,
    )
    return {
        "access_token": access,
        "refresh_token": raw_rt,
        "token_type": "bearer",
        "expires_in": settings.JWT_ACCESS_TTL_MINS * 60,
        "user": {
            "id": str(user.id),
            "full_name": user.full_name,
            "email": user.email,
            "phone": user.phone,
            "role": user.role,
            "rbac_roles": role_codes,
            "permissions": {m: "".join(sorted(a)) for m, a in sorted(perms.items())},
            "record_scope": scope,
            "preferred_locale": user.preferred_locale,
            "streak_days": user.streak_days,
            "mfa_enabled": user.mfa_enabled,
            "telegram_linked": bool(user.telegram_user_id),
        },
    }


@router.post("/register", status_code=201)
async def register(body: RegisterReq, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    dup = await db.execute(select(User).where(User.email == email))
    if dup.scalar_one_or_none():
        raise conflict("DUPLICATE_EMAIL", "An account with this email already exists")

    phone = normalize_cambodian_phone(body.phone) if body.phone else None
    if body.phone and not phone:
        raise unprocessable("INVALID_PHONE", "Invalid Cambodian phone format")
    if phone:
        pdup = await db.execute(select(User).where(User.phone == phone))
        if pdup.scalar_one_or_none():
            raise conflict("DUPLICATE_PHONE", "An account with this phone number already exists")

    locale = body.preferred_locale if body.preferred_locale in ("en", "km") else "km"
    user = User(
        full_name=body.full_name.strip(),
        email=email,
        phone=phone,
        hashed_password=hash_password(body.password),
        role="student",
        preferred_locale=locale,
        is_active=True,
    )
    db.add(user)
    await db.flush()

    st_role = (await db.execute(select(Role).where(Role.code == "ST"))).scalar_one_or_none()
    if st_role:
        db.add(UserRole(user_id=user.id, role_id=st_role.id, record_scope="own"))
    db.add(StudentProfile(user_id=user.id, reminders_opt_in=True))
    await db.flush()

    return await _issue_session_tokens(db, user, "web", request.client.host if request.client else None, request.headers.get("user-agent"), response)


@router.post("/login")
async def login(body: LoginReq, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    email = body.email.strip().lower()
    ip = request.client.host if request.client else None
    res = await db.execute(select(User).where(User.email == email))
    user = res.scalar_one_or_none()
    now = utcnow()

    if user and user.locked_until:
        lu = user.locked_until if user.locked_until.tzinfo else user.locked_until.replace(tzinfo=now.tzinfo)
        if lu > now:
            db.add(LoginAttempt(email=email, channel="password", ip_address=ip, succeeded=False, failure_reason="locked"))
            await db.commit()
            raise AppError("ACCOUNT_LOCKED", "Account temporarily locked due to repeated failed attempts", status_code=423)

    if not user or not user.is_active or not verify_password(body.password, user.hashed_password):
        if user:
            user.failed_login_count = (user.failed_login_count or 0) + 1
            if user.failed_login_count >= 5:
                user.locked_until = now + timedelta(minutes=15)
        db.add(LoginAttempt(email=email, channel="password", ip_address=ip, succeeded=False, failure_reason="invalid_credentials"))
        await db.commit()
        raise unauthorized("AUTH_INVALID_CREDENTIALS", "Invalid email or password")

    db.add(LoginAttempt(email=email, channel="password", ip_address=ip, succeeded=True))
    if user.mfa_enabled:
        await db.commit()
        return {"mfa_required": True, "challenge_token": create_mfa_challenge_token(str(user.id))}

    return await _issue_session_tokens(db, user, body.client_app, ip, request.headers.get("user-agent"), response)


@router.post("/mfa-verify")
async def mfa_verify(body: MfaVerifyReq, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    try:
        payload = decode_token(body.challenge_token)
        if payload.get("type") != "mfa_challenge":
            raise ValueError("wrong type")
        uid = uuid.UUID(payload["sub"])
    except Exception:
        raise unauthorized("TOKEN_INVALID", "Invalid or expired MFA challenge")

    user = (await db.execute(select(User).where(User.id == uid))).scalar_one_or_none()
    secret = decrypt_field(user.mfa_secret_encrypted) if user else None
    if not user or not secret or not verify_totp_code(secret, body.code):
        raise unauthorized("INVALID_MFA_CODE", "Invalid authenticator code")
    return await _issue_session_tokens(db, user, "admin", request.client.host if request.client else None, request.headers.get("user-agent"), response)


@router.post("/telegram-login")
async def telegram_login(body: TelegramLoginReq, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    verified = verify_telegram_init_data(body.init_data)
    if not verified:
        raise unauthorized("INVALID_TELEGRAM_SIGNATURE", "Invalid or expired Telegram Mini App initData")

    tg_user = verified.get("user") or {}
    tg_id = tg_user.get("id")
    if not tg_id:
        raise unauthorized("INVALID_TELEGRAM_SIGNATURE", "Missing Telegram user payload")

    u_res = await db.execute(select(User).where(User.telegram_user_id == int(tg_id)))
    user = u_res.scalar_one_or_none()
    if not user:
        full_name = " ".join(filter(None, [tg_user.get("first_name"), tg_user.get("last_name")])) or f"Telegram {tg_id}"
        user = User(
            full_name=full_name[:150],
            email=f"tg_{tg_id}@telegram.elms.local",
            role="student",
            telegram_user_id=int(tg_id),
            preferred_locale="km" if (tg_user.get("language_code") or "").startswith("km") else "en",
            is_active=True,
        )
        db.add(user)
        await db.flush()
        st_role = (await db.execute(select(Role).where(Role.code == "ST"))).scalar_one_or_none()
        if st_role:
            db.add(UserRole(user_id=user.id, role_id=st_role.id, record_scope="own"))
        db.add(StudentProfile(user_id=user.id, reminders_opt_in=True))
        db.add(TelegramLink(user_id=user.id, telegram_user_id=int(tg_id), chat_id=int(tg_id), username=tg_user.get("username"), is_active=True))
        await db.flush()

    return await _issue_session_tokens(db, user, "telegram_mini_app", request.client.host if request.client else None, request.headers.get("user-agent"), response)


@router.post("/refresh")
async def refresh_tokens(body: RefreshReq, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    raw = body.refresh_token or request.cookies.get("elms_refresh")
    if not raw:
        raise unauthorized("TOKEN_MISSING", "Refresh token required")
    th = sha256_hex(raw)
    res = await db.execute(select(RefreshToken).where(RefreshToken.token_hash == th))
    rt = res.scalar_one_or_none()
    if not rt:
        raise unauthorized("TOKEN_INVALID", "Invalid refresh token")

    now = utcnow()
    if rt.rotated_at is not None:
        # Reuse detected: revoke entire family & session
        await db.execute(update(UserSession).where(UserSession.id == rt.session_id).values(revoked_at=now))
        await db.commit()
        raise unauthorized("TOKEN_REUSED", "Refresh token reuse detected; session revoked")

    sess = (await db.execute(select(UserSession).where(UserSession.id == rt.session_id))).scalar_one_or_none()
    if not sess or sess.revoked_at is not None:
        raise unauthorized("SESSION_REVOKED", "Session has been revoked")

    rt.rotated_at = now
    new_raw, new_hash = generate_refresh_token()
    db.add(RefreshToken(session_id=sess.id, token_hash=new_hash, family_id=rt.family_id, expires_at=now + timedelta(days=settings.JWT_REFRESH_TTL_DAYS)))

    user = (await db.execute(select(User).where(User.id == sess.user_id))).scalar_one()
    role_codes, _, _ = await _load_permissions_for_user(db, user)
    access = create_access_token(str(user.id), user.role, user.email, rbac_roles=role_codes)
    await db.commit()

    response.set_cookie(key="elms_refresh", value=new_raw, httponly=True, samesite="lax", max_age=settings.JWT_REFRESH_TTL_DAYS * 86400)
    return {"access_token": access, "refresh_token": new_raw, "token_type": "bearer", "expires_in": settings.JWT_ACCESS_TTL_MINS * 60}


@router.post("/logout")
async def logout(response: Response, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    await db.execute(update(UserSession).where(UserSession.user_id == principal.user_id, UserSession.revoked_at.is_(None)).values(revoked_at=utcnow()))
    await write_audit_log(db, "auth.logout", user_id=principal.user_id, entity_type="users", entity_id=principal.user_id)
    await db.commit()
    response.delete_cookie("elms_refresh")
    return {"status": "ok"}


@router.get("/me")
async def get_me(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    prof = (await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))).scalar_one_or_none()
    return {
        "id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "phone": user.phone,
        "role": user.role,
        "rbac_roles": principal.rbac_roles,
        "permissions": principal.perm_summary(),
        "record_scope": principal.record_scope,
        "preferred_locale": user.preferred_locale,
        "streak_days": user.streak_days,
        "last_study_date": str(user.last_study_date) if user.last_study_date else None,
        "mfa_enabled": user.mfa_enabled,
        "telegram_linked": bool(user.telegram_user_id),
        "reminders_opt_in": prof.reminders_opt_in if prof else True,
    }


@router.patch("/me")
async def update_me(body: ProfileUpdateReq, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    if body.full_name:
        user.full_name = body.full_name.strip()
    if body.preferred_locale in ("en", "km"):
        user.preferred_locale = body.preferred_locale
    if body.phone:
        norm = normalize_cambodian_phone(body.phone)
        if not norm:
            raise unprocessable("INVALID_PHONE", "Invalid Cambodian phone format")
        user.phone = norm
    if body.reminders_opt_in is not None:
        prof = (await db.execute(select(StudentProfile).where(StudentProfile.user_id == user.id))).scalar_one_or_none()
        if prof:
            prof.reminders_opt_in = body.reminders_opt_in
        else:
            db.add(StudentProfile(user_id=user.id, reminders_opt_in=body.reminders_opt_in))
    await db.commit()
    return {"status": "ok", "full_name": user.full_name, "preferred_locale": user.preferred_locale}


@router.post("/change-password")
async def change_password(body: PasswordChangeReq, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    if not verify_password(body.current_password, user.hashed_password):
        raise unauthorized("AUTH_INVALID_CREDENTIALS", "Current password is incorrect")
    user.hashed_password = hash_password(body.new_password)
    await write_audit_log(db, "auth.password_changed", user_id=user.id, entity_type="users", entity_id=user.id)
    await db.commit()
    return {"status": "ok"}


@router.post("/mfa/enrol")
async def enrol_mfa(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    secret = generate_totp_secret()
    user.mfa_secret_encrypted = encrypt_field(secret)
    await db.commit()
    return {"secret": secret, "otpauth_uri": totp_uri(secret, user.email)}


@router.post("/mfa/verify")
async def activate_mfa(code: str, principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    secret = decrypt_field(user.mfa_secret_encrypted)
    if not secret or not verify_totp_code(secret, code):
        raise unprocessable("INVALID_MFA_CODE", "Invalid TOTP verification code")
    user.mfa_enabled = True
    await write_audit_log(db, "auth.mfa_enabled", user_id=user.id, entity_type="users", entity_id=user.id)
    await db.commit()
    return {"mfa_enabled": True}


@router.post("/mfa/disable")
async def disable_mfa(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.id == principal.user_id))).scalar_one()
    user.mfa_enabled = False
    user.mfa_secret_encrypted = None
    await write_audit_log(db, "auth.mfa_disabled", user_id=user.id, entity_type="users", entity_id=user.id)
    await db.commit()
    return {"mfa_enabled": False}


@router.get("/sessions")
async def my_sessions(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(UserSession).where(UserSession.user_id == principal.user_id).order_by(UserSession.created_at.desc()).limit(20))).scalars().all()
    return [{"id": str(s.id), "client_app": s.client_app, "ip_address": s.ip_address, "user_agent": s.user_agent, "created_at": s.created_at.isoformat(), "revoked_at": s.revoked_at.isoformat() if s.revoked_at else None} for s in rows]


@router.get("/login-history")
async def my_login_history(principal: Principal = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(LoginAttempt).where(LoginAttempt.email == principal.email).order_by(LoginAttempt.created_at.desc()).limit(20))).scalars().all()
    return [{"id": str(r.id), "channel": r.channel, "ip_address": r.ip_address, "succeeded": r.succeeded, "failure_reason": r.failure_reason, "created_at": r.created_at.isoformat()} for r in rows]
