"""Loan application database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Numeric, Integer, DateTime, Enum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class ApplicationStatus(enum.Enum):
    """Status of a loan application."""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    PROCESSING = "processing"
    MATCHED = "matched"
    CLOSED = "closed"


class LoanApplication(Base):
    """
    A loan application submitted for matching.
    
    Contains all information needed to evaluate against lender criteria.
    """
    __tablename__ = "loan_applications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # Business Information
    business_name = Column(String(255), nullable=False)
    business_dba = Column(String(255))  # Doing Business As
    industry = Column(String(255), nullable=False)
    industry_code = Column(String(20))  # NAICS code if available
    business_state = Column(String(2), nullable=False)  # State code
    business_city = Column(String(100))
    years_in_business = Column(Integer, nullable=False)
    annual_revenue = Column(Numeric(15, 2))
    business_entity_type = Column(String(50))  # LLC, Corp, Sole Prop, etc.
    
    # Business Credit
    paynet_score = Column(Integer)  # Business credit score
    has_comparable_credit = Column(Boolean, default=False)
    comparable_credit_amount = Column(Numeric(15, 2))
    
    # Loan Request
    loan_amount = Column(Numeric(15, 2), nullable=False)
    term_months = Column(Integer, nullable=False)
    equipment_type = Column(String(255))
    equipment_description = Column(Text)
    equipment_age_years = Column(Integer)
    equipment_cost = Column(Numeric(15, 2))
    down_payment = Column(Numeric(15, 2))
    
    # Application Metadata
    status = Column(String(20), default=ApplicationStatus.DRAFT.value)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    guarantors = relationship("ApplicationGuarantor", back_populates="application", cascade="all, delete-orphan")
    match_results = relationship("MatchResult", back_populates="application", cascade="all, delete-orphan")
    
    @property
    def primary_guarantor(self):
        """Get the primary guarantor (owner with highest ownership %)."""
        if not self.guarantors:
            return None
        return max(self.guarantors, key=lambda g: g.ownership_percentage or 0)


class ApplicationGuarantor(Base):
    """
    A personal guarantor on a loan application.
    
    Most business loans require personal guarantees from owners.
    """
    __tablename__ = "application_guarantors"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = Column(UUID(as_uuid=True), ForeignKey("loan_applications.id", ondelete="CASCADE"), nullable=False)
    
    # Personal Information
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    ownership_percentage = Column(Numeric(5, 2))  # Ownership stake in business
    
    # Credit Information
    fico_score = Column(Integer)
    is_homeowner = Column(Boolean, default=False)
    is_us_citizen = Column(Boolean, default=True)
    
    # Credit History Flags
    has_bankruptcy = Column(Boolean, default=False)
    years_since_bankruptcy = Column(Integer)
    has_foreclosure = Column(Boolean, default=False)
    has_repossession = Column(Boolean, default=False)
    has_judgments = Column(Boolean, default=False)
    has_tax_liens = Column(Boolean, default=False)
    
    # Revolving Credit
    revolving_credit_limit = Column(Numeric(15, 2))
    revolving_credit_used = Column(Numeric(15, 2))
    
    # Relationships
    application = relationship("LoanApplication", back_populates="guarantors")
    
    @property
    def revolving_utilization(self) -> float | None:
        """Calculate revolving credit utilization percentage."""
        if self.revolving_credit_limit and self.revolving_credit_limit > 0:
            return float(self.revolving_credit_used or 0) / float(self.revolving_credit_limit) * 100
        return None
