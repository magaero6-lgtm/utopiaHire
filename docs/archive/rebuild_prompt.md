# UtopiaHire Rebuild Prompt

You are an experienced full-stack engineer and product designer tasked with creating "UtopiaHire" from scratch. Follow these instructions exactly and produce all required source code, configuration, and documentation so that a new repository can be generated directly from this prompt.

## 1. Vision and Scope
- **Product**: UtopiaHire – a privacy-first, AI-assisted career platform for emerging markets.
- **Core Modules**: Resume Reviewer, Job Matcher, AI Interviewer, Career Insights dashboard, Footprint Scanner, Saved Jobs, User Profile.
- **Audiences**: Early-career talent in Africa, MENA, and global regions looking for job readiness tools.
- **Guiding Principles**: Reliable on consumer hardware (no heavyweight GPU requirement), explainable outputs, professional UX (no emojis), accessible and responsive design, open-source friendly stack.

## 2. Architecture
- **Backend**: FastAPI (Python 3.12 compatible), SQLAlchemy ORM, Alembic migrations, SQLite by default with Postgres compatibility. Serve with Uvicorn configured for the pure-Python `h11` HTTP implementation. Use `python-jose` for JWT auth, `passlib` PBKDF2-SHA256 hashes, `python-multipart` for uploads.
- **Frontend**: React 18 with Vite or CRA (Vite preferred), Tailwind CSS, component-driven architecture. Centralize API base URL through `REACT_APP_API_BASE_URL` (or `VITE_API_BASE_URL`) environment variable. Provide production build and dev scripts.
- **Services**: No remote LLM dependencies by default. Use rule-based heuristics, deterministic scoring, and optional hooks for Ollama/vLLM via HTTP if environment variable `OLLAMA_URL` is present.
- **Testing**: Pytest suite covering auth flow, resume analyzer, job matcher, AI interviewer endpoints. Frontend testing optional but include linting scripts. Use GitHub Actions-esque instructions but no actual workflow file unless trivial.

## 3. Backend Requirements
### 3.1 Data Model
Create SQLAlchemy models and matching Pydantic schemas:
- **User**: `id`, `email`, `password_hash`, `region` (enum of Africa, MENA, Europe, Asia, North America, South America, Oceania), `gender` (Male, Female, Non-binary, Prefer not to say, Other or null), `created_at`, `is_active`, optional profile fields (`first_name`, `last_name`, `phone`, `location`, `bio`, `linkedin`, `github`, `portfolio`). Relationships to sessions, analytics, resume history, saved jobs.
- **UserSession**: `id`, `user_id`, `token`, `expires_at`, `created_at`.
- **SavedJob**, **ResumeHistory**, **Analytics** (basic event tracker) – simple columns mirroring current schema with indexes.
- Provide Alembic migration scripts: initial schema, profile fields, gender column. Include env script configured for SQLAlchemy metadata discovery.

### 3.2 Authentication
- Implement `/api/auth/register` (POST) accepting `email`, `password`, `region`, optional `gender`, returning sanitized user response with ISO timestamps.
- Implement `/api/auth/login` returning JWT access token (`HS256`, secret from env), token type, expiry seconds. JWT claims include `sub` (string user id), `exp`, `iat` as integers.
- Password hashing via Passlib pbkdf2_sha256 context. On registration enforce min password length 8.
- Middleware/CORS: allow localhost origins (3000/3001). Include simple dependency to retrieve current user from token header `Authorization: Bearer <token>`.

