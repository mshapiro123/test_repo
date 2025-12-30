# Eligibility Phenotypes

A Python toolkit for extracting, classifying, and structuring eligibility criteria from clinical trials.

## Overview

This package provides tools for processing clinical trial eligibility criteria from ClinicalTrials.gov and similar sources. It enables:

- **Atomization**: Breaking down compound eligibility criteria into atomic conditions
- **Classification**: Categorizing criteria into 17 semantic families using PMI-IDF
- **Extraction**: Structured data extraction from free-text criteria using LLM

## Installation

```bash
# Basic installation
pip install -e .

# With development dependencies
pip install -e ".[dev]"

# With notebook support
pip install -e ".[notebooks]"

# Full installation
pip install -e ".[all]"
```

## Project Structure

```
eligibility-phenotypes/
├── src/eligibility/
│   ├── schemas/          # Data models and enums
│   ├── classification/   # PMI-IDF classifier
│   ├── atomization/      # Criterion atomizer
│   ├── extraction/       # LLM-based extraction
│   └── data/             # Domain registry
├── notebooks/            # Development notebooks
├── tests/                # Unit tests
└── pyproject.toml        # Project configuration
```

## Quick Start

### Atomization

```python
from eligibility.atomization import CriterionAtomizer

atomizer = CriterionAtomizer()
atoms = atomizer.atomize(
    "Age >= 18 years and no history of diabetes",
    criterion_id="C001"
)
for atom in atoms:
    print(f"{atom.atom_id}: {atom.text}")
```

### Classification

```python
from eligibility.classification import PMIIDFClassifier

classifier = PMIIDFClassifier()
result = classifier.classify("Hemoglobin >= 10 g/dL")
print(f"Family: {result.family.name}, Confidence: {result.confidence:.2f}")
```

### Extraction

```python
from eligibility.extraction import PromptTemplates, CriterionValidator
from eligibility.schemas.enums import CriterionFamily

prompts = PromptTemplates()
prompt = prompts.get_extraction_prompt("Age >= 18 years", CriterionFamily.AGE)
# Use with your preferred LLM...
```

## Criterion Families

The classifier supports 17 semantic families:

| Family | Description |
|--------|-------------|
| AGE | Age requirements |
| ALLERGY | Allergy history |
| BIOMARKER | Biomarker status |
| CAPACITY | Decision-making capacity |
| COMORBIDITY | Comorbid conditions |
| CONCOMITANT_THERAPY | Current medications |
| DEMOGRAPHICS | Demographic characteristics |
| DEVICE | Medical devices |
| DIAGNOSIS | Primary diagnosis |
| ENROLLMENT | Study enrollment criteria |
| GENETIC | Genetic characteristics |
| LAB_VALUE | Laboratory values |
| LIFESTYLE | Lifestyle factors |
| ORGAN_FUNCTION | Organ function status |
| PREGNANCY | Pregnancy status |
| PRIOR_THERAPY | Treatment history |
| VITAL_SIGN | Vital sign measurements |

## Development

```bash
# Run tests
pytest

# Format code
black src tests
ruff check src tests --fix

# Type checking
mypy src
```

## License

MIT License
