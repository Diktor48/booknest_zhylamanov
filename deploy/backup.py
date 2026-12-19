"""Dump Neon and test the dump in a new PostgreSQL 17 without host ports."""

import os
import secrets
import subprocess
import sys
import time
from pathlib import Path

import certifi
import psycopg
from psycopg.conninfo import conninfo_to_dict

query = """
SELECT (SELECT count(*) FROM pg_tables WHERE schemaname='public') AS tables,
       (SELECT count(*) FROM books) AS books, (SELECT count(*) FROM authors) AS authors,
       (SELECT count(*) FROM genres) AS genres, (SELECT count(*) FROM users) AS users,
       (SELECT count(*) FROM profiles) AS profiles, (SELECT count(*) FROM loans) AS loans,
       (SELECT count(*) FROM book_genres) AS links,
       (SELECT count(*) FROM loans l JOIN users u ON u.id=l.user_id
        JOIN books b ON b.id=l.book_id) AS valid_loans,
       (SELECT count(*) FROM users WHERE id IN (1,9) AND is_active) AS demo,
       (SELECT version_num FROM alembic_version) AS revision
"""


def run(*args, **kwargs):
    return subprocess.check_output(args, text=True, **kwargs).strip()


def backup(path):
    info = conninfo_to_dict(os.environ.pop("NEON_DIRECT_URL"))
    if not info["host"].endswith(".neon.tech") or "-pooler." in info["host"]:
        raise ValueError("Use direct Neon connection")
    info.update(
        sslmode="verify-full", sslrootcert=certifi.where(), channel_binding="require"
    )
    env = dict(os.environ, **{"PG" + k.upper(): v for k, v in info.items()})
    env["PGDATABASE"] = env.pop("PGDBNAME")
    with psycopg.connect(**info) as conn:
        conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
        snapshot = conn.execute("SELECT pg_export_snapshot()").fetchone()[0]
        expected = "|".join(map(str, conn.execute(query).fetchone()))
        print(run("pg_dump", "--version"))
        with path.open("xb") as dump:
            subprocess.run(
                ["pg_dump", "-Fc", "-w", "--snapshot", snapshot],
                stdout=dump,
                env=env,
                check=True,
            )
    print("Source", expected)
    return expected


def restore(path):
    container = run(
        "docker",
        "run",
        "--rm",
        "-d",
        "--network",
        "none",
        "-e",
        "POSTGRES_PASSWORD",
        "postgres:17",
        env=dict(os.environ, POSTGRES_PASSWORD=secrets.token_hex(32)),
    )
    try:
        for _ in range(60):
            if (
                subprocess.call(
                    [
                        "docker",
                        "exec",
                        container,
                        "pg_isready",
                        "-h",
                        "127.0.0.1",
                        "-U",
                        "postgres",
                    ],
                    stdout=subprocess.DEVNULL,
                )
                == 0
            ):
                break
            time.sleep(1)
        with path.open("rb") as dump:
            run(
                "docker",
                "exec",
                "-i",
                container,
                "pg_restore",
                "--exit-on-error",
                "--no-owner",
                "--no-acl",
                "-U",
                "postgres",
                "-d",
                "postgres",
                stdin=dump,
            )
        actual = run(
            "docker", "exec", container, "psql", "-U", "postgres", "-Atc", query
        )
        print("Restored", actual)
        return actual
    finally:
        run("docker", "stop", container)


if __name__ == "__main__":
    target = Path(sys.argv[1]).resolve()
    if Path(__file__).resolve().parents[1] in target.parents:
        raise ValueError("Choose a private directory outside the repository")
    if sys.argv[2:] == ["--restore-only"]:
        restore(target)
    else:
        expected = backup(target)
        if restore(target) != expected:
            sys.exit("Verification failed")
