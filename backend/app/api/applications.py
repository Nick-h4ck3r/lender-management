"""API routes for loan applications."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..models import LoanApplication, ApplicationGuarantor, ApplicationStatus
from ..schemas import (
    ApplicationCreate, ApplicationUpdate, ApplicationResponse, ApplicationSummary,
    MatchingRunResponse, MatchingDetailResponse, MatchResultResponse, MatchResultSummary,
    CriteriaDetailResponse
)
from ..services import MatchingEngine

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.post("", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(data: ApplicationCreate, db: Session = Depends(get_db)):
    """Create a new loan application."""
    # Create application
    app_data = data.model_dump(exclude={"guarantors"})
    application = LoanApplication(**app_data)
    
    # Add guarantors
    for guarantor_data in data.guarantors:
        guarantor = ApplicationGuarantor(**guarantor_data.model_dump())
        application.guarantors.append(guarantor)
    
    db.add(application)
    db.commit()
    db.refresh(application)
    
    return application


@router.get("", response_model=list[ApplicationSummary])
def list_applications(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all loan applications."""
    query = db.query(LoanApplication)
    
    if status:
        query = query.filter(LoanApplication.status == status)
    
    applications = query.order_by(LoanApplication.created_at.desc()).offset(skip).limit(limit).all()
    return applications


@router.get("/{application_id}", response_model=ApplicationResponse)
def get_application(application_id: UUID, db: Session = Depends(get_db)):
    """Get a specific loan application."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    return application


@router.put("/{application_id}", response_model=ApplicationResponse)
def update_application(
    application_id: UUID,
    data: ApplicationUpdate,
    db: Session = Depends(get_db)
):
    """Update a loan application."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(application, field, value)
    
    db.commit()
    db.refresh(application)
    
    return application


@router.delete("/{application_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(application_id: UUID, db: Session = Depends(get_db)):
    """Delete a loan application."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    db.delete(application)
    db.commit()


@router.post("/{application_id}/match", response_model=MatchingRunResponse)
def run_matching(application_id: UUID, db: Session = Depends(get_db)):
    """Run the matching engine on an application."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    # Clear existing match results
    for result in application.match_results:
        db.delete(result)
    
    # Run matching engine
    engine = MatchingEngine(db)
    results = engine.evaluate_application(application)
    
    # Save results to database
    for result in results:
        db.add(result)
    
    # Update application status
    application.status = ApplicationStatus.MATCHED.value
    
    db.commit()
    
    # Build response
    eligible_count = sum(1 for r in results if r.is_eligible)
    
    return MatchingRunResponse(
        application_id=application_id,
        total_programs=len(results),
        eligible_count=eligible_count,
        ineligible_count=len(results) - eligible_count,
        results=[
            MatchResultSummary(
                id=r.id,
                lender_name=r.program.lender.name,
                program_name=r.program.name,
                is_eligible=r.is_eligible,
                fit_score=r.fit_score,
                summary=r.summary
            )
            for r in results
        ]
    )


@router.get("/{application_id}/results", response_model=MatchingDetailResponse)
def get_match_results(application_id: UUID, db: Session = Depends(get_db)):
    """Get detailed match results for an application."""
    application = db.query(LoanApplication).filter(LoanApplication.id == application_id).first()
    
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    def to_response(result) -> MatchResultResponse:
        return MatchResultResponse(
            id=result.id,
            application_id=result.application_id,
            program_id=result.program_id,
            lender_name=result.program.lender.name,
            program_name=result.program.name,
            is_eligible=result.is_eligible,
            fit_score=result.fit_score,
            summary=result.summary,
            criteria_details=[
                CriteriaDetailResponse(
                    id=d.id,
                    criteria_type=d.criteria_type,
                    criteria_label=d.criteria_label,
                    passed=d.passed,
                    required_value=d.required_value,
                    actual_value=d.actual_value,
                    message=d.message
                )
                for d in result.criteria_details
            ],
            created_at=result.created_at
        )
    
    eligible = [to_response(r) for r in application.match_results if r.is_eligible]
    ineligible = [to_response(r) for r in application.match_results if not r.is_eligible]
    
    # Sort by fit score descending
    eligible.sort(key=lambda r: -(r.fit_score or 0))
    
    return MatchingDetailResponse(
        application_id=application_id,
        eligible=eligible,
        ineligible=ineligible
    )
