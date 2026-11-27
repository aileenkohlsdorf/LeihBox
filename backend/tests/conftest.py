import os

# Tests run without a .env file: in-memory SQLite and a test key.
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET_KEY", "test-schluessel-nur-fuer-pytest-0123456789abcdef")

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, Session, create_engine, select
from sqlalchemy.pool import StaticPool
from app.main import app
from app.database.session import get_session
from app.models import User, Device, Loan
from app.core.rate_limiter import limiter

@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    SQLModel.metadata.create_all(engine)
    yield engine

    SQLModel.metadata.drop_all(engine)
    engine.dispose()

@pytest.fixture
def db_session(test_engine):
    with Session(test_engine) as session:
        yield session

@pytest.fixture
def client(test_engine):
    def override_get_session():
        with Session(test_engine) as session:
            yield session

    app.dependency_overrides[get_session] = override_get_session

    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def admin_token(client, db_session):
    client.post(
        "/auth/register",
        json={
            "username": "admin",
            "email": "admin@example.com",
            "password": "AdminTest123!"
        }
    )

    admin = db_session.exec(
        select(User).where(User.email == "admin@example.com")
    ).first()

    admin.role = "admin"
    db_session.add(admin)
    db_session.commit()

    response = client.post(
        "/auth/login",
        json={
            "email": "admin@example.com",
            "password": "AdminTest123!"
        }
    )

    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture
def user_factory(client):
    def create_user(username, email):
        registration = client.post(
            "/auth/register",
            json={
                "username": username,
                "email": email,
                "password": "TestPasswort123!"
            }
        )
        assert registration.status_code == 201

        login = client.post(
            "/auth/login",
            json={
                "email": email,
                "password": "TestPasswort123!"
            }
        )

        assert login.status_code == 200
        return login.json()["access_token"]
    return create_user

@pytest.fixture
def device_factory(client, admin_token):
    def create_device(inventory_number):
        response = client.post(
            "/devices/",
            headers={"Authorization": f"Bearer {admin_token}"},
            json={
                "name": "Test Laptop",
                "description": "Testgerät",
                "inventory_number": inventory_number
            }
        )

        assert response.status_code == 201
        return response.json()["id"]
    return create_device

@pytest.fixture(autouse=True)
def reset_rate_limiter():
    limiter.reset()
    yield
    limiter.reset()