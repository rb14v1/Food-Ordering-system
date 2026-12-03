from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import get_current_user
from app.database.mongodb import get_database
from app.schemas.user import AddressCreate, UserOut, UserProfileUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["User Profile & Addresses"])


@router.get("/me", response_model=UserOut, summary="Get current user profile and addresses")
async def get_profile(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> UserOut:
    user = await UserService(db).get_profile(current_user["id"])
    return UserOut(**user)


@router.put("/me", response_model=UserOut, summary="Update current user profile")
async def update_profile(
    payload: UserProfileUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> UserOut:
    user = await UserService(db).update_profile(current_user["id"], payload)
    return UserOut(**user)


@router.post(
    "/me/addresses",
    response_model=UserOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add a delivery address",
)
async def add_address(
    payload: AddressCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> UserOut:
    user = await UserService(db).add_address(current_user["id"], payload)
    return UserOut(**user)


@router.delete(
    "/me/addresses/{address_id}",
    response_model=UserOut,
    summary="Delete a delivery address",
)
async def delete_address(
    address_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> UserOut:
    user = await UserService(db).delete_address(current_user["id"], address_id)
    return UserOut(**user)
