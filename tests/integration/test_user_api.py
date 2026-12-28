from fastapi.testclient import TestClient


def test_create_user_returns_created_resource(client: TestClient) -> None:
    response = client.post(
        "/api/v1/test/users",
        json={
            "email": "student@example.com",
            "first_name": "Ivan",
            "last_name": "Petrenko",
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["id"] == 1
    assert payload["email"] == "student@example.com"
    assert payload["first_name"] == "Ivan"
    assert payload["last_name"] == "Petrenko"
    assert payload["is_active"] is True
    assert "created_at" in payload
    assert "updated_at" in payload


def test_create_user_rejects_invalid_payload(client: TestClient) -> None:
    response = client.post(
        "/api/v1/test/users",
        json={"email": "not-an-email", "first_name": "", "last_name": "User"},
    )

    assert response.status_code == 422


def test_create_user_returns_conflict_for_duplicate_email(
    client: TestClient,
) -> None:
    payload = {
        "email": "duplicate@example.com",
        "first_name": "Test",
        "last_name": "User",
    }
    first_response = client.post("/api/v1/test/users", json=payload)
    second_response = client.post("/api/v1/test/users", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert "already exists" in second_response.json()["detail"]


def test_list_users_supports_pagination(client: TestClient) -> None:
    for index in range(3):
        response = client.post(
            "/api/v1/test/users",
            json={
                "email": f"student{index}@example.com",
                "first_name": f"Student{index}",
                "last_name": "Test",
            },
        )
        assert response.status_code == 201

    response = client.get("/api/v1/test/users?offset=1&limit=1")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["email"] == "student1@example.com"


def test_list_users_rejects_invalid_pagination(client: TestClient) -> None:
    response = client.get("/api/v1/test/users?offset=-1&limit=101")

    assert response.status_code == 422


def test_get_user_returns_user(client: TestClient) -> None:
    created = client.post(
        "/api/v1/test/users",
        json={
            "email": "lookup@example.com",
            "first_name": "Lookup",
            "last_name": "User",
        },
    ).json()

    response = client.get(f"/api/v1/test/users/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_missing_user_returns_not_found(client: TestClient) -> None:
    response = client.get("/api/v1/test/users/999")

    assert response.status_code == 404
    assert "was not found" in response.json()["detail"]


def test_update_user_returns_updated_resource(client: TestClient) -> None:
    created = client.post(
        "/api/v1/test/users",
        json={
            "email": "before@example.com",
            "first_name": "Before",
            "last_name": "User",
        },
    ).json()

    response = client.patch(
        f"/api/v1/test/users/{created['id']}",
        json={"first_name": "After", "is_active": False},
    )

    assert response.status_code == 200
    assert response.json()["first_name"] == "After"
    assert response.json()["is_active"] is False
    assert response.json()["email"] == "before@example.com"


def test_update_user_returns_conflict_for_existing_email(
    client: TestClient,
) -> None:
    first = client.post(
        "/api/v1/test/users",
        json={
            "email": "first@example.com",
            "first_name": "First",
            "last_name": "User",
        },
    ).json()
    second = client.post(
        "/api/v1/test/users",
        json={
            "email": "second@example.com",
            "first_name": "Second",
            "last_name": "User",
        },
    ).json()

    response = client.patch(
        f"/api/v1/test/users/{second['id']}",
        json={"email": first["email"]},
    )

    assert response.status_code == 409


def test_update_missing_user_returns_not_found(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/test/users/999",
        json={"first_name": "Missing"},
    )

    assert response.status_code == 404


def test_delete_user_returns_no_content(client: TestClient) -> None:
    created = client.post(
        "/api/v1/test/users",
        json={
            "email": "delete@example.com",
            "first_name": "Delete",
            "last_name": "User",
        },
    ).json()

    response = client.delete(f"/api/v1/test/users/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/api/v1/test/users/{created['id']}").status_code == 404


def test_delete_missing_user_returns_not_found(client: TestClient) -> None:
    response = client.delete("/api/v1/test/users/999")

    assert response.status_code == 404


def test_user_id_must_be_positive(client: TestClient) -> None:
    response = client.get("/api/v1/test/users/0")

    assert response.status_code == 422
