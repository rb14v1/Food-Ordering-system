from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.restaurant import RestaurantCreate, RestaurantOut, RestaurantUpdate
from app.services.restaurant_service import RestaurantService
from app.utils.common import PaginatedResponse

router = APIRouter(prefix="/restaurants", tags=["Restaurants"])


@router.get(
    "",
    response_model=PaginatedResponse[RestaurantOut],
    summary="Browse approved restaurants with search, filters, and pagination",
)
async def list_restaurants(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    search: Optional[str] = Query(default=None, max_length=100),
    cuisine: Optional[str] = Query(default=None, max_length=50),
    city: Optional[str] = Query(default=None, max_length=50),
    is_open: Optional[bool] = Query(default=None),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[RestaurantOut]:
    items, total = await RestaurantService(db).list_public_restaurants(
        page=page, limit=limit, search=search, cuisine=cuisine, city=city, is_open=is_open
    )
    return PaginatedResponse.build(
        [RestaurantOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.post(
    "",
    response_model=RestaurantOut,
    status_code=status.HTTP_201_CREATED,
    summary="Register a restaurant profile (Restaurant Admin)",
)
async def create_restaurant(
    payload: RestaurantCreate,
    current_user: dict = Depends(require_roles(UserRole.RESTAURANT_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantOut:
    restaurant = await RestaurantService(db).create_restaurant(current_user["id"], payload)
    return RestaurantOut(**restaurant)


@router.get(
    "/me",
    response_model=RestaurantOut,
    summary="Get the authenticated Restaurant Admin's own restaurant",
)
async def get_my_restaurant(
    current_user: dict = Depends(require_roles(UserRole.RESTAURANT_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantOut:
    restaurant = await RestaurantService(db).get_owned_restaurant(current_user["id"])
    return RestaurantOut(**restaurant)


@router.get(
    "/{restaurant_id}",
    response_model=RestaurantOut,
    summary="Get public details for an approved restaurant",
)
async def get_restaurant(
    restaurant_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantOut:
    restaurant = await RestaurantService(db).get_public_restaurant(restaurant_id)
    return RestaurantOut(**restaurant)


@router.patch(
    "/{restaurant_id}",
    response_model=RestaurantOut,
    summary="Update restaurant profile (Owner or Super Admin)",
)
async def update_restaurant(
    restaurant_id: str,
    payload: RestaurantUpdate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantOut:
    restaurant = await RestaurantService(db).update_restaurant(
        restaurant_id, current_user, payload
    )
    return RestaurantOut(**restaurant)
