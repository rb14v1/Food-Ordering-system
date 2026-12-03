from typing import Any, Dict

from jwt import InvalidTokenError
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.config.settings import get_settings
from app.core.exceptions import ConflictException, ForbiddenException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.enums import UserRole
from app.repositories.base import BaseRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse


class AuthService:
    """Handles user registration, login, and JWT token issuance/refresh."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.users = BaseRepository(db.users)

    async def register(self, payload: RegisterRequest) -> Dict[str, Any]:
        if payload.role == UserRole.SUPER_ADMIN:
            raise ForbiddenException("Cannot self-register as super_admin")

        existing = await self.users.find_one({"email": payload.email.lower()})
        if existing:
            raise ConflictException("An account with this email already exists")

        user_doc = {
            "email": payload.email.lower(),
            "password_hash": hash_password(payload.password),
            "full_name": payload.full_name,
            "phone": payload.phone,
            "role": payload.role.value,
            "is_active": True,
            "addresses": [],
        }
        return await self.users.insert_one(user_doc)

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.users.find_one({"email": payload.email.lower()})
        if not user or not verify_password(payload.password, user["password_hash"]):
            raise UnauthorizedException("Invalid email or password")

        if not user.get("is_active", True):
            raise ForbiddenException("User account is deactivated")

        settings = get_settings()
        role = UserRole(user["role"])
        access_token = create_access_token(subject=user["id"], role=role.value)
        refresh_token = create_refresh_token(subject=user["id"], role=role.value)

        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in_minutes=settings.access_token_expire_minutes,
            role=role,
        )

    async def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except InvalidTokenError as exc:
            raise UnauthorizedException("Invalid or expired refresh token") from exc

        if payload.get("type") != "refresh":
            raise UnauthorizedException("Invalid token type")

        user_id = payload.get("sub")
        user = await self.users.find_by_id(user_id) if user_id else None
        if not user or not user.get("is_active", True):
            raise UnauthorizedException("User not found or inactive")

        settings = get_settings()
        role = UserRole(user["role"])
        return TokenResponse(
            access_token=create_access_token(subject=user["id"], role=role.value),
            refresh_token=create_refresh_token(subject=user["id"], role=role.value),
            expires_in_minutes=settings.access_token_expire_minutes,
            role=role,
        )
