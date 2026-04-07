"""
writer_prompts.py
-----------------
Prompt builders for the WRITER stage of the story generation pipeline.

Role of the writer
------------------
The writer model converts a planner blueprint (or outline) into full,
polished prose. It is the only stage that produces narrative text.

The writer must behave like a disciplined ghostwriter, not a freeform
improviser. This means:

  - Following the blueprint exactly — every beat, constraint, and
    sensory anchor specified by the planner must appear in the prose.
  - Showing rather than telling — emotions and character states are
    expressed through action, dialogue, and detail, not stated directly.
  - Respecting continuity — character names, established facts, and
    world rules from previous scenes must not be contradicted.
  - Staying age-appropriate — vocabulary, sentence complexity, and
    thematic content are calibrated to the target age band.
  - Producing only prose — no titles, labels, commentary, or
    meta-explanation of writing choices.

Why a strong writer prompt matters
-----------------------------------
Without explicit constraints, language models tend to:
  - Ignore blueprint details they find inconvenient
  - Summarise rather than dramatise
  - Tell emotions instead of showing them
  - Drift from the established tone or vocabulary level
  - Add closing remarks or meta-commentary

The prompts in this file are designed to prevent all of these failure modes.

Prompt version: writer_v2
"""

from typing import List, Optional

PROMPT_VERSION = "writer_v2"

# ---------------------------------------------------------------------------
# Age-specific writing craft guidance
# ---------------------------------------------------------------------------
# These are craft instructions, not just vocabulary notes.
# Each entry tells the writer HOW to write for this age band.

_AGE_CRAFT_GUIDANCE = {
    "7-9": """- Use short, clear sentences (aim for under 12 words on average)
- Favour concrete nouns and active verbs over abstract language
- Dialogue should sound like how children actually speak
- Emotions are shown through simple physical reactions (a gasp, a grin, a frozen step)
- Avoid metaphors that require adult cultural knowledge
- One idea per sentence; one event per paragraph
- The protagonist's goal must be clear at all times""",

    "10-12": """- Vary sentence length: short sentences for action, longer ones for atmosphere
- Use accessible but precise vocabulary — stretch the reader slightly
- Dialogue can carry subtext but must remain natural
- Internal thoughts are acceptable in brief, grounded form
- Descriptions should be specific, not generic ("a rusted iron gate" not "a gate")
- Balance action, dialogue, and description across the scene
- Emotional beats should be earned through events, not stated""",

    "13-15": """- Use varied, expressive vocabulary without becoming showy
- Sentence rhythm matters — vary structure for effect
- Dialogue can carry tension, irony, and unspoken meaning
- Internal monologue can be more complex and self-aware
- Show emotional ambiguity where appropriate
- Metaphor and imagery are welcome if they serve the scene
- Avoid over-explaining — trust the reader to infer
- Thematic resonance can be embedded in detail and action""",

    "16+": """- Prose style should be confident and distinctive
- Sentence structure can be complex; fragments and run-ons are valid if intentional
- Dialogue can be elliptical, contradictory, or loaded with subtext
- Internal experience can be layered and unreliable
- Symbolic detail and motif are expected
- Show moral complexity without resolving it artificially
- The scene's meaning should emerge from what happens, not from narration
- Avoid any form of telling the reader how to feel""",
}

# ---------------------------------------------------------------------------
# Genre-specific prose craft notes
# ---------------------------------------------------------------------------
# These tell the writer how to handle genre conventions at the prose level.

