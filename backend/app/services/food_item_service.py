import re
from typing import Any, Dict, List, Optional, Tuple

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

from app.core.exceptions import BadRequestException, NotFoundException
from app.repositories.base import BaseRepository
from app.schemas.food_item import FoodItemCreate, FoodItemUpdate
from app.services.restaurant_service import RestaurantService


class FoodItemService:
    """CRUD and search/filter operations for restaurant food items."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.food_items = BaseRepository(db.food_items)
        self.categories = BaseRepository(db.categories)
        self.restaurant_service = RestaurantService(db)

    async def create_item(
        self, restaurant_id: str, user: Dict[str, Any], payload: FoodItemCreate
    ) -> Dict[str, Any]:
        await self.restaurant_service.verify_access(restaurant_id, user)
        category = await self.categories.find_by_id(payload.category_id)
        if not category or category["restaurant_id"] != restaurant_id:
            raise BadRequestException("Category does not belong to this restaurant")

        doc = {
            **payload.model_dump(),
            "restaurant_id": restaurant_id,
        }
        return await self.food_items.insert_one(doc)

    async def get_item(self, item_id: str) -> Dict[str, Any]:
        item = await self.food_items.find_by_id(item_id)
        if not item:
            raise NotFoundException("Food item not found")
        return item

    async def update_item(
        self, item_id: str, user: Dict[str, Any], payload: FoodItemUpdate
    ) -> Dict[str, Any]:
        item = await self.get_item(item_id)
        await self.restaurant_service.verify_access(item["restaurant_id"], user)

        updates = payload.model_dump(exclude_none=True)
        if "category_id" in updates:
            category = await self.categories.find_by_id(updates["category_id"])
            if not category or category["restaurant_id"] != item["restaurant_id"]:
                raise BadRequestException("Category does not belong to this restaurant")

        if not updates:
            return item

        updated = await self.food_items.update_by_id(item_id, updates)
        if not updated:
            raise NotFoundException("Food item not found")
        return updated

    async def delete_item(self, item_id: str, user: Dict[str, Any]) -> None:
        item = await self.get_item(item_id)
        await self.restaurant_service.verify_access(item["restaurant_id"], user)
        await self.food_items.delete_by_id(item_id)

    async def search_items(
        self,
        page: int = 1,
        limit: int = 20,
        restaurant_id: Optional[str] = None,
        category_id: Optional[str] = None,
        search: Optional[str] = None,
        min_price_cents: Optional[int] = None,
        max_price_cents: Optional[int] = None,
        is_veg: Optional[bool] = None,
        available_only: bool = True,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {}
        if restaurant_id:
            query["restaurant_id"] = restaurant_id
        if category_id:
            query["category_id"] = category_id
        if available_only:
            query["is_available"] = True
        if is_veg is not None:
            query["is_veg"] = is_veg

        if min_price_cents is not None or max_price_cents is not None:
            price_filter: Dict[str, int] = {}
            if min_price_cents is not None:
                price_filter["$gte"] = min_price_cents
            if max_price_cents is not None:
                price_filter["$lte"] = max_price_cents
            query["price_cents"] = price_filter

        if search:
            safe_search = re.escape(search)
            query["$or"] = [
                {"name": {"$regex": safe_search, "$options": "i"}},
                {"description": {"$regex": safe_search, "$options": "i"}},
                {"tags": {"$regex": safe_search, "$options": "i"}},
            ]

        allowed_sorts = {"price_cents", "name", "created_at"}
        field = sort_by if sort_by in allowed_sorts else "created_at"
        direction = ASCENDING if sort_order.lower() == "asc" else DESCENDING

        return await self.food_items.paginate(
            query=query,
            page=page,
            limit=limit,
            sort=[(field, direction)],
        )
