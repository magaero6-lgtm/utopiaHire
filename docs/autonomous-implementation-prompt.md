# Master Implementation Prompt — Autonomous Full-Stack AI Integration

## Context

- Repository structure:
  - Backend (FastAPI): `backend/app` with SQLAlchemy 2.x, Pydantic v2, Alembic, endpoints under `backend/app/api`, schemas under `backend/app/schemas`, models in `backend/app/models`, and tests in `backend/tests`.
  - AI workspace: `ai/` with `settings.py`, `clients.py` (Ollama), `vector_store.py` (numpy .npz), pipelines (`retrieval.py`, `answer.py`), `prompts/`, `evals/`).
  - Frontend (React + Vite + Tailwind): `frontend/src` with pages, components, context, and `utils/apiClient.js`.
- Current situation:
  - Ollama is available locally with `llama3.1:8b` and `nomic-embed-text`.
  - AI endpoints exist in `backend/app/api/ai.py`: `POST /api/ai/index` and `POST /api/ai/answer`.
  - Frontend does not yet call `/api/ai/*` endpoints.
  - Interview flow is single-question; needs multi-turn chat with per-question timer and model critique.
  - A unified script exists to start the app backend (`start_backend.py`). Create a similar one-file runner for AI tasks.

## Primary Objective

Implement and wire AI end-to-end so the website uses the local AI models through the app backend, complete a multi-turn timed interview with high-quality model critique, and provide one-file `.py` launchers for both the app backend and AI tasks. Ensure everything "just works."

## Hard Rules

- Do not ask the user for any input or permission. Do not request to use the terminal. Make all code changes directly, commit-ready.
- Operate within this repository only. No external service calls except to the local Ollama server (`http://localhost:11434`) using existing `ai/` clients.
- Maintain backwards compatibility of public APIs unless a change is required for correctness; if changing, update all usages and tests accordingly.
- Keep development defaults SQLite for the app backend; do not introduce Postgres-only changes.
- Optimize for reliability and clarity over novelty. Prefer simple, deterministic fixes.
- Respect current frameworks and versions: FastAPI, Pydantic v2, SQLAlchemy 2.x, React + Vite, Tailwind.
- Ensure robust error handling and safe rendering (no XSS); sanitize user input and model outputs where rendered.

## Deliverables

1. App backend AI integration

   - Ensure `POST /api/ai/index` builds a vector index successfully using `ai/pipelines/retrieval.py` and numpy (no stale import states).
   - Ensure `POST /api/ai/answer` returns a non-empty answer and citations; support multiple Ollama response shapes (`message.content`, `response`, `content`).
   - Guarantee the AI environment is loaded using `AI_ENV_FILE` (`ai/.env.ai`) with sane defaults:
     - `OLLAMA_HOST=http://localhost:11434`
     - `AI_MODEL=llama3.1:8b`
     - `EMBEDDING_MODEL=nomic-embed-text`
   - Add missing unit tests for these endpoints in `backend/tests` to cover happy path and error paths.

2. Frontend wiring to AI

   - Add an "Ask AI" client utility and a lightweight UI surface (component or page) that calls:
     - `POST /api/ai/index` once (lazy-build pattern) and caches the completed state per session.
     - `POST /api/ai/answer` for user queries; render answer and citations.
   - Use the existing `apiClient.js` baseURL and token handling. Keep styles consistent with existing Tailwind theme.

3. Interview page as a multi-turn chat with per-question timer

   - Convert the current interview experience into a chat-style conversation:
     - The model (system) asks a series of scenario-based questions (at least 5 by default).
     - The user responds in a chat input.
     - Add a visible countdown timer per question (configurable, default 90 seconds).
     - When the timer expires: disable the input for that turn, auto-advance and log an empty or "no response" entry.
     - Maintain a transcript (user, system messages) and persist it to backend for the session (extend `backend/app/api/interview.py` and related schemas to support multi-turn).
   - Critical feedback:
     - For each user answer, call an updated backend endpoint that runs the AI critique pipeline: score against clear criteria (clarity, correctness, relevance, structure, examples), then explain strengths and weaknesses and provide actionables.
     - Return structured JSON with fields: `overall_score` (0–100), `criteria_scores`, `strengths`, `weaknesses`, `actionable_tips`, and `suggested_answer`/outline.
     - Display this feedback inline under each user answer in the chat.

4. One .py runner per backend

   - App backend: keep root-level `start_backend.py` (already present) as the unified launcher that:
     - Creates/uses `backend/.venv`, installs deps if requested (`pydantic[email]`, etc.).
     - Exports `DATABASE_URL` (default SQLite) and `AI_ENV_FILE` if present.
     - Launches `backend/start_backend.py` reliably (foreground/background).
   - AI tasks runner: create `ai/start_ai.py` that:
     - Provides simple subcommands (e.g., `python ai/start_ai.py index`, `answer --query "..."`) to run core AI operations headlessly for internal dev validation (no server/HTTP required).
     - Reads `ai/.env.ai` and prints JSON results to stdout.
     - This runner is not a web server; it’s a CLI to interact with `ai/pipelines` (build index, search, answer) within the same repo environment.

