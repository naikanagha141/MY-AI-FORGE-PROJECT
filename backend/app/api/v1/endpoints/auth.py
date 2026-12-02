"""Authentication endpoints: register, login, refresh, current user profile."""

from __future__ import annotations

import re
import uuid
from datetime import UTC, datetime, timedelta

import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.core.database import get_db_session
from app.core.deps import CurrentUserContext, get_current_user
from app.core.rbac import ROLE_PERMISSIONS
from app.core.security import create_access_token, decode_token, hash_password, verify_password
from app.models.foundation import AuditLog, Organization, OrganizationMember, Role, User
from app.schemas.domain import LoginRequest, RegisterRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return f"{slug[:60]}-{uuid.uuid4().hex[:6]}" if slug else uuid.uuid4().hex[:12]


def _create_refresh_token(user_id: uuid.UUID, org_id: uuid.UUID, role_key: str) -> str:
    settings = get_settings()
    now = datetime.now(UTC)
    return jwt.encode(
        {
            "sub": str(user_id),
            "org_id": str(org_id),
            "role_key": role_key,
            "type": "refresh",
            "iat": now,
            "exp": now + timedelta(days=settings.refresh_token_expire_days),
        },
        settings.secret_key,
        algorithm=settings.jwt_algorithm,
    )


async def _ensure_system_roles(session: AsyncSession) -> dict[str, Role]:
    existing = (await session.execute(select(Role))).scalars().all()
    by_key = {role.key: role for role in existing}
    for key in ROLE_PERMISSIONS:
        if key not in by_key:
            role = Role(key=key, name=key.replace("_", " ").title(), is_system=True)
            session.add(role)
            by_key[key] = role
    await session.flush()
    return by_key


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    """Register a new user and initial organization with Org Admin role."""
    existing_user = (
        await session.execute(select(User).where(User.email == payload.email.lower()))
    ).scalar_one_or_none()
    if existing_user is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already registered.")

    roles = await _ensure_system_roles(session)
    admin_role = roles["org_admin"]

    org = Organization(name=payload.organization_name, slug=_slugify(payload.organization_name))
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        password_hash=hash_password(payload.password),
        is_verified=True,
    )
    session.add_all([org, user])
    await session.flush()

    membership = OrganizationMember(organization_id=org.id, user_id=user.id, role_id=admin_role.id)
    session.add(membership)
    session.add(
        AuditLog(
            organization_id=org.id,
            actor_user_id=user.id,
            action="USER_REGISTERED",
            resource_type="User",
            resource_id=str(user.id),
            details={"email": user.email},
        )
    )
    await session.commit()

    access = create_access_token(
        str(user.id),
        extra_claims={"org_id": str(org.id), "role_key": admin_role.key, "email": user.email},
    )
    refresh = _create_refresh_token(user.id, org.id, admin_role.key)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        user_id=user.id,
        organization_id=org.id,
        role_key=admin_role.key,
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    session: AsyncSession = Depends(get_db_session),
) -> TokenResponse:
    """Authenticate user with Argon2id password verification."""
    user = (
        await session.execute(select(User).where(User.email == payload.email.lower()))
    ).scalar_one_or_none()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials.")

    membership_row = (
        await session.execute(
            select(OrganizationMember, Role)
            .join(Role, OrganizationMember.role_id == Role.id)
            .where(OrganizationMember.user_id == user.id)
        )
    ).first()
    if membership_row is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="No organization membership.")

    membership, role = membership_row
    access = create_access_token(
        str(user.id),
        extra_claims={
            "org_id": str(membership.organization_id),
            "role_key": role.key,
            "email": user.email,
        },
    )
    refresh = _create_refresh_token(user.id, membership.organization_id, role.key)
    return TokenResponse(
        access_token=access,
        refresh_token=refresh,
        user_id=user.id,
        organization_id=membership.organization_id,
        role_key=role.key,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(refresh_token: str) -> TokenResponse:
    """Rotate refresh and access tokens."""
    try:
        data = decode_token(refresh_token)
        if data.get("type") != "refresh":
            raise ValueError("Invalid token type")
        user_id = uuid.UUID(str(data["sub"]))
        org_id = uuid.UUID(str(data["org_id"]))
        role_key = str(data["role_key"])
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token.") from exc

    access = create_access_token(str(user_id), extra_claims={"org_id": str(org_id), "role_key": role_key})
    new_refresh = _create_refresh_token(user_id, org_id, role_key)
    return TokenResponse(
        access_token=access,
        refresh_token=new_refresh,
        user_id=user_id,
        organization_id=org_id,
        role_key=role_key,
    )


@router.get("/me")
async def get_me(user: CurrentUserContext = Depends(get_current_user)) -> dict[str, str]:
    """Return authenticated user identity and role."""
    return {
        "user_id": str(user.user_id),
        "organization_id": str(user.organization_id),
        "role_key": user.role_key,
        "email": user.email,
    }
