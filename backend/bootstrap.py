"""Provision a fresh pair of local databases from backend/."""

import argparse
import os
import secrets
import subprocess
import sys
import warnings
from getpass import GetPassWarning, getpass
from pathlib import Path

import psycopg
from dotenv import dotenv_values
from psycopg import sql
from sqlalchemy.engine import make_url


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clean-copy", action="store_true")
    clean = parser.parse_args().clean_copy
    config = Path(".env")
    if config.exists():
        raise SystemExit("Refusing to replace backend/.env")
    template = dotenv_values(".env.example")
    url = make_url(template["DATABASE_URL"])
    base = "booknest_10_clean" if clean else "booknest_10"
    names = (base, base + "_test")
    role = base + "_api"
    warnings.simplefilter("error", GetPassWarning)
    admin = dict(
        host=url.host,
        port=url.port,
        user="postgres",
        password=os.environ.get("PGPASSWORD") or getpass("PostgreSQL postgres: "),
    )
    password = secrets.token_urlsafe(36)
    with psycopg.connect(**admin, dbname="postgres", autocommit=True) as conn:
        if (
            conn.execute("SELECT FROM pg_database WHERE datname=ANY(%s)", (list(names),)).fetchone()
            or conn.execute("SELECT FROM pg_roles WHERE rolname=%s", (role,)).fetchone()
        ):
            raise SystemExit("Database or role already exists")
        digest = conn.pgconn.encrypt_password(password.encode(), role.encode()).decode()
        conn.execute(
            sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                sql.Identifier(role), sql.Literal(digest)
            )
        )
        for name in names:
            conn.execute(
                sql.SQL("CREATE DATABASE {} TEMPLATE template0 ENCODING 'UTF8'").format(
                    sql.Identifier(name)
                )
            )
    with config.open("x", encoding="utf8") as f:
        for key, name in zip(("DATABASE_URL", "TEST_DATABASE_URL"), names, strict=True):
            value = url.set(database=name, username=role, password=password)
            print(key + "=" + value.render_as_string(hide_password=False), file=f)
        print("SECRET_KEY=" + secrets.token_urlsafe(48), file=f)
        print("CORS_ORIGINS=" + template["CORS_ORIGINS"], file=f)
    for name in names:
        env = dict(
            os.environ,
            PGPASSWORD=admin["password"],
            DATABASE_URL=str(url.set(database=name, username="postgres")),
        )

        def migrate(*args, env=env):
            subprocess.run([sys.executable, "-m", "alembic", *args], env=env, check=True)

        migrate("upgrade", "0002")
        with psycopg.connect(**admin, dbname=name, autocommit=True) as conn:
            conn.execute(Path("../db/seed.sql").read_text(encoding="utf8"))
            migrate("upgrade", "head")
            conn.execute(Path("grants9.sql").read_text().replace("booknest9_api", role))
            if name.endswith("_test"):
                from demo_users import provision

                provision(
                    conn, {f"member{i}@example.org": secrets.token_hex(20) + "A1" for i in (1, 9)}
                )
        migrate("check")
        print(name, "ready")


if __name__ == "__main__":
    main()
