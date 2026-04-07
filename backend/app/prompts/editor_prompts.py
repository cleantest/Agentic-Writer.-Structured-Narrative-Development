"""
editor_prompts.py
-----------------
Prompt builders for the EDITOR and REVISOR stages of the pipeline.

Two distinct stages, two distinct purposes
------------------------------------------
EDITOR stage  (automatic, pipeline-driven)
    Runs after the writer stage without any user input.
    Its job is purely craft improvement: prose quality, pacing, sentence
    variety, atmosphere, and removal of AI writing clichés.
    It must NOT change plot events, character actions, or continuity.
    It must NOT shift the tone unless the draft is clearly off-register.

REVISOR stage  (user-directed, triggered by the frontend)
    Runs when the reader submits feedback through the RevisionPanel.
    It applies explicit, structured preferences: pacing, tone, vocabulary.
    It is allowed to shift tone because the user has requested it.
    It must still preserve all plot facts and continuity.

Why keep them separate?
    The editor and revisor have different mandates. Conflating them into
    one prompt risks the editor making tone changes it should not, or the
    revisor being too conservative when the user wants a real shift.
    Separate prompts make the system's behaviour predictable and auditable.

Prompt versions: editor_v2, revision_v2
"""

from typing import Optional
from app.models.pipeline_models import AgeBand, Genre, Feedback

EDITOR_PROMPT_VERSION = "editor_v2"
REVISION_PROMPT_VERSION = "revision_v2"

# ---------------------------------------------------------------------------
# AI cliché list
# ---------------------------------------------------------------------------
# These are phrases that language models overuse in creative writing.
# Giving the editor an explicit list makes the instruction actionable.

_AI_CLICHES = (
    "a tapestry of, a testament to, in the tapestry of, "
    "the air was thick with, a shiver ran down, "
    "heart pounding in their chest, eyes wide with, "
    "a mix of emotions, couldn't help but, "
    "as if on cue, little did they know, "
    "the world seemed to hold its breath, "
    "a wave of [emotion] washed over, "
    "needless to say, it was a reminder that, "
    "in that moment, they realised, "
    "with a heavy heart, with bated breath"
)

# ---------------------------------------------------------------------------
# Age-specific editing constraints
# ---------------------------------------------------------------------------
# The editor must not accidentally raise the reading level while improving prose.

_AGE_EDIT_CONSTRAINTS = {
    "7-9": (
        "Vocabulary must remain simple and concrete. "
        "Sentences should stay short (under 15 words on average). "
        "Do not introduce figurative language that requires adult cultural knowledge. "
        "Emotional states must be expressed through simple physical reactions, not abstract description."
    ),
    "10-12": (
        "Vocabulary can be moderately varied but must remain accessible. "
        "Sentence length can vary but should not become complex. "
        "Figurative language is acceptable if it is clear and concrete. "
        "Do not introduce irony or ambiguity that would confuse this age group."
    ),
    "13-15": (
        "Vocabulary can be expressive and varied. "
        "Sentence structure can be complex. "
        "Subtext and implication are appropriate. "
        "Do not introduce adult themes beyond what the draft already contains."
    ),
    "16+": (
        "Vocabulary and structure can be sophisticated. "
        "Ambiguity, irony, and symbolic detail are all acceptable. "
        "Do not sanitise or simplify content that is already age-appropriate for this band."
    ),
}

# ---------------------------------------------------------------------------
# Genre-specific editing focus
# ---------------------------------------------------------------------------

_GENRE_EDIT_FOCUS = {
    "fantasy": (
        "Ensure sensory grounding — magic must feel physical, not abstract. "
        "Remove any world-building exposition that could be shown through action instead."
    ),
    "mystery": (
        "Tighten pacing in tense moments. "
        "Ensure any planted clues remain subtle — they must not feel like clues. "
        "Atmosphere (shadow, silence, unease) should be present but not overdone."
    ),
    "sci-fi": (
        "Remove any technology exposition that reads like a manual. "
        "Ensure speculative elements are grounded in cause-and-effect. "
        "Characters should interact with their world as if it is normal to them."
    ),
    "adventure": (
        "Sharpen the pacing — cut any static description that slows momentum. "
        "Physical stakes must feel real: weight, fatigue, consequence. "
        "Every paragraph should move something forward."
    ),
    "realistic": (
        "Ensure dialogue sounds like real speech — hesitation, indirection, interruption. "
        "Remove any coincidences or convenient plot mechanics. "
        "Emotional truth matters more than dramatic effect."
    ),
    "gore": (
        "Verify that violence is impactful and meaningful to the narrative. "
        "Ensure sensory details ground the violence in reality. "
        "Check that consequences (trauma, pain, loss) are present."
    ),
    "erotic": (
        "Ensure intimacy scenes are respectful and consensual. "
        "Verify sensory language is evocative without being clinical. "
        "Confirm emotional connection is present alongside physical description."
    ),
}


