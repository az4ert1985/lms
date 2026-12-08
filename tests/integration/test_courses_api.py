from app.models.department import Department
from fastapi.testclient import TestClient


def test_health_check(client: TestClient) -> None:
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_course(
    client: TestClient,
    department: Department,
) -> None:
    response = client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "Python",
            "description": "Python basics",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Python"
    assert response.json()["department_id"] == department.id


def test_get_courses(
    client: TestClient,
    department: Department,
) -> None:
    client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "Python",
            "description": "",
        },
    )

    response = client.get("/api/v1/courses/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_course(
    client: TestClient,
    department: Department,
) -> None:
    created = client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "Python",
            "description": "",
        },
    )

    assert created.status_code == 201
    course_id = created.json()["id"]

    response = client.get(f"/api/v1/courses/{course_id}")

    assert response.status_code == 200
    assert response.json()["id"] == course_id


def test_get_missing_course(client: TestClient) -> None:
    response = client.get("/api/v1/courses/999")

    assert response.status_code == 404


def test_update_course(
    client: TestClient,
    department: Department,
) -> None:
    created = client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "Python",
            "description": "",
        },
    )

    assert created.status_code == 201
    course_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/courses/{course_id}",
        json={"title": "Advanced Python"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Advanced Python"


def test_update_missing_course(client: TestClient) -> None:
    response = client.patch(
        "/api/v1/courses/999",
        json={"title": "Python"},
    )

    assert response.status_code == 404


def test_delete_course(
    client: TestClient,
    department: Department,
) -> None:
    created = client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "Python",
            "description": "",
        },
    )

    assert created.status_code == 201
    course_id = created.json()["id"]

    response = client.delete(f"/api/v1/courses/{course_id}")

    assert response.status_code == 204


def test_delete_missing_course(client: TestClient) -> None:
    response = client.delete("/api/v1/courses/999")

    assert response.status_code == 404


def test_create_course_validation(
    client: TestClient,
    department: Department,
) -> None:
    response = client.post(
        "/api/v1/courses/",
        json={
            "department_id": department.id,
            "title": "",
            "description": "",
        },
    )

    assert response.status_code == 422
