from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.enums import RestaurantStatus


class RestaurantCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    description: str = Field(..., min_length=5, max_length=1000)
    cuisines: List[str] = Field(..., min_length=1, max_length=10)
    address: str = Field(..., min_length=5, max_length=250)
    city: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=7, max_length=20)
    image_url: Optional[str] = Field(default=None, max_length=500)


class RestaurantUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    description: Optional[str] = Field(default=None, min_length=5, max_length=1000)
    cuisines: Optional[List[str]] = Field(default=None, min_length=1, max_length=10)
    address: Optional[str] = Field(default=None, min_length=5, max_length=250)
    city: Optional[str] = Field(default=None, min_length=2, max_length=100)
    phone: Optional[str] = Field(default=None, min_length=7, max_length=20)
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_open: Optional[bool] = None


class RestaurantStatusUpdate(BaseModel):
    status: RestaurantStatus


class RestaurantOut(BaseModel):
    id: str
    owner_id: str
    name: str
    slug: str
    description: str
    cuisines: List[str]
    address: str
    city: str
    phone: str
    image_url: Optional[str] = None
    status: RestaurantStatus
    is_open: bool
    avg_rating: float = 0.0
    review_count: int = 0
    created_at: datetime
