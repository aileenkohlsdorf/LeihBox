def test_register(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "test@example.com"
    assert data["role"] == "user"
    assert "password_hash" not in data

def test_login(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "FalschesPasswort123!"
        }
    )
    assert response.status_code == 401

def test_me_without_token(client):
    response = client.get("/auth/me")
    assert response.status_code == 401

def test_me_with_invalid_token(client):
    response = client.get(
        "/auth/me",
        headers={"Authorization": "Bearer abc123ungueltig"}
    )
    assert response.status_code == 401

def test_me_with_valid_token(client):
    client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    login_response = client.post(
        "/auth/login",
        json={
            "email": "test@example.com",
            "password": "MeinTestPasswort123!"
        }
    )
    token = login_response.json()["access_token"]
    response = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

def test_login_rate_limit(client):
    for attempt in range(5):
        response = client.post(
            "/auth/login",
            json={
                "email": "unknown@example.com",
                "password": "FalschesPasswort123!"
            }
        )
        assert response.status_code == 401

    response = client.post(
        "/auth/login",
        json={
            "email": "unknown@example.com",
            "password": "FalschesPasswort123!"
        }
    )
    assert response.status_code == 429

def test_register_duplicate_email(client):
    first_response = client.post(
        "/auth/register",
        json={
            "username": "user1",
            "email": "user@example.com",
            "password": "SicheresPasswort123!"
        }
    )
    assert first_response.status_code == 201
    second_response = client.post(
        "/auth/register",
        json={
            "username": "user2",
            "email": "user@example.com",
            "password": "SicheresPasswort123!"
        }
    )
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == (
        "Diese E-Mail-Adresse ist bereits registriert."
    )

def test_register_duplicate_username(client):
    first_response = client.post(
        "/auth/register",
        json={
            "username": "user1",
            "email": "user1@example.com",
            "password": "SicheresPasswort123!"
        }
    )
    assert first_response.status_code == 201
    second_response = client.post(
        "/auth/register",
        json={
            "username": "user1",
            "email": "user2@example.com",
            "password": "SicheresPasswort123!"
        }
    )
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == (
        "Dieser Benutzername ist bereits vergeben."
    )