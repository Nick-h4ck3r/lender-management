"""Pydantic schemas for lender-related API operations."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID


# ============== Program Criterion Schemas ==============

class ProgramCriterionBase(BaseModel):
    """Base schema for program criteria."""
    criteria_type: str = Field(..., description="Type of criterion (e.g., 'fico_score', 'time_in_business')")
    operator: str = Field(..., description="Comparison operator (>=, <=, >, <, ==, !=, between, in, not_in)")
    value: dict | int | float | list | str = Field(..., description="The threshold value(s)")
    is_required: bool = Field(True, description="Whether failure disqualifies the application")
    priority: int = Field(0, description="Display order priority")
    failure_message: Optional[str] = Field(None, description="Human-readable rejection message")


class ProgramCriterionCreate(ProgramCriterionBase):
    """Schema for creating a program criterion."""
    pass


class ProgramCriterionUpdate(BaseModel):
    """Schema for updating a program criterion."""
    criteria_type: Optional[str] = None
    operator: Optional[str] = None
    value: Optional[dict | int | float | list | str] = None
    is_required: Optional[bool] = None
    priority: Optional[int] = None
    failure_message: Optional[str] = None


class ProgramCriterionResponse(ProgramCriterionBase):
    """Schema for program criterion response."""
    id: UUID
    program_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ============== Geographic Restriction Schemas ==============

class GeographicRestrictionBase(BaseModel):
    """Base schema for geographic restrictions."""
    state_code: str = Field(..., min_length=2, max_length=2, description="Two-letter state code")
    restriction_type: str = Field("excluded", description="'excluded' or 'included_only'")


class GeographicRestrictionCreate(GeographicRestrictionBase):
    """Schema for creating a geographic restriction."""
    pass


class GeographicRestrictionResponse(GeographicRestrictionBase):
    """Schema for geographic restriction response."""
    id: UUID
    program_id: UUID

    class Config:
        from_attributes = True


# ============== Industry Restriction Schemas ==============

class IndustryRestrictionBase(BaseModel):
    """Base schema for industry restrictions."""
    industry_name: str = Field(..., description="Name of the restricted industry")
    industry_code: Optional[str] = Field(None, description="Optional NAICS code")
    restriction_type: str = Field("excluded", description="'excluded' or 'included_only'")


class IndustryRestrictionCreate(IndustryRestrictionBase):
    """Schema for creating an industry restriction."""
    pass


class IndustryRestrictionResponse(IndustryRestrictionBase):
    """Schema for industry restriction response."""
    id: UUID
    program_id: UUID

    class Config:
        from_attributes = True


# ============== Lender Program Schemas ==============

class LenderProgramBase(BaseModel):
    """Base schema for lender programs."""
    name: str = Field(..., description="Program name")
    description: Optional[str] = None
    tier: Optional[str] = Field(None, description="Program tier (e.g., 'Tier 1', 'A Rate')")
    rate_type: Optional[str] = Field(None, description="Rate classification (e.g., 'A', 'B', 'C')")
    base_rate: Optional[float] = Field(None, description="Base interest rate percentage")
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    min_term_months: Optional[int] = None
    max_term_months: Optional[int] = None
    is_active: bool = True


class LenderProgramCreate(LenderProgramBase):
    """Schema for creating a lender program."""
    criteria: Optional[list[ProgramCriterionCreate]] = Field(default_factory=list)
    geographic_restrictions: Optional[list[GeographicRestrictionCreate]] = Field(default_factory=list)
    industry_restrictions: Optional[list[IndustryRestrictionCreate]] = Field(default_factory=list)


class LenderProgramUpdate(BaseModel):
    """Schema for updating a lender program."""
    name: Optional[str] = None
    description: Optional[str] = None
    tier: Optional[str] = None
    rate_type: Optional[str] = None
    base_rate: Optional[float] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    min_term_months: Optional[int] = None
    max_term_months: Optional[int] = None
    is_active: Optional[bool] = None


class LenderProgramResponse(LenderProgramBase):
    """Schema for lender program response."""
    id: UUID
    lender_id: UUID
    criteria: list[ProgramCriterionResponse] = Field(default_factory=list)
    geographic_restrictions: list[GeographicRestrictionResponse] = Field(default_factory=list)
    industry_restrictions: list[IndustryRestrictionResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LenderProgramSummary(BaseModel):
    """Brief summary of a program without nested details."""
    id: UUID
    name: str
    tier: Optional[str]
    rate_type: Optional[str]
    min_amount: Optional[float]
    max_amount: Optional[float]
    is_active: bool

    class Config:
        from_attributes = True


# ============== Lender Schemas ==============

class LenderBase(BaseModel):
    """Base schema for lenders."""
    name: str = Field(..., description="Lender name")
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None
    is_active: bool = True


class LenderCreate(LenderBase):
    """Schema for creating a lender."""
    programs: Optional[list[LenderProgramCreate]] = Field(default_factory=list)


class LenderUpdate(BaseModel):
    """Schema for updating a lender."""
    name: Optional[str] = None
    contact_email: Optional[str] = None
    contact_phone: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None


class LenderResponse(LenderBase):
    """Schema for lender response with programs."""
    id: UUID
    programs: list[LenderProgramResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LenderSummary(BaseModel):
    """Brief summary of a lender."""
    id: UUID
    name: str
    is_active: bool
    programs: list[LenderProgramSummary] = Field(default_factory=list)

    class Config:
        from_attributes = True
