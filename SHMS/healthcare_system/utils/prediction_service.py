"""
prediction_service.py
---------------------
Loads the trained SVC model and all auxiliary datasets, then exposes a
single public function – `predict(symptoms)` – that returns a fully
enriched HealthReport dataclass.

FIX: get_all_symptoms() now falls back to reading symptom column names
directly from Training.csv when the model has not been trained yet.
This ensures the symptom chip grid is always populated on the symptom
input page regardless of whether model_trainer.py has been run.
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass, field
from typing import Optional

import joblib
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
_BASE   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA   = os.path.join(_BASE, "data")
_MODELS = os.path.join(_BASE, "models")

_TRAINING_CSV    = os.path.join(_DATA, "Training.csv")
_MODEL_PKL       = os.path.join(_MODELS, "svc_model.pkl")
_ENCODER_PKL     = os.path.join(_MODELS, "label_encoder.pkl")
_DESC_CSV        = os.path.join(_DATA, "description.csv")
_PRECAUTION_CSV  = os.path.join(_DATA, "precautions_df.csv")
_MEDICATION_CSV  = os.path.join(_DATA, "medications.csv")
_DIET_CSV        = os.path.join(_DATA, "diets.csv")
_WORKOUT_CSV     = os.path.join(_DATA, "workout_df.csv")


# ── HealthReport dataclass ────────────────────────────────────────────────────
@dataclass
class HealthReport:
    disease:     str
    confidence:  float
    description: str       = ""
    precautions: list[str] = field(default_factory=list)
    medications: list[str] = field(default_factory=list)
    diet:        list[str] = field(default_factory=list)
    workout:     list[str] = field(default_factory=list)
    error:       Optional[str] = None


# ── Singleton registry ────────────────────────────────────────────────────────
class _ModelRegistry:
    """Loads all artefacts exactly once; provides symptom list & lookup helpers."""

    def __init__(self):
        self._ready        = False
        self.model         = None
        self.encoder       = None
        self.feature_names: list[str]    = []
        self.desc_df:       pd.DataFrame = pd.DataFrame()
        self.precaution_df: pd.DataFrame = pd.DataFrame()
        self.medication_df: pd.DataFrame = pd.DataFrame()
        self.diet_df:       pd.DataFrame = pd.DataFrame()
        self.workout_df:    pd.DataFrame = pd.DataFrame()

        # Always pre-load symptom list from Training.csv so the UI
        # works even before model_trainer.py has been run.
        self._load_feature_names_from_csv()

    # ── Internal loaders ─────────────────────────────────────────────────────
    def _load_feature_names_from_csv(self):
        """Read symptom column names directly from Training.csv (fast, no model needed)."""
        if not os.path.isfile(_TRAINING_CSV):
            logger.warning("Training.csv not found at %s – symptom list will be empty.", _TRAINING_CSV)
            return
        try:
            df = pd.read_csv(_TRAINING_CSV, nrows=0)          # header only
            self.feature_names = [c for c in df.columns if c.lower() != "prognosis"]
            logger.info("Loaded %d symptom names from Training.csv", len(self.feature_names))
        except Exception as exc:
            logger.error("Could not read Training.csv: %s", exc)

    def load(self):
        """Lazy-load the trained model and all auxiliary CSVs (called on first predict)."""
        if self._ready:
            return
        try:
            payload            = joblib.load(_MODEL_PKL)
            self.model         = payload["model"]
            self.feature_names = payload["feature_names"]   # authoritative when model exists
            self.encoder       = joblib.load(_ENCODER_PKL)

            self.desc_df       = pd.read_csv(_DESC_CSV)
            self.precaution_df = pd.read_csv(_PRECAUTION_CSV)
            self.medication_df = pd.read_csv(_MEDICATION_CSV)
            self.diet_df       = pd.read_csv(_DIET_CSV)
            self.workout_df    = pd.read_csv(_WORKOUT_CSV)

            self._ready = True
            logger.info("ML artefacts loaded successfully.")
        except FileNotFoundError as exc:
            logger.warning("Model artefacts not found (%s). Run model_trainer.py first.", exc)
        except Exception as exc:
            logger.error("Unexpected error loading model artefacts: %s", exc)

    # ── Lookup helpers ────────────────────────────────────────────────────────
    def _col_values(self, df: pd.DataFrame, disease: str, col_prefix: str) -> list[str]:
        row  = df[df["Disease"].str.lower() == disease.lower()]
        if row.empty:
            return []
        cols = [c for c in df.columns if c.lower().startswith(col_prefix.lower())]
        return [str(v) for v in row.iloc[0][cols].dropna().values if str(v).strip()]

    def description(self, disease: str) -> str:
        row = self.desc_df[self.desc_df["Disease"].str.lower() == disease.lower()]
        if row.empty:
            return "No description available."
        return str(row.iloc[0].get("Description", "No description available."))

    def precautions(self, disease: str) -> list[str]:
        return self._col_values(self.precaution_df, disease, "Precaution")

    def medications(self, disease: str) -> list[str]:
        return self._col_values(self.medication_df, disease, "Medication")

    def diet(self, disease: str) -> list[str]:
        return self._col_values(self.diet_df, disease, "Diet")

    def workout(self, disease: str) -> list[str]:
        return self._col_values(self.workout_df, disease, "workout")


_registry = _ModelRegistry()


# ── Public API ────────────────────────────────────────────────────────────────
def get_all_symptoms() -> list[str]:
    """Return the full list of known symptom names.

    Works even before model_trainer.py has been run — reads directly
    from Training.csv so the symptom chip grid is always populated.
    """
    return _registry.feature_names


def predict(symptoms: list[str]) -> HealthReport:
    """Given a list of symptom strings, return a HealthReport."""
    _registry.load()

    if not _registry._ready:
        return HealthReport(
            disease="Unknown",
            confidence=0.0,
            error="Model not ready. Please run: python models/model_trainer.py",
        )

    if not symptoms:
        return HealthReport(disease="Unknown", confidence=0.0, error="No symptoms provided.")

    # Build binary feature vector
    input_vector = np.zeros(len(_registry.feature_names))
    normalised   = [s.strip().lower().replace(" ", "_") for s in symptoms]
    matched      = []
    for sym in normalised:
        if sym in _registry.feature_names:
            input_vector[_registry.feature_names.index(sym)] = 1
            matched.append(sym)
        else:
            logger.debug("Symptom '%s' not in feature list — skipped.", sym)

    if not matched:
        return HealthReport(
            disease="Unknown",
            confidence=0.0,
            error="None of the provided symptoms matched the training vocabulary.",
        )

    input_df   = pd.DataFrame([input_vector], columns=_registry.feature_names)
    proba      = _registry.model.predict_proba(input_df)[0]
    pred_idx   = int(np.argmax(proba))
    confidence = round(float(proba[pred_idx]) * 100, 2)
    disease    = _registry.encoder.inverse_transform([pred_idx])[0]

    return HealthReport(
        disease     = disease,
        confidence  = confidence,
        description = _registry.description(disease),
        precautions = _registry.precautions(disease),
        medications = _registry.medications(disease),
        diet        = _registry.diet(disease),
        workout     = _registry.workout(disease),
    )
