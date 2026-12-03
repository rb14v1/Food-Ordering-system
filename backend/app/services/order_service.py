from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.enums import (
    ALLOWED_ORDER_TRANSITIONS,
    OrderStatus,
    PaymentStatus,
    RestaurantStatus,
    UserRole,
)
from app.repositories.base import BaseRepository
from app.schemas.order import OrderCreate, OrderStatusUpdate
from app.services.cart_service import CartService
from app.services.restaurant_service import RestaurantService
from app.utils.common import utc_now

DEFAULT_DELIVERY_FEE_CENTS = 299
TAX_RATE = 0.05


class OrderService:
    """Handles order placement, tracking, cancellation, and status transitions."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.orders = BaseRepository(db.orders)
        self.cart_service = CartService(db)
        self.restaurant_service = RestaurantService(db)

    async def place_order(
        self, customer_id: str, payload: OrderCreate
    ) -> Dict[str, Any]:
        cart = await self.cart_service.get_cart(customer_id)
        if not cart.items or not cart.restaurant_id:
            raise BadRequestException("Cannot place order with an empty cart")

        unavailable = [item.name for item in cart.items if not item.is_available]
        if unavailable:
            raise BadRequestException(
                f"Unavailable items in cart: {', '.join(unavailable)}"
            )

        restaurant = await self.restaurant_service.restaurants.find_by_id(cart.restaurant_id)
        if (
            not restaurant
            or restaurant["status"] != RestaurantStatus.APPROVED.value
            or not restaurant.get("is_open", True)
        ):
            raise BadRequestException("Restaurant is currently closed or unavailable")

        subtotal_cents = cart.subtotal_cents
        discount_cents = 0
        applied_promo = None
        if payload.promo_code:
            code = payload.promo_code.strip().upper()
            if code == "SAVE10":
                discount_cents = round(subtotal_cents * 0.10)
                applied_promo = code
            elif code == "WELCOME5" and subtotal_cents >= 1000:
                discount_cents = 500
                applied_promo = code
            else:
                raise BadRequestException(f"Invalid or ineligible promo code: '{payload.promo_code}'")

        discounted_subtotal = max(0, subtotal_cents - discount_cents)
        delivery_fee_cents = DEFAULT_DELIVERY_FEE_CENTS
        tax_cents = round(discounted_subtotal * TAX_RATE)
        total_amount_cents = discounted_subtotal + delivery_fee_cents + tax_cents
        now = utc_now()

        order_doc = {
            "order_number": f"ORD-{uuid4().hex[:8].upper()}",
            "customer_id": customer_id,
            "restaurant_id": cart.restaurant_id,
            "items": [
                {
                    "food_item_id": item.food_item_id,
                    "name": item.name,
                    "unit_price_cents": item.unit_price_cents,
                    "quantity": item.quantity,
                    "subtotal_cents": item.subtotal_cents,
                }
                for item in cart.items
            ],
            "delivery_address": payload.delivery_address.model_dump(),
            "special_instructions": payload.special_instructions,
            "subtotal_cents": subtotal_cents,
            "delivery_fee_cents": delivery_fee_cents,
            "tax_cents": tax_cents,
            "discount_cents": discount_cents,
            "promo_code": applied_promo,
            "total_amount_cents": total_amount_cents,
            "status": OrderStatus.PENDING.value,
            "payment_status": PaymentStatus.PENDING.value,
            "status_history": [
                {
                    "status": OrderStatus.PENDING.value,
                    "changed_by": customer_id,
                    "timestamp": now,
                    "note": "Order placed",
                }
            ],
        }

        created_order = await self.orders.insert_one(order_doc)
        await self.cart_service.clear_cart(customer_id)
        return created_order

    async def get_order_for_user(
        self, order_id: str, user: Dict[str, Any]
    ) -> Dict[str, Any]:
        order = await self.orders.find_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")

        role = user["role"]
        if role == UserRole.SUPER_ADMIN.value:
            return order
        if role == UserRole.CUSTOMER.value and order["customer_id"] == user["id"]:
            return order
        if role == UserRole.RESTAURANT_ADMIN.value:
            await self.restaurant_service.verify_access(order["restaurant_id"], user)
            return order

        raise ForbiddenException("You are not authorized to view this order")

    async def list_customer_orders(
        self, customer_id: str, page: int = 1, limit: int = 20, status: Optional[OrderStatus] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {"customer_id": customer_id}
        if status:
            query["status"] = status.value
        return await self.orders.paginate(
            query=query, page=page, limit=limit, sort=[("created_at", DESCENDING)]
        )

    async def list_restaurant_orders(
        self,
        user: Dict[str, Any],
        page: int = 1,
        limit: int = 20,
        status: Optional[OrderStatus] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        restaurant = await self.restaurant_service.get_owned_restaurant(user["id"])
        query: Dict[str, Any] = {"restaurant_id": restaurant["id"]}
        if status:
            query["status"] = status.value
        return await self.orders.paginate(
            query=query, page=page, limit=limit, sort=[("created_at", DESCENDING)]
        )

    async def cancel_order(
        self, order_id: str, customer_id: str
    ) -> Dict[str, Any]:
        order = await self.orders.find_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")
        if order["customer_id"] != customer_id:
            raise ForbiddenException("You cannot cancel another user's order")
        if order["status"] != OrderStatus.PENDING.value:
            raise BadRequestException("Only pending orders can be cancelled by the customer")

        history = list(order.get("status_history", []))
        history.append(
            {
                "status": OrderStatus.CANCELLED.value,
                "changed_by": customer_id,
                "timestamp": utc_now(),
                "note": "Cancelled by customer",
            }
        )
        updated = await self.orders.update_by_id(
            order_id,
            {"status": OrderStatus.CANCELLED.value, "status_history": history},
        )
        return updated  # type: ignore[return-value]

    async def update_order_status(
        self, order_id: str, user: Dict[str, Any], payload: OrderStatusUpdate
    ) -> Dict[str, Any]:
        order = await self.orders.find_by_id(order_id)
        if not order:
            raise NotFoundException("Order not found")

        await self.restaurant_service.verify_access(order["restaurant_id"], user)

        current_status = OrderStatus(order["status"])
        next_status = payload.status
        if next_status not in ALLOWED_ORDER_TRANSITIONS[current_status]:
            raise BadRequestException(
                f"Invalid status transition from '{current_status.value}' to '{next_status.value}'"
            )

        history = list(order.get("status_history", []))
        history.append(
            {
                "status": next_status.value,
                "changed_by": user["id"],
                "timestamp": utc_now(),
                "note": payload.note,
            }
        )
        updated = await self.orders.update_by_id(
            order_id,
            {"status": next_status.value, "status_history": history},
        )
        return updated  # type: ignore[return-value]
