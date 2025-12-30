"""
LLM prompt templates for eligibility criteria extraction.

Provides structured prompts for consistent extraction across
different criterion families.
"""

from typing import Dict, Optional
from string import Template
from ..schemas.enums import CriterionFamily


class PromptTemplates:
    """
    Manager for LLM prompt templates.

    Provides family-specific extraction prompts and
    repair prompts for the extraction pipeline.
    """

    SYSTEM_PROMPT = """You are an expert at extracting structured data from clinical trial eligibility criteria.
Your task is to extract specific fields from criterion text and return them in JSON format.
Be precise and extract only what is explicitly stated in the text.
If a field is not mentioned, set it to null."""

    EXTRACTION_TEMPLATE = Template("""Extract structured data from this eligibility criterion.

Criterion Family: ${family}
Criterion Text: "${text}"

Extract the following fields:
${field_descriptions}

Return a JSON object with the extracted fields. Use null for fields not found in the text.
""")

    REPAIR_TEMPLATE = Template("""The following extraction has validation errors. Please fix them.

Original Text: "${text}"
Current Extraction: ${current_data}

Validation Errors:
${errors}

Please provide a corrected JSON extraction that fixes these errors.
Only fix the errors mentioned - do not change fields that were correct.
""")

    # Field descriptions by family
    FAMILY_FIELDS: Dict[str, str] = {
        "AGE": """- min_age: Minimum age (number)
- max_age: Maximum age (number)
- age_unit: Unit for age (default: "year")""",

        "DIAGNOSIS": """- condition_name: Name of the condition/disease
- condition_code: ICD-10 or SNOMED code if mentioned
- coding_system: The coding system used (ICD-10, SNOMED, etc.)
- stage: Disease stage if mentioned
- status: confirmed, suspected, history of, etc.""",

        "LAB_VALUE": """- lab_test: Name of the laboratory test
- loinc_code: LOINC code if mentioned
- value: Numeric threshold value
- unit: Unit of measurement
- comparator: >, <, >=, <=, =, between
- value_low: Lower bound (for ranges)
- value_high: Upper bound (for ranges)""",

        "BIOMARKER": """- biomarker_name: Name of the biomarker
- biomarker_code: Code/identifier if mentioned
- value: Numeric value if applicable
- comparator: Comparison operator
- status: positive, negative, elevated, etc.""",

        "ALLERGY": """- allergen: Specific allergen
- allergen_class: Class of allergens (e.g., penicillins)
- reaction_type: Type of allergic reaction""",

        # Add more families as needed
    }

    def __init__(self):
        """Initialize prompt templates."""
        pass

    def get_system_prompt(self) -> str:
        """Get the system prompt for extraction."""
        return self.SYSTEM_PROMPT

    def get_extraction_prompt(
        self,
        text: str,
        family: CriterionFamily
    ) -> str:
        """
        Generate extraction prompt for a criterion.

        Args:
            text: The criterion text
            family: The criterion family

        Returns:
            Formatted extraction prompt
        """
        field_descriptions = self.FAMILY_FIELDS.get(
            family.name,
            "Extract all relevant fields."
        )

        return self.EXTRACTION_TEMPLATE.substitute(
            family=family.name,
            text=text,
            field_descriptions=field_descriptions,
        )

    def get_repair_prompt(
        self,
        text: str,
        current_data: Dict,
        errors: list,
    ) -> str:
        """
        Generate repair prompt for fixing extraction errors.

        Args:
            text: Original criterion text
            current_data: Current extracted data
            errors: List of validation errors

        Returns:
            Formatted repair prompt
        """
        error_text = "\n".join(
            f"- {e.field}: {e.message}" +
            (f" (suggestion: {e.suggestion})" if e.suggestion else "")
            for e in errors
        )

        return self.REPAIR_TEMPLATE.substitute(
            text=text,
            current_data=str(current_data),
            errors=error_text,
        )
