"""
Seed data for lender policies.

This module contains the structured lender policy data extracted from the PDF documents.
Each lender is configured with their programs, criteria, and restrictions.
"""
from sqlalchemy.orm import Session
from ..models import Lender, LenderProgram, ProgramCriterion, GeographicRestriction, IndustryRestriction


def seed_lenders(db: Session):
    """Seed the database with lender policies from the PDF documents."""
    
    # Check if already seeded
    existing = db.query(Lender).first()
    if existing:
        print("Database already seeded, skipping...")
        return
    
    lenders = [
        create_stearns_bank(),
        create_apex_commercial(),
        create_advantage_plus(),
        create_citizens_bank(),
        create_falcon_equipment(),
    ]
    
    for lender in lenders:
        db.add(lender)
    
    db.commit()
    print(f"Seeded {len(lenders)} lenders successfully!")


def create_stearns_bank() -> Lender:
    """Create Stearns Bank lender with their Credit Box tiers."""
    lender = Lender(
        name="Stearns Bank",
        notes="Equipment Finance Credit Box - Guidelines for partners"
    )
    
    # Tier 1 - Best rates with PayNet
    tier1 = LenderProgram(
        name="Tier 1 (With PayNet)",
        tier="Tier 1",
        rate_type="A",
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier1.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=725, 
                        failure_message="FICO score must be 725 or higher for Tier 1"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=685,
                        failure_message="PayNet score must be 685 or higher for Tier 1"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="Business must have 3+ years operating history"),
        ProgramCriterion(criteria_type="has_bankruptcy", operator="==", value=False,
                        failure_message="No bankruptcy in last 7 years"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=7,
                        failure_message="Bankruptcy must be discharged 7+ years ago"),
    ]
    tier1.industry_restrictions = _get_stearns_industry_restrictions()
    
    # Tier 2 - Mid tier with PayNet
    tier2 = LenderProgram(
        name="Tier 2 (With PayNet)",
        tier="Tier 2",
        rate_type="B",
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier2.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=710,
                        failure_message="FICO score must be 710 or higher for Tier 2"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=675,
                        failure_message="PayNet score must be 675 or higher for Tier 2"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="Business must have 3+ years operating history"),
        ProgramCriterion(criteria_type="has_bankruptcy", operator="==", value=False,
                        failure_message="No bankruptcy in last 7 years"),
    ]
    tier2.industry_restrictions = _get_stearns_industry_restrictions()
    
    # Tier 3 - Entry tier with PayNet
    tier3 = LenderProgram(
        name="Tier 3 (With PayNet)",
        tier="Tier 3",
        rate_type="C",
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier3.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="FICO score must be 700 or higher for Tier 3"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=665,
                        failure_message="PayNet score must be 665 or higher for Tier 3"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=2,
                        failure_message="Business must have 2+ years operating history"),
        ProgramCriterion(criteria_type="has_bankruptcy", operator="==", value=False,
                        failure_message="No bankruptcy in last 7 years"),
    ]
    tier3.industry_restrictions = _get_stearns_industry_restrictions()
    
    lender.programs = [tier1, tier2, tier3]
    return lender


def _get_stearns_industry_restrictions() -> list[IndustryRestriction]:
    """Get Stearns Bank industry restrictions."""
    excluded = [
        "Gaming", "Gambling", "Casino", "Aesthetic", "Oil & Gas", "Petroleum",
        "Weapons", "Firearms", "OTR Trucking", "Hazmat", "MSB", "Money Service",
        "Real Estate", "Beauty Salon", "Tanning Salon", "Adult Entertainment",
        "Restaurant", "Tattoo", "Piercing", "Car Wash"
    ]
    return [IndustryRestriction(industry_name=name, restriction_type="excluded") for name in excluded]


