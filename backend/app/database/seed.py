import asyncio
from typing import Any, Dict, List

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import hash_password
from app.models.enums import RestaurantStatus, UserRole
from app.utils.common import slugify, utc_now


DEMO_USERS = [
    {
        "email": "customer@cravedash.com",
        "password": "Password123!",
        "full_name": "Alex Customer",
        "phone": "555-0101",
        "role": UserRole.CUSTOMER.value,
        "addresses": [
            {
                "id": "addr-demo-1",
                "label": "Home",
                "street": "742 Evergreen Terrace",
                "city": "Austin",
                "postal_code": "78701",
                "is_default": True,
            }
        ],
    },
    {
        "email": "chef@cravedash.com",
        "password": "Password123!",
        "full_name": "Marco Rossi",
        "phone": "555-0102",
        "role": UserRole.RESTAURANT_ADMIN.value,
        "addresses": [],
    },
    {
        "email": "superadmin@cravedash.com",
        "password": "Password123!",
        "full_name": "Platform Super Admin",
        "phone": "555-0100",
        "role": UserRole.SUPER_ADMIN.value,
        "addresses": [],
    },
]


DEMO_RESTAURANTS: List[Dict[str, Any]] = [
    {
        "name": "Bella Napoli Kitchen",
        "description": "Wood-fired Neapolitan pizzas, handmade pasta, and classic Italian desserts.",
        "cuisines": ["Italian", "Pizza", "Pasta"],
        "address": "420 Congress Ave",
        "city": "Austin",
        "phone": "555-0201",
        "image_url": "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?auto=format&fit=crop&w=900&q=80",
        "categories": [
            {
                "name": "Wood-Fired Pizzas",
                "description": "Hand-stretched 48-hour sourdough",
                "display_order": 1,
                "items": [
                    {
                        "name": "Margherita Classica",
                        "description": "San Marzano tomatoes, fresh mozzarella, sweet basil, extra virgin olive oil",
                        "price_cents": 1499,
                        "is_veg": True,
                        "preparation_time_mins": 15,
                        "image_url": "https://images.unsplash.com/photo-1574071318508-1cdbab80d002?auto=format&fit=crop&w=800&q=80",
                        "tags": ["pizza", "classic", "veg"],
                    },
                    {
                        "name": "Diavola Pepperoni",
                        "description": "Crispy cup-and-char pepperoni, mozzarella, Calabrian chili honey",
                        "price_cents": 1799,
                        "is_veg": False,
                        "preparation_time_mins": 18,
                        "image_url": "https://images.unsplash.com/photo-1628840042765-356cda07504e?auto=format&fit=crop&w=800&q=80",
                        "tags": ["pizza", "spicy"],
                    },
                ],
            },
            {
                "name": "Fresh Pasta",
                "description": "Made fresh daily in-house",
                "display_order": 2,
                "items": [
                    {
                        "name": "Truffle Mushroom Fettuccine",
                        "description": "Creamy roasted wild mushrooms, black truffle oil, aged Parmigiano",
                        "price_cents": 1899,
                        "is_veg": True,
                        "preparation_time_mins": 20,
                        "image_url": "https://images.unsplash.com/photo-1621996346565-e3dbc646d9a9?auto=format&fit=crop&w=800&q=80",
                        "tags": ["pasta", "truffle", "veg"],
                    },
                    {
                        "name": "Classic Tiramisu",
                        "description": "Espresso-soaked ladyfingers, mascarpone cream, cocoa dust",
                        "price_cents": 899,
                        "is_veg": True,
                        "preparation_time_mins": 5,
                        "image_url": "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?auto=format&fit=crop&w=800&q=80",
                        "tags": ["dessert", "sweet"],
                    },
                ],
            },
        ],
    },
    {
        "name": "Tokyo Street Ramen & Sushi",
        "description": "Slow-simmered tonkotsu ramen, crispy gyoza, and fresh sushi rolls.",
        "cuisines": ["Japanese", "Ramen", "Sushi"],
        "address": "815 S Lamar Blvd",
        "city": "Austin",
        "phone": "555-0202",
        "image_url": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&w=900&q=80",
        "categories": [
            {
                "name": "Signature Ramen & Bowls",
                "description": "18-hour broth & fresh noodles",
                "display_order": 1,
                "items": [
                    {
                        "name": "Tonkotsu Ramen",
                        "description": "Rich pork bone broth, chashu pork belly, soft-boiled ajitama egg, scallions",
                        "price_cents": 1650,
                        "is_veg": False,
                        "preparation_time_mins": 15,
                        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=800&q=80",
                        "tags": ["ramen", "noodles"],
                    },
                    {
                        "name": "Spicy Miso Veggie Ramen",
                        "description": "Umami miso broth, crispy tofu, sweet corn, bok choy, sesame",
                        "price_cents": 1550,
                        "is_veg": True,
                        "preparation_time_mins": 14,
                        "image_url": "https://images.unsplash.com/photo-1617093727343-374698b1b08d?auto=format&fit=crop&w=800&q=80",
                        "tags": ["ramen", "veg", "spicy"],
                    },
                ],
            },
            {
                "name": "Sushi & Rolls",
                "description": "Hand-rolled to order",
                "display_order": 2,
                "items": [
                    {
                        "name": "Salmon Avocado Roll",
                        "description": "Fresh Atlantic salmon, ripe avocado, toasted sesame, sushi rice",
                        "price_cents": 1399,
                        "is_veg": False,
                        "preparation_time_mins": 12,
                        "image_url": "https://images.unsplash.com/photo-1579584425555-c3ce17fd4351?auto=format&fit=crop&w=800&q=80",
                        "tags": ["sushi", "salmon"],
                    },
                    {
                        "name": "Crispy Veggie Gyoza",
                        "description": "Pan-seared dumplings filled with cabbage, shiitake, and ginger",
                        "price_cents": 850,
                        "is_veg": True,
                        "preparation_time_mins": 10,
                        "image_url": "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?auto=format&fit=crop&w=800&q=80",
                        "tags": ["starter", "veg"],
                    },
                ],
            },
        ],
    },
]


