from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.database import DB
from app.models import User
from app.services.auth import resolve

oauth = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(db: DB, token: Annotated[str, Depends(oauth)]) -> User:
    return resolve(db, token, "access")


Current = Annotated[User, Depends(get_current_user)]
