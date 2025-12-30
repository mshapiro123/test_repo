"""
Base criterion schema and mixins.

Provides the foundational data structures for representing
eligibility criteria in a structured format.
"""

from dataclasses import dataclass, field
from typing import Optional, List, Any
from abc import ABC, abstractmethod


@dataclass
class BaseCriterion(ABC):
    """
    Abstract base class for all eligibility criteria.

    Attributes:
        criterion_id: Unique identifier for this criterion
        original_text: The original free-text criterion
        inclusion: Whether this is an inclusion (True) or exclusion (False) criterion
        confidence: Model confidence score for the extraction
    """
    criterion_id: str
    original_text: str
    inclusion: bool = True
    confidence: float = 1.0

    @abstractmethod
    def to_dict(self) -> dict:
        """Convert criterion to dictionary representation."""
        pass

    @abstractmethod
    def validate(self) -> List[str]:
        """Validate criterion and return list of validation errors."""
        pass


class TemporalMixin:
    """Mixin for criteria with temporal constraints."""

    duration_value: Optional[float] = None
    duration_unit: Optional[str] = None
    temporal_relation: Optional[str] = None  # before, after, during, within


class NumericMixin:
    """Mixin for criteria with numeric comparisons."""

    value: Optional[float] = None
    unit: Optional[str] = None
    comparator: Optional[str] = None  # >, <, >=, <=, =, !=
    value_low: Optional[float] = None
    value_high: Optional[float] = None
