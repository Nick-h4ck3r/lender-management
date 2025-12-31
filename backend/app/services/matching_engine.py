"""
Matching Engine Service

This module contains the core logic for evaluating loan applications
against lender criteria and calculating fit scores.

The engine is designed to be extensible - new criteria types can be
added by extending the CRITERIA_EVALUATORS dictionary.
"""
from typing import Any
from sqlalchemy.orm import Session
from decimal import Decimal

from ..models import (
    LoanApplication, ApplicationGuarantor, LenderProgram, 
    ProgramCriterion, GeographicRestriction, IndustryRestriction,
    MatchResult, MatchCriteriaDetail
)


class CriterionResult:
    """Result of evaluating a single criterion."""
    
    def __init__(
        self,
        criteria_type: str,
        passed: bool,
        required_value: Any,
        actual_value: Any,
        message: str,
        label: str = None
    ):
        self.criteria_type = criteria_type
        self.passed = passed
        self.required_value = required_value
        self.actual_value = actual_value
        self.message = message
        self.label = label or criteria_type.replace("_", " ").title()


def _get_numeric_value(value: Any) -> float | None:
    """Helper to extract numeric value from various formats."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, dict):
        return value.get("value")
    return None


def _evaluate_comparison(actual: float, operator: str, value: Any) -> bool:
    """Evaluate a comparison between actual value and threshold."""
    threshold = _get_numeric_value(value)
    if threshold is None or actual is None:
        return False
    
    if operator == ">=":
        return actual >= threshold
    elif operator == "<=":
        return actual <= threshold
    elif operator == ">":
        return actual > threshold
    elif operator == "<":
        return actual < threshold
    elif operator == "==":
        return actual == threshold
    elif operator == "!=":
        return actual != threshold
    elif operator == "between":
        if isinstance(value, dict):
            min_val = value.get("min", float("-inf"))
            max_val = value.get("max", float("inf"))
            return min_val <= actual <= max_val
    return False


class MatchingEngine:
    """
    Core engine for matching loan applications against lender programs.
    
    The engine evaluates all active programs and returns a list of match
    results with detailed reasoning for each criterion.
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    def evaluate_application(self, application: LoanApplication) -> list[MatchResult]:
        """
        Evaluate an application against all active lender programs.
        
        Args:
            application: The loan application to evaluate
            
        Returns:
            List of MatchResult objects for all programs
        """
        # Get all active programs
        programs = self.db.query(LenderProgram).filter(
            LenderProgram.is_active == True
        ).all()
        
        results = []
        for program in programs:
            if not program.lender.is_active:
                continue
            result = self.evaluate_program(application, program)
            results.append(result)
        
        # Sort by eligibility (eligible first) then by fit score (descending)
        results.sort(key=lambda r: (-int(r.is_eligible), -(r.fit_score or 0)))
        
        return results
    
    def evaluate_program(self, application: LoanApplication, program: LenderProgram) -> MatchResult:
        """
        Evaluate an application against a single program.
        
        Args:
            application: The loan application to evaluate
            program: The lender program to check against
            
        Returns:
            MatchResult with eligibility, fit score, and detailed reasoning
        """
        criteria_results = []
        
        # Check geographic restrictions
        geo_result = self._check_geographic_restrictions(application, program)
        if geo_result:
            criteria_results.append(geo_result)
        
        # Check industry restrictions
        industry_result = self._check_industry_restrictions(application, program)
        if industry_result:
            criteria_results.append(industry_result)
        
        # Check loan amount range
        amount_result = self._check_loan_amount(application, program)
        if amount_result:
            criteria_results.append(amount_result)
        
        # Check term range
        term_result = self._check_term(application, program)
        if term_result:
            criteria_results.append(term_result)
        
        # Evaluate all program criteria
        for criterion in program.criteria:
            result = self.evaluate_criterion(application, criterion)
            criteria_results.append(result)
        
        # Determine eligibility - all required criteria must pass
        is_eligible = all(
            r.passed for r in criteria_results 
        )
        
        # Calculate fit score for eligible applications
        fit_score = None
        if is_eligible:
            fit_score = self._calculate_fit_score(application, program, criteria_results)
        
        # Generate summary
        summary = self._generate_summary(is_eligible, criteria_results, program)
        
        # Create match result
        match_result = MatchResult(
            application_id=application.id,
            program_id=program.id,
            is_eligible=is_eligible,
            fit_score=fit_score,
            summary=summary
        )
        
        # Add criteria details
        for r in criteria_results:
            detail = MatchCriteriaDetail(
                criteria_type=r.criteria_type,
                criteria_label=r.label,
                passed=r.passed,
                required_value=r.required_value,
                actual_value=r.actual_value,
                message=r.message
            )
            match_result.criteria_details.append(detail)
        
        return match_result
    
    def evaluate_criterion(self, application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
        """
        Evaluate a single criterion against an application.
        
        Args:
            application: The loan application
            criterion: The criterion to evaluate
            
        Returns:
            CriterionResult with pass/fail status and reasoning
        """
        evaluator = CRITERIA_EVALUATORS.get(criterion.criteria_type)
        
        if evaluator:
            return evaluator(application, criterion)
        
        # Unknown criterion type - skip with warning
        return CriterionResult(
            criteria_type=criterion.criteria_type,
            passed=True,  # Don't fail on unknown criteria
            required_value=criterion.value,
            actual_value=None,
            message=f"Unknown criterion type: {criterion.criteria_type}",
            label=criterion.criteria_type
        )
    
    def _check_geographic_restrictions(
        self, application: LoanApplication, program: LenderProgram
    ) -> CriterionResult | None:
        """Check if application state is allowed."""
        restrictions = program.geographic_restrictions
        if not restrictions:
            return None
        
        excluded_states = [r.state_code for r in restrictions if r.restriction_type == "excluded"]
        
        if application.business_state in excluded_states:
            return CriterionResult(
                criteria_type="geographic_restriction",
                passed=False,
                required_value={"excluded_states": excluded_states},
                actual_value=application.business_state,
                message=f"State {application.business_state} is not served by this lender",
                label="Geographic Eligibility"
            )
        
        return CriterionResult(
            criteria_type="geographic_restriction",
            passed=True,
            required_value={"excluded_states": excluded_states},
            actual_value=application.business_state,
            message="State is eligible",
            label="Geographic Eligibility"
        )
    
    def _check_industry_restrictions(
        self, application: LoanApplication, program: LenderProgram
    ) -> CriterionResult | None:
        """Check if application industry is allowed."""
        restrictions = program.industry_restrictions
        if not restrictions:
            return None
        
        excluded_industries = [r.industry_name.lower() for r in restrictions if r.restriction_type == "excluded"]
        app_industry = application.industry.lower()
        
        # Check for exact match or substring match
        is_excluded = any(
            excl in app_industry or app_industry in excl 
            for excl in excluded_industries
        )
        
        if is_excluded:
            return CriterionResult(
                criteria_type="industry_restriction",
                passed=False,
                required_value={"excluded_industries": excluded_industries},
                actual_value=application.industry,
                message=f"Industry '{application.industry}' is not served by this lender",
                label="Industry Eligibility"
            )
        
        return CriterionResult(
            criteria_type="industry_restriction",
            passed=True,
            required_value={"excluded_industries": excluded_industries},
            actual_value=application.industry,
            message="Industry is eligible",
            label="Industry Eligibility"
        )
    
    def _check_loan_amount(
        self, application: LoanApplication, program: LenderProgram
    ) -> CriterionResult | None:
        """Check if loan amount is within program range."""
        min_amount = program.min_amount
        max_amount = program.max_amount
        
        if min_amount is None and max_amount is None:
            return None
        
        loan_amount = float(application.loan_amount)
        passed = True
        message = "Loan amount is within program range"
        
        if min_amount and loan_amount < float(min_amount):
            passed = False
            message = f"Loan amount ${loan_amount:,.0f} is below minimum ${float(min_amount):,.0f}"
        elif max_amount and loan_amount > float(max_amount):
            passed = False
            message = f"Loan amount ${loan_amount:,.0f} exceeds maximum ${float(max_amount):,.0f}"
        
        return CriterionResult(
            criteria_type="loan_amount",
            passed=passed,
            required_value={"min": float(min_amount) if min_amount else None, "max": float(max_amount) if max_amount else None},
            actual_value=loan_amount,
            message=message,
            label="Loan Amount Range"
        )
    
    def _check_term(
        self, application: LoanApplication, program: LenderProgram
    ) -> CriterionResult | None:
        """Check if loan term is within program range."""
        min_term = program.min_term_months
        max_term = program.max_term_months
        
        if min_term is None and max_term is None:
            return None
        
        term = application.term_months
        passed = True
        message = "Loan term is within program range"
        
        if min_term and term < min_term:
            passed = False
            message = f"Term {term} months is below minimum {min_term} months"
        elif max_term and term > max_term:
            passed = False
            message = f"Term {term} months exceeds maximum {max_term} months"
        
        return CriterionResult(
            criteria_type="term_months",
            passed=passed,
            required_value={"min": min_term, "max": max_term},
            actual_value=term,
            message=message,
            label="Loan Term"
        )
    
    def _calculate_fit_score(
        self, 
        application: LoanApplication, 
        program: LenderProgram,
        criteria_results: list[CriterionResult]
    ) -> int:
        """
        Calculate a fit score (0-100) for an eligible application.
        
        The score is based on how much margin the application has
        above the minimum requirements.
        """
        score = 50  # Base score for meeting all requirements
        margin_points = 0
        margin_count = 0
        
        primary_guarantor = application.primary_guarantor
        
        # Calculate margin for FICO score
        for criterion in program.criteria:
            if criterion.criteria_type == "fico_score" and primary_guarantor:
                required = _get_numeric_value(criterion.value)
                actual = primary_guarantor.fico_score
                if required and actual:
                    # +1 point for every 10 points above minimum, up to 25 points
                    margin = min((actual - required) / 10, 25)
                    if margin > 0:
                        margin_points += margin
                        margin_count += 1
            
            # Calculate margin for PayNet score
            elif criterion.criteria_type == "paynet_score":
                required = _get_numeric_value(criterion.value)
                actual = application.paynet_score
                if required and actual:
                    margin = min((actual - required) / 10, 25)
                    if margin > 0:
                        margin_points += margin
                        margin_count += 1
            
            # Calculate margin for time in business
            elif criterion.criteria_type == "time_in_business":
                required = _get_numeric_value(criterion.value)
                actual = application.years_in_business
                if required and actual:
                    # +5 points per year above minimum, up to 25 points
                    margin = min((actual - required) * 5, 25)
                    if margin > 0:
                        margin_points += margin
                        margin_count += 1
        
        if margin_count > 0:
            score += int(margin_points / margin_count)
        
        return min(score, 100)
    
    def _generate_summary(
        self, 
        is_eligible: bool, 
        criteria_results: list[CriterionResult],
        program: LenderProgram
    ) -> str:
        """Generate a human-readable summary of the match result."""
        if is_eligible:
            return f"Eligible for {program.lender.name} - {program.name}"
        
        # Find the main rejection reasons
        failed = [r for r in criteria_results if not r.passed]
        if len(failed) == 1:
            return f"Not eligible: {failed[0].message}"
        elif len(failed) <= 3:
            reasons = "; ".join(r.label for r in failed)
            return f"Not eligible: Failed {reasons}"
        else:
            return f"Not eligible: Failed {len(failed)} criteria"


# ============== Criterion Evaluators ==============
# Each evaluator takes (application, criterion) and returns CriterionResult

def _evaluate_fico_score(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate FICO score criterion against primary guarantor."""
    primary_guarantor = application.primary_guarantor
    actual_score = primary_guarantor.fico_score if primary_guarantor else None
    required = _get_numeric_value(criterion.value)
    
    if actual_score is None:
        return CriterionResult(
            criteria_type="fico_score",
            passed=False,
            required_value=required,
            actual_value=None,
            message="No FICO score provided",
            label="FICO Score"
        )
    
    passed = _evaluate_comparison(actual_score, criterion.operator, criterion.value)
    
    if passed:
        message = f"FICO score {actual_score} meets minimum requirement of {required}"
    else:
        message = criterion.failure_message or f"FICO score {actual_score} does not meet minimum requirement of {required}"
    
    return CriterionResult(
        criteria_type="fico_score",
        passed=passed,
        required_value=required,
        actual_value=actual_score,
        message=message,
        label="FICO Score"
    )


def _evaluate_paynet_score(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate PayNet score criterion."""
    actual_score = application.paynet_score
    required = _get_numeric_value(criterion.value)
    
    if actual_score is None:
        # Some lenders allow no PayNet with adjusted criteria
        return CriterionResult(
            criteria_type="paynet_score",
            passed=False,
            required_value=required,
            actual_value=None,
            message="No PayNet score provided",
            label="PayNet Score"
        )
    
    passed = _evaluate_comparison(actual_score, criterion.operator, criterion.value)
    
    if passed:
        message = f"PayNet score {actual_score} meets minimum requirement of {required}"
    else:
        message = criterion.failure_message or f"PayNet score {actual_score} does not meet minimum requirement of {required}"
    
    return CriterionResult(
        criteria_type="paynet_score",
        passed=passed,
        required_value=required,
        actual_value=actual_score,
        message=message,
        label="PayNet Score"
    )


def _evaluate_time_in_business(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate time in business criterion."""
    actual = application.years_in_business
    required = _get_numeric_value(criterion.value)
    
    passed = _evaluate_comparison(actual, criterion.operator, criterion.value)
    
    if passed:
        message = f"{actual} years in business meets minimum requirement of {required} years"
    else:
        message = criterion.failure_message or f"{actual} years in business does not meet minimum requirement of {required} years"
    
    return CriterionResult(
        criteria_type="time_in_business",
        passed=passed,
        required_value=required,
        actual_value=actual,
        message=message,
        label="Time in Business"
    )


def _evaluate_has_bankruptcy(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate bankruptcy history criterion."""
    primary_guarantor = application.primary_guarantor
    has_bankruptcy = primary_guarantor.has_bankruptcy if primary_guarantor else False
    
    # Expected value is typically False (no bankruptcy allowed)
    expected_no_bankruptcy = criterion.value in [False, "false", 0, "no"]
    
    if expected_no_bankruptcy:
        passed = not has_bankruptcy
        if passed:
            message = "No bankruptcy history"
        else:
            message = criterion.failure_message or "Bankruptcy history found - not eligible"
    else:
        passed = True
        message = "Bankruptcy history is acceptable"
    
    return CriterionResult(
        criteria_type="has_bankruptcy",
        passed=passed,
        required_value="No bankruptcy" if expected_no_bankruptcy else "Bankruptcy allowed",
        actual_value="Has bankruptcy" if has_bankruptcy else "No bankruptcy",
        message=message,
        label="Bankruptcy History"
    )


def _evaluate_years_since_bankruptcy(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate years since bankruptcy discharge criterion."""
    primary_guarantor = application.primary_guarantor
    
    if not primary_guarantor or not primary_guarantor.has_bankruptcy:
        return CriterionResult(
            criteria_type="years_since_bankruptcy",
            passed=True,
            required_value=criterion.value,
            actual_value="N/A",
            message="No bankruptcy history",
            label="Years Since Bankruptcy"
        )
    
    years = primary_guarantor.years_since_bankruptcy or 0
    required = _get_numeric_value(criterion.value)
    
    passed = _evaluate_comparison(years, criterion.operator, criterion.value)
    
    if passed:
        message = f"Bankruptcy discharged {years} years ago meets requirement of {required}+ years"
    else:
        message = criterion.failure_message or f"Bankruptcy discharged only {years} years ago, requires {required}+ years"
    
    return CriterionResult(
        criteria_type="years_since_bankruptcy",
        passed=passed,
        required_value=required,
        actual_value=years,
        message=message,
        label="Years Since Bankruptcy"
    )


def _evaluate_is_homeowner(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate homeownership requirement."""
    primary_guarantor = application.primary_guarantor
    is_homeowner = primary_guarantor.is_homeowner if primary_guarantor else False
    
    requires_homeowner = criterion.value in [True, "true", 1, "yes"]
    
    if requires_homeowner:
        passed = is_homeowner
        if passed:
            message = "Homeownership requirement met"
        else:
            message = criterion.failure_message or "Homeownership is required"
    else:
        passed = True
        message = "Homeownership not required"
    
    return CriterionResult(
        criteria_type="is_homeowner",
        passed=passed,
        required_value="Required" if requires_homeowner else "Not required",
        actual_value="Homeowner" if is_homeowner else "Non-homeowner",
        message=message,
        label="Homeownership"
    )


def _evaluate_is_us_citizen(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate US citizenship requirement."""
    primary_guarantor = application.primary_guarantor
    is_citizen = primary_guarantor.is_us_citizen if primary_guarantor else True
    
    requires_citizen = criterion.value in [True, "true", 1, "yes"]
    
    if requires_citizen:
        passed = is_citizen
        if passed:
            message = "US citizenship requirement met"
        else:
            message = criterion.failure_message or "US citizenship is required"
    else:
        passed = True
        message = "US citizenship not required"
    
    return CriterionResult(
        criteria_type="is_us_citizen",
        passed=passed,
        required_value="Required" if requires_citizen else "Not required",
        actual_value="US Citizen" if is_citizen else "Non-citizen",
        message=message,
        label="US Citizenship"
    )


def _evaluate_has_foreclosure(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate foreclosure history criterion."""
    primary_guarantor = application.primary_guarantor
    has_foreclosure = primary_guarantor.has_foreclosure if primary_guarantor else False
    
    allows_foreclosure = criterion.value in [True, "true", 1, "yes"]
    
    if not allows_foreclosure:
        passed = not has_foreclosure
        if passed:
            message = "No foreclosure history"
        else:
            message = criterion.failure_message or "Foreclosure history found - not eligible"
    else:
        passed = True
        message = "Foreclosure history is acceptable"
    
    return CriterionResult(
        criteria_type="has_foreclosure",
        passed=passed,
        required_value="No foreclosure" if not allows_foreclosure else "Foreclosure allowed",
        actual_value="Has foreclosure" if has_foreclosure else "No foreclosure",
        message=message,
        label="Foreclosure History"
    )


def _evaluate_has_judgments(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate judgments criterion."""
    primary_guarantor = application.primary_guarantor
    has_judgments = primary_guarantor.has_judgments if primary_guarantor else False
    
    allows_judgments = criterion.value in [True, "true", 1, "yes"]
    
    if not allows_judgments:
        passed = not has_judgments
        if passed:
            message = "No judgment history"
        else:
            message = criterion.failure_message or "Judgment history found - not eligible"
    else:
        passed = True
        message = "Judgment history is acceptable"
    
    return CriterionResult(
        criteria_type="has_judgments",
        passed=passed,
        required_value="No judgments" if not allows_judgments else "Judgments allowed",
        actual_value="Has judgments" if has_judgments else "No judgments",
        message=message,
        label="Judgment History"
    )


def _evaluate_has_tax_liens(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate tax liens criterion."""
    primary_guarantor = application.primary_guarantor
    has_tax_liens = primary_guarantor.has_tax_liens if primary_guarantor else False
    
    allows_tax_liens = criterion.value in [True, "true", 1, "yes"]
    
    if not allows_tax_liens:
        passed = not has_tax_liens
        if passed:
            message = "No tax liens"
        else:
            message = criterion.failure_message or "Tax liens found - not eligible"
    else:
        passed = True
        message = "Tax liens are acceptable"
    
    return CriterionResult(
        criteria_type="has_tax_liens",
        passed=passed,
        required_value="No tax liens" if not allows_tax_liens else "Tax liens allowed",
        actual_value="Has tax liens" if has_tax_liens else "No tax liens",
        message=message,
        label="Tax Liens"
    )


def _evaluate_equipment_age(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate equipment age criterion."""
    actual_age = application.equipment_age_years
    max_age = _get_numeric_value(criterion.value)
    
    if actual_age is None:
        return CriterionResult(
            criteria_type="equipment_age",
            passed=True,
            required_value=max_age,
            actual_value=None,
            message="Equipment age not specified",
            label="Equipment Age"
        )
    
    passed = _evaluate_comparison(actual_age, criterion.operator, criterion.value)
    
    if passed:
        message = f"Equipment age of {actual_age} years meets requirement"
    else:
        message = criterion.failure_message or f"Equipment age of {actual_age} years exceeds maximum of {max_age} years"
    
    return CriterionResult(
        criteria_type="equipment_age",
        passed=passed,
        required_value=max_age,
        actual_value=actual_age,
        message=message,
        label="Equipment Age"
    )


def _evaluate_revolving_utilization(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate revolving credit utilization criterion."""
    primary_guarantor = application.primary_guarantor
    
    if not primary_guarantor:
        return CriterionResult(
            criteria_type="revolving_utilization",
            passed=True,
            required_value=criterion.value,
            actual_value=None,
            message="No guarantor information",
            label="Revolving Utilization"
        )
    
    utilization = primary_guarantor.revolving_utilization
    max_utilization = _get_numeric_value(criterion.value)
    
    if utilization is None:
        return CriterionResult(
            criteria_type="revolving_utilization",
            passed=True,
            required_value=max_utilization,
            actual_value=None,
            message="Revolving credit information not provided",
            label="Revolving Utilization"
        )
    
    passed = _evaluate_comparison(utilization, criterion.operator, criterion.value)
    
    if passed:
        message = f"Revolving utilization of {utilization:.0f}% meets requirement"
    else:
        message = criterion.failure_message or f"Revolving utilization of {utilization:.0f}% exceeds maximum of {max_utilization}%"
    
    return CriterionResult(
        criteria_type="revolving_utilization",
        passed=passed,
        required_value=max_utilization,
        actual_value=utilization,
        message=message,
        label="Revolving Utilization"
    )


def _evaluate_comparable_credit(application: LoanApplication, criterion: ProgramCriterion) -> CriterionResult:
    """Evaluate comparable business credit criterion."""
    has_comparable = application.has_comparable_credit
    required_percentage = _get_numeric_value(criterion.value)
    
    if not required_percentage:
        # Simple yes/no check
        requires_comparable = criterion.value in [True, "true", 1, "yes"]
        if requires_comparable:
            passed = has_comparable
            message = "Has comparable business credit" if passed else "No comparable business credit found"
        else:
            passed = True
            message = "Comparable credit not required"
        
        return CriterionResult(
            criteria_type="comparable_credit",
            passed=passed,
            required_value="Required" if requires_comparable else "Not required",
            actual_value="Has comparable credit" if has_comparable else "No comparable credit",
            message=message,
            label="Comparable Business Credit"
        )
    
    # Percentage-based check
    if not has_comparable or not application.comparable_credit_amount:
        return CriterionResult(
            criteria_type="comparable_credit",
            passed=False,
            required_value=f"{required_percentage}% of loan amount",
            actual_value="None",
            message=criterion.failure_message or f"Comparable credit of {required_percentage}% of loan amount required",
            label="Comparable Business Credit"
        )
    
    comparable_ratio = float(application.comparable_credit_amount) / float(application.loan_amount) * 100
    passed = comparable_ratio >= required_percentage
    
    if passed:
        message = f"Comparable credit at {comparable_ratio:.0f}% meets {required_percentage}% requirement"
    else:
        message = criterion.failure_message or f"Comparable credit at {comparable_ratio:.0f}% below {required_percentage}% requirement"
    
    return CriterionResult(
        criteria_type="comparable_credit",
        passed=passed,
        required_value=required_percentage,
        actual_value=comparable_ratio,
        message=message,
        label="Comparable Business Credit"
    )


# Registry of criterion evaluators
CRITERIA_EVALUATORS = {
    "fico_score": _evaluate_fico_score,
    "paynet_score": _evaluate_paynet_score,
    "time_in_business": _evaluate_time_in_business,
    "has_bankruptcy": _evaluate_has_bankruptcy,
    "years_since_bankruptcy": _evaluate_years_since_bankruptcy,
    "is_homeowner": _evaluate_is_homeowner,
    "is_us_citizen": _evaluate_is_us_citizen,
    "has_foreclosure": _evaluate_has_foreclosure,
    "has_judgments": _evaluate_has_judgments,
    "has_tax_liens": _evaluate_has_tax_liens,
    "equipment_age": _evaluate_equipment_age,
    "revolving_utilization": _evaluate_revolving_utilization,
    "comparable_credit": _evaluate_comparable_credit,
}
