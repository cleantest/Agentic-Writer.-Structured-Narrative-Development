# User Workflow Documentation

## Complete Story Co-Creation Journey

This document describes the step-by-step user experience through the AI Story Co-Creation System.

## Workflow Stages

### Stage 1: Story Setup
**User Actions:**
1. Opens application at `http://localhost:3000`
2. Sees three-panel layout with Story Setup form on left
3. Selects age band from dropdown (e.g., "10-12 years")
4. Selects genre from dropdown (e.g., "fantasy")
5. Types story seed idea in textarea (e.g., "A young wizard discovers a hidden library")
6. Clicks "Generate Outline" button

**System Response:**
- Button shows "Generating..." state
- API request sent to `/generate/outline`
- Loading indicator prevents duplicate submissions

**Success State:**
- Outline appears in center panel
- Story beats displayed as numbered list
- "Write Scene 1" button becomes available

**Error State:**
- Red error banner appears at top
- Error message explains issue
- User can dismiss error and retry

---

### Stage 2: Outline Review
**User Actions:**
1. Reads generated outline text
2. Reviews structured story beats
3. Evaluates if outline matches vision
4. Clicks "Write Scene 1" to proceed

**System Response:**
- Button shows "Generating..." state
- API request sent to `/generate/scene`
- Scene number tracked in state

**Success State:**
- Scene text appears in center panel
- Editable textarea with scene content
- Character count displayed
- Revision panel becomes active on right

---

### Stage 3: Scene Writing & Editing
**User Actions:**
1. Reads generated scene text
2. Can edit text directly in textarea
3. Makes manual adjustments if desired
4. Reviews scene content

**User Options:**
- **Option A:** Accept scene as-is, click "Generate Scene 2"
- **Option B:** Request AI revision using right panel
- **Option C:** Manually edit and then generate next scene

**System State:**
- Scene text is editable at all times
- Changes are tracked locally
- User maintains full control over content

---

### Stage 4: AI-Assisted Revision (Optional)
**User Actions:**
1. Adjusts pacing dropdown (faster/slower/same)
2. Adjusts tone dropdown (warmer/darker/funnier/more mysterious/same)
3. Adjusts vocabulary dropdown (simpler/same/richer)
4. Adds specific notes in textarea (optional)
5. Clicks "Revise Scene" button

**System Response:**
- Button shows "Revising..." state
- API request sent to `/revise/scene`
- Original scene remains visible

**Success State:**
- Revised text appears in green-highlighted box
- Original scene text unchanged
- "Accept Revision" button appears

**User Decision:**
- **Accept:** Clicks "Accept Revision" → revised text replaces original
- **Reject:** Ignores revision, keeps original or manually edits

---

### Stage 5: Story Continuation
**User Actions:**
1. With scene finalized, clicks "Generate Scene 2"
2. Reviews new scene
3. Edits or revises as needed
4. Continues pattern for subsequent scenes

**System Response:**
- Scene number increments
- New scene generated with context from previous scenes
- Workflow repeats from Stage 3

**Iteration:**
- User can generate as many scenes as needed
- Each scene can be revised multiple times
- Full creative control maintained throughout

---

### Stage 6: Starting New Story
**User Actions:**
1. Clicks "New Story" button in header
2. Confirms intention (if implemented)

**System Response:**
- All state cleared
- Returns to Story Setup form
- Ready for new story creation

---

## Workflow Diagram (Text-Based)

