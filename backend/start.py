"""Initialize the dedicated Compose database, then drop migration credentials."""

import os
import subprocess
from pathlib import Path

import psycopg
from psycopg import sql

from app.core.security import hash_password


def migrate(target):
    subprocess.run(["alembic", "upgrade", target], check=True)


def initialize():
    password = os.environ.pop("API_PASSWORD")
    librarian = os.environ.pop("LIBRARIAN_PASSWORD")
    with psycopg.connect(host="db", user="postgres", dbname="booknest_11", autocommit=True) as conn:
        conn.execute("SELECT pg_advisory_lock(11)")
        if not conn.execute("SELECT to_regclass('alembic_version')").fetchone()[0]:
            migrate("0002")
        if conn.execute("SELECT version_num FROM alembic_version").fetchone() == ("0002",):
            if not conn.execute("SELECT 1 FROM authors LIMIT 1").fetchone():
                conn.execute(Path("seed.sql").read_text(encoding="utf8"))
        migrate("head")
        with conn.transaction():
            if conn.execute(
                "SELECT 1 FROM users WHERE id=9 AND email='member9@example.org' "
                "AND role='librarian' AND password_hash IS NULL AND NOT is_active"
            ).fetchone():
                conn.execute(
                    "UPDATE users SET password_hash=%s, is_active=true WHERE id=9",
                    (hash_password(librarian),),
                )
            if not conn.execute("SELECT 1 FROM pg_roles WHERE rolname='bn_api'").fetchone():
                digest = conn.pgconn.encrypt_password(password.encode(), b"bn_api").decode()
                conn.execute(
                    sql.SQL("CREATE ROLE bn_api LOGIN PASSWORD {}").format(sql.Literal(digest))
                )
            conn.execute(Path("grants9.sql").read_text().replace("booknest9_api", "bn_api"))
    os.environ["PGPASSWORD"] = password
    os.environ["DATABASE_URL"] = "postgresql+psycopg://bn_api@db/booknest_11"
    with psycopg.connect(host="db", user="bn_api", dbname="booknest_11") as conn:
        conn.execute("SELECT 1 FROM books LIMIT 1")


if __name__ == "__main__":
    initialize()
    os.execlp("uvicorn", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000")
