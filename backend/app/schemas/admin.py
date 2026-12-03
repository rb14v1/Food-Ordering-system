from pydantic import BaseModel


class UserStatusUpdate(BaseModel):
    is_active: bool


class RestaurantAnalyticsOut(BaseModel):
    restaurant_id: str
    total_orders: int
    delivered_orders: int
    cancelled_orders: int
    total_revenue_cents: int
    avg_rating: float
    review_count: int


class SuperAdminAnalyticsOut(BaseModel):
    total_users: int
    total_restaurants: int
    pending_restaurants: int
    approved_restaurants: int
    total_orders: int
    delivered_orders: int
    total_gmv_cents: int
