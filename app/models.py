"""
Pydantic models for the Candidate Management API.
Defines request/response schemas with validation.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class CandidateStatus(str, Enum):
    """Allowed statuses for a candidate in the recruitment pipeline."""
    APPLIED = "applied"
    INTERVIEW = "interview"
    SELECTED = "selected"
    REJECTED = "rejected"


class CandidateCreate(BaseModel):
    """Schema for creating a new candidate."""
    name: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Full name of the candidate",
        examples=["John Doe"],
    )
    email: EmailStr = Field(
        ...,
        description="Valid email address of the candidate",
        examples=["john@example.com"],
    )
    skill: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Primary skill of the candidate",
        examples=["Python"],
    )
    status: CandidateStatus = Field(
        default=CandidateStatus.APPLIED,
        description="Current recruitment status",
    )


class CandidateStatusUpdate(BaseModel):
    """Schema for updating only the status of a candidate."""
    status: CandidateStatus = Field(
        ...,
        description="New recruitment status to assign",
    )


class CandidateResponse(BaseModel):
    """Schema returned when reading a candidate."""
    id: int
    name: str
    email: EmailStr
    skill: str
    status: CandidateStatus
