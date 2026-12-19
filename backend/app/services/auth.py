import secrets

import jwt
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.core.security import TokenKind, hash_password, issue_token, subject, verify_password
from app.models import User
from app.repositories import catalog, users
from app.schemas.auth import Tokens, UserRead

_dummy = hash_password(secrets.token_urlsafe(24) + "A1")


def unauthorized():
    return HTTPException(401, "Invalid credentials", headers={"WWW-Authenticate": "Bearer"})


def register(db, data):
    try:
        with db.begin():
            user = User(
                email=data.email.lower(),
                is_active=True,
                password_hash=hash_password(data.password.get_secret_value()),
            )
            catalog.save(db, user)
            return UserRead.model_validate(user, from_attributes=True)
    except IntegrityError as exc:
        if exc.orig.diag.constraint_name == "users_email_key":
            raise HTTPException(409, "Email already registered") from None
        raise HTTPException(422, "Invalid registration") from None


def login(db, email, password):
    user = users.by_email(db, email.strip()) if "\x00" not in email else None
    digest = user.password_hash if user and user.password_hash else _dummy
    valid = verify_password(password, digest)
    if not valid or not user or not user.is_active:
        raise unauthorized()
    return Tokens(
        access_token=issue_token(user.id, user.role, "access"),
        refresh_token=issue_token(user.id, user.role, "refresh"),
    )


def resolve(db, token: str, kind: TokenKind) -> User:
    try:
        uid = subject(token, kind)
    except jwt.InvalidTokenError:
        raise unauthorized() from None
    user = catalog.fetch(db, User, uid)
    if user is None or not user.is_active:
        raise unauthorized()
    return user
