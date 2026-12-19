"""Run from backend on the isolated seeded lab database with Python assertions enabled."""

import io
import logging
import os
import secrets
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import jwt
from dotenv import dotenv_values
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.engine import make_url


def configure():
    url = make_url(dotenv_values(".env")["DATABASE_URL"])
    if url.database != "booknest_9" or not __debug__:
        raise RuntimeError("Expected booknest_9 in .env and enabled assertions")
    os.environ["DATABASE_URL"] = url.set(database="booknest_9_test").render_as_string(
        hide_password=False
    )
    os.environ["SECRET_KEY"] = secrets.token_urlsafe(48)


configure()

from app.core.logging import logger  # noqa: E402
from app.core.security import SigningSettings, issue_token  # noqa: E402
from app.database import engine  # noqa: E402
from app.main import app  # noqa: E402

assert engine.url.database == "booknest_9_test"
c = TestClient(app)
p = secrets.token_hex(16) + "A1"
e = secrets.token_hex(6) + "@example.org"


def check(r, n):
    print(r.request.method, r.request.url.path, r.status_code)
    assert r.status_code == n and p not in r.text and "password_hash" not in r.text
    return r.json()


def signup(**kw):
    return c.post("/auth/register", json={"email": e, "password": p} | kw)


check(signup(role="librarian"), 422)
check(signup(password="short"), 422)
u = check(signup(), 201)
assert u["role"] == "member" and set(u) == {"id", "email", "role"}
check(signup(email=e.upper()), 409)


def login(email, password):
    return c.post("/auth/token", data=dict(username=email, password=password))


assert (
    check(login(e, p + "x"), 401)
    == check(login("unknown@example.org", p), 401)
    == check(login("member2@example.org", p), 401)
)
tokens = check(login(e, p), 200)


def header(t):
    return {"Authorization": "Bearer " + t}


member = header(tokens["access_token"])
assert check(c.get("/auth/me", headers=member), 200) == u
check(c.get("/auth/me"), 401)
check(c.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]}), 200)
check(c.post("/auth/refresh", json={"refresh_token": tokens["access_token"]}), 401)
for token in [tokens["refresh_token"], tokens["access_token"] + "ab"]:
    check(c.get("/auth/me", headers=header(token)), 401)


admin = header(issue_token(9, "member", "access"))
reader = header(issue_token(1, "librarian", "access"))
assert check(c.get("/auth/me", headers=reader), 200)["role"] == "member"
other = check(c.get("/api/v1/loans", headers=reader), 200)[0]["id"]
base = "/api/v1/loans"
due = str(date.today() + timedelta(days=10))
payload = dict(user_id=2, book_id=6, due_date=due)


def request(method, path, headers, status, body=None):
    r = c.request(method, path, headers=headers, json=body)
    if status == 204:
        print(method, path, r.status_code)
        assert not r.content
    else:
        check(r, status)
    assert r.status_code == status
    return r.json() if r.content else None


for role, h, denied in [("guest", {}, 401), ("member", member, 403), ("librarian", admin, None)]:
    print(role)
    request("GET", "/api/v1/books", h, 200)
    for resource in ("authors", "books"):
        url = "/api/v1/" + resource
        fields = (
            {"name": "Audit Author"}
            if resource == "authors"
            else dict(title="Audit Book", author_id=1, genre="cs", isbn="9780142437230")
        )
        created = request("POST", url, h, denied or 201, fields)
        path = url + "/" + str(created.get("id", 99999))
        request("PATCH", path, h, denied or 200, fields)
        request("DELETE", path, h, denied or 204)
    issued = request("POST", base, h, 201 if h else 401, payload)
    rows = request("GET", base, h, 200 if h else 401)
    if role == "member":
        assert (
            issued["user_id"] == u["id"]
            and len(rows) == 1
            and all(x["user_id"] == u["id"] for x in rows)
        )
    if role == "librarian":
        assert issued["user_id"] == 2 and len(rows) > 20
    request("GET", base + "/" + other, h, {"guest": 401, "member": 404, "librarian": 200}[role])
    if role != "librarian":
        request("POST", base + "/" + other + "/return", h, 404 if h else 401)
    if h:
        path = base + "/" + issued["id"]
        request("GET", path, h, 200)
        assert not request("GET", "/api/v1/books/6", {}, 200)["available"]
        request("POST", path + "/return", h, 200)
        request("POST", path + "/return", h, 409)
        assert request("GET", "/api/v1/books/6", {}, 200)["available"]
with ThreadPoolExecutor(2) as pool:
    with engine.begin() as conn:
        conn.execute(text("SELECT id FROM books WHERE id=6 FOR UPDATE"))
        jobs = [pool.submit(c.post, base, headers=h, json=payload) for h in (reader, member)]
        for _ in range(100):
            conn.execute(text("SELECT pg_stat_clear_snapshot()"))
            waiting = conn.scalar(
                text("""
                SELECT count(*) FROM pg_stat_activity
                WHERE datname=current_database() AND usename=current_user
                AND wait_event_type='Lock' AND query ILIKE '%FOR UPDATE%'
            """)
            )
            if waiting == 2:
                break
            time.sleep(0.05)
        assert waiting == 2
        print("FOR UPDATE waiters:", waiting)
    results = [job.result() for job in jobs]
    assert sorted(r.status_code for r in results) == [201, 409]
    win = next(r.json() for r in results if r.status_code == 201)
    active = [
        x for x in c.get(base, headers=admin).json() if x["book_id"] == 6 and not x["returned_at"]
    ]
    assert active == [win]
    print("Concurrent issue: 201 + 409, one active loan")
    request("POST", base + "/" + win["id"] + "/return", admin, 200)


stream = io.StringIO()
handler = logging.StreamHandler(stream)
logger.addHandler(handler)
logger.setLevel(logging.INFO)
check(login(e, p), 200)
check(c.get("/auth/me", headers=member), 200)
assert p not in stream.getvalue() and tokens["access_token"] not in stream.getvalue()
assert "/auth/me" in stream.getvalue()
logger.removeHandler(handler)
for kind, seconds in [("access", 900), ("refresh", 604800)]:
    now = int(time.time())
    expired = jwt.encode(
        dict(sub=str(u["id"]), role="member", type=kind, iat=now - seconds - 10, exp=now - 10),
        SigningSettings().secret_key.get_secret_value(),
        algorithm="HS256",
    )
    if kind == "access":
        check(c.get("/auth/me", headers=header(expired)), 401)
    else:
        check(c.post("/auth/refresh", json={"refresh_token": expired}), 401)
check(c.get("/auth/me", headers=header(issue_token(2, "member", "access"))), 401)
check(c.post("/auth/refresh", json={"refresh_token": issue_token(2, "member", "refresh")}), 401)
for origin, n in [
    ("http://localhost:5173", 200),
    ("http://127.0.0.1:5173", 200),
    ("https://invalid.example", 400),
]:
    r = c.options(
        "/api/v1/books",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "PATCH",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert r.status_code == n and r.headers.get("access-control-allow-origin") == (
        origin if n == 200 else None
    )
    assert c.get("/health", headers={"Origin": origin}).headers.get(
        "access-control-allow-origin"
    ) == (origin if n == 200 else None)
    print("OPTIONS", origin, n)
assert c.get("/api/v1/books", params={"q": "O'Reilly_%"}).json()["total"] == 0
assert "Traceback" not in c.get("/api/v1/books/invalid").text
print("Parameter binding, error and log checks OK")
