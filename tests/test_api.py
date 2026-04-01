"""
Tests for the Candidate Management API.
Uses FastAPI's TestClient for integration testing.
"""

import pytest
from fastapi.testclient import TestClient

from app.database import CandidateDB
from app.main import app
import app.main as main_module
import app.database as db_module


@pytest.fixture(autouse=True)
def reset_db():
    """Reset the in-memory DB before each test to ensure isolation."""
    fresh_db = CandidateDB()
    main_module.db = fresh_db
    db_module.db = fresh_db
    yield


client = TestClient(app)


# ─── POST /candidates ───────────────────────────────────────────────────────

class TestCreateCandidate:
    def test_create_candidate_success(self):
        payload = {
            "name": "John Doe",
            "email": "john@example.com",
            "skill": "Python",
            "status": "applied",
        }
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 201
        data = resp.json()
        assert data["id"] == 1
        assert data["name"] == "John Doe"
        assert data["email"] == "john@example.com"
        assert data["skill"] == "Python"
        assert data["status"] == "applied"

    def test_create_candidate_default_status(self):
        """Status should default to 'applied' when not provided."""
        payload = {"name": "Jane", "email": "jane@example.com", "skill": "Java"}
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 201
        assert resp.json()["status"] == "applied"

    def test_create_candidate_invalid_email(self):
        payload = {"name": "Bad", "email": "not-an-email", "skill": "Go", "status": "applied"}
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 422  # Validation error

    def test_create_candidate_invalid_status(self):
        payload = {"name": "Bad", "email": "bad@test.com", "skill": "Go", "status": "hired"}
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 422

    def test_create_candidate_missing_name(self):
        payload = {"email": "x@y.com", "skill": "JS"}
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 422

    def test_create_candidate_duplicate_email(self):
        payload = {"name": "A", "email": "dup@test.com", "skill": "Rust"}
        client.post("/candidates", json=payload)
        resp = client.post("/candidates", json=payload)
        assert resp.status_code == 400
        assert "already exists" in resp.json()["detail"]


# ─── GET /candidates ────────────────────────────────────────────────────────

class TestGetCandidates:
    def test_empty_list(self):
        resp = client.get("/candidates")
        assert resp.status_code == 200
        assert resp.json() == []

    def test_list_all_candidates(self):
        client.post("/candidates", json={"name": "A", "email": "a@t.com", "skill": "X"})
        client.post("/candidates", json={"name": "B", "email": "b@t.com", "skill": "Y"})
        resp = client.get("/candidates")
        assert resp.status_code == 200
        assert len(resp.json()) == 2

    def test_filter_by_status(self):
        client.post("/candidates", json={"name": "A", "email": "a@t.com", "skill": "X", "status": "applied"})
        client.post("/candidates", json={"name": "B", "email": "b@t.com", "skill": "Y", "status": "interview"})
        resp = client.get("/candidates?status=interview")
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 1
        assert data[0]["status"] == "interview"

    def test_filter_invalid_status(self):
        resp = client.get("/candidates?status=unknown")
        assert resp.status_code == 422


# ─── GET /candidates/{id} ───────────────────────────────────────────────────

class TestGetCandidateById:
    def test_get_existing(self):
        client.post("/candidates", json={"name": "A", "email": "a@t.com", "skill": "X"})
        resp = client.get("/candidates/1")
        assert resp.status_code == 200
        assert resp.json()["name"] == "A"

    def test_get_not_found(self):
        resp = client.get("/candidates/999")
        assert resp.status_code == 404


# ─── PUT /candidates/{id}/status ────────────────────────────────────────────

class TestUpdateStatus:
    def test_update_success(self):
        client.post("/candidates", json={"name": "A", "email": "a@t.com", "skill": "X", "status": "applied"})
        resp = client.put("/candidates/1/status", json={"status": "interview"})
        assert resp.status_code == 200
        assert resp.json()["status"] == "interview"

    def test_update_not_found(self):
        resp = client.put("/candidates/999/status", json={"status": "rejected"})
        assert resp.status_code == 404

    def test_update_invalid_status(self):
        client.post("/candidates", json={"name": "A", "email": "a@t.com", "skill": "X"})
        resp = client.put("/candidates/1/status", json={"status": "hired"})
        assert resp.status_code == 422


# ─── Health Check ────────────────────────────────────────────────────────────

class TestHealthCheck:
    def test_root(self):
        resp = client.get("/")
        assert resp.status_code == 200
        assert "message" in resp.json()
