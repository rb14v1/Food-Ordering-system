from typing import Any, Dict
from uuid import uuid4

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import NotFoundException
from app.repositories.base import BaseRepository
from app.schemas.user import AddressCreate, UserProfileUpdate
from app.utils.common import parse_object_id, serialize_doc, utc_now


class UserService:
    """Manages customer profile and delivery addresses."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.db = db
        self.users = BaseRepository(db.users)

    async def get_profile(self, user_id: str) -> Dict[str, Any]:
        user = await self.users.find_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return user

    async def update_profile(
        self, user_id: str, payload: UserProfileUpdate
    ) -> Dict[str, Any]:
        updates = payload.model_dump(exclude_none=True)
        if not updates:
            return await self.get_profile(user_id)
        updated = await self.users.update_by_id(user_id, updates)
        if not updated:
            raise NotFoundException("User not found")
        return updated

    async def add_address(self, user_id: str, payload: AddressCreate) -> Dict[str, Any]:
        user = await self.get_profile(user_id)
        addresses = list(user.get("addresses", []))
        if payload.is_default:
            for addr in addresses:
                addr["is_default"] = False

        new_address = {"id": str(uuid4()), **payload.model_dump()}
        addresses.append(new_address)

        await self.db.users.update_one(
            {"_id": parse_object_id(user_id)},
            {"$set": {"addresses": addresses, "updated_at": utc_now()}},
        )
        return await self.get_profile(user_id)

    async def delete_address(self, user_id: str, address_id: str) -> Dict[str, Any]:
        user = await self.get_profile(user_id)
        addresses = user.get("addresses", [])
        filtered = [addr for addr in addresses if addr.get("id") != address_id]
        if len(filtered) == len(addresses):
            raise NotFoundException("Address not found")

        await self.db.users.update_one(
            {"_id": parse_object_id(user_id)},
            {"$set": {"addresses": filtered, "updated_at": utc_now()}},
        )
        return await self.get_profile(user_id)
