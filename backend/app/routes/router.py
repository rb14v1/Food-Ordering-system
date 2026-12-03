from fastapi import APIRouter

from app.routes import (
    admin,
    auth,
    cart,
    categories,
    food_items,
    orders,
    payments,
    restaurants,
    reviews,
    uploads,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(restaurants.router)
api_router.include_router(categories.router)
api_router.include_router(food_items.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(payments.router)
api_router.include_router(reviews.router)
api_router.include_router(uploads.router)
api_router.include_router(admin.router)
