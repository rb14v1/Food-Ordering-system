from typing import Any, Dict, List, Tuple
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import ASCENDING

from app.core.exceptions import ConflictException, NotFoundException
from app.repositories.base import BaseRepository
from app.schemas.category import CategoryCreate, CategoryUpdate
from app.services.restaurant_service import RestaurantService
from app.utils.common import slugify


class CategoryService:
    """Manages food categories for a restaurant."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.categories = BaseRepository(db.categories)
        self.restaurant_service = RestaurantService(db)

    async def create_category(
        self, restaurant_id: str, user: Dict[str, Any], payload: CategoryCreate
    ) -> Dict[str, Any]:
        await self.restaurant_service.verify_access(restaurant_id, user)
        base_slug = slugify(payload.name) or "category"
        existing = await self.categories.find_one(
            {"restaurant_id": restaurant_id, "slug": base_slug}
        )
        if existing:
            raise ConflictException(f"Category '{payload.name}' already exists")

        doc = {
            **payload.model_dump(),
            "restaurant_id": restaurant_id,
            "slug": base_slug if base_slug else uuid4().hex[:6],
            "is_active": True,
        }
        return await self.categories.insert_one(doc)

    async def list_categories(
        self, restaurant_id: str, active_only: bool = True, page: int = 1, limit: int = 50
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {"restaurant_id": restaurant_id}
        if active_only:
            query["is_active"] = True
        return await self.categories.paginate(
            query=query,
            page=page,
            limit=limit,
            sort=[("display_order", ASCENDING), ("name", ASCENDING)],
        )

    async def update_category(
        self, category_id: str, user: Dict[str, Any], payload: CategoryUpdate
    ) -> Dict[str, Any]:
        category = await self.categories.find_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        await self.restaurant_service.verify_access(category["restaurant_id"], user)

        updates = payload.model_dump(exclude_none=True)
        if "name" in updates:
            updates["slug"] = slugify(updates["name"])
        if not updates:
            return category

        updated = await self.categories.update_by_id(category_id, updates)
        if not updated:
            raise NotFoundException("Category not found")
        return updated

    async def delete_category(self, category_id: str, user: Dict[str, Any]) -> None:
        category = await self.categories.find_by_id(category_id)
        if not category:
            raise NotFoundException("Category not found")
        await self.restaurant_service.verify_access(category["restaurant_id"], user)
        await self.categories.delete_by_id(category_id)
