from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import get_current_user, require_roles
from app.database.mongodb import get_database
from app.models.enums import OrderStatus, UserRole
from app.schemas.order import OrderCreate, OrderOut, OrderStatusUpdate
from app.services.order_service import OrderService
from app.utils.common import PaginatedResponse

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post(
    "",
    response_model=OrderOut,
    status_code=status.HTTP_201_CREATED,
    summary="Place an order from the current cart",
)
async def place_order(
    payload: OrderCreate,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> OrderOut:
    order = await OrderService(db).place_order(current_user["id"], payload)
    return OrderOut(**order)


@router.get(
    "",
    response_model=PaginatedResponse[OrderOut],
    summary="List customer's order history",
)
async def list_customer_orders(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[OrderStatus] = Query(default=None, alias="status"),
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[OrderOut]:
    items, total = await OrderService(db).list_customer_orders(
        customer_id=current_user["id"], page=page, limit=limit, status=status_filter
    )
    return PaginatedResponse.build(
        [OrderOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.get(
    "/restaurant",
    response_model=PaginatedResponse[OrderOut],
    summary="List incoming/active/past orders for Restaurant Admin",
)
async def list_restaurant_orders(
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    status_filter: Optional[OrderStatus] = Query(default=None, alias="status"),
    current_user: dict = Depends(require_roles(UserRole.RESTAURANT_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[OrderOut]:
    items, total = await OrderService(db).list_restaurant_orders(
        user=current_user, page=page, limit=limit, status=status_filter
    )
    return PaginatedResponse.build(
        [OrderOut(**item) for item in items], total=total, page=page, limit=limit
    )


@router.get(
    "/{order_id}",
    response_model=OrderOut,
    summary="Track order details and status timeline",
)
async def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> OrderOut:
    order = await OrderService(db).get_order_for_user(order_id, current_user)
    return OrderOut(**order)


@router.post(
    "/{order_id}/cancel",
    response_model=OrderOut,
    summary="Cancel a pending order (Customer)",
)
async def cancel_order(
    order_id: str,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> OrderOut:
    order = await OrderService(db).cancel_order(order_id, current_user["id"])
    return OrderOut(**order)


@router.patch(
    "/{order_id}/status",
    response_model=OrderOut,
    summary="Advance order status (Restaurant Admin / Super Admin)",
)
async def update_order_status(
    order_id: str,
    payload: OrderStatusUpdate,
    current_user: dict = Depends(
        require_roles(UserRole.RESTAURANT_ADMIN, UserRole.SUPER_ADMIN)
    ),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> OrderOut:
    order = await OrderService(db).update_order_status(order_id, current_user, payload)
    return OrderOut(**order)
