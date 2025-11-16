# AI Workspace Blueprint (Local-first, Ollama, Prompt Engineering + Deterministic Logic + Retrieval)

Last updated: 2025-10-21

This blueprint outlines how to add a local-first AI capability to this project using Ollama for inference, rigorous prompt engineering, deterministic logic for reliability, and lightweight retrieval over your app’s data. It’s tailored to Windows + PowerShell and integrates cleanly with the existing FastAPI backend and React frontend.

---

## Goals and Constraints

- Local-first by default: use Ollama for LLMs and embeddings during development; optionally enable cloud providers later.
- Deterministic and testable: keep core reasoning in explicit code paths; use the LLM mainly for generation and classification guided by strict prompts.
- Retrieval-augmented: ground answers in app data (resumes, saved jobs, job descriptions, analytics) using a simple, local vector index.
- Safe, private, and reversible: data stays on-device in dev; no training; easy teardown; minimal dependencies.

Success criteria

- Queries answerable with references to local data where applicable
- Repeatable outputs for the same inputs (within acceptable temperature bounds)
- Compact, independently testable modules (parsers, validators, rankers)
- A small evaluation harness with gold examples and scoring

---

## Architecture at a Glance

- Frontend (React + Vite): calls new API endpoints for AI actions; shows streaming responses (optional SSE) and citations.
- Backend (FastAPI): adds an `ai/` service layer to:
  - Call Ollama for chat/completions and embeddings
  - Maintain a small local vector index (Numpy brute-force or Annoy) persisted alongside SQLite
  - Host simple endpoints: index, ask, stream
- Data sources:
  - `backend/app/models`: user, resume, saved jobs, analytics
  - Files: resumes or text assets users upload
- Models (local dev):
  - Chat: `llama3.1:8b-instruct` or `mistral:7b`
  - Embeddings: `nomic-embed-text`
- Optional production models: OpenAI `gpt-4o-mini` and `text-embedding-3-small`

---

## Folder Structure (proposed)

- ai/
  - pipelines/
    - retrieval.py (ingest, chunk, embed, index)
    - answer.py (RAG orchestration + deterministic checks)
  - evals/
    - examples.jsonl (gold questions + references)
    - scorer.py (exact/regex/semantic; reject rate, citation coverage)
  - prompts/
    - system.md (global rules)
    - answer_rag.md (RAG template)
    - classify.md (classification template)
  - settings.py (.env.ai parser)
  - clients.py (Ollama + optional OpenAI client)
  - vector_store.py (Numpy/Annoy brute-force cosine with simple persistence)
  - README.md (quickstart)

Note: This repo keeps backend and frontend unchanged; `ai/` is an auxiliary workspace you can call from the backend.

---

## Environment and Dependencies (Windows + PowerShell)

Prerequisites

- Python 3.11+ (3.12/3.13 also fine for this AI workspace)
- Ollama (Windows)

Recommended packages (ai/requirements.txt)

- ollama
- numpy
- scikit-learn (optional; for NearestNeighbors) or annoy (optional; for fast approximate search)
- pydantic
- python-dotenv
- httpx (for HTTP calls; used by ollama client under the hood)
- (optional) openai (for production fallback with OpenAI-compatible clients)

Environment variables (.env.ai)

- OLLAMA_HOST=http://localhost:11434
- AI_MODEL=llama3.1:8b-instruct
- EMBEDDING_MODEL=nomic-embed-text
- AI_TEMPERATURE=0.2
- AI_MAX_TOKENS=2048
- PROVIDER=openai (optional)
- OPENAI_API_KEY=... (optional)

---

## Install and Run (Dev)

1. Install Ollama (Windows)

- Use the official installer or Windows package manager:

```powershell
# Optional if you use winget
winget install Ollama.Ollama
```

2. Start Ollama service

```powershell
# Start the service (if not already running)
ollama serve
```

3. Pull local models

```powershell
ollama pull llama3.1:8b-instruct
ollama pull mistral:7b
ollama pull nomic-embed-text
```

4. Create AI workspace and virtual env

```powershell
# From repo root
New-Item -ItemType Directory -Force -Path ai | Out-Null
python -m venv ai\.venv
ai\.venv\Scripts\Activate.ps1
pip install -U pip
pip install ollama numpy pydantic python-dotenv
# Optionally: pip install scikit-learn or annoy
```

5. Create `.env.ai`

