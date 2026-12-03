from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import get_current_user
from app.database.mongodb import get_database
from app.schemas.auth import (
    AuthUserOut,
    LoginRequest,
    RefreshTokenRequest,
    RegisterRequest,
    TokenResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=AuthUserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer or restaurant admin",
)
async def register(
    payload: RegisterRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> AuthUserOut:
    user = await AuthService(db).register(payload)
    return AuthUserOut(**user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Authenticate user and return JWT access & refresh tokens",
)
async def login(
    payload: LoginRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> TokenResponse:
    return await AuthService(db).login(payload)


@router.post(
    "/refresh",
    response_model=TokenResponse,
    summary="Issue new access and refresh tokens",
)
async def refresh_token(
    payload: RefreshTokenRequest,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> TokenResponse:
    return await AuthService(db).refresh(payload.refresh_token)


@router.get(
    "/me",
    response_model=AuthUserOut,
    summary="Get currently authenticated user summary",
)
async def me(current_user: dict = Depends(get_current_user)) -> AuthUserOut:
    return AuthUserOut(**current_user)
