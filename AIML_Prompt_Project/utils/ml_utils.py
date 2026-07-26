"""
ml_utils.py
------------
Loads the trained TF-IDF + Logistic Regression model (created by
train_model.py) and exposes a simple predict_difficulty() function used
by the Streamlit app.
"""

import os
import re
import joblib
import streamlit as st

MODEL_PATH = os.path.join("models", "difficulty_model.pkl")
VECTORIZER_PATH = os.path.join("models", "vectorizer.pkl")


def clean_text(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


@st.cache_resource
def load_model():
    """Loads model + vectorizer once and caches them for the whole app session."""
    if not (os.path.exists(MODEL_PATH) and os.path.exists(VECTORIZER_PATH)):
        return None, None
    model = joblib.load(MODEL_PATH)
    vectorizer = joblib.load(VECTORIZER_PATH)
    return model, vectorizer


def predict_difficulty(question: str, subject: str = ""):
    """
    Returns (predicted_label, probability_dict) or (None, None) if the
    model has not been trained yet.
    """
    model, vectorizer = load_model()
    if model is None or vectorizer is None:
        return None, None

    combined = clean_text(question) + " " + clean_text(subject)
    X = vectorizer.transform([combined])

    prediction = model.predict(X)[0]
    probabilities = model.predict_proba(X)[0]
    prob_dict = dict(zip(model.classes_, probabilities))

    return prediction, prob_dict