```powershell
@"
OLLAMA_HOST=http://localhost:11434
AI_MODEL=llama3.1:8b-instruct
EMBEDDING_MODEL=nomic-embed-text
AI_TEMPERATURE=0.2
AI_MAX_TOKENS=2048
"@ | Set-Content -Path ai\.env.ai -NoNewline
```

6. Smoke test Ollama from Python

```powershell
python - << 'PY'
import os
import json
from dotenv import load_dotenv
load_dotenv('ai/.env.ai')
import ollama
res = ollama.chat(model=os.getenv('AI_MODEL', 'llama3.1:8b-instruct'), messages=[{"role":"user","content":"Say hello in one short sentence."}])
print(json.dumps(res, indent=2)[:1000])
PY
```

If you see a JSON result with text content, you’re good.

---

## Environment isolation (important)

- Keep AI dependencies separate from backend dependencies. Use two virtual environments:
  - `ai/.venv` for AI (ollama, numpy, pydantic, python-dotenv)
  - `backend/.venv` for backend (FastAPI, SQLAlchemy, Alembic)
- Start the backend with its own interpreter to avoid version conflicts:
  - `backend\.venv\Scripts\python.exe backend\start_backend.py`
- Install backend deps in its interpreter to keep versions isolated:
  - `backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt`
- This avoids mismatches (e.g., httpx or pydantic versions) between the AI tooling and the backend server.

---

## Retrieval Strategy (Lightweight, Local)

- Scope: index small/medium data from the app: resume text, saved jobs, job descriptions, analytics summaries.
- Chunking: 300–600 tokens per chunk with 50–100 token overlap; store chunk text and metadata (source, ids, section).
- Embeddings: use `nomic-embed-text` via Ollama; store as `float32` arrays.
- Vector store: start simple with brute-force cosine similarity in Numpy for small datasets (<50k chunks). Persist to a `.npz` file alongside a JSON index of metadata. Upgrade later to Annoy or a dedicated vector DB (Qdrant/pgvector) as needed.

Index data model

- vectors.npz: dense matrix shape (N, D) of float32
- meta.jsonl: one JSON per line: {"id","source","type","ref","text","tokens"}
- config.json: embedding model name, dimension, created_at

Ingestion (pseudo)

- Fetch data via FastAPI DB session
- Normalize -> chunk -> embed -> persist

Query (RAG)

- Embed question -> cosine top-k -> build context window with citations -> call chat model with RAG prompt

### Real data ingestion plan

- Sources: resumes, jobs, saved_jobs, analytics summaries.
- Security: index only data visible to the authenticated user; include `user_id` in chunk metadata.
- Chunking rules:
  - Resumes: split by sections (Experience, Skills, Education), then by ~400 tokens with ~80 overlap.
  - Jobs: split by description sections (Responsibilities, Requirements) then by length as above.
- Metadata fields per chunk:
  - `{ id, type: resume|job|saved_job|analytics, user_id, source_ref, section, created_at }`
- Index lifecycle:
  - Refresh on meaningful updates (resume upload, new saved job) and optionally as a nightly job.
  - Deduplicate by hashing normalized text; cache embeddings to avoid recompute.

---

## Prompt Engineering Standards

Global system rules (system.md)

