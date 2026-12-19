import argparse
import warnings
from getpass import GetPassWarning, getpass

import psycopg
from dotenv import dotenv_values
from sqlalchemy.engine import make_url

from app.core.security import hash_password


def provision(conn, passwords):
    for email, role in [("member1@example.org", "member"), ("member9@example.org", "librarian")]:
        password = passwords[email]
        digest = hash_password(password)
        if (
            conn.execute(
                "UPDATE users SET password_hash=%s,is_active=true WHERE email=%s AND role=%s",
                (digest, email, role),
            ).rowcount
            != 1
        ):
            raise RuntimeError("Missing demo account")


if __name__ == "__main__":
    warnings.simplefilter("error", GetPassWarning)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--test", action="store_true", help="Use the isolated test database")
    key = "TEST_DATABASE_URL" if parser.parse_args().test else "DATABASE_URL"
    url = make_url(dotenv_values(".env")[key])
    if not url.database.startswith("booknest_10"):
        raise RuntimeError("Use a lab 10 database")
    with psycopg.connect(
        host=url.host,
        port=url.port,
        dbname=url.database,
        user="postgres",
        password=getpass("PostgreSQL postgres: "),
    ) as conn:
        provision(
            conn,
            {
                f"member{i}@example.org": getpass(f"New password for member{i}@example.org: ")
                for i in (1, 9)
            },
        )
