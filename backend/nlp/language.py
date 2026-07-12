"""
Lightweight language detection for the chatbot's NLP pipeline.

Detects: English, Hindi (Devanagari or romanized), Marathi (Devanagari or
romanized), or Mixed. This module does not depend on `langdetect` being
installed so that the pipeline degrades gracefully (langdetect is listed
in requirements.txt and used automatically when present, for scripts it
handles better than this heuristic — Devanagari alone can't distinguish
Hindi from Marathi text, so this heuristic uses common function-word
vocabulary to disambiguate).
"""
import re

DEVANAGARI_RE = re.compile(r"[\u0900-\u097F]")

# Small, high-frequency function-word lists — enough to disambiguate
# Hindi vs Marathi in short chat messages without a heavy model dependency.
HINDI_MARKERS = {
    "hai", "hain", "kya", "kaise", "mera", "meri", "mujhe", "kiya", "nahi",
    "aur", "hoon", "tha", "thi", "kya", "kyun", "karna", "karo", "chahiye",
    "ho", "gaya", "gayi", "raha", "rahi", "kar", "diya", "liya", "wala",
    "है", "हैं", "क्या", "मेरा", "मेरी", "मुझे", "किया", "नहीं", "और",
}
MARATHI_MARKERS = {
    "ahe", "mala", "tumhi", "kay", "zala", "nahi", "ani", "karto", "karte",
    "aahe", "aahet", "आहे", "मला", "तुम्ही", "काय", "झाला", "नाही", "आणि",
}


def _try_langdetect(text: str) -> str | None:
    try:
        from langdetect import detect
        code = detect(text)
        mapping = {"en": "english", "hi": "hindi", "mr": "marathi"}
        return mapping.get(code)
    except Exception:
        return None


def detect_language(text: str) -> dict:
    """
    Returns {"language": str, "is_mixed": bool, "script": str}
    language in {"english", "hindi", "marathi", "mixed", "unknown"}
    """
    if not text or not text.strip():
        return {"language": "unknown", "is_mixed": False, "script": "none"}

    has_devanagari = bool(DEVANAGARI_RE.search(text))
    words = set(re.findall(r"[a-zA-Z\u0900-\u097F]+", text.lower()))

    hindi_hits = len(words & HINDI_MARKERS)
    marathi_hits = len(words & MARATHI_MARKERS)
    has_latin_words = bool(re.search(r"[a-zA-Z]{2,}", text))

    # Try langdetect first if it's installed — better general accuracy for
    # longer, cleanly-typed text. Fall back to the heuristic for short/
    # code-mixed/typo-heavy chat messages where langdetect is unreliable.
    ld_result = _try_langdetect(text) if len(text.split()) > 4 else None

    script = "devanagari" if has_devanagari else "latin"

    if has_devanagari and has_latin_words:
        return {"language": "mixed", "is_mixed": True, "script": "mixed"}

    if has_devanagari:
        # Devanagari script: disambiguate Hindi vs Marathi via markers,
        # default to Hindi (far more common in Indian legal chat contexts).
        lang = "marathi" if marathi_hits > hindi_hits else "hindi"
        return {"language": lang, "is_mixed": False, "script": script}

    if marathi_hits > 0 and marathi_hits >= hindi_hits:
        return {"language": "marathi", "is_mixed": marathi_hits > 0 and hindi_hits > 0, "script": script}

    if hindi_hits > 0:
        return {"language": "hindi", "is_mixed": False, "script": script}

    if ld_result:
        return {"language": ld_result, "is_mixed": False, "script": script}

    return {"language": "english", "is_mixed": False, "script": script}


if __name__ == "__main__":
    tests = [
        "My neighbour stole my bike.",
        "mera phone chori ho gaya hai",
        "माझा फोन चोरी झाला आहे",
        "मेरा फ़ोन चोरी हो गया है",
        "my phone chori ho gaya",
    ]
    for t in tests:
        print(t, "->", detect_language(t))
