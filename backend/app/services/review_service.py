from typing import Any, Dict, List, Tuple

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.models.enums import OrderStatus
from app.repositories.base import BaseRepository
from app.schemas.review import ReviewCreate


class ReviewService:
    """Manages customer ratings & reviews and updates restaurant rating aggregates."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.reviews = BaseRepository(db.reviews)
        self.orders = BaseRepository(db.orders)
        self.restaurants = BaseRepository(db.restaurants)

    async def create_review(
        self, restaurant_id: str, customer_id: str, payload: ReviewCreate
    ) -> Dict[str, Any]:
        order = await self.orders.find_by_id(payload.order_id)
        if not order:
            raise NotFoundException("Order not found")
        if order["customer_id"] != customer_id:
            raise ForbiddenException("You can only review your own orders")
        if order["restaurant_id"] != restaurant_id:
            raise BadRequestException("Order does not belong to this restaurant")
        if order["status"] != OrderStatus.DELIVERED.value:
            raise BadRequestException("Only delivered orders can be reviewed")

        existing = await self.reviews.find_one({"order_id": payload.order_id})
        if existing:
            raise ConflictException("A review has already been submitted for this order")

        review = await self.reviews.insert_one(
            {
                "order_id": payload.order_id,
                "restaurant_id": restaurant_id,
                "customer_id": customer_id,
                "rating": payload.rating,
                "comment": payload.comment,
            }
        )
        await self._recalculate_restaurant_rating(restaurant_id)
        return review

    async def list_restaurant_reviews(
        self, restaurant_id: str, page: int = 1, limit: int = 20
    ) -> Tuple[List[Dict[str, Any]], int]:
        return await self.reviews.paginate(
            query={"restaurant_id": restaurant_id},
            page=page,
            limit=limit,
            sort=[("created_at", DESCENDING)],
        )

    async def _recalculate_restaurant_rating(self, restaurant_id: str) -> None:
        reviews = await self.db.reviews.find({"restaurant_id": restaurant_id}).to_list(
            length=10_000
        )
        count = len(reviews)
        avg = round(sum(r["rating"] for r in reviews) / count, 2) if count > 0 else 0.0
        await self.restaurants.update_by_id(
            restaurant_id,
            {"avg_rating": avg, "review_count": count},
        )
