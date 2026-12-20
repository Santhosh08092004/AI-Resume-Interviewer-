# AI-Driven Resume Assessment System

A production-ready, API-first system that parses a candidate's resume PDF, builds a
searchable profile, runs a dynamic Groq-powered interview, evaluates every answer on
five dimensions, computes a deterministic 1–10 score, and semantically ranks candidates
against a job requirement using embeddings + Qdrant.

```
Resume PDF → FastAPI → local storage → PyMuPDF → structured JSON → missing-data detection
→ PostgreSQL → embeddings/Qdrant → RAG → Groq → dynamic interview → follow-ups
→ technical/problem-solving validation → AI evaluation → 1–10 score → semantic ranking
```

## Stack

- **Python 3.11+** (built & tested on 3.12)
- **FastAPI** + **Pydantic v2**
- **PyMuPDF** for PDF text extraction
- **Supabase PostgreSQL** via **SQLAlchemy 2.0** + **Alembic**
- **Qdrant** vector store
- **Groq API** for LLM extraction, question generation, evaluation
- **Local Hugging Face embeddings** via `sentence-transformers` (`BAAI/bge-small-en-v1.5`, 384-dim; mock provider for tests)
- **Pytest** (all external services mocked in tests)

## Project layout

```
app/
  api/v1/endpoints/   HTTP endpoints (thin routes, no business logic)
  agents/             ResumeAgent, InterviewerAgent, EvaluatorAgent, RankingAgent
  core/               config, logging, error classes
  db/                 engine/session + SQLAlchemy Base
  models/             candidates, resumes, assessments, questions, answers, evaluations
  prompts/            LLM prompt templates (extraction, questions, evaluation, ranking)
  schemas/            Pydantic request/response models
  services/           storage, pdf, groq, embeddings, qdrant, rag, evaluation, persistence
  utils/              security (filename/path sanitization), JSON parsing
storage/resumes/      original PDFs (file paths only are stored in PostgreSQL)
migrations/           Alembic migrations
tests/                unit + end-to-end tests
```

## Installation

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

Create `.env` from the template:

```bash
cp .env.example .env
```

Set at minimum `DATABASE_URL`, `GROQ_API_KEY`, and `QDRANT_URL`. See
`.env.example` for every option.

## Database setup

```bash
alembic upgrade head
```

Migrations are written against the PostgreSQL dialect; they also run against
SQLite for local development/testing.

## Run the API

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Interactive docs: http://localhost:8000/docs

## API

| Method | Endpoint | Description |
| ------ | -------- | ----------- |
| GET    | `/api/v1/health` | Health check |
| POST   | `/api/v1/resumes/upload` | Upload a resume PDF (multipart `file`). Validates PDF/extension/size, sanitizes the filename, stores the file under `storage/resumes/`, extracts structured JSON via PyMuPDF + Groq, detects missing data, persists candidate + resume, indexes embeddings in Qdrant. |
| GET    | `/api/v1/candidates/{id}` | Candidate profile |
| POST   | `/api/v1/assessments` | Create an assessment and generate the first resume-grounded question |
| GET    | `/api/v1/assessments/{id}` | Assessment status + progress |
| POST   | `/api/v1/assessments/{id}/next-question` | Generate the next question (resume → follow-up → skill-validation → project-validation → gap-filling → technical → programming) |
| POST   | `/api/v1/assessments/{id}/answers` | Store an answer and evaluate it (5 metrics + claim validation) |
| GET    | `/api/v1/assessments/{id}/evaluations` | All stored evaluations |
| GET    | `/api/v1/assessments/{id}/result` | Deterministic final 1–10 score + summary |
| POST   | `/api/v1/ranking` | Rank candidates against a job description using embeddings + Qdrant semantic similarity |

## Interview flow

1. **Create assessment** → first question is grounded in the resume.
2. Loop:
   - `POST .../answers` with the current `question_id` → answer is stored,
     added to conversation history, and evaluated on `accuracy`, `relevance`,
     `technical`, `reasoning`, `completeness` (1–10 each). Skill/project/technical/
     programming answers also run a claim-consistency check against the resume.
   - `POST .../next-question` → generates the next question. Follow-ups are
     contextual: they use the last answer + conversation history + RAG-retrieved
     resume context.
3. When the plan is exhausted the assessment is marked `completed` and an
   `overall` evaluation is stored.
4. `GET .../result` returns the **final score computed deterministically** from the
   stored evaluations (weighted average of the five metrics; weights in `config.py`).

## RAG

Every Qdrant operation is scoped to `candidate_id`. Resume content is split into
chunks per section (skills, projects, experience, education, resume, certifications,
achievements). Question generation, follow-ups and evaluation enrich their prompts with
`query → embedding → Qdrant → candidate context → recent chat → Groq`.

## Embeddings

`EmbeddingService` runs a local Hugging Face model with `sentence-transformers`:

- `huggingface` (default) – loads `EMBEDDING_MODEL` (default `BAAI/bge-small-en-v1.5`,
  384-dim) locally. The model is downloaded automatically on first use, then reused
  from the on-disk Hugging Face cache and an in-process cache. **No API key required.**
- `mock` – deterministic local vectors, no network (used by the test suite).

The Qdrant collection is created with the model's real embedding dimension, so it
always matches the vectors that are stored.

## Evaluation & scoring

- Each answer produces 5 per-metric evaluations stored in PostgreSQL.
- Claim validation adds a `claim_validity` evaluation for validation-type questions.
- `final_score = weighted mean of the 5 core metrics`, clamped to `[1, 10]`,
  computed only from stored rows – no fake or cached scores.
- Default weights: accuracy 0.20, relevance 0.25, technical 0.25, reasoning 0.15,
  completeness 0.15.

## Security

- Filenames are sanitized; path traversal is rejected (`utils/security.py`).
- Files are written only inside `RESUME_STORAGE_PATH` with unique generated names.
- No secrets are ever logged. `.env` is git-ignored.
- Missing resume data is never invented: the extractor returns `null`/`[]` and the
  `missing_fields` list is stored on the resume.

## Tests

```bash
pytest
```

The suite mocks Groq (`tests/fakes.py`) and Qdrant so it runs fully offline. It covers
storage/security, PDF parsing, embeddings, extraction, evaluation math, RAG, and a
complete end-to-end API flow (upload → parse → interview → evaluate → rank).

## Packaging

```powershell
python -m zipfile -c resume-assessment-ai.zip `
  -x "*.pyc" -x ".venv/*" -x ".env" -x "storage/resumes/*" `
  README.md requirements.txt alembic.ini .env.example .gitignore pytest.ini `
  app migrations tests
```
