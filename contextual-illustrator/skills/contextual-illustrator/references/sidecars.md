# Sidecar specification and style continuity

A sidecar is a small markdown file written next to the image — `<image-stem>.ctxillu.md` — that records the production decisions for that image: subject, style, exact text strings, user preferences, and the prompt used. Future generations in the same project can read these sidecars (see the context scan in SKILL.md) to keep the look consistent over time and across sessions.

Sidecars are **not** written by default. Write one only when the work has a future — most asks are one-off and don't need the housekeeping. Use judgment based on the rubric below; when uncertain, generate first and ask a single short question.

**Write a sidecar when any of these is true:**
- A `.ctxillu.md` already exists in the target directory (the project is already using sidecars — keep up the convention).
- The user has expressed style preferences this session (palette, mood, brand tone, text density, font choices) that should outlive this turn.
- The image lives in a long-lived structure: a repo, blog, doc site, presentation deck, design system — not a scratch / tmp / `~/Downloads` dir.
- The image is part of a series (`fig1` + `fig2`, hero + inline, cover + thumbnails) where future images need to match.
- The user explicitly asked to "match", "stay consistent with", or "use the same style as" prior work.
- The user is iterating — regenerating with adjustments — which itself signals the image has a lifecycle.

**Skip when** clearly one-off: throwaway visual, scratch directory, single quick request with no broader context, generated content that won't be reused.

**If genuinely ambiguous** (e.g., reasonable doc-level project but unclear whether more images are coming), generate and integrate the image first, then ask once — briefly: *"Want me to drop a `.ctxillu.md` next to it? It saves the style and text decisions so the next image in this set can match."* One question, easy yes/no, don't push.

## Sidecar template

Write the sidecar next to the saved image. Use this template — fill every section that applies, omit ones that don't, keep it tight (aim for under 60 lines):

```markdown
---
image: <filename>.png
generated_at: <ISO 8601 UTC, e.g. 2026-04-30T14:22:00Z>
model: <gpt-image-2.6-sunburst | gpt-image-2.6-flare | gpt-image-2 | gemini-3-pro>
backend: <openai | fal | openrouter>
aspect_ratio: <e.g. 16:9>
quality: <low | medium | high>           # GPT Image only
resolution: <1K | 2K | 4K>               # gemini-3-pro only
text_density: <minimal | balanced | dense>  # only when image carries text
---

# Spec: <filename>

## Context
Where this image is used and what surrounding content it illustrates.

## Subject
What the image depicts.

## Style
Visual treatment — palette, mood, medium, references. Phrase descriptors so they can be reused **verbatim** in future prompts (e.g. "soft muted blue + warm gray, flat geometric, generous whitespace, gentle natural lighting").

## Composition
Framing, perspective, layout choices.

## Text & Typography
Exact strings rendered in the image, density preference, font character.

## User Preferences
Standing preferences from the user that should persist across regenerations. Quote where useful — e.g. *"don't use cartoon styles"*, *"match brand color #4A90E2"*, *"prefer dense labels over abstract shapes"*.

## Prompt
> The exact prompt sent to the model.

## Iteration Notes
(optional — only when the image is regenerated)
- 2026-04-30 — initial generation
```

## Regenerating an image that already has a sidecar

If a sidecar already exists for the filename being overwritten:

1. Read the existing sidecar first.
2. Refresh the **Context / Subject / Style / Composition / Text & Typography / Prompt** sections to reflect the new state.
3. **Preserve User Preferences** — only remove an entry if the user explicitly retracted it.
4. Append a one-line entry to **Iteration Notes** with date and what changed (e.g., `2026-04-30 — switched palette from cool blue/gray to warm earth tones at user's request`).

This way the sidecar acts as a living spec rather than a frozen log.

## Style Consistency Protocol

**Within a session** — after the first image, record the style descriptors used and reuse them verbatim for subsequent images. If the user changes style mid-session, adopt the new style going forward.

**Across sessions** — sidecars (`.ctxillu.md`, this reference) carry style continuity. When the context scan finds existing sidecars in the target directory, they are the source of truth for "what this project looks like." Adopt their descriptors verbatim before falling back to inference or defaults.
