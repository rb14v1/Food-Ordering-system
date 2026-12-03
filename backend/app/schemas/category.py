from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    description: Optional[str] = Field(default=None, max_length=300)
    display_order: int = Field(default=0, ge=0, le=1000)


class CategoryUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=80)
    description: Optional[str] = Field(default=None, max_length=300)
    display_order: Optional[int] = Field(default=None, ge=0, le=1000)
    is_active: Optional[bool] = None


class CategoryOut(BaseModel):
    id: str
    restaurant_id: str
    name: str
    slug: str
    description: Optional[str] = None
    display_order: int
    is_active: bool
    created_at: datetime
