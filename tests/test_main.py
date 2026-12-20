from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_returns_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_note():
    response = client.post("/notes", json={"title": "Test note", "content": "hello"})
    assert response.status_code == 201
    note_id = response.json()["id"]

    response = client.get(f"/notes/{note_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "Test note"


def test_missing_note_returns_404():
    response = client.get("/notes/9999")
    assert response.status_code == 404


def test_empty_title_returns_422():
    response = client.post("/notes", json={"title": ""})
    assert response.status_code == 422