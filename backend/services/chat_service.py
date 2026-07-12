"""
Core chat orchestration: takes a raw user message + conversation history,
runs it through the NLP pipeline, retrieves relevant statutory context via
RAG, generates an answer, and assembles the structured response format
required by the spec:

  Summary, Reasoning, Possible Legal Area, Possible Applicable Provisions,
  Relevant Knowledge Source, Recommended Documents, Suggested Next Steps,
  Confidence, Legal Disclaimer
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import LEGAL_DISCLAIMER, RETRIEVAL_TOP_K
from nlp.pipeline import process_message
from rag.llm_client import generate_answer
from rag.retriever import get_retriever
from services.recommendation_service import build_recommendations

# Maps intent labels -> a human-readable "possible legal area" and the
# recommended-documents/next-steps recommendation key. Extending the
# taxonomy only requires adding an entry here.
INTENT_TO_LEGAL_AREA = {
    "theft_property": "Offences Against Property (Theft)",
    "fraud_cheating": "Cheating and Fraud",
    "salary_employment_dispute": "Employment / Labour Dispute (Civil matter — outside BNS/BNSS/BSA scope)",
    "contract_query": "Contract Interpretation (Civil matter)",
    "domestic_violence": "Offences Against Women — Cruelty/Domestic Violence",
    "assault_injury": "Offences Against the Human Body (Assault/Hurt)",
    "cybercrime_online": "Cybercrime / Offences involving Electronic Records",
    "tenant_landlord_dispute": "Tenancy Dispute (Civil matter)",
    "defamation": "Defamation",
    "general_legal_info": "General Legal Information",
    "greeting": "N/A",
    "other_unclear": "Unclear — more information needed",
}


def _format_conversation_context(history: list[dict], max_turns: int = 4) -> str:
    """Builds a short text block of recent turns for follow-up-question context."""
    if not history:
        return ""
    recent = history[-max_turns:]
    lines = []
    for turn in recent:
        role = "User" if turn["role"] == "user" else "LexAI"
        lines.append(f"{role}: {turn['content']}")
    return "\n".join(lines)


def handle_chat_message(user_message: str, history: list[dict] | None = None) -> dict:
    """
    Main entry point used by the /api/chat endpoint.

    `history` is a list of {"role": "user"|"assistant", "content": str}
    dicts representing prior turns in this conversation, used for context
    tracking / follow-up question handling.
    """
    history = history or []

    nlp_result = process_message(user_message)
    intent = nlp_result["intent"]["intent"]
    confidence = nlp_result["intent"]["confidence"]

    # Greetings get a fast, non-legal path — no RAG needed.
    if intent == "greeting" and not history:
        return {
            "summary": "Hello! I'm LexAI, an AI legal information assistant for Indian law.",
            "reasoning": "This message was recognized as a greeting rather than a legal query.",
            "possible_legal_area": "N/A",
            "possible_applicable_provisions": [],
            "relevant_knowledge_source": [],
            "recommended_documents": [],
            "suggested_next_steps": [
                "Tell me what happened in your own words — for example, "
                "\"my neighbour stole my bike\" or \"I signed an NDA and have a question.\"",
            ],
            "confidence": "N/A",
            "legal_disclaimer": LEGAL_DISCLAIMER,
            "nlp_debug": nlp_result,
        }

    retriever = get_retriever()
    retrieved_chunks = retriever.retrieve(nlp_result["search_query"], top_k=RETRIEVAL_TOP_K)

    conversation_context = _format_conversation_context(history)
    generation = generate_answer(
        query=nlp_result["cleaned_text"],
        retrieved_chunks=retrieved_chunks,
        conversation_context=conversation_context,
    )

    legal_area = INTENT_TO_LEGAL_AREA.get(intent, "General Legal Information")
    recommendations = build_recommendations(intent)

    provisions = [
        f"{c['act_code']} Section {c['section_number']}"
        + (f" ({c['chapter']})" if c.get("chapter") else "")
        for c in retrieved_chunks
    ]
    sources = [
        {
            "act": c["act_name"],
            "section": c["section_number"],
            "page": c["page_number"],
        }
        for c in retrieved_chunks
    ]

    confidence_label = (
        "Low — please rephrase or provide more detail" if nlp_result["intent"]["is_low_confidence"]
        else ("Moderate" if confidence < 0.6 else "High")
    )

    return {
        "summary": generation["answer"],
        "reasoning": (
            f"Your message was classified under the intent '{intent}' "
            f"(confidence {confidence:.0%}) and matched against the official "
            f"BNS, BNSS, and BSA text using semantic retrieval."
        ),
        "possible_legal_area": legal_area,
        "possible_applicable_provisions": provisions or ["No directly matching provisions found."],
        "relevant_knowledge_source": sources,
        "recommended_documents": recommendations["documents"],
        "suggested_next_steps": recommendations["next_steps"],
        "confidence": confidence_label,
        "legal_disclaimer": LEGAL_DISCLAIMER,
        "answer_backend": generation["backend"],
        "detected_language": nlp_result["language"],
        "nlp_debug": nlp_result,
    }


if __name__ == "__main__":
    import json
    result = handle_chat_message("My neighbour stole my bike.")
    print(json.dumps({k: v for k, v in result.items() if k != "nlp_debug"}, indent=2, ensure_ascii=False))
