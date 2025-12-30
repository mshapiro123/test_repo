"""
Schema definitions for eligibility criteria.

This module contains:
- Base criterion classes and mixins
- Family-specific schemas for all 17 criterion families
- Enumerations for controlled vocabularies
"""

from .base import BaseCriterion
from .enums import *
from .families import *
