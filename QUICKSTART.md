# Quick Start Guide - UtopiaHire AI Platform

This guide will get you up and running with the complete UtopiaHire platform including AI features in ~10 minutes.

## Prerequisites

- Python 3.12+
- Node.js 18+
- Ollama (download from https://ollama.ai)

## Option A: Quick Start (All Features)

### Terminal 1: Start Ollama (do once)

```powershell
# Download models first time:
ollama pull llama3.1:8b-instruct
ollama pull nomic-embed-text

# Start server:
ollama serve
# Output: Listening on 127.0.0.1:11434
```

### Terminal 2: Setup & Run Backend

```powershell
cd c:\workbensh\App\backend

# Create venv (first time only)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install deps (first time only)
pip install -r requirements.txt

# Run migrations (first time only)
alembic upgrade head

# Start server
python start_backend.py
# Output: Uvicorn running on http://127.0.0.1:8001
```

### Terminal 3: Setup & Run Frontend

```powershell
cd c:\workbensh\App\frontend

# Install deps (first time only)
npm install

# Start dev server
npm run dev
# Output: Local: http://localhost:5173
```

### Terminal 4: Test AI Features (Optional)

```powershell
cd c:\workbensh\App\ai

# Create venv (first time only)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Install deps (first time only)
pip install -r requirements.txt
Copy-Item .env.ai.example .env.ai -Force

# Build index
python start_ai.py index
# Output: Index built successfully with 3 documents

# Test search
python start_ai.py search "Python engineer"
# Output: Found 2 results with scores

# Test answer generation
python start_ai.py answer "What skills should a full-stack developer have?"
# Output: AI-generated answer with citations
```

## Option B: Backend Only (No AI)

If you don't want to install Ollama:

```powershell
cd c:\workbensh\App\backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
alembic upgrade head
python start_backend.py
```

API available at http://localhost:8001/api/health

## Option C: Frontend Only (Dev)

```powershell
cd c:\workbensh\App\frontend
npm install
npm run dev
```

Note: Features requiring backend will show errors until backend is running.

---

## Platform Features

### 1. Interview Practice

- **URL**: http://localhost:5173/interview
- **Features**:
  - Multiple-choice questions across roles/regions
  - Countdown timer (90s per question)
  - AI critique after each answer:
    - Overall score (0-100)
    - Detailed scoring (clarity, correctness, relevance, structure, examples)
    - Strengths & weaknesses
    - Actionable tips
    - Suggested answer
  - Progress sidebar tracking
  - Transcript with full history

### 2. Resume Reviewer

- **URL**: http://localhost:5173/resume
- **Features**:
  - Upload resume (text/PDF)
  - Get AI-powered feedback
  - Score and improvement suggestions

### 3. Job Matcher

- **URL**: http://localhost:5173/jobs
- **Features**:
  - Browse job listings
  - Match by skills
  - View match scores

### 4. Profile Management

- **URL**: http://localhost:5173/profile
- **Features**:
  - Update personal info
  - Manage saved jobs
  - View insights

### 5. AI Search (Terminal Only)

```powershell
cd ai
python start_ai.py search "your query"
python start_ai.py answer "your question"
```

---

## Troubleshooting

### Ollama Connection Failed

```powershell
# Check if Ollama is running:
# Should be running on localhost:11434
# If not, restart: ollama serve

# Or test directly:
curl http://localhost:11434/api/tags
```

### Database Error

```powershell
cd backend

# Reset database:
alembic downgrade base
alembic upgrade head
```

### Frontend Can't Connect to Backend

```powershell
# Check .env in frontend:
# Should have: VITE_API_BASE_URL=http://localhost:8001/api

# If not, create it:
copy .env.example .env
# Edit if needed
npm run dev
```

### Ollama Out of Memory

```powershell
# Use smaller model:
# Edit ai/.env.ai:
# MODEL=mistral:7b  (smaller than llama3.1:8b-instruct)

# Or reduce vector search:
# Edit backend code to use smaller embedding model
```

---

## Testing

### Run Backend Tests

```powershell
cd backend
.venv\Scripts\Activate.ps1
pytest tests/test_api.py -v
```

### Run AI Tests

```powershell
cd ai
.venv\Scripts\Activate.ps1
python start_ai.py health     # Verify Ollama
python start_ai.py corpus     # Show sample data
python start_ai.py index      # Build index
```

### Manual QA Checklist

- [ ] Register new account → Should auto-login
- [ ] Upload resume → Should get score + feedback
- [ ] Match jobs → Should show results with scores
- [ ] Start interview → Should show question with timer
- [ ] Submit answer → Should display AI critique
- [ ] Check profile → Should save/load settings
- [ ] (Optional) Run `python start_ai.py health` → Should show Ollama status

---

## Environment Variables

### Backend (.env)

```
DATABASE_URL=sqlite+aiosqlite:///./utopiahire.db
JWT_SECRET_KEY=your-secret-key-here
JWT_EXPIRE_MINUTES=30
```

### Frontend (.env)

```
VITE_API_BASE_URL=http://localhost:8001/api
```

### AI (ai/.env.ai)

```
OLLAMA_HOST=http://localhost:11434
MODEL=llama3.1:8b-instruct
EMBEDDING_MODEL=nomic-embed-text
```

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│  Frontend (React + Vite)                                    │
│  - Interview page with timer & critique display             │
│  - Resume reviewer                                          │
│  - Job matcher                                              │
│  - Profile management                                       │
│  - Ask AI component                                         │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP (port 5173)
┌──────────────────▼──────────────────────────────────────────┐
│  Backend (FastAPI + SQLAlchemy)                             │
│  - /api/interview/* - Interview sessions & scoring          │
│  - /api/resume/* - Resume analysis                          │
│  - /api/jobs/* - Job matching                               │
│  - /api/ai/index - Build search index                       │
│  - /api/ai/answer - Generate answers with RAG              │
└──────────────────┬──────────────────────────────────────────┘
                   │ HTTP (port 8001)
┌──────────────────▼──────────────────────────────────────────┐
│  AI Services (Local)                                        │
│  - Ollama (LLM chat & embeddings)                           │
│  - Vector Store (numpy-based search index)                  │
│  - Critique Service (structured answer evaluation)          │
└──────────────────────────────────────────────────────────────┘
```

---

## Performance Notes

- **Interview Critique**: ~2-5 seconds (Ollama response time)
- **Search**: <100ms (local vector search)
- **Index Build**: ~1 second (sample corpus of 3 docs)
- **Vector Model**: llama3.1:8b requires ~6GB VRAM; mistral:7b requires ~4GB

---

## Support

For issues:

1. Check logs: Backend outputs to console, frontend errors in browser console
2. Verify Ollama: `curl http://localhost:11434/api/tags`
3. Check database: `sqlite3 backend/utopiahire.db`
4. Review docs: See README.md and docs/ folder

---

**Ready to go!** Open http://localhost:5173 in your browser.
