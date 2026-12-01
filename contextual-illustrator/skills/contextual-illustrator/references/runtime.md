# Runtime and provider reference

## Credentials and execution

Use an existing runtime: `scripts/generate_image.mjs` runs on Node.js 18+ or Bun; `scripts/generate_image.py` runs independently on Python 3.10+ with the standard library. Neither requires package installation. The shell launcher selects Node, then Python, then the legacy bash + curl + jq implementation. The legacy path supports fal/OpenRouter, including GPT Image 2.6; GPT Image 2.6 through OpenAI requires Node.js 18+ or Python 3.10+. Do not install extra language runtimes when an available one works.

Configure keys in the process environment or a local `.env`. Process variables take precedence. The scripts read the skill directory's `.env` if present; otherwise they search upward from the current directory and read the first `.env` found. They read only one file, without merging multiple `.env` files. Never request a secret in chat, echo its value, commit it, or include it in a sidecar. If credentials are absent, tell the user to configure the relevant variable locally and retry. Key management: [OpenAI](https://platform.openai.com/api-keys), [fal.ai](https://fal.ai/dashboard/keys), [OpenRouter](https://openrouter.ai/keys).

Automatic routing preserves existing installations:

| Available key (first match) | Backend | Default model |
| --- | --- | --- |
| `OPENAI_API_KEY` | `openai` | `gpt-image-2.6-sunburst` |
| `FAL_KEY` | `fal` | `gpt-image-2.6-sunburst` |
| `OPENROUTER_API_KEY` | `openrouter` | `gpt-image-2.6-sunburst` |

`--backend openai|fal|openrouter` selects a provider explicitly. An explicit model must be supported by the selected provider; incompatibility fails instead of silently switching models or providers. Both 2.6 models support all three providers. On fal, the endpoints are `openai/gpt-image-2.6/{sunburst|flare}/text-to-image` and `openai/gpt-image-2.6/{sunburst|flare}/edit`. Without an explicit backend, `gpt-image-2` prefers fal then OpenAI, while `gemini-3-pro` prefers fal then OpenRouter. Gemini is generation-only in this CLI. See each script's `--help` for the executable contract.

## Commands

Use absolute output directories when running from the skill directory, so files stay next to the user's content. Replace `/absolute/project/images` with the actual destination.

Detailed illustration (Sunburst, official OpenAI API):

```bash
node "{SKILL_PATH}/scripts/generate_image.mjs" \
  "Your context-aware prompt with exact labels here" \
  --backend openai --model gpt-image-2.6-sunburst \
  --aspect-ratio 16:9 --quality high --output-format png \
  --output-dir /absolute/project/images --filename-prefix descriptive-name
```

Fast alternative: replace the model with `gpt-image-2.6-flare`. For a draft, `--quality medium` can reduce output detail; model selection and quality are separate choices.

Edit an existing image; describe both the requested change and the features to retain:

```bash
node "{SKILL_PATH}/scripts/generate_image.mjs" \
  "Same scene and palette; replace the headline with 'Hello World'" \
  --backend openai --model gpt-image-2.6-sunburst \
  --image-urls https://example.com/source.png \
  --mask-url https://example.com/mask.png \
  --output-dir /absolute/project/images --filename-prefix edited-hero
```

Reference images and optional masks accept HTTP(S) or data URLs. The CLI accepts up to 16 reference images. OpenRouter edits use `input_references`; `--mask-url` is unsupported on OpenRouter and is rejected. Use OpenAI or fal when a mask is required. A mask requires an input image; transparent mask areas specify the edit region. Inspect the source first. For local sources, encode them as data URLs without exposing their contents in logs. Omitting the mask permits a whole-image edit.

GPT Image 2.6 on fal uses `--backend fal`. OpenRouter uses `--backend openrouter` and its `/api/v1/images` API with model ID `openai/gpt-image-2.6-sunburst` or `openai/gpt-image-2.6-flare`; the script maps the short model name. For the existing GPT Image 2 model, opt in explicitly:

```bash
node "{SKILL_PATH}/scripts/generate_image.mjs" \
  "Your crafted prompt here" --backend fal --model gpt-image-2 \
  --aspect-ratio 16:9 --quality high \
  --output-dir /absolute/project/images --filename-prefix hero-microservices
```

