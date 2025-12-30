"""
Criterion validator for extracted eligibility data.

Validates extracted criterion data against schema requirements
and domain-specific rules.
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from ..schemas.base import BaseCriterion
from ..schemas.enums import CriterionFamily


@dataclass
class ValidationError:
    """A validation error found in extracted data."""

    field: str
    message: str
    severity: str  # "error" or "warning"
    suggestion: Optional[str] = None


@dataclass
class ValidationResult:
    """Result of validating extracted criterion data."""

    is_valid: bool
    errors: List[ValidationError]
    warnings: List[ValidationError]

    @property
    def all_issues(self) -> List[ValidationError]:
        """Get all errors and warnings."""
        return self.errors + self.warnings


class CriterionValidator:
    """
    Validator for extracted eligibility criteria.

    Performs both schema validation and semantic validation
    to ensure extracted data is complete and consistent.
    """

    # Required fields by family
    REQUIRED_FIELDS: Dict[str, List[str]] = {
        "AGE": ["min_age", "max_age"],  # At least one required
        "DIAGNOSIS": ["condition_name"],
        "LAB_VALUE": ["lab_test"],
        "BIOMARKER": ["biomarker_name"],
        "ALLERGY": ["allergen"],
    }

    def __init__(self, strict: bool = False):
        """
        Initialize validator.

        Args:
            strict: If True, treat warnings as errors
        """
        self.strict = strict

    def validate(
        self,
        data: Dict[str, Any],
        family: CriterionFamily
    ) -> ValidationResult:
        """
        Validate extracted criterion data.

        Args:
            data: Dictionary of extracted fields
            family: The criterion family for family-specific validation

        Returns:
            ValidationResult with errors and warnings
        """
        errors = []
        warnings = []

        # Check required fields
        errors.extend(self._check_required_fields(data, family))

        # Check numeric constraints
        errors.extend(self._check_numeric_constraints(data, family))

        # Check enum values
        warnings.extend(self._check_enum_values(data))

        # Check temporal consistency
        warnings.extend(self._check_temporal_consistency(data))

        is_valid = len(errors) == 0
        if self.strict:
            is_valid = is_valid and len(warnings) == 0

        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
        )

    def validate_batch(
        self,
        items: List[tuple]
    ) -> List[ValidationResult]:
        """Validate multiple extracted criteria."""
        return [self.validate(data, family) for data, family in items]

    def _check_required_fields(
        self,
        data: Dict[str, Any],
        family: CriterionFamily
    ) -> List[ValidationError]:
        """Check that required fields are present."""
        errors = []
        required = self.REQUIRED_FIELDS.get(family.name, [])

        for field in required:
            if field not in data or data[field] is None:
                errors.append(ValidationError(
                    field=field,
                    message=f"Required field '{field}' is missing",
                    severity="error",
                    suggestion=f"Extract {field} from the criterion text",
                ))

        return errors

    def _check_numeric_constraints(
        self,
        data: Dict[str, Any],
        family: CriterionFamily
    ) -> List[ValidationError]:
        """Check numeric field constraints."""
        errors = []

        # Age constraints
        if family == CriterionFamily.AGE:
            min_age = data.get("min_age")
            max_age = data.get("max_age")

            if min_age is not None and max_age is not None:
                if min_age > max_age:
                    errors.append(ValidationError(
                        field="min_age",
                        message="min_age cannot be greater than max_age",
                        severity="error",
                        suggestion="Swap min_age and max_age values",
                    ))

            if min_age is not None and min_age < 0:
                errors.append(ValidationError(
                    field="min_age",
                    message="Age cannot be negative",
                    severity="error",
                ))

        # Lab value constraints
        if family == CriterionFamily.LAB_VALUE:
            value = data.get("value")
            value_low = data.get("value_low")
            value_high = data.get("value_high")

            if value_low is not None and value_high is not None:
                if value_low > value_high:
                    errors.append(ValidationError(
                        field="value_low",
                        message="value_low cannot be greater than value_high",
                        severity="error",
                    ))

        return errors

    def _check_enum_values(self, data: Dict[str, Any]) -> List[ValidationError]:
        """Check that enum fields have valid values."""
        warnings = []

        valid_comparators = [">", "<", ">=", "<=", "=", "!=", "between"]
        if "comparator" in data and data["comparator"]:
            if data["comparator"] not in valid_comparators:
                warnings.append(ValidationError(
                    field="comparator",
                    message=f"Unknown comparator: {data['comparator']}",
                    severity="warning",
                    suggestion=f"Use one of: {valid_comparators}",
                ))

        return warnings

    def _check_temporal_consistency(
        self,
        data: Dict[str, Any]
    ) -> List[ValidationError]:
        """Check temporal field consistency."""
        warnings = []

        duration_value = data.get("duration_value")
        duration_unit = data.get("duration_unit")

        if duration_value is not None and duration_unit is None:
            warnings.append(ValidationError(
                field="duration_unit",
                message="Duration value specified without unit",
                severity="warning",
                suggestion="Add duration_unit (e.g., 'days', 'weeks', 'months')",
            ))

        return warnings
