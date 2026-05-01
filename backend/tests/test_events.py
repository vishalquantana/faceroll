"""Tests for event CRUD routes."""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def auth_client(tmp_path, monkeypatch):
    """Return a TestClient with a JWT cookie for an admin user."""
    db_file = str(tmp_path / "test.db")

    # Patch settings BEFORE importing the app
    import app.config as cfg
    monkeypatch.setattr(cfg.settings, "DATABASE_PATH", db_file)

    from app.database import init_db
    init_db(db_file)

    from app.auth import create_token, create_user
    from app.database import get_db

    db = get_db(db_file)
    user_id = create_user(db, "admin@example.com", "password", "Admin", "admin")
    db.close()

    token = create_token(user_id, "admin@example.com", "admin")

    # Import app after settings are patched
    from app.main import app
    client = TestClient(app, raise_server_exceptions=True)
    client.cookies.set("token", token)
    return client


def test_create_event(auth_client):
    resp = auth_client.post("/api/events", json={"name": "Test Event", "location": "NYC"})
    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["name"] == "Test Event"
    assert data["location"] == "NYC"
    assert data["status"] == "uploading"
    assert "id" in data


def test_list_events(auth_client):
    auth_client.post("/api/events", json={"name": "Event A"})
    auth_client.post("/api/events", json={"name": "Event B"})
    resp = auth_client.get("/api/events")
    assert resp.status_code == 200
    events = resp.json()
    assert len(events) >= 2
    names = [e["name"] for e in events]
    assert "Event A" in names
    assert "Event B" in names
    # Each event should have photo_count and people_count
    for e in events:
        assert "photo_count" in e
        assert "people_count" in e


def test_get_event(auth_client):
    create_resp = auth_client.post("/api/events", json={"name": "Single Event"})
    event_id = create_resp.json()["id"]
    resp = auth_client.get(f"/api/events/{event_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == event_id
    assert resp.json()["name"] == "Single Event"


def test_get_event_not_found(auth_client):
    resp = auth_client.get("/api/events/99999")
    assert resp.status_code == 404


def test_update_event(auth_client):
    create_resp = auth_client.post("/api/events", json={"name": "Old Name"})
    event_id = create_resp.json()["id"]
    resp = auth_client.patch(f"/api/events/{event_id}", json={"name": "New Name", "location": "London"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["name"] == "New Name"
    assert data["location"] == "London"


def test_delete_event(auth_client):
    create_resp = auth_client.post("/api/events", json={"name": "To Delete"})
    event_id = create_resp.json()["id"]
    del_resp = auth_client.delete(f"/api/events/{event_id}")
    assert del_resp.status_code == 204
    get_resp = auth_client.get(f"/api/events/{event_id}")
    assert get_resp.status_code == 404


def test_unauthenticated_access():
    """Requests without a token should return 401."""
    from app.main import app
    client = TestClient(app, raise_server_exceptions=True)
    resp = client.get("/api/events")
    assert resp.status_code == 401


def test_viewer_cannot_create_event(tmp_path, monkeypatch):
    """Viewers should get 403 when creating events."""
    db_file = str(tmp_path / "viewer_test.db")
    import app.config as cfg
    monkeypatch.setattr(cfg.settings, "DATABASE_PATH", db_file)
    from app.database import init_db, get_db
    init_db(db_file)
    from app.auth import create_token, create_user
    db = get_db(db_file)
    user_id = create_user(db, "viewer@example.com", "pass", "Viewer", "viewer")
    db.close()
    token = create_token(user_id, "viewer@example.com", "viewer")
    from app.main import app
    client = TestClient(app)
    client.cookies.set("token", token)
    resp = client.post("/api/events", json={"name": "Forbidden"})
    assert resp.status_code == 403
