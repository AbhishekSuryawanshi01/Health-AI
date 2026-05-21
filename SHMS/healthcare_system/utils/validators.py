"""
validators.py
-------------
Input validation helpers used by route handlers.

FIX: relaxed the symptom regex to match the actual column-name format
used in Training.csv — lowercase words joined by underscores (e.g.
"itching", "skin_rash", "nodal_skin_eruptions"). The previous pattern
required an uppercase first character and rejected short names.
"""

from __future__ import annotations

import re
from typing import Any


class ValidationError(ValueError):
    """Raised when user-supplied data fails validation."""


# Matches symptom strings that come from Training.csv column names:
# all-lowercase letters, digits, underscores, spaces — 1 to 80 chars.
_SYMPTOM_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_ ]{0,79}$")
MAX_SYMPTOMS = 17


def validate_symptoms(raw: Any) -> list[str]:
    """
    Accept a list (or comma-separated string) of symptom names.

    Returns a deduplicated list of cleaned symptom strings, or raises
    ValidationError with a user-facing message.
    """
    if isinstance(raw, str):
        items = [s.strip() for s in raw.split(",") if s.strip()]
    elif isinstance(raw, list):
        items = [str(s).strip() for s in raw if str(s).strip()]
    else:
        raise ValidationError("Symptoms must be a list or comma-separated string.")

    if not items:
        raise ValidationError("Please select at least one symptom.")

    if len(items) > MAX_SYMPTOMS:
        raise ValidationError(
            f"Too many symptoms ({len(items)}). Maximum allowed is {MAX_SYMPTOMS}."
        )

    cleaned: list[str] = []
    for item in items:
        normalised = item.lower().replace(" ", "_")
        if not _SYMPTOM_PATTERN.match(item):
            raise ValidationError(
                f"Invalid symptom name: '{item}'. "
                "Only letters, numbers, spaces, and underscores are allowed."
            )
        cleaned.append(normalised)

    # Deduplicate while preserving order
    return list(dict.fromkeys(cleaned))
