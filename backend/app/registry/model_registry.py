"""
model_registry.py
-----------------
Central registry for model assignments in the OpenRouter pipeline.

Why this exists
---------------
Without a registry, model names would be hardcoded across every pipeline
file.  Changing a model for an experiment would require hunting through
multiple files and risking inconsistency.

The registry solves this by providing a single authoritative source for
model assignments.  Every pipeline stage calls the registry to ask "which
model should I use?" rather than knowing the answer itself.

Simplified model approach
-------------------------
Three models are now used:

  writer   — For standard genres (fantasy, mystery, sci-fi, adventure, realistic)
             Creative, narrative-strong, long-form prose generation.

  adult    — For adult content genres (gore, erotic)
             Specialized for mature themes and explicit content.

  revisor  — For user-directed revision across all genres.
             Fast, instruction-sensitive, cost-efficient.

Override behaviour
------------------
Each `get_*` method accepts an optional `override` parameter.  When a
request payload supplies a specific model name, it takes precedence over
the environment default.  This allows per-request model selection without
changing global config — useful for experimentation.
"""

from typing import Optional
from app.config import settings


class ModelRegistry:
    """
    Resolves the model identifier for each pipeline stage.

    Default values come from environment variables (via Settings).
    Per-request overrides are accepted as optional arguments.

    Usage
    -----
    from app.registry.model_registry import registry

    model = registry.get_writer_model()
    model = registry.get_adult_model()
    model = registry.get_revisor_model(override="openai/gpt-4o-mini")
    """

    # ── Writer ────────────────────────────────────────────────────────────

    def get_writer_model(self, override: Optional[str] = None) -> str:
        """
        Return the model for standard genre writing.

        Used for non-adult genres: fantasy, mystery, sci-fi, adventure, realistic.
        Needs strong narrative voice and reliable long-form generation.

        Default: settings.writer_model
        """
        return override or settings.writer_model

    # ── Adult ─────────────────────────────────────────────────────────────

    def get_adult_model(self, override: Optional[str] = None) -> str:
        """
        Return the model for adult genres (gore, erotic).

        Specialized for mature and explicit content.

        Default: settings.adult_model
        """
        return override or settings.adult_model

    # ── Revisor ───────────────────────────────────────────────────────────

    def get_revisor_model(self, override: Optional[str] = None) -> str:
        """
        Return the model for user-directed revision.

        Applies explicit user feedback (pacing, tone, vocabulary).
        Instruction-sensitive and fast, used across all genres.

        Default: settings.revisor_model
        """
        return override or settings.revisor_model

    # ── Summary ───────────────────────────────────────────────────────────

    def all_defaults(self) -> dict:
        """
        Return all default model assignments as a dict.

        Useful for logging the full model configuration alongside
        experiment results.
        """
        return {
            "writer":  self.get_writer_model(),
            "adult":   self.get_adult_model(),
            "revisor": self.get_revisor_model(),
        }


# Module-level singleton.
# Import this instance everywhere rather than instantiating ModelRegistry directly.
registry = ModelRegistry()
