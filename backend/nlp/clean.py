"""
Cleans raw chat input: normalizes whitespace/punctuation, fixes common
typing artifacts, and applies lightweight spell-correction for common
English typos without requiring a heavy external spellchecker model.
"""
import re

_WHITESPACE_RE = re.compile(r"\s+")
_REPEATED_PUNCT_RE = re.compile(r"([!?.]){2,}")
_REPEATED_CHAR_RE = re.compile(r"(.)\1{2,}")  # e.g. "helllllo" -> "hello"

# A small, high-value correction map for legal-chat-relevant typos.
# This is intentionally lightweight (no full spellchecker dependency);
# for broader coverage, `pyspellchecker` or `symspellpy` can be dropped in
# here without changing the pipeline's interface.
COMMON_TYPOS = {
    "stoled": "stole",
    "stolen": "stolen",
    "neighbour": "neighbour",
    "nieghbour": "neighbour",
    "neighbor": "neighbour",
    "salery": "salary",
    "salay": "salary",
    "compnay": "company",
    "cheted": "cheated",
    "cheatd": "cheated",
    "harrased": "harassed",
    "harassd": "harassed",
    "recieved": "received",
    "seperate": "separate",
    "goverment": "government",
    "polic": "police",
    "poliice": "police",
    "advocat": "advocate",
    "documnet": "document",
    "signd": "signed",
}


def normalize_whitespace(text: str) -> str:
    return _WHITESPACE_RE.sub(" ", text).strip()


def normalize_repeated_chars(text: str) -> str:
    """'helllllo' -> 'hello', 'nooooo' -> 'noo' (keeps double, collapses more)."""
    return _REPEATED_CHAR_RE.sub(r"\1\1", text)


def normalize_punctuation(text: str) -> str:
    return _REPEATED_PUNCT_RE.sub(r"\1", text)


def correct_common_typos(text: str) -> str:
    words = text.split()
    corrected = [COMMON_TYPOS.get(w.lower(), w) for w in words]
    return " ".join(corrected)


def clean_text(text: str) -> str:
    """Full cleaning pipeline applied to every incoming chat message."""
    if not text:
        return ""
    text = normalize_whitespace(text)
    text = normalize_repeated_chars(text)
    text = normalize_punctuation(text)
    text = correct_common_typos(text)
    return text


if __name__ == "__main__":
    samples = [
        "  my neighbour stoled my bikeeeee!!!  ",
        "i got cheted by a compnay onlineee???",
        "my salery is not paidd since 3 months",
    ]
    for s in samples:
        print(repr(s), "->", repr(clean_text(s)))
