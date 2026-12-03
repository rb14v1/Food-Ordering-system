import re
from datetime import datetime, timezone
from typing import Any, Dict, Generic, List, TypeVar

from bson import ObjectId
from pydantic import BaseModel

from app.core.exceptions import BadRequestException

T = TypeVar("T")


def utc_now() -> datetime:
    """Return current UTC timestamp."""
    return datetime.now(timezone.utc)


def slugify(text: str) -> str:
    """Convert text into a URL-safe lowercase slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", cleaned)


def parse_object_id(value: str, field_name: str = "id") -> ObjectId:
    """Validate and convert a string into a BSON ObjectId."""
    if not ObjectId.is_valid(value):
        raise BadRequestException(f"Invalid {field_name}: '{value}'")
    return ObjectId(value)


def serialize_doc(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Convert MongoDB document `_id` to string `id`."""
    if doc is None:
        return {}
    result = dict(doc)
    if "_id" in result:
        result["id"] = str(result.pop("_id"))
    for key, val in result.items():
        if isinstance(val, ObjectId):
            result[key] = str(val)
    return result


class PaginationParams(BaseModel):
    """Standard pagination query parameters."""

    page: int = 1
    limit: int = 20

    @property
    def skip(self) -> int:
        return (self.page - 1) * self.limit


class PaginatedMeta(BaseModel):
    page: int
    limit: int
    total: int
    total_pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated list response envelope."""

    items: List[T]
    meta: PaginatedMeta

    @classmethod
    def build(
        cls, items: List[T], total: int, page: int, limit: int
    ) -> "PaginatedResponse[T]":
        total_pages = max(1, (total + limit - 1) // limit) if limit > 0 else 1
        return cls(
            items=items,
            meta=PaginatedMeta(
                page=page,
                limit=limit,
                total=total,
                total_pages=total_pages,
            ),
        )
