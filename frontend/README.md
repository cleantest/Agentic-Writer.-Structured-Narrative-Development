# AI Story Co-Creation System - Frontend

This is the frontend application for the AI Story Co-Creation System, a research-grade interface for age-adaptive and ethically constrained narrative generation.

## Overview

The frontend provides a structured storytelling workflow that guides users through:

1. **Story Setup** - Define age band, genre, and seed idea
2. **Outline Generation** - AI generates structured story outline with beats
3. **Scene Writing** - Generate and edit individual scenes
4. **AI Revision** - Request AI-assisted revisions with feedback controls
5. **Story Iteration** - Continue building the narrative scene by scene

The user maintains creative control as the "creative director" while the AI assists with generation and revision.

## Technology Stack

- **Next.js 14** - React framework with App Router
- **TypeScript** - Type-safe development
- **React 18** - UI library
- **Tailwind CSS** - Utility-first styling
- **FastAPI Backend** - RESTful API communication

## Project Structure

```
frontend/
├── app/                    # Next.js App Router
│   ├── page.tsx           # Main application page
│   ├── layout.tsx         # Root layout with metadata
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── StorySetupForm.tsx      # Story configuration form
│   ├── OutlineViewer.tsx       # Outline and beats display
│   ├── SceneWriter.tsx         # Scene editing interface
│   ├── RevisionPanel.tsx       # Revision feedback controls
│   └── StoryWorkspace.tsx      # Main orchestration component
├── lib/                   # Utility libraries
│   ├── api.ts            # API client for backend communication
│   └── storyState.ts     # State management utilities
├── types/                 # TypeScript type definitions
│   └── story.ts          # Core story types and interfaces
├── hooks/                 # Custom React hooks
│   └── useStoryState.ts  # Story state management hook
└── styles/                # Additional styles (if needed)
```

## Installation

1. Install dependencies:

```bash
npm install
```

2. Create environment configuration:

```bash
cp .env.example .env
```

3. Configure the API base URL in `.env`:

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

## Development

Start the development server:

```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## Environment Variables

- `NEXT_PUBLIC_API_BASE_URL` - Base URL for the FastAPI backend (default: `http://localhost:8000`)

## API Integration

The frontend communicates with the FastAPI backend through the following endpoints:

- `GET /health` - Health check
- `POST /generate/outline` - Generate story outline from seed
- `POST /generate/scene` - Generate a specific scene
- `POST /revise/scene` - Revise scene based on feedback

All API calls are handled through the `lib/api.ts` client with proper error handling.

## State Management

The application uses a custom React hook (`useStoryState`) for centralized state management without external libraries. The story state includes:

- Story setup (age band, genre, seed)
- Generated outline and beats
- Current scene content
- Revision history and feedback

## Component Architecture

### StorySetupForm
Captures initial story parameters with dropdowns for age band and genre, plus a textarea for the seed idea.

### OutlineViewer
Displays the generated outline text and structured story beats. Provides button to generate the first scene.

### SceneWriter
Shows the current scene with an editable textarea. Users can modify AI-generated content directly. Includes button to generate the next scene.

### RevisionPanel
Provides feedback controls for:
- Pacing (faster/slower/same)
- Tone (warmer/darker/funnier/more mysterious/same)
- Vocabulary (simpler/same/richer)
- Additional notes (free-form text)

Displays revised text and allows users to accept revisions.

### StoryWorkspace
Main orchestration component that manages the workflow and coordinates all child components.

## Styling

The application uses Tailwind CSS with a clean, academic design:

- Minimal color palette focused on blues and grays
- Clear visual hierarchy
- Responsive layout with grid system
- Accessible form controls
- Professional typography

## Type Safety

All components and functions are fully typed with TypeScript:

- `types/story.ts` - Core domain types
- Strict type checking enabled
- No `any` types in production code
- Full IDE autocomplete support

## Building for Production

Build the application:

```bash
npm run build
```

Start the production server:

```bash
npm start
```

## Code Quality

The codebase follows these principles:

- **Modularity** - Clear separation of concerns
- **Type Safety** - Comprehensive TypeScript coverage
- **Documentation** - JSDoc comments on all major functions
- **Maintainability** - Clean, readable code suitable for academic review
- **Simplicity** - No unnecessary abstractions or dependencies

## Research Context

This frontend is designed for a dissertation project on AI-assisted storytelling. Key research considerations:

- **Human Agency** - User maintains creative control throughout
- **Age Adaptation** - Content generation respects age-appropriate constraints
- **Ethical Constraints** - System designed with responsible AI principles
- **Transparency** - Clear distinction between human and AI contributions
- **Iterative Co-Creation** - Structured workflow supports collaborative authorship

## License

This project is part of academic research. Please consult with the project owner regarding usage and distribution.