# ---------------------------------------------------------------------------
# Editor prompt (automatic pipeline stage)
# ---------------------------------------------------------------------------

def build_editor_prompt(
    age_band: AgeBand,
    genre: Genre,
    draft: str,
    scene_number: int = 1,
    blueprint: Optional[str] = None,
    tone_guidance: Optional[str] = None,
) -> str:
    """
    Build the editor-stage prompt for automatic prose refinement.

    The editor receives the writer's draft and refines it for quality.
    It must not change plot events, character actions, or continuity.
    It must not shift the tone unless tone_guidance explicitly requests it.

    Parameters
    ----------
    age_band       : Target reader age band, e.g. "10-12"
    genre          : Story genre, e.g. "mystery"
    draft          : The prose draft produced by the writer stage
    scene_number   : Which scene is being edited (for context in the prompt)
    blueprint      : Optional planner blueprint — used to verify the editor
                     does not accidentally remove required story beats
    tone_guidance  : Optional instruction to adjust tone (e.g. "slightly darker")
                     If None, the editor must preserve the existing tone exactly.

    Returns
    -------
    str
        A fully constructed prompt string ready to send to the editor model.
    """
    blueprint_section = ""
    if blueprint:
        blueprint_section = (
            f"\n\n## Scene Blueprint (reference only — verify the draft covers all required beats)\n"
            f"{blueprint}\n"
            f"\nIf the draft is missing a required beat from the blueprint, you may add it "
            f"as a brief addition. Do not otherwise expand the scene."
        )

    tone_section = ""
    if tone_guidance:
        tone_section = (
            f"\n\n## Tone Adjustment\n"
            f"The following tone adjustment has been requested: {tone_guidance}\n"
            f"Apply this adjustment subtly — do not rewrite the scene into a different register."
        )

    age_constraints = _AGE_EDIT_CONSTRAINTS.get(age_band, _AGE_EDIT_CONSTRAINTS["10-12"])
    genre_focus = _GENRE_EDIT_FOCUS.get(genre, "")

    return f"""You are a professional fiction editor. You are editing Scene {scene_number} of a {genre} story for readers aged {age_band}.

Your role is refinement, not regeneration. You are improving an existing draft, not rewriting it.

---

## Draft to Edit
{draft}{blueprint_section}{tone_section}

---

## Your Editing Tasks

**Prose quality — fix these:**
- Vary sentence length and structure where the draft is monotonous
- Replace weak or vague verbs with precise, active ones
- Remove redundant adverbs (especially those modifying dialogue tags)
- Cut any sentence that restates what the previous sentence already said
- Strengthen the opening sentence if it is weak or generic
- Strengthen the closing sentence if it does not land with weight

**Pacing — fix these:**
- Shorten over-described passages that slow the scene without adding atmosphere
- Expand moments that feel rushed if they carry emotional or plot weight
- Ensure action sequences use shorter sentences and paragraphs
- Ensure reflective or atmospheric passages use longer, more varied sentences

**AI clichés — remove all instances of:**
{_AI_CLICHES}
Replace each with specific, concrete language that earns its place.

**Atmosphere — improve these:**
- Replace generic setting description with specific sensory detail
- Ensure the emotional register of the prose matches the scene's intended mood
- Remove any description that tells the reader how to feel instead of showing it

**Age-appropriateness constraints for {age_band}:**
{age_constraints}

**Genre-specific focus ({genre}):**
{genre_focus}

---

## Hard Rules

You must NOT:
- Change any plot event, character action, or story fact
- Add major new events or scenes
- Remove any story beat that advances the plot
- Change character names, relationships, or established traits
- Shift the overall tone unless tone_guidance above explicitly requests it
- Add commentary, titles, or explanations before or after the scene

You must:
- Preserve the scene's beginning and ending story position
- Keep the revised scene within 10% of the original word count
- End with a complete final sentence

---

Return only the revised scene prose. Begin immediately with the first sentence.
"""


# ---------------------------------------------------------------------------
# Revision prompt (user-directed stage)
# ---------------------------------------------------------------------------