async def seed_demo_data(db: AsyncIOMotorDatabase) -> None:
    """Idempotently seed demo users, approved restaurants, categories, and food items."""
    now = utc_now()
    owner_id = None

    for u in DEMO_USERS:
        existing = await db.users.find_one({"email": u["email"]})
        if existing:
            if u["role"] == UserRole.RESTAURANT_ADMIN.value:
                owner_id = str(existing["_id"])
            continue

        res = await db.users.insert_one(
            {
                "email": u["email"],
                "password_hash": hash_password(u["password"]),
                "full_name": u["full_name"],
                "phone": u["phone"],
                "role": u["role"],
                "is_active": True,
                "addresses": u["addresses"],
                "created_at": now,
                "updated_at": now,
            }
        )
        if u["role"] == UserRole.RESTAURANT_ADMIN.value:
            owner_id = str(res.inserted_id)

    if not owner_id:
        return

    for idx, rest_data in enumerate(DEMO_RESTAURANTS):
        rest_slug = slugify(rest_data["name"])
        existing_rest = await db.restaurants.find_one({"slug": rest_slug})
        if existing_rest:
            continue

        rest_owner = owner_id if idx == 0 else f"{owner_id}-{idx}"
        rest_res = await db.restaurants.insert_one(
            {
                "owner_id": rest_owner,
                "name": rest_data["name"],
                "slug": rest_slug,
                "description": rest_data["description"],
                "cuisines": rest_data["cuisines"],
                "address": rest_data["address"],
                "city": rest_data["city"],
                "phone": rest_data["phone"],
                "image_url": rest_data["image_url"],
                "status": RestaurantStatus.APPROVED.value,
                "is_open": True,
                "avg_rating": 4.8 if idx == 0 else 4.7,
                "review_count": 24 if idx == 0 else 18,
                "created_at": now,
                "updated_at": now,
            }
        )
        rest_id = str(rest_res.inserted_id)

        for cat_data in rest_data["categories"]:
            cat_res = await db.categories.insert_one(
                {
                    "restaurant_id": rest_id,
                    "name": cat_data["name"],
                    "slug": slugify(cat_data["name"]),
                    "description": cat_data["description"],
                    "display_order": cat_data["display_order"],
                    "is_active": True,
                    "created_at": now,
                    "updated_at": now,
                }
            )
            cat_id = str(cat_res.inserted_id)

            for item in cat_data["items"]:
                await db.food_items.insert_one(
                    {
                        "restaurant_id": rest_id,
                        "category_id": cat_id,
                        "name": item["name"],
                        "description": item["description"],
                        "price_cents": item["price_cents"],
                        "is_veg": item["is_veg"],
                        "is_available": True,
                        "preparation_time_mins": item["preparation_time_mins"],
                        "image_url": item["image_url"],
                        "tags": item["tags"],
                        "created_at": now,
                        "updated_at": now,
                    }
                )


async def _main() -> None:
    from app.database.mongodb import close_mongo_connection, connect_to_mongo, get_database

    await connect_to_mongo()
    db = get_database()
    await seed_demo_data(db)
    print("Demo data seeded successfully.")
    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(_main())
