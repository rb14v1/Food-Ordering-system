import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_security_spoofed_image_upload_rejected(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> None:
    bad_upload = await client.post(
        "/api/v1/uploads/image",
        headers=super_admin_headers,
        files={"file": ("evil.png", b"<script>alert(1)</script>", "image/png")},
    )
    assert bad_upload.status_code == 400
    assert bad_upload.json()["error"]["code"] == "BAD_REQUEST"

    bad_mime = await client.post(
        "/api/v1/uploads/image",
        headers=super_admin_headers,
        files={"file": ("script.js", b"console.log(1)", "application/javascript")},
    )
    assert bad_mime.status_code == 400


@pytest.mark.asyncio
async def test_regex_injection_escaped_in_search(client: AsyncClient) -> None:
    # Unbalanced regex metacharacters must not crash MongoDB $regex queries
    resp = await client.get("/api/v1/restaurants?search=[unclosed(")
    assert resp.status_code == 200
    assert resp.json()["meta"]["total"] == 0

    food_resp = await client.get("/api/v1/food-items?search=(.*+?")
    assert food_resp.status_code == 200
    assert food_resp.json()["meta"]["total"] == 0


@pytest.mark.asyncio
async def test_unauthorized_order_access_and_unavailable_item_blocked(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> None:
    # Setup restaurant + unavailable item
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "secowner@example.com",
            "password": "Password123!",
            "full_name": "Sec Owner",
            "phone": "5551110000",
            "role": "restaurant_admin",
        },
    )
    owner_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "secowner@example.com", "password": "Password123!"},
    )
    owner_headers = {"Authorization": f"Bearer {owner_login.json()['access_token']}"}

    rest = await client.post(
        "/api/v1/restaurants",
        headers=owner_headers,
        json={
            "name": "Secure Kitchen",
            "description": "Testing security guards",
            "cuisines": ["American"],
            "address": "10 Safe St",
            "city": "Boston",
            "phone": "5552223333",
        },
    )
    rest_id = rest.json()["id"]
    await client.patch(
        f"/api/v1/admin/super/restaurants/{rest_id}/status",
        headers=super_admin_headers,
        json={"status": "approved"},
    )
    cat = await client.post(
        f"/api/v1/restaurants/{rest_id}/categories",
        headers=owner_headers,
        json={"name": "Burgers"},
    )
    item = await client.post(
        f"/api/v1/restaurants/{rest_id}/food-items",
        headers=owner_headers,
        json={
            "category_id": cat.json()["id"],
            "name": "Sold Out Burger",
            "description": "Currently out of stock",
            "price_cents": 1200,
            "is_available": False,
        },
    )

    # Customer registration
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "seccust@example.com",
            "password": "Password123!",
            "full_name": "Sec Customer",
            "phone": "5559990000",
            "role": "customer",
        },
    )
    cust_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "seccust@example.com", "password": "Password123!"},
    )
    cust_headers = {"Authorization": f"Bearer {cust_login.json()['access_token']}"}

    # Unavailable item cannot be added to cart
    add_res = await client.post(
        "/api/v1/cart/items",
        headers=cust_headers,
        json={"food_item_id": item.json()["id"], "quantity": 1},
    )
    assert add_res.status_code == 400

    # Customer cannot access Super Admin dashboard
    forbidden = await client.get("/api/v1/admin/super/analytics", headers=cust_headers)
    assert forbidden.status_code == 403
