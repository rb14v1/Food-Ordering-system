from typing import Any, Dict, List

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.models.enums import RestaurantStatus
from app.repositories.base import BaseRepository
from app.schemas.cart import CartItemAdd, CartItemOut, CartOut
from app.utils.common import utc_now


class CartService:
    """Manages customer shopping carts with server-side price hydration."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.carts = BaseRepository(db.carts)
        self.food_items = BaseRepository(db.food_items)
        self.restaurants = BaseRepository(db.restaurants)

    async def get_cart(self, customer_id: str) -> CartOut:
        cart = await self.carts.find_one({"customer_id": customer_id})
        if not cart:
            return CartOut(customer_id=customer_id)
        return await self._hydrate_cart(cart)

    async def add_item(self, customer_id: str, payload: CartItemAdd) -> CartOut:
        food_item = await self.food_items.find_by_id(payload.food_item_id)
        if not food_item:
            raise NotFoundException("Food item not found")
        if not food_item.get("is_available", False):
            raise BadRequestException("Food item is currently unavailable")

        restaurant = await self.restaurants.find_by_id(food_item["restaurant_id"])
        if (
            not restaurant
            or restaurant["status"] != RestaurantStatus.APPROVED.value
            or not restaurant.get("is_open", True)
        ):
            raise BadRequestException("Restaurant is currently closed or unavailable")

        cart = await self.carts.find_one({"customer_id": customer_id})
        if not cart:
            cart = await self.carts.insert_one(
                {
                    "customer_id": customer_id,
                    "restaurant_id": food_item["restaurant_id"],
                    "items": [
                        {"food_item_id": payload.food_item_id, "quantity": payload.quantity}
                    ],
                }
            )
            return await self._hydrate_cart(cart)

        if cart.get("restaurant_id") and cart["restaurant_id"] != food_item["restaurant_id"]:
            raise ConflictException(
                "Cart contains items from another restaurant. Clear your cart first."
            )

        items = list(cart.get("items", []))
        updated = False
        for entry in items:
            if entry["food_item_id"] == payload.food_item_id:
                entry["quantity"] += payload.quantity
                updated = True
                break
        if not updated:
            items.append({"food_item_id": payload.food_item_id, "quantity": payload.quantity})

        updated_cart = await self.carts.update_by_id(
            cart["id"],
            {"restaurant_id": food_item["restaurant_id"], "items": items},
        )
        return await self._hydrate_cart(updated_cart)  # type: ignore[arg-type]

    async def update_item_quantity(
        self, customer_id: str, food_item_id: str, quantity: int
    ) -> CartOut:
        cart = await self.carts.find_one({"customer_id": customer_id})
        if not cart:
            raise NotFoundException("Cart not found")

        items = list(cart.get("items", []))
        found = False
        new_items: List[Dict[str, Any]] = []
        for entry in items:
            if entry["food_item_id"] == food_item_id:
                found = True
                if quantity > 0:
                    new_items.append({"food_item_id": food_item_id, "quantity": quantity})
            else:
                new_items.append(entry)

        if not found:
            raise NotFoundException("Item not found in cart")

        restaurant_id = cart.get("restaurant_id") if new_items else None
        updated_cart = await self.carts.update_by_id(
            cart["id"],
            {"items": new_items, "restaurant_id": restaurant_id},
        )
        return await self._hydrate_cart(updated_cart)  # type: ignore[arg-type]

    async def remove_item(self, customer_id: str, food_item_id: str) -> CartOut:
        return await self.update_item_quantity(customer_id, food_item_id, 0)

    async def clear_cart(self, customer_id: str) -> None:
        cart = await self.carts.find_one({"customer_id": customer_id})
        if cart:
            await self.carts.update_by_id(
                cart["id"],
                {"items": [], "restaurant_id": None, "updated_at": utc_now()},
            )

    async def _hydrate_cart(self, cart: Dict[str, Any]) -> CartOut:
        hydrated_items: List[CartItemOut] = []
        subtotal_cents = 0
        total_items = 0

        for entry in cart.get("items", []):
            food = await self.food_items.find_by_id(entry["food_item_id"])
            if not food:
                continue
            qty = entry["quantity"]
            line_subtotal = food["price_cents"] * qty
            subtotal_cents += line_subtotal
            total_items += qty
            hydrated_items.append(
                CartItemOut(
                    food_item_id=food["id"],
                    name=food["name"],
                    unit_price_cents=food["price_cents"],
                    quantity=qty,
                    subtotal_cents=line_subtotal,
                    is_available=food.get("is_available", True),
                )
            )

        return CartOut(
            id=cart["id"],
            customer_id=cart["customer_id"],
            restaurant_id=cart.get("restaurant_id") if hydrated_items else None,
            items=hydrated_items,
            subtotal_cents=subtotal_cents,
            total_items=total_items,
            updated_at=cart.get("updated_at"),
        )
