# Frontend Architecture Documentation

## System Overview

This document describes the frontend architecture for the AI Story Co-Creation System, designed as part of a dissertation on age-adaptive and ethically constrained narrative generation.

## Design Principles

### 1. Human-Centered Design
- User maintains creative control as "creative director"
- AI serves as collaborative assistant, not autonomous author
- Clear distinction between human input and AI generation
- Transparent workflow with explicit user actions

### 2. Research-Grade Quality
- Clean, maintainable codebase suitable for academic review
- Comprehensive TypeScript typing for reliability
- Well-documented components and functions
- Modular architecture for extensibility

### 3. Simplicity and Clarity
- Minimal dependencies (no heavy UI frameworks)
- Straightforward state management without Redux/MobX
- Clear component responsibilities
- Academic aesthetic over visual complexity

## Technology Choices

### Next.js 14 (App Router)
- Modern React framework with excellent TypeScript support
- Server-side rendering capabilities for future optimization
- Built-in routing and optimization
- Strong community and documentation

### TypeScript
- Type safety prevents runtime errors
- Enhanced IDE support and autocomplete
- Self-documenting code through types
- Better refactoring capabilities

### Tailwind CSS
- Utility-first approach for rapid development
- Consistent design system
- No CSS-in-JS complexity
- Easy customization

### Custom State Management
- React hooks for local state
- No external state library needed
- Simpler mental model
- Easier to understand for research purposes

## Architecture Layers

### 1. Presentation Layer (Components)

#### StorySetupForm
**Purpose:** Capture initial story parameters

**Responsibilities:**
- Display age band dropdown (7-9, 10-12, 13-15, 16+)
- Display genre dropdown (fantasy, mystery, sci-fi, adventure, realistic)
- Capture seed idea via textarea
- Validate input before submission
- Trigger outline generation

**State:** Local form state only

#### OutlineViewer
**Purpose:** Display generated outline and story structure

**Responsibilities:**
- Render outline text in readable format
- Display structured story beats as ordered list
- Provide action to generate first scene
- Show current scene number

**Props:** Outline data, beats array, callbacks

#### SceneWriter
**Purpose:** Display and edit scene content

**Responsibilities:**
- Show current scene number
- Render scene text in editable textarea
- Track character count
- Allow direct editing by user
- Trigger next scene generation

**State:** Local editable text (synced with parent)

#### RevisionPanel
**Purpose:** Capture user feedback for AI revision

**Responsibilities:**
- Provide pacing controls (faster/slower/same)
- Provide tone controls (warmer/darker/funnier/more mysterious/same)
- Provide vocabulary controls (simpler/same/richer)
- Capture free-form notes
- Display revised text when available
- Allow acceptance of revisions

**State:** Local feedback form state

#### StoryWorkspace
**Purpose:** Orchestrate the complete workflow

**Responsibilities:**
- Manage overall layout (3-column grid)
- Coordinate component interactions
- Display errors and loading states
- Provide "New Story" reset functionality
- Handle workflow progression

**State:** Delegates to useStoryState hook

### 2. State Management Layer (Hooks)

#### useStoryState Hook
**Purpose:** Centralized story state management

**State Structure:**
```typescript
{
  age_band: AgeBand | null
  genre: Genre | null
  seed: string
  outline: string | null
  beats: StoryBeat[]
  scene_number: number
  scene_text: string | null
  revised_text: string | null
  feedback: Feedback | null
}
```

**Actions:**
- `updateSetup()` - Update story parameters
- `handleGenerateOutline()` - Generate outline from seed
- `handleGenerateScene()` - Generate specific scene
- `handleReviseScene()` - Revise scene with feedback
- `acceptRevision()` - Apply revised text
- `updateCurrentSceneText()` - Persist direct scene edits into scene history
- `clearError()` - Dismiss error messages
- `resetStory()` - Start new story

**Loading States:**
- `isLoading` - Boolean flag for async operations
- `error` - Error message string or null

### 3. Data Layer (API Client)

#### lib/api.ts
**Purpose:** Abstract backend communication

**Functions:**
- `checkHealth()` - Verify backend availability
- `generateOutline()` - POST to /generate/outline
- `generateScene()` - POST to /generate/scene
- `reviseScene()` - POST to /revise/scene

**Error Handling:**
- Custom `APIRequestError` class
- HTTP status code tracking
- Network error detection
- JSON parsing error handling

**Configuration:**
- Base URL from environment variable
- JSON content-type headers
- Proper error response parsing

### 4. Type System (types/story.ts)

#### Core Types
- `AgeBand` - Age range literals
- `Genre` - Story genre literals
- `PacingFeedback` - Pacing adjustment options
- `ToneFeedback` - Tone adjustment options
- `VocabularyFeedback` - Vocabulary complexity options

#### Interfaces
- `Feedback` - User revision preferences
- `StoryBeat` - Structured narrative moment
- `StoryState` - Complete application state
- `GenerateOutlineRequest/Response` - API contracts
- `GenerateSceneRequest/Response` - API contracts
- `ReviseSceneRequest/Response` - API contracts
- `APIError` - Error response structure

## Data Flow

