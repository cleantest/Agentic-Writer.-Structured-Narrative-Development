"""
pipeline_models.py
------------------
Re-exports the shared type aliases used across the pipeline and prompt layers.
Keeping them here avoids circular imports between app.models and app.prompts.
"""

from typing import Literal

AgeBand = Literal["7-9", "10-12", "13-15", "16+"]
Genre = Literal["fantasy", "mystery", "sci-fi", "adventure", "realistic", "gore", "erotic"]
PacingFeedback = Literal["faster", "slower", "same"]
ToneFeedback = Literal["warmer", "darker", "funnier", "more mysterious", "same"]
VocabularyFeedback = Literal["simpler", "same", "richer"]

from pydantic import BaseModel


class Feedback(BaseModel):
    """User feedback for scene revision — mirrors the frontend Feedback interface."""
    pacing: PacingFeedback
    tone: ToneFeedback
    vocabulary: VocabularyFeedback
    notes: str = ""
