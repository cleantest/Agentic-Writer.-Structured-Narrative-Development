"""
evaluation_logger.py
--------------------
Structured JSONL logger for storytelling pipeline runs.

Purpose
-------
Every generation request produces one log entry. The log is designed to
support dissertation evaluation and direct comparison between the four
pipeline configurations:

  single_model    — one model, no planning or editing
  planner_writer  — planner blueprint + writer prose
  writer_editor   — writer prose + editor refinement
  full_chain      — planner + writer + editor

Each entry captures enough information to answer the key evaluation questions:
  - Which pipeline mode produced this output?
  - Which models were used at each stage?
  - How long did each stage take?
  - How long is the final output vs intermediate outputs?
  - Which prompt versions were used (for reproducibility)?
  - Were intermediate outputs returned to the caller?

Log location
------------
  logs/evaluation_runs.jsonl

One JSON object per line. Each line is a complete, self-contained record.
The file can be read with pandas, loaded into a spreadsheet, or processed
with the evaluation/compute_metrics.py script.

Design decisions
----------------
- JSONL over SQLite: simpler, no schema migrations, easy to inspect with
  any text editor or `jq`, and sufficient for dissertation-scale data.
- One function (log_pipeline_run) does everything: build the record and
  write it. No class needed — the logger has no state.
- The function accepts a PipelineResult directly so it can be called from
  orchestration_service.py with one line.
- Output lengths are logged as character counts, not word counts, because
  character counts are deterministic and do not depend on tokenisation.
"""

import json
import logging
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from app.models.pipeline_types import PipelineResult, PipelineMode

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Log file path
# ---------------------------------------------------------------------------

_LOG_DIR = Path(__file__).parent.parent.parent / "logs"
_LOG_FILE = _LOG_DIR / "evaluation_runs.jsonl"


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _stage_map(result: PipelineResult) -> dict:
    """
    Build a dict keyed by stage name from the result's stage list.
    Used to extract per-stage data without repeated list searches.
    """
    return {s.stage_name: s for s in result.stages}


def _enabled_stages(result: PipelineResult) -> list[str]:
    """Return the ordered list of stage names that actually ran."""
    return [s.stage_name for s in result.stages]


def _models_by_stage(stages: dict) -> dict:
    """
    Return a dict of {stage_name: model_identifier} for every stage that ran.

    Uses .model_used (StageOutput / legacy) with fallback to .model_name
    (StageResult / canonical) so the logger works with both dataclass shapes.
    """
    return {
        name: getattr(stage, "model_used", None) or getattr(stage, "model_name", "unknown")
        for name, stage in stages.items()
    }


def _latencies_by_stage(stages: dict) -> dict:
    """Return a dict of {stage_name: latency_ms} for every stage that ran."""
    return {name: round(stage.latency_ms, 2) for name, stage in stages.items()}


def _output_lengths(stages: dict, final_output: str) -> dict:
    """
    Return character counts for each stage output and the final output.

    Intermediate outputs use .raw_output (StageOutput) or .output_text
    (StageResult) depending on which dataclass shape is present.
    """
    lengths = {}
    for name, stage in stages.items():
        text = getattr(stage, "raw_output", None) or getattr(stage, "output_text", "")
        lengths[f"{name}_output_chars"] = len(text)
    lengths["final_output_chars"] = len(final_output)
    return lengths


def _prompt_versions(stages: dict) -> dict:
    """Return a dict of {stage_name: prompt_version} for every stage that ran."""
    return {
        name: getattr(stage, "prompt_version", "unknown")
        for name, stage in stages.items()
    }


