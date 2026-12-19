"""Migrate over a direct TLS session and provision the runtime role once."""

import os
import subprocess
from pathlib import Path

import certifi
import psycopg
from app.core.security import hash_password
from psycopg import sql
from sqlalchemy.engine import make_url


def migrate(revision):
    subprocess.run(["alembic", "upgrade", revision], check=True)


def initialize():
    url = make_url(os.environ["NEON_DIRECT_URL"])
    if not url.host.endswith(".neon.tech") or "-pooler." in url.host:
        raise ValueError("Expected a direct Neon endpoint")
    url = url.set(drivername="postgresql+psycopg").update_query_dict(
        {
            "sslmode": "verify-full",
            "sslrootcert": certifi.where(),
            "channel_binding": "require",
        }
    )
    os.environ["DATABASE_URL"] = url.render_as_string(hide_password=False)
    runtime = url.set(username="bn_api", password=os.environ["API_PASSWORD"])
    with psycopg.connect(
        url.set(drivername="postgresql").render_as_string(False), autocommit=True
    ) as conn:
        conn.execute("SELECT pg_advisory_lock(12)")
        if not conn.execute("SELECT to_regclass('alembic_version')").fetchone()[0]:
            migrate("0002")
        version = conn.execute("SELECT version_num FROM alembic_version").fetchone()
        if (
            version == ("0002",)
            and not conn.execute("SELECT 1 FROM authors LIMIT 1").fetchone()
        ):
            conn.execute(Path("seed.sql").read_text(encoding="utf8"))
        migrate("head")
        with conn.transaction():
            for index, role in [(1, "member"), (9, "librarian")]:
                email = f"member{index}@example.org"
                if conn.execute(
                    "SELECT 1 FROM users WHERE email=%s AND role=%s AND NOT is_active "
                    "AND password_hash IS NULL",
                    (email, role),
                ).fetchone():
                    digest = hash_password(os.environ[role.upper() + "_PASSWORD"])
                    conn.execute(
                        "UPDATE users SET password_hash=%s,is_active=true WHERE email=%s",
                        (digest, email),
                    )
            if not conn.execute(
                "SELECT 1 FROM pg_roles WHERE rolname='bn_api'"
            ).fetchone():
                conn.execute(
                    sql.SQL("CREATE ROLE bn_api LOGIN PASSWORD {}").format(
                        sql.Literal(runtime.password)
                    )
                )
            conn.execute(
                Path("grants9.sql").read_text().replace("booknest9_api", "bn_api")
            )
    with psycopg.connect(
        runtime.set(drivername="postgresql").render_as_string(False)
    ) as conn:
        print("Catalog:", conn.execute("SELECT count(*) FROM books").fetchone()[0])
    return runtime.render_as_string(False)


if __name__ == "__main__":
    initialize()
