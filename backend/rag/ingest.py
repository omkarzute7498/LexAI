"""
Orchestrates the full auto-ingestion pipeline:
  1. Extract text from the source PDFs (BNS, BNSS, BSA)
  2. Chunk each section into RAG-sized windows
  3. Embed every chunk
  4. Build and persist the vector index + metadata

This is designed to run automatically on first backend startup if no index
is found (see main.py's startup event), and can also be run standalone:

    python -m rag.ingest
"""
import sys
import time
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import FAISS_METADATA_PATH
from rag.chunker import build_all_chunks
from rag.embeddings import get_embedding_backend
from rag.faiss_index import get_vector_index


def run_ingestion(force: bool = False) -> dict:
    """
    Runs the full pipeline. If an index already exists and force=False,
    skips rebuilding and returns immediately (idempotent startup check).
    """
    index = get_vector_index()

    if not force and index.exists():
        index.load()
        return {
            "status": "already_ingested",
            "chunks": len(index.metadata),
            "backend": index.mode,
        }

    start = time.time()

    print("[ingest] Extracting and chunking source PDFs...")
    chunks = build_all_chunks()
    if not chunks:
        return {
            "status": "error",
            "message": (
                "No text extracted. Ensure the official PDFs (BNS, BNSS, BSA) "
                "are present in backend/knowledge_base/source_pdfs/."
            ),
        }

    texts = [c.text for c in chunks]
    metadata = [c.to_dict() for c in chunks]

    print(f"[ingest] {len(chunks)} chunks ready. Loading embedding backend...")
    embedder = get_embedding_backend()

    if embedder.mode == "tfidf-fallback":
        print("[ingest] Fitting TF-IDF fallback vectorizer on full corpus...")
        embedder.fit_fallback(texts)

    print(f"[ingest] Encoding {len(texts)} chunks (backend={embedder.mode})...")
    vectors = embedder.encode(texts)

    print(f"[ingest] Building vector index (backend={index.mode})...")
    index.build(vectors, metadata)
    index.save()

    elapsed = time.time() - start
    print(f"[ingest] Done in {elapsed:.1f}s. Index saved to {FAISS_METADATA_PATH.parent}")

    return {
        "status": "ingested",
        "chunks": len(chunks),
        "embedding_backend": embedder.mode,
        "index_backend": index.mode,
        "seconds": round(elapsed, 1),
    }


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Rebuild even if index exists")
    args = parser.parse_args()
    result = run_ingestion(force=args.force)
    print(result)
