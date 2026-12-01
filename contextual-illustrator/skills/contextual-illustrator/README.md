# Contextual Illustrator

![Five-stage workflow: Scan sidecars, Analyze context, Craft prompt, Generate image, Capture spec — with a feedback loop that carries style across sessions.](images/workflow-overview.png)

Create and edit images that fit the surrounding document, webpage, presentation, or UI concept. The skill reads nearby text and visuals, respects exact labels and text-density preferences, and carries project style across sessions through optional `.ctxillu.md` sidecars.

## Models and setup

| Use | Model | Provider |
| --- | --- | --- |
| Detailed final images, exact text, careful edits | GPT Image 2.6 Sunburst | OpenAI directly, fal.ai, or OpenRouter |
| Fast exploration and iteration | GPT Image 2.6 Flare | OpenAI directly, fal.ai, or OpenRouter |
| Existing GPT Image integration | GPT Image 2 | fal.ai |
| Painterly aesthetic or existing Gemini integration | Gemini 3 Pro Image | fal.ai or OpenRouter |

Use Node.js 18+, Bun, or Python 3.10+; the JavaScript and Python implementations need no extra packages. The shell launcher chooses Node, then Python, and retains bash + curl + jq as a fallback for fal/OpenRouter workflows, including GPT Image 2.6. The direct OpenAI 2.6 path requires Node or Python. Configure credentials in your local environment or a private `.env` file; do not paste keys into chat or commit them. Copy `.env.example` for variable names.

Automatic selection prefers `OPENAI_API_KEY` → OpenAI/Sunburst, then `FAL_KEY` → fal/Sunburst, then `OPENROUTER_API_KEY` → OpenRouter/Sunburst. Explicit `--backend` and `--model` options override automatic selection; unsupported combinations fail clearly.

```bash
node scripts/generate_image.mjs \
  "A clean architectural illustration of interconnected service nodes, soft muted blue and gray, thin lines, generous whitespace" \
  --backend openai --model gpt-image-2.6-sunburst \
  --aspect-ratio 16:9 --quality high \
  --output-dir /absolute/project/images --filename-prefix hero-microservices
```

Choose `gpt-image-2.6-flare` for a faster draft. For editing, supply `--image-urls` and optionally `--mask-url`. See [runtime commands and parameters](references/runtime.md).

## Workflow and style continuity

The agent scans sidecars, analyzes purpose and placement, drafts a precise prompt, chooses a model, generates and inspects the image, and integrates it with alt text. Style priority is current user instructions → nearby sidecars → existing visuals or brand context → elegant minimal. Information-carrying images spell out exact strings and values; decorative images can stay text-free.

Sidecars are skipped for one-off scratch images. For a long-lived project, image series, saved preferences, or repeated edits, `<image-stem>.ctxillu.md` records reusable style descriptors, exact text, the prompt, and standing user preferences. Future images read those decisions first; regeneration preserves preferences and appends iteration notes.

- [Agent entry point](SKILL.md)
- [Prompting, text density, and examples](references/prompting.md)
- [Sidecar format and lifecycle](references/sidecars.md)
- [Runtime, providers, and troubleshooting](references/runtime.md)

The bundled [workflow sidecar](images/workflow-overview.ctxillu.md) and [text-density example sidecar](images/text-density-regimes.ctxillu.md) remain examples of earlier generations; their recorded models describe those original images.
