"""
Lender Matching Platform - FastAPI Application

This application provides a loan underwriting and lender matching system
that evaluates business loan applications against multiple lenders' credit policies.
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import engine, Base
from .api import applications_router, lenders_router, programs_router, criteria_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - create tables on startup."""
    # Create database tables on startup
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as e:
        print(f"Warning: Could not create database tables: {e}")
        print("Make sure PostgreSQL is running and run 'python seed_database.py' to initialize.")
    yield


# Create FastAPI app
app = FastAPI(
    title="Lender Matching Platform",
    description="""
    A loan underwriting and lender matching system that evaluates business loan 
    applications against multiple lenders' credit policies.
    
    ## Features
    
    * **Loan Applications** - Create and manage loan applications with borrower/business details
    * **Lender Policies** - Configure lender programs with flexible eligibility criteria
    * **Matching Engine** - Evaluate applications against all lenders and get ranked matches
    * **Detailed Reasoning** - See exactly which criteria passed or failed for each lender
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(applications_router, prefix=settings.api_prefix)
app.include_router(lenders_router, prefix=settings.api_prefix)
app.include_router(programs_router, prefix=settings.api_prefix)
app.include_router(criteria_router, prefix=settings.api_prefix)


@app.get("/")
def root():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Lender Matching Platform",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "healthy"}