def build_revision_prompt(
    age_band: AgeBand,
    scene_text: str,
    feedback: Feedback,
    genre: Optional[Genre] = None,
) -> str:
    """
    Build the revisor-stage prompt for user-directed scene revision.

    This prompt is triggered by the frontend's RevisionPanel when the reader
    submits structured feedback. Unlike the editor stage, the revisor is
    explicitly permitted to shift tone, pacing, and vocabulary because the
    user has requested it.

    Parameters
    ----------
    age_band   : Target reader age band
    scene_text : The current scene text to be revised
    feedback   : Structured user feedback (pacing, tone, vocabulary, notes)
    genre      : Optional genre for genre-specific revision guidance

    Returns
    -------
    str
        A fully constructed prompt string ready to send to the revisor model.
    """
    # Map structured feedback fields to precise editorial instructions
    pacing_instruction = {
        "faster": (
            "Increase the pace. Cut descriptive passages that do not serve the action. "
            "Use shorter sentences and paragraphs. Create a sense of urgency. "
            "Move from beat to beat without lingering."
        ),
        "slower": (
            "Slow the pace. Expand key moments with more sensory detail and internal reflection. "
            "Use longer, more varied sentences. Let the reader breathe inside the scene. "
            "Do not rush transitions."
        ),
        "same": "Maintain the current pacing exactly.",
    }

    tone_instruction = {
        "warmer": (
            "Shift the tone warmer. Increase warmth between characters — "
            "more connection, more hope, more positive physical detail. "
            "Soften any harshness that is not plot-essential."
        ),
        "darker": (
            "Shift the tone darker. Increase tension and unease. "
            "Add shadow to descriptions. Make the stakes feel heavier. "
            "Keep the content age-appropriate for {age_band} — "
            "darker means more weight, not graphic content."
        ),
        "funnier": (
            "Add humour. Look for opportunities for wit in dialogue, "
            "comic timing in action, or absurdist detail in description. "
            "The humour must feel natural to the characters and situation."
        ),
        "more mysterious": (
            "Increase the sense of mystery. Add ambiguity to descriptions. "
            "Let dialogue hint at things unsaid. "
            "Introduce small details that feel significant without explaining why. "
            "Do not resolve anything that is currently unresolved."
        ),
        "same": "Maintain the current tone exactly.",
    }

    vocabulary_instruction = {
        "simpler": (
            "Simplify the vocabulary. Replace complex or abstract words with "
            "concrete, everyday alternatives. Shorten sentences where possible. "
            "The prose should feel more accessible without losing its quality."
        ),
        "richer": (
            "Enrich the vocabulary. Replace generic words with more precise, "
            "expressive alternatives. Vary sentence structure. "
            "Add specific sensory detail where description is currently thin. "
            "Stay age-appropriate for {age_band}."
        ),
        "same": "Maintain the current vocabulary level exactly.",
    }

    # Format instructions with age_band substituted
    pacing_text = pacing_instruction[feedback.pacing]
    tone_text = tone_instruction[feedback.tone].format(age_band=age_band)
    vocab_text = vocabulary_instruction[feedback.vocabulary].format(age_band=age_band)

    notes_section = ""
    if feedback.notes and feedback.notes.strip():
        notes_section = (
            f"\n\n## Additional Reader Notes\n"
            f"{feedback.notes.strip()}\n"
            f"Apply these notes in addition to the structured feedback above."
        )

    genre_section = ""
    if genre:
        genre_focus = _GENRE_EDIT_FOCUS.get(genre, "")
        if genre_focus:
            genre_section = f"\n\n## Genre Reminder ({genre})\n{genre_focus}"

    age_constraints = _AGE_EDIT_CONSTRAINTS.get(age_band, _AGE_EDIT_CONSTRAINTS["10-12"])

    return f"""You are a professional fiction editor. Revise the following scene for readers aged {age_band} based on the reader's feedback.

The reader has asked for specific changes. Apply them precisely and completely.

---

## Original Scene
{scene_text}

---

## Revision Instructions

**Pacing:** {pacing_text}

**Tone:** {tone_text}

**Vocabulary:** {vocab_text}{notes_section}{genre_section}

---

## Age-Appropriateness Constraints for {age_band}
{age_constraints}

---

## Hard Rules

You must NOT:
- Change any plot event or story fact
- Remove any character action that advances the scene
- Change character names or established relationships
- Add major new events not implied by the existing scene
- Include commentary, titles, or explanations

You must:
- Apply every requested change fully — do not apply them halfway
- Preserve the scene's core narrative meaning
- Keep the revised scene within 15% of the original word count
- End with a complete final sentence

---

Return only the revised scene prose. Begin immediately with the first sentence.
"""