### Outline Generation Flow
```
User fills form → StorySetupForm
  ↓
Submit → StoryWorkspace.handleSetupSubmit()
  ↓
useStoryState.updateSetup() → Update state
  ↓
useStoryState.handleGenerateOutline() → API call
  ↓
api.generateOutline() → POST /generate/outline
  ↓
Response → Update state with outline + beats
  ↓
OutlineViewer renders → Display outline
```

### Scene Generation Flow
```
User clicks "Write Scene N" → OutlineViewer
  ↓
useStoryState.handleGenerateScene(N)
  ↓
api.generateScene() → POST /generate/scene
  ↓
Response → Update state with scene_text + scenes[]
  ↓
SceneWriter renders → Display editable scene
```

### Provider Fallback Flow
```text
Frontend generation request
  ↓
FastAPI pipeline calls provider.complete()
  ↓
If model contains "trinity", wait up to TRINITY_FALLBACK_TIMEOUT_SECONDS (20)
  ↓
On timeout → retry same prompt with VENICE_FALLBACK_MODEL
  ↓
Return first successful output to frontend
```

### Revision Flow
```
User adjusts feedback controls → RevisionPanel
  ↓
User clicks "Revise Scene" → Submit feedback
  ↓
useStoryState.handleReviseScene(feedback)
  ↓
api.reviseScene() → POST /revise/scene
  ↓
Response → Update state with revised_text
  ↓
RevisionPanel displays revised version
  ↓
User clicks "Accept Revision"
  ↓
useStoryState.acceptRevision() → Replace scene_text
```

## Error Handling Strategy

### API Errors
- Network failures caught and displayed
- HTTP errors parsed for detail messages
- User-friendly error messages
- Dismissible error notifications

### Validation
- Form validation before submission
- Required field checking
- State validation before API calls

### Loading States
- Disabled buttons during operations
- Loading indicators on buttons
- Prevents duplicate requests

## Styling Architecture

### Tailwind Configuration
- Custom primary color palette (blues)
- Extended theme for consistency
- Responsive breakpoints
- Focus states for accessibility

### Component Styling Patterns
- Consistent spacing (p-4, p-6, gap-3, gap-6)
- Border radius (rounded-md, rounded-lg)
- Shadow hierarchy (shadow-sm for cards)
- Color semantics (red for errors, green for success)

### Typography
- Font sizes: text-sm, text-base, text-lg, text-xl, text-3xl
- Font weights: font-medium, font-semibold, font-bold
- Line heights: leading-relaxed for readability
- Font families: font-serif for scene text

## Accessibility Considerations

- Semantic HTML elements
- Proper label associations
- Focus states on interactive elements
- Keyboard navigation support
- Color contrast compliance
- Disabled state indicators

## Performance Considerations

- React 18 concurrent features
- Component-level code splitting (Next.js automatic)
- Minimal re-renders through proper state management
- No unnecessary dependencies
- Efficient list rendering with keys

## Testing Strategy (Future Work)

### Unit Tests
- Component rendering
- Hook state transitions
- API client error handling
- Utility function correctness

### Integration Tests
- Complete workflow paths
- API integration
- Error scenarios
- State persistence

### E2E Tests
- User journey from setup to revision
- Multi-scene story creation
- Error recovery

## Extensibility Points

### Adding New Genres
1. Update `Genre` type in `types/story.ts`
2. Add to `GENRES` array in `StorySetupForm.tsx`

### Adding New Age Bands
1. Update `AgeBand` type in `types/story.ts`
2. Add to `AGE_BANDS` array in `StorySetupForm.tsx`

### Adding New Feedback Options
1. Update feedback types in `types/story.ts`
2. Add to option arrays in `RevisionPanel.tsx`

### Adding New API Endpoints
1. Define request/response types in `types/story.ts`
2. Add function to `lib/api.ts`
3. Add action to `useStoryState` hook

## Security Considerations

- Environment variables for configuration
- No sensitive data in client code
- HTTPS for production deployment
- Input sanitization on backend
- CORS configuration on backend

## Deployment Considerations

### Development
```bash
npm run dev
```

### Production Build
```bash
npm run build
npm start
```

### Environment Variables
- `NEXT_PUBLIC_API_BASE_URL` - Backend URL
- Must be set at build time for static optimization

### Hosting Options
- Vercel (recommended for Next.js)
- Netlify
- Self-hosted Node.js server
- Docker container

## Future Enhancements

### Potential Features
- Story export (PDF, DOCX)
- Save/load story drafts
- Multiple story management
- Collaborative editing
- Version history
- Undo/redo functionality
- Real-time collaboration
- Analytics dashboard

### Technical Improvements
- Server-side rendering for SEO
- Progressive Web App features
- Offline support
- Optimistic UI updates
- WebSocket for real-time updates
- Internationalization (i18n)

## Research Implications

### Ethical Considerations
- User maintains authorship
- AI role is clearly defined
- Age-appropriate content filtering
- Transparent AI involvement

### Data Collection (Future)
- User interaction patterns
- Revision frequency and types
- Age band preferences
- Genre popularity
- Session duration

### Evaluation Metrics
- User satisfaction
- Creative control perception
- Story quality assessment
- Age-appropriateness validation
- System usability (SUS)

## Conclusion

This architecture provides a solid foundation for research into AI-assisted storytelling. The clean separation of concerns, comprehensive typing, and modular design make it suitable for both academic evaluation and future extension.

The system successfully balances AI capabilities with human creative control, providing a transparent and ethical framework for co-creative narrative generation.
