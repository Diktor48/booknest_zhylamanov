"""Initialize an empty disposable CI database only."""

import os
import secrets
import subprocess
from pathlib import Path

import psycopg
from sqlalchemy.engine import make_url

from demo_users import provision

target = os.environ["TEST_DATABASE_URL"]
url = make_url(target)
if url.database != "booknest_10_test" or url.host != "127.0.0.1":
    raise RuntimeError("Expected a local CI service")


def migrate(revision):
    subprocess.run(
        ["alembic", "upgrade", revision], check=True, env=dict(os.environ, DATABASE_URL=target)
    )


with psycopg.connect(target.replace("+psycopg", ""), autocommit=True) as conn:
    if conn.execute("SELECT to_regclass('alembic_version')").fetchone()[0]:
        raise RuntimeError("Expected a new database")
    migrate("0002")
    conn.execute(Path("../db/seed.sql").read_text(encoding="utf8"))
    migrate("head")
    provision(conn, {f"member{i}@example.org": secrets.token_hex(20) + "A1" for i in (1, 9)})
