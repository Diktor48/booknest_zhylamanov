import os
import secrets

import pytest
from dotenv import dotenv_values
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

env = dotenv_values(".env")
target = os.environ.get("TEST_DATABASE_URL") or env["TEST_DATABASE_URL"]
url = make_url(target)
allowed = {"booknest_10_test", "booknest_10_clean_test"}
if (
    url.drivername != "postgresql+psycopg"
    or url.database not in allowed
    or url.database == make_url(env["DATABASE_URL"]).database
):
    raise RuntimeError("Refusing to run outside a dedicated lab 10 test database")
os.environ["DATABASE_URL"] = target
os.environ["SECRET_KEY"] = secrets.token_urlsafe(48)

from app.core.security import issue_token  # noqa: E402
from app.database import engine, get_db  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def anyio_backend():
    return "asyncio"


@pytest.fixture
def connection():
    with engine.connect() as conn:
        tx = conn.begin()
        try:
            if conn.scalar(text("SELECT current_database()")) != url.database:
                raise RuntimeError("Unexpected PostgreSQL database")
            yield conn
        finally:
            tx.rollback()


@pytest.fixture
async def client(connection):
    def test_db():
        with Session(
            connection, join_transaction_mode="create_savepoint", expire_on_commit=False
        ) as db:
            yield db

    app.dependency_overrides[get_db] = test_db
    try:
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield c
    finally:
        app.dependency_overrides.pop(get_db, None)


@pytest.fixture
def member():
    return {"Authorization": "Bearer " + issue_token(1, "member", "access")}


@pytest.fixture
def staff():
    return {"Authorization": "Bearer " + issue_token(9, "librarian", "access")}


@pytest.fixture
async def book(client, staff):
    response = await client.post(
        "/api/v1/books",
        headers=staff,
        json={
            "title": "Isolation test",
            "isbn": "9780142437230",
            "author_id": 1,
            "genre": "classic",
        },
    )
    assert response.status_code == 201
    return response.json()
