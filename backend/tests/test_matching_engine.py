"""
Unit tests for the matching engine.

Tests cover:
- Individual criterion evaluators
- Full application matching flow
- Fit score calculation
- Edge cases and boundary conditions
"""
import pytest
from unittest.mock import MagicMock, patch
from decimal import Decimal

# We'll test the evaluator functions directly
from app.services.matching_engine import (
    _evaluate_fico_score,
    _evaluate_paynet_score,
    _evaluate_time_in_business,
    _evaluate_has_bankruptcy,
    _evaluate_is_homeowner,
    _evaluate_is_us_citizen,
    _evaluate_equipment_age,
    _evaluate_comparison,
    MatchingEngine,
    CriterionResult,
)
from app.models import (
    LoanApplication, ApplicationGuarantor, LenderProgram, 
    ProgramCriterion, Lender
)


class TestComparisonEvaluator:
    """Test the generic comparison evaluator."""
    
    def test_greater_than_equal_pass(self):
        assert _evaluate_comparison(750, ">=", 700) is True
    
    def test_greater_than_equal_fail(self):
        assert _evaluate_comparison(650, ">=", 700) is False
    
    def test_greater_than_equal_boundary(self):
        assert _evaluate_comparison(700, ">=", 700) is True
    
    def test_less_than_equal(self):
        assert _evaluate_comparison(5, "<=", 10) is True
        assert _evaluate_comparison(15, "<=", 10) is False
    
    def test_between(self):
        assert _evaluate_comparison(50, "between", {"min": 25, "max": 75}) is True
        assert _evaluate_comparison(100, "between", {"min": 25, "max": 75}) is False
    
    def test_none_values(self):
        assert _evaluate_comparison(None, ">=", 700) is False
        assert _evaluate_comparison(750, ">=", None) is False


class TestFicoScoreEvaluator:
    """Test FICO score criterion evaluator."""
    
    def create_application(self, fico_score):
        """Create a mock application with guarantor."""
        app = MagicMock(spec=LoanApplication)
        guarantor = MagicMock(spec=ApplicationGuarantor)
        guarantor.fico_score = fico_score
        app.primary_guarantor = guarantor
        return app
    
    def create_criterion(self, min_score):
        """Create a FICO score criterion."""
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "fico_score"
        criterion.operator = ">="
        criterion.value = min_score
        criterion.failure_message = None
        return criterion
    
    def test_pass_above_minimum(self):
        app = self.create_application(750)
        criterion = self.create_criterion(700)
        
        result = _evaluate_fico_score(app, criterion)
        
        assert result.passed is True
        assert result.actual_value == 750
        assert "meets minimum" in result.message.lower()
    
    def test_fail_below_minimum(self):
        app = self.create_application(650)
        criterion = self.create_criterion(700)
        
        result = _evaluate_fico_score(app, criterion)
        
        assert result.passed is False
        assert result.actual_value == 650
        assert "does not meet" in result.message.lower()
    
    def test_no_fico_provided(self):
        app = self.create_application(None)
        criterion = self.create_criterion(700)
        
        result = _evaluate_fico_score(app, criterion)
        
        assert result.passed is False
        assert "no fico" in result.message.lower()
    
    def test_no_guarantor(self):
        app = MagicMock(spec=LoanApplication)
        app.primary_guarantor = None
        criterion = self.create_criterion(700)
        
        result = _evaluate_fico_score(app, criterion)
        
        assert result.passed is False


class TestPayNetScoreEvaluator:
    """Test PayNet score criterion evaluator."""
    
    def test_pass_with_paynet(self):
        app = MagicMock(spec=LoanApplication)
        app.paynet_score = 700
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "paynet_score"
        criterion.operator = ">="
        criterion.value = 660
        criterion.failure_message = None
        
        result = _evaluate_paynet_score(app, criterion)
        
        assert result.passed is True
        assert result.actual_value == 700
    
    def test_fail_no_paynet(self):
        app = MagicMock(spec=LoanApplication)
        app.paynet_score = None
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "paynet_score"
        criterion.operator = ">="
        criterion.value = 660
        criterion.failure_message = None
        
        result = _evaluate_paynet_score(app, criterion)
        
        assert result.passed is False


