"""
LexAI backend entrypoint.

Run with:
    uvicorn main:app --reload

On first startup (no FAISS/vector index found), automatically runs the
full ingestion pipeline (PDF extraction -> chunking -> embeddings -> index)
so no manual preprocessing step is required.
"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

sys.path.append(str(Path(__file__).resolve().parent))

from api import chat, crime, health, history, search
from database.engine import init_db
from rag.ingest import run_ingestion


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[startup] Initializing database...")
    init_db()

    print("[startup] Checking knowledge base index...")
    result = run_ingestion(force=False)
    print(f"[startup] Knowledge base ready: {result}")

    yield
    # (no teardown needed — SQLite connections are per-request)


app = FastAPI(
    title="LexAI — Intelligent AI Legal Assistant",
    description="AI legal assistant for Indian law: chatbot, crime analysis, "
                 "legal search, and recommendations, grounded in the BNS, "
                 "BNSS, and BSA via retrieval-augmented generation.",
    version="0.1.0",
    lifespan=lifespan,
)

# Vite's default dev server port; adjust/extend for production origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(chat.router)
app.include_router(crime.router)
app.include_router(search.router)
app.include_router(history.router)
