"""Pydantic schemas for loan application API operations."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from uuid import UUID


# ============== Guarantor Schemas ==============

class GuarantorBase(BaseModel):
    """Base schema for application guarantors."""
    first_name: str
    last_name: str
    ownership_percentage: Optional[float] = None
    fico_score: Optional[int] = Field(None, ge=300, le=850)
    is_homeowner: bool = False
    is_us_citizen: bool = True
    has_bankruptcy: bool = False
    years_since_bankruptcy: Optional[int] = None
    has_foreclosure: bool = False
    has_repossession: bool = False
    has_judgments: bool = False
    has_tax_liens: bool = False
    revolving_credit_limit: Optional[float] = None
    revolving_credit_used: Optional[float] = None


class GuarantorCreate(GuarantorBase):
    """Schema for creating a guarantor."""
    pass


class GuarantorUpdate(BaseModel):
    """Schema for updating a guarantor."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    ownership_percentage: Optional[float] = None
    fico_score: Optional[int] = Field(None, ge=300, le=850)
    is_homeowner: Optional[bool] = None
    is_us_citizen: Optional[bool] = None
    has_bankruptcy: Optional[bool] = None
    years_since_bankruptcy: Optional[int] = None
    has_foreclosure: Optional[bool] = None
    has_repossession: Optional[bool] = None
    has_judgments: Optional[bool] = None
    has_tax_liens: Optional[bool] = None
    revolving_credit_limit: Optional[float] = None
    revolving_credit_used: Optional[float] = None


class GuarantorResponse(GuarantorBase):
    """Schema for guarantor response."""
    id: UUID
    application_id: UUID

    class Config:
        from_attributes = True


# ============== Application Schemas ==============

class ApplicationBase(BaseModel):
    """Base schema for loan applications."""
    # Business Information
    business_name: str
    business_dba: Optional[str] = None
    industry: str
    industry_code: Optional[str] = None
    business_state: str = Field(..., min_length=2, max_length=2)
    business_city: Optional[str] = None
    years_in_business: int = Field(..., ge=0)
    annual_revenue: Optional[float] = None
    business_entity_type: Optional[str] = None
    
    # Business Credit
    paynet_score: Optional[int] = Field(None, ge=0, le=999)
    has_comparable_credit: bool = False
    comparable_credit_amount: Optional[float] = None
    
    # Loan Request
    loan_amount: float = Field(..., gt=0)
    term_months: int = Field(..., ge=12, le=84)
    equipment_type: Optional[str] = None
    equipment_description: Optional[str] = None
    equipment_age_years: Optional[int] = Field(None, ge=0)
    equipment_cost: Optional[float] = None
    down_payment: Optional[float] = None


class ApplicationCreate(ApplicationBase):
    """Schema for creating an application."""
    guarantors: list[GuarantorCreate] = Field(default_factory=list)


class ApplicationUpdate(BaseModel):
    """Schema for updating an application."""
    business_name: Optional[str] = None
    business_dba: Optional[str] = None
    industry: Optional[str] = None
    industry_code: Optional[str] = None
    business_state: Optional[str] = Field(None, min_length=2, max_length=2)
    business_city: Optional[str] = None
    years_in_business: Optional[int] = Field(None, ge=0)
    annual_revenue: Optional[float] = None
    business_entity_type: Optional[str] = None
    paynet_score: Optional[int] = Field(None, ge=0, le=999)
    has_comparable_credit: Optional[bool] = None
    comparable_credit_amount: Optional[float] = None
    loan_amount: Optional[float] = Field(None, gt=0)
    term_months: Optional[int] = Field(None, ge=12, le=84)
    equipment_type: Optional[str] = None
    equipment_description: Optional[str] = None
    equipment_age_years: Optional[int] = Field(None, ge=0)
    equipment_cost: Optional[float] = None
    down_payment: Optional[float] = None
    status: Optional[str] = None


class ApplicationResponse(ApplicationBase):
    """Schema for application response."""
    id: UUID
    status: str
    guarantors: list[GuarantorResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ApplicationSummary(BaseModel):
    """Brief summary of an application."""
    id: UUID
    business_name: str
    industry: str
    loan_amount: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
