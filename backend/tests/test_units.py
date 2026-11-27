"""Unit tests: single functions without HTTP."""
from datetime import date

import pytest

from app.core.security import create_access_token, decode_access_token
from app.models import Device, Loan, User
from app.services.loan_service import update_loan_status
from app.services.user_service import password_hasher, verify_password


def test_token_roundtrip_contains_user_id_and_expiry():
    payload = decode_access_token(create_access_token(42))
    assert payload["sub"] == "42"
    assert "exp" in payload


def test_verify_password_correct_and_wrong():
    hashed = password_hasher.hash("RichtigesPasswort1")
    assert verify_password("RichtigesPasswort1", hashed) is True
    assert verify_password("FalschesPasswort1", hashed) is False


def test_verify_password_with_broken_hash_returns_false():
    assert verify_password("egal", "kein-gueltiger-hash") is False


def test_same_password_gives_different_hashes():
    assert password_hasher.hash("GleichesPasswort1") != password_hasher.hash("GleichesPasswort1")


@pytest.fixture
def loan(db_session):
    user = User(username="unit", email="unit@example.com", password_hash="x")
    device = Device(name="Laptop", inventory_number="UNIT-1")
    db_session.add(user)
    db_session.add(device)
    db_session.commit()
    loan = Loan(
        user_id=user.id,
        device_id=device.id,
        start_date=date(2027, 1, 1),
        end_date=date(2027, 1, 5),
    )
    db_session.add(loan)
    db_session.commit()
    return loan


@pytest.mark.parametrize(
    "path",
    [
        ["approved"],
        ["rejected"],
        ["approved", "returned"],
    ],
)
def test_allowed_status_transitions(db_session, loan, path):
    for status in path:
        assert update_loan_status(db_session, loan.id, status).status == status


@pytest.mark.parametrize(
    "path, forbidden",
    [
        ([], "returned"),  # pending -> returned
        ([], "pending"),
        (["rejected"], "approved"),
        (["approved", "returned"], "approved"),
    ],
)
def test_forbidden_status_transitions(db_session, loan, path, forbidden):
    for status in path:
        update_loan_status(db_session, loan.id, status)
    with pytest.raises(ValueError):
        update_loan_status(db_session, loan.id, forbidden)


def test_update_status_of_missing_loan_returns_none(db_session):
    assert update_loan_status(db_session, 12345, "approved") is None
