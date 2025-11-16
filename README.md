# UtopiaHire

UtopiaHire is a privacy-first, AI-assisted career platform designed for early-career talent across emerging markets. This repository contains the FastAPI backend and React + Vite frontend required to develop, test, and deploy the platform locally.

## Platform Overview

- **Modules**: Resume Reviewer, Job Matcher, AI Interviewer, Footprint Scanner, Career Insights, Saved Jobs, Profile settings, Health monitoring.
- **Principles**: Works on consumer hardware, explainable scoring, responsive UI, open-source friendly stack, optional lightweight model integrations via environment variables.

## Prerequisites

- Python 3.12+
- Node.js 18+
- npm 9+

## Backend Setup

1. Create a virtual environment and install dependencies:

   ```powershell
   cd backend
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Configure environment variables:

   ```powershell
   copy .env.example .env
   ```

   Update `.env` as needed. Defaults use SQLite with async drivers.

3. Run database migrations:

   ```powershell
   alembic upgrade head
   ```

4. Start the FastAPI server with Uvicorn (h11 HTTP implementation):

   ```powershell
   python start_backend.py
   ```

   The API is available at `http://localhost:8001/api`.

5. Execute backend tests:

   ```powershell
   pytest
   ```

## Frontend Setup

1. Install dependencies:

   ```powershell
   cd ..\frontend
   npm install
   ```

2. Create a local environment file:

   ```powershell
   copy .env.example .env
   ```

   Set `VITE_API_BASE_URL=http://localhost:8001/api` (or your deployed backend URL).

3. Start the development server:

   ```powershell
   npm run dev
   ```

   The UI runs on `http://localhost:5173` by default.

4. Build or lint when required:

   ```powershell
   npm run build
   npm run lint
   ```

## Docker Compose (Optional)

Use the provided `docker-compose.yml` to run the backend, frontend, and an optional Postgres service. Update environment variables in `docker-compose.yml` before running:

```powershell
docker compose up --build
```

## AI Workspace (Local Ollama + RAG)

This repo includes an optional local-first AI workspace under `ai/` that powers RAG-style features via Ollama. It runs independently from the backend environment so you can keep AI deps isolated.

### Quickstart

1. **Create and activate the AI virtual environment** (Windows PowerShell):

   ```powershell
   python -m venv ai\.venv
   ai\.venv\Scripts\Activate.ps1
   pip install -U pip
   pip install -r ai\requirements.txt
   Copy-Item ai\.env.ai.example ai\.env.ai -Force
   ```

2. **Ensure Ollama is running** and pull the required models (do once):

   ```powershell
   ollama pull llama3.1:8b-instruct
   ollama pull nomic-embed-text
   ```

   If Ollama is not installed, download it from https://ollama.ai

3. **Run AI CLI commands** (from the `ai/` directory):

   ```powershell
   # Check Ollama connectivity
   python start_ai.py health

   # Build the search index
   python start_ai.py index

   # Search indexed documents
   python start_ai.py search "Python engineer skills"
   python start_ai.py search "React developer" --top-k 3

   # Generate an AI answer with citations
   python start_ai.py answer "What skills should a full-stack engineer have?"

   # Show the sample corpus that will be indexed
   python start_ai.py corpus
   ```

### Backend Integration

The backend exposes AI endpoints when Ollama is available:

```powershell
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Activate backend venv and start server
cd backend
.venv\Scripts\Activate.ps1
python start_backend.py

# Terminal 3: Make AI requests (from root)
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/index' -Method POST | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/answer' -Method POST -Body (@{ query='React UI skills?' } | ConvertTo-Json) -ContentType 'application/json' | ConvertTo-Json -Depth 5
```

### Configuration

Edit `ai/.env.ai` to customize:

- `OLLAMA_HOST`: Ollama server URL (default: `http://localhost:11434`)
- `MODEL`: LLM model name (default: `llama3.1:8b-instruct`)
- `EMBEDDING_MODEL`: Embedding model (default: `nomic-embed-text`)

### Architecture

- **Vector Store** (`ai/vector_store.py`): Persistent numpy-based index with defensive imports preventing stale module state on reload
- **Answer Pipeline** (`ai/pipelines/answer.py`): RAG orchestration with robust Ollama response parsing and citation extraction
- **Retrieval** (`ai/pipelines/retrieval.py`): Corpus loading and semantic search via embeddings
- **Clients** (`ai/clients.py`): Ollama HTTP wrapper with chat and embed methods
- **CLI** (`ai/start_ai.py`): Standalone command-line interface for indexing/search/answer operations

