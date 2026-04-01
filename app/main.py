"""
Candidate Management API
=========================
A recruitment-system backend built with FastAPI.

Endpoints:
  POST   /candidates              – Add a new candidate
  GET    /candidates              – List candidates (optional ?status= filter)
  GET    /candidates/{id}         – Get a single candidate by ID
  PUT    /candidates/{id}/status  – Update a candidate's recruitment status
"""

from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from app.database import db
from app.models import (
    CandidateCreate,
    CandidateResponse,
    CandidateStatus,
    CandidateStatusUpdate,
)

app = FastAPI(
    title="Candidate Management API",
    description="A simple backend API to manage candidates for a recruitment system.",
    version="1.0.0",
)


# ─── Health Check ────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
def root():
    """Health-check / welcome endpoint."""
    return {
        "message": "Candidate Management API is running",
        "docs": "/docs",
    }


# ─── Create Candidate ───────────────────────────────────────────────────────

@app.post(
    "/candidates",
    response_model=CandidateResponse,
    status_code=201,
    tags=["Candidates"],
    summary="Add a new candidate",
)
def create_candidate(candidate: CandidateCreate):
    """
    Register a new candidate in the system.

    - **name**: Full name (required)
    - **email**: Must be a valid email; duplicates are rejected
    - **skill**: Primary skill (e.g. Python, Java)
    - **status**: One of `applied`, `interview`, `selected`, `rejected` (defaults to `applied`)
    """
    # Prevent duplicate emails
    if db.email_exists(candidate.email):
        raise HTTPException(
            status_code=400,
            detail=f"A candidate with email '{candidate.email}' already exists.",
        )

    created = db.add(
        name=candidate.name,
        email=candidate.email,
        skill=candidate.skill,
        status=candidate.status,
    )
    return created


# ─── List Candidates ────────────────────────────────────────────────────────

@app.get(
    "/candidates",
    response_model=list[CandidateResponse],
    tags=["Candidates"],
    summary="Get all candidates",
)
def get_candidates(
    status: Optional[CandidateStatus] = Query(
        default=None,
        description="Filter candidates by recruitment status",
    ),
):
    """
    Return a list of all candidates.

    Supports optional filtering via the `status` query parameter.
    Example: `GET /candidates?status=interview`
    """
    return db.get_all(status=status)


# ─── Get Single Candidate ───────────────────────────────────────────────────

@app.get(
    "/candidates/{candidate_id}",
    response_model=CandidateResponse,
    tags=["Candidates"],
    summary="Get a candidate by ID",
)
def get_candidate(candidate_id: int):
    """Retrieve a single candidate by their numeric ID."""
    candidate = db.get_by_id(candidate_id)
    if candidate is None:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    return candidate


# ─── Update Candidate Status ────────────────────────────────────────────────

@app.put(
    "/candidates/{candidate_id}/status",
    response_model=CandidateResponse,
    tags=["Candidates"],
    summary="Update candidate status",
)
def update_candidate_status(candidate_id: int, body: CandidateStatusUpdate):
    """
    Change the recruitment status of an existing candidate.

    Allowed values: `applied`, `interview`, `selected`, `rejected`.
    """
    updated = db.update_status(candidate_id, body.status)
    if updated is None:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    return updated
