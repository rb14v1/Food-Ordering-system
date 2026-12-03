from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.payment import PaymentConfirmRequest, PaymentIntentCreate, PaymentOut
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments (Test Environment)"])


@router.post(
    "/intent",
    response_model=PaymentOut,
    status_code=status.HTTP_201_CREATED,
    summary="Create a test-mode payment intent for an order",
)
async def create_payment_intent(
    payload: PaymentIntentCreate,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaymentOut:
    payment = await PaymentService(db).create_payment_intent(current_user["id"], payload)
    return PaymentOut(**payment)


@router.post(
    "/confirm",
    response_model=PaymentOut,
    summary="Confirm a test-mode payment intent",
)
async def confirm_payment(
    payload: PaymentConfirmRequest,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaymentOut:
    payment = await PaymentService(db).confirm_payment(current_user["id"], payload)
    return PaymentOut(**payment)
