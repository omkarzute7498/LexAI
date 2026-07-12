"""
Extracts salient keywords from a chat message to (a) improve the RAG query
sent to the retriever and (b) surface "detected topics" in the UI.

Uses a stopword-filtered frequency/position heuristic — lightweight and
dependency-free, since this only needs to run on single short messages
(not a corpus), where full TF-IDF against a corpus is overkill.
"""
import re

_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "am", "be", "been", "being",
    "i", "me", "my", "myself", "we", "our", "ours", "you", "your", "yours",
    "he", "him", "his", "she", "her", "it", "its", "they", "them", "their",
    "this", "that", "these", "those", "and", "but", "or", "if", "because",
    "as", "of", "at", "by", "for", "with", "about", "against", "between",
    "into", "through", "during", "before", "after", "to", "from", "in",
    "on", "off", "over", "under", "again", "further", "then", "once",
    "do", "does", "did", "doing", "will", "would", "should", "can", "could",
    "not", "no", "nor", "so", "than", "too", "very", "just", "please",
    "have", "has", "had", "having", "what", "which", "who", "whom",
}

_WORD_RE = re.compile(r"[a-zA-Z]+")

# Bridges the vocabulary gap between how people describe incidents and the
# formal statutory terms the Acts actually use. Most valuable for the
# TF-IDF fallback backend (which needs literal lexical overlap), but is
# harmless additional signal for semantic embedding backends too.
COLLOQUIAL_TO_STATUTORY = {
    "stole": ["theft", "stolen property"],
    "stolen": ["theft"],
    "steal": ["theft"],
    "robbed": ["theft", "robbery"],
    "took": ["theft"],
    "cheated": ["cheating", "fraud", "fraudulent"],
    "cheat": ["cheating", "fraud"],
    "scammed": ["cheating", "fraud"],
    "hit": ["hurt", "assault", "voluntarily causing hurt"],
    "beat": ["hurt", "assault"],
    "attacked": ["assault", "hurt"],
    "hacked": ["electronic record", "computer resource"],
    "threatened": ["criminal intimidation"],
    "harassing": ["cruelty", "criminal intimidation"],
    "harassed": ["cruelty", "criminal intimidation"],
    "fired": ["termination", "employment"],
    "salary": ["wages", "dues"],
    "landlord": ["tenancy", "property"],
    "signed": ["document", "contract", "agreement"],
    "killed": ["murder", "culpable homicide"],
    "kidnapped": ["kidnapping", "abduction"],
    "abused": ["cruelty", "hurt"],
}


def extract_keywords(text: str, top_n: int = 8) -> list[str]:
    words = [w.lower() for w in _WORD_RE.findall(text)]
    candidates = [w for w in words if w not in _STOPWORDS and len(w) > 2]

    freq: dict[str, int] = {}
    for w in candidates:
        freq[w] = freq.get(w, 0) + 1

    # Rank by frequency, then by first-appearance order (earlier = more salient
    # in a short chat message, which tends to front-load the actual complaint).
    order = {w: i for i, w in enumerate(candidates)}
    ranked = sorted(freq.keys(), key=lambda w: (-freq[w], order[w]))
    return ranked[:top_n]


def expand_with_statutory_synonyms(words: list[str]) -> list[str]:
    """Adds statutory-vocabulary equivalents for recognized colloquial terms."""
    expansions: list[str] = []
    for w in words:
        expansions.extend(COLLOQUIAL_TO_STATUTORY.get(w.lower(), []))
    return expansions


def build_search_query(original_text: str, keywords: list[str]) -> str:
    """
    Builds a retrieval-optimized query string: keeps the natural sentence
    (for semantic embedding models), appends extracted keywords so
    keyword-sensitive backends (e.g. the TF-IDF fallback) get a boost, and
    appends statutory-vocabulary synonyms to bridge the gap between
    colloquial phrasing ("stole my bike") and formal statutory language
    ("theft", "movable property").
    """
    if not keywords:
        return original_text
    synonyms = expand_with_statutory_synonyms(keywords)
    parts = [original_text, " ".join(keywords)]
    if synonyms:
        parts.append(" ".join(synonyms))
    return " ".join(parts)


if __name__ == "__main__":
    sample = "My neighbour stole my bike from outside my house last night."
    kws = extract_keywords(sample)
    print("Keywords:", kws)
    print("Search query:", build_search_query(sample, kws))
