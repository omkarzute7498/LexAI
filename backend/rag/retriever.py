"""
Retrieval layer: turns a natural-language query into the top-K most
relevant statutory chunks from the ingested knowledge base.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RETRIEVAL_TOP_K
from rag.embeddings import get_embedding_backend
from rag.faiss_index import get_vector_index


class Retriever:
    def __init__(self):
        self._embedder = get_embedding_backend()
        self._index = get_vector_index()
        self._ready = False

    def _ensure_loaded(self):
        if self._ready:
            return
        if not self._index.metadata:
            loaded = self._index.load()
            if not loaded:
                raise RuntimeError(
                    "Knowledge base index not found. Run `python -m rag.ingest` first."
                )
        if self._embedder.mode == "tfidf-fallback":
            self._embedder.load_fallback()
        self._ready = True

    def retrieve(self, query: str, top_k: int = RETRIEVAL_TOP_K) -> list[dict]:
        self._ensure_loaded()
        query_vector = self._embedder.encode([query])
        return self._index.search(query_vector, top_k=top_k)


_retriever_singleton: Retriever | None = None


def get_retriever() -> Retriever:
    global _retriever_singleton
    if _retriever_singleton is None:
        _retriever_singleton = Retriever()
    return _retriever_singleton


if __name__ == "__main__":
    retriever = get_retriever()
    test_queries = [
        "my neighbour stole my bike",
        "what is the punishment for theft",
        "confession made to a police officer",
        "someone cheated me online",
    ]
    for q in test_queries:
        print(f"\n=== Query: {q} ===")
        results = retriever.retrieve(q, top_k=3)
        for r in results:
            print(f"  [{r['act_code']} Sec {r['section_number']}] score={r['score']:.3f}")
            print(f"    {r['text'][:150]}...")
