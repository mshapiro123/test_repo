"""
Repair loop for fixing extraction errors.

Implements an iterative repair process that uses validation
feedback to prompt the LLM to fix extraction errors.
"""

from typing import Dict, Any, Optional, Callable, List
from dataclasses import dataclass
from .validator import CriterionValidator, ValidationResult
from ..schemas.enums import CriterionFamily


@dataclass
class RepairResult:
    """Result of a repair attempt."""

    success: bool
    data: Dict[str, Any]
    iterations: int
    final_validation: ValidationResult
    repair_history: List[Dict[str, Any]]


class RepairLoop:
    """
    Iterative repair loop for fixing extraction errors.

    Uses validation feedback to guide LLM-based repair of
    extracted criterion data until validation passes or
    max iterations reached.
    """

    def __init__(
        self,
        validator: Optional[CriterionValidator] = None,
        max_iterations: int = 3,
        llm_repair_fn: Optional[Callable] = None,
    ):
        """
        Initialize repair loop.

        Args:
            validator: Validator instance (creates default if None)
            max_iterations: Maximum repair attempts
            llm_repair_fn: Function to call LLM for repairs
        """
        self.validator = validator or CriterionValidator()
        self.max_iterations = max_iterations
        self.llm_repair_fn = llm_repair_fn

    def repair(
        self,
        data: Dict[str, Any],
        family: CriterionFamily,
        original_text: str,
    ) -> RepairResult:
        """
        Attempt to repair extracted data until valid.

        Args:
            data: Initially extracted data
            family: Criterion family
            original_text: Original criterion text for context

        Returns:
            RepairResult with final data and repair history
        """
        current_data = data.copy()
        history = []

        for iteration in range(self.max_iterations):
            validation = self.validator.validate(current_data, family)

            history.append({
                "iteration": iteration,
                "data": current_data.copy(),
                "validation": validation,
            })

            if validation.is_valid:
                return RepairResult(
                    success=True,
                    data=current_data,
                    iterations=iteration + 1,
                    final_validation=validation,
                    repair_history=history,
                )

            # Attempt repair
            if self.llm_repair_fn is None:
                # Rule-based repair fallback
                current_data = self._rule_based_repair(
                    current_data, validation, family
                )
            else:
                current_data = self.llm_repair_fn(
                    current_data,
                    validation,
                    original_text,
                    family,
                )

        # Final validation after all iterations
        final_validation = self.validator.validate(current_data, family)
        history.append({
            "iteration": self.max_iterations,
            "data": current_data.copy(),
            "validation": final_validation,
        })

        return RepairResult(
            success=final_validation.is_valid,
            data=current_data,
            iterations=self.max_iterations,
            final_validation=final_validation,
            repair_history=history,
        )

    def _rule_based_repair(
        self,
        data: Dict[str, Any],
        validation: ValidationResult,
        family: CriterionFamily,
    ) -> Dict[str, Any]:
        """Apply rule-based repairs for common errors."""
        repaired = data.copy()

        for error in validation.errors:
            # Swap min/max if inverted
            if "cannot be greater than" in error.message:
                if "min_age" in error.field:
                    repaired["min_age"], repaired["max_age"] = (
                        repaired.get("max_age"),
                        repaired.get("min_age"),
                    )
                elif "value_low" in error.field:
                    repaired["value_low"], repaired["value_high"] = (
                        repaired.get("value_high"),
                        repaired.get("value_low"),
                    )

        return repaired
