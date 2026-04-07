"""
api_models.py
-------------
Pydantic models for FastAPI request/response validation.

Backwards compatibility
-----------------------
The original three request shapes (GenerateOutlineRequest, GenerateSceneRequest,
ReviseSceneRequest) are preserved exactly. All new orchestration fields are
optional with sensible defaults, so existing frontend calls continue to work
without any changes.

New optional fields on every request
-------------------------------------
  pipeline_mode            : Override the global pipeline mode for this request only.
                             Accepts: "single_model" | "planner_writer" |
                                      "writer_editor" | "full_chain"
  enable_planner           : Explicitly enable/disable the planner stage.
                             If omitted, derived from pipeline_mode.
  enable_editor            : Explicitly enable/disable the editor stage.
                             If omitted, derived from pipeline_mode.
  planner_model            : Override the planner model for this request.
  writer_model             : Override the writer model for this request.
  editor_model             : Override the editor model for this request.
  return_intermediate_outputs : If True, the response includes blueprint and
                             draft text from intermediate stages.
                             Default False — existing frontend sees no change.

New optional fields on scene/revision responses
------------------------------------------------
  intermediate_outputs     : Present only when return_intermediate_outputs=True.
                             Contains blueprint (planner output) and draft
                             (writer output before editing) when available.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from app.models.pipeline_models import AgeBand, Genre, Feedback


# ---------------------------------------------------------------------------
# Orchestration config mixin
# ---------------------------------------------------------------------------
# Composed into every request model so the fields appear once, not three times.

class OrchestrationConfig(BaseModel):
    """
    Optional per-request orchestration overrides.

    All fields default to None, meaning "use the global .env setting".
    When a field is provided it takes precedence over the environment default
    for this request only — no global state is changed.

    This design allows the frontend to stay simple (send nothing extra) while
    enabling evaluation scripts to override models and pipeline modes
    per-request without restarting the server.
    """

    pipeline_mode: Optional[str] = Field(
        default=None,
        description=(
            "Override the active pipeline mode for this request. "
            "Options: single_model | planner_writer | writer_editor | full_chain. "
            "Defaults to the PIPELINE_MODE environment variable."
        ),
    )
    enable_planner: Optional[bool] = Field(
        default=None,
        description=(
            "Explicitly enable or disable the planner stage. "
            "If omitted, derived automatically from pipeline_mode."
        ),
    )
    enable_editor: Optional[bool] = Field(
        default=None,
        description=(
            "Explicitly enable or disable the editor stage. "
            "If omitted, derived automatically from pipeline_mode."
        ),
    )
    planner_model: Optional[str] = Field(
        default=None,
        description="Override the planner model for this request only.",
        examples=["google/gemini-flash-1.5"],
    )
    writer_model: Optional[str] = Field(
        default=None,
        description="Override the writer model for this request only.",
        examples=["anthropic/claude-3.5-sonnet"],
    )
    editor_model: Optional[str] = Field(
        default=None,
        description="Override the editor model for this request only.",
        examples=["openai/gpt-4o"],
    )
    return_intermediate_outputs: bool = Field(
        default=False,
        description=(
            "When True, the response includes intermediate stage outputs "
            "(blueprint from planner, draft from writer) alongside the final text. "
            "Default False — existing frontend calls are unaffected."
        ),
    )


# ---------------------------------------------------------------------------
# Intermediate outputs (included in response when requested)
# ---------------------------------------------------------------------------

class IntermediateOutputs(BaseModel):
    """
    Intermediate stage outputs returned when return_intermediate_outputs=True.

    Fields are None when the corresponding stage did not run
    (e.g. blueprint is None in single_model mode).
    """

    pipeline_mode: str = Field(description="Which pipeline mode was used.")
    blueprint: Optional[str] = Field(
        default=None,
        description="Raw output from the planner stage. None if planner did not run.",
    )
    draft: Optional[str] = Field(
        default=None,
        description="Raw output from the writer stage before editing. "
                    "None if editor did not run (i.e. writer output IS the final output).",
    )
    stage_latencies: Dict[str, float] = Field(
        default_factory=dict,
        description="Latency in milliseconds per stage, keyed by stage name.",
    )
    models_used: Dict[str, str] = Field(
        default_factory=dict,
        description="Model identifier used per stage, keyed by stage name.",
    )


# ---------------------------------------------------------------------------
# Request models
# ---------------------------------------------------------------------------

class GenerateOutlineRequest(OrchestrationConfig):
    """
    Request to generate a story outline.

    Core fields (age_band, genre, seed) are unchanged from v1.
    Orchestration fields are inherited from OrchestrationConfig and are
    all optional — omitting them produces identical behaviour to v1.
    """

    age_band: AgeBand
    genre: Genre
    seed: str = Field(..., min_length=1)


class GenerateSceneRequest(OrchestrationConfig):
    """
    Request to generate a scene.

    Core fields unchanged from v1. Orchestration fields optional.
    """

    age_band: AgeBand
    genre: Genre
    outline: str
    scene_number: int = Field(ge=1)
    previous_scenes: Optional[List[str]] = None


class ReviseSceneRequest(OrchestrationConfig):
    """
    Request to revise a scene based on user feedback.

    Core fields unchanged from v1. Orchestration fields optional.
    """

    age_band: AgeBand
    genre: Genre
    scene_text: str = Field(..., min_length=1)
    feedback: Feedback


# ---------------------------------------------------------------------------
# Response models
# ---------------------------------------------------------------------------

class GenerateOutlineResponse(BaseModel):
    """
    Response from outline generation.

    outline and beats are always present (unchanged from v1).
    intermediate_outputs is None unless return_intermediate_outputs=True.
    """

    outline: str
    beats: List[str]
    intermediate_outputs: Optional[IntermediateOutputs] = None


class GenerateSceneResponse(BaseModel):
    """
    Response from scene generation.

    scene_text and scene_number are always present (unchanged from v1).
    intermediate_outputs is None unless return_intermediate_outputs=True.
    """

    scene_text: str
    scene_number: int
    intermediate_outputs: Optional[IntermediateOutputs] = None


class ReviseSceneResponse(BaseModel):
    """
    Response from scene revision.

    revised_text is always present (unchanged from v1).
    intermediate_outputs is None unless return_intermediate_outputs=True.
    """

    revised_text: str
    intermediate_outputs: Optional[IntermediateOutputs] = None


class HealthResponse(BaseModel):
    status: str
    message: str = "AI Story Co-Creation Backend is running"