def create_apex_commercial() -> Lender:
    """Create Apex Commercial Capital lender."""
    lender = Lender(
        name="Apex Commercial Capital",
        contact_email="credit@apexcommercial.com",
        notes="Equipment Finance Broker Rate Table"
    )
    
    # A+ Rate Program
    a_plus = LenderProgram(
        name="A+ Rate Program",
        tier="A+",
        rate_type="A+",
        base_rate=6.50,
        min_amount=10000,
        max_amount=500000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    a_plus.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=720,
                        failure_message="A+ Rate requires FICO 720+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=670,
                        failure_message="A+ Rate requires PayNet 670+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=5,
                        failure_message="A+ Rate requires 5+ years in business"),
        ProgramCriterion(criteria_type="revolving_utilization", operator="<=", value=50,
                        failure_message="Revolving utilization must be 50% or less"),
        ProgramCriterion(criteria_type="equipment_age", operator="<=", value=5,
                        failure_message="Equipment must be 5 years old or newer for A+ rate"),
    ]
    a_plus.geographic_restrictions = _get_apex_geo_restrictions()
    a_plus.industry_restrictions = _get_apex_industry_restrictions()
    
    # A Rate Program
    a_rate = LenderProgram(
        name="A Rate Program",
        tier="A",
        rate_type="A",
        base_rate=7.25,
        min_amount=10000,
        max_amount=500000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    a_rate.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="A Rate requires FICO 700+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=660,
                        failure_message="A Rate requires PayNet 660+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=5,
                        failure_message="A Rate requires 5+ years in business"),
        ProgramCriterion(criteria_type="revolving_utilization", operator="<=", value=50,
                        failure_message="Revolving utilization must be 50% or less"),
    ]
    a_rate.geographic_restrictions = _get_apex_geo_restrictions()
    a_rate.industry_restrictions = _get_apex_industry_restrictions()
    
    # B Rate Program
    b_rate = LenderProgram(
        name="B Rate Program",
        tier="B",
        rate_type="B",
        base_rate=8.25,
        min_amount=10000,
        max_amount=250000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    b_rate.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=670,
                        failure_message="B Rate requires FICO 670+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=650,
                        failure_message="B Rate requires PayNet 650+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="B Rate requires 3+ years in business"),
        ProgramCriterion(criteria_type="revolving_utilization", operator="<=", value=50,
                        failure_message="Revolving utilization must be 50% or less"),
    ]
    b_rate.geographic_restrictions = _get_apex_geo_restrictions()
    b_rate.industry_restrictions = _get_apex_industry_restrictions()
    
    # C Rate Program
    c_rate = LenderProgram(
        name="C Rate Program",
        tier="C",
        rate_type="C",
        base_rate=11.00,
        min_amount=10000,
        max_amount=100000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    c_rate.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=640,
                        failure_message="C Rate requires FICO 640+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=640,
                        failure_message="C Rate requires PayNet 640+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=2,
                        failure_message="C Rate requires 2+ years in business"),
    ]
    c_rate.geographic_restrictions = _get_apex_geo_restrictions()
    c_rate.industry_restrictions = _get_apex_industry_restrictions()
    
    lender.programs = [a_plus, a_rate, b_rate, c_rate]
    return lender


def _get_apex_geo_restrictions() -> list[GeographicRestriction]:
    """Get Apex Commercial geographic restrictions."""
    return [
        GeographicRestriction(state_code="CA", restriction_type="excluded"),
        GeographicRestriction(state_code="NV", restriction_type="excluded"),
        GeographicRestriction(state_code="ND", restriction_type="excluded"),
        GeographicRestriction(state_code="VT", restriction_type="excluded"),
    ]


def _get_apex_industry_restrictions() -> list[IndustryRestriction]:
    """Get Apex Commercial industry restrictions."""
    excluded = [
        "Aircraft", "Boats", "ATM", "Audio Visual", "Cannabis", "Casino", "Gambling",
        "Church", "Non-profit", "Copier", "Electric Vehicle", "Furniture", "Kiosk",
        "Leasehold Improvement", "Logging", "Nail Salon", "Petroleum", "Oil & Gas",
        "Private Party Sale", "Sale Leaseback", "Signage", "Tanning", "Trucking"
    ]
    return [IndustryRestriction(industry_name=name, restriction_type="excluded") for name in excluded]


