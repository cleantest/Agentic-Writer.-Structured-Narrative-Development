"""
Automatic evaluation metrics for generated story outputs.

Metrics
-------
Readability:
  - flesch_reading_ease      (higher = easier)
  - flesch_kincaid_grade     (US grade level)
  - avg_sentence_length      (words per sentence)

Structural:
  - word_count
  - sentence_count
  - paragraph_count

Semantic adherence (TF-IDF cosine similarity, 0-1):
  - seed_to_scene_similarity          (seed vs scene_text)
  - outline_to_scene_similarity       (outline vs scene_text)
  - revision_request_to_revised_sim   (revision_request vs revised_text)
"""

import re
from dataclasses import dataclass, field, asdict
from typing import Optional

import textstat
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------------------------------------------
# Result schema
# ---------------------------------------------------------------------------

@dataclass
class MetricResult:
    experiment_id: str
    prompt_id: str
    system_name: str
    model_name: str
    text_field: str          # which text was measured: "scene_text" | "revised_text"

    # readability
    flesch_reading_ease: Optional[float] = None
    flesch_kincaid_grade: Optional[float] = None
    avg_sentence_length: Optional[float] = None

    # structural
    word_count: Optional[int] = None
    sentence_count: Optional[int] = None
    paragraph_count: Optional[int] = None

    # semantic adherence
    seed_to_scene_similarity: Optional[float] = None
    outline_to_scene_similarity: Optional[float] = None
    revision_request_to_revised_sim: Optional[float] = None

    errors: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _sentences(text: str) -> list[str]:
    """Split text into sentences using simple punctuation rules."""
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def _paragraphs(text: str) -> list[str]:
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def _words(text: str) -> list[str]:
    return re.findall(r"\b\w+\b", text)


def _cosine_sim(a: str, b: str) -> float:
    """TF-IDF cosine similarity between two strings. Returns 0.0 on failure."""
    if not a or not b:
        return 0.0
    try:
        vec = TfidfVectorizer().fit_transform([a, b])
        return float(cosine_similarity(vec[0], vec[1])[0][0])
    except Exception:
        return 0.0


# ---------------------------------------------------------------------------
# Core metric functions (each accepts plain text, returns a value)
# ---------------------------------------------------------------------------

def readability_metrics(text: str) -> dict:
    return {
        "flesch_reading_ease": round(textstat.flesch_reading_ease(text), 2),
        "flesch_kincaid_grade": round(textstat.flesch_kincaid_grade(text), 2),
        "avg_sentence_length": round(
            len(_words(text)) / max(len(_sentences(text)), 1), 2
        ),
    }


def structural_metrics(text: str) -> dict:
    return {
        "word_count": len(_words(text)),
        "sentence_count": len(_sentences(text)),
        "paragraph_count": len(_paragraphs(text)),
    }


def semantic_metrics(
    seed: str,
    outline: str,
    scene_text: str,
    revision_request: str,
    revised_text: Optional[str],
) -> dict:
    return {
        "seed_to_scene_similarity": round(_cosine_sim(seed, scene_text), 4),
        "outline_to_scene_similarity": round(_cosine_sim(outline, scene_text), 4),
        "revision_request_to_revised_sim": (
            round(_cosine_sim(revision_request, revised_text), 4)
            if revised_text else None
        ),
    }


# ---------------------------------------------------------------------------
# Main entry point: compute all metrics for one experiment record
# ---------------------------------------------------------------------------

def compute_metrics(record: dict) -> list[MetricResult]:
    """
    Given one JSONL record from the experiment runner, return a list of
    MetricResult objects (one per text field that has content).
    """
    results = []

    base = dict(
        experiment_id=record.get("experiment_id", ""),
        prompt_id=record.get("prompt_id", ""),
        system_name=record.get("system_name", ""),
        model_name=record.get("model_name", ""),
    )

    seed = record.get("seed", "")
    outline = record.get("outline", "") or ""
    revision_request = record.get("revision_request", "") or ""

    for field_name in ("scene_text", "revised_text"):
        text = record.get(field_name)
        if not text:
            continue

        mr = MetricResult(**base, text_field=field_name)

        try:
            r = readability_metrics(text)
            mr.flesch_reading_ease = r["flesch_reading_ease"]
            mr.flesch_kincaid_grade = r["flesch_kincaid_grade"]
            mr.avg_sentence_length = r["avg_sentence_length"]
        except Exception as exc:
            mr.errors.append(f"readability: {exc}")

        try:
            s = structural_metrics(text)
            mr.word_count = s["word_count"]
            mr.sentence_count = s["sentence_count"]
            mr.paragraph_count = s["paragraph_count"]
        except Exception as exc:
            mr.errors.append(f"structural: {exc}")

        try:
            sem = semantic_metrics(
                seed=seed,
                outline=outline,
                scene_text=text if field_name == "scene_text" else record.get("scene_text", ""),
                revision_request=revision_request,
                revised_text=text if field_name == "revised_text" else None,
            )
            mr.seed_to_scene_similarity = sem["seed_to_scene_similarity"]
            mr.outline_to_scene_similarity = sem["outline_to_scene_similarity"]
            mr.revision_request_to_revised_sim = sem["revision_request_to_revised_sim"]
        except Exception as exc:
            mr.errors.append(f"semantic: {exc}")

        results.append(mr)

    return results
