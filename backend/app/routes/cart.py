from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.cart import CartItemAdd, CartItemUpdate, CartOut
from app.services.cart_service import CartService

router = APIRouter(prefix="/cart", tags=["Shopping Cart"])


@router.get("", response_model=CartOut, summary="View current customer cart")
async def get_cart(
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CartOut:
    return await CartService(db).get_cart(current_user["id"])


@router.post(
    "/items",
    response_model=CartOut,
    status_code=status.HTTP_200_OK,
    summary="Add food item to cart",
)
async def add_item_to_cart(
    payload: CartItemAdd,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CartOut:
    return await CartService(db).add_item(current_user["id"], payload)


@router.patch(
    "/items/{food_item_id}",
    response_model=CartOut,
    summary="Update quantity of an item in cart (0 removes it)",
)
async def update_cart_item(
    food_item_id: str,
    payload: CartItemUpdate,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CartOut:
    return await CartService(db).update_item_quantity(
        current_user["id"], food_item_id, payload.quantity
    )


@router.delete(
    "/items/{food_item_id}",
    response_model=CartOut,
    summary="Remove an item from cart",
)
async def remove_cart_item(
    food_item_id: str,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CartOut:
    return await CartService(db).remove_item(current_user["id"], food_item_id)


@router.delete(
    "",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Clear all items from cart",
)
async def clear_cart(
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> None:
    await CartService(db).clear_cart(current_user["id"])