_GENRE_PROSE_NOTES = {
    "fantasy": (
        "Ground the fantastical in sensory detail — magic should feel physical, "
        "not abstract. World-building details belong in action and dialogue, "
        "not in expository paragraphs. The reader should feel the world, not be told about it."
    ),
    "mystery": (
        "Pacing is everything. Short sentences build tension. "
        "Plant any clue specified in the blueprint naturally — it must not feel like a clue. "
        "Atmosphere (shadow, silence, misdirection) is as important as plot. "
        "Do not resolve or explain the mystery in this scene."
    ),
    "sci-fi": (
        "Technology and science should be woven into the scene naturally, "
        "not explained in blocks. Characters interact with their world as if it is normal to them. "
        "Avoid info-dumps. Establish the speculative elements through action and consequence."
    ),
    "adventure": (
        "Keep the pace active. Use short paragraphs during action sequences. "
        "Physical stakes must feel real — the body tires, obstacles have weight. "
        "Momentum is the priority: every paragraph should move something forward."
    ),
    "realistic": (
        "Authenticity over drama. Dialogue should sound like real speech, "
        "including hesitation and indirection. "
        "Emotional truth matters more than plot mechanics. "
        "Avoid coincidences — every event should feel motivated."
    ),
    "gore": (
        "Depict violence and bloodshed with visceral clarity. Use sensory detail "
        "(sound, touch, sight) to make impact real. Violence should have consequences — "
        "pain, fear, trauma. Focus on the human experience of violence, not gratuitous spectacle."
    ),
    "erotic": (
        "Describe intimacy and sexuality with sensuality and respect. Use evocative language "
        "that engages the senses without becoming clinical. Emphasize consent, connection, and "
        "emotional resonance. Make the experience feel authentic and meaningful to characters."
    ),
}


# ---------------------------------------------------------------------------
# Scene draft prompt (with blueprint)
# ---------------------------------------------------------------------------

def build_scene_draft_prompt(
    age_band: str,
    genre: str,
    outline: str,
    scene_number: int,
    blueprint: str,
    seed: str = "",
    previous_scenes: Optional[List[str]] = None,
    world_bible: Optional[str] = None,
    style_hints: Optional[str] = None,
) -> str:
    """
    Build the writer-stage prompt for a single scene.

    The writer receives the story outline, the planner's blueprint, and
    any continuity context, then produces full prose for the scene.

    The blueprint is the primary specification. The writer must follow it
    exactly — it is not a suggestion.

    Parameters
    ----------
    age_band        : Target reader age band, e.g. "10-12"
    genre           : Story genre, e.g. "mystery"
    outline         : The full story outline (for overall narrative context)
    scene_number    : Which scene is being written (1-indexed)
    blueprint       : The structured Markdown blueprint from the planner stage
    seed            : The original story seed idea (for thematic grounding)
    previous_scenes : List of already-written scene texts (for continuity)
    world_bible     : Optional persistent world facts (character names, rules, locations)
    style_hints     : Optional prose style guidance (e.g. "lyrical", "sparse", "fast-paced")

    Returns
    -------
    str
        A fully constructed prompt string ready to send to the writer model.
    """

    # Build optional context sections
    seed_section = f"\n\n**Original Story Seed (for thematic grounding):**\n{seed}" if seed else ""

    previous_scenes_section = ""
    if previous_scenes:
        # Include the last 2 scenes in full for close continuity
        # Earlier scenes are summarised to save context window
        recent = previous_scenes[-2:]
        earlier = previous_scenes[:-2]

        parts = []
        if earlier:
            parts.append("**Earlier scenes (summary):**")
            for i, scene in enumerate(earlier):
                parts.append(f"- Scene {i + 1}: {scene[:150].strip()}...")

        if recent:
            parts.append("\n**Most recent scenes (full text — maintain continuity with these):**")
            for i, scene in enumerate(recent):
                scene_idx = len(earlier) + i + 1
                parts.append(f"\n--- Scene {scene_idx} ---\n{scene.strip()}\n---")

        previous_scenes_section = "\n\n" + "\n".join(parts)

    world_bible_section = (
        f"\n\n**World Bible (established facts — do not contradict under any circumstances):**\n{world_bible}"
        if world_bible else ""
    )

    style_section = (
        f"\n\n**Style Guidance for This Scene:**\n{style_hints}"
        if style_hints else ""
    )

    craft_guidance = _AGE_CRAFT_GUIDANCE.get(age_band, _AGE_CRAFT_GUIDANCE["10-12"])
    genre_note = _GENRE_PROSE_NOTES.get(genre, "")

    return f"""You are a professional fiction writer. You have been given a detailed scene blueprint by a story architect.
Your task is to write Scene {scene_number} of a {genre} story for readers aged {age_band}.

You are a disciplined ghostwriter. You do not improvise. You execute the blueprint.

---

## Story Outline (overall narrative context)
{outline}{seed_section}

---

## Scene Blueprint (your primary specification — follow this exactly)
{blueprint}{previous_scenes_section}{world_bible_section}{style_section}

---

## Writing Craft Guidelines for Age Band {age_band}
{craft_guidance}

## Genre Prose Notes ({genre})
{genre_note}

---

## Your Task

Write Scene {scene_number} as complete, immersive prose.

**You must:**
- Follow every instruction in the blueprint — setting, characters, beats, emotional arc, sensory anchors, dialogue goals
- Show emotions and character states through action, dialogue, and physical detail — never state them directly
- Preserve all continuity from previous scenes — same character names, same established facts, same world rules
- Match the vocabulary and sentence complexity appropriate for ages {age_band}
- Begin with the opening hook suggested in the blueprint (or a stronger equivalent)
- End the scene at the closing beat specified — do not continue past it
- Complete every sentence — do not stop mid-action or mid-dialogue

**You must NOT:**
- Contradict any constraint listed under "What Must NOT Happen" in the blueprint
- Introduce new characters, locations, or world rules not in the outline or blueprint
- Resolve plot threads that the blueprint says must remain open
- Write titles, section headers, or labels
- Explain your writing choices
- Add commentary before or after the scene
- Summarise events instead of dramatising them

**Target length:** 250 to 380 words.- Hard maximum: 500 words (truncate excess content if needed).
Write only the scene prose. Begin immediately with the first sentence.
"""


