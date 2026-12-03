import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_and_swagger_docs(client: AsyncClient) -> None:
    health = await client.get("/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert "X-Request-ID" in health.headers

    docs = await client.get("/openapi.json")
    assert docs.status_code == 200
    assert docs.json()["info"]["title"] == "Food Ordering System API"


@pytest.mark.asyncio
async def test_register_login_refresh_and_profile_flow(client: AsyncClient) -> None:
    # Self-registration as super_admin must be blocked
    forbidden_reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "hacker@test.com",
            "password": "Password123!",
            "full_name": "Bad Actor",
            "phone": "1234567890",
            "role": "super_admin",
        },
    )
    assert forbidden_reg.status_code == 403

    # Register customer
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@test.com",
            "password": "Password123!",
            "full_name": "Alice Customer",
            "phone": "1234567890",
            "role": "customer",
        },
    )
    assert reg.status_code == 201
    assert reg.json()["email"] == "alice@test.com"
    assert reg.json()["role"] == "customer"

    # Duplicate email returns 409
    dup = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "alice@test.com",
            "password": "Password123!",
            "full_name": "Alice Duplicate",
            "phone": "1234567890",
        },
    )
    assert dup.status_code == 409

    # Login
    login = await client.post(
        "/api/v1/auth/login",
        json={"email": "alice@test.com", "password": "Password123!"},
    )
    assert login.status_code == 200
    tokens = login.json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # Refresh token
    refresh = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refresh.status_code == 200
    assert "access_token" in refresh.json()

    # /auth/me
    me = await client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "alice@test.com"

    # Update profile
    upd = await client.put(
        "/api/v1/users/me",
        headers=headers,
        json={"full_name": "Alice Updated"},
    )
    assert upd.status_code == 200
    assert upd.json()["full_name"] == "Alice Updated"

    # Add and delete address
    addr = await client.post(
        "/api/v1/users/me/addresses",
        headers=headers,
        json={
            "label": "Home",
            "street": "123 Main Street",
            "city": "Metropolis",
            "postal_code": "10001",
            "is_default": True,
        },
    )
    assert addr.status_code == 201
    addresses = addr.json()["addresses"]
    assert len(addresses) == 1

    addr_del = await client.delete(
        f"/api/v1/users/me/addresses/{addresses[0]['id']}",
        headers=headers,
    )
    assert addr_del.status_code == 200
    assert len(addr_del.json()["addresses"]) == 0


@pytest.mark.asyncio
async def test_invalid_auth_and_validation_errors(client: AsyncClient) -> None:
    unauth = await client.get("/api/v1/users/me")
    assert unauth.status_code == 401
    assert unauth.json()["error"]["code"] == "UNAUTHORIZED"

    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@test.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    bad_val = await client.post(
        "/api/v1/auth/register",
        json={"email": "not-an-email", "password": "123", "full_name": "A", "phone": "1"},
    )
    assert bad_val.status_code == 422
    assert bad_val.json()["error"]["code"] == "VALIDATION_ERROR"
