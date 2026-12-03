from fastapi import APIRouter, Depends, Query, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.deps import require_roles
from app.database.mongodb import get_database
from app.models.enums import UserRole
from app.schemas.review import ReviewCreate, ReviewOut
from app.services.review_service import ReviewService
from app.utils.common import PaginatedResponse

router = APIRouter(tags=["Reviews & Ratings"])


@router.post(
    "/restaurants/{restaurant_id}/reviews",
    response_model=ReviewOut,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a rating and review for a delivered order",
)
async def create_review(
    restaurant_id: str,
    payload: ReviewCreate,
    current_user: dict = Depends(require_roles(UserRole.CUSTOMER)),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ReviewOut:
    review = await ReviewService(db).create_review(
        restaurant_id, current_user["id"], payload
    )
    return ReviewOut(**review)


@router.get(
    "/restaurants/{restaurant_id}/reviews",
    response_model=PaginatedResponse[ReviewOut],
    summary="List reviews for a restaurant",
)
async def list_reviews(
    restaurant_id: str,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> PaginatedResponse[ReviewOut]:
    items, total = await ReviewService(db).list_restaurant_reviews(
        restaurant_id=restaurant_id, page=page, limit=limit
    )
    return PaginatedResponse.build(
        [ReviewOut(**item) for item in items], total=total, page=page, limit=limit
    )
