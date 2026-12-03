import re
from typing import Any, Dict, List, Optional, Tuple

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import DESCENDING

from app.core.exceptions import NotFoundException
from app.models.enums import OrderStatus, RestaurantStatus, UserRole
from app.repositories.base import BaseRepository
from app.schemas.admin import RestaurantAnalyticsOut, SuperAdminAnalyticsOut
from app.services.restaurant_service import RestaurantService


class AdminService:
    """Provides Restaurant Admin analytics and Super Admin platform governance."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.users = BaseRepository(db.users)
        self.restaurants = BaseRepository(db.restaurants)
        self.orders = BaseRepository(db.orders)
        self.restaurant_service = RestaurantService(db)

    async def get_restaurant_analytics(self, owner_id: str) -> RestaurantAnalyticsOut:
        restaurant = await self.restaurant_service.get_owned_restaurant(owner_id)
        rest_id = restaurant["id"]

        orders = await self.db.orders.find({"restaurant_id": rest_id}).to_list(length=50_000)
        total_orders = len(orders)
        delivered = [o for o in orders if o["status"] == OrderStatus.DELIVERED.value]
        cancelled = [o for o in orders if o["status"] == OrderStatus.CANCELLED.value]
        revenue = sum(o["total_amount_cents"] for o in delivered)

        return RestaurantAnalyticsOut(
            restaurant_id=rest_id,
            total_orders=total_orders,
            delivered_orders=len(delivered),
            cancelled_orders=len(cancelled),
            total_revenue_cents=revenue,
            avg_rating=restaurant.get("avg_rating", 0.0),
            review_count=restaurant.get("review_count", 0),
        )

    async def list_all_restaurants(
        self,
        page: int = 1,
        limit: int = 20,
        status: Optional[RestaurantStatus] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {}
        if status:
            query["status"] = status.value
        return await self.restaurants.paginate(
            query=query, page=page, limit=limit, sort=[("created_at", DESCENDING)]
        )

    async def update_restaurant_status(
        self, restaurant_id: str, status: RestaurantStatus
    ) -> Dict[str, Any]:
        updated = await self.restaurants.update_by_id(
            restaurant_id, {"status": status.value}
        )
        if not updated:
            raise NotFoundException("Restaurant not found")
        return updated

    async def list_all_users(
        self,
        page: int = 1,
        limit: int = 20,
        role: Optional[UserRole] = None,
        search: Optional[str] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {}
        if role:
            query["role"] = role.value
        if search:
            safe_search = re.escape(search)
            query["$or"] = [
                {"email": {"$regex": safe_search, "$options": "i"}},
                {"full_name": {"$regex": safe_search, "$options": "i"}},
            ]
        return await self.users.paginate(
            query=query, page=page, limit=limit, sort=[("created_at", DESCENDING)]
        )

    async def update_user_status(self, user_id: str, is_active: bool) -> Dict[str, Any]:
        updated = await self.users.update_by_id(user_id, {"is_active": is_active})
        if not updated:
            raise NotFoundException("User not found")
        return updated

    async def list_all_orders(
        self, page: int = 1, limit: int = 20, status: Optional[OrderStatus] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        query: Dict[str, Any] = {}
        if status:
            query["status"] = status.value
        return await self.orders.paginate(
            query=query, page=page, limit=limit, sort=[("created_at", DESCENDING)]
        )

    async def get_super_admin_analytics(self) -> SuperAdminAnalyticsOut:
        total_users = await self.db.users.count_documents({})
        total_restaurants = await self.db.restaurants.count_documents({})
        pending_restaurants = await self.db.restaurants.count_documents(
            {"status": RestaurantStatus.PENDING.value}
        )
        approved_restaurants = await self.db.restaurants.count_documents(
            {"status": RestaurantStatus.APPROVED.value}
        )
        orders = await self.db.orders.find({}).to_list(length=100_000)
        delivered = [o for o in orders if o["status"] == OrderStatus.DELIVERED.value]
        total_gmv = sum(o["total_amount_cents"] for o in delivered)

        return SuperAdminAnalyticsOut(
            total_users=total_users,
            total_restaurants=total_restaurants,
            pending_restaurants=pending_restaurants,
            approved_restaurants=approved_restaurants,
            total_orders=len(orders),
            delivered_orders=len(delivered),
            total_gmv_cents=total_gmv,
        )