5. Tests and quality gates
   - Backend tests:
     - Health check remains green.
     - New tests for `/api/ai/index` and `/api/ai/answer` (happy path + missing numpy simulated).
     - Interview flow tests: start interview (multi-turn), submit answer, receive critique structure; timer behavior simulated where practical.
   - Frontend sanity:
     - No crashes on load.
     - Interview page renders chat, timer counts down, and disables when expired.
     - Ask AI UI shows answer and citations.
   - Lint/type checks: Code compiles and passes basic linters if configured.

## Technical Guidance and Acceptance Criteria

- AI endpoints

  - `/api/ai/index` returns `{ count: number }` with count matching the sample corpus size (currently 3) or real ingestion count when wired later.
  - `/api/ai/answer` returns:

    {
    "answer": "...",
    "citations": [{ "id": "...", "text": "...", "meta": { } }],
    "used_model": "llama3.1:8b"
    }

  - Gracefully handle Ollama variations: `message.content`, `response`, `content`. Never return “No response received…” unless the model truly returned nothing and you’ve retried once.
  - Load AI settings via `AISettings.load("ai/.env.ai")` but allow `AI_ENV_FILE` override.

- Interview chat and critique

  - Timer is visible, counts down per question, and enforces submission cutoff.
  - Critique JSON contract (example):

    {
    "overall_score": 74,
    "criteria_scores": {
    "clarity": 70,
    "correctness": 80,
    "relevance": 75,
    "structure": 65,
    "examples": 80
    },
    "strengths": ["Explained core concept well", "Provided relevant example"],
    "weaknesses": ["Missed edge cases", "Structure could be tighter"],
    "actionable_tips": ["Outline before answering", "Cover constraints and trade-offs"],
    "suggested_answer": "..."
    }

  - Backend endpoint returns that shape; frontend renders it under each turn.
  - Persist transcript and scores server-side keyed by session/user; add basic endpoints to fetch review later.

- Frontend integration

  - Add a client in `frontend/src/utils` for AI calls, using `apiClient.js`.
  - Add small UI:
    - Ask AI card/page with input, answer display, and citations list (clickable).
    - Interview page revamp (chat transcript, timer, send, disable on timeout, per-turn critique render).
  - UX: Keep consistent with the current Tailwind theme and dark mode.

- One-file runners

  - `start_backend.py` (root): Ensure help usage includes `--database-url`/`-DatabaseUrl`, `--install-deps`/`-InstallDeps`, `--background`/`-Background`.
  - `ai/start_ai.py`:
    - CLI: `index`, `search --query`, `answer --query [--top-k N]`.
    - Loads env, prints JSON to stdout, returns non-zero exit on failure.
    - No HTTP server; direct function calls to `ai/pipelines`.

- Stability and reliability
  - Avoid reload-caused stale dependencies for AI numpy; add a small guard to detect numpy absence in import and return a descriptive error suggesting a server restart (done inside backend, not to user).
  - Ensure AI index dir is `ai/index` under repo root; create if missing.
  - Do not break existing endpoints (auth, jobs, insights, etc.).

## Execution Plan (No user prompts, no terminal requests)

- Phase 1: Backend AI hardening

  - Ensure AI settings path loading is robust; ensure vector store numpy import does not stay `None` across reloads (defensive guard and clear error).
  - Normalize Ollama response parsing.
  - Add tests for `/api/ai/*`.

- Phase 2: Interview multi-turn API

  - Extend backend interview endpoints to support sessions, multi-turn Q/A, and critique pipeline integration using `ai.prompts` templates.
  - Add schemas for critique response; update tests.

- Phase 3: Frontend wiring

  - Implement Ask AI UI and integrate interview chat with timer and critique display.
  - State management: store transcript and timer; clean error handling and loading indicators.

- Phase 4: Runners and docs

  - Finalize `start_backend.py` help text and behavior.
  - Add `ai/start_ai.py` with `index/search/answer` commands.
  - Update `README.md` with brief usage and troubleshooting (without asking the user to run anything during implementation).

- Phase 5: Tests/quality
  - Ensure all tests pass; add minimal new tests for new behaviors.

## Non-Goals

- No external cloud model calls (OpenAI/etc.).
- No database migrations unless strictly necessary for interview session persistence; if required, keep minimal and backward compatible.

## Definition of Done

- `/api/ai/index` returns `count` without errors.
- `/api/ai/answer` returns an answer and citations with correct model parsing.
- Interview page works as a timed chat with multi-turn flow, shows critique per answer, and is resilient to timeouts and empty answers.
- An Ask AI UI works and shows citations.
- `start_backend.py` starts the backend with SQLite by default; `ai/start_ai.py` can run index and answer locally and prints JSON.
- Backend tests added for AI and interview; app builds and runs without crashes.

## Safety and Privacy

- Sanitize and limit what is rendered from model outputs (strip unsafe HTML; render as text unless sanitized).
- Do not log sensitive user content to console; if logging, sanitize.

---

> IMPORTANT: Do not request any input or terminal access from the user. Perform all code changes autonomously within the repository and take as long as needed. Do not prompt the user for confirmation at any stage.

**_ End of Prompt _**
