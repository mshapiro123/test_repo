"""
Classification module for eligibility criteria.

Provides PMI-IDF based classification of eligibility criteria
into semantic families using the domain registry.
"""

from .pmi_idf import PMIIDFClassifier
from .registry import DomainRegistry
