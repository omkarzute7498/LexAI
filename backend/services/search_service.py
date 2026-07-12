"""
Powers the standalone Knowledge Base search page — direct semantic search
over the ingested BNS/BNSS/BSA text, without the chat/RAG-answer layer on top.
"""
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from config import RETRIEVAL_TOP_K
from rag.retriever import get_retriever


def search_knowledge_base(query: str, top_k: int = RETRIEVAL_TOP_K, act_filter: str | None = None) -> list[dict]:
    retriever = get_retriever()
    # Over-fetch when filtering by act so we still return top_k after filtering.
    fetch_k = top_k * 4 if act_filter else top_k
    results = retriever.retrieve(query, top_k=fetch_k)

    if act_filter:
        results = [r for r in results if r["act_code"] == act_filter]

    return results[:top_k]
