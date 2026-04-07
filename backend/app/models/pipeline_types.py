"""
pipeline_types.py
-----------------
Core data structures for the multi-model orchestration pipeline.

Design rationale
----------------
Every class in this file represents a distinct concept in the pipeline
architecture.  Keeping them in one module makes the data model easy to
read as a whole — important for dissertation documentation.

Class hierarchy
---------------
PipelineMode          — enum: which stages are active
ModelSelection        — which model handles each stage
OrchestrationOptions  — full runtime configuration for one pipeline run
GenerationContext      — the story-specific inputs passed into a pipeline
StageResult           — the output of one pipeline stage
PipelineResult        — the aggregated output of a complete pipeline run

All classes use Pydantic BaseModel where the data crosses a boundary
(config, API) and plain dataclasses where the data is internal to the
pipeline (stage outputs, results).  This keeps validation at the edges
and avoids overhead in the hot path.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ── Pipeline mode ─────────────────────────────────────────────────────────────

class PipelineMode(str, Enum):
    """
    Enumeration of supported pipeline configurations.

    Each mode activates a different combination of stages:

    SINGLE_MODEL    writer only
    PLANNER_WRITER  planner → writer
    WRITER_EDITOR   writer → editor
    FULL_CHAIN      planner → writer → editor

    Using a string enum means the value can be stored directly in .env
    and compared without conversion:  PipelineMode("full_chain") works.
    """

    SINGLE_MODEL   = "single_model"
    PLANNER_WRITER = "planner_writer"
    WRITER_EDITOR  = "writer_editor"
    FULL_CHAIN     = "full_chain"


# ── Model selection ───────────────────────────────────────────────────────────

class ModelSelection(BaseModel):
    """
    Specifies which OpenRouter model handles each pipeline stage.

    Why a dedicated class?
      Bundling model names into a single object makes it easy to log the
      full model configuration alongside each pipeline run, and to swap
      models for experiments without touching pipeline logic.

    All model names follow the OpenRouter format: "provider/model-name"
    e.g. "anthropic/claude-3.5-sonnet", "openai/gpt-4o", "meta-llama/llama-3-8b"
    """

    writer_model: str = Field(
        ...,
        description="Model used for prose generation. Required for all pipeline modes.",
        examples=["anthropic/claude-3.5-sonnet"],
    )
    planner_model: Optional[str] = Field(
        default=None,
        description="Model used for the planning/blueprint stage. "
                    "Required when enable_planner=True.",
        examples=["anthropic/claude-3-haiku"],
    )
    editor_model: Optional[str] = Field(
        default=None,
        description="Model used for the editing and revision stage. "
                    "Required when enable_editor=True.",
        examples=["anthropic/claude-3.5-sonnet"],
    )


# ── Orchestration options ─────────────────────────────────────────────────────

class OrchestrationOptions(BaseModel):
    """
    Full runtime configuration for a single pipeline execution.

    This object is constructed by the OrchestrationService from the
    application settings and passed into the pipeline.  It decouples
    the pipeline classes from the Settings object, making them easier
    to test in isolation.

    enable_planner and enable_editor act as feature flags:
      - False → that stage is skipped entirely
      - True  → that stage runs and its model must be set in model_selection
    """

    pipeline_mode: PipelineMode = Field(
        ...,
        description="Which pipeline configuration to run.",
    )
    model_selection: ModelSelection = Field(
        ...,
        description="Model assignments for each active stage.",
    )
    enable_planner: bool = Field(
        default=False,
        description="Whether to run the planner stage before writing. "
                    "Automatically True for PLANNER_WRITER and FULL_CHAIN modes.",
    )
    enable_editor: bool = Field(
        default=False,
        description="Whether to run the editor stage after writing. "
                    "Automatically True for WRITER_EDITOR and FULL_CHAIN modes.",
    )

    @classmethod
    def from_pipeline_mode(
        cls,
        mode: PipelineMode,
        model_selection: ModelSelection,
    ) -> "OrchestrationOptions":
        """
        Convenience constructor that derives enable_planner and enable_editor
        automatically from the pipeline mode.

        This is the recommended way to create OrchestrationOptions — it
        ensures the flags are always consistent with the mode.
        """
        return cls(
            pipeline_mode=mode,
            model_selection=model_selection,
            enable_planner=mode in (PipelineMode.PLANNER_WRITER, PipelineMode.FULL_CHAIN),
            enable_editor=mode in (PipelineMode.WRITER_EDITOR, PipelineMode.FULL_CHAIN),
        )


# ── Generation context ────────────────────────────────────────────────────────

@dataclass
class GenerationContext:
    """
    All story-specific inputs required to run a pipeline stage.

    Grouping these into one object means pipeline methods have a clean
    single-argument interface rather than long parameter lists.  It also
    makes it straightforward to log the full input context alongside
    each pipeline run.
    """

    age_band: str                              # e.g. "10-12"
    genre: str                                 # e.g. "fantasy"
    seed: str = ""                             # initial story idea (outline stage)
    outline: str = ""                          # generated outline (scene stage)
    scene_number: int = 1                      # which scene is being generated
    previous_scenes: List[str] = field(default_factory=list)  # continuity context
    scene_text: str = ""                       # existing scene text (revision stage)
    revision_notes: str = ""                   # free-text revision guidance


# ── Stage result ──────────────────────────────────────────────────────────────

@dataclass
class StageResult:
    """
    The output of a single pipeline stage.

    Storing every stage result separately allows the system to:
      - Return intermediate outputs to the caller for analysis
      - Log the full reasoning chain for dissertation evaluation
      - Identify which stage introduced a quality issue

    Fields
    ------
    stage_name     : Human-readable label, e.g. "planner", "writer", "editor"
    model_name     : The OpenRouter model identifier that produced this output
    output_text    : The raw, unmodified text returned by the model
    latency_ms     : Wall-clock time for this stage's API call in milliseconds
    metadata       : Optional dict for any extra data (token counts, finish reason, etc.)
    prompt_version : Label identifying which prompt template was used (for reproducibility)
    """

    stage_name: str
    model_name: str
    output_text: str
    latency_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    prompt_version: str = "v1"


# ── Pipeline result ───────────────────────────────────────────────────────────

@dataclass
class PipelineResult:
    """
    The aggregated output of a complete pipeline run.

    `final_output` is the text returned to the frontend — it is always
    the output of the last active stage.

    `stages` contains every StageResult in execution order, providing a
    full audit trail of how the final output was produced.  This is the
    primary data structure used for dissertation analysis.
    """

    pipeline_mode: PipelineMode
    final_output: str
    stages: List[StageResult] = field(default_factory=list)

    @property
    def total_latency_ms(self) -> float:
        """Sum of latencies across all stages."""
        return round(sum(s.latency_ms for s in self.stages), 2)

    @property
    def models_used(self) -> List[str]:
        """Ordered list of model names used across all stages."""
        return [s.model_name for s in self.stages]


# ── Backward-compatibility alias ──────────────────────────────────────────────
# The provider and pipeline files currently reference StageOutput.
# This alias keeps them working without requiring a rename sweep.
@dataclass
class StageOutput:
    """
    Legacy alias for StageResult.  Used internally by the provider layer.
    New code should use StageResult directly.
    """

    stage_name: str
    model_used: str       # note: field name differs from StageResult.model_name
    prompt_version: str
    raw_output: str       # note: field name differs from StageResult.output_text
    latency_ms: float
    input_tokens: int = 0
    output_tokens: int = 0

    def to_stage_result(self) -> StageResult:
        """Convert to the canonical StageResult type."""
        return StageResult(
            stage_name=self.stage_name,
            model_name=self.model_used,
            output_text=self.raw_output,
            latency_ms=self.latency_ms,
            prompt_version=self.prompt_version,
            metadata={
                "input_tokens": self.input_tokens,
                "output_tokens": self.output_tokens,
            },
        )
