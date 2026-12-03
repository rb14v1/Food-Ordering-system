from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.food_item import FoodItemCreate, FoodItemOut, FoodItemUpdate
from app.services.food_item_service import FoodItemService
from app.utils.common import PaginatedResponse

router = APIRouter(tags=["Food Items"])


@router.get(
    "/food-items",
    response_model=PaginatedResponse[FoodItemOut],
    summary="Search and filter food items across restaurants",
)
async def search_food_items(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    restaurant_id: Optional[str] = Query(default=None),
    category_id: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None, max_length=100),
    min_price_cents: Optional[int] = Query(default=None, ge=0),
    max_price_cents: Optional[int] = Query(default=None, ge=0),
    is_veg: Optional[bool] = Query(default=None),
    available_only: bool = Query(default=True),
    sort_by: str = Query(default="created_at"),
    sort_order: str = Query(default="desc"),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[FoodItemOut]:
    items, total = await FoodItemService(db).search_items(
        page=page,
        limit=limit,
        restaurant_id=restaurant_id,
        category_id=category_id,
        search=search,
        min_price_cents=min_price_cents,
        max_price_cents=max_price_cents,
        is_veg=is_veg,
        available_only=available_only,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    return PaginatedResponse.build(
        [FoodItemOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.get(
    "/food-items/{item_id}",
    response_model=FoodItemOut,
    summary="Get food item details",
)
async def get_food_item(
    item_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> FoodItemOut:
    item = await FoodItemService(db).get_item(item_id)
    return FoodItemOut(**item)


@router.post(
    "/restaurants/{restaurant_id}/food-items",
    response_model=FoodItemOut,
    status_code=status.HTTP_201_CREATED,
    summary="Add a new food item to a restaurant menu",
)
async def create_food_item(
    restaurant_id: str,
    payload: FoodItemCreate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> FoodItemOut:
    item = await FoodItemService(db).create_item(restaurant_id, current_user, payload)
    return FoodItemOut(**item)


@router.patch(
    "/food-items/{item_id}",
    response_model=FoodItemOut,
    summary="Update a food item",
)
async def update_food_item(
    item_id: str,
    payload: FoodItemUpdate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> FoodItemOut:
    item = await FoodItemService(db).update_item(item_id, current_user, payload)
    return FoodItemOut(**item)


@router.delete(
    "/food-items/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a food item",
)
async def delete_food_item(
    item_id: str,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> None:
    await FoodItemService(db).delete_item(item_id, current_user)
