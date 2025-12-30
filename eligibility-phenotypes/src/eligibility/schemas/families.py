"""
Family-specific schemas for all 17 criterion families.

Each family has a dedicated schema class that captures the
domain-specific attributes needed for that criterion type.
"""

from dataclasses import dataclass, field
from typing import Optional, List
from .base import BaseCriterion, TemporalMixin, NumericMixin
from .enums import Comparator, TemporalRelation, TimeUnit, Gender


@dataclass
class AgeCriterion(BaseCriterion, NumericMixin):
    """Age-related eligibility criteria."""

    min_age: Optional[float] = None
    max_age: Optional[float] = None
    age_unit: str = "year"

    def to_dict(self) -> dict:
        return {
            "family": "AGE",
            "min_age": self.min_age,
            "max_age": self.max_age,
            "unit": self.age_unit,
        }

    def validate(self) -> List[str]:
        errors = []
        if self.min_age is not None and self.max_age is not None:
            if self.min_age > self.max_age:
                errors.append("min_age cannot be greater than max_age")
        return errors


@dataclass
class AllergyCriterion(BaseCriterion):
    """Allergy-related eligibility criteria."""

    allergen: Optional[str] = None
    allergen_class: Optional[str] = None
    reaction_type: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "family": "ALLERGY",
            "allergen": self.allergen,
            "allergen_class": self.allergen_class,
            "reaction_type": self.reaction_type,
        }

    def validate(self) -> List[str]:
        errors = []
        if not self.allergen and not self.allergen_class:
            errors.append("Either allergen or allergen_class must be specified")
        return errors


@dataclass
class BiomarkerCriterion(BaseCriterion, NumericMixin):
    """Biomarker-related eligibility criteria."""

    biomarker_name: Optional[str] = None
    biomarker_code: Optional[str] = None  # e.g., LOINC code
    status: Optional[str] = None  # positive, negative, elevated, etc.

    def to_dict(self) -> dict:
        return {
            "family": "BIOMARKER",
            "biomarker": self.biomarker_name,
            "code": self.biomarker_code,
            "value": self.value,
            "comparator": self.comparator,
            "status": self.status,
        }

    def validate(self) -> List[str]:
        errors = []
        if not self.biomarker_name:
            errors.append("biomarker_name is required")
        return errors


@dataclass
class DiagnosisCriterion(BaseCriterion, TemporalMixin):
    """Diagnosis-related eligibility criteria."""

    condition_name: Optional[str] = None
    condition_code: Optional[str] = None  # ICD-10, SNOMED, etc.
    coding_system: Optional[str] = None
    stage: Optional[str] = None
    status: Optional[str] = None  # confirmed, suspected, history of

    def to_dict(self) -> dict:
        return {
            "family": "DIAGNOSIS",
            "condition": self.condition_name,
            "code": self.condition_code,
            "coding_system": self.coding_system,
            "stage": self.stage,
            "status": self.status,
        }

    def validate(self) -> List[str]:
        errors = []
        if not self.condition_name and not self.condition_code:
            errors.append("Either condition_name or condition_code is required")
        return errors


@dataclass
class LabValueCriterion(BaseCriterion, NumericMixin):
    """Laboratory value eligibility criteria."""

    lab_test: Optional[str] = None
    loinc_code: Optional[str] = None
    specimen_type: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "family": "LAB_VALUE",
            "test": self.lab_test,
            "loinc": self.loinc_code,
            "value": self.value,
            "unit": self.unit,
            "comparator": self.comparator,
        }

    def validate(self) -> List[str]:
        errors = []
        if not self.lab_test:
            errors.append("lab_test is required")
        return errors


# TODO: Add remaining family schemas:
# - CapacityCriterion
# - ComorbilityCriterion
# - ConcomitantTherapyCriterion
# - DemographicsCriterion
# - DeviceCriterion
# - EnrollmentCriterion
# - GeneticCriterion
# - LifestyleCriterion
# - OrganFunctionCriterion
# - PregnancyCriterion
# - PriorTherapyCriterion
# - VitalSignCriterion
