"""
Crime Analyzer: takes a free-text incident description, predicts a broad
legal category (via the trained legal_category_classifier), retrieves the
actual relevant BNS/BNSS/BSA provisions via RAG, and assembles a structured
analysis — explicitly hedged, never asserting a provision definitely applies.
"""
import sys
import warnings
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import ML_MODELS_DIR, RETRIEVAL_TOP_K
from nlp.pipeline import process_message
from rag.retriever import get_retriever
from services.recommendation_service import build_recommendations

CATEGORY_MODEL_PATH = ML_MODELS_DIR / "legal_category_classifier.joblib"

_CATEGORY_TO_INTENT = {
    # Reuses the same recommendation lookup table as chat, keyed by the
    # closest matching chatbot intent for this legal category.
    "offence_against_property": "theft_property",
    "offence_against_body": "assault_injury",
    "offence_against_woman": "domestic_violence",
    "cyber_offence": "cybercrime_online",
    "fraud_cheating": "fraud_cheating",
    "contractual_civil_matter": "contract_query",
    "defamation_reputation": "defamation",
}

_CATEGORY_LABELS = {
    "offence_against_property": "Offence Against Property",
    "offence_against_body": "Offence Against the Human Body",
    "offence_against_woman": "Offence Against Woman",
    "cyber_offence": "Cyber Offence",
    "fraud_cheating": "Fraud / Cheating",
    "contractual_civil_matter": "Contractual / Civil Matter",
    "defamation_reputation": "Defamation",
}


class LegalCategoryClassifier:
    def __init__(self):
        self._model = None
        self._load()

    def _load(self):
        if not CATEGORY_MODEL_PATH.exists():
            warnings.warn(
                f"Legal category classifier not found at {CATEGORY_MODEL_PATH}. "
                f"Run `python -m ml.generate_crime_dataset && "
                f"python -m ml.train_legal_category_classifier` first.",
                RuntimeWarning,
            )
            return
        import joblib
        self._model = joblib.load(CATEGORY_MODEL_PATH)

    def predict(self, text: str) -> dict:
        if self._model is None:
            return {"category": "contractual_civil_matter", "confidence": 0.0}
        proba = self._model.predict_proba([text])[0]
        classes = self._model.classes_
        best_idx = proba.argmax()
        return {"category": classes[best_idx], "confidence": float(proba[best_idx])}


_classifier_singleton: LegalCategoryClassifier | None = None


def _get_classifier() -> LegalCategoryClassifier:
    global _classifier_singleton
    if _classifier_singleton is None:
        _classifier_singleton = LegalCategoryClassifier()
    return _classifier_singleton


def analyze_incident(incident_description: str) -> dict:
    nlp_result = process_message(incident_description)

    category_result = _get_classifier().predict(nlp_result["cleaned_text"])
    category = category_result["category"]
    category_confidence = category_result["confidence"]

    retriever = get_retriever()
    retrieved_chunks = retriever.retrieve(nlp_result["search_query"], top_k=RETRIEVAL_TOP_K)

    mapped_intent = _CATEGORY_TO_INTENT.get(category, "other_unclear")
    recommendations = build_recommendations(mapped_intent)

    provisions = [
        {
            "act": c["act_code"],
            "section": c["section_number"],
            "excerpt": c["text"][:300] + ("..." if len(c["text"]) > 300 else ""),
            "relevance_score": round(c["score"], 3),
        }
        for c in retrieved_chunks
    ]

    return {
        "incident_summary": incident_description,
        "predicted_legal_category": _CATEGORY_LABELS.get(category, category),
        "category_confidence": round(category_confidence, 3),
        "possible_applicable_provisions": provisions,
        "provisions_disclaimer": (
            "These are possible applicable provisions based on the information "
            "provided. No provision is stated to definitely apply — an advocate's "
            "review of the complete facts is required for a definitive assessment."
        ),
        "required_documents": recommendations["documents"],
        "possible_authority": recommendations["authority"],
        "suggested_next_steps": recommendations["next_steps"],
        "detected_language": nlp_result["language"],
    }


if __name__ == "__main__":
    import json
    result = analyze_incident("My neighbour broke into my house and stole my laptop and cash while I was away.")
    print(json.dumps(result, indent=2, ensure_ascii=False))
