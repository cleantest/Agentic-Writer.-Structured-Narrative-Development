"""
single_model_pipeline.py
------------------------
Pipeline mode: SINGLE_MODEL

Simplified architecture: direct writer generation + optional revision.

This is the primary pipeline. It writes outlines and scenes directly
without planning or editing passes. The revisor model applies user
feedback when requested.

Genre handling
--------------
Standard genres (fantasy, mystery, sci-fi, adventure, realistic) use the
writer model. Adult genres (gore, erotic) use the dedicated adult model
to handle explicit content appropriately.
"""

from typing import List, Optional

from app.models.pipeline_models import AgeBand, Genre, Feedback
from app.models.pipeline_types import PipelineMode, PipelineResult
from app.pipelines.base_pipeline import BasePipeline
from app.prompts.writer_prompts import (
    build_outline_draft_prompt,
    build_scene_draft_prompt_direct,
    PROMPT_VERSION as WRITER_VERSION,
)
from app.prompts.editor_prompts import build_revision_prompt, REVISION_PROMPT_VERSION
from app.providers.openrouter_provider import OpenRouterProvider
from app.registry.model_registry import registry


class SingleModelPipeline(BasePipeline):
    """
    Simplified pipeline: writer → revisor (optional).

    Uses the appropriate writer model based on genre:
    - Standard genres: writer model
    - Adult genres (gore, erotic): adult model

    Revision is always handled by the revisor model.
    """

    def __init__(self, provider: OpenRouterProvider) -> None:
        self.provider = provider

    def _get_writer_model(self, genre: Genre) -> str:
        """Select the appropriate writer model based on genre."""
        if genre in ("gore", "erotic"):
            return registry.get_adult_model()
        return registry.get_writer_model()

    def _limit_word_count(self, text: str, limit: int) -> str:
        """Truncate output text to the given word limit."""
        words = text.split()
        if len(words) <= limit:
            return text
        return " ".join(words[:limit]) + "\n\n[TRUNCATED: output exceeded the word limit]"

    async def generate_outline(
        self,
        age_band: AgeBand,
        genre: Genre,
        seed: str,
    ) -> PipelineResult:
        # Single stage: writer generates the outline directly from the seed
        prompt = build_outline_draft_prompt(age_band, genre, seed)

        stage = await self.provider.complete(
            model=self._get_writer_model(genre),
            prompt=prompt,
            stage_name="writer",
            prompt_version=WRITER_VERSION,
            temperature=0.8,
            max_tokens=1600,
        )

        trimmed_output = self._limit_word_count(stage.raw_output, 1000)
        stage.raw_output = trimmed_output

        return PipelineResult(
            pipeline_mode=PipelineMode.SINGLE_MODEL,
            final_output=trimmed_output,
            stages=[stage],
        )

    async def generate_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        outline: str,
        scene_number: int,
        previous_scenes: Optional[List[str]] = None,
    ) -> PipelineResult:
        # Single stage: writer generates the scene directly from the outline
        prompt = build_scene_draft_prompt_direct(
            age_band=age_band,
            genre=genre,
            outline=outline,
            scene_number=scene_number,
            previous_scenes=previous_scenes,
        )

        stage = await self.provider.complete(
            model=self._get_writer_model(genre),
            prompt=prompt,
            stage_name="writer",
            prompt_version=WRITER_VERSION,
            temperature=0.8,
            max_tokens=2200,
        )

        trimmed_output = self._limit_word_count(stage.raw_output, 1200)
        stage.raw_output = trimmed_output

        return PipelineResult(
            pipeline_mode=PipelineMode.SINGLE_MODEL,
            final_output=trimmed_output,
            stages=[stage],
        )

    async def revise_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        scene_text: str,
        feedback: Feedback,
    ) -> PipelineResult:
        # For adult genres, revise with the adult/Venice model.
        # Other genres use the standard revisor model.
        revision_model = (
            registry.get_adult_model() if genre in ("gore", "erotic")
            else registry.get_revisor_model()
        )

        prompt = build_revision_prompt(age_band=age_band, scene_text=scene_text,
                                       feedback=feedback, genre=genre)

        stage = await self.provider.complete(
            model=revision_model,
            prompt=prompt,
            stage_name="revisor",
            prompt_version=REVISION_PROMPT_VERSION,
            temperature=0.7,
            max_tokens=2000,
        )

        return PipelineResult(
            pipeline_mode=PipelineMode.SINGLE_MODEL,
            final_output=stage.raw_output,
            stages=[stage],
        )
