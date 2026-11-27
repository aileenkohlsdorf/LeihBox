def test_user_can_request_loan(client, user_factory, device_factory):
    user_token = user_factory("user1", "user1@example.com")
    device_id = device_factory("LOAN-001")

    response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    )

    assert response.status_code == 201
    assert response.json()["status"] == "pending"

def test_user_can_only_see_own_loans(client, user_factory, device_factory):
    user1_token = user_factory("user1", "user1@example.com")
    user2_token = user_factory("user2", "user2@example.com")
    device_id = device_factory("LOAN-002")

    client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user1_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    )

    response = client.get(
        "/loans/my",
        headers={"Authorization": f"Bearer {user2_token}"}
    )

    assert response.status_code == 200
    assert response.json() == []

def test_normal_user_cannot_approve_loan(
    client, user_factory, device_factory
):
    user_token = user_factory("user1", "user1@example.com")
    device_id = device_factory("LOAN-003")

    loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    ).json()

    response = client.patch(
        f"/loans/{loan['id']}/status",
        headers={"Authorization": f"Bearer {user_token}"},
        json={"status": "approved"}
    )

    assert response.status_code == 403

def test_admin_can_approve_loan(
    client, admin_token, user_factory, device_factory
):
    user_token = user_factory("user1", "user1@example.com")
    device_id = device_factory("LOAN-004")

    loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    ).json()

    response = client.patch(
        f"/loans/{loan['id']}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "approved"

def test_overlapping_loan_cannot_be_approved(
    client, admin_token, user_factory, device_factory
):
    user1_token = user_factory("user1", "user1@example.com")
    user2_token = user_factory("user2", "user2@example.com")
    device_id = device_factory("LOAN-005")

    first_loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user1_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    ).json()

    second_loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user2_token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-03",
            "end_date": "2026-12-07"
        }
    ).json()

    client.patch(
        f"/loans/{first_loan['id']}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )

    response = client.patch(
        f"/loans/{second_loan['id']}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )
    assert response.status_code == 400

def test_request_loan_with_nonexistent_device(client, user_factory):
    token = user_factory("user3", "user3@example.com")
    response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": 9999,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    )
    assert response.status_code == 400

def test_request_loan_with_invalid_dates(
    client, user_factory, device_factory
):
    token = user_factory("user4", "user4@example.com")
    device_id = device_factory("LOAN-006")
    response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-10",
            "end_date": "2026-12-05"
        }
    )
    assert response.status_code == 422

def test_admin_cannot_update_nonexistent_loan(client, admin_token):
    response = client.patch(
        "/loans/9999/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )
    assert response.status_code == 404

def test_invalid_loan_status_rejected(
    client, admin_token, user_factory, device_factory
):
    token = user_factory("user5", "user5@example.com")
    device_id = device_factory("LOAN-007")
    loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": device_id,
            "start_date": "2026-12-01",
            "end_date": "2026-12-05"
        }
    ).json()

    response = client.patch(
        f"/loans/{loan['id']}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "invalid"}
    )
    assert response.status_code == 400

def test_create_loan_device_not_found(client, user_factory):
    token = user_factory("user_missing", "missing@example.com")
    response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": 99999,
            "start_date": "2027-01-10",
            "end_date": "2027-01-15"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == "Das Gerät wurde nicht gefunden."

def test_create_loan_device_not_available(
    client, user_factory, admin_token, device_factory
):
    token = user_factory("user_unavailable", "unavailable@example.com")
    device_id = device_factory("TEST-UNAVAILABLE")

    update_response = client.put(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "unavailable"}
    )
    assert update_response.status_code == 200

    response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": device_id,
            "start_date": "2027-01-10",
            "end_date": "2027-01-15"
        }
    )
    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Dieses Gerät ist aktuell nicht verfügbar."
    )

