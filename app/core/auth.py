from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from enum import Enum


class Role(str, Enum):
    GOV_ADMIN = "gov_admin"
    STAFF_OPERATOR = "staff_operator"
    PUBLIC_USER = "public_user"
    PARTNER_USER = "partner_user"
    SYSTEM = "system"


class CurrentUser(BaseModel):
    id: int
    role: Role
    org_id: int | None = None
    locale: str = "ms"


# 仅用于骨架验证；生产环境应替换为 MyDigital ID / OAuth2 / 政府统一身份认证
security = HTTPBearer(auto_error=False)

TOKEN_MAP = {
    "gov-admin-token": CurrentUser(id=1, role=Role.GOV_ADMIN, org_id=1, locale="ms"),
    "staff-token": CurrentUser(id=2, role=Role.STAFF_OPERATOR, org_id=2, locale="ms"),
    "public-token": CurrentUser(id=3, role=Role.PUBLIC_USER, locale="ms"),
    "partner-token": CurrentUser(id=4, role=Role.PARTNER_USER, org_id=3, locale="ms"),
    "system-token": CurrentUser(id=0, role=Role.SYSTEM, locale="ms"),
}


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> CurrentUser:
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )
    user = TOKEN_MAP.get(credentials.credentials)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
        )
    return user


def require_role(*roles: Role):
    def _get_user(
        credentials: HTTPAuthorizationCredentials = Depends(security),
    ) -> CurrentUser:
        if not credentials:
            raise HTTPException(status_code=401, detail="Missing authentication token")
        user = TOKEN_MAP.get(credentials.credentials)
        if not user or user.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return user

    return _get_user
