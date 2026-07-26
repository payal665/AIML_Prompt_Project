"""
train_model.py
----------------
Trains a Machine Learning model that predicts the DIFFICULTY LEVEL
(Easy / Medium / Hard) of a student's question or topic.

Pipeline:
    1. Load dataset (data/questions.csv)
    2. Preprocess text (lowercase, clean)
    3. Combine text features (Question + Subject) and numeric feature (Question_Length)
    4. TF-IDF Vectorization of text
    5. Train/Test split
    6. Train a Logistic Regression classifier
    7. Evaluate: Accuracy, Confusion Matrix, Classification Report
    8. Save the trained model + vectorizer using joblib

Run this file once before starting the Streamlit app:
    python train_model.py

It will create:
    models/difficulty_model.pkl   -> trained Logistic Regression model
    models/vectorizer.pkl         -> fitted TF-IDF vectorizer
    models/confusion_matrix.png   -> confusion matrix plot (for report/viva)
"""

import re
import joblib
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # no GUI backend needed
import matplotlib.pyplot as plt

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay,
)

DATA_PATH = "data/questions.csv"
MODEL_PATH = "models/difficulty_model.pkl"
VECTORIZER_PATH = "models/vectorizer.pkl"
CM_IMAGE_PATH = "models/confusion_matrix.png"


def clean_text(text: str) -> str:
    """Basic text preprocessing: lowercase + remove special characters."""
    text = str(text).lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def main():
    print("Step 1: Loading dataset...")
    df = pd.read_csv(DATA_PATH)
    print(f"   Loaded {len(df)} rows.")
    print(df["Difficulty"].value_counts())

    print("\nStep 2: Preprocessing text...")
    # Combine Question + Subject so the model also learns subject-specific patterns
    df["combined_text"] = df["Question"].apply(clean_text) + " " + df["Subject"].apply(clean_text)

    X_text = df["combined_text"]
    y = df["Difficulty"]

    print("\nStep 3: TF-IDF Vectorization...")
    vectorizer = TfidfVectorizer(max_features=500, ngram_range=(1, 2), stop_words="english")
    X_tfidf = vectorizer.fit_transform(X_text)
    print(f"   TF-IDF matrix shape: {X_tfidf.shape}")

    print("\nStep 4: Train/Test split (80/20)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X_tfidf, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"   Train size: {X_train.shape[0]}, Test size: {X_test.shape[0]}")

    print("\nStep 5: Training Logistic Regression model...")
    model = LogisticRegression(max_iter=1000, C=2.0, class_weight="balanced")
    model.fit(X_train, y_train)

    print("\nStep 6: Evaluating model...")
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"   Accuracy: {acc * 100:.2f}%")

    print("\n   Classification Report:")
    report = classification_report(y_test, y_pred)
    print(report)

    print("   Confusion Matrix:")
    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, y_pred, labels=labels)
    print(cm)

    # Save confusion matrix as an image for the project report / viva
    fig, ax = plt.subplots(figsize=(5, 4))
    disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=labels)
    disp.plot(ax=ax, cmap="Blues", colorbar=False)
    plt.title("Confusion Matrix - Difficulty Predictor")
    plt.tight_layout()
    plt.savefig(CM_IMAGE_PATH)
    print(f"\n   Confusion matrix image saved to {CM_IMAGE_PATH}")

    print("\nStep 7: Saving trained model and vectorizer with joblib...")
    joblib.dump(model, MODEL_PATH)
    joblib.dump(vectorizer, VECTORIZER_PATH)
    print(f"   Model saved to {MODEL_PATH}")
    print(f"   Vectorizer saved to {VECTORIZER_PATH}")

    print("\nTraining complete. You can now run the Streamlit app:  streamlit run app.py")


if __name__ == "__main__":
    main()
