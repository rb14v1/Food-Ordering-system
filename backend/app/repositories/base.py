from typing import Any, Dict, List, Optional, Tuple

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection

from app.utils.common import parse_object_id, serialize_doc, utc_now


class BaseRepository:
    """Reusable async MongoDB repository for a single collection."""

    def __init__(self, collection: AsyncIOMotorCollection) -> None:
        self.collection = collection

    async def find_by_id(self, doc_id: str) -> Optional[Dict[str, Any]]:
        doc = await self.collection.find_one({"_id": parse_object_id(doc_id)})
        return serialize_doc(doc) if doc else None

    async def find_one(self, query: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        doc = await self.collection.find_one(query)
        return serialize_doc(doc) if doc else None

    async def insert_one(self, data: Dict[str, Any]) -> Dict[str, Any]:
        now = utc_now()
        payload = {**data, "created_at": data.get("created_at", now), "updated_at": now}
        result = await self.collection.insert_one(payload)
        created = await self.collection.find_one({"_id": result.inserted_id})
        return serialize_doc(created)

    async def update_by_id(
        self, doc_id: str, updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        payload = {**updates, "updated_at": utc_now()}
        await self.collection.update_one(
            {"_id": parse_object_id(doc_id)}, {"$set": payload}
        )
        return await self.find_by_id(doc_id)

    async def delete_by_id(self, doc_id: str) -> bool:
        result = await self.collection.delete_one({"_id": parse_object_id(doc_id)})
        return result.deleted_count > 0

    async def paginate(
        self,
        query: Dict[str, Any],
        page: int = 1,
        limit: int = 20,
        sort: Optional[List[Tuple[str, int]]] = None,
    ) -> Tuple[List[Dict[str, Any]], int]:
        total = await self.collection.count_documents(query)
        cursor = self.collection.find(query)
        if sort:
            cursor = cursor.sort(sort)
        skip = (page - 1) * limit
        docs = await cursor.skip(skip).limit(limit).to_list(length=limit)
        return [serialize_doc(doc) for doc in docs], total