def _token_counts(stages: dict) -> dict:
    """
    Return token counts where available.

    Token counts are present on StageOutput (legacy) as input_tokens /
    output_tokens. They may be 0 if the API did not return usage data.
    Only included in the log when at least one stage has non-zero counts.
    """
    counts = {}
    for name, stage in stages.items():
        in_tok = getattr(stage, "input_tokens", 0)
        out_tok = getattr(stage, "output_tokens", 0)
        if in_tok or out_tok:
            counts[name] = {"input_tokens": in_tok, "output_tokens": out_tok}
    return counts


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def log_pipeline_run(
    task: str,
    result: PipelineResult,
    age_band: str = "",
    genre: str = "",
    return_intermediate_outputs: bool = False,
    run_id: Optional[str] = None,
) -> None:
    """
    Write one structured log entry for a completed pipeline run.

    Call this once per generation request, after the pipeline has finished.
    The orchestration_service.py already calls _log_result internally, but
    this function produces a richer, evaluation-focused record in a separate
    file (evaluation_runs.jsonl) that is easier to analyse.

    Parameters
    ----------
    task                        : Generation task name.
                                  One of: "generate_outline", "generate_scene",
                                  "revise_scene"
    result                      : The completed PipelineResult from the pipeline.
    age_band                    : Target reader age band (e.g. "10-12").
                                  Included for filtering in analysis.
    genre                       : Story genre (e.g. "mystery").
                                  Included for filtering in analysis.
    return_intermediate_outputs : Whether the caller requested intermediate
                                  outputs. Logged for completeness.
    run_id                      : Optional identifier to group related requests
                                  (e.g. all requests in one evaluation session).
                                  Auto-generated if not provided.

    Log entry fields
    ----------------
    run_id                  : UUID grouping related requests (or auto-generated)
    timestamp               : ISO 8601 UTC timestamp
    task                    : "generate_outline" | "generate_scene" | "revise_scene"
    age_band                : Target reader age band
    genre                   : Story genre
    pipeline_mode           : Active pipeline mode value
    enabled_stages          : Ordered list of stage names that ran
    planner_enabled         : bool — did the planner stage run?
    writer_enabled          : bool — did the writer stage run?
    editor_enabled          : bool — did the editor stage run?
    revisor_enabled         : bool — did the revisor stage run?
    models                  : {stage_name: model_identifier} for each stage
    latencies_ms            : {stage_name: latency_ms} for each stage
    total_latency_ms        : Sum of all stage latencies
    output_lengths          : {stage_name_output_chars, final_output_chars}
    prompt_versions         : {stage_name: prompt_version} for each stage
    token_counts            : {stage_name: {input_tokens, output_tokens}} (if available)
    return_intermediate_outputs : bool — whether caller requested intermediates
    """
    stages = _stage_map(result)
    enabled = _enabled_stages(result)

    record = {
        # ── Identity ──────────────────────────────────────────────────────
        "run_id":    run_id or str(uuid.uuid4()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "task":      task,

        # ── Story context ─────────────────────────────────────────────────
        "age_band": age_band,
        "genre":    genre,

        # ── Pipeline configuration ────────────────────────────────────────
        "pipeline_mode":   result.pipeline_mode.value,
        "enabled_stages":  enabled,

        # Explicit boolean flags make it easy to filter in pandas/spreadsheet
        "planner_enabled": "planner" in enabled,
        "writer_enabled":  "writer"  in enabled,
        "editor_enabled":  "editor"  in enabled,
        "revisor_enabled": "revisor" in enabled,

        # ── Per-stage data ────────────────────────────────────────────────
        "models":          _models_by_stage(stages),
        "latencies_ms":    _latencies_by_stage(stages),
        "total_latency_ms": result.total_latency_ms,

        # ── Output analysis ───────────────────────────────────────────────
        "output_lengths":  _output_lengths(stages, result.final_output),

        # ── Reproducibility ───────────────────────────────────────────────
        "prompt_versions": _prompt_versions(stages),

        # ── Token usage (when available) ──────────────────────────────────
        "token_counts": _token_counts(stages) or None,

        # ── Request metadata ──────────────────────────────────────────────
        "return_intermediate_outputs": return_intermediate_outputs,
    }

    _write_entry(record)


def _write_entry(record: dict) -> None:
    """Append one JSON record to the evaluation log file."""
    try:
        _LOG_DIR.mkdir(parents=True, exist_ok=True)
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")
    except OSError as exc:
        # Log the error but do not raise — a logging failure must never
        # break a generation request.
        logger.error("evaluation_logger: failed to write log entry: %s", exc)
