"""API routes for lender management."""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional

from ..database import get_db
from ..models import Lender, LenderProgram, ProgramCriterion, GeographicRestriction, IndustryRestriction
from ..schemas import (
    LenderCreate, LenderUpdate, LenderResponse, LenderSummary,
    LenderProgramCreate, LenderProgramUpdate, LenderProgramResponse,
    ProgramCriterionCreate, ProgramCriterionUpdate, ProgramCriterionResponse,
    GeographicRestrictionCreate, GeographicRestrictionResponse,
    IndustryRestrictionCreate, IndustryRestrictionResponse,
)

router = APIRouter(prefix="/lenders", tags=["Lenders"])


# ============== Lender Endpoints ==============

@router.post("", response_model=LenderResponse, status_code=status.HTTP_201_CREATED)
def create_lender(data: LenderCreate, db: Session = Depends(get_db)):
    """Create a new lender with optional programs."""
    lender_data = data.model_dump(exclude={"programs"})
    lender = Lender(**lender_data)
    
    # Add programs if provided
    for program_data in data.programs:
        program = _create_program_from_data(program_data)
        lender.programs.append(program)
    
    db.add(lender)
    db.commit()
    db.refresh(lender)
    
    return lender


@router.get("", response_model=list[LenderSummary])
def list_lenders(
    active_only: bool = False,
    db: Session = Depends(get_db)
):
    """List all lenders."""
    query = db.query(Lender)
    
    if active_only:
        query = query.filter(Lender.is_active == True)
    
    lenders = query.order_by(Lender.name).all()
    return lenders


@router.get("/{lender_id}", response_model=LenderResponse)
def get_lender(lender_id: UUID, db: Session = Depends(get_db)):
    """Get a specific lender with all programs and criteria."""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    
    return lender


@router.put("/{lender_id}", response_model=LenderResponse)
def update_lender(lender_id: UUID, data: LenderUpdate, db: Session = Depends(get_db)):
    """Update a lender's basic information."""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lender, field, value)
    
    db.commit()
    db.refresh(lender)
    
    return lender


@router.delete("/{lender_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_lender(lender_id: UUID, db: Session = Depends(get_db)):
    """Delete a lender and all associated programs."""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    
    db.delete(lender)
    db.commit()


# ============== Program Endpoints ==============

@router.post("/{lender_id}/programs", response_model=LenderProgramResponse, status_code=status.HTTP_201_CREATED)
def create_program(lender_id: UUID, data: LenderProgramCreate, db: Session = Depends(get_db)):
    """Add a new program to a lender."""
    lender = db.query(Lender).filter(Lender.id == lender_id).first()
    
    if not lender:
        raise HTTPException(status_code=404, detail="Lender not found")
    
    program = _create_program_from_data(data)
    program.lender_id = lender_id
    
    db.add(program)
    db.commit()
    db.refresh(program)
    
    return program


def _create_program_from_data(data: LenderProgramCreate) -> LenderProgram:
    """Helper to create a program with nested data."""
    program_data = data.model_dump(exclude={"criteria", "geographic_restrictions", "industry_restrictions"})
    program = LenderProgram(**program_data)
    
    # Add criteria
    for criterion_data in data.criteria:
        criterion = ProgramCriterion(**criterion_data.model_dump())
        program.criteria.append(criterion)
    
    # Add geographic restrictions
    for geo_data in data.geographic_restrictions:
        geo = GeographicRestriction(**geo_data.model_dump())
        program.geographic_restrictions.append(geo)
    
    # Add industry restrictions
    for industry_data in data.industry_restrictions:
        industry = IndustryRestriction(**industry_data.model_dump())
        program.industry_restrictions.append(industry)
    
    return program


# ============== Programs Router ==============

programs_router = APIRouter(prefix="/programs", tags=["Programs"])


@programs_router.get("/{program_id}", response_model=LenderProgramResponse)
def get_program(program_id: UUID, db: Session = Depends(get_db)):
    """Get a specific program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    return program


@programs_router.put("/{program_id}", response_model=LenderProgramResponse)
def update_program(program_id: UUID, data: LenderProgramUpdate, db: Session = Depends(get_db)):
    """Update a program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(program, field, value)
    
    db.commit()
    db.refresh(program)
    
    return program


@programs_router.delete("/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_program(program_id: UUID, db: Session = Depends(get_db)):
    """Delete a program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    db.delete(program)
    db.commit()


# ============== Criteria Endpoint ==============

@programs_router.post("/{program_id}/criteria", response_model=ProgramCriterionResponse, status_code=status.HTTP_201_CREATED)
def add_criterion(program_id: UUID, data: ProgramCriterionCreate, db: Session = Depends(get_db)):
    """Add a new criterion to a program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    criterion = ProgramCriterion(**data.model_dump())
    criterion.program_id = program_id
    
    db.add(criterion)
    db.commit()
    db.refresh(criterion)
    
    return criterion


# ============== Criteria Router ==============

criteria_router = APIRouter(prefix="/criteria", tags=["Criteria"])


@criteria_router.put("/{criterion_id}", response_model=ProgramCriterionResponse)
def update_criterion(criterion_id: UUID, data: ProgramCriterionUpdate, db: Session = Depends(get_db)):
    """Update a criterion."""
    criterion = db.query(ProgramCriterion).filter(ProgramCriterion.id == criterion_id).first()
    
    if not criterion:
        raise HTTPException(status_code=404, detail="Criterion not found")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(criterion, field, value)
    
    db.commit()
    db.refresh(criterion)
    
    return criterion


@criteria_router.delete("/{criterion_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_criterion(criterion_id: UUID, db: Session = Depends(get_db)):
    """Delete a criterion."""
    criterion = db.query(ProgramCriterion).filter(ProgramCriterion.id == criterion_id).first()
    
    if not criterion:
        raise HTTPException(status_code=404, detail="Criterion not found")
    
    db.delete(criterion)
    db.commit()


# ============== Geographic Restrictions ==============

@programs_router.post("/{program_id}/geographic-restrictions", response_model=GeographicRestrictionResponse, status_code=status.HTTP_201_CREATED)
def add_geographic_restriction(program_id: UUID, data: GeographicRestrictionCreate, db: Session = Depends(get_db)):
    """Add a geographic restriction to a program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    restriction = GeographicRestriction(**data.model_dump())
    restriction.program_id = program_id
    
    db.add(restriction)
    db.commit()
    db.refresh(restriction)
    
    return restriction


# ============== Industry Restrictions ==============

@programs_router.post("/{program_id}/industry-restrictions", response_model=IndustryRestrictionResponse, status_code=status.HTTP_201_CREATED)
def add_industry_restriction(program_id: UUID, data: IndustryRestrictionCreate, db: Session = Depends(get_db)):
    """Add an industry restriction to a program."""
    program = db.query(LenderProgram).filter(LenderProgram.id == program_id).first()
    
    if not program:
        raise HTTPException(status_code=404, detail="Program not found")
    
    restriction = IndustryRestriction(**data.model_dump())
    restriction.program_id = program_id
    
    db.add(restriction)
    db.commit()
    db.refresh(restriction)
    
    return restriction