Explicit Gemini aesthetic (the existing chat/completions workflow):

```bash
node "{SKILL_PATH}/scripts/generate_image.mjs" \
  "Your crafted prompt here" --backend openrouter --model gemini-3-pro \
  --aspect-ratio 16:9 --resolution 1K --output-format png \
  --output-dir /absolute/project/images --filename-prefix descriptive-name
```

Use `--backend fal` for Gemini on fal. Alternative invocations are `python3 "{SKILL_PATH}/scripts/generate_image.py" ...` and `bash "{SKILL_PATH}/scripts/generate_image.sh" ...`, with the same arguments and JSON result. With neither modern runtime available, the shell launcher retains the standalone curl/jq fal/OpenRouter path; that path supports GPT Image 2.6 on fal and OpenRouter but cannot use the direct OpenAI backend. With Bun, invoke the `.mjs` file directly.

## Parameters and results

| Flag | Purpose |
| --- | --- |
| `--model` | `gpt-image-2.6-sunburst`, `gpt-image-2.6-flare`, `gpt-image-2`, or `gemini-3-pro`. |
| `--num-images` | 1–4; normally 1, or 2 for alternatives. |
| `--aspect-ratio` | `auto`, `21:9`, `16:9`, `3:2`, `4:3`, `5:4`, `1:1`, `4:5`, `3:4`, `2:3`, `9:16`. Maps to provider-supported sizes; it does not guarantee an exact ratio on OpenAI. |
| `--quality` | GPT Image: `low`, `medium`, `high` (default high). |
| `--complexity` | GPT Image 2.6: `low`, `medium`, `high`; maps to OpenAI `complexity`, fal `reasoning_effort`, or OpenRouter `provider.options.openai.complexity`. Omit unless the task calls for controlling it. |
| `--image-size` | Overrides ratio mapping. OpenAI: `auto`, `1024x1024`, `1536x1024`, `1024x1536`, or supported legacy preset aliases mapped to those sizes. fal: preset or explicit `WxH`. OpenRouter GPT Image 2.6 rejects this flag; use `--aspect-ratio`. |
| `--image-urls` / `--mask-url` | GPT Image editing inputs; optional mask on OpenAI/fal only. |
| `--resolution` | Gemini only: `1K` (default), `2K`, `4K`; use larger sizes when placement needs them. |
| `--output-format` | `png` (default), `webp`, or `jpeg`; format alone does not request transparency. |
| `--safety-tolerance` | Gemini on fal only: 1–6, default 4. |
| `--seed` | Gemini on fal only. |
| `--output-dir` / `--filename-prefix` | Destination and descriptive basename; defaults `.` and `illustration`. |

fal's explicit GPT Image size constraints: multiples of 16, maximum edge 3840px, ratio no more than 3:1, and 655,360–8,294,400 total pixels. Do not apply those constraints to OpenAI's direct size options.

Successful output is JSON with `backend`, `model`, optional `endpoint`, `files` (saved local paths), `urls` (remote URLs when available), and `description`. OpenAI and OpenRouter base64 output is decoded and saved locally, so `urls` may be empty. Use the returned `files`, not a guessed filename. A successful request does not replace visual inspection.

If a request fails, inspect the provider error and chosen model/backend. Correct missing credentials, unsupported combinations, or invalid input; do not silently change a user-selected provider, lower quality, or substitute a model. Never expose credentials while diagnosing errors.

## Provider references

Verified 2026-12-01. These describe provider capabilities; the bundled CLI exposes only the parameters documented above (no SVG/GIF or drawn-markup interface).

- [Image generation guide](https://developers.openai.com/api/docs/guides/image-generation): direct API generation and editing.
- [Sunburst model](https://developers.openai.com/api/docs/models/gpt-image-2.6-sunburst): detailed visual work.
- [Flare model](https://developers.openai.com/api/docs/models/gpt-image-2.6-flare): fast generation and editing.
- [Image prompting](https://developers.openai.com/api/docs/guides/image-prompting?model=gpt-image-2.6): text, composition, and edit prompting.

- [fal GPT Image 2.6](https://fal.ai/gpt-image-2.6): Sunburst and Flare generation/editing endpoints.

- [OpenRouter image model catalog](https://openrouter.ai/api/v1/images/models): official model IDs and supported image-generation parameters.
