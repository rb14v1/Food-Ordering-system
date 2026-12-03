import pytest
from httpx import AsyncClient


async def _register_and_login(
    client: AsyncClient, email: str, role: str
) -> dict[str, str]:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "Password123!",
            "full_name": email.split("@")[0].title(),
            "phone": "5551234567",
            "role": role,
        },
    )
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "Password123!"},
    )
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


@pytest.mark.asyncio
async def test_restaurant_category_and_food_item_crud_and_search(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> None:
    owner_headers = await _register_and_login(
        client, "chef@bistro.com", "restaurant_admin"
    )
    other_owner_headers = await _register_and_login(
        client, "other@bistro.com", "restaurant_admin"
    )

    # Create restaurant
    rest_resp = await client.post(
        "/api/v1/restaurants",
        headers=owner_headers,
        json={
            "name": "Bella Bistro",
            "description": "Authentic wood-fired pizzas and pasta.",
            "cuisines": ["Italian", "Pizza"],
            "address": "42 Olive Way",
            "city": "Austin",
            "phone": "5559876543",
        },
    )
    assert rest_resp.status_code == 201
    rest_id = rest_resp.json()["id"]
    assert rest_resp.json()["status"] == "pending"

    # Pending restaurant is hidden from public listing
    pub_before = await client.get("/api/v1/restaurants")
    assert pub_before.json()["meta"]["total"] == 0

    # Super Admin approves restaurant
    approve = await client.patch(
        f"/api/v1/admin/super/restaurants/{rest_id}/status",
        headers=super_admin_headers,
        json={"status": "approved"},
    )
    assert approve.status_code == 200
    assert approve.json()["status"] == "approved"

    # Public search & filter
    pub_after = await client.get("/api/v1/restaurants?cuisine=Italian&city=Austin")
    assert pub_after.status_code == 200
    assert pub_after.json()["meta"]["total"] == 1

    # Other owner cannot mutate Bella Bistro
    forbidden = await client.patch(
        f"/api/v1/restaurants/{rest_id}",
        headers=other_owner_headers,
        json={"name": "Hijacked Bistro"},
    )
    assert forbidden.status_code == 403

    # Create category
    cat_resp = await client.post(
        f"/api/v1/restaurants/{rest_id}/categories",
        headers=owner_headers,
        json={"name": "Wood-Fired Pizzas", "display_order": 1},
    )
    assert cat_resp.status_code == 201
    cat_id = cat_resp.json()["id"]

    # Update category
    cat_upd = await client.patch(
        f"/api/v1/categories/{cat_id}",
        headers=owner_headers,
        json={"description": "Hand-stretched sourdough"},
    )
    assert cat_upd.status_code == 200

    # Create food items
    item1 = await client.post(
        f"/api/v1/restaurants/{rest_id}/food-items",
        headers=owner_headers,
        json={
            "category_id": cat_id,
            "name": "Margherita Pizza",
            "description": "San Marzano tomatoes, mozzarella, basil",
            "price_cents": 1499,
            "is_veg": True,
            "tags": ["classic", "cheese"],
        },
    )
    assert item1.status_code == 201
    item1_id = item1.json()["id"]

    item2 = await client.post(
        f"/api/v1/restaurants/{rest_id}/food-items",
        headers=owner_headers,
        json={
            "category_id": cat_id,
            "name": "Pepperoni Pizza",
            "description": "Crispy pepperoni and aged mozzarella",
            "price_cents": 1899,
            "is_veg": False,
        },
    )
    assert item2.status_code == 201

    # Search and filter food items by price, veg, and query
    veg_search = await client.get(
        f"/api/v1/food-items?restaurant_id={rest_id}&is_veg=true&max_price_cents=1600&search=Margherita"
    )
    assert veg_search.status_code == 200
    assert veg_search.json()["meta"]["total"] == 1
    assert veg_search.json()["items"][0]["id"] == item1_id

    # Update food item
    upd_item = await client.patch(
        f"/api/v1/food-items/{item1_id}",
        headers=owner_headers,
        json={"price_cents": 1599},
    )
    assert upd_item.status_code == 200
    assert upd_item.json()["price_cents"] == 1599

    # Delete second food item
    del_item = await client.delete(
        f"/api/v1/food-items/{item2.json()['id']}",
        headers=owner_headers,
    )
    assert del_item.status_code == 204
