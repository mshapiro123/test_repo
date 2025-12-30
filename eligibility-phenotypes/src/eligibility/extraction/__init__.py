"""
Extraction module for structured eligibility criteria data.

Provides:
- LLM-based extraction with validation
- Repair loops for fixing extraction errors
- Prompt templates for consistent extraction
"""

from .validator import CriterionValidator
from .repair import RepairLoop
from .prompts import PromptTemplates
