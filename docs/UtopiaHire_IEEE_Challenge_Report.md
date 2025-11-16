# UtopiaHire — IEEE CS & CN & Cyber Challenge Report (PDF‑Ready)

Note: This submission maintains strict anonymity. It contains no team names, personal identifiers, or contact information.

## Executive Summary

UtopiaHire is a privacy‑first, AI‑assisted employability platform designed for early‑career talent in emerging regions. The MVP delivers three core capabilities: 1) Resume Reviewer/Rewriter, 2) Job Matcher with live feeds and explainable scoring, and 3) Interview Simulator with structured AI critique. The system is engineered to operate reliably on consumer hardware with optional, local‑first AI (Ollama) and graceful fallbacks to deterministic heuristics. Security‑by‑design (JWT, hashing, CORS), privacy‑by‑design (consent flags, export, retention controls), and fairness/transparency (explainable outputs, region‑aware but skills‑led logic) are embedded throughout the architecture.

Outcomes: A working, test‑backed MVP with a FastAPI backend and React (Vite) frontend, live job ingestion, structured interview feedback, resume enhancement with curated examples, and a profile scanner. The design explicitly targets MENA and Sub‑Saharan Africa realities (low bandwidth, mobile focus, local payment integrations) while remaining globally applicable.

## Problem Statement

Talent in emerging regions faces: (1) difficulty converting skills into clear, ATS‑friendly resumes; (2) opaque job matching that ignores local constraints and preferences; (3) limited access to realistic interview practice; and (4) justified concerns about privacy, security, and bias in AI systems. The challenge is to provide a transparent, secure, and practical platform that measurably improves employability without requiring expensive infrastructure.

## Objectives

- Provide actionable resume analysis and rewrites grounded in concrete examples and ATS‑aware structure.
- Deliver transparent, skills‑led job matching with regional awareness and live data sources.
- Offer realistic interview simulation with structured, criteria‑level feedback and measurable progress.
- Implement security‑by‑design and privacy‑by‑design, including consent, retention, and data export.
- Ensure fairness and transparency in algorithms, with region‑appropriate guidance for Africa and MENA.

## System Overview

- Frontend: React + Vite single‑page app with Interview, Jobs, Resume, Onboarding/Consent, and Privacy pages.
- Backend: FastAPI + SQLAlchemy with endpoints for resume analysis/enhancement, job matching/feeds, interview sessions + AI critique, profile scanning, and saved items.
- Optional Local AI Workspace (Ollama): Vector index (NumPy .npz), JSONL metadata, RAG answer generation, structured interview critique; runs offline without cloud vendors.
- Data: SQLite (default) with Alembic migrations for privacy controls and historical snapshots.

## Modular Architecture

- Resume Module: text ingestion and analysis, curated example retrieval, optional PDF enhancement output.
- Jobs Module: live feed ingestion, normalization, region filtering, match scoring, preference reinforcement from saved jobs and onboarding.
- Interview Module: role/region question bank, prefetch pipeline, structured critique via AI or deterministic fallback.
- Profile Scanner: GitHub/portfolio extraction for languages, technologies, and top projects.
- Privacy & Security: JWT auth, password hashing, CORS allowlist, consent flags, export paths, history tables.
- AI Workspace: isolation of embeddings, search, and prompting with deterministic validators and strict JSON contracts.

## Detailed Technical Approach

1) Resume Reviewer/Rewriter
- Ingestion: PDF/DOCX/TXT; normalization and section detection.
- Analysis (backend/services/resume/analysis.py):
  - Section extraction, skill detection (curated dictionary), highlight extraction, risk flags, organization advice.
- Enhancement (backend/app/services/resume_service.py):
  - Curated example retrieval (backend/app/data/resume_examples.py) via weighted matching: role match > tech overlap > keyword overlap.
  - Output: structured improvement tips and optional print‑ready PDF (WeasyPrint when available; graceful fallback verified by tests).

2) Job Matcher
- Feeds: RemoteOK (and stubs for Remotive) via `job_feed.py` + `job_aggregator.py`; HTML‑to‑text cleaning and tag extraction.
- Scoring (job_service): weighted skill overlap (exact > partial) plus region targeting. Preferences aggregate from onboarding answers and Saved Jobs.
- Persistence: snapshot of top matches when consent flags permit.

3) Interview Simulator
- Questions: role/region banks with six‑question sessions and producer/consumer prefetch to minimize latency (interview_service.py).
- Critique (critique_service.py): structured JSON with overall_score and 5 criteria (clarity, correctness, relevance, structure, examples). Uses local Ollama if configured; deterministic fallback ensures reliability.
- UX: progressive feedback, countdown timer, transcript persistence.

4) Profile Scanner
- GitHub API: language proportions, top repos by stars/forks, derived technologies; portfolio tech extraction from HTML content.
- Used to enrich onboarding and assist with skills discovery.

## AI Models and Algorithms

- RAG (optional): embeddings via `nomic-embed-text` (Ollama), vectors stored in `.npz`, metadata in JSONL, brute‑force cosine similarity for <50k chunks; strict prompt schemas and validators.
- Interview critique: structured prompt enforcing JSON outputs; validated and clamped 0–100 scoring; topic‑aware context section.
- Job matching: deterministic, explainable weights; region considered as a preference filter, not an exclusionary rule.

## Privacy & Security Measures

