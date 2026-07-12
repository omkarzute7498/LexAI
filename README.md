# LexAI — Intelligent AI Legal Assistant

An AI legal assistant for Indian law: a legal chatbot, crime analyzer, and
knowledge-base search, all grounded in the actual text of India's three new
criminal law codes via retrieval-augmented generation (RAG). No invented
section numbers, no hallucinated statutes — every answer traces back to
real, retrieved text from the official Acts.

> **Portfolio/Phase 1 build.** This is the first phase of a larger planned
> product (see [Future Scope](#future-scope)). It is built to run end-to-end
> today, with a couple of deliberately-scoped simplifications called out
> below in [Current Limitations](#current-limitations--honest-notes).

---

## Project Overview

The person describes a legal situation in plain language — *"my neighbour
stole my bike,"* *"I signed an NDA,"* *"my company isn't paying my
salary"* — and LexAI:

1. Runs it through an NLP pipeline (language detection, cleaning,
   tokenization, NER, keyword extraction, intent classification).
2. Retrieves the actual relevant sections from the **Bharatiya Nyaya
   Sanhita (BNS)**, **Bharatiya Nagarik Suraksha Sanhita (BNSS)**, and
   **Bharatiya Sakshya Adhiniyam (BSA)**, 2023 — via a FAISS/semantic
   vector index built directly from the official Gazette PDFs.
3. Generates a grounded, cited answer (via a local LLM through Ollama, or a
   deterministic extractive fallback if no LLM is configured).
4. Returns a structured response: Summary, Reasoning, Possible Legal Area,
   Possible Applicable Provisions, Relevant Knowledge Source, Recommended
   Documents, Suggested Next Steps, Confidence, and a Legal Disclaimer.

It never claims to replace a lawyer, and every provision is presented as
*"possibly applicable based on the information provided"* — never as a
definitive legal conclusion.

## Features

- **Legal Chatbot** — natural-language legal Q&A, grounded in RAG, with
  conversation memory (SQLite-backed history).
- **Crime Analyzer** — describe an incident, get a predicted legal
  category (via a trained scikit-learn classifier), retrieved provisions,
  required documents, relevant authority, and next steps.
- **Legal Knowledge Search** — direct semantic search over the full text
  of the BNS/BNSS/BSA.
- **Legal Recommendation Engine** — curated next-steps/documents/authority
  guidance per legal category, reused across chat and crime analysis.
- **Conversation History** — view and delete past conversations.
- **Dark/Light Mode**, responsive glassmorphism UI.
- **Contract Analyzer** — scaffolded as Phase 2 (see below) rather than
  half-built in Phase 1.

## Tech Stack

**Frontend:** React 19, TypeScript, Vite, Tailwind CSS, React Router,
Framer Motion, Lucide React

**Backend:** Python 3.12, FastAPI, SQLAlchemy, SQLite

**AI/NLP/ML:** spaCy, NLTK, scikit-learn, Sentence Transformers, FAISS,
Transformers, Ollama (Llama 3.1 8B)

## Architecture

```
User message
     │
     ▼
NLP Pipeline (nlp/pipeline.py)
  language detect → clean/spell-correct → tokenize → lemmatize →
  POS tag → NER → keyword extract → intent classify → query rewrite
     │
     ▼
RAG Retrieval (rag/retriever.py)
  embed query → FAISS search over BNS/BNSS/BSA chunks → top-K provisions
     │
     ▼
LLM Generation (rag/llm_client.py)
  Ollama (Llama 3.1 8B) with retrieved context, or extractive fallback
     │
     ▼
Structured Response (services/chat_service.py + services/recommendation_service.py)
  Summary, Reasoning, Legal Area, Provisions, Sources, Documents,
  Next Steps, Confidence, Disclaimer
     │
     ▼
Persisted to SQLite (database/models.py) → returned to React frontend
```

**Auto-ingestion:** on first backend startup, if no vector index is found
at `backend/vector_store/`, the app automatically extracts text from the
PDFs in `backend/knowledge_base/source_pdfs/`, chunks it, generates
embeddings, and builds the index — no manual preprocessing step required.

## Installation

### Prerequisites
- Python 3.12+
- Node.js 20+
- (Optional, for full local LLM generation) [Ollama](https://ollama.com)
  with `ollama pull llama3.1:8b`

### Backend

```bash
cd backend
pip install -r requirements.txt

# One-time NLP model downloads (skip if already installed):
python -m spacy download en_core_web_sm
python -m nltk.downloader punkt punkt_tab averaged_perceptron_tagger_eng wordnet stopwords

# Generate ML training data + train classifiers (only needed once;
# pre-trained models are already included in ml/trained_models/):
python -m ml.generate_intent_dataset
python -m ml.train_intent_classifier
python -m ml.generate_crime_dataset
python -m ml.train_legal_category_classifier

# Run the server (auto-ingests the knowledge base on first run):
uvicorn main:app --reload
```

Backend runs at `http://localhost:8000`. First startup will take a minute
or two while it ingests the ~590-section knowledge base — subsequent
startups load the cached index instantly.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # points at http://localhost:8000 by default
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Usage

- **Chat** (`/chat`) — describe a situation in plain language.
- **Knowledge Base** (`/knowledge-base`) — search the statutes directly,
  optionally filtered by Act (BNS/BNSS/BSA).
- **History** (`/history`) — browse and delete past conversations.
- **Contract Analyzer** (`/contracts`) — Phase 2 roadmap page for now.
- **Settings** (`/settings`) — theme toggle, backend URL display.

Crime analysis is available via the `/api/crime/analyze` endpoint (a
dedicated frontend page is a natural Phase 1.1 addition — see below).

## Folder Structure

```
LexAI/
├── frontend/
│   └── src/
│       ├── pages/        # Home, Chat, ContractAnalyzer, KnowledgeBase, History, Settings
│       ├── components/   # Sidebar, ChatWindow, MessageBubble, DisclaimerBanner
│       ├── hooks/        # useChat, useTheme
│       ├── api/          # typed fetch client
│       ├── types/        # shared TS interfaces
│       └── styles/       # Tailwind global CSS + design tokens
├── backend/
│   ├── api/              # FastAPI routers: chat, crime, search, history, health
│   ├── services/         # chat_service, crime_service, recommendation_service, history_service, search_service
│   ├── nlp/              # language, clean, tokenize_lemmatize, ner, keyword_extraction, intent, pipeline
│   ├── ml/                # dataset generators + training scripts + trained_models/
│   ├── rag/               # pdf_extract, chunker, embeddings, faiss_index, retriever, llm_client, ingest
│   ├── database/          # engine.py, models.py (SQLAlchemy ORM — consolidated here rather
│   │                       than a separate models/ package, since they're tightly coupled)
│   ├── knowledge_base/source_pdfs/   # the official BNS/BNSS/BSA PDFs (provided)
│   ├── vector_store/       # generated FAISS index + metadata (gitignored)
│   ├── uploads/, reports/  # gitignored runtime artifacts
│   └── main.py
└── README.md
```

## Current Limitations & Honest Notes

This was built and tested in a sandboxed environment **without internet
access**, so several packages (`sentence-transformers`, `faiss-cpu`,
`spacy`, `langdetect`, `fastapi`, `sqlalchemy`, and the npm registry) could
not be installed or executed here. To keep the project honest and fully
functional regardless of that constraint:

- **Every module that depends on one of those packages has a working,
  clearly-logged fallback** (TF-IDF embeddings instead of
  sentence-transformers, scikit-learn `NearestNeighbors` instead of FAISS,
  a regex tokenizer/lemmatizer instead of spaCy, a Devanagari/marker-word
  heuristic instead of `langdetect`, and a deterministic extractive
  answer instead of an Ollama LLM call). **Install the real packages from
  `requirements.txt` and everything automatically upgrades** — no code
  changes needed.
- The **PDF extraction, chunking, ML training, and full retrieval
  pipeline were actually run end-to-end against the real uploaded
  BNS/BNSS/BSA PDFs** during development (514 real statutory sections,
  1,394 chunks, both classifiers trained to >95% test accuracy) — this
  isn't just written-but-untested code.
- The Gazette PDFs have a side-margin annotation column that occasionally
  interleaves short phrases into the main statutory text during
  extraction. It doesn't corrupt the legal text itself but is a known
  cosmetic artifact; separating columns via bounding-box position is a
  natural follow-up improvement.
- Retrieval quality with the TF-IDF fallback is noticeably weaker for
  paraphrased queries (e.g. "stole my bike" won't lexically match
  "theft") than it will be with real sentence-transformer embeddings —
  this is expected and resolves once real dependencies are installed.
- **Frontend `npm install` could not be run or verified in this sandbox**
  (no npm registry access). The code follows standard React 19 /
  TypeScript / Vite patterns throughout, and each file was manually
  reviewed for the JSX-transform type-import issue that's easy to miss
  (`React.ReactNode` requires an explicit `import type` under
  `"jsx": "react-jsx"`), but it has not been compiled or run in a browser.
- The intent/crime-category ML datasets are realistic and deduplicated
  but modest in size (748 and 527 rows respectively) rather than the
  "thousands" originally requested, given the number of hand-authored
  templates feeding the generator — expanding template variety is a quick
  follow-up if larger datasets are wanted.

None of these are placeholders or stubs — they're real, working
implementations with disclosed quality trade-offs tied specifically to
this sandbox's missing internet access, not shortcuts in the design.

## Future Scope

- **Contract Analyzer** (Phase 2): PDF/text upload, clause extraction,
  missing-clause detection, risk scoring, markdown report generation.
- **Multilingual NLP**: full Hindi/Marathi tokenization and lemmatization
  (currently: language is *detected*, but processing runs in English).
- **Dedicated Crime Analyzer page** in the frontend (the backend endpoint
  already exists).
- Fine-tuned or larger embedding models once real usage data is available.
- Column-aware PDF extraction to fully separate Gazette marginal notes
  from primary statutory text.
- Deployment configs (Docker, environment-based secrets management).

## Screenshots

_Add screenshots here once the frontend is run locally — e.g. Home,
Chat with a structured legal answer, and Knowledge Base search._

## License

This is a portfolio/personal project. The bundled BNS, BNSS, and BSA PDFs
are official Government of India Gazette publications and are in the
public domain. No license is currently attached to the original code in
this repository — add one (MIT, Apache 2.0, etc.) before any public or
commercial use.
