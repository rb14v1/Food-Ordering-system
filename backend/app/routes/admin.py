from typing import Optional

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import OrderStatus, RestaurantStatus, UserRole
from app.schemas.admin import (
    RestaurantAnalyticsOut,
    SuperAdminAnalyticsOut,
    UserStatusUpdate,
)
from app.schemas.order import OrderOut
from app.schemas.restaurant import RestaurantOut, RestaurantStatusUpdate
from app.schemas.user import UserOut
from app.services.admin_service import AdminService
from app.utils.common import PaginatedResponse

router = APIRouter(prefix="/admin", tags=["Admin Dashboards"])


@router.get(
    "/restaurant/analytics",
    response_model=RestaurantAnalyticsOut,
    summary="Get revenue and order analytics for the authenticated Restaurant Admin",
)
async def get_restaurant_analytics(
    current_user: dict = Depends(require_roles(UserRole.RESTAURANT_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantAnalyticsOut:
    return await AdminService(db).get_restaurant_analytics(current_user["id"])


@router.get(
    "/super/analytics",
    response_model=SuperAdminAnalyticsOut,
    summary="Get platform-wide GMV, user, restaurant, and order metrics",
)
async def get_super_admin_analytics(
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> SuperAdminAnalyticsOut:
    return await AdminService(db).get_super_admin_analytics()


@router.get(
    "/super/restaurants",
    response_model=PaginatedResponse[RestaurantOut],
    summary="List all restaurants across all statuses (Super Admin)",
)
async def list_all_restaurants(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[RestaurantStatus] = Query(default=None, alias="status"),
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[RestaurantOut]:
    items, total = await AdminService(db).list_all_restaurants(
        page=page, limit=limit, status=status_filter
    )
    return PaginatedResponse.build(
        [RestaurantOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.patch(
    "/super/restaurants/{restaurant_id}/status",
    response_model=RestaurantOut,
    summary="Approve or suspend a restaurant (Super Admin)",
)
async def update_restaurant_status(
    restaurant_id: str,
    payload: RestaurantStatusUpdate,
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> RestaurantOut:
    restaurant = await AdminService(db).update_restaurant_status(
        restaurant_id, payload.status
    )
    return RestaurantOut(**restaurant)


@router.get(
    "/super/users",
    response_model=PaginatedResponse[UserOut],
    summary="List and search all platform users (Super Admin)",
)
async def list_all_users(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    role: Optional[UserRole] = Query(default=None),
    search: Optional[str] = Query(default=None, max_length=100),
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[UserOut]:
    items, total = await AdminService(db).list_all_users(
        page=page, limit=limit, role=role, search=search
    )
    return PaginatedResponse.build(
        [UserOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.patch(
    "/super/users/{user_id}/status",
    response_model=UserOut,
    summary="Activate or deactivate a user account (Super Admin)",
)
async def update_user_status(
    user_id: str,
    payload: UserStatusUpdate,
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> UserOut:
    user = await AdminService(db).update_user_status(user_id, payload.is_active)
    return UserOut(**user)


@router.get(
    "/super/orders",
    response_model=PaginatedResponse[OrderOut],
    summary="Monitor all platform orders (Super Admin)",
)
async def list_all_orders(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[OrderStatus] = Query(default=None, alias="status"),
    current_user: dict = Depends(require_roles(UserRole.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[OrderOut]:
    items, total = await AdminService(db).list_all_orders(
        page=page, limit=limit, status=status_filter
    )
    return PaginatedResponse.build(
        [OrderOut(**item) for item in items], total=total, page=page, limit=limit
    )
