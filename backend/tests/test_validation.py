"""Input validation (BSI CON.10): invalid input is rejected with 422."""


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def register(client, **overrides):
    data = {"username": "valid_user", "email": "valid@example.com", "password": "SicheresPasswort1"}
    data.update(overrides)
    return client.post("/auth/register", json=data)


def test_password_too_short(client):
    assert register(client, password="kurz123").status_code == 422


def test_username_too_short(client):
    assert register(client, username="ab").status_code == 422


def test_invalid_email(client):
    assert register(client, email="keine-email").status_code == 422


def test_device_name_too_long(client, admin_token):
    response = client.post(
        "/devices/", headers=auth(admin_token), json={"name": "x" * 101, "inventory_number": "V-2"}
    )
    assert response.status_code == 422


def test_device_invalid_icon(client, admin_token):
    response = client.post(
        "/devices/",
        headers=auth(admin_token),
        json={"name": "Laptop", "inventory_number": "V-4", "icon": "auto"},
    )
    assert response.status_code == 422