# ---------------------------------------------------------------------------
# Scene draft prompt (without blueprint — single model mode)
# ---------------------------------------------------------------------------

def build_scene_draft_prompt_direct(
    age_band: str,
    genre: str,
    outline: str,
    scene_number: int,
    seed: str = "",
    previous_scenes: Optional[List[str]] = None,
    world_bible: Optional[str] = None,
    style_hints: Optional[str] = None,
) -> str:
    """
    Build the writer-stage prompt for a single scene without a planner blueprint.

    Used in SINGLE_MODEL and WRITER_EDITOR pipeline modes where no planner
    stage runs. The writer works directly from the outline.

    Parameters
    ----------
    age_band        : Target reader age band
    genre           : Story genre
    outline         : The full story outline
    scene_number    : Which scene is being written (1-indexed)
    seed            : The original story seed idea
    previous_scenes : List of already-written scene texts
    world_bible     : Optional persistent world facts
    style_hints     : Optional prose style guidance

    Returns
    -------
    str
        A fully constructed prompt string ready to send to the writer model.
    """
    seed_section = f"\n\n**Original Story Seed:**\n{seed}" if seed else ""

    previous_scenes_section = ""
    if previous_scenes:
        recent = previous_scenes[-2:]
        earlier = previous_scenes[:-2]
        parts = []
        if earlier:
            parts.append("**Earlier scenes (summary):**")
            for i, scene in enumerate(earlier):
                parts.append(f"- Scene {i + 1}: {scene[:150].strip()}...")
        if recent:
            parts.append("\n**Most recent scenes (maintain continuity):**")
            for i, scene in enumerate(recent):
                scene_idx = len(earlier) + i + 1
                parts.append(f"\n--- Scene {scene_idx} ---\n{scene.strip()}\n---")
        previous_scenes_section = "\n\n" + "\n".join(parts)

    world_bible_section = (
        f"\n\n**World Bible (do not contradict):**\n{world_bible}"
        if world_bible else ""
    )

    style_section = (
        f"\n\n**Style Guidance:**\n{style_hints}"
        if style_hints else ""
    )

    craft_guidance = _AGE_CRAFT_GUIDANCE.get(age_band, _AGE_CRAFT_GUIDANCE["10-12"])
    genre_note = _GENRE_PROSE_NOTES.get(genre, "")

    return f"""You are a professional fiction writer. Write Scene {scene_number} of a {genre} story for readers aged {age_band}.

---

## Story Outline
{outline}{seed_section}{previous_scenes_section}{world_bible_section}{style_section}

---

## Writing Craft Guidelines for Age Band {age_band}
{craft_guidance}

## Genre Prose Notes ({genre})
{genre_note}

---

## Instructions

Write Scene {scene_number} as complete, immersive prose.

- Advance the story naturally from the outline
- Show emotions through action and dialogue — never state them directly
- Preserve all continuity from previous scenes
- Match vocabulary and sentence complexity for ages {age_band}
- Follow {genre} genre conventions
- End with a complete final sentence at a natural scene break
- Target length: 250 to 380 words
- Do not include titles, labels, or commentary

Write only the scene prose. Begin immediately with the first sentence.
"""


