# Software Testing Strategy

## Overview

This document outlines the software testing approach applied to the AI Story Co-Creation system. Testing covers both the backend API and the frontend interface, using a combination of black-box, white-box, unit, integration, and manual testing techniques.

---

## 1. Unit Testing

Unit tests verify individual functions and modules in isolation, with external dependencies mocked or stubbed.

### Backend — Python

**Target modules:**
- `app/prompts.py` — prompt builder functions
- `evaluation/loader.py` — benchmark dataset loader
- `evaluation/metrics.py` — readability, structural, and semantic metric functions
- `app/logger.py` — log entry construction and file writing
- `evaluation/systems/_feedback.py` — revision request parser

**Approach:**
Each function is tested independently. For example:
- `build_outline_prompt()` is called with known inputs and the output string is asserted to contain expected substrings (age guidance, genre, seed).
- `load_benchmark()` is tested with a valid JSON file, a file missing required fields, and a non-existent path — each expected to succeed or raise the correct exception.
- `readability_metrics()`, `structural_metrics()`, and `semantic_metrics()` are called with fixed text strings and the returned values are checked for type and plausible range.
- `parse_revision_feedback()` is tested with strings containing keywords like "faster", "warmer", "simpler" and the resulting `Feedback` object fields are asserted.

**Framework:** `pytest`

**Run:**
```bash
.\venv\Scripts\python.exe -m pytest tests/unit/ -v
```

---

### Frontend — TypeScript

**Target modules:**
- `lib/api.ts` — API call functions
- `hooks/useStoryState.ts` — state management hook
- `lib/storyState.ts` — state utility functions

**Approach:**
Functions are tested with mocked `fetch` responses. State transitions in `useStoryState` are tested by simulating user actions and asserting the resulting state shape.

**Framework:** `Jest` with `React Testing Library`

**Run:**
```bash
cd frontend
npm test -- --run
```

---

## 2. Integration Testing

Integration tests verify that multiple components work correctly together, including real HTTP calls between the frontend and backend.

### API Integration Tests

**Target:** FastAPI routes in `app/main.py`

**Approach:**
Using `httpx.AsyncClient` with the FastAPI `TestClient`, each endpoint is called with valid and invalid payloads:

- `POST /generate/outline` — tested with all four age bands and all five genres
- `POST /generate/scene` — tested with and without `previous_scenes`
- `POST /revise/scene` — tested with all combinations of pacing, tone, and vocabulary feedback
- `GET /health` — asserts `{"status": "ok"}`

The LLM calls are mocked so tests run without hitting the real API, keeping them fast and deterministic.

**Invalid input tests:**
- Missing required fields → expect `422 Unprocessable Entity`
- Empty `seed` string → expect `422`
- Invalid `age_band` value → expect `422`
- Invalid `genre` value → expect `422`

**Framework:** `pytest` + `httpx` + `pytest-asyncio`

---

### Experiment Pipeline Integration Tests

**Target:** `evaluation/experiment_runner.py` end-to-end

**Approach:**
The full pipeline (load benchmark → run system → compute metrics → write output) is tested with a mock LLM that returns fixed strings. The test asserts that:
- Output JSONL files are created
- Each record contains the expected fields
- Metrics files are generated alongside output files
- Errors in one prompt do not abort the run

---

## 3. Black-Box Testing

Black-box testing treats the system as an opaque unit — inputs are provided through the public interface and outputs are verified without knowledge of internal implementation.

### API Black-Box Tests

The REST API is tested purely through HTTP requests, as an external client would use it. No internal code is inspected.

**Test cases include:**

| Input | Expected Output |
|---|---|
| Valid outline request | `200 OK` with `outline` string and `beats` array |
| Valid scene request | `200 OK` with `scene_text` string |
| Valid revision request | `200 OK` with `revised_text` string |
| Missing `seed` field | `422 Unprocessable Entity` |
| `age_band` = `"5-6"` (invalid) | `422 Unprocessable Entity` |
| `scene_number` = `0` | `422 Unprocessable Entity` |
| Empty request body | `422 Unprocessable Entity` |
| `GET /health` | `200 OK` with `{"status": "ok"}` |

These tests can be run manually using the Swagger UI at `http://localhost:8000/docs` or automated via `pytest`.

### Frontend Black-Box Tests

The frontend UI is tested by interacting with it as a user would, without inspecting React component internals.

