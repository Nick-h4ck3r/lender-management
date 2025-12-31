"""Pydantic schemas for matching results."""
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, Field
from uuid import UUID


class CriteriaDetailResponse(BaseModel):
    """Detailed result for a single criterion evaluation."""
    id: UUID
    criteria_type: str
    criteria_label: Optional[str]
    passed: bool
    required_value: Any
    actual_value: Any
    message: Optional[str]

    class Config:
        from_attributes = True


class MatchResultResponse(BaseModel):
    """Complete match result with criteria details."""
    id: UUID
    application_id: UUID
    program_id: UUID
    lender_name: str
    program_name: str
    is_eligible: bool
    fit_score: Optional[int]
    summary: Optional[str]
    criteria_details: list[CriteriaDetailResponse] = Field(default_factory=list)
    created_at: datetime

    class Config:
        from_attributes = True


class MatchResultSummary(BaseModel):
    """Brief summary of a match result."""
    id: UUID
    lender_name: str
    program_name: str
    is_eligible: bool
    fit_score: Optional[int]
    summary: Optional[str]

    class Config:
        from_attributes = True


class MatchingRunResponse(BaseModel):
    """Response from running the matching engine."""
    application_id: UUID
    total_programs: int
    eligible_count: int
    ineligible_count: int
    results: list[MatchResultSummary]


class MatchingDetailResponse(BaseModel):
    """Detailed matching results for an application."""
    application_id: UUID
    eligible: list[MatchResultResponse]
    ineligible: list[MatchResultResponse]