class TestTimeInBusinessEvaluator:
    """Test time in business criterion evaluator."""
    
    def test_pass_above_minimum(self):
        app = MagicMock(spec=LoanApplication)
        app.years_in_business = 5
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "time_in_business"
        criterion.operator = ">="
        criterion.value = 3
        criterion.failure_message = None
        
        result = _evaluate_time_in_business(app, criterion)
        
        assert result.passed is True
        assert result.actual_value == 5
    
    def test_fail_below_minimum(self):
        app = MagicMock(spec=LoanApplication)
        app.years_in_business = 1
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "time_in_business"
        criterion.operator = ">="
        criterion.value = 3
        criterion.failure_message = None
        
        result = _evaluate_time_in_business(app, criterion)
        
        assert result.passed is False


class TestBankruptcyEvaluator:
    """Test bankruptcy criterion evaluator."""
    
    def test_no_bankruptcy_when_required(self):
        app = MagicMock(spec=LoanApplication)
        guarantor = MagicMock(spec=ApplicationGuarantor)
        guarantor.has_bankruptcy = False
        app.primary_guarantor = guarantor
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "has_bankruptcy"
        criterion.value = False  # No bankruptcy allowed
        criterion.failure_message = None
        
        result = _evaluate_has_bankruptcy(app, criterion)
        
        assert result.passed is True
    
    def test_has_bankruptcy_when_not_allowed(self):
        app = MagicMock(spec=LoanApplication)
        guarantor = MagicMock(spec=ApplicationGuarantor)
        guarantor.has_bankruptcy = True
        app.primary_guarantor = guarantor
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "has_bankruptcy"
        criterion.value = False  # No bankruptcy allowed
        criterion.failure_message = "No bankruptcy allowed"
        
        result = _evaluate_has_bankruptcy(app, criterion)
        
        assert result.passed is False


class TestHomeownerEvaluator:
    """Test homeowner criterion evaluator."""
    
    def test_homeowner_required_and_is_homeowner(self):
        app = MagicMock(spec=LoanApplication)
        guarantor = MagicMock(spec=ApplicationGuarantor)
        guarantor.is_homeowner = True
        app.primary_guarantor = guarantor
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "is_homeowner"
        criterion.value = True
        criterion.failure_message = None
        
        result = _evaluate_is_homeowner(app, criterion)
        
        assert result.passed is True
    
    def test_homeowner_required_but_not_homeowner(self):
        app = MagicMock(spec=LoanApplication)
        guarantor = MagicMock(spec=ApplicationGuarantor)
        guarantor.is_homeowner = False
        app.primary_guarantor = guarantor
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "is_homeowner"
        criterion.value = True
        criterion.failure_message = None
        
        result = _evaluate_is_homeowner(app, criterion)
        
        assert result.passed is False


class TestEquipmentAgeEvaluator:
    """Test equipment age criterion evaluator."""
    
    def test_equipment_within_limit(self):
        app = MagicMock(spec=LoanApplication)
        app.equipment_age_years = 3
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "equipment_age"
        criterion.operator = "<="
        criterion.value = 5
        criterion.failure_message = None
        
        result = _evaluate_equipment_age(app, criterion)
        
        assert result.passed is True
    
    def test_equipment_over_limit(self):
        app = MagicMock(spec=LoanApplication)
        app.equipment_age_years = 10
        
        criterion = MagicMock(spec=ProgramCriterion)
        criterion.criteria_type = "equipment_age"
        criterion.operator = "<="
        criterion.value = 5
        criterion.failure_message = None
        
        result = _evaluate_equipment_age(app, criterion)
        
        assert result.passed is False


class TestCriterionResult:
    """Test the CriterionResult class."""
    
    def test_creation(self):
        result = CriterionResult(
            criteria_type="fico_score",
            passed=True,
            required_value=700,
            actual_value=750,
            message="FICO score meets minimum"
        )
        
        assert result.criteria_type == "fico_score"
        assert result.passed is True
        assert result.required_value == 700
        assert result.actual_value == 750
        assert result.label == "Fico Score"  # Auto-generated from type
    
    def test_custom_label(self):
        result = CriterionResult(
            criteria_type="fico_score",
            passed=True,
            required_value=700,
            actual_value=750,
            message="Test",
            label="Custom Label"
        )
        
        assert result.label == "Custom Label"


# Integration test placeholder - requires database setup
class TestMatchingEngineIntegration:
    """
    Integration tests for the full matching engine.
    
    These tests require a database connection and would normally
    be run with a test database.
    """
    
    @pytest.mark.skip(reason="Requires database setup")
    def test_full_application_matching(self):
        """Test matching a complete application against all lenders."""
        pass
    
    @pytest.mark.skip(reason="Requires database setup")
    def test_fit_score_calculation(self):
        """Test that fit scores are calculated correctly."""
        pass
