# Full-Stack Implementation Design

This file is the project-level design and implementation reference for the
current system state, covering **frontend**, **backend**, and their communication.

---

## 1) System Summary

The project is a web-based AI co-writing system:

- **Frontend**: Next.js + TypeScript + Tailwind (`frontend/`)
- **Backend**: FastAPI + Motor (MongoDB Atlas) (`backend/`)
- **LLM providers**:
  - OpenRouter for standard models
  - Venice for adult model paths (`venice/...`)
  - Venice as timeout fallback for Trinity requests
- **Auth**: JWT bearer tokens
- **Policy**: `gore` and `erotic` are restricted to users age **16+**

---

## 2) Frontend Design

### 2.1 Core files

- `app/layout.tsx`  
  Root layout + global providers
- `app/page.tsx`  
  Protected home route (`AuthGuard` + `StoryWorkspace`)
- `app/login/page.tsx`  
  Login / sign-up UI
- `components/AuthGuard.tsx`  
  Redirects unauthenticated users to `/login`
- `components/StoryWorkspace.tsx`  
  Main writing UI orchestration
- `components/StorySetupForm.tsx`  
  Age band, genre, seed input
- `hooks/useStoryState.ts`  
  Story state + generation/revision actions
- `lib/api.ts`  
  API client, auth token injection, timeout handling
- `contexts/AuthContext.tsx`  
  Session state (`user`, `login`, `register`, `logout`)

### 2.2 Frontend behavior

- Login/register stores JWT in `localStorage`.
- API client automatically adds `Authorization: Bearer <token>` to protected calls.
- `AuthGuard` blocks access to writing page unless logged in.
- Story workflow:
  1. Setup (age band + genre + seed)
  2. Outline generation
  3. Scene generation
  4. Revision
  5. Optional PDF export

### 2.3 Frontend policy UX

- For users under 16:
  - `gore` / `erotic` are hidden in genre selection
  - `16+` age band is hidden in setup
- Backend still enforces policy authoritatively.

---

## 3) Backend Design

### 3.1 Core files

- `app/main.py`  
  FastAPI entrypoint, CORS, lifespan, route wiring
- `app/config.py`  
  `.env` settings (OpenRouter, Venice, Mongo, JWT, models)
- `app/database.py`  
  MongoDB connection + startup ping + users index
- `app/routers/auth.py`  
  `/auth/register`, `/auth/login`, `/auth/me`
- `app/auth/deps.py`  
  JWT dependency and current-user resolver
- `app/services/user_service.py`  
  User persistence operations
- `app/pipelines/single_model_pipeline.py`  
  Outline/scene/revision execution logic
- `app/providers/openrouter_provider.py`  
  Provider routing:
  - OpenRouter default
  - Venice when model starts with `venice/`
  - Trinity timeout fallback to `VENICE_FALLBACK_MODEL` after `TRINITY_FALLBACK_TIMEOUT_SECONDS`
- `app/policies/genre_access.py`  
  Age gate for adult genres

### 3.2 Data model (users collection)

Stored in MongoDB Atlas:

- `name`
- `age`
- `email`
- `password` (currently plain text by project choice)
- `created_at`

### 3.3 Runtime model selection

- Standard genres (`fantasy`, `mystery`, `sci-fi`, `adventure`, `realistic`):
  - writer: `WRITER_MODEL`
  - revision: `REVISOR_MODEL`
- Adult genres (`gore`, `erotic`):
  - writer: `ADULT_MODEL`
  - revision: `ADULT_MODEL` (Venice path supported)
- Timeout fallback behavior:
  - Trigger condition: selected model name contains `trinity`
  - Timeout: `TRINITY_FALLBACK_TIMEOUT_SECONDS` (currently `20`)
  - Fallback target: `VENICE_FALLBACK_MODEL` (default `venice/venice-uncensored`)

---

## 4) Frontend ↔ Backend Communication Contract

### 4.1 Base URL and env

- Frontend uses: `NEXT_PUBLIC_API_BASE_URL`
- Backend loads config from `backend/.env` via absolute path in `config.py`
- Mongo uses: `MONGODB_URI`, `MONGODB_DB_NAME`

### 4.2 Auth flow

1. `POST /auth/register` or `POST /auth/login`
2. Backend returns `{ access_token, user }`
3. Frontend stores token
4. Frontend calls `GET /auth/me` to hydrate session

### 4.3 Protected generation flow

All require bearer token:

- `POST /generate/outline`
- `POST /generate/scene`
- `POST /revise/scene`

On each request backend:

1. Validates JWT
2. Loads user from Mongo
3. Applies genre policy (`age >= 16` for adult genres)
4. Executes pipeline
5. If Trinity exceeds timeout, falls back to Venice
6. Returns generated text

### 4.4 Error semantics

- `401`: invalid/missing auth
- `403`: adult genre age restriction
- `409`: duplicate email on register
- `502`: upstream model/provider failure
- frontend `APIRequestError` surfaces errors in UI

---

## 5) Sequence Diagrams (Logical)

### 5.1 Login

```text
Browser -> Frontend Login UI -> POST /auth/login -> FastAPI
FastAPI -> Mongo (users find by email) -> token issue -> Frontend
Frontend -> store token -> GET /auth/me -> FastAPI -> Mongo -> user profile
Frontend -> route to writing page
```

### 5.2 Generate scene

```text
Frontend -> POST /generate/scene (Bearer token)
FastAPI -> JWT decode -> load user -> policy check
FastAPI -> SingleModelPipeline -> provider (OpenRouter/Venice)
provider -> model response -> FastAPI -> Frontend
Frontend -> updates scene state
```

---

## 6) Operational Notes

- Start backend from `backend/` with venv active:
  - `venv\Scripts\python -m app.main`
- Start frontend from `frontend/`:
  - `npm run dev`
- If Next build cache issues occur, delete `.next` and rebuild.
- Restart backend after `.env` model changes.

---

## 7) Verification Checklist (Current Architecture)

- [x] Auth endpoints working (`register`, `login`, `me`)
- [x] Mongo Atlas URI loaded from `backend/.env`
- [x] JWT-protected generation routes
- [x] Adult genre restriction (`age >= 16`) enforced server-side
- [x] Adult model path supports Venice (`venice/...` + `VENICE_API_KEY`)
- [x] Trinity requests auto-fallback to Venice after timeout
- [x] Frontend guards unauthenticated users
- [x] Frontend hides adult options for under-16 users
- [x] Export-to-PDF available in workspace

---

## 8) Scope/Tradeoff Notes

- Passwords are currently stored in plain text by explicit project request.
  - Suitable for controlled research/local use only.
  - Not suitable for production security standards.

---

## 9) Status

**Design coverage:** Frontend + Backend + communication path  
**Document purpose:** authoritative implementation map for dissertation reference
