import logging
from typing import List, Optional

from app.models.pipeline_models import AgeBand, Genre, Feedback
from app.models.api_models import (
    GenerateOutlineResponse,
    GenerateSceneResponse,
    ReviseSceneResponse,
    OrchestrationConfig,
)
from app.services.orchestration_service import OrchestrationService

logger = logging.getLogger(__name__)

_FALLBACK_BEATS = [
    "Opening scene and character introduction",
    "Inciting incident that starts the adventure",
    "Rising action and challenges",
    "Climax and resolution",
    "Conclusion and reflection",
]


def _parse_beats(content: str) -> tuple[str, List[str]]:
    parts = content.split("BEATS:")
    outline = parts[0].strip()

    beats: List[str] = []
    if len(parts) > 1:
        for line in parts[1].strip().split("\n"):
            line = line.strip()
            if line and (line[0].isdigit() or line.startswith("-") or line.startswith("•")):
                beat = line.lstrip("0123456789.-•) ").strip()
                if beat:
                    beats.append(beat)

    if len(beats) < 3:
        beats = _FALLBACK_BEATS

    return outline, beats


class StoryService:
    def __init__(self) -> None:
        self.orchestrator = OrchestrationService()

    async def generate_outline(
        self,
        age_band: AgeBand,
        genre: Genre,
        seed: str,
        config: Optional[OrchestrationConfig] = None,
    ) -> GenerateOutlineResponse:
        result = await self.orchestrator.generate_outline(age_band, genre, seed)
        outline, beats = _parse_beats(result.final_output)
        return GenerateOutlineResponse(outline=outline, beats=beats)

    async def generate_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        outline: str,
        scene_number: int,
        previous_scenes: Optional[List[str]] = None,
        config: Optional[OrchestrationConfig] = None,
    ) -> GenerateSceneResponse:
        result = await self.orchestrator.generate_scene(
            age_band, genre, outline, scene_number, previous_scenes
        )
        return GenerateSceneResponse(scene_text=result.final_output, scene_number=scene_number)

    async def revise_scene(
        self,
        age_band: AgeBand,
        genre: Genre,
        scene_text: str,
        feedback: Feedback,
        config: Optional[OrchestrationConfig] = None,
    ) -> ReviseSceneResponse:
        result = await self.orchestrator.revise_scene(age_band, genre, scene_text, feedback)
        return ReviseSceneResponse(revised_text=result.final_output)

