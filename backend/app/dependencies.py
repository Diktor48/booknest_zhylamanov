from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer

from app.database import DB
from app.models import Loan, User
from app.services.auth import resolve
from app.services.loans import find_loan

oauth = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(db: DB, token: Annotated[str, Depends(oauth)]) -> User:
    return resolve(db, token, "access")


Current = Annotated[User, Depends(get_current_user)]


def require_role(role: str):
    def check(user: Current) -> User:
        if user.role != role:
            raise HTTPException(403, "Insufficient permissions")
        return user

    return check


librarian = require_role("librarian")


def owned_loan(db: DB, user: Current, loan_id: UUID, request: Request) -> Loan:
    return find_loan(db, user, loan_id, lock=request.method == "POST")


OwnedLoan = Annotated[Loan, Depends(owned_loan)]