- Security‑by‑Design
  - JWT (HS256) with configurable expiry; password hashing (pbkdf2_sha256/bcrypt); CORS allowlist.
  - ORM‑first database access; schema validation; input normalization.
  - Config via environment variables; debug/logging levels adjustable.

- Privacy‑by‑Design
  - Consent flags: store_resume_history, store_interview_history, store_job_matches, store_portfolio_projects.
  - Data export availability; retention defaults to minimal; no model training on user data.
  - Local‑first AI mode to keep data on device in development; per‑user scoping in retrieval metadata.

## Fairness, Transparency, and Ethical AI

- Fairness
  - Skills‑led scoring; region used for preference relevance and local realities (e.g., low‑bandwidth constraints), not for exclusion.
  - Interview criteria emphasize behavioral structure (e.g., STAR) and measurable outcomes regardless of background.

- Transparency
  - Explainable outputs: resume flags and organization advice; match explanations via matched skills and preferences; critique criteria scores.
  - Explicit fallbacks documented when AI is disabled.

- Ethical AI
  - Data minimization, consent, and deletion/export pathways.
  - No sale of personal data; aggregation only after anonymization.

## Workflow & Data Flow Description (Text Diagrams)

1) Resume Flow
Input (PDF/DOCX/TXT) → Parse/Normalize → Section & Skill Detection → Curated Example Retrieval → Analysis Report (score, flags, highlights, tips) → Optional Enhanced PDF → Frontend Display & Download.

2) Job Matching Flow
User Skills + Region + Preferences → Fetch/Normalize Live Jobs → Extract Tags → Weighted Match Scoring → Paginated Results with Apply/Save → (If consent) Snapshot History.

3) Interview Flow
Start Session (role/region) → Generate 6 Questions (prefetch) → User Answer → Background Critique (AI or fallback) → Progressive Feedback (criteria scores, tips) → Final Summary & Transcript.

4) Profile Scanning Flow
Links (GitHub/Portfolio) → Domain Router → GitHub API + HTML tech extraction → Structured results (languages, technologies, projects) → Onboarding enrichment.

## Testing Strategy & Results

- Automated Tests (backend/tests/test_api.py)
  - Health: service readiness.
  - Auth: register/login; JWT issuance.
  - Resume: analyze returns bounded score and skills; enhance returns valid PDF without hard deps (fallback path tested).
  - Jobs: /jobs/match returns ranked list with match_score.
  - Interview: start + answer returns structured feedback with bounded scores.
  - AI: index/answer endpoints exercised when workspace enabled.

- Integration/Manual
  - Frontend flows: Resume, Jobs (save/apply), Interview (timer + progressive feedback), onboarding consent, privacy pages.
  - Live job scraping: RemoteOK integration verified; region filtering in sync with configuration.

## Prototype Features Implementation

- Resume Reviewer/Rewriter: risk flags, highlights, organization advice, curated examples, and print‑ready PDF exports.
- Job Matcher: live feed ingestion, skills/region matching, preference reinforcement from onboarding and saved items, saved jobs/projects APIs.
- Interview Simulator: role/region question bank, prefetch pipeline, structured AI critique with deterministic fallback, progressive UX.
- Profile Scanner: GitHub/portfolio scanning for languages, techs, and projects; used during onboarding.

## Creativity, Innovation & Expected Impact

- Innovation
  - Local‑first AI (Ollama) with deterministic validators and strict JSON contracts for robustness on consumer hardware.
  - Region‑aware prompts and job feeds; realistic constraints (low bandwidth, mobile money, cost sensitivity) embedded in examples and questions.

- Impact (MENA + Sub‑Saharan Africa)
  - Operable on modest devices; explainability and consent improve trust.
  - Region keyword filters and localized question banks increase relevance; practical guidance enhances interview readiness and resume clarity.

## Limitations & Future Improvements

- Data breadth: expand job sources and languages (Arabic/French UI/content).
- Fairness audits: add bias measurement harness (e.g., Fairlearn) for matching and critique; publish metrics + mitigations.
- Vector store: upgrade from brute‑force to ANN/pgvector as corpus grows; enable streaming SSE for long answers.
- Security hardening: add per‑endpoint rate limits and secret management; production‑grade observability.
- Mobile/PWA: offline caching for saved items and interview flows.

## Conclusion

The MVP demonstrates a practical, modular, and privacy‑first architecture aligned with the Challenge’s problem statement, technical requirements, and evaluation criteria. It pairs deterministic methods with optional local AI to deliver explainable value in contexts with limited connectivity and compute. The system is demo‑ready, test‑backed, and designed to improve employability for talent across MENA and Sub‑Saharan Africa.

---

Appendix — File Pointers (for reviewers)

- Resume: `backend/app/services/resume_service.py`, `backend/app/services/resume/analysis.py`, `backend/app/data/resume_examples.py`
- Jobs: `backend/app/api/jobs.py`, `backend/app/services/job_feed.py`, `backend/app/services/job_service.py`, `backend/app/services/job_aggregator.py`
- Interview: `backend/app/services/interview_service.py`, `backend/app/services/critique_service.py`, `backend/app/schemas/interview.py`
- Privacy/Security: `backend/app/core/config.py`, `backend/app/core/security.py`, Alembic migrations for privacy/onboarding
- AI Workspace: `ai/start_ai.py`, `ai/vector_store.py`, `ai/clients.py`, `ai/prompts/*`
- Tests: `backend/tests/test_api.py`
- Frontend pages: `frontend/src/pages` (Interview, Jobs, Resume, Privacy, Terms, FairLaunch onboarding)
