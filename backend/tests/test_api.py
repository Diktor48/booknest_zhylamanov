import secrets
from datetime import date, timedelta

import pytest
from sqlalchemy import text

pytestmark = pytest.mark.anyio
books = "/api/v1/books"
loans = "/api/v1/loans"


def failure(response, status):
    assert response.status_code == status
    data = response.json()
    assert set(data) == {"code", "message", "details", "request_id"}
    assert data["request_id"] == response.headers["x-request-id"]
    assert isinstance(data["details"], list)
    return data


def checkout(book):
    return {"book_id": book["id"], "due_date": str(date.today() + timedelta(days=14))}


async def test_create_book(book, connection):
    assert (
        connection.scalar(text("select title from books where id=:id"), {"id": book["id"]})
        == book["title"]
    )


async def test_anonymous(client):
    r = await client.get(loans)
    failure(r, 401)
    assert r.headers["www-authenticate"] == "Bearer"


async def test_forbidden(client, member):
    failure(await client.delete(books + "/1", headers=member), 403)


async def test_missing(client):
    failure(await client.get(books + "/2147483647"), 404)


async def test_invalid_book(client, staff):
    data = failure(await client.post(books, json={"isbn": "abc"}, headers=staff), 422)
    assert any(e["loc"][-1] == "isbn" for e in data["details"])


async def test_last_copy(client, book, member):
    payload = checkout(book)
    assert (await client.post(loans, json=payload, headers=member)).status_code == 201
    failure(await client.post(loans, json=payload, headers=member), 409)


async def test_partial_update(client, book, staff):
    r = await client.patch(books + "/" + str(book["id"]), json={"title": "Updated"}, headers=staff)
    assert r.status_code == 200 and r.json() == book | {"title": "Updated"}


async def test_return(client, book, member):
    r = await client.post(loans, json=checkout(book), headers=member)
    path = loans + "/" + r.json()["id"] + "/return"
    url = books + "/" + str(book["id"])
    assert not (await client.get(url)).json()["available"]
    returned = await client.post(path, headers=member)
    assert returned.status_code == 200 and returned.json()["returned_at"]
    assert (await client.get(url)).json()["available"]
    failure(await client.post(path, headers=member), 409)


async def test_ownership(client, book, member, staff):
    r = await client.post(loans, json=checkout(book) | {"user_id": 9}, headers=member)
    assert r.json()["user_id"] == 1
    await client.post(loans + "/" + r.json()["id"] + "/return", headers=member)
    foreign = await client.post(loans, json=checkout(book), headers=staff)
    url = loans + "/" + foreign.json()["id"]
    failure(await client.get(url, headers=member), 404)
    failure(await client.post(url + "/return", headers=member), 404)


async def test_registration_and_refresh(client):
    pwd = secrets.token_hex(15) + "A1"
    data = {"email": "pytest-reader@example.org", "password": pwd}
    failure(await client.post("/auth/register", json=data | {"role": "librarian"}), 422)
    r = await client.post("/auth/register", json=data)
    assert r.status_code == 201 and r.json()["role"] == "member" and "password" not in r.text
    failure(await client.post("/auth/register", json=data), 409)
    tokens = (
        await client.post("/auth/token", data={"username": data["email"], "password": pwd})
    ).json()
    refresh = tokens["refresh_token"]
    failure(await client.get("/auth/me", headers={"Authorization": "Bearer " + refresh}), 401)
    new = await client.post("/auth/refresh", json={"refresh_token": refresh})
    me = await client.get(
        "/auth/me", headers={"Authorization": "Bearer " + new.json()["access_token"]}
    )
    assert me.json() == r.json()


async def test_error_privacy(client):
    value = secrets.token_hex(2)
    r = await client.post("/auth/register", json={"email": "bad", "password": value})
    assert value not in r.text and "Traceback" not in r.text
    assert failure(r, 422)["request_id"] != (await client.get("/health")).headers["x-request-id"]


async def test_unexpected_error(client, monkeypatch):
    def fail(*args):
        raise RuntimeError("private text")

    monkeypatch.setattr("app.services.catalog.get_book", fail)
    r = await client.get(books + "/1")
    failure(r, 500)
    assert "private text" not in r.text and "Traceback" not in r.text
