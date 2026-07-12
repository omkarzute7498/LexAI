"""
Embedding generation for the legal knowledge base and for incoming queries.

Primary path: sentence-transformers (all-MiniLM-L6-v2) — dense semantic
embeddings, as specified for the project.

Fallback path: if sentence-transformers is not installed in the current
environment, falls back to a TF-IDF vectorizer (scikit-learn) so the
ingestion pipeline and retrieval still function end-to-end. The fallback
is logged loudly — it is a degraded mode, not a silent swap.
"""
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import EMBEDDING_MODEL_NAME, VECTOR_STORE_DIR

_TFIDF_VECTORIZER_PATH = VECTOR_STORE_DIR / "tfidf_fallback_vectorizer.joblib"


class EmbeddingBackend:
    """Wraps whichever embedding backend is actually available."""

    def __init__(self):
        self.mode = None
        self._st_model = None
        self._tfidf = None
        self._load_backend()

    def _load_backend(self):
        try:
            from sentence_transformers import SentenceTransformer
            self._st_model = SentenceTransformer(EMBEDDING_MODEL_NAME)
            self.mode = "sentence-transformers"
        except Exception as exc:  # noqa: BLE001 - intentionally broad, this is a feature-detect
            warnings.warn(
                f"sentence-transformers unavailable ({exc}); falling back to "
                f"TF-IDF embeddings. Install `sentence-transformers` and "
                f"`torch` per requirements.txt for full semantic search quality.",
                RuntimeWarning,
            )
            self.mode = "tfidf-fallback"

    def fit_fallback(self, corpus: list[str]):
        """Only used in tfidf-fallback mode: fit vectorizer on the full KB corpus."""
        if self.mode != "tfidf-fallback":
            return
        from sklearn.feature_extraction.text import TfidfVectorizer
        import joblib
        self._tfidf = TfidfVectorizer(max_features=8192, ngram_range=(1, 2))
        self._tfidf.fit(corpus)
        joblib.dump(self._tfidf, _TFIDF_VECTORIZER_PATH)

    def load_fallback(self):
        if self.mode != "tfidf-fallback":
            return
        import joblib
        if _TFIDF_VECTORIZER_PATH.exists():
            self._tfidf = joblib.load(_TFIDF_VECTORIZER_PATH)

    def encode(self, texts: list[str]) -> np.ndarray:
        """Return a (n_texts, dim) float32 array of embeddings."""
        if self.mode == "sentence-transformers":
            vectors = self._st_model.encode(
                texts, show_progress_bar=False, convert_to_numpy=True,
                normalize_embeddings=True,
            )
            return vectors.astype("float32")

        # tfidf-fallback
        if self._tfidf is None:
            self.load_fallback()
        if self._tfidf is None:
            raise RuntimeError(
                "TF-IDF fallback vectorizer not fitted yet. Run ingestion first."
            )
        matrix = self._tfidf.transform(texts)
        dense = matrix.toarray().astype("float32")
        # L2-normalize so cosine similarity == dot product, matching the
        # sentence-transformers path's normalized embeddings.
        norms = np.linalg.norm(dense, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        return dense / norms


_backend_singleton: EmbeddingBackend | None = None


def get_embedding_backend() -> EmbeddingBackend:
    global _backend_singleton
    if _backend_singleton is None:
        _backend_singleton = EmbeddingBackend()
    return _backend_singleton


if __name__ == "__main__":
    backend = get_embedding_backend()
    print(f"Embedding backend mode: {backend.mode}")
    if backend.mode == "tfidf-fallback":
        backend.fit_fallback(["theft of movable property", "murder with intention"])
    vecs = backend.encode(["What happens if someone steals my bike?"])
    print("Vector shape:", vecs.shape)
