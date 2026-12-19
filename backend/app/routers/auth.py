from typing import Annotated

from fastapi import APIRouter, Depends, Response
from fastapi.security import OAuth2PasswordRequestForm

from app.core.responses import error_response
from app.core.security import issue_token
from app.database import DB
from app.dependencies import Current
from app.schemas.auth import Access, Refresh, Register, Tokens, UserRead
from app.services import auth

router = APIRouter(prefix="/auth", tags=["Authentication"])
errors = {401: error_response("Invalid credentials")}


@router.post(
    "/register", status_code=201, responses={409: error_response("Email already registered")}
)
def register(db: DB, data: Register) -> UserRead:
    """Create a member account. Use letters and digits, 8+ characters, up to 72 UTF-8 bytes."""
    return auth.register(db, data)


@router.post("/token", responses=errors)
def login(
    db: DB, form: Annotated[OAuth2PasswordRequestForm, Depends()], response: Response
) -> Tokens:
    """Enter your email as username to obtain access and refresh tokens."""
    response.headers["Cache-Control"] = "no-store"
    return auth.login(db, form.username, form.password)


@router.post("/refresh", responses=errors)
def refresh(db: DB, data: Refresh, response: Response) -> Access:
    """Exchange an active user's refresh token for a 15-minute access token."""
    user = auth.resolve(db, data.refresh_token.get_secret_value(), "refresh")
    response.headers["Cache-Control"] = "no-store"
    return Access(access_token=issue_token(user.id, user.role, "access"))


@router.get("/me", responses=errors)
def me(user: Current) -> UserRead:
    """Return the current account's public fields."""
    return UserRead.model_validate(user, from_attributes=True)
