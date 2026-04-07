"""
base_pipeline.py
----------------
Abstract base class that every pipeline must implement.

Why an abstract base?
---------------------
It enforces a consistent interface across all pipeline variants so the
orchestration service can call any pipeline without knowing its internals.
The orchestration service holds a dict of {PipelineMode: BasePipeline} and
calls the same three methods regardless of which pipeline is active.

Adding a new pipeline variant (e.g. "critic_writer") only requires:
  1. Subclassing BasePipeline and implementing the three methods
  2. Adding one entry to the registry dict in orchestration_service.py

Nothing else in the system needs to change.

The three methods map directly to the three API routes in main.py:
  generate_outline  →  POST /generate/outline
  generate_scene    →  POST /generate/scene
  revise_scene      →  POST /revise/scene
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.models.pipeline_models import AgeBand, Genre, Feedback
from app.models.pipeline_types import PipelineResult


class BasePipeline(ABC):
    """
    Interface contract for all pipeline implementations.

    Each concrete pipeline receives a shared OpenRouterProvider instance
    at construction time so HTTP connections are reused across stages
    within a single request.
    """

    @abstractmethod
    async def generate_outline(
        self,
        age_band: AgeBand,
        genre: Genre,
        seed: str,
    ) -> PipelineResult:
        """
        Generate a story outline from a seed idea.

        Returns a PipelineResult whose final_output is the outline text
        in the format expected by the beats parser in story_service.py.
        """
        ...

    @abstractmethod
    async def generate_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        outline: str,
        scene_number: int,
        previous_scenes: Optional[List[str]] = None,
    ) -> PipelineResult:
        """
        Generate a single scene of prose.

        Returns a PipelineResult whose final_output is the scene text
        ready to be returned to the frontend.
        """
        ...

    @abstractmethod
    async def revise_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        scene_text: str,
        feedback: Feedback,
    ) -> PipelineResult:
        """
        Revise an existing scene based on user feedback.

        Returns a PipelineResult whose final_output is the revised scene text.
        All pipeline modes use the revisor model for this stage.
        """
        ...
