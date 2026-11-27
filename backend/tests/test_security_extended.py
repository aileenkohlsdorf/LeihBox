"""Security tests: token tampering, SQL injection, password hashing."""
from datetime import datetime, timedelta, timezone

import jwt
from sqlmodel import select

from app.database.connection import settings
from app.models import User


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def make_token(sub, *, key=None, minutes=30, algorithm="HS256"):
    payload = {"sub": str(sub), "exp": datetime.now(timezone.utc) + timedelta(minutes=minutes)}
    return jwt.encode(payload, key or settings.JWT_SECRET_KEY, algorithm=algorithm)


# ---------- JWT ----------

def test_expired_token_is_rejected(client, user_factory):
    user_factory("expired", "expired@example.com")
    token = make_token(1, minutes=-1)
    assert client.get("/auth/me", headers=auth(token)).status_code == 401


def test_token_with_wrong_secret_is_rejected(client, user_factory):
    user_factory("wrongkey", "wrongkey@example.com")
    token = make_token(1, key="ein-ganz-anderer-schluessel-0123456789abcdef")
    assert client.get("/auth/me", headers=auth(token)).status_code == 401


def test_unsigned_token_alg_none_is_rejected(client, user_factory):
    user_factory("nonealg", "nonealg@example.com")
    token = jwt.encode({"sub": "1"}, key=None, algorithm="none")
    assert client.get("/auth/me", headers=auth(token)).status_code == 401


def test_token_without_sub_is_rejected(client):
    token = jwt.encode(
        {"exp": datetime.now(timezone.utc) + timedelta(minutes=5)},
        settings.JWT_SECRET_KEY,
        algorithm="HS256",
    )
    assert client.get("/auth/me", headers=auth(token)).status_code == 401


def test_token_of_deleted_user_is_rejected(client, user_factory, db_session):
    token = user_factory("deleted", "deleted@example.com")
    user = db_session.exec(select(User).where(User.email == "deleted@example.com")).first()
    db_session.delete(user)
    db_session.commit()
    assert client.get("/auth/me", headers=auth(token)).status_code == 401


def test_user_cannot_make_himself_admin_with_forged_role(client, user_factory):
    """The role is not in the token; it is read from the database on every request."""
    token = user_factory("forger", "forger@example.com")
    payload = jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=["HS256"])
    payload["role"] = "admin"
    forged = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm="HS256")
    assert client.get("/loans/", headers=auth(forged)).status_code == 403


def test_wrong_auth_scheme_is_rejected(client, user_factory):
    token = user_factory("basic", "basic@example.com")
    response = client.get("/auth/me", headers={"Authorization": f"Basic {token}"})
    assert response.status_code == 401


# ---------- Passwords ----------

def test_password_is_stored_as_argon2_hash(client, db_session):
    client.post(
        "/auth/register",
        json={"username": "hashme", "email": "hash@example.com", "password": "GeheimesPasswort1"},
    )
    user = db_session.exec(select(User).where(User.email == "hash@example.com")).first()
    assert user.password_hash != "GeheimesPasswort1"
    assert user.password_hash.startswith("$argon2")


def test_login_error_does_not_reveal_if_email_exists(client, user_factory):
    user_factory("exists", "exists@example.com")
    wrong_password = client.post(
        "/auth/login", json={"email": "exists@example.com", "password": "FalschesPasswort1"}
    )
    unknown_email = client.post(
        "/auth/login", json={"email": "gibtsnicht@example.com", "password": "FalschesPasswort1"}
    )
    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()


def test_registration_cannot_set_admin_role(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "sneaky",
            "email": "sneaky@example.com",
            "password": "SicheresPasswort1",
            "role": "admin",
        },
    )
    assert response.status_code == 201
    assert response.json()["role"] == "user"


# ---------- SQL injection ----------

SQL_PAYLOADS = ["' OR '1'='1", "admin'--", "'; DROP TABLE user; --", "1; DELETE FROM device"]


def test_sql_injection_in_login_is_rejected(client, user_factory):
    user_factory("victim", "victim@example.com")
    for payload in SQL_PAYLOADS:
        response = client.post(
            "/auth/login", json={"email": "victim@example.com", "password": payload}
        )
        assert response.status_code == 401


def test_sql_injection_in_email_field_is_invalid_input(client):
    response = client.post(
        "/auth/login", json={"email": "' OR 1=1 --", "password": "egal-egal-egal"}
    )
    assert response.status_code == 422


def test_sql_injection_strings_are_stored_as_plain_text(client, admin_token):
    for i, payload in enumerate(SQL_PAYLOADS):
        response = client.post(
            "/devices/",
            headers=auth(admin_token),
            json={"name": payload, "inventory_number": f"SQL-{i}", "description": payload},
        )
        assert response.status_code == 201
        assert response.json()["name"] == payload

    # tables still exist and all devices are there
    devices = client.get("/devices/", headers=auth(admin_token)).json()
    assert len(devices) == len(SQL_PAYLOADS)
    assert client.get("/auth/me", headers=auth(admin_token)).status_code == 200


def test_sql_injection_in_path_parameter_is_rejected(client, admin_token):
    response = client.get("/devices/1 OR 1=1", headers=auth(admin_token))
    assert response.status_code == 422


# ---------- Headers / error messages ----------

def test_security_headers_on_successful_response(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"


def test_cors_rejects_foreign_origin(client):
    response = client.options(
        "/auth/login",
        headers={"Origin": "https://evil.example.com", "Access-Control-Request-Method": "POST"},
    )
    assert "access-control-allow-origin" not in response.headers


def test_error_response_contains_no_internal_details(client, admin_token):
    response = client.get("/devices/999999", headers=auth(admin_token))
    assert response.status_code == 404
    body = response.text.lower()
    for leak in ("traceback", "sqlalchemy", "select ", "file \""):
        assert leak not in body