```
┌─────────────────────────────────────────────────────────────┐
│                     APPLICATION START                        │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGE 1: STORY SETUP                                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Select Age Band                                     │  │
│  │ • Select Genre                                        │  │
│  │ • Enter Seed Idea                                     │  │
│  │ • Click "Generate Outline"                            │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGE 2: OUTLINE REVIEW                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Read Outline                                        │  │
│  │ • Review Story Beats                                  │  │
│  │ • Click "Write Scene 1"                               │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGE 3: SCENE WRITING                                     │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Read Generated Scene                                │  │
│  │ • Edit Text (Optional)                                │  │
│  │ • Decide: Accept / Revise / Edit                      │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────┬───────────────────────────────────┬───────────────┘
          │                                   │
          │ Revise                            │ Accept
          ▼                                   │
┌─────────────────────────────────────┐      │
│  STAGE 4: AI REVISION               │      │
│  ┌──────────────────────────────┐  │      │
│  │ • Adjust Pacing              │  │      │
│  │ • Adjust Tone                │  │      │
│  │ • Adjust Vocabulary          │  │      │
│  │ • Add Notes                  │  │      │
│  │ • Click "Revise Scene"       │  │      │
│  └──────────────────────────────┘  │      │
│  ┌──────────────────────────────┐  │      │
│  │ • Review Revised Text        │  │      │
│  │ • Accept or Reject           │  │      │
│  └──────────────────────────────┘  │      │
└─────────┬───────────────────────────┘      │
          │                                   │
          └───────────────┬───────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGE 5: CONTINUE STORY                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Click "Generate Scene N+1"                          │  │
│  │ • Repeat Stages 3-4 for each scene                    │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────┬───────────────────────────────────────┘
                      │
                      │ Loop back to Stage 3
                      │ or
                      ▼
┌─────────────────────────────────────────────────────────────┐
│  STAGE 6: NEW STORY                                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ • Click "New Story"                                   │  │
│  │ • Return to Stage 1                                   │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

## User Control Points

Throughout the workflow, the user maintains control through:

1. **Initial Direction** - Seed idea defines story direction
2. **Outline Approval** - User reviews before proceeding
3. **Direct Editing** - All text is editable at any time
4. **Revision Feedback** - Specific guidance for AI adjustments
5. **Revision Acceptance** - User decides whether to apply changes
6. **Scene Progression** - User controls when to move forward
7. **Story Reset** - Can start over at any time

## AI Assistance Points

The AI provides assistance at:

1. **Outline Generation** - Structured story framework
2. **Scene Generation** - Initial scene content
3. **Scene Revision** - Adjustments based on feedback

## Key Design Decisions

### Why This Workflow?

1. **Structured Progression** - Clear stages prevent confusion
2. **User Agency** - Human always in control
3. **Iterative Refinement** - Multiple revision opportunities
4. **Transparency** - Clear distinction between human and AI contributions
5. **Flexibility** - Can edit manually or use AI assistance

### Alternative Workflows Considered

1. **Fully Automated** - AI generates entire story
   - Rejected: Removes human authorship
   
2. **Prompt-Only** - Single prompt generates everything
   - Rejected: Insufficient user control
   
3. **Paragraph-by-Paragraph** - More granular generation
   - Rejected: Too tedious for users

4. **Free-Form** - No structured stages
   - Rejected: Confusing for users

## Error Recovery

### Network Errors
- User sees error message
- Can retry operation
- State preserved

### Invalid Input
- Validation prevents submission
- Clear error messages
- Form remains editable

### Backend Errors
- Detailed error message displayed
- User can adjust input and retry
- No data loss

## Session Management

### Current Implementation
- State stored in React component
- Lost on page refresh
- Suitable for single-session use

### Future Enhancement
- Local storage persistence
- Save/load functionality
- Multiple story management

## Accessibility Workflow

- Keyboard navigation supported
- Screen reader compatible
- Focus management
- Clear visual feedback
- Error announcements

## Mobile Considerations

- Responsive layout adapts to screen size
- Touch-friendly controls
- Readable text sizes
- Scrollable panels

## Performance Expectations

- Outline generation: 3-10 seconds
- Scene generation: 5-15 seconds
- Scene revision: 5-15 seconds
- UI interactions: Instant

## Conclusion

This workflow balances structure with flexibility, providing clear guidance while maintaining user agency. The iterative nature supports creative exploration while the AI assistance reduces cognitive load and writer's block.
