"""
LLM client used to generate the final natural-language answer from
retrieved legal context.

Primary path: Ollama, running Llama 3.1 8B locally (as specified).
Fallback path: if Ollama is not reachable, falls back to a deterministic,
template-based answer built directly from the retrieved statute text. This
fallback never fabricates legal content — it only rearranges and
summarizes what RAG retrieval actually found, so the app is fully
functional (if less fluent) with zero local model setup.
"""
import sys
import warnings
from pathlib import Path

import requests

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT_SECONDS, LEGAL_DISCLAIMER


def _ollama_available() -> bool:
    try:
        resp = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
        return resp.status_code == 200
    except Exception:
        return False


def _call_ollama(system_prompt: str, user_prompt: str) -> str | None:
    try:
        resp = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json={
                "model": OLLAMA_MODEL,
                "system": system_prompt,
                "prompt": user_prompt,
                "stream": False,
                "options": {"temperature": 0.2},
            },
            timeout=OLLAMA_TIMEOUT_SECONDS,
        )
        if resp.status_code != 200:
            return None
        return resp.json().get("response", "").strip()
    except Exception as exc:  # noqa: BLE001
        warnings.warn(f"Ollama call failed ({exc}); using extractive fallback.", RuntimeWarning)
        return None


SYSTEM_PROMPT = """You are LexAI, an AI legal information assistant for Indian law. \
You answer using ONLY the retrieved statutory excerpts provided to you as context. \
Never invent section numbers or legal text not present in the context. \
If the context does not clearly answer the question, say so honestly. \
Never claim to replace a lawyer. Explain concepts in plain, simple language. \
Use cautious wording like "possible applicable provisions based on the information provided" \
rather than stating a provision definitely applies."""


def _build_user_prompt(query: str, retrieved_chunks: list[dict], conversation_context: str) -> str:
    context_block = "\n\n".join(
        f"[{c['act_code']} Section {c['section_number']}]: {c['text']}"
        for c in retrieved_chunks
    )
    convo_block = f"\nPrior conversation context:\n{conversation_context}\n" if conversation_context else ""
    return (
        f"{convo_block}\n"
        f"Retrieved legal context:\n{context_block}\n\n"
        f"User question: {query}\n\n"
        f"Answer the user's question using only the retrieved context above."
    )


def _extractive_fallback(query: str, retrieved_chunks: list[dict]) -> str:
    """
    Deterministic, template-based answer generation used when no LLM
    backend is reachable. Summarizes the retrieved statutory text without
    an LLM — never adds facts not present in the chunks.
    """
    if not retrieved_chunks:
        return (
            "I could not find any directly relevant provisions in the Bharatiya "
            "Nyaya Sanhita, Bharatiya Nagarik Suraksha Sanhita, or Bharatiya "
            "Sakshya Adhiniyam for this query. You may want to rephrase your "
            "question, or this may fall outside the scope of these three Acts."
        )

    lines = [
        f"Based on the retrieved provisions, here is what the law says that may be relevant "
        f"to your question: \"{query}\"\n"
    ]
    for chunk in retrieved_chunks:
        snippet = chunk["text"].strip()
        if len(snippet) > 400:
            snippet = snippet[:400].rsplit(" ", 1)[0] + "..."
        lines.append(
            f"- **{chunk['act_code']} Section {chunk['section_number']}** "
            f"({chunk.get('chapter') or chunk.get('part') or 'see Act'}): {snippet}"
        )
    lines.append(
        "\nThese are possible applicable provisions based on the information "
        "provided and the text retrieved above; they may not be exhaustive or "
        "may need a qualified advocate's interpretation for your specific facts."
    )
    return "\n".join(lines)


def generate_answer(query: str, retrieved_chunks: list[dict], conversation_context: str = "") -> dict:
    """
    Returns {"answer": str, "backend": "ollama" | "extractive-fallback"}
    """
    if _ollama_available():
        user_prompt = _build_user_prompt(query, retrieved_chunks, conversation_context)
        answer = _call_ollama(SYSTEM_PROMPT, user_prompt)
        if answer:
            return {"answer": answer, "backend": "ollama"}

    return {
        "answer": _extractive_fallback(query, retrieved_chunks),
        "backend": "extractive-fallback",
    }


if __name__ == "__main__":
    fake_chunks = [
        {"act_code": "BNS", "section_number": "303", "chapter": "Chapter XVII",
         "text": "Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both."},
    ]
    result = generate_answer("What happens if someone steals my bike?", fake_chunks)
    print(result["backend"])
    print(result["answer"])
