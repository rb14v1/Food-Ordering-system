from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class FoodItemCreate(BaseModel):
    category_id: str
    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(..., min_length=3, max_length=500)
    price_cents: int = Field(..., gt=0, le=10_000_000)
    is_veg: bool = False
    is_available: bool = True
    preparation_time_mins: int = Field(default=15, ge=1, le=180)
    image_url: Optional[str] = Field(default=None, max_length=500)
    tags: List[str] = Field(default_factory=list, max_length=10)


class FoodItemUpdate(BaseModel):
    category_id: Optional[str] = None
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    description: Optional[str] = Field(default=None, min_length=3, max_length=500)
    price_cents: Optional[int] = Field(default=None, gt=0, le=10_000_000)
    is_veg: Optional[bool] = None
    is_available: Optional[bool] = None
    preparation_time_mins: Optional[int] = Field(default=None, ge=1, le=180)
    image_url: Optional[str] = Field(default=None, max_length=500)
    tags: Optional[List[str]] = Field(default=None, max_length=10)


class FoodItemOut(BaseModel):
    id: str
    restaurant_id: str
    category_id: str
    name: str
    description: str
    price_cents: int
    is_veg: bool
    is_available: bool
    preparation_time_mins: int
    image_url: Optional[str] = None
    tags: List[str] = []
    created_at: datetime
