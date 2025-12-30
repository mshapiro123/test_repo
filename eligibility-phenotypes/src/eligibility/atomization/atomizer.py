"""
Criterion Atomizer (V3.10.1) for breaking down compound criteria.

Transforms complex eligibility criteria containing multiple conditions
into a list of atomic criteria, each representing a single condition.
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass
import re


@dataclass
class AtomizedCriterion:
    """An atomic criterion extracted from a compound criterion."""

    text: str
    parent_id: str
    atom_index: int
    conjunction: Optional[str] = None  # AND, OR, or None for first atom
    negated: bool = False

    @property
    def atom_id(self) -> str:
        """Generate unique ID for this atom."""
        return f"{self.parent_id}_atom{self.atom_index}"


class CriterionAtomizer:
    """
    Atomizer for compound eligibility criteria.

    Uses rule-based and ML-assisted methods to split compound
    criteria into atomic components while preserving logical
    relationships.

    Version: 3.10.1
    """

    # Patterns for identifying conjunctions and list structures
    CONJUNCTION_PATTERNS = [
        r'\band\b',
        r'\bor\b',
        r'\band/or\b',
        r';',
        r',\s*(?:and|or)',
    ]

    LIST_PATTERNS = [
        r'^\s*[-•]\s*',  # Bullet points
        r'^\s*\d+[.)]\s*',  # Numbered lists
        r'^\s*[a-z][.)]\s*',  # Lettered lists
    ]

    NEGATION_PATTERNS = [
        r'^no\s+',
        r'^not\s+',
        r'^without\s+',
        r'^absence\s+of\s+',
        r'^lack\s+of\s+',
    ]

    def __init__(self, use_ml: bool = False):
        """
        Initialize the atomizer.

        Args:
            use_ml: Whether to use ML-assisted atomization for complex cases
        """
        self.use_ml = use_ml

    def atomize(self, text: str, criterion_id: str) -> List[AtomizedCriterion]:
        """
        Atomize a criterion text into atomic components.

        Args:
            text: The compound criterion text
            criterion_id: ID of the parent criterion

        Returns:
            List of AtomizedCriterion objects
        """
        # Check for list structure first
        if self._is_list_structure(text):
            return self._atomize_list(text, criterion_id)

        # Check for conjunction-based compounds
        if self._has_conjunctions(text):
            return self._atomize_conjunctions(text, criterion_id)

        # Single atomic criterion
        return [AtomizedCriterion(
            text=text.strip(),
            parent_id=criterion_id,
            atom_index=0,
            negated=self._is_negated(text),
        )]

    def atomize_batch(
        self,
        criteria: List[Tuple[str, str]]
    ) -> List[List[AtomizedCriterion]]:
        """
        Atomize multiple criteria.

        Args:
            criteria: List of (text, criterion_id) tuples

        Returns:
            List of atomized criterion lists
        """
        return [self.atomize(text, cid) for text, cid in criteria]

    def _is_list_structure(self, text: str) -> bool:
        """Check if text contains list formatting."""
        lines = text.split('\n')
        if len(lines) < 2:
            return False

        list_count = sum(
            1 for line in lines
            if any(re.match(p, line) for p in self.LIST_PATTERNS)
        )
        return list_count >= 2

    def _has_conjunctions(self, text: str) -> bool:
        """Check if text contains splitting conjunctions."""
        return any(
            re.search(p, text, re.IGNORECASE)
            for p in self.CONJUNCTION_PATTERNS
        )

    def _is_negated(self, text: str) -> bool:
        """Check if criterion text is negated."""
        return any(
            re.match(p, text.strip(), re.IGNORECASE)
            for p in self.NEGATION_PATTERNS
        )

    def _atomize_list(
        self,
        text: str,
        criterion_id: str
    ) -> List[AtomizedCriterion]:
        """Atomize list-structured criteria."""
        atoms = []
        lines = text.split('\n')

        preamble = []
        items = []

        for line in lines:
            is_list_item = any(
                re.match(p, line) for p in self.LIST_PATTERNS
            )
            if is_list_item:
                # Clean list marker
                clean_line = re.sub(r'^\s*[-•\d]+[.)]\s*', '', line)
                clean_line = re.sub(r'^\s*[a-z][.)]\s*', '', clean_line)
                items.append(clean_line.strip())
            elif not items:  # Still in preamble
                preamble.append(line)

        preamble_text = ' '.join(preamble).strip()

        for i, item in enumerate(items):
            full_text = f"{preamble_text} {item}".strip() if preamble_text else item
            atoms.append(AtomizedCriterion(
                text=full_text,
                parent_id=criterion_id,
                atom_index=i,
                conjunction="AND" if i > 0 else None,
                negated=self._is_negated(full_text),
            ))

        return atoms if atoms else [AtomizedCriterion(
            text=text.strip(),
            parent_id=criterion_id,
            atom_index=0,
        )]

    def _atomize_conjunctions(
        self,
        text: str,
        criterion_id: str
    ) -> List[AtomizedCriterion]:
        """Atomize conjunction-based compound criteria."""
        # Simple split on 'and'/'or' - can be enhanced with better parsing
        parts = re.split(r'\s+(?:and|or)\s+', text, flags=re.IGNORECASE)

        atoms = []
        for i, part in enumerate(parts):
            part = part.strip()
            if part:
                # Determine conjunction type from original text
                conj = None
                if i > 0:
                    # Look back in original text to find conjunction
                    conj = "AND"  # Default, could be enhanced

                atoms.append(AtomizedCriterion(
                    text=part,
                    parent_id=criterion_id,
                    atom_index=i,
                    conjunction=conj,
                    negated=self._is_negated(part),
                ))

        return atoms
