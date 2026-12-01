def test_health_check(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_create_course(client):
    response = client.post(
        "/api/v1/courses/",
        json={
            "title": "Python",
            "description": "Python basics",
        },
    )

    assert response.status_code == 201
    assert response.json()["title"] == "Python"


def test_get_courses(client):
    client.post(
        "/api/v1/courses/",
        json={"title": "Python", "description": ""},
    )

    response = client.get("/api/v1/courses/")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_get_course(client):
    created = client.post(
        "/api/v1/courses/",
        json={"title": "Python", "description": ""},
    )

    course_id = created.json()["id"]

    response = client.get(f"/api/v1/courses/{course_id}")

    assert response.status_code == 200
    assert response.json()["id"] == course_id


def test_get_missing_course(client):
    response = client.get("/api/v1/courses/999")

    assert response.status_code == 404


def test_update_course(client):
    created = client.post(
        "/api/v1/courses/",
        json={"title": "Python", "description": ""},
    )

    course_id = created.json()["id"]

    response = client.patch(
        f"/api/v1/courses/{course_id}",
        json={"title": "Advanced Python"},
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Advanced Python"


def test_update_missing_course(client):
    response = client.patch(
        "/api/v1/courses/999",
        json={"title": "Python"},
    )

    assert response.status_code == 404


def test_delete_course(client):
    created = client.post(
        "/api/v1/courses/",
        json={"title": "Python", "description": ""},
    )

    course_id = created.json()["id"]

    response = client.delete(f"/api/v1/courses/{course_id}")

    assert response.status_code == 204


def test_delete_missing_course(client):
    response = client.delete("/api/v1/courses/999")

    assert response.status_code == 404


def test_create_course_validation(client):
    response = client.post(
        "/api/v1/courses/",
        json={"title": "", "description": ""},
    )

    assert response.status_code == 422
