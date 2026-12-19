"""Set credentials only for the two pre-existing lab fixtures."""

from getpass import getpass

import bcrypt
import psycopg


def provision(conn, passwords):
    for email, role in [("member1@example.org", "member"), ("member9@example.org", "librarian")]:
        password = passwords[email]
        if not (
            len(password) >= 8
            and len(password.encode()) <= 72
            and any(c.isalpha() for c in password)
            and any(c.isdigit() for c in password)
        ):
            raise ValueError("Use letters and digits, at least 8 characters, at most 72 bytes")
        digest = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        if (
            conn.execute(
                "UPDATE users SET password_hash=%s,is_active=true WHERE email=%s AND role=%s",
                (digest, email, role),
            ).rowcount
            != 1
        ):
            raise RuntimeError("Missing demo account")


if __name__ == "__main__":
    with psycopg.connect(
        host="localhost",
        dbname="booknest_9",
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
