import sys
from pathlib import Path

from fastapi import APIRouter, Query

sys.path.append(str(Path(__file__).resolve().parent.parent))
from services.search_service import search_knowledge_base

router = APIRouter(prefix="/api/search", tags=["knowledge-search"])


@router.get("")
def search(q: str = Query(..., min_length=1), act: str | None = None, top_k: int = 5):
    results = search_knowledge_base(q, top_k=top_k, act_filter=act)
    return {"query": q, "results": results}
