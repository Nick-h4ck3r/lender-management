"""API routes package."""
from .applications import router as applications_router
from .lenders import router as lenders_router, programs_router, criteria_router

__all__ = ["applications_router", "lenders_router", "programs_router", "criteria_router"]
