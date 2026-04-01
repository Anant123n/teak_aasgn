"""
In-memory database layer for candidate storage.
Uses a simple dict-based store with auto-incrementing IDs.
"""

from typing import Optional

from app.models import CandidateResponse, CandidateStatus


class CandidateDB:
    """
    Simple in-memory candidate store.
    Thread-safe enough for a single-worker dev server.
    Production would swap this for SQLAlchemy / MongoDB / etc.
    """

    def __init__(self) -> None:
        self._store: dict[int, dict] = {}
        self._next_id: int = 1

    def add(self, name: str, email: str, skill: str, status: CandidateStatus) -> CandidateResponse:
        """Insert a candidate and return the created record."""
        candidate = {
            "id": self._next_id,
            "name": name,
            "email": email,
            "skill": skill,
            "status": status,
        }
        self._store[self._next_id] = candidate
        self._next_id += 1
        return CandidateResponse(**candidate)

    def get_all(self, status: Optional[CandidateStatus] = None) -> list[CandidateResponse]:
        """Return all candidates, optionally filtered by status."""
        candidates = self._store.values()
        if status is not None:
            candidates = [c for c in candidates if c["status"] == status]
        return [CandidateResponse(**c) for c in candidates]

    def get_by_id(self, candidate_id: int) -> Optional[CandidateResponse]:
        """Return a single candidate by ID, or None if not found."""
        candidate = self._store.get(candidate_id)
        if candidate is None:
            return None
        return CandidateResponse(**candidate)

    def update_status(self, candidate_id: int, status: CandidateStatus) -> Optional[CandidateResponse]:
        """Update a candidate's status. Returns updated record or None if not found."""
        candidate = self._store.get(candidate_id)
        if candidate is None:
            return None
        candidate["status"] = status
        return CandidateResponse(**candidate)

    def email_exists(self, email: str) -> bool:
        """Check if a candidate with the given email already exists."""
        return any(c["email"] == email for c in self._store.values())


# Singleton instance used across the application
db = CandidateDB()
