"""
Trains the Legal Category Classifier (used by the Crime Analyzer to route
an incident description to a broad legal category before RAG retrieval
narrows it down to actual BNS/BNSS/BSA sections).

Run:
    python -m ml.generate_crime_dataset
    python -m ml.train_legal_category_classifier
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

DATASET_PATH = ML_DATASETS_DIR / "crime_dataset.csv"
MODEL_PATH = ML_MODELS_DIR / "legal_category_classifier.joblib"


def train():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"{DATASET_PATH} not found. Run `python -m ml.generate_crime_dataset` first."
        )

    df = pd.read_csv(DATASET_PATH).dropna()

    X_train, X_test, y_train, y_test = train_test_split(
        df["text"], df["legal_category"], test_size=0.2, random_state=42,
        stratify=df["legal_category"],
    )

    pipeline = Pipeline([
        ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)),
        ("clf", LogisticRegression(max_iter=1000, class_weight="balanced", C=5.0)),
    ])
    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    print(classification_report(y_test, y_pred, zero_division=0))

    ML_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"Saved trained legal category classifier to {MODEL_PATH}")
    return pipeline


if __name__ == "__main__":
    train()
