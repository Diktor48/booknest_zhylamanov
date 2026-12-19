from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Book, Loan, User
from app.repositories import books, catalog
from app.schemas.loans import LoanCreate, LoanRead
from app.services.catalog import require, transaction


def issue(db: Session, data: LoanCreate) -> LoanRead:
    with transaction(db):
        require(db, User, data.user_id)
        book = require(db, Book, data.book_id, lock=True)
        # A separate READ COMMITTED statement sees the previous lock holder's commit.
        remaining = book.total_copies - books.in_use(db, book.id)
        if not book.enabled or remaining < data.copies:
            raise HTTPException(409, "Not enough available copies")
        loan = Loan(**data.model_dump())
        catalog.save(db, loan)
        return LoanRead.model_validate(loan, from_attributes=True)
