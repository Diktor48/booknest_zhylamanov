import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import date, timedelta

import httpx
from sqlalchemy import text

from app.database import engine


@contextmanager
def server():
    p = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "18761", "--log-level", "error"]
    )
    try:
        print("uvicorn pid", p.pid)
        for _ in range(100):
            try:
                if httpx.get("http://127.0.0.1:18761/health", trust_env=False).status_code == 200:
                    print("GET /health 200")
                    break
            except httpx.ConnectError:
                time.sleep(0.1)
        else:
            raise TimeoutError
        assert p.poll() is None
        yield
    finally:
        p.terminate()
        p.wait()
        print("stopped", p.pid)


client = httpx.Client(base_url="http://127.0.0.1:18761/api/v1/", trust_env=False)


def call(method, url, code, **data):
    r = client.request(method, url, json=data or None)
    print(method, url, r.status_code, r.text[:98])
    assert r.status_code == code and (code != 204 or not r.content)
    return r.json() if r.content else None


if engine.url.database != "booknest_8b_test":
    raise RuntimeError("Run only on freshly seeded booknest_8b_test")
with server():
    a = call("POST", "authors", 201, name="Restart Test")
    au = "authors/" + str(a["id"])
    data = dict(title="Persistent Book", author_id=a["id"], genre="classic", isbn="9780142437230")
    b = call("POST", "books", 201, **data)
    bk = "books/" + str(b["id"])
with server():
    assert call("GET", bk, 200) == b
    assert call("GET", au, 200) == a
    call("GET", "authors", 200)
    call("GET", "books", 200)
    call("GET", au + "/books", 200)
    call("PATCH", au, 200, bio="Test")
    assert call("PATCH", bk, 200, genre="cs", available=False)["available"] is False
    call("POST", "books", 409, **data)
    call("PATCH", bk, 422, author_id=999999)
    call("DELETE", au, 409)
    call("DELETE", bk, 204)
    call("DELETE", au, 204)
    call("GET", au, 404)
    call("GET", bk, 404)
    call("GET", "books?size=101", 422)
    call("POST", "books", 422, title="")
    call("DELETE", "books/1", 409)
with server():
    data = dict(user_id=1, book_id=6, due_date=str(date.today() + timedelta(days=14)))
    for changes, code in [
        ({"book_id": 99999}, 404),
        ({"user_id": 99999}, 404),
        ({"copies": 4}, 422),
        ({"copies": 0}, 422),
        ({"copies": 2}, 409),
        ({"due_date": str(date.today())}, 422),
        ({"book_id": 1}, 409),
    ]:
        call("POST", "loans", code, **(data | changes))
    stock = text(
        "select count(*),coalesce(sum(copies),0) from loans where book_id=6 and returned_at is null"
    )
    with ThreadPoolExecutor(2) as pool:
        with engine.begin() as conn:
            print("Database", conn.scalar(text("select current_database()")))
            assert conn.scalar(text("select total_copies from books where id=6 for update")) == 1
            assert conn.execute(stock).one() == (0, 0)
            pending = [
                pool.submit(client.post, "loans", json=data | {"user_id": reader}, timeout=12)
                for reader in (1, 2)
            ]
            for _ in range(70):
                conn.execute(text("select pg_stat_clear_snapshot()"))
                waiting = conn.scalar(
                    text("""select count(*) from pg_stat_activity
        where datname=current_database() and usename=current_user and wait_event_type='Lock'
        and query ilike '%FOR UPDATE%'""")
                )
                if waiting == 2:
                    break
                time.sleep(0.05)
            print("Concurrent requests waiting on FOR UPDATE:", waiting)
            assert waiting == 2
        responses = [future.result() for future in pending]
        for r in responses:
            print("POST /api/v1/loans", r.status_code, r.text)
        assert sorted(r.status_code for r in responses) == [201, 409]
    with engine.connect() as conn:
        row = conn.execute(stock).one()
        print("Active loans, copies:", row)
        assert row == (1, 1)
    assert not call("GET", "books/6", 200)["available"]
