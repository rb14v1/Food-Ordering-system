import re
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

from app.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from app.models.enums import RestaurantStatus, UserRole
from app.repositories.base import BaseRepository
from app.schemas.restaurant import RestaurantCreate, RestaurantUpdate
from app.utils.common import slugify


class RestaurantService:
    """Business logic for restaurant creation, discovery, and ownership."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.restaurants = BaseRepository(db.restaurants)

    async def create_restaurant(
        self, owner_id: str, payload: RestaurantCreate
    ) -> Dict[str, Any]:
        existing = await self.restaurants.find_one({"owner_id": owner_id})
        if existing:
            raise ConflictException("This admin already owns a registered restaurant")

        base_slug = slugify(payload.name) or "restaurant"
        slug = base_slug
        if await self.restaurants.find_one({"slug": slug}):
            slug = f"{base_slug}-{uuid4().hex[:6]}"

        doc = {
            **payload.model_dump(),
            "owner_id": owner_id,
            "slug": slug,
            "status": RestaurantStatus.PENDING.value,
            "is_open": True,
            "avg_rating": 0.0,
            "review_count": 0,
        }
        return await self.restaurants.insert_one(doc)

    async def get_owned_restaurant(self, owner_id: str) -> Dict[str, Any]:
        restaurant = await self.restaurants.find_one({"owner_id": owner_id})
        if not restaurant:
            raise NotFoundException("Restaurant profile not found for this admin")
        return restaurant

    async def verify_access(
        self, restaurant_id: str, user: Dict[str, Any]
    ) -> Dict[str, Any]:
        restaurant = await self.restaurants.find_by_id(restaurant_id)
        if not restaurant:
            raise NotFoundException("Restaurant not found")
        if user["role"] != UserRole.SUPER_ADMIN.value and restaurant["owner_id"] != user["id"]:
            raise ForbiddenException("You do not own this restaurant")
        return restaurant

    async def update_restaurant(
        self, restaurant_id: str, user: Dict[str, Any], payload: RestaurantUpdate
    ) -> Dict[str, Any]:
        await self.verify_access(restaurant_id, user)
        updates = payload.model_dump(exclude_none=True)
        if not updates:
            return await self.restaurants.find_by_id(restaurant_id)  # type: ignore[return-value]
        updated = await self.restaurants.update_by_id(restaurant_id, updates)
        if not updated:
            raise NotFoundException("Restaurant not found")
        return updated

    async def get_public_restaurant(self, restaurant_id: str) -> Dict[str, Any]:
        restaurant = await self.restaurants.find_by_id(restaurant_id)
        if not restaurant or restaurant["status"] != RestaurantStatus.APPROVED.value:
            raise NotFoundException("Restaurant not found")
        return restaurant

    async def list_public_restaurants(
        self,
        page: int = 1,
        limit: int = 20,
        search: Optional[str] = None,
        cuisine: Optional[str] = None,
        city: Optional[str] = None,
        is_open: Optional[bool] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {"status": RestaurantStatus.APPROVED.value}
        if search:
            safe_search = re.escape(search)
            query["$or"] = [
                {"name": {"$regex": safe_search, "$options": "i"}},
                {"description": {"$regex": safe_search, "$options": "i"}},
            ]
        if cuisine:
            query["cuisines"] = {"$regex": f"^{re.escape(cuisine)}$", "$options": "i"}
        if city:
            query["city"] = {"$regex": f"^{re.escape(city)}$", "$options": "i"}
        if is_open is not None:
            query["is_open"] = is_open

        return await self.restaurants.paginate(
            query=query,
            page=page,
            limit=limit,
            sort=[("avg_rating", DESCENDING), ("name", ASCENDING)],
        )
