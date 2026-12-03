from typing import Any, Dict
from uuid import uuid4

import httpx
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.config.settings import get_settings
from app.core.exceptions import (
    BadRequestException,
    ForbiddenException,
    NotFoundException,
    PaymentException,
)
from app.models.enums import OrderStatus, PaymentStatus
from app.repositories.base import BaseRepository
from app.schemas.payment import PaymentConfirmRequest, PaymentIntentCreate


class PaymentService:
    """Handles test-environment payment intents and confirmations."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self.payments = BaseRepository(db.payments)
        self.orders = BaseRepository(db.orders)

    async def create_payment_intent(
        self, customer_id: str, payload: PaymentIntentCreate
    ) -> Dict[str, Any]:
        order = await self.orders.find_by_id(payload.order_id)
        if not order:
            raise NotFoundException("Order not found")
        if order["customer_id"] != customer_id:
            raise ForbiddenException("You cannot pay for another user's order")
        if order["status"] == OrderStatus.CANCELLED.value:
            raise BadRequestException("Cannot pay for a cancelled order")
        if order["payment_status"] == PaymentStatus.PAID.value:
            raise BadRequestException("Order is already paid")

        settings = get_settings()
        provider_payment_id, client_secret = await self._create_provider_intent(
            amount_cents=order["total_amount_cents"],
            currency=settings.payment_currency,
            order_id=order["id"],
            secret_key=settings.stripe_test_secret_key,
        )

        payment_doc = {
            "order_id": order["id"],
            "customer_id": customer_id,
            "provider": settings.payment_provider,
            "provider_payment_id": provider_payment_id,
            "client_secret": client_secret,
            "amount_cents": order["total_amount_cents"],
            "currency": settings.payment_currency,
            "status": PaymentStatus.PENDING.value,
        }
        return await self.payments.insert_one(payment_doc)

    async def confirm_payment(
        self, customer_id: str, payload: PaymentConfirmRequest
    ) -> Dict[str, Any]:
        payment = await self.payments.find_one(
            {"provider_payment_id": payload.provider_payment_id}
        )
        if not payment:
            raise NotFoundException("Payment intent not found")
        if payment["customer_id"] != customer_id:
            raise ForbiddenException("Not authorized to confirm this payment")
        if payment["status"] == PaymentStatus.PAID.value:
            return payment

        if payload.simulate_failure:
            failed = await self.payments.update_by_id(
                payment["id"], {"status": PaymentStatus.FAILED.value}
            )
            await self.orders.update_by_id(
                payment["order_id"], {"payment_status": PaymentStatus.FAILED.value}
            )
            raise PaymentException(
                "Test payment declined by provider",
                details={"payment_id": failed["id"] if failed else None},
            )

        updated_payment = await self.payments.update_by_id(
            payment["id"], {"status": PaymentStatus.PAID.value}
        )
        await self.orders.update_by_id(
            payment["order_id"], {"payment_status": PaymentStatus.PAID.value}
        )
        return updated_payment  # type: ignore[return-value]

    async def _create_provider_intent(
        self,
        amount_cents: int,
        currency: str,
        order_id: str,
        secret_key: str,
    ) -> tuple[str, str]:
        """Call Stripe test API when a live test key is set; otherwise use deterministic sandbox."""
        if secret_key.startswith("sk_test_") and "mock" not in secret_key and "your_" not in secret_key:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.post(
                    "https://api.stripe.com/v1/payment_intents",
                    auth=(secret_key, ""),
                    data={
                        "amount": str(amount_cents),
                        "currency": currency,
                        "metadata[order_id]": order_id,
                        "automatic_payment_methods[enabled]": "true",
                    },
                )
            if response.status_code >= 400:
                raise PaymentException("Failed to create payment intent with Stripe test API")
            data = response.json()
            return data["id"], data["client_secret"]

        intent_id = f"pi_test_{uuid4().hex[:16]}"
        client_secret = f"{intent_id}_secret_{uuid4().hex[:12]}"
        return intent_id, client_secret
