"""
orchestration_service.py
------------------------
Runs the story generation pipeline.

Simplified to use only SingleModelPipeline which handles:
- Writer stage: generates outlines and scenes
- Revisor stage: applies user feedback refinements

Genre routing happens at the pipeline level:
- Standard genres use writer model
- Adult genres (gore, erotic) use adult model
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional

from app.config import settings
from app.models.pipeline_models import AgeBand, Genre, Feedback
from app.models.pipeline_types import PipelineMode, PipelineResult
from app.providers.openrouter_provider import OpenRouterProvider
from app.pipelines.single_model_pipeline import SingleModelPipeline

logger = logging.getLogger(__name__)

# Log file for pipeline run records
_LOG_DIR = Path(__file__).parent.parent.parent / "logs"
_LOG_FILE = _LOG_DIR / "pipeline_runs.jsonl"


def _write_run_log(record: dict) -> None:
    """Append a pipeline run record to the JSONL log file."""
    _LOG_DIR.mkdir(parents=True, exist_ok=True)
    with open(_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(record) + "\n")


class OrchestrationService:
    """
    Orchestrates story generation through the SingleModelPipeline.

    The provider is instantiated once and shared to reuse the HTTP connection pool.
    """

    def __init__(self) -> None:
        self.provider = OpenRouterProvider()
        self.pipeline = SingleModelPipeline(self.provider)
        logger.info("OrchestrationService initialised with single_model pipeline")

    def _log_result(self, task: str, result: PipelineResult) -> None:
        """Write a structured log entry for a completed pipeline run."""
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "task": task,
            "pipeline_mode": result.pipeline_mode.value,
            "stages": [
                {
                    "stage_name":     s.stage_name,
                    "model_used":     s.model_used,
                    "prompt_version": s.prompt_version,
                    "latency_ms":     s.latency_ms,
                    "input_tokens":   s.input_tokens,
                    "output_tokens":  s.output_tokens,
                    "raw_output":     s.raw_output,
                }
                for s in result.stages
            ],
            "total_latency_ms": round(sum(s.latency_ms for s in result.stages), 2),
        }
        _write_run_log(record)

    async def generate_outline(
        self,
        age_band: AgeBand,
        genre: Genre,
        seed: str,
    ) -> PipelineResult:
        result = await self.pipeline.generate_outline(age_band, genre, seed)
        self._log_result("generate_outline", result)
        return result

    async def generate_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        outline: str,
        scene_number: int,
        previous_scenes: Optional[List[str]] = None,
    ) -> PipelineResult:
        result = await self.pipeline.generate_scene(
            age_band, genre, outline, scene_number, previous_scenes
        )
        self._log_result("generate_scene", result)
        return result

    async def revise_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        scene_text: str,
        feedback: Feedback,
    ) -> PipelineResult:
        result = await self.pipeline.revise_scene(age_band, genre, scene_text, feedback)
        self._log_result("revise_scene", result)
        return result
