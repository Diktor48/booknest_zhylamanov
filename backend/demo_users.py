"""Set credentials only for the two pre-existing lab fixtures."""

import argparse
import warnings
from getpass import GetPassWarning, getpass

import psycopg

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
    parser.add_argument("--test", action="store_true", help="Use booknest_9_test")
    database = "booknest_9_test" if parser.parse_args().test else "booknest_9"
    with psycopg.connect(
        host="localhost",
        dbname=database,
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
