"""
Trains the intent classifier on backend/ml/datasets/intent_dataset.csv
using TF-IDF features + a class-balanced Logistic Regression model, and
saves the fitted pipeline to backend/ml/trained_models/intent_classifier.joblib

Run:
    python -m ml.generate_intent_dataset   # if the dataset doesn't exist yet
    python -m ml.train_intent_classifier
"""
import sys
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import ML_DATASETS_DIR, ML_MODELS_DIR

DATASET_PATH = ML_DATASETS_DIR / "intent_dataset.csv"
MODEL_PATH = ML_MODELS_DIR / "intent_classifier.joblib"


def train():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"{DATASET_PATH} not found. Run `python -m ml.generate_intent_dataset` first."
        )

    df = pd.read_csv(DATASET_PATH)
    df = df.dropna()

    # Stratified split is skipped for classes with too few examples to split;
    # fall back to a plain split if stratification would fail.
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            df["text"], df["intent"], test_size=0.2, random_state=42, stratify=df["intent"],
        )
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(
            df["text"], df["intent"], test_size=0.2, random_state=42,
        )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", C=5.0)),
    ])

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    report = classification_report(y_test, y_pred, zero_division=0)
    print(report)

    ML_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved trained intent classifier to {MODEL_PATH}")

    return pipeline


if __name__ == "__main__":
    train()
