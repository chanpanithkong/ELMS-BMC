from dataclasses import dataclass, field
import uuid
from typing import Callable

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.exceptions import forbidden, unauthorized
from app.core.rbac import DEFAULT_RBAC_MATRIX
from app.core.security import decode_token
from app.models.iam import Permission, Role, RolePermission, User, UserRole


@dataclass
class Principal:
    user_id: uuid.UUID
    email: str
    full_name: str
    portal_role: str  # admin | instructor | student
    rbac_roles: list[str] = field(default_factory=list)
    permissions: dict[str, set[str]] = field(default_factory=dict)  # module -> action letters
    record_scope: str = "own"  # all | assigned | own
    preferred_locale: str = "km"
    is_super_admin: bool = False

    def has_perm(self, module: str, action: str) -> bool:
        if self.is_super_admin:
            return True
        return action in self.permissions.get(module, set())

    def perm_summary(self) -> dict[str, str]:
        return {mod: "".join(sorted(acts)) for mod, acts in sorted(self.permissions.items())}


async def _load_permissions_for_user(db: AsyncSession, user: User) -> tuple[list[str], dict[str, set[str]], str]:
    rows = await db.execute(
        select(Role.code, UserRole.record_scope)
        .join(UserRole, UserRole.role_id == Role.id)
        .where(UserRole.user_id == user.id)
    )
    assigned = rows.all()
    role_codes = [r[0] for r in assigned]
    scopes = {r[1] for r in assigned}

    if not role_codes:
        fallback = {"admin": "AD", "instructor": "IN", "student": "ST"}.get(user.role, "ST")
        role_codes = [fallback]
        scopes = {"all" if fallback == "AD" else ("assigned" if fallback == "IN" else "own")}

    perms: dict[str, set[str]] = {}
    db_perms = await db.execute(
        select(Permission.module_code, Permission.action)
        .join(RolePermission, RolePermission.permission_id == Permission.id)
        .join(Role, Role.id == RolePermission.role_id)
        .where(Role.code.in_(role_codes))
    )
    db_perm_rows = db_perms.all()
    if db_perm_rows:
        for mod, act in db_perm_rows:
            perms.setdefault(mod, set()).add(act)
    else:
        for rc in role_codes:
            for mod, acts in DEFAULT_RBAC_MATRIX.get(rc, {}).items():
                perms.setdefault(mod, set()).update(acts)

    scope = "all" if "all" in scopes else ("assigned" if "assigned" in scopes else "own")
    return role_codes, perms, scope


async def get_current_user(request: Request, db: AsyncSession = Depends(get_db)) -> Principal:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        raise unauthorized("AUTH_REQUIRED", "Authentication bearer token required")
    token = auth[7:].strip()
    try:
        payload = decode_token(token)
    except Exception:
        raise unauthorized("TOKEN_INVALID", "Invalid or expired access token")
    if payload.get("type") != "access":
        raise unauthorized("TOKEN_INVALID", "Invalid token type")
    try:
        uid = uuid.UUID(payload["sub"])
    except Exception:
        raise unauthorized("TOKEN_INVALID", "Malformed subject ID")

    res = await db.execute(select(User).where(User.id == uid))
    user = res.scalar_one_or_none()
    if not user or not user.is_active:
        raise unauthorized("USER_INACTIVE", "User account is inactive or missing")

    role_codes, perms, scope = await _load_permissions_for_user(db, user)
    return Principal(
        user_id=user.id,
        email=user.email,
        full_name=user.full_name,
        portal_role=user.role,
        rbac_roles=role_codes,
        permissions=perms,
        record_scope=scope,
        preferred_locale=user.preferred_locale,
        is_super_admin="SA" in role_codes,
    )


async def get_optional_user(request: Request, db: AsyncSession = Depends(get_db)) -> Principal | None:
    auth = request.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    try:
        return await get_current_user(request, db)
    except Exception:
        return None


def require_permission(module: str, action: str) -> Callable:
    async def _checker(principal: Principal = Depends(get_current_user)) -> Principal:
        if not principal.has_perm(module, action):
            raise forbidden("PERMISSION_DENIED", f"Missing permission {module}:{action}")
        return principal

    return _checker


def require_staff(principal: Principal = Depends(get_current_user)) -> Principal:
    if principal.portal_role not in ("admin", "instructor") and not principal.is_super_admin:
        raise forbidden("STAFF_ONLY", "Staff or instructor role required")
    return principal
