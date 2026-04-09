# Project Summary

## AI Story Co-Creation System (Current Build)

This document summarizes the current project state for dissertation reporting.
It now reflects the **full working implementation**, including authentication,
MongoDB Atlas persistence, provider routing, age-policy enforcement, and PDF export.

---

## 1) Project Purpose

Build and evaluate a human-AI co-writing platform where:

- Users remain in creative control.
- AI supports outline, scene generation, and revision.
- Content policy is enforced through age-aware rules.

---

## 2) Technology Snapshot

- **Frontend:** Next.js 14, TypeScript, Tailwind CSS
- **Backend:** FastAPI, Pydantic, Motor (MongoDB)
- **Storage:** MongoDB Atlas (`users` collection)
- **Auth:** JWT Bearer tokens
- **LLM Access:**
  - OpenRouter for standard model paths
  - Venice direct endpoint for `venice/...` model paths
  - Trinity timeout fallback to Venice for slow Trinity requests
- **Export:** Client-side PDF via `jspdf`

---

## 3) What Users Can Do

1. Register/sign in using Gmail and age.
2. Access protected writing workspace.
3. Generate story outline and beats from seed prompt.
4. Generate scenes iteratively.
5. Revise scenes via structured feedback.
6. Export generated content as PDF.

---

## 4) System Features (Implemented)

### Authentication and Access

- Register: name, age, Gmail, password
- Login: existing user validation
- Session hydration via `/auth/me`
- Guarded workspace route (`/`)

### Content Policy

- `gore` and `erotic` restricted to users aged **16+**
- Enforced both:
  - Frontend visibility filtering
  - Backend authorization/policy check

### Generation Pipeline

- Single-model pipeline architecture with model selection by genre
- Scene word cap set to ~1200 words
- Adult genres use adult model path (Venice)
- Revision for adult genres also routed to adult/Venice model
- Trinity requests use timeout fallback:
  - `TRINITY_FALLBACK_TIMEOUT_SECONDS=20`
  - fallback to `VENICE_FALLBACK_MODEL` (`venice/venice-uncensored`)

### Usability

- Error banners and loading states
- New story reset flow
- PDF export button in workspace header

---

## 5) Frontend Structure (Current)

```text
frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                 # guarded workspace
│   ├── login/page.tsx           # sign in / sign up
│   └── globals.css
├── components/
│   ├── Providers.tsx
│   ├── AuthGuard.tsx
│   ├── StoryWorkspace.tsx
│   ├── StorySetupForm.tsx
│   ├── OutlineViewer.tsx
│   ├── SceneWriter.tsx
│   └── RevisionPanel.tsx
├── contexts/
│   └── AuthContext.tsx
├── hooks/
│   └── useStoryState.ts
├── lib/
│   ├── api.ts
│   ├── authStorage.ts
│   └── storyState.ts
└── types/
    ├── story.ts
    └── auth.ts
```

---

## 6) Backend Structure (Current)

```text
backend/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── auth/
│   │   ├── deps.py
│   │   └── security.py
│   ├── routers/
│   │   └── auth.py
│   ├── services/
│   │   ├── user_service.py
│   │   ├── story_service.py
│   │   └── orchestration_service.py
│   ├── pipelines/
│   │   └── single_model_pipeline.py
│   ├── providers/
│   │   └── openrouter_provider.py
│   ├── policies/
│   │   └── genre_access.py
│   └── models/
│       ├── api_models.py
│       ├── user_models.py
│       └── pipeline_models.py
└── .env
```

---

## 7) Frontend–Backend Communication

### Public Endpoints

- `GET /health`
- `POST /auth/register`
- `POST /auth/login`

### Authenticated Endpoints (Bearer token)

- `GET /auth/me`
- `POST /generate/outline`
- `POST /generate/scene`
- `POST /revise/scene`

### Request Flow

1. Frontend auth call -> backend validates user -> returns JWT.
2. Frontend stores token and calls `/auth/me`.
3. Story calls include bearer token.
4. Backend validates token, loads user, applies policy, then runs pipeline.

---

## 8) Environment & Model Configuration

### Backend `.env` (core)

- `MONGODB_URI` / `MONGODB_DB_NAME`
- `OPENROUTER_API_KEY`
- `VENICE_API_KEY`
- `WRITER_MODEL`
- `REVISOR_MODEL`
- `ADULT_MODEL=venice/venice-uncensored` (example Venice path)
- `VENICE_FALLBACK_MODEL=venice/venice-uncensored`
- `TRINITY_FALLBACK_TIMEOUT_SECONDS=20`
- `JWT_SECRET`, `JWT_ALGORITHM`, `JWT_EXPIRE_MINUTES`

### Frontend `.env`

- `NEXT_PUBLIC_API_BASE_URL=http://localhost:8000`

---

## 9) Reliability and Safety Notes

- Backend now resolves `.env` from backend path explicitly (prevents wrong-CWD config issues).
- API timeout logic in frontend increased to reduce false timeout errors on slow startup/reload.
- Provider-level Trinity timeout fallback added to reduce failed/slow generation UX.
- Sensitive patterns updated in `.gitignore` to reduce secret leakage risk.

---

## 10) Testing Status

See root `TEST_REPORT.md` for executed tests and planned automated coverage.

Current confidence comes from:

- Runtime endpoint verification (auth + generation + revision)
- Manual black-box flow checks
- Lint/build checks during iteration

---

## 11) Known Constraints

- Passwords are currently stored plain text by explicit project decision.
  - acceptable for controlled local research only
  - not production-secure
- No full automated test suite committed yet (planned next phase).

---

## 12) Dissertation Relevance

This implementation supports study of:

- human authorship preservation in AI collaboration
- age-aware content governance
- practical model orchestration across providers
- usability of iterative co-writing workflows

---

## 13) Status

**Current status:** Active, functional prototype with full-stack auth + generation flow.  
**Last updated:** April 2026 (runtime-aligned summary).
