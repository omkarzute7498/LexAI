"""
Named Entity Recognition for chat messages.

Primary path: spaCy's statistical NER (PERSON, ORG, GPE, DATE, MONEY...).
Fallback path: regex-based extraction of the entity types most relevant to
legal chat — money amounts, dates, section references — since generic
fallback NER without a trained model would be unreliable for PERSON/ORG.
"""
import re

from nlp.tokenize_lemmatize import get_nlp_backend

_MONEY_RE = re.compile(r"(?:rs\.?|inr|₹)\s?[\d,]+(?:\.\d+)?|[\d,]+\s?(?:rupees|lakh|lakhs|crore|crores)", re.IGNORECASE)
_DATE_RE = re.compile(
    r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|"
    r"\b(?:yesterday|today|last week|last month|last year|this morning)\b",
    re.IGNORECASE,
)
_SECTION_REF_RE = re.compile(r"\bsection\s+(\d+[A-Za-z]?)\b", re.IGNORECASE)


def extract_entities(text: str) -> list[dict]:
    """Returns a list of {"text": str, "label": str} entities."""
    backend = get_nlp_backend()
    entities: list[dict] = []

    if backend.mode == "spacy":
        doc = backend._nlp(text)  # noqa: SLF001 - internal reuse within our own module
        for ent in doc.ents:
            entities.append({"text": ent.text, "label": ent.label_})
        return entities

    # Fallback: regex-based extraction of legally-relevant entity types
    for match in _MONEY_RE.finditer(text):
        entities.append({"text": match.group(0), "label": "MONEY"})
    for match in _DATE_RE.finditer(text):
        entities.append({"text": match.group(0), "label": "DATE"})
    for match in _SECTION_REF_RE.finditer(text):
        entities.append({"text": match.group(0), "label": "LAW_SECTION"})

    return entities


if __name__ == "__main__":
    samples = [
        "I lost Rs. 50,000 in an online scam yesterday.",
        "What is section 63 about?",
        "My landlord took my deposit of 25000 rupees last month.",
    ]
    for s in samples:
        print(s, "->", extract_entities(s))
