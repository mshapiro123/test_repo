"""
Enumerations for controlled vocabularies used in eligibility criteria.

These enums provide standardized values for common criterion attributes.
"""

from enum import Enum, auto


class CriterionFamily(Enum):
    """The 17 semantic families for eligibility criteria classification."""

    AGE = auto()
    ALLERGY = auto()
    BIOMARKER = auto()
    CAPACITY = auto()
    COMORBIDITY = auto()
    CONCOMITANT_THERAPY = auto()
    DEMOGRAPHICS = auto()
    DEVICE = auto()
    DIAGNOSIS = auto()
    ENROLLMENT = auto()
    GENETIC = auto()
    LAB_VALUE = auto()
    LIFESTYLE = auto()
    ORGAN_FUNCTION = auto()
    PREGNANCY = auto()
    PRIOR_THERAPY = auto()
    VITAL_SIGN = auto()


class Comparator(Enum):
    """Numeric comparison operators."""

    GT = ">"
    LT = "<"
    GTE = ">="
    LTE = "<="
    EQ = "="
    NEQ = "!="
    BETWEEN = "between"


class TemporalRelation(Enum):
    """Temporal relationship types."""

    BEFORE = "before"
    AFTER = "after"
    DURING = "during"
    WITHIN = "within"
    CURRENT = "current"
    PRIOR = "prior"


class TimeUnit(Enum):
    """Standard time units."""

    HOUR = "hour"
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    YEAR = "year"


class Gender(Enum):
    """Gender categories for demographic criteria."""

    MALE = "male"
    FEMALE = "female"
    ALL = "all"
