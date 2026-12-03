from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field

from app.models.enums import OrderStatus, PaymentStatus


class DeliveryAddressInput(BaseModel):
    label: str = Field(..., min_length=1, max_length=50)
    street: str = Field(..., min_length=3, max_length=200)
    city: str = Field(..., min_length=2, max_length=100)
    postal_code: str = Field(..., min_length=2, max_length=20)
    phone: str = Field(..., min_length=7, max_length=20)


class OrderCreate(BaseModel):
    delivery_address: DeliveryAddressInput
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    promo_code: Optional[str] = Field(default=None, max_length=32)


class OrderStatusUpdate(BaseModel):
    status: OrderStatus
    note: Optional[str] = Field(default=None, max_length=300)


class OrderItemOut(BaseModel):
    food_item_id: str
    name: str
    unit_price_cents: int
    quantity: int
    subtotal_cents: int


class OrderStatusHistoryOut(BaseModel):
    status: OrderStatus
    changed_by: str
    timestamp: datetime
    note: Optional[str] = None


class OrderOut(BaseModel):
    id: str
    order_number: str
    customer_id: str
    restaurant_id: str
    items: List[OrderItemOut]
    delivery_address: DeliveryAddressInput
    special_instructions: Optional[str] = None
    subtotal_cents: int
    delivery_fee_cents: int
    tax_cents: int
    discount_cents: int = 0
    promo_code: Optional[str] = None
    total_amount_cents: int
    status: OrderStatus
    payment_status: PaymentStatus
    status_history: List[OrderStatusHistoryOut]
    created_at: datetime
    updated_at: datetime