def create_advantage_plus() -> Lender:
    """Create Advantage+ Financing lender."""
    lender = Lender(
        name="Advantage+ Financing",
        contact_email="SalesSupport@advantageplusfinancing.com",
        contact_phone="(262) 439-7600",
        notes="Broker ICP for Non-Trucking Applications up to $75,000"
    )
    
    # Standard Program (Established businesses)
    standard = LenderProgram(
        name="Standard Program",
        tier="Standard",
        rate_type="A-B",
        min_amount=10000,
        max_amount=75000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    standard.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=680,
                        failure_message="Minimum FICO 680 required (Equifax v5)"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="Minimum 3 years industry experience required"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
        ProgramCriterion(criteria_type="has_bankruptcy", operator="==", value=False,
                        failure_message="No bankruptcy history allowed"),
        ProgramCriterion(criteria_type="has_judgments", operator="==", value=False,
                        failure_message="No judgment history allowed"),
        ProgramCriterion(criteria_type="has_foreclosure", operator="==", value=False,
                        failure_message="No foreclosure history allowed"),
        ProgramCriterion(criteria_type="has_tax_liens", operator="==", value=False,
                        failure_message="No tax liens allowed"),
    ]
    standard.industry_restrictions = [
        IndustryRestriction(industry_name="Trucking", restriction_type="excluded")
    ]
    
    # Startup Program
    startup = LenderProgram(
        name="Startup Program",
        tier="Startup",
        rate_type="B",
        min_amount=10000,
        max_amount=75000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    startup.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="Startups require FICO 700+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=0,
                        failure_message="Industry experience preferred"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
        ProgramCriterion(criteria_type="has_bankruptcy", operator="==", value=False,
                        failure_message="No bankruptcy history allowed"),
        ProgramCriterion(criteria_type="has_judgments", operator="==", value=False,
                        failure_message="No judgment history allowed"),
        ProgramCriterion(criteria_type="has_foreclosure", operator="==", value=False,
                        failure_message="No foreclosure history allowed"),
        ProgramCriterion(criteria_type="has_tax_liens", operator="==", value=False,
                        failure_message="No tax liens allowed"),
    ]
    startup.industry_restrictions = [
        IndustryRestriction(industry_name="Trucking", restriction_type="excluded")
    ]
    
    lender.programs = [standard, startup]
    return lender


def create_citizens_bank() -> Lender:
    """Create Citizens Bank lender."""
    lender = Lender(
        name="Citizens Bank",
        contact_email="joey.walter@thecitizensbank.net",
        contact_phone="501-451-5113",
        notes="Equipment Finance Program 2025"
    )
    
    # Tier 1 - General Program
    tier1 = LenderProgram(
        name="Tier 1 - General Program",
        tier="Tier 1",
        rate_type="Standard",
        min_amount=10000,
        max_amount=75000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier1.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="Tier 1 requires TransUnion 700+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=2,
                        failure_message="Tier 1 requires 2+ years in business"),
        ProgramCriterion(criteria_type="is_homeowner", operator="==", value=True,
                        failure_message="Homeownership required for Tier 1"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=5,
                        failure_message="Bankruptcy must be discharged 5+ years ago"),
    ]
    tier1.geographic_restrictions = [
        GeographicRestriction(state_code="CA", restriction_type="excluded")
    ]
    tier1.industry_restrictions = [
        IndustryRestriction(industry_name="Cannabis", restriction_type="excluded")
    ]
    
    # Tier 2 - Startup Program
    tier2_startup = LenderProgram(
        name="Tier 2 - Startup Program",
        tier="Tier 2",
        rate_type="Startup",
        min_amount=10000,
        max_amount=50000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier2_startup.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="Startup program requires TransUnion 700+"),
        ProgramCriterion(criteria_type="is_homeowner", operator="==", value=True,
                        failure_message="Homeownership required"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=0,
                        failure_message="5+ years verifiable industry experience required"),
    ]
    tier2_startup.geographic_restrictions = [
        GeographicRestriction(state_code="CA", restriction_type="excluded")
    ]
    tier2_startup.industry_restrictions = [
        IndustryRestriction(industry_name="Cannabis", restriction_type="excluded")
    ]
    
    # Tier 2 - Non-Homeowner Program
    tier2_nonhomeowner = LenderProgram(
        name="Tier 2 - Non-Homeowner Program",
        tier="Tier 2",
        rate_type="Non-Homeowner",
        min_amount=10000,
        max_amount=50000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier2_nonhomeowner.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="Non-homeowner program requires TransUnion 700+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=2,
                        failure_message="Non-homeowner program requires 2+ years in business"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
    ]
    tier2_nonhomeowner.geographic_restrictions = [
        GeographicRestriction(state_code="CA", restriction_type="excluded")
    ]
    tier2_nonhomeowner.industry_restrictions = [
        IndustryRestriction(industry_name="Cannabis", restriction_type="excluded")
    ]
    
    # Tier 3 - Full Financials
    tier3 = LenderProgram(
        name="Tier 3 - Full Financials",
        tier="Tier 3",
        rate_type="Full Financials",
        min_amount=75000,
        max_amount=1000000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    tier3.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=650,
                        failure_message="Tier 3 requires minimum FICO 650"),
        ProgramCriterion(criteria_type="is_us_citizen", operator="==", value=True,
                        failure_message="US citizenship required"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=5,
                        failure_message="Bankruptcy must be discharged 5+ years ago"),
    ]
    tier3.geographic_restrictions = [
        GeographicRestriction(state_code="CA", restriction_type="excluded")
    ]
    tier3.industry_restrictions = [
        IndustryRestriction(industry_name="Cannabis", restriction_type="excluded")
    ]
    
    lender.programs = [tier1, tier2_startup, tier2_nonhomeowner, tier3]
    return lender


