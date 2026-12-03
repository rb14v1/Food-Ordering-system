import pytest
from httpx import AsyncClient


async def _setup_restaurant_and_menu(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> tuple[dict[str, str], str, str]:
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "owner@tacos.com",
            "password": "Password123!",
            "full_name": "Taco Owner",
            "phone": "5551112222",
            "role": "restaurant_admin",
        },
    )
    owner_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "owner@tacos.com", "password": "Password123!"},
    )
    owner_headers = {"Authorization": f"Bearer {owner_login.json()['access_token']}"}

    rest = await client.post(
        "/api/v1/restaurants",
        headers=owner_headers,
        json={
            "name": "Taco Fiesta",
            "description": "Fresh street tacos and bowls.",
            "cuisines": ["Mexican"],
            "address": "100 Fiesta Ave",
            "city": "Denver",
            "phone": "5553334444",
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
        json={"name": "Tacos", "display_order": 1},
    )
    cat_id = cat.json()["id"]

    food = await client.post(
        f"/api/v1/restaurants/{rest_id}/food-items",
        headers=owner_headers,
        json={
            "category_id": cat_id,
            "name": "Carne Asada Taco",
            "description": "Grilled steak with cilantro and onion",
            "price_cents": 500,
            "is_veg": False,
        },
    )
    return owner_headers, rest_id, food.json()["id"]


@pytest.mark.asyncio
async def test_end_to_end_cart_order_payment_review_and_admin_dashboards(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> None:
    owner_headers, rest_id, food_id = await _setup_restaurant_and_menu(
        client, super_admin_headers
    )

    # Register & login customer
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "bob@customer.com",
            "password": "Password123!",
            "full_name": "Bob Buyer",
            "phone": "5556667777",
            "role": "customer",
        },
    )
    cust_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "bob@customer.com", "password": "Password123!"},
    )
    cust_headers = {"Authorization": f"Bearer {cust_login.json()['access_token']}"}

    # Add item to cart
    cart_add = await client.post(
        "/api/v1/cart/items",
        headers=cust_headers,
        json={"food_item_id": food_id, "quantity": 2},
    )
    assert cart_add.status_code == 200
    assert cart_add.json()["subtotal_cents"] == 1000
    assert cart_add.json()["total_items"] == 2

    # Update cart quantity
    cart_upd = await client.patch(
        f"/api/v1/cart/items/{food_id}",
        headers=cust_headers,
        json={"quantity": 3},
    )
    assert cart_upd.status_code == 200
    assert cart_upd.json()["subtotal_cents"] == 1500

    # Place order
    order_resp = await client.post(
        "/api/v1/orders",
        headers=cust_headers,
        json={
            "delivery_address": {
                "label": "Work",
                "street": "500 Market St",
                "city": "Denver",
                "postal_code": "80202",
                "phone": "5556667777",
            },
            "special_instructions": "Extra salsa please",
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    order_id = order["id"]
    # subtotal=1500, delivery=299, tax=round(1500*0.05)=75 => total=1874
    assert order["total_amount_cents"] == 1874
    assert order["status"] == "pending"

    # Cart should be empty after order placement
    empty_cart = await client.get("/api/v1/cart", headers=cust_headers)
    assert empty_cart.json()["total_items"] == 0

    # Create payment intent & test failure + success
    intent = await client.post(
        "/api/v1/payments/intent",
        headers=cust_headers,
        json={"order_id": order_id, "payment_method": "card_test"},
    )
    assert intent.status_code == 201
    provider_payment_id = intent.json()["provider_payment_id"]

    fail_pay = await client.post(
        "/api/v1/payments/confirm",
        headers=cust_headers,
        json={"provider_payment_id": provider_payment_id, "simulate_failure": True},
    )
    assert fail_pay.status_code == 402

    ok_pay = await client.post(
        "/api/v1/payments/confirm",
        headers=cust_headers,
        json={"provider_payment_id": provider_payment_id, "simulate_failure": False},
    )
    assert ok_pay.status_code == 200
    assert ok_pay.json()["status"] == "paid"

    # Restaurant Admin advances order lifecycle
    for next_status in ["confirmed", "preparing", "out_for_delivery", "delivered"]:
        step = await client.patch(
            f"/api/v1/orders/{order_id}/status",
            headers=owner_headers,
            json={"status": next_status},
        )
        assert step.status_code == 200
        assert step.json()["status"] == next_status

    # Invalid transition after delivered
    bad_step = await client.patch(
        f"/api/v1/orders/{order_id}/status",
        headers=owner_headers,
        json={"status": "cancelled"},
    )
    assert bad_step.status_code == 400

    # Customer tracks order
    track = await client.get(f"/api/v1/orders/{order_id}", headers=cust_headers)
    assert track.status_code == 200
    assert len(track.json()["status_history"]) == 5

    # Customer submits review
    rev = await client.post(
        f"/api/v1/restaurants/{rest_id}/reviews",
        headers=cust_headers,
        json={"order_id": order_id, "rating": 5, "comment": "Best tacos in town!"},
    )
    assert rev.status_code == 201

    # Restaurant rating updated
    rest_details = await client.get(f"/api/v1/restaurants/{rest_id}")
    assert rest_details.json()["avg_rating"] == 5.0
    assert rest_details.json()["review_count"] == 1

    # Restaurant Admin analytics
    rest_analytics = await client.get(
        "/api/v1/admin/restaurant/analytics", headers=owner_headers
    )
    assert rest_analytics.status_code == 200
    assert rest_analytics.json()["delivered_orders"] == 1
    assert rest_analytics.json()["total_revenue_cents"] == 1874

    # Super Admin analytics & user/order monitoring
    super_analytics = await client.get(
        "/api/v1/admin/super/analytics", headers=super_admin_headers
    )
    assert super_analytics.status_code == 200
    assert super_analytics.json()["total_gmv_cents"] == 1874
    assert super_analytics.json()["approved_restaurants"] == 1

    super_orders = await client.get(
        "/api/v1/admin/super/orders", headers=super_admin_headers
    )
    assert super_orders.status_code == 200
    assert super_orders.json()["meta"]["total"] == 1


@pytest.mark.asyncio
async def test_image_upload_promo_discount_and_duplicate_payment_guard(
    client: AsyncClient, super_admin_headers: dict[str, str]
) -> None:
    owner_headers, rest_id, food_id = await _setup_restaurant_and_menu(
        client, super_admin_headers
    )

    # Image upload by Restaurant Admin
    upload = await client.post(
        "/api/v1/uploads/image",
        headers=owner_headers,
        files={"file": ("taco.png", b"\x89PNG\r\n\x1a\nfakeimagebytes", "image/png")},
    )
    assert upload.status_code == 201
    assert upload.json()["url"].startswith("/uploads/")

    # Customer places order with SAVE10 promo code
    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "promo@customer.com",
            "password": "Password123!",
            "full_name": "Promo User",
            "phone": "5550001111",
            "role": "customer",
        },
    )
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "promo@customer.com", "password": "Password123!"},
    )
    cust_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    await client.post(
        "/api/v1/cart/items",
        headers=cust_headers,
        json={"food_item_id": food_id, "quantity": 2},
    )
    order_resp = await client.post(
        "/api/v1/orders",
        headers=cust_headers,
        json={
            "delivery_address": {
                "label": "Home",
                "street": "10 Promo Blvd",
                "city": "Denver",
                "postal_code": "80202",
                "phone": "5550001111",
            },
            "promo_code": "SAVE10",
        },
    )
    assert order_resp.status_code == 201
    order = order_resp.json()
    # subtotal=1000, SAVE10 discount=100, discounted=900, delivery=299, tax=45 => total=1244
    assert order["discount_cents"] == 100
    assert order["total_amount_cents"] == 1244

    # Pay once and ensure duplicate payment intent is blocked
    intent = await client.post(
        "/api/v1/payments/intent",
        headers=cust_headers,
        json={"order_id": order["id"]},
    )
    await client.post(
        "/api/v1/payments/confirm",
        headers=cust_headers,
        json={"provider_payment_id": intent.json()["provider_payment_id"]},
    )
    dup_intent = await client.post(
        "/api/v1/payments/intent",
        headers=cust_headers,
        json={"order_id": order["id"]},
    )
    assert dup_intent.status_code == 400
