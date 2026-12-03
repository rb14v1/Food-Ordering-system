from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING, TEXT

from app.config.settings import get_settings


class MongoManager:
    """Manages the MongoDB Motor client and database lifecycle."""

    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None


mongo_manager = MongoManager()


async def connect_to_mongo() -> None:
    """Initialize MongoDB connection and ensure required indexes exist."""
    settings = get_settings()
    if settings.mongodb_backend == "mongomock":
        from mongomock_motor import AsyncMongoMockClient

        mongo_manager.client = AsyncMongoMockClient()
    else:
        mongo_manager.client = AsyncIOMotorClient(
            settings.mongodb_uri,
            serverSelectionTimeoutMS=5000,
        )
    mongo_manager.db = mongo_manager.client[settings.mongodb_db_name]
    await ensure_indexes(mongo_manager.db)
    if settings.mongodb_backend == "mongomock":
        from app.database.seed import seed_demo_data

        await seed_demo_data(mongo_manager.db)


async def close_mongo_connection() -> None:
    """Close MongoDB client connection."""
    if mongo_manager.client is not None:
        mongo_manager.client.close()
        mongo_manager.client = None
        mongo_manager.db = None


def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency returning the active database instance."""
    if mongo_manager.db is None:
        raise RuntimeError("Database connection is not initialized.")
    return mongo_manager.db


async def ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    """Create indexes for performance and uniqueness guarantees."""
    await db.users.create_index([("email", ASCENDING)], unique=True)
    await db.users.create_index([("role", ASCENDING)])

    await db.restaurants.create_index([("slug", ASCENDING)], unique=True)
    await db.restaurants.create_index([("owner_id", ASCENDING)])
    await db.restaurants.create_index([("status", ASCENDING), ("cuisines", ASCENDING)])

    await db.categories.create_index(
        [("restaurant_id", ASCENDING), ("slug", ASCENDING)], unique=True
    )

    await db.food_items.create_index(
        [("restaurant_id", ASCENDING), ("category_id", ASCENDING), ("is_available", ASCENDING)]
    )
    await db.food_items.create_index([("price", ASCENDING)])
    await db.food_items.create_index(
        [("name", TEXT), ("description", TEXT)],
        name="food_items_text_idx",
    )

    await db.carts.create_index([("customer_id", ASCENDING)], unique=True)

    await db.orders.create_index([("order_number", ASCENDING)], unique=True)
    await db.orders.create_index([("customer_id", ASCENDING), ("created_at", DESCENDING)])
    await db.orders.create_index(
        [("restaurant_id", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)]
    )

    await db.payments.create_index([("order_id", ASCENDING)])
    await db.payments.create_index([("provider_payment_id", ASCENDING)], unique=True)

    await db.reviews.create_index([("order_id", ASCENDING)], unique=True)
    await db.reviews.create_index([("restaurant_id", ASCENDING), ("created_at", DESCENDING)])
