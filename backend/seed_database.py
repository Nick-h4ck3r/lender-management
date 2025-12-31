#!/usr/bin/env python3
"""
Seed script to populate the database with lender policies.

Usage:
    python seed_database.py
"""
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.seed import seed_lenders

def main():
    """Create tables and seed the database."""
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    print("Seeding lender data...")
    db = SessionLocal()
    try:
        seed_lenders(db)
    finally:
        db.close()
    
    print("Done!")

if __name__ == "__main__":
    main()
