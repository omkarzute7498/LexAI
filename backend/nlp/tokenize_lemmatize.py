"""
Tokenization, POS tagging, and lemmatization.

Primary path: spaCy (en_core_web_sm) — proper linguistic tokenization,
POS tags, and lemmas.

Fallback path: if spaCy (or its English model) isn't installed, falls back
to a regex tokenizer + a small rule-based suffix-stripping lemmatizer, so
the rest of the NLP pipeline (keyword extraction, intent classification)
still has *something* to work with. This fallback is intentionally simple
and clearly logged as degraded.
"""
import re
import warnings

_TOKEN_RE = re.compile(r"[A-Za-z']+|[.,!?;]")

# Minimal suffix-stripping rules for the fallback lemmatizer — covers the
# most common English inflections seen in casual legal-chat messages.
_SUFFIX_RULES = [
    ("ies", "y"), ("sses", "ss"), ("ing", ""), ("ied", "y"),
    ("ed", ""), ("es", ""), ("s", ""),
]


class NLPBackend:
    def __init__(self):
        self.mode = None
        self._nlp = None
        self._load()

    def _load(self):
        try:
            import spacy
            try:
                self._nlp = spacy.load("en_core_web_sm")
                self.mode = "spacy"
                return
            except OSError as exc:
                warnings.warn(
                    f"spaCy installed but 'en_core_web_sm' model missing ({exc}). "
                    f"Run `python -m spacy download en_core_web_sm`. Falling back "
                    f"to regex tokenizer.",
                    RuntimeWarning,
                )
        except Exception as exc:  # noqa: BLE001
            warnings.warn(
                f"spaCy unavailable ({exc}); falling back to regex tokenizer + "
                f"rule-based lemmatizer. Install spaCy + en_core_web_sm per "
                f"requirements.txt for full POS/lemma quality.",
                RuntimeWarning,
            )
        self.mode = "regex-fallback"

    def _fallback_lemma(self, word: str) -> str:
        lower = word.lower()
        if len(lower) <= 3:
            return lower
        for suffix, replacement in _SUFFIX_RULES:
            if lower.endswith(suffix) and len(lower) - len(suffix) >= 3:
                return lower[: -len(suffix)] + replacement
        return lower

    def process(self, text: str) -> dict:
        """
        Returns:
          {
            "tokens": [str, ...],
            "lemmas": [str, ...],
            "pos_tags": [(token, pos), ...],
          }
        """
        if self.mode == "spacy":
            doc = self._nlp(text)
            tokens = [t.text for t in doc if not t.is_space]
            lemmas = [t.lemma_.lower() for t in doc if not t.is_space]
            pos_tags = [(t.text, t.pos_) for t in doc if not t.is_space]
            return {"tokens": tokens, "lemmas": lemmas, "pos_tags": pos_tags}

        # regex-fallback
        tokens = _TOKEN_RE.findall(text)
        lemmas = [self._fallback_lemma(t) for t in tokens]
        # No real POS tagging available in fallback mode — tag everything
        # as UNK rather than guessing, so downstream code can check for it.
        pos_tags = [(t, "UNK") for t in tokens]
        return {"tokens": tokens, "lemmas": lemmas, "pos_tags": pos_tags}


_backend_singleton: NLPBackend | None = None


def get_nlp_backend() -> NLPBackend:
    global _backend_singleton
    if _backend_singleton is None:
        _backend_singleton = NLPBackend()
    return _backend_singleton


if __name__ == "__main__":
    backend = get_nlp_backend()
    print("Mode:", backend.mode)
    result = backend.process("My neighbour stole my bike yesterday.")
    print(result)