def test_approve_overlapping_loan(
    client, user_factory, admin_token, device_factory
):
    token = user_factory("user_overlap", "overlap@example.com")
    device_id = device_factory("TEST-OVERLAP")
    headers = {"Authorization": f"Bearer {token}"}
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    first_loan = client.post(
        "/loans/",
        headers=headers,
        json={
            "device_id": device_id,
            "start_date": "2027-02-10",
            "end_date": "2027-02-15"
        }
    )
    assert first_loan.status_code == 201

    second_loan = client.post(
        "/loans/",
        headers=headers,
        json={
            "device_id": device_id,
            "start_date": "2027-02-12",
            "end_date": "2027-02-18"
        }
    )
    assert second_loan.status_code == 201

    first_id = first_loan.json()["id"]
    second_id = second_loan.json()["id"]

    approve_first = client.patch(
        f"/loans/{first_id}/status",
        headers=admin_headers,
        json={"status": "approved"}
    )
    assert approve_first.status_code == 200

    approve_second = client.patch(
        f"/loans/{second_id}/status",
        headers=admin_headers,
        json={"status": "approved"}
    )
    assert approve_second.status_code == 400
    assert approve_second.json()["detail"] == (
        "Das Gerät ist im gewünschten Zeitraum bereits verliehen."
    )

def test_cannot_approve_loan_when_device_unavailable(
    client, user_factory, admin_token, device_factory
):
    token = user_factory("user_locked", "locked@example.com")
    device_id = device_factory("TEST-LOCKED")

    loan_response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": device_id,
            "start_date": "2027-03-01",
            "end_date": "2027-03-05"
        }
    )
    assert loan_response.status_code == 201
    loan_id = loan_response.json()["id"]

    update_response = client.put(
        f"/devices/{device_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "unavailable"}
    )
    assert update_response.status_code == 200

    approval_response = client.patch(
        f"/loans/{loan_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )
    assert approval_response.status_code == 400
    assert approval_response.json()["detail"] == (
        "Das Gerät ist technisch nicht verfügbar und kann nicht genehmigt werden."
    )

def test_rejected_loan_cannot_be_marked_as_returned(
    client, user_factory, admin_token, device_factory
):
    token = user_factory("user_rejected", "rejected@example.com")
    device_id = device_factory("TEST-REJECTED")

    loan_response = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "device_id": device_id,
            "start_date": "2027-03-10",
            "end_date": "2027-03-15"
        }
    )
    assert loan_response.status_code == 201
    loan_id = loan_response.json()["id"]

    reject_response = client.patch(
        f"/loans/{loan_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "rejected"}
    )
    assert reject_response.status_code == 200
    assert reject_response.json()["status"] == "rejected"

    return_response = client.patch(
        f"/loans/{loan_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "returned"}
    )
    assert return_response.status_code == 400
    assert return_response.json()["detail"] == (
        "Dieser Statuswechsel ist nicht erlaubt."
    )

def test_create_loan_rejected_when_period_already_booked(
    client, user_factory, admin_token, device_factory
):
    user1_token = user_factory(
        "user_booked", "booked@example.com"
    )
    user2_token = user_factory(
        "user_new", "new@example.com"
    )

    device_id = device_factory("TEST-BOOKED")
    first_loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user1_token}"},
        json={
            "device_id": device_id,
            "start_date": "2027-04-01",
            "end_date": "2027-04-05"
        }
    )
    assert first_loan.status_code == 201

    loan_id = first_loan.json()["id"]
    approval_response = client.patch(
        f"/loans/{loan_id}/status",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={"status": "approved"}
    )
    assert approval_response.status_code == 200

    second_loan = client.post(
        "/loans/",
        headers={"Authorization": f"Bearer {user2_token}"},
        json={
            "device_id": device_id,
            "start_date": "2027-04-03",
            "end_date": "2027-04-07"
        }
    )
    assert second_loan.status_code == 400
    assert second_loan.json()["detail"] == (
        "Das Gerät ist im gewünschten Zeitraum bereits verliehen."
    )