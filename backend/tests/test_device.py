def test_read_devices_requires_login(client):
    response = client.get("/devices/")
    assert response.status_code == 401

def test_create_device(client, admin_token):
    response = client.post(
        "/devices/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "Test Laptop",
            "description": "Ein Testgerät",
            "inventory_number": "TEST-001"
        }
    )
    assert response.status_code == 201, response.text
    assert response.json()["name"] == "Test Laptop"
    assert response.json()["inventory_number"] == "TEST-001"

def test_normal_user_cannot_create_device(client):
    client.post(
        "/auth/register",
        json={
            "username": "user",
            "email": "user@example.com",
            "password": "UserTest123!"
        }
    )
    login = client.post(
        "/auth/login",
        json={
            "email": "user@example.com",
            "password": "UserTest123!"
        }
    )
    token = login.json()["access_token"]
    response = client.post(
        "/devices/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Test Laptop",
            "description": "Ein Testgerät",
            "inventory_number": "TEST-002"
        }
    )
    assert response.status_code == 403

def test_get_all_devices(client, admin_token, device_factory):
    device_factory("GET-001")
    device_factory("GET-002")

    response = client.get(
        "/devices/",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert len(response.json()) == 2

def test_get_device_by_id(client, admin_token, device_factory):
    device_id = device_factory("GET-003")
    response = client.get(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    assert response.json()["inventory_number"] == "GET-003"

def test_get_nonexistent_device(client, admin_token):
    response = client.get(
        "/devices/9999",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 404

def test_update_device(client, admin_token, device_factory):
    device_id = device_factory("UPDATE-001")
    response = client.put(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "Aktualisierter Laptop",
            "description": "Neue Beschreibung"
        }
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Aktualisierter Laptop"
    assert response.json()["description"] == "Neue Beschreibung"

def test_duplicate_inventory_number_rejected(
    client, admin_token, device_factory
):
    first_id = device_factory("DUPLICATE-001")
    second_id = device_factory("DUPLICATE-002")

    response = client.put(
        f"/devices/{second_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"inventory_number": "DUPLICATE-001"}
    )
    assert response.status_code == 400

def test_delete_device(client, admin_token, device_factory):
    device_id = device_factory("DELETE-001")

    response = client.delete(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200

    check = client.get(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert check.status_code == 404

def test_cannot_delete_device_with_loans(
    client, admin_token, user_factory, device_factory
):
    user_token = user_factory("loanuser", "loanuser@example.com")
    device_id = device_factory("DELETE-002")

    client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    )

    response = client.delete(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 400

def test_normal_user_cannot_create_device(client, user_factory):
    token = user_factory(
        "normaluser",
        "normal@example.com"
    )

    response = client.post(
        "/devices/",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "name": "Testgerät",
            "description": "Ein Testgerät",
            "inventory_number": "TEST-999"
        }
    )
    assert response.status_code == 403
    assert response.json()["detail"] == (
        "Keine Berechtigung. Admin-Rechte erforderlich."
    )

def test_create_device_duplicate_inventory_number(client, admin_token, device_factory):
    device_factory("TEST-100")

    response = client.post(
        "/devices/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "name": "Zweites Testgerät",
            "description": "Doppelte Inventarnummer",
            "inventory_number": "TEST-100"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Diese Inventarnummer existiert bereits."
    )

def test_update_nonexistent_device(client, admin_token):
    response = client.put(
        "/devices/99999",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"name": "Geändertes Gerät"}
    )
    assert response.status_code == 404

def test_delete_nonexistent_device(client, admin_token):
    response = client.delete(
        "/devices/99999",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 404