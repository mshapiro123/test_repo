"""
PMI-IDF Classifier (V4.2) for eligibility criteria classification.

Uses Pointwise Mutual Information with Inverse Document Frequency
weighting to classify criteria into semantic families.
"""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import math
from ..schemas.enums import CriterionFamily


@dataclass
class ClassificationResult:
    """Result of classifying a criterion."""

    family: CriterionFamily
    confidence: float
    scores: Dict[str, float]  # scores for all families
    features: List[str]  # features that contributed to classification


class PMIIDFClassifier:
    """
    PMI-IDF based classifier for eligibility criteria.

    This classifier uses pre-computed PMI scores from a domain registry
    combined with IDF weighting to classify free-text criteria into
    one of 17 semantic families.

    Version: 4.2
    """

    def __init__(self, registry_path: Optional[str] = None):
        """
        Initialize the classifier.

        Args:
            registry_path: Path to domain registry YAML file.
                          If None, uses default registry location.
        """
        self.registry_path = registry_path
        self.pmi_scores: Dict[str, Dict[str, float]] = {}
        self.idf_scores: Dict[str, float] = {}
        self._loaded = False

    def load(self) -> None:
        """Load PMI and IDF scores from registry."""
        # TODO: Implement registry loading
        self._loaded = True

    def classify(self, text: str) -> ClassificationResult:
        """
        Classify a criterion text into a semantic family.

        Args:
            text: The criterion text to classify

        Returns:
            ClassificationResult with predicted family and confidence
        """
        if not self._loaded:
            self.load()

        tokens = self._tokenize(text)
        scores = self._compute_family_scores(tokens)

        best_family = max(scores, key=scores.get)
        confidence = self._compute_confidence(scores, best_family)

        return ClassificationResult(
            family=CriterionFamily[best_family],
            confidence=confidence,
            scores=scores,
            features=tokens,
        )

    def classify_batch(self, texts: List[str]) -> List[ClassificationResult]:
        """Classify multiple criteria texts."""
        return [self.classify(text) for text in texts]

    def _tokenize(self, text: str) -> List[str]:
        """Tokenize and normalize criterion text."""
        # Basic tokenization - can be enhanced with domain-specific rules
        text = text.lower()
        tokens = text.split()
        return tokens

    def _compute_family_scores(self, tokens: List[str]) -> Dict[str, float]:
        """Compute PMI-IDF scores for each family."""
        scores = {family.name: 0.0 for family in CriterionFamily}

        for token in tokens:
            idf = self.idf_scores.get(token, 1.0)
            for family in CriterionFamily:
                pmi = self.pmi_scores.get(token, {}).get(family.name, 0.0)
                scores[family.name] += pmi * idf

        return scores

    def _compute_confidence(self, scores: Dict[str, float], best: str) -> float:
        """Compute confidence score using softmax normalization."""
        if not scores:
            return 0.0

        max_score = scores[best]
        exp_scores = {k: math.exp(v - max_score) for k, v in scores.items()}
        total = sum(exp_scores.values())

        return exp_scores[best] / total if total > 0 else 0.0
