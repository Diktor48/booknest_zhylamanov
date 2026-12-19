from fastapi import APIRouter

from app.core.responses import error_response
from app.database import DB
from app.schemas.loans import LoanCreate, LoanRead
from app.services.loans import issue

router = APIRouter(prefix="/loans", tags=["Loans"])


@router.post(
    "",
    status_code=201,
    summary="Issue a book",
    responses={
        404: error_response("User or book not found"),
        409: error_response("Not enough available copies"),
    },
)
def create_loan(db: DB, data: LoanCreate) -> LoanRead:
    return issue(db, data)
