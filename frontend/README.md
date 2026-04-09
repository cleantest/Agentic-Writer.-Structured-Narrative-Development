# AI Story Co-Creation - Frontend

Next.js frontend for the Wan-Shi Tong co-writing system.  
Users authenticate, generate outlines/scenes, revise output, and export text to PDF.

## Current Features

- Login and sign-up UI (`/login`)
- JWT session handling in browser (`localStorage`)
- Protected writing workspace (`AuthGuard`)
- Story setup (age band, genre, seed)
- Outline generation with beats
- Scene generation and revision flow
- Adult genre visibility controls in UI (`gore`, `erotic` for 16+)
- Backend model fallback support (Trinity primary with Venice fallback after timeout)
- Export generated content to PDF

## Stack

- Next.js 14 (App Router)
- React 18
- TypeScript
- Tailwind CSS
- jsPDF (PDF export)

## Project Structure

```text
frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx
│   ├── login/page.tsx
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

## Setup

1. Install dependencies:

```bash
npm install
```

2. Configure environment:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

3. Run:

```bash
npm run dev
```

Open: `http://localhost:3000`

## Backend API Contract

### Public endpoints

- `GET /health`
- `POST /auth/register`
- `POST /auth/login`

### Authenticated endpoints (Bearer token)

- `GET /auth/me`
- `POST /generate/outline`
- `POST /generate/scene`
- `POST /revise/scene`

`lib/api.ts` injects the bearer token for protected endpoints automatically.

## Auth and Session Notes

- Successful login/register stores `access_token` in `localStorage`.
- App bootstraps user state with `/auth/me`.
- If unauthenticated, workspace redirects to `/login`.

## UI Policy Notes

- Under-16 users do not see adult genres in setup form.
- Backend enforces the same rule server-side for security.

## Scripts

- `npm run dev` - start dev server
- `npm run build` - production build
- `npm start` - run production build

## Troubleshooting

- If build cache/chunk errors occur, clear `.next` and rebuild.
- Ensure backend is running on the URL set in `NEXT_PUBLIC_API_BASE_URL`.
- Verify token/session by checking `/auth/me` returns `200`.

## Related Docs

- `PROJECT_SUMMARY.md` - high-level implementation summary
- `ARCHITECTURE.md` - technical architecture details
- backend `README.md` - provider routing and fallback configuration
- root `TEST_REPORT.md` - testing performed and planned
