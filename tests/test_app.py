"""Tests for the task tracker API."""

import pytest


@pytest.fixture
def task(client):
    """Create one task and return it."""
    return client.post("/tasks", json={"title": "Buy milk"}).get_json()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_list_tasks_empty(client):
    response = client.get("/tasks")
    assert response.status_code == 200
    assert response.get_json() == []


def test_create_task(client):
    response = client.post("/tasks", json={"title": "Buy milk"})
    assert response.status_code == 201
    body = response.get_json()
    assert body["id"] == 1
    assert body["title"] == "Buy milk"
    assert body["done"] == 0


def test_create_task_trims_the_title(client):
    body = client.post("/tasks", json={"title": "  Write README  "}).get_json()
    assert body["title"] == "Write README"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": "   "},
        {"title": 123},
        {"title": "x" * 201},
    ],
)
def test_create_task_rejects_bad_titles(client, payload):
    response = client.post("/tasks", json=payload)
    assert response.status_code == 400
    assert "error" in response.get_json()


def test_create_task_rejects_non_object_body(client):
    response = client.post(
        "/tasks", data="not json", content_type="application/json"
    )
    assert response.status_code == 400
    assert response.get_json()["error"] == "Request body must be a JSON object"


def test_get_one_task(client, task):
    response = client.get(f"/tasks/{task['id']}")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Buy milk"


def test_get_missing_task(client):
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Task not found"}


def test_change_task_title_and_done(client, task):
    response = client.patch(
        f"/tasks/{task['id']}", json={"title": "Write README", "done": True}
    )
    assert response.status_code == 200
    body = response.get_json()
    assert body["title"] == "Write README"
    assert body["done"] == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": "   "},
        {"title": 5},
        {"title": "x" * 201},
        {"done": "yes"},
    ],
)
def test_change_task_rejects_bad_input(client, task, payload):
    response = client.patch(f"/tasks/{task['id']}", json=payload)
    assert response.status_code == 400


def test_change_task_rejects_non_object_body(client, task):
    response = client.patch(
        f"/tasks/{task['id']}", data="nope", content_type="application/json"
    )
    assert response.status_code == 400


def test_change_missing_task(client):
    response = client.patch("/tasks/999", json={"done": True})
    assert response.status_code == 404


def test_delete_task(client, task):
    response = client.delete(f"/tasks/{task['id']}")
    assert response.status_code == 204
    assert client.get(f"/tasks/{task['id']}").status_code == 404


def test_delete_missing_task(client):
    assert client.delete("/tasks/999").status_code == 404


def test_unknown_url_is_json(client):
    response = client.get("/nothing-here")
    assert response.status_code == 404
    assert response.get_json() == {"error": "Not found"}


def test_wrong_method_is_json(client):
    response = client.put("/tasks")
    assert response.status_code == 405
    assert response.get_json() == {"error": "Method not allowed for this URL"}
