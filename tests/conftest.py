"""
Integration tests against a real Postgres database.

    TEST_DATABASE_URL=postgresql://postgres:PASSWORD@localhost/banglaposai_test uv run pytest

The database must already exist and its name must end in "_test":
every run DROPS and recreates all tables in it.
"""
import asyncio
import itertools
import os
from unittest.mock import patch

import pytest

TEST_DB = os.environ.get("TEST_DATABASE_URL", "")

if not TEST_DB:
    collect_ignore_glob = ["test_*.py"]
    print("\n[tests skipped] set TEST_DATABASE_URL to a Postgres database ending in _test\n")
else:
    if not TEST_DB.split("?")[0].rsplit("/", 1)[-1].endswith("_test"):
        raise RuntimeError("TEST_DATABASE_URL database name must end in '_test' (tables get dropped)")
    # Must be set before the app (and its settings) are imported.
    os.environ.update({
        "DATABASE_URL": TEST_DB,
        "SECRET_KEY": "test-secret",
        "GROQ_API_KEY": "test",
        "ADMIN_PHONES": "01900000000",
        "PAYMENT_NUMBER": "01800000000",
        "DEMO_PER_IP_PER_HOUR": "1000",   # all tests share one client IP
    })

ADMIN_PHONE = "01900000000"
_phones = itertools.count(1700000001)


def new_phone() -> str:
    return f"0{next(_phones)}"


def run_sql(statement: str, **params):
    """Run SQL directly (outside the app) — e.g. to expire a subscription."""
    from sqlalchemy import text
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool
    from app.core.config import settings

    async def go():
        engine = create_async_engine(settings.async_database_url, poolclass=NullPool)
        async with engine.begin() as conn:
            result = await conn.execute(text(statement), params)
            rows = result.fetchall() if result.returns_rows else None
        await engine.dispose()
        return rows

    return asyncio.run(go())


@pytest.fixture(scope="session")
def client():
    from fastapi.testclient import TestClient
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.pool import NullPool
    from app.core.config import settings
    from app.database import Base
    import app.models  # noqa: F401
    from app.main import app

    async def reset():
        engine = create_async_engine(settings.async_database_url, poolclass=NullPool)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
        await engine.dispose()

    asyncio.run(reset())
    with patch("app.services.report.generate_report_insight", return_value="AI ok"), TestClient(app) as c:
        yield c  # startup creates the tables


def register(client, phone=None, password="secret1"):
    phone = phone or new_phone()
    r = client.post("/api/auth/register", json={
        "shop_name": f"Shop {phone}", "owner_name": "Owner", "phone": phone, "password": password,
    })
    assert r.status_code == 200, r.text
    return phone


def login(client, phone, password="secret1"):
    r = client.post("/api/auth/login", json={"phone": phone, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


@pytest.fixture
def shop(client):
    """A new shop: (phone, auth headers)."""
    phone = register(client)
    return phone, login(client, phone)


@pytest.fixture(scope="session")
def admin(client):
    # Admin numbers can't sign up on the website, so register it before it
    # becomes an admin number — the same way a real admin is added.
    from app.core.config import settings
    phones, settings.ADMIN_PHONES = settings.ADMIN_PHONES, ""
    try:
        register(client, ADMIN_PHONE)
    finally:
        settings.ADMIN_PHONES = phones
    return login(client, ADMIN_PHONE)


def expire(phone):
    run_sql("UPDATE users SET trial_ends = now() - interval '2 days', sub_ends = NULL WHERE phone = :p", p=phone)