def create_falcon_equipment() -> Lender:
    """Create Falcon Equipment Finance lender."""
    lender = Lender(
        name="Falcon Equipment Finance",
        contact_email="ETickner@FalconEquipmentFinance.com",
        contact_phone="651.332.6517",
        notes="Rates & Programs November 2025"
    )
    
    # A Credit Program
    a_credit = LenderProgram(
        name="A Credit Program",
        tier="A",
        rate_type="A",
        base_rate=7.75,
        min_amount=15000,
        max_amount=350000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    a_credit.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=700,
                        failure_message="A Credit requires FICO 700+ (Trucking A/B only)"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=680,
                        failure_message="A Credit requires PayNet 680+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=5,
                        failure_message="A Credit requires 5+ years in business"),
        ProgramCriterion(criteria_type="comparable_credit", operator=">=", value=70,
                        failure_message="Comparable credit of at least 70% of loan amount required"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=15,
                        failure_message="Bankruptcy must be dismissed/discharged 15+ years ago"),
    ]
    
    # B Credit Program
    b_credit = LenderProgram(
        name="B Credit Program",
        tier="B",
        rate_type="B",
        base_rate=8.25,
        min_amount=15000,
        max_amount=350000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    b_credit.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=680,
                        failure_message="B Credit requires FICO 680+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=660,
                        failure_message="B Credit requires PayNet 660+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="B Credit requires 3+ years in business"),
        ProgramCriterion(criteria_type="comparable_credit", operator=">=", value=70,
                        failure_message="Comparable credit of at least 70% of loan amount required"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=15,
                        failure_message="Bankruptcy must be dismissed/discharged 15+ years ago"),
    ]
    
    # C Credit Program
    c_credit = LenderProgram(
        name="C Credit Program",
        tier="C",
        rate_type="C",
        base_rate=9.00,
        min_amount=15000,
        max_amount=250000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    c_credit.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=680,
                        failure_message="C Credit requires FICO 680+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=660,
                        failure_message="C Credit requires PayNet 660+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="C Credit requires 3+ years in business"),
        ProgramCriterion(criteria_type="comparable_credit", operator=">=", value=70,
                        failure_message="Comparable credit of at least 70% of loan amount required"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=15,
                        failure_message="Bankruptcy must be dismissed/discharged 15+ years ago"),
    ]
    
    # D Credit Program
    d_credit = LenderProgram(
        name="D Credit Program",
        tier="D",
        rate_type="D",
        base_rate=10.00,
        min_amount=15000,
        max_amount=150000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    d_credit.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=680,
                        failure_message="D Credit requires FICO 680+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=660,
                        failure_message="D Credit requires PayNet 660+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="D Credit requires 3+ years in business"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=15,
                        failure_message="Bankruptcy must be dismissed/discharged 15+ years ago"),
    ]
    
    # E Credit Program
    e_credit = LenderProgram(
        name="E Credit Program",
        tier="E",
        rate_type="E",
        base_rate=12.00,
        min_amount=15000,
        max_amount=150000,
        min_term_months=24,
        max_term_months=60,
        is_active=True
    )
    e_credit.criteria = [
        ProgramCriterion(criteria_type="fico_score", operator=">=", value=680,
                        failure_message="E Credit requires FICO 680+"),
        ProgramCriterion(criteria_type="paynet_score", operator=">=", value=660,
                        failure_message="E Credit requires PayNet 660+"),
        ProgramCriterion(criteria_type="time_in_business", operator=">=", value=3,
                        failure_message="E Credit requires 3+ years in business"),
        ProgramCriterion(criteria_type="years_since_bankruptcy", operator=">=", value=15,
                        failure_message="Bankruptcy must be dismissed/discharged 15+ years ago"),
    ]
    
    lender.programs = [a_credit, b_credit, c_credit, d_credit, e_credit]
    return lender
