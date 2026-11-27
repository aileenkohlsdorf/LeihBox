from sqlmodel import Session, select
from app.models.device import Device
from app.models.loan import Loan
from app.schemas.loan import LoanCreate


def create_loan(
    session: Session,
    user_id: int,
    loan_data: LoanCreate
) -> Loan:
    if loan_data.end_date < loan_data.start_date:
        raise ValueError(
            "Das Enddatum darf nicht vor dem Startdatum liegen."
        )

    device = session.get(Device, loan_data.device_id)
    if not device:
        raise ValueError("Das Gerät wurde nicht gefunden.")

    if device.status != "available":
        raise ValueError(
            "Dieses Gerät ist aktuell nicht verfügbar."
        )

    overlapping_loan = session.exec(
        select(Loan).where(
            Loan.device_id == loan_data.device_id,
            Loan.status == "approved",
            Loan.start_date <= loan_data.end_date,
            Loan.end_date >= loan_data.start_date
        )
    ).first()

    if overlapping_loan:
        raise ValueError(
            "Das Gerät ist im gewünschten Zeitraum bereits verliehen."
        )

    loan = Loan(
        user_id=user_id,
        device_id=loan_data.device_id,
        start_date=loan_data.start_date,
        end_date=loan_data.end_date,
        status="pending"
    )
    session.add(loan)
    session.commit()
    session.refresh(loan)
    return loan

def get_loans_for_user(session: Session, user_id: int) -> list[Loan]:
    return session.exec(
        select(Loan).where(Loan.user_id == user_id)
    ).all()

def get_all_loans(session: Session) -> list[Loan]:
    return session.exec(select(Loan)).all()

def update_loan_status(
    session: Session,
    loan_id: int,
    new_status: str
) -> Loan | None:
    loan = session.get(Loan, loan_id)
    if not loan:
        return None

    allowed_transitions = {
        "pending": ["approved", "rejected"],
        "approved": ["returned"]
    }

    if new_status not in allowed_transitions.get(loan.status, []):
        raise ValueError(
            "Dieser Statuswechsel ist nicht erlaubt."
        )

    if new_status == "approved":
        device = session.get(Device, loan.device_id)

        if not device:
            raise ValueError("Das Gerät wurde nicht gefunden.")

        if device.status != "available":
            raise ValueError(
                "Das Gerät ist technisch nicht verfügbar und kann nicht genehmigt werden."
            )

        overlapping_loan = session.exec(
            select(Loan).where(
                Loan.device_id == loan.device_id,
                Loan.status == "approved",
                Loan.id != loan.id,
                Loan.start_date <= loan.end_date,
                Loan.end_date >= loan.start_date
            )
        ).first()

        if overlapping_loan:
            raise ValueError(
                "Das Gerät ist im gewünschten Zeitraum bereits verliehen."
            )

    loan.status = new_status
    session.add(loan)
    session.commit()
    session.refresh(loan)
    return loan
