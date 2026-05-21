"""
prediction_routes.py
--------------------
Blueprint handling symptom input and disease prediction.

GET  /predict/         → symptom input form
POST /predict/result   → returns health report
GET  /predict/symptoms → JSON list of known symptoms (for autocomplete)
"""

from __future__ import annotations

import logging

from flask import Blueprint, jsonify, render_template, request

from utils.prediction_service import get_all_symptoms, predict
from utils.validators import ValidationError, validate_symptoms

logger = logging.getLogger(__name__)
prediction_bp = Blueprint("prediction", __name__)


@prediction_bp.route("/", methods=["GET"])
def symptom_input():
    """Render the symptom-input form with autocomplete data."""
    symptoms = get_all_symptoms() or []   # always a list, never None
    return render_template(
        "symptom_input.html",
        title="Check Symptoms",
        all_symptoms=symptoms,
    )


@prediction_bp.route("/result", methods=["POST"])
def result():
    """Process symptoms and render the health report."""
    raw_symptoms = request.form.getlist("symptoms") or request.form.get(
        "symptoms_text", ""
    )

    try:
        symptoms = validate_symptoms(raw_symptoms)
    except ValidationError as exc:
        logger.warning("Validation failed: %s", exc)
        return render_template(
            "symptom_input.html",
            title="Check Symptoms",
            all_symptoms=get_all_symptoms(),
            error=str(exc),
        )

    report = predict(symptoms)

    if report.error:
        logger.error("Prediction error: %s", report.error)
        return render_template(
            "symptom_input.html",
            title="Check Symptoms",
            all_symptoms=get_all_symptoms(),
            error=report.error,
        )

    return render_template(
        "result.html",
        title=f"Results – {report.disease}",
        report=report,
        symptoms=symptoms,
    )


@prediction_bp.route("/symptoms", methods=["GET"])
def symptoms_api():
    """Return all known symptoms as JSON (for AJAX autocomplete)."""
    return jsonify({"symptoms": get_all_symptoms()})
