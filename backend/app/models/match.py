"""Match result database models."""
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Text, ForeignKey, Integer, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class MatchResult(Base):
    """
    Result of matching an application against a lender program.
    
    Stores both eligibility status and detailed reasoning for transparency.
    """
    __tablename__ = "match_results"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    application_id = Column(UUID(as_uuid=True), ForeignKey("loan_applications.id", ondelete="CASCADE"), nullable=False)
    program_id = Column(UUID(as_uuid=True), ForeignKey("lender_programs.id", ondelete="CASCADE"), nullable=False)
    
    # Match Status
    is_eligible = Column(Boolean, nullable=False)
    fit_score = Column(Integer)  # 0-100 score for ranking eligible matches
    
    # Summary
    summary = Column(Text)  # Brief overall assessment
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    application = relationship("LoanApplication", back_populates="match_results")
    program = relationship("LenderProgram")
    criteria_details = relationship("MatchCriteriaDetail", back_populates="match_result", cascade="all, delete-orphan")


class MatchCriteriaDetail(Base):
    """
    Detailed result for a single criterion evaluation.
    
    This provides transparency into exactly why an application
    matched or didn't match each specific requirement.
    """
    __tablename__ = "match_criteria_details"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    match_result_id = Column(UUID(as_uuid=True), ForeignKey("match_results.id", ondelete="CASCADE"), nullable=False)
    criterion_id = Column(UUID(as_uuid=True), ForeignKey("program_criteria.id", ondelete="SET NULL"))
    
    # Criterion Info (denormalized for historical record)
    criteria_type = Column(String(100), nullable=False)
    criteria_label = Column(String(255))  # Human-readable label
    
    # Evaluation Result
    passed = Column(Boolean, nullable=False)
    required_value = Column(JSON)  # What was required
    actual_value = Column(JSON)  # What the application had
    message = Column(Text)  # Explanation of the result
    
    # Relationships
    match_result = relationship("MatchResult", back_populates="criteria_details")
    criterion = relationship("ProgramCriterion")
