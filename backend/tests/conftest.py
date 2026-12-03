import os
from typing import AsyncIterator, Dict

import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

# Configure test environment variables before importing application settings
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key-at-least-32-characters-long")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")
os.environ.setdefault("MONGODB_DB_NAME", "food_ordering_test_db")
os.environ.setdefault("ENVIRONMENT", "test")
os.environ.setdefault("STRIPE_TEST_SECRET_KEY", "sk_test_mock_key")

from app.core.security import create_access_token, hash_password  # noqa: E402
from app.database.mongodb import ensure_indexes, get_database  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models.enums import UserRole  # noqa: E402
from app.utils.common import utc_now  # noqa: E402


@pytest_asyncio.fixture
async def test_db():
    client = AsyncMongoMockClient()
    db = client["food_ordering_test_db"]
    await ensure_indexes(db)
    yield db
    client.close()


@pytest_asyncio.fixture
async def client(test_db) -> AsyncIterator[AsyncClient]:
    app = create_app()
    app.dependency_overrides[get_database] = lambda: test_db
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def super_admin_headers(test_db) -> Dict[str, str]:
    now = utc_now()
    result = await test_db.users.insert_one(
        {
            "email": "superadmin@example.com",
            "password_hash": hash_password("SuperPass123!"),
            "full_name": "Platform Super Admin",
            "phone": "1000000000",
            "role": UserRole.SUPER_ADMIN.value,
            "is_active": True,
            "addresses": [],
            "created_at": now,
            "updated_at": now,
        }
    )
    token = create_access_token(str(result.inserted_id), UserRole.SUPER_ADMIN.value)
    return {"Authorization": f"Bearer {token}"}
