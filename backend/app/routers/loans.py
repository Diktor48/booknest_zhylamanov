from fastapi import APIRouter

from app.core.responses import error_response
from app.database import DB
from app.dependencies import Current, OwnedLoan
from app.schemas.loans import LoanCreate, LoanRead
from app.services.loans import issue, listing, return_book

router = APIRouter(
    prefix="/loans",
    tags=["Loans"],
    responses={
        401: error_response("Authentication required"),
        404: error_response("Loan not found"),
    },
)


@router.post(
    "",
    status_code=201,
    summary="Issue a book",
    responses={
        404: error_response("User or book not found"),
        409: error_response("Not enough available copies"),
    },
)
def create_loan(db: DB, data: LoanCreate, user: Current) -> LoanRead:
    return issue(db, data, user)


@router.get("")
def list_loans(db: DB, user: Current) -> list[LoanRead]:
    """List own loans, or all loans for librarians."""
    return listing(db, user)


@router.get("/{loan_id}")
def get_loan(loan: OwnedLoan) -> LoanRead:
    """Read a visible loan."""
    return LoanRead.model_validate(loan, from_attributes=True)


@router.post("/{loan_id}/return", responses={409: error_response("Already returned")})
def close_loan(db: DB, loan: OwnedLoan) -> LoanRead:
    """Return all copies on a visible loan once."""
    return return_book(db, loan)
