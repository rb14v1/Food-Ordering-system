from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class CartItemAdd(BaseModel):
    food_item_id: str
    quantity: int = Field(default=1, ge=1, le=50)


class CartItemUpdate(BaseModel):
    quantity: int = Field(..., ge=0, le=50)


class CartItemOut(BaseModel):
    food_item_id: str
    name: str
    unit_price_cents: int
    quantity: int
    subtotal_cents: int
    is_available: bool = True


class CartOut(BaseModel):
    id: Optional[str] = None
    customer_id: str
    restaurant_id: Optional[str] = None
    items: List[CartItemOut] = []
    subtotal_cents: int = 0
    total_items: int = 0
    updated_at: Optional[datetime] = None
