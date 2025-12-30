"""
Domain registry loader for eligibility criteria classification.

The domain registry contains:
- PMI scores for token-family associations
- IDF scores for token weighting
- Domain-specific vocabularies and patterns
"""

from typing import Dict, Any, Optional
from pathlib import Path
import yaml


class DomainRegistry:
    """
    Loader and accessor for the domain registry.

    The registry stores pre-computed statistics and vocabularies
    used by the PMI-IDF classifier.
    """

    DEFAULT_REGISTRY_PATH = Path(__file__).parent.parent / "data" / "domain_registry.yaml"

    def __init__(self, path: Optional[Path] = None):
        """
        Initialize the registry.

        Args:
            path: Path to registry YAML file. Uses default if not specified.
        """
        self.path = path or self.DEFAULT_REGISTRY_PATH
        self._data: Dict[str, Any] = {}
        self._loaded = False

    def load(self) -> None:
        """Load registry from YAML file."""
        if self.path.exists():
            with open(self.path, 'r') as f:
                self._data = yaml.safe_load(f) or {}
        else:
            self._data = self._get_default_registry()
        self._loaded = True

    @property
    def pmi_scores(self) -> Dict[str, Dict[str, float]]:
        """Get PMI scores mapping tokens to family scores."""
        if not self._loaded:
            self.load()
        return self._data.get("pmi_scores", {})

    @property
    def idf_scores(self) -> Dict[str, float]:
        """Get IDF scores for tokens."""
        if not self._loaded:
            self.load()
        return self._data.get("idf_scores", {})

    @property
    def vocabularies(self) -> Dict[str, list]:
        """Get domain-specific vocabularies."""
        if not self._loaded:
            self.load()
        return self._data.get("vocabularies", {})

    def _get_default_registry(self) -> Dict[str, Any]:
        """Return default empty registry structure."""
        return {
            "version": "1.0",
            "pmi_scores": {},
            "idf_scores": {},
            "vocabularies": {
                "lab_tests": [],
                "medications": [],
                "conditions": [],
                "biomarkers": [],
            },
        }

    def save(self, path: Optional[Path] = None) -> None:
        """Save registry to YAML file."""
        save_path = path or self.path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        with open(save_path, 'w') as f:
            yaml.dump(self._data, f, default_flow_style=False)