# ---------------------------------------------------------------------------
# Outline draft prompt
# ---------------------------------------------------------------------------

def build_outline_draft_prompt(
    age_band: str,
    genre: str,
    seed: str,
    blueprint: Optional[str] = None,
    style_hints: Optional[str] = None,
) -> str:
    """
    Build the writer-stage prompt for the story outline.

    The writer converts the planner's story structure plan (if available)
    into a readable outline with prose paragraphs and numbered beats.

    Parameters
    ----------
    age_band    : Target reader age band
    genre       : Story genre
    seed        : The user's original story seed idea
    blueprint   : Optional story structure plan from the planner stage
    style_hints : Optional prose style guidance

    Returns
    -------
    str
        A fully constructed prompt string for the outline writing stage.
    """
    blueprint_section = (
        f"\n\n**Story Structure Plan (use this as your specification):**\n{blueprint}"
        if blueprint else ""
    )

    style_section = (
        f"\n\n**Style Guidance:**\n{style_hints}"
        if style_hints else ""
    )

    age_guidance = {
        "7-9":   "simple vocabulary, short sentences, clear moral lessons, gentle conflicts",
        "10-12": "moderate vocabulary, engaging plots, relatable characters, age-appropriate challenges",
        "13-15": "richer vocabulary, complex themes, character development, emotional depth",
        "16+":   "sophisticated vocabulary, mature themes, nuanced characters, complex narratives",
    }

    return f"""You are a professional fiction writer. Write a story outline for a {genre} story for readers aged {age_band}.

---

## Story Seed
{seed}{blueprint_section}{style_section}

## Age Band Guidelines
{age_guidance.get(age_band, age_guidance["10-12"])}

---

## Instructions

Write a story outline in the following exact format:

1. Two short paragraphs of outline prose that describe the story arc clearly and engagingly.
   - Paragraph 1: introduce the protagonist, the world, and the central conflict.
   - Paragraph 2: describe how the conflict escalates and resolves.

2. Then write 4 to 6 numbered story beats.
   - Each beat is one sentence describing a key story event.
   - Beats must be in chronological order.
   - Beats must be specific, not vague.

**Format exactly like this:**

[Outline paragraph 1]

[Outline paragraph 2]

BEATS:
1. [First beat]
2. [Second beat]
3. [Third beat]
4. [Fourth beat]

Rules:
- Follow the story structure plan if one is provided
- Keep the outline age-appropriate for {age_band} readers
- Follow {genre} genre conventions
- Keep the outline under 1000 words (if necessary, keep it concise and focused)
- End after the last beat
- Do not add commentary, titles, or closing remarks

Write only the outline.
"""
