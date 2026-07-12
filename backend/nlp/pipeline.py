"""
Orchestrates the full NLP pipeline for one incoming chat message, in the
order specified by the project spec:

  Language Detection -> Spell Correction / Cleaning -> Tokenization ->
  Lemmatization -> POS Tagging -> NER -> Keyword Extraction ->
  Intent Detection -> Query Rewriting

Context Tracking (conversation-level) is handled one layer up, in
services/chat_service.py, since it spans multiple messages rather than
being a per-message NLP step.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from nlp.clean import clean_text
from nlp.intent import get_intent_classifier
from nlp.keyword_extraction import build_search_query, extract_keywords
from nlp.language import detect_language
from nlp.ner import extract_entities
from nlp.tokenize_lemmatize import get_nlp_backend


def process_message(raw_text: str) -> dict:
    """
    Runs the full pipeline on one message and returns a structured result
    consumed by the chat service to drive retrieval + response generation.
    """
    language_info = detect_language(raw_text)
    cleaned = clean_text(raw_text)

    nlp_backend = get_nlp_backend()
    ling = nlp_backend.process(cleaned)

    entities = extract_entities(cleaned)
    keywords = extract_keywords(cleaned)
    search_query = build_search_query(cleaned, keywords)

    intent_result = get_intent_classifier().predict(cleaned)

    return {
        "raw_text": raw_text,
        "cleaned_text": cleaned,
        "language": language_info,
        "tokens": ling["tokens"],
        "lemmas": ling["lemmas"],
        "pos_tags": ling["pos_tags"],
        "entities": entities,
        "keywords": keywords,
        "search_query": search_query,
        "intent": intent_result,
    }


if __name__ == "__main__":
    result = process_message("My neighbour stoled my bikeeee yesterday near my houze!!")
    import json
    print(json.dumps(result, indent=2, ensure_ascii=False))