For more details, see `ai/README.md` and `docs/ai-workspace-blueprint.md`.

## Tests & Quality

- `pytest` covers key backend flows: health, auth, resume analysis, job matcher, interview scoring, AI endpoints.
- ESLint + Prettier keep the frontend consistent (`npm run lint`).
- Manual QA checklist is documented in `docs/manual_qa.md` and summarised below:
  - Register and login flows
  - Resume upload and review feedback
  - Job matching interactions
  - Interview session start (with countdown timer), answer submission, transcript review, AI critique rendering
  - Profile updates and saved job CRUD
  - AI search and answer generation (when Ollama is available)

## Environment Variables

| Name                 | Location | Description                                              |
| -------------------- | -------- | -------------------------------------------------------- |
| `DATABASE_URL`       | backend  | SQLAlchemy connection string (SQLite default).           |
| `JWT_SECRET_KEY`     | backend  | Secret for signing JWT tokens (HS256).                   |
| `JWT_EXPIRE_MINUTES` | backend  | Access token expiry in minutes.                          |
| `OLLAMA_URL`         | backend  | Optional HTTP endpoint for Ollama/vLLM integration.      |
| `ENABLE_SSE`         | backend  | Enable `/api/interview/stream` SSE endpoint when `true`. |
| `VITE_API_BASE_URL`  | frontend | Base URL for API requests.                               |
| `OLLAMA_HOST`        | ai/      | Ollama server URL (default: `http://localhost:11434`).   |
| `MODEL`              | ai/      | LLM model name (default: `llama3.1:8b-instruct`).        |
| `EMBEDDING_MODEL`    | ai/      | Embedding model (default: `nomic-embed-text`).           |

## Repository Structure

```
backend/    FastAPI application, Alembic migrations, tests
frontend/   Vite + React application with Tailwind CSS
ai/         Local-first RAG workspace with Ollama integration
docs/       Architecture overview, workflows, sample outputs, rebuild prompt
```

## AI Workspace (Local + Ollama)

This repo includes an optional local-first AI workspace under `ai/` that powers simple RAG-style features via Ollama. It runs independently from the backend environment so you can keep AI deps isolated.

- Read the blueprint: `docs/ai-workspace-blueprint.md`
- Quickstart and commands: `ai/README.md`

Minimum steps (Windows PowerShell):

```powershell
# 1) Create AI venv and install deps
python -m venv ai\.venv
ai\.venv\Scripts\Activate.ps1
pip install -U pip
pip install -r ai\requirements.txt
Copy-Item ai\.env.ai.example ai\.env.ai -Force

# 2) Ensure Ollama is running and pull models once
ollama pull llama3.1:8b-instruct
ollama pull nomic-embed-text

# 3) Start backend in another terminal
$env:DATABASE_URL = 'sqlite+aiosqlite:///./backend/utopiahire.db'
python backend\start_backend.py

# 4) Build a sample index and ask a question
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/index' -Method POST | ConvertTo-Json -Depth 5
Invoke-RestMethod -Uri 'http://localhost:8001/api/ai/answer' -Method POST -Body (@{ query='React UI engineer skills?' } | ConvertTo-Json) -ContentType 'application/json' | ConvertTo-Json -Depth 5
```

Notes

- The backend doesn’t require AI packages to start; AI deps are only needed when you call the AI endpoints.
- The AI workspace uses `.env.ai` and the `OLLAMA_HOST` variable (defaults to `http://localhost:11434`).

## Notes

- The backend doesn't require AI packages to start; AI deps are only needed when you call the AI endpoints.
- The AI workspace uses its own virtual environment (`ai/.venv`) to isolate dependencies.
- All AI operations are local-first with no cloud calls; Ollama must be running on the configured host.

## Manual QA Summary

1. Register a new account, confirm automatic login.
2. Upload a sample resume and verify scoring + tips.
3. Match jobs with at least three skills and review detailed results.
4. Start a mock interview, confirm countdown timer, submit an answer, and review detailed AI critique (overall score, criteria breakdown, strengths, weaknesses, actionable tips, suggested answer).
5. Update profile fields, save jobs, and confirm CRUD actions.
6. Verify `/api/health` reports `healthy` with realistic uptime.
7. (Optional) Run `python start_ai.py health` to verify Ollama, then test `index`, `search`, and `answer` commands.

## Next Steps

- Review `UTOPIAHIRE_GUIDE.md` for architecture decisions and future roadmap.
- Use `start.sh` or `start.bat` to launch both services in development.
- Integrate external inference endpoints by setting `OLLAMA_URL` when available.
