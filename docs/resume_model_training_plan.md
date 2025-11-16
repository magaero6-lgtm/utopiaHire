# Resume Model Training Plan

This document outlines how to prepare a high-quality fine-tuning dataset so the resume enhancement model can learn to produce truthful, well-designed CVs across regions.

## 1. Data Sourcing & Anonymization

- Collect public resume exemplars or obtain consented samples covering diverse regions (US, EU, APAC, LATAM, MENA) and career levels.
- Remove personally identifiable information (names, addresses, phone numbers, company secrets). Replace with consistent placeholders (e.g., `{{NAME}}`, `{{COMPANY_1}}`).
- Record locale metadata for each sample (`locale`, `language`, `industry`, `style_variant`).

## 2. Structured Annotation

- Parse each resume into the canonical schema used by the app (summary, experience entries, education, certifications, skills, extras).
- For every bullet, capture its source text and the polished target version we expect the model to generate.
- Label additional recommendations (e.g., "add languages section") separately from confirmed facts.

Example JSONL entry:

```json
{
  "id": "sample_us_tech_001",
  "locale": "us",
  "style": "us_tech",
  "input": {
    "summary": "Seasoned backend engineer...",
    "experience": [...],
    "missing_sections": ["certifications"],
    "original_bullets": [...]
  },
  "target": {
    "summary": "Backend engineering leader...",
    "experience": [...],
    "extras": {
      "recommended": ["Add certifications section highlighting cloud expertise."]
    }
  }
}
```

## 3. Prompt / Response Pairs

- Convert each annotated entry into `prompt` + `completion` pairs following the new style-aware instructions.
- Include guardrails in the prompt: _"Do not invent companies. Reuse metrics verbatim."_
- Ensure completions are compact JSON documents that match the schema used in `EnhancedResumeDocument`.

## 4. Dataset Splits

- Train: 70%, Validation: 15%, Test: 15%. Stratify by locale and career level so performance generalizes.
- Maintain a holdout set of challenging resumes (non-linear career paths, career break, dual-language CV).

## 5. Evaluation Metrics

- Structural accuracy: percentage of outputs conforming to schema.
- Fact consistency: overlap between original metrics and generated bullets.
- Style adherence: heuristic scoring per locale (e.g., presence of photo for styles that allow it, avoidance where prohibited).
- Human review checklist for new locales before deployment.

## 6. Tooling

- Create preprocessing scripts under `backend/app/training/` (to be implemented) to:
  - Ingest raw resumes (PDF/DOCX/TXT) → extract text → populate schema.
  - Validate anonymization with regex checks.
  - Generate JSONL prompts for fine-tuning (OpenAI, Ollama, or other LLMs).
- Use `pytest`-based smoke tests to ensure no prompt leaks PII before uploading to training infrastructure.

## 7. Continuous Updates

- After deployment, capture user-approved enhanced resumes (with opt-in) to expand the dataset.
- Version the dataset (e.g., `v1.0`, `v1.1`) and document changes in `docs/CHANGELOG.md`.
- Re-run evaluation suite on every new locale or template addition.

Following this plan keeps the model grounded in real, regionally compliant resumes while enabling consistent design and truthful content.
