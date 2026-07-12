"""
Vector index for the legal knowledge base.

Primary path: FAISS (IndexFlatIP over normalized vectors == cosine similarity).
Fallback path: scikit-learn NearestNeighbors with cosine metric, if the
`faiss` package is not installed in the current environment.

Both paths persist to backend/vector_store/ and expose the same
`search(query_vector, top_k)` interface so the rest of the app never needs
to know which backend is active.
"""
import json
import pickle
import sys
import warnings
from pathlib import Path

import numpy as np

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import FAISS_INDEX_PATH, FAISS_METADATA_PATH, VECTOR_STORE_DIR

_SKLEARN_FALLBACK_PATH = VECTOR_STORE_DIR / "sklearn_nn_fallback.pkl"


class VectorIndex:
    def __init__(self):
        self.mode = None
        self._faiss_index = None
        self._sklearn_nn = None
        self._vectors = None  # only kept for sklearn fallback
        self.metadata: list[dict] = []
        self._detect_backend()

    def _detect_backend(self):
        try:
            import faiss  # noqa: F401
            self.mode = "faiss"
        except Exception as exc:  # noqa: BLE001
            warnings.warn(
                f"faiss unavailable ({exc}); falling back to scikit-learn "
                f"NearestNeighbors for vector search. Install `faiss-cpu` "
                f"per requirements.txt for production-grade ANN search.",
                RuntimeWarning,
            )
            self.mode = "sklearn-fallback"

    def build(self, vectors: np.ndarray, metadata: list[dict]):
        """Build a fresh index from (n, dim) vectors and parallel metadata."""
        self.metadata = metadata

        if self.mode == "faiss":
            import faiss
            dim = vectors.shape[1]
            index = faiss.IndexFlatIP(dim)  # inner product on normalized vecs = cosine
            index.add(vectors)
            self._faiss_index = index
        else:
            from sklearn.neighbors import NearestNeighbors
            nn = NearestNeighbors(n_neighbors=min(20, len(vectors)), metric="cosine")
            nn.fit(vectors)
            self._sklearn_nn = nn
            self._vectors = vectors

    def save(self):
        VECTOR_STORE_DIR.mkdir(parents=True, exist_ok=True)
        with open(FAISS_METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, ensure_ascii=False, indent=2)

        if self.mode == "faiss":
            import faiss
            faiss.write_index(self._faiss_index, str(FAISS_INDEX_PATH))
        else:
            with open(_SKLEARN_FALLBACK_PATH, "wb") as f:
                pickle.dump({"nn": self._sklearn_nn, "vectors": self._vectors}, f)

    def load(self) -> bool:
        """Returns True if an existing index was found and loaded."""
        if not FAISS_METADATA_PATH.exists():
            return False
        with open(FAISS_METADATA_PATH, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        if self.mode == "faiss":
            if not FAISS_INDEX_PATH.exists():
                return False
            import faiss
            self._faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))
        else:
            if not _SKLEARN_FALLBACK_PATH.exists():
                return False
            with open(_SKLEARN_FALLBACK_PATH, "rb") as f:
                data = pickle.load(f)
            self._sklearn_nn = data["nn"]
            self._vectors = data["vectors"]
        return True

    def exists(self) -> bool:
        if self.mode == "faiss":
            return FAISS_INDEX_PATH.exists() and FAISS_METADATA_PATH.exists()
        return _SKLEARN_FALLBACK_PATH.exists() and FAISS_METADATA_PATH.exists()

    def search(self, query_vector: np.ndarray, top_k: int = 5) -> list[dict]:
        """query_vector: shape (1, dim). Returns metadata dicts with a `score` field."""
        if self.mode == "faiss":
            scores, indices = self._faiss_index.search(query_vector, top_k)
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:
                    continue
                item = dict(self.metadata[idx])
                item["score"] = float(score)
                results.append(item)
            return results
        else:
            k = min(top_k, len(self.metadata))
            distances, indices = self._sklearn_nn.kneighbors(query_vector, n_neighbors=k)
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                item = dict(self.metadata[idx])
                item["score"] = float(1 - dist)  # cosine distance -> similarity
                results.append(item)
            return results


_index_singleton: VectorIndex | None = None


def get_vector_index() -> VectorIndex:
    global _index_singleton
    if _index_singleton is None:
        _index_singleton = VectorIndex()
    return _index_singleton
