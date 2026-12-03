"""Access control (RBAC) and the complete loan flow as used by the frontend."""
from datetime import date, timedelta


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def iso(days_from_today):
    return (date.today() + timedelta(days=days_from_today)).isoformat()


# ---------- Not logged in: 401 ----------

def test_protected_endpoints_require_login(client):
    for method, path in [
        ("get", "/devices/1"),
        ("post", "/devices/"),
        ("put", "/devices/1"),
        ("delete", "/devices/1"),
        ("post", "/loans/"),
        ("get", "/loans/my"),
        ("get", "/loans/"),
        ("patch", "/loans/1/status"),
    ]:
        response = getattr(client, method)(path)
        assert response.status_code == 401, (method, path)


# ---------- Normal user: 403 on admin endpoints ----------

def test_user_cannot_use_admin_endpoints(client, user_factory, device_factory):
    token = user_factory("normal", "normal@example.com")
    device_id = device_factory("RBAC-1")

    assert client.get("/loans/", headers=auth(token)).status_code == 403
    assert client.put(
        f"/devices/{device_id}", headers=auth(token), json={"name": "gehackt"}
    ).status_code == 403
    assert client.delete(f"/devices/{device_id}", headers=auth(token)).status_code == 403


# ---------- Icon (chosen by the admin, shown in the frontend) ----------

def test_device_icon_default_and_custom(client, admin_token, device_factory):
    default_id = device_factory("ICON-1")
    assert client.get(f"/devices/{default_id}", headers=auth(admin_token)).json()["icon"] == "laptop"

    created = client.post(
        "/devices/",
        headers=auth(admin_token),
        json={"name": "Beamer", "inventory_number": "ICON-2", "icon": "beamer"},
    )
    assert created.status_code == 201
    assert created.json()["icon"] == "beamer"

    updated = client.put(
        f"/devices/{default_id}", headers=auth(admin_token), json={"icon": "tablet"}
    )
    assert updated.json()["icon"] == "tablet"


# ---------- Loan contains the username (for the admin view) ----------

def test_loan_response_contains_username(client, admin_token, user_factory, device_factory):
    token = user_factory("anna", "anna@example.com")
    device_id = device_factory("NAME-1")
    created = client.post(
        "/loans/",
        headers=auth(token),
        json={"device_id": device_id, "start_date": iso(1), "end_date": iso(3)},
    )
    assert created.json()["username"] == "anna"
    assert client.get("/loans/my", headers=auth(token)).json()[0]["username"] == "anna"
    assert client.get("/loans/", headers=auth(admin_token)).json()[0]["username"] == "anna"


# ---------- Complete flow ----------

def test_full_loan_lifecycle_updates_availability(client, admin_token, user_factory, device_factory):
    token = user_factory("lifecycle", "lifecycle@example.com")
    device_id = device_factory("FLOW-1")

    def availability():
        return client.get(f"/devices/{device_id}", headers=auth(token)).json()["availability"]

    assert availability() == "available"

    loan = client.post(
        "/loans/",
        headers=auth(token),
        json={"device_id": device_id, "start_date": iso(0), "end_date": iso(5)},
    ).json()
    assert loan["status"] == "pending"
    assert availability() == "available"  # a request alone blocks nothing

    approved = client.patch(
        f"/loans/{loan['id']}/status", headers=auth(admin_token), json={"status": "approved"}
    )
    assert approved.json()["status"] == "approved"
    assert availability() == "loaned"

    returned = client.patch(
        f"/loans/{loan['id']}/status", headers=auth(admin_token), json={"status": "returned"}
    )
    assert returned.json()["status"] == "returned"
    assert availability() == "available"

    # returned is a final state
    again = client.patch(
        f"/loans/{loan['id']}/status", headers=auth(admin_token), json={"status": "approved"}
    )
    assert again.status_code == 400


def test_admin_promotion_script(test_engine, monkeypatch, client):
    """python -m app.database.create_admin <email> turns a user into an admin."""
    from sqlmodel import Session, select
    from app.database import create_admin
    from app.models import User

    client.post(
        "/auth/register",
        json={"username": "lehrer", "email": "lehrer@example.com", "password": "SicheresPasswort1"},
    )
    monkeypatch.setattr(create_admin, "engine", test_engine)
    create_admin.make_admin("lehrer@example.com")

    with Session(test_engine) as session:
        user = session.exec(select(User).where(User.email == "lehrer@example.com")).first()
        assert user.role == "admin"
