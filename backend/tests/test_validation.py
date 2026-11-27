"""Input validation (BSI CON.10): invalid input is rejected with 422."""


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def register(client, **overrides):
    data = {"username": "valid_user", "email": "valid@example.com", "password": "SicheresPasswort1"}
    data.update(overrides)
    return client.post("/auth/register", json=data)


def test_password_too_short(client):
    assert register(client, password="kurz123").status_code == 422


def test_password_too_long(client):
    assert register(client, password="x" * 129).status_code == 422


def test_username_too_short(client):
    assert register(client, username="ab").status_code == 422


def test_username_too_long(client):
    assert register(client, username="a" * 31).status_code == 422


def test_invalid_email(client):
    assert register(client, email="keine-email").status_code == 422


def test_missing_fields(client):
    assert client.post("/auth/register", json={}).status_code == 422


def test_device_name_empty(client, admin_token):
    response = client.post(
        "/devices/", headers=auth(admin_token), json={"name": "", "inventory_number": "V-1"}
    )
    assert response.status_code == 422


def test_device_name_too_long(client, admin_token):
    response = client.post(
        "/devices/", headers=auth(admin_token), json={"name": "x" * 101, "inventory_number": "V-2"}
    )
    assert response.status_code == 422


def test_device_description_too_long(client, admin_token):
    response = client.post(
        "/devices/",
        headers=auth(admin_token),
        json={"name": "Laptop", "inventory_number": "V-3", "description": "x" * 501},
    )
    assert response.status_code == 422


def test_device_invalid_icon(client, admin_token):
    response = client.post(
        "/devices/",
        headers=auth(admin_token),
        json={"name": "Laptop", "inventory_number": "V-4", "icon": "auto"},
    )
    assert response.status_code == 422


def test_device_invalid_status(client, admin_token, device_factory):
    device_id = device_factory("V-5")
    response = client.put(
        f"/devices/{device_id}", headers=auth(admin_token), json={"status": "kaputt"}
    )
    assert response.status_code == 422


def test_loan_end_before_start_message(client, user_factory, device_factory):
    token = user_factory("dates", "dates@example.com")
    device_id = device_factory("V-6")
    response = client.post(
        "/loans/",
        headers=auth(token),
        json={"device_id": device_id, "start_date": "2027-01-10", "end_date": "2027-01-05"},
    )
    assert response.status_code == 422
    assert "Das Enddatum darf nicht vor dem Startdatum liegen." in response.text


def test_loan_invalid_date_format(client, user_factory, device_factory):
    token = user_factory("format", "format@example.com")
    device_id = device_factory("V-7")
    response = client.post(
        "/loans/",
        headers=auth(token),
        json={"device_id": device_id, "start_date": "morgen", "end_date": "2027-01-05"},
    )
    assert response.status_code == 422
