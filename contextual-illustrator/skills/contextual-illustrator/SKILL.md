---
name: contextual-illustrator
description: >-
  Generate or edit context-aware illustrations for documents, webpages, blog posts,
  slides, banners, icons, diagrams, infographics, and UI mockups. Use when visual
  content is requested or would improve an artifact, especially when images must
  match surrounding text, exact labels, existing visuals, or a project's style.
  Supports GPT Image 2.6 Sunburst and Flare through OpenAI, fal.ai, or OpenRouter; preserves style across sessions with .ctxillu.md sidecars.
---

# Contextual Illustrator

Create an image that belongs in its surrounding content, then inspect and integrate it.
Resolve `{SKILL_PATH}` to this skill's installed directory; keep outputs near the content they serve.

## Workflow

1. **Check execution.** Read [runtime setup and commands](references/runtime.md). Use an available runtime and configured credentials. `OPENAI_API_KEY` uses OpenAI directly. Never ask for keys in chat, print them, or write them into artifacts. If none are configured, explain local environment/`.env` setup without requesting the secret itself.
2. **Read context.** Scan the output directory and its immediate parent for `*.ctxillu.md`; read any matches in full before drafting. Read the relevant content, examine nearby visuals, and identify purpose, subject, audience, tone, placement, and aspect ratio.
3. **Resolve style.** Apply this order: current explicit user instruction → sibling sidecars → existing visuals/brand/document context → elegant minimal. The baseline is soft muted colors, clean composition, subtle texture, restrained detail, generous whitespace, and gentle natural lighting. Reuse style descriptors verbatim across a set. If sidecars conflict, prefer the most recent and flag the divergence.
4. **Choose content and model.** For exact labels, dense information, fine detail, or final edits, use **GPT Image 2.6 Sunburst** (`gpt-image-2.6-sunburst`, the default on all three providers). For fast exploration, use **Flare** (`gpt-image-2.6-flare`). Both generate and edit. Keep explicit legacy `gpt-image-2`/fal and `gemini-3-pro`/fal or OpenRouter choices working. Read [prompting and examples](references/prompting.md) for information-carrying images or when composing a new prompt.
5. **Draft and generate.** Specify subject, style, composition, mood, and relevant rendering details. Information-carrying images need exact strings, values, and labels; atmospheric images usually need little or no text. Honor the user's `minimal` / `balanced` / `dense` preference. Use the bundled scripts and [runtime reference](references/runtime.md) for flags and edit commands.
6. **Inspect and integrate.** Open the generated file; check text, crop, visual coherence, and edit fidelity. Revise defects. Insert the image at its intended location with meaningful alt text and verify the surrounding flow. Report the actual file path; distinguish generated output from inspected output.
7. **Preserve continuity when useful.** Sidecars are off for one-off scratch work. Read [sidecar specification](references/sidecars.md) and write/update `<image-stem>.ctxillu.md` for existing sidecar projects, lasting preferences, long-lived artifacts, series, matching prior work, or iterative edits. Preserve standing preferences and record iteration changes.

## References

- [Runtime setup, provider routing, parameters, commands, and troubleshooting](references/runtime.md): before running a script or switching providers.
- [Prompting, exact-text examples, and model selection](references/prompting.md): when planning composition or text density.
- [Sidecar format, creation criteria, and regeneration rules](references/sidecars.md): when reading or saving project style.
