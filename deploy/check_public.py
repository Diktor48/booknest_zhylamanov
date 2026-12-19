"""One-off acceptance test. Creates a member, book and returned loan."""

import os
import secrets
import ssl
from datetime import date, timedelta

import certifi
import httpx

origin = "https://booknest-zhylamanov.onrender.com"
books = "/api/v1/books"


def login(client, email, password):
    response = client.post(
        "/auth/token", data={"username": email, "password": password}
    )
    token = response.raise_for_status().json()["access_token"]
    return {"Authorization": "Bearer " + token}


def check(client):
    client.get("/health").raise_for_status()
    result = client.get(books, params={"q": "Time Machine", "genre": "scifi"})
    assert "The Time Machine" in result.raise_for_status().text
    assert "Hamlet" not in result.text
    assert client.get(books + "/999999").status_code == 404
    email = "check" + secrets.token_hex(5) + "@example.org"
    password = secrets.token_hex(16) + "A1"
    client.post(
        "/auth/register", json={"email": email, "password": password}
    ).raise_for_status()
    login(client, email, password)
    member = login(client, "member1@example.org", os.environ["MEMBER_PASSWORD"])
    staff = login(client, "member9@example.org", os.environ["LIBRARIAN_PASSWORD"])
    data = {
        "title": "The Awakening",
        "author_id": 1,
        "genre": "classic",
        "isbn": "9780142437230",
    }
    assert client.post(books, json=data, headers=member).status_code == 403
    book = client.post(books, json=data, headers=staff).raise_for_status().json()
    path = f"{books}/{book['id']}"
    edited = client.patch(
        path, headers=staff, json={"title": "BookNest deployment test"}
    )
    assert edited.raise_for_status().json()["title"] == "BookNest deployment test"
    payload = {
        "book_id": book["id"],
        "due_date": str(date.today() + timedelta(days=10)),
    }
    loan = (
        client.post("/api/v1/loans", headers=member, json=payload)
        .raise_for_status()
        .json()
    )
    returned = client.post(f"/api/v1/loans/{loan['id']}/return", headers=member)
    assert returned.raise_for_status().json()["returned_at"]
    print(
        "Passed registration, login, search, filter, 403, 404, edit, issue, return",
        path,
    )


if __name__ == "__main__":
    with httpx.Client(
        base_url=origin,
        verify=ssl.create_default_context(cafile=certifi.where()),
        timeout=120,
    ) as client:
        check(client)
