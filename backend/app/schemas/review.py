from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    order_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(default=None, max_length=1000)


class ReviewOut(BaseModel):
    id: str
    order_id: str
    restaurant_id: str
    customer_id: str
    rating: int
    comment: Optional[str] = None
    created_at: datetime
