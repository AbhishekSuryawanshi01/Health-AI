"""
model_trainer.py
----------------
Trains the Support Vector Classifier on the symptom-disease dataset,
evaluates it, and persists the trained model to disk via joblib.

Run once (or whenever the dataset is updated):
    python models/model_trainer.py
"""

import os
import logging
import joblib
import numpy as np
import pandas as pd
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.preprocessing import LabelEncoder

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "data", "Training.csv")
MODEL_OUT = os.path.join(BASE_DIR, "models", "svc_model.pkl")
ENCODER_OUT = os.path.join(BASE_DIR, "models", "label_encoder.pkl")


def load_and_preprocess(data_path: str):
    """Load CSV, drop NaN/duplicate columns, encode labels."""
    logger.info("Loading training data from %s", data_path)
    df = pd.read_csv(data_path)
    df.dropna(axis=1, how="all", inplace=True)
    df.drop_duplicates(inplace=True)

    X = df.drop("prognosis", axis=1)
    y = df["prognosis"]

    encoder = LabelEncoder()
    y_encoded = encoder.fit_transform(y)

    logger.info("Dataset shape: %s | Classes: %d", df.shape, len(encoder.classes_))
    return X, y_encoded, encoder, list(X.columns)


def train_model(X, y):
    """Split data, train SVC, evaluate and return the fitted model."""
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    logger.info("Training SVC …")
    model = SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, random_state=42)
    model.fit(X_train, y_train)

    # ── Evaluation ────────────────────────────────────────────────────────────
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    logger.info("Test Accuracy: %.4f", acc)

    cv_scores = cross_val_score(model, X, y, cv=5, scoring="accuracy")
    logger.info(
        "5-Fold CV Accuracy: %.4f ± %.4f", cv_scores.mean(), cv_scores.std()
    )

    logger.info("\n%s", classification_report(y_test, y_pred))
    return model


def save_artifacts(model, encoder, feature_names: list):
    """Persist model, encoder, and feature list."""
    os.makedirs(os.path.dirname(MODEL_OUT), exist_ok=True)

    payload = {
        "model": model,
        "feature_names": feature_names,
    }
    joblib.dump(payload, MODEL_OUT)
    joblib.dump(encoder, ENCODER_OUT)

    logger.info("Model saved  → %s", MODEL_OUT)
    logger.info("Encoder saved → %s", ENCODER_OUT)


def main():
    X, y, encoder, feature_names = load_and_preprocess(DATA_PATH)
    model = train_model(X, y)
    save_artifacts(model, encoder, feature_names)
    logger.info("Training complete.")


if __name__ == "__main__":
    main()
