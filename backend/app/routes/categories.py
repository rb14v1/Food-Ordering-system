from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.category import CategoryCreate, CategoryOut, CategoryUpdate
from app.services.category_service import CategoryService
from app.utils.common import PaginatedResponse

router = APIRouter(tags=["Food Categories"])


@router.get(
    "/restaurants/{restaurant_id}/categories",
    response_model=PaginatedResponse[CategoryOut],
    summary="List food categories for a restaurant",
)
async def list_categories(
    restaurant_id: str,
    active_only: bool = Query(default=True),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=50, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[CategoryOut]:
    items, total = await CategoryService(db).list_categories(
        restaurant_id=restaurant_id, active_only=active_only, page=page, limit=limit
    )
    return PaginatedResponse.build(
        [CategoryOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.post(
    "/restaurants/{restaurant_id}/categories",
    response_model=CategoryOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a food category (Restaurant Admin / Super Admin)",
)
async def create_category(
    restaurant_id: str,
    payload: CategoryCreate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CategoryOut:
    category = await CategoryService(db).create_category(restaurant_id, current_user, payload)
    return CategoryOut(**category)


@router.patch(
    "/categories/{category_id}",
    response_model=CategoryOut,
    summary="Update a food category",
)
async def update_category(
    category_id: str,
    payload: CategoryUpdate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CategoryOut:
    category = await CategoryService(db).update_category(category_id, current_user, payload)
    return CategoryOut(**category)


@router.delete(
    "/categories/{category_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a food category",
)
async def delete_category(
    category_id: str,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> None:
    await CategoryService(db).delete_category(category_id, current_user)