### 3.3 Functional Modules
- **Resume Reviewer** (`/api/resume/analyze`): accept file upload (pdf/docx/txt). Extract text with pdfminer/docx as needed; use heuristics to produce score (0-1), detected skills (from curated dictionary), organization cues, and improvement tips. Provide rewritten resume suggestions appended to output.
- **Job Matcher** (`/api/jobs/match`): Accept JSON `{ "skills": [..], "region": "..." }`. Use curated sample job dataset JSON. Compute match score via normalized skill overlap (70% exact, 30% partial). Return top 10 matches with `match_score`, `matched_skills`, explanation fields.
- **AI Interviewer**: Endpoints `/api/interview/start` (provide first batch of questions, deterministic bank by role + region) and `/api/interview/answer` (evaluate answer heuristically: length, keyword coverage, structure). Scores between 0-1 with textual feedback array. Support optional call to Ollama via POST to `${OLLAMA_URL}/api/chat` when env set; wrap in try/except fallback to heuristics. When env flag `ENABLE_SSE` is true, expose `/api/interview/stream` using Server-Sent Events to push live evaluation updates.
- **Footprint Scanner**: Analyze provided URLs or text snippet for professionalism issues (e.g., flagged keywords). Return suggested cleanup steps.
- **Career Insights**: Aggregate data from resume, interview, job matcher to produce insights summary. Provide stub data if dependencies missing.
- **Saved Jobs/Profile**: CRUD endpoints for saved jobs; profile GET/PUT for user details.
- **Health Endpoint**: `/api/health` returns `{ status: "healthy", version, uptime_seconds }`. Optionally include `device` field (`cpu` unless GPU available via torch.

### 3.4 Utilities & Config
- Config file or module reading environment variables (`DATABASE_URL`, `JWT_SECRET_KEY`, `JWT_EXPIRE_MINUTES`, `OLLAMA_URL`). Provide default `.env.example` with safe defaults.
- Logging setup using standard logging (INFO default). Ensure exceptions logged with context.
- Start script (`start_backend.py`) launching Uvicorn with `http="h11"`, port 8001. Add `run.py` CLI entrypoint for packaging.

## 4. Frontend Requirements
### 4.1 App Shell
- Single-page React app with routing (React Router). Protect authenticated routes (dashboard, resume, interview, jobs, footprint, insights, profile, saved jobs). Public routes: landing, login, register.
- Global providers: AuthContext storing token, user profile. Persist token in `localStorage`.
- API client: Axios wrapper reading `REACT_APP_API_BASE_URL` and injecting bearer token, handling 401 by redirecting to login.

### 4.2 Pages & Components
- **Landing**: Hero, value props, CTA buttons, gradient branding. Include testimonials, feature grid, steps.
- **Auth**: Separate Login/Register forms with Tailwind styling. Register includes gender dropdown (optional). Provide success/error states, loading indicators.
- **Dashboard**: Stats counters, feature cards using inline SVG icons (no emojis), quick links to major modules, recent activity timeline, saved jobs preview.
- **Resume Reviewer**: Upload widget (drag & drop), results dashboard showing score gauge, skill tags, tips list, snippet of rewritten resume. Show skeleton loaders while awaiting response.
- **AI Interviewer**: Conversational interface displaying question cards, textarea input, per-question feedback with progress bar, loading spinner while the server evaluates, transcript pane summarizing exchanged Q/A. If SSE is enabled surface streaming feedback in the UI.
- **Job Matcher**: Skills input tags, region selector, results list with match score bars, matched vs missing skills.
- **Footprint Scanner**: Input for URLs or text, highlight flagged issues with severity badges, recommended fixes.
- **Career Insights**: Combine data, show charts (use lightweight library or simple Tailwind cards). Provide top recommendations, skill gap list, weekly plan.
- **Profile Settings**: Editable fields for profile info, avatar upload stub, change password placeholder.
- **Saved Jobs**: Table/list of saved jobs with remove button, quick action to apply (external link placeholder).
- **Shared Components**: Header with nav + avatar dropdown, Footer, Modal, Notification toasts, LoadingSpinner, ErrorBoundary, Icon components (CheckCircle, XCircle, UserIcon, etc.). Ensure consistent spacing/typography.

### 4.3 Styling & UX
- Tailwind configured with custom color palette (blue/purple primary, gray neutrals). Include global font (Inter or similar). Provide responsive layouts. Use accessible semantics, focus states, aria labels.
- Provide skeleton loaders, empty states, and error boundaries for each async view.
- Avoid emojis and inconsistent iconography; rely on custom inline SVG icons.
- Keep copy professional and localized to English.
- Document within the UI help or README that heavyweight model training/fine-tuning must occur in a separate "production" or "research" workspace, with this developer instance configured only to consume prepared models via environment variables.

### 4.4 Tooling
- Package scripts: `npm run dev`, `npm run build`, `npm run lint`, `npm run preview` (if Vite). Include ESLint + Prettier config. Provide `.env.example`.

## 5. Testing & Quality
- Backend pytest tests mirroring: `tests/test_api.py` (health, auth register/login, resume analyze stub, job matcher, interviewer answer). Additional module-specific tests encouraged.
- Provide factory utils or fixtures for temp database using SQLite in-memory. Use SQLAlchemy session scoped fixtures.
- Document manual QA checklist in README (auth, resume upload, job match flow, interview flow, profile update).

## 6. Documentation & Dev Ergonomics
- Root `README.md` explaining setup (Python 3.12, Node 18), env vars, running backend (`python -m venv`, install `requirements.txt`, run `alembic upgrade head`, `python start_backend.py`), running frontend (`npm install`, `npm run dev`), running tests.
- `UTOPIAHIRE_GUIDE.md` summarizing architecture, workflows, module responsibilities, future improvements (align with reliability/LLM integration plan).
- `docs/` folder with architecture overview, workflow diagrams (textual), sample outputs, and this rebuild prompt.
- Provide `docker-compose.yml` orchestrating backend, frontend, and Postgres (optional). Ensure backend Dockerfile uses multi-stage, installs dependencies, sets environment.
- Provide `start.sh`/`start.bat` scripts for convenience (backend + frontend).

## 7. Non-Functional Requirements
- Code must be ASCII unless necessary.
- Clean architecture: separate routers, services, schemas. Minimal comments except for clarifying complex sections.
- Ensure linting/formatting (black, isort optional). Provide `requirements.txt`, split `requirements-core.txt`, `requirements-dev.txt` if helpful.
- Keep third-party dependencies lightweight; avoid large ML downloads.
- Clearly separate local developer concerns from advanced model training: note in docs how to point to external inference/training infrastructure rather than attempting to run full training inside this repo.

## 8. Deliverables Checklist
1. Fully working FastAPI backend with modules and tests.
2. React frontend with all pages and professional styling.
3. Alembic migrations reflecting data model evolution (initial, profile fields, gender addition).
4. Environment templates for backend and frontend.
5. Documentation (README, guides, this prompt).
6. Scripts to run backend/frontend, plus Docker config.
7. Sample data (job listings, sample resume text, etc.).
8. Test suite passing via `pytest`.

By following this prompt, recreate the entire UtopiaHire application from an empty workspace. Provide all source files, configuration, and assets necessary to run, test, and develop the platform.
