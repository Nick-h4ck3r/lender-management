"""Lender-related database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Numeric, Integer, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class Lender(Base):
    """Represents a lending institution."""
    __tablename__ = "lenders"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(255), nullable=False, unique=True)
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    notes = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    programs = relationship("LenderProgram", back_populates="lender", cascade="all, delete-orphan")


class LenderProgram(Base):
    """Represents a lending program or tier within a lender."""
    __tablename__ = "lender_programs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lender_id = Column(UUID(as_uuid=True), ForeignKey("lenders.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    tier = Column(String(50))  # e.g., "Tier 1", "A Rate", "Standard"
    rate_type = Column(String(50))  # e.g., "A", "B", "C"
    base_rate = Column(Numeric(5, 2))  # Interest rate percentage
    min_amount = Column(Numeric(15, 2))
    max_amount = Column(Numeric(15, 2))
    min_term_months = Column(Integer)
    max_term_months = Column(Integer)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    lender = relationship("Lender", back_populates="programs")
    criteria = relationship("ProgramCriterion", back_populates="program", cascade="all, delete-orphan")
    geographic_restrictions = relationship("GeographicRestriction", back_populates="program", cascade="all, delete-orphan")
    industry_restrictions = relationship("IndustryRestriction", back_populates="program", cascade="all, delete-orphan")


class ProgramCriterion(Base):
    """
    A single eligibility criterion for a lending program.
    
    This is the core of the extensibility model - new criteria types can be added
    without schema changes by using the criteria_type field.
    
    Supported criteria types:
    - fico_score: Personal credit score check
    - paynet_score: Business credit score check
    - time_in_business: Years in operation
    - loan_amount: Requested amount range
    - equipment_age: Max equipment age in years
    - has_bankruptcy: Bankruptcy history check
    - years_since_bankruptcy: Min years since BK discharge
    - has_comparable_credit: Prior business credit requirement
    - comparable_credit_percentage: Min % of loan as comparable credit
    - is_us_citizen: Citizenship requirement
    - is_homeowner: Homeownership requirement
    - revolving_utilization: Max revolving credit usage
    - annual_revenue: Minimum annual revenue
    
    Operators:
    - >=, <=, >, <, ==, !=
    - between: value should be {"min": x, "max": y}
    - in, not_in: value should be a list
    """
    __tablename__ = "program_criteria"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    program_id = Column(UUID(as_uuid=True), ForeignKey("lender_programs.id", ondelete="CASCADE"), nullable=False)
    criteria_type = Column(String(100), nullable=False)  # e.g., "fico_score", "time_in_business"
    operator = Column(String(20), nullable=False)  # e.g., ">=", "<=", "between", "in"
    value = Column(JSON, nullable=False)  # The threshold value(s)
    is_required = Column(Boolean, default=True)  # If false, failure doesn't disqualify
    priority = Column(Integer, default=0)  # For ordering in display
    failure_message = Column(Text)  # Human-readable rejection reason
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    program = relationship("LenderProgram", back_populates="criteria")


class GeographicRestriction(Base):
    """States/regions where the lender does NOT operate."""
    __tablename__ = "geographic_restrictions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    program_id = Column(UUID(as_uuid=True), ForeignKey("lender_programs.id", ondelete="CASCADE"), nullable=False)
    state_code = Column(String(2), nullable=False)  # e.g., "CA", "NY"
    restriction_type = Column(String(20), default="excluded")  # "excluded" or "included_only"
    
    # Relationships
    program = relationship("LenderProgram", back_populates="geographic_restrictions")


class IndustryRestriction(Base):
    """Industries the lender does NOT serve."""
    __tablename__ = "industry_restrictions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    program_id = Column(UUID(as_uuid=True), ForeignKey("lender_programs.id", ondelete="CASCADE"), nullable=False)
    industry_name = Column(String(255), nullable=False)
    industry_code = Column(String(20))  # Optional NAICS code
    restriction_type = Column(String(20), default="excluded")  # "excluded" or "included_only"
    
    # Relationships
    program = relationship("LenderProgram", back_populates="industry_restrictions")
