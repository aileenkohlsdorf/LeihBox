from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from app.database.session import get_session
from app.core.dependencies import get_current_user, require_admin
from app.models.loan import Loan
from app.models.user import User
from app.schemas.loan import LoanCreate, LoanRead, LoanStatusUpdate
from app.services.loan_service import (
    create_loan,
    get_loans_for_user,
    get_all_loans,
    update_loan_status
)

router = APIRouter()

def prepare_loan_response(loan: Loan) -> LoanRead:
    return LoanRead(
        **loan.model_dump(),
        username=loan.user.username
    )

@router.post(
    "/",
    response_model=LoanRead,
    status_code=status.HTTP_201_CREATED
)
def request_loan(
    loan_data: LoanCreate,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    try:
        loan = create_loan(session, current_user.id, loan_data)
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )
    return prepare_loan_response(loan)

@router.get("/my", response_model=list[LoanRead])
def read_my_loans(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_user)
):
    return [
        prepare_loan_response(loan)
        for loan in get_loans_for_user(session, current_user.id)
    ]

@router.get("/", response_model=list[LoanRead])
def read_all_loans(
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    return [prepare_loan_response(loan) for loan in get_all_loans(session)]

@router.patch("/{loan_id}/status", response_model=LoanRead)
def change_loan_status(
    loan_id: int,
    status_data: LoanStatusUpdate,
    session: Session = Depends(get_session),
    admin: User = Depends(require_admin)
):
    try:
        loan = update_loan_status(
            session,
            loan_id,
            status_data.status
        )
    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Die Ausleihe wurde nicht gefunden."
        )
    return prepare_loan_response(loan)