- Friendly, concise, cite sources as [#ref-id]
- If insufficient info: say so and propose what’s needed
- Never fabricate URLs or data; prefer “unknown”
- Keep answers within 6–12 sentences unless asked for longer
- Return JSON when asked, strictly matching schema

RAG answer template (answer_rag.md)

- Inputs: user_query, top_k_context (chunk text + refs), constraints
- Instructions:
  - First, summarize relevant facts from context only, with citations
  - Then answer the question; if external knowledge is used, mark it clearly
  - Provide a short, direct final answer

Classification template (classify.md)

- Inputs: item text, label set, definitions
- Output: JSON with label, confidence, rationale (<= 3 bullets)

Deterministic logic guardrails

- Schema validators for JSON outputs
- Hard caps on output length, section counts
- Heuristics for citation coverage (e.g., at least 2 citations when available)
- Validate that every bracketed citation like [id] maps to a returned citation id; append a warning otherwise.

---

## Deterministic Logic Toolkit

Keep logic that must be predictable outside the LLM:

- Parsing: extract fields (e.g., job attributes) with regex + structural rules
- Scoring/ranking: deterministic sort by weight
- Deduplication: fuzzy match thresholds (Levenshtein/Jaccard) with fixed cutoffs
- Safety: content filters, PII redaction before sending to LLM
- Validation: pydantic models for all AI I/O

Add unit tests for each function; keep the model prompt as thin as possible.

---

## Backend Integration (FastAPI)

New endpoints (example)

- POST /ai/index — build/update the local index from DB
- POST /ai/answer — body { query: string, top_k?: number } → { answer, citations: [{id, source, snippet}], used_model }
- GET /ai/stream — optional SSE for token streaming

### SSE streaming contract (optional)

- Endpoint: `GET /api/ai/stream?query=...&top_k=5`
- Events:
  - `event: token` `data: { "token": "..." }`
  - `event: done` `data: { "citations": [...], "used_model": "..." }`
  - `event: error` `data: { "message": "..." }`
- Server should flush after each token; client accumulates and stops on done or error.

Service wiring

- ai/clients.py — creates Ollama clients using .env.ai
- ai/pipelines/retrieval.py — ingest/index
- ai/pipelines/answer.py — RAG orchestration
- ai/vector_store.py — similarity search

Minimal contract (answer)

- Input: { query: str, user_id?: UUID }
- Output: { answer: str, citations: list, trace?: object }
- Errors: 400 for bad inputs, 503 if Ollama unavailable
- Success: JSON with non-empty answer OR a clear “insufficient information” message

### Request/response examples

POST /api/ai/answer

Request
{
"query": "What front-end skills are relevant for React UI work?",
"top_k": 5
}

Response
{
"answer": "Based on [job:2] and [resume:1], the key skills include React and Tailwind...",
"citations": [
{"id": "job:2", "score": 0.82, "snippet": "Frontend React developer with Tailwind...", "meta": {"type": "job"}},
{"id": "resume:1", "score": 0.77, "snippet": "Resume highlights: React, Tailwind...", "meta": {"type": "resume"}}
],
"used_model": "llama3.1:8b-instruct"
}

Security

- Only index data for the authenticated user
- Log prompts and metadata, but never store raw tokens long-term; allow opt-out

---

## Frontend Integration

- Add a simple Ask form on Insights or a dedicated AI panel
- Show streaming tokens (if enabled) and citations list; clickable to reveal the source snippet
- Handle errors gracefully: show connection issues, model missing, index empty
- Theme: reuse existing dark mode and notification components

---

## Evaluation and QA

Dataset

- Create `ai/evals/examples.jsonl` with 20–50 gold Q/A pairs grounded in project data
- Include challenging negatives and ambiguous queries

Metrics

- Exact/regex match for fields
- Semantic similarity (optional) for free text
- Citation coverage (% answers with >=1 reference)
- Refusal accuracy (doesn’t hallucinate when context is empty)

Harness

- `ai/evals/scorer.py` runs the examples, computes metrics, and prints a compact report
- Add refusal tests: with an empty index or irrelevant context, expect a refusal message with guidance.

Gates

- PASS if citation coverage >= 80%, refusal accuracy >= 95%, and no JSON schema violations

---

## Milestones

1. Setup (0.5–1 day)

- Install Ollama; pull models
- Create ai/ venv + requirements; `.env.ai`
- Add ai/ clients, settings

2. Retrieval (1–2 days)

- Ingest resume, saved jobs, job descriptions
- Chunk + embed + persist vectors(.npz) + meta(.jsonl)
- Similarity search endpoint (top-k)

3. RAG Answering (1–2 days)

- Prompts: system + answer_rag
- Deterministic validators and response schemas
- /ai/answer endpoint, return citations

4. Frontend integration (0.5–1 day)

- Ask UI + citations; optional streaming
- Error handling + toasts

5. Evaluation (0.5–1 day)

- Gold examples + scorer
- Iterate prompts and guardrails until gates pass

---

## Troubleshooting (Windows)

- PowerShell env vars must be set on their own line:

```powershell
$env:OLLAMA_HOST = 'http://localhost:11434'
$env:AI_MODEL = 'llama3.1:8b-instruct'
```

- Prefer `.env.ai` over inline env vars for repeatability
- If `ollama serve` port 11434 is in use, change OLLAMA_HOST accordingly
- If embeddings fail, confirm model exists: `ollama list` and `ollama pull nomic-embed-text`
- For large indexes, prefer Annoy or a vector DB (Qdrant/pgvector) instead of Numpy brute force

### Dependency conflicts and environment issues

- If backend errors with “email-validator is not installed”, install extras in the backend venv:
  - `backend\.venv\Scripts\python.exe -m pip install "pydantic[email]"`
- Keep venvs isolated (ai/.venv vs backend/.venv) and use their interpreters explicitly to avoid version drift (e.g., httpx, pydantic).
- If inline PowerShell env setting fails, set variables on separate lines instead of chaining.
- If Ollama connection fails, verify the service port:
  - `Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -Method GET`

---

## Optional: Production Considerations

- Switch provider to OpenAI with the OpenAI-compatible client if needed
- Use Postgres + pgvector or a managed vector DB
- Add caching for embeddings and model responses (Redis or in-DB)
- Structured logging, latency budgets, and tracing (OpenTelemetry)
- Feature flags to disable AI fully in regulated environments

### Governance and storage layout

- Store vector artifacts under `ai/index/`; for multi-user, namespace by user or tenant.
- Redact PII in prompts and logs; keep only metadata (hashes, lengths, timings) behind a debug flag.
- Provide a `DELETE /api/ai/index` to remove artifacts for opt-out and account deletion workflows.

---

## Performance and Tuning

Targets

- p50 answer latency < 1.5s for short queries on small corpora
- Memory footprint proportional to index size; predictable CPU usage; no GPU required for dev

Embeddings and indexing

- Use float32 vectors and persist with NumPy `.npz` for compactness.
- Normalize text (lowercase, collapse whitespace) before hashing to cache embeddings.
- Batch embeddings when ingesting many chunks to reduce overhead (if the client supports it).
- Keep top_k small (3–8) to control prompt size and latency.
- Switching threshold for ANN: if N > ~50k chunks, prefer Annoy or a vector DB; below that, brute-force is fine.
- Rough memory estimate: N × D × 4 bytes (e.g., 20k × 768 × 4 ≈ 60 MB).

Retrieval prompts

- Clamp context window to a fixed token budget; truncate least relevant chunks first.
- Add minimal instructions and references; avoid verbose boilerplate.

Model parameters

- Keep temperature low (0.1–0.3) for stable outputs.
- Constrain `num_predict` (max tokens) to balance speed and completeness.
- Prefer smaller local models for speed (e.g., 7–8B) in dev; switch to larger only when needed.

Concurrency and serving

- Uvicorn: scale workers with cores for CPU-bound sections if necessary (beware Windows reloader quirks).
- Set reasonable client/server timeouts (e.g., 15–30s) and handle cancellations.
- Stream tokens (SSE) when applicable to improve perceived latency.

Observability

- Log timing for: embedding, search, prompt build, LLM latency, total.
- Add counters for refusal rate, citation coverage, and JSON schema violations.
- Gate deployments on eval scores meeting minimum thresholds.

---

## Quick Try-It (Local)

1. Verify Ollama responds

```powershell
Invoke-RestMethod -Uri 'http://localhost:11434/api/tags' -Method GET | ConvertTo-Json -Depth 4
```

2. Quick embed + search (Python, ad-hoc)

```powershell
python - << 'PY'
import os, numpy as np, json
import ollama
from dotenv import load_dotenv
load_dotenv('ai/.env.ai')
texts = [
  ("job:1","Senior Python Engineer in Berlin"),
  ("job:2","Frontend React developer with Tailwind experience"),
  ("job:3","Data analyst SQL dashboards and KPIs")
]
embs = []
for _id, t in texts:
  r = ollama.embeddings(model=os.getenv('EMBEDDING_MODEL','nomic-embed-text'), prompt=t)
  embs.append((
    _id,
    np.array(r['embedding'], dtype=np.float32)
  ))
M = np.stack([e for _, e in embs])
q = "React UI engineer"
qr = ollama.embeddings(model=os.getenv('EMBEDDING_MODEL','nomic-embed-text'), prompt=q)
qv = np.array(qr['embedding'], dtype=np.float32)
# cosine similarity
sims = M @ qv / (np.linalg.norm(M, axis=1) * np.linalg.norm(qv) + 1e-9)
order = np.argsort(-sims)
print('Query:', q)
for i in order[:3]:
  print(texts[i][0], '->', texts[i][1], 'sim=', float(sims[i]))
PY
```

You should see the React role ranked near the top.

---

## Appendix

- Keep AI I/O schemas in pydantic models to enforce structure
- Keep temperature low (0.1–0.3) for consistency
- Log inputs/outputs (with redaction) behind a debug flag
- Refuse to answer outside scope rather than hallucinating
