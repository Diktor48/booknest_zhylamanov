"""Run once against a fresh disposable bn11clean stack from the project root."""

import secrets
import sys
from datetime import date, timedelta

import httpx
from dotenv import dotenv_values


def check(client):
    books = "/api/v1/books"
    loans = "/api/v1/loans"
    for path in ("/docs", "/openapi.json", books):
        client.get(path).raise_for_status()
    home = client.get("/").raise_for_status()
    for _ in range(2):
        assert client.get("/books/1").raise_for_status().content == home.content
    assert home.headers["content-type"].startswith("text/html")
    path = books + "/31"
    if "--restart" in sys.argv:
        assert client.get(path).raise_for_status().json()["title"] == "Docker persistence"
        print("Book 31 retained its edited title after restart")
        return

    def login(email, password):
        response = client.post("/auth/token", data={"username": email, "password": password})
        assert response.headers["cache-control"] == "no-store"
        return {"Authorization": "Bearer " + response.raise_for_status().json()["access_token"]}

    email = "lab11@example.org"
    password = secrets.token_hex(16) + "A1"
    client.post("/auth/register", json={"email": email, "password": password}).raise_for_status()
    member = login(email, password)
    staff = login("member9@example.org", dotenv_values(".env")["LIBRARIAN_PASSWORD"])
    book = dict(title="Docker", isbn="9780142437230", author_id=1, genre="classic")
    created = client.post(books, json=book, headers=staff).raise_for_status()
    assert created.json()["id"] == 31
    client.patch(path, json={"title": "Docker persistence"}, headers=staff).raise_for_status()
    data = {"book_id": 31, "due_date": str(date.today() + timedelta(days=7))}
    loan = client.post(loans, json=data, headers=member).raise_for_status().json()
    result = client.post(f"{loans}/{loan['id']}/return", headers=member).raise_for_status()
    assert result.json()["returned_at"]
    print("Registration, JWT, catalog, create, edit, checkout, return, Swagger and SPA passed")


if __name__ == "__main__":
    with httpx.Client(base_url="http://127.0.0.1:18080", trust_env=False) as client:
        assert (
            client.get("/health", headers={"X-Request-ID": "lab11"}).headers["x-request-id"]
            == "lab11"
        )
        check(client)
