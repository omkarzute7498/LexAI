"""
Loads the trained intent classifier (backend/ml/trained_models/intent_classifier.joblib)
and exposes a simple predict() call used by the chat pipeline to route messages.
"""
import sys
import warnings
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import ML_MODELS_DIR

MODEL_PATH = ML_MODELS_DIR / "intent_classifier.joblib"

_LOW_CONFIDENCE_THRESHOLD = 0.30


class IntentClassifier:
    def __init__(self):
        self._model = None
        self._load()

    def _load(self):
        if not MODEL_PATH.exists():
            warnings.warn(
                f"Intent classifier not found at {MODEL_PATH}. Run "
                f"`python -m ml.generate_intent_dataset && python -m ml.train_intent_classifier` "
                f"first. Falling back to 'general_legal_info' for all queries.",
                RuntimeWarning,
            )
            return
        import joblib
        self._model = joblib.load(MODEL_PATH)

    def predict(self, text: str) -> dict:
        """Returns {"intent": str, "confidence": float, "is_low_confidence": bool}"""
        if self._model is None:
            return {"intent": "general_legal_info", "confidence": 0.0, "is_low_confidence": True}

        proba = self._model.predict_proba([text])[0]
        classes = self._model.classes_
        best_idx = proba.argmax()
        intent = classes[best_idx]
        confidence = float(proba[best_idx])

        return {
            "intent": intent,
            "confidence": confidence,
            "is_low_confidence": confidence < _LOW_CONFIDENCE_THRESHOLD,
        }


_classifier_singleton: IntentClassifier | None = None


def get_intent_classifier() -> IntentClassifier:
    global _classifier_singleton
    if _classifier_singleton is None:
        _classifier_singleton = IntentClassifier()
    return _classifier_singleton


if __name__ == "__main__":
    clf = get_intent_classifier()
    for text in ["my neighbour stole my bike", "hi there", "explain this contract to me"]:
        print(text, "->", clf.predict(text))
