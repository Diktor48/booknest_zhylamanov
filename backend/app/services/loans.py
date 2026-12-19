from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Book, Loan, User
from app.repositories import books, catalog, loans
from app.schemas.loans import LoanCreate, LoanRead
from app.services.catalog import require, transaction


def issue(db: Session, data: LoanCreate, user: User) -> LoanRead:
    with transaction(db):
        owner = user.id
        if user.role == "librarian" and data.user_id is not None:
            owner = require(db, User, data.user_id).id
        book = require(db, Book, data.book_id, lock=True)
        # A separate READ COMMITTED statement sees the previous lock holder's commit.
        remaining = book.total_copies - books.in_use(db, book.id)
        if not book.enabled or remaining < data.copies:
            raise HTTPException(409, "Not enough available copies")
        loan = Loan(user_id=owner, **data.model_dump(exclude={"user_id"}))
        catalog.save(db, loan)
        return LoanRead.model_validate(loan, from_attributes=True)


def owner_filter(user):
    return None if user.role == "librarian" else user.id


def find_loan(db, user, key, *, lock):
    loan = loans.visible(db, owner_filter(user), key, lock=lock)
    if loan is None:
        raise HTTPException(404, "Loan not found")
    return loan


def listing(db, user):
    return [
        LoanRead.model_validate(item, from_attributes=True)
        for item in loans.visible(db, owner_filter(user))
    ]


def return_book(db, loan):
    with transaction(db):
        if loan.returned_at is not None:
            raise HTTPException(409, "Already returned")
        loan.returned_at = date.today()
        catalog.save(db, loan)
        return LoanRead.model_validate(loan, from_attributes=True)