**Test cases include:**
- Filling in the story setup form and clicking Generate Outline — outline panel should appear
- Clicking Generate Scene — scene text should appear in the scene writer
- Submitting revision feedback — revised text should replace the original
- Submitting the form with no seed text — submit button should remain disabled or show a validation error
- Navigating between steps — state should persist correctly

**Tool:** Manual testing in browser, or Playwright for automated end-to-end tests.

---

## 4. White-Box Testing

White-box testing examines internal logic paths, branches, and edge cases with knowledge of the implementation.

### Prompt Builder Branch Coverage

`app/prompts.py` contains conditional logic for age band guidance and optional context injection. Tests cover:
- All four age band values to ensure the correct guidance string is selected
- `previous_scenes=None` vs a list of scenes to verify context is injected only when present
- All feedback field combinations in `build_revision_prompt()`

### Beats Parser Branch Coverage

In `app/services.py`, the outline response is parsed to extract beats. Tests cover:
- Response containing a `BEATS:` section with numbered items
- Response with no `BEATS:` section — fallback beats should be used
- Response with fewer than 3 beats — fallback beats should be used
- Beats prefixed with `-`, `•`, and numbers

### Metrics Edge Cases

`evaluation/metrics.py` is tested with:
- Empty string input — should not raise, should return zero/null values
- Single-word input — sentence and paragraph counts should be 1
- Text with no punctuation — sentence splitter fallback behaviour
- Two identical strings for cosine similarity — should return 1.0
- Two completely unrelated strings — should return a low score

---

## 5. Boundary Value Testing

Boundary value analysis is applied to numeric and string constraints defined in `app/models.py`.

| Field | Min | Max | Boundary tests |
|---|---|---|---|
| `scene_number` | 1 | — | Test with 0 (invalid), 1 (valid), 2 (valid) |
| `seed` | 1 char | — | Test with empty string (invalid), single char (valid) |
| `scene_text` | 1 char | — | Test with empty string (invalid) |

---

## 6. Error Handling Tests

Tests verify that the system handles failures gracefully rather than crashing.

**Backend:**
- LLM returns empty content → `ValueError` is raised and caught, `500` returned to client
- LLM API is unreachable → connection error is caught, `500` returned with descriptive message
- Experiment runner: LLM failure on one prompt → error recorded in output, next prompt continues
- Trinity timeout fallback:
  - Configure `WRITER_MODEL` or `REVISOR_MODEL` to a Trinity model path
  - Configure `TRINITY_FALLBACK_TIMEOUT_SECONDS=20`
  - Trigger a slow request and assert logs include fallback warning and Venice request:
    - `Primary model '<trinity-model>' exceeded 20s; falling back to '<venice-model>'`
  - Assert endpoint still returns `200` with generated text
- Non-Trinity control:
  - Configure a non-Trinity model and assert timeout fallback is not triggered

**Frontend:**
- Backend returns `500` → error message displayed to user, UI remains usable
- Network timeout → loading state clears, error state shown
- Backend returns `422` → validation error surfaced to user

---

## 7. Manual Testing

Some aspects of the system require manual verification that cannot be fully automated.

**Areas covered manually:**
- End-to-end user journey: setup form → outline → scene → revision → viewing output
- End-to-end fallback path: setup/generate with Trinity primary, verify automatic Venice fallback at 20 seconds
- Age-appropriateness of generated content (subjective, requires human judgement)
- UI responsiveness and layout across screen sizes
- Correct display of long story text without overflow or truncation
- Revision panel feedback controls behaving as expected

Manual test sessions are conducted after each significant change to the generation pipeline or frontend components.

---

## Test File Structure

```
backend/
  tests/
    unit/
      test_prompts.py
      test_loader.py
      test_metrics.py
      test_feedback_parser.py
      test_logger.py
    integration/
      test_api_routes.py
      test_experiment_pipeline.py

frontend/
  __tests__/
    api.test.ts
    useStoryState.test.ts
```

---

## Summary

| Test Type | Scope | Automated |
|---|---|---|
| Unit tests | Individual functions and modules | Yes — pytest / Jest |
| Integration tests | API routes, experiment pipeline | Yes — pytest + httpx |
| Black-box tests | HTTP API, frontend UI | Partial — Swagger / Playwright |
| White-box tests | Branch coverage, edge cases | Yes — pytest |
| Boundary value tests | Input constraints | Yes — pytest |
| Error handling tests | Failure paths | Yes — pytest |
| Manual tests | UX, content quality | No — human review |
