from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.models.enums import PaymentStatus


class PaymentIntentCreate(BaseModel):
    order_id: str
    payment_method: str = Field(default="card_test", min_length=2, max_length=50)


class PaymentConfirmRequest(BaseModel):
    provider_payment_id: str = Field(..., min_length=5, max_length=120)
    simulate_failure: bool = False


class PaymentOut(BaseModel):
    id: str
    order_id: str
    customer_id: str
    provider: str
    provider_payment_id: str
    client_secret: Optional[str] = None
    amount_cents: int
    currency: str
    status: PaymentStatus
    created_at: datetime
    updated_at: datetime
