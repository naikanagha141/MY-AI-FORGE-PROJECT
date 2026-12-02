"""FastAPI authentication and RBAC dependencies."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError

from app.core.rbac import AuthorizationError, check_permission
from app.core.security import PermissionAction, decode_token

_bearer_scheme = HTTPBearer(auto_error=False)


@dataclass(frozen=True, slots=True)
class CurrentUserContext:
    user_id: UUID
    organization_id: UUID
    role_key: str
    email: str


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
) -> CurrentUserContext:
    """Validate Bearer JWT and return tenant-scoped user context."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token.",
        )
    try:
        payload = decode_token(credentials.credentials)
        if payload.get("type") != "access":
            raise InvalidTokenError("Invalid token type")
        return CurrentUserContext(
            user_id=UUID(str(payload["sub"])),
            organization_id=UUID(str(payload["org_id"])),
            role_key=str(payload["role_key"]),
            email=str(payload.get("email", "")),
        )
    except (InvalidTokenError, KeyError, ValueError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token.",
        ) from exc


def enforce_permission(
    user: CurrentUserContext,
    action: PermissionAction,
    *,
    artifact_status: str | None = None,
) -> None:
    """Enforce RBAC and map AuthorizationError to HTTP 403."""
    try:
        check_permission(
            role_key=user.role_key,
            action=action,
            artifact_status=artifact_status,
        )
    except AuthorizationError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc)) from exc
