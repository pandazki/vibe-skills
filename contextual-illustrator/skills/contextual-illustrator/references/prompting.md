# Prompting and text density

Build a detailed image generation prompt that incorporates the surrounding content and chosen style. A good prompt includes:

1. **Subject**: What the image depicts (derived from context analysis, not just user words)
2. **Style**: Visual treatment (from the style priority order)
3. **Composition**: Framing, perspective, layout considerations
4. **Mood/Atmosphere**: Emotional tone that matches the surrounding content
5. **Technical details**: Medium, rendering style, lighting if relevant

**Example** — user is writing a technical blog post about microservices:

> A clean architectural diagram-style illustration showing interconnected service nodes,
> each represented as simple geometric shapes connected by thin lines, soft muted blue
> and gray palette, minimal flat design, generous whitespace, technical yet approachable.

## Text density and content richness

Match text density to **what the image is for** — not to outdated beliefs about what image models can do. Modern image models can produce labels, tables, headlines, and annotations; still inspect the result for accuracy. Avoid vague prompts such as "a dashboard with some metrics" when the image needs to carry specific information.

There are two regimes, and the right amount of text in each is very different:

- **Information-carrying images** (UI mockups, dashboards, infographics, diagrams with labels, charts with annotations, document or page renderings) — pursue **accuracy and completeness**. List the exact strings in full: if the surrounding doc has a 5-item list, name all 5; if it has three KPI cards, write all three values. Don't paraphrase, don't substitute "etc.", don't fall back to placeholder squiggles. Specify the intended content, then verify every rendered string.
- **Atmospheric / decorative images** (hero photography, abstract banners, mood pieces, illustrative spot-art) — little or no rendered text is normal and often preferred. Don't pad with copy just to fill space; let the surrounding page handle headlines.

If the user has expressed a density preference (`minimal` / `balanced` / `dense`) in this session or in a sidecar, respect it.

**Bad** (information-carrying, vague): "A blog hero showing a SaaS dashboard with some metrics."
**Good** (information-carrying, specified): "A blog hero showing a SaaS dashboard titled 'Sales Pipeline — Q4 2025', with sidebar items 'Overview / Deals / Contacts / Reports / Settings' and three KPI cards: 'Pipeline: $4.2M', 'Closed Won: $1.8M', 'Win Rate: 38%'."

**Bad** (information-carrying, vague): "A diagram of an authentication flow."
**Good** (information-carrying, specified): "A sequence diagram with four labeled lanes — 'Browser', 'API Gateway', 'Auth Service', 'Database' — and labeled arrows between them: 'POST /login', 'verify credentials', 'SELECT user', 'JWT token', '200 OK'."


## Model and composition choice

- Prefer `gpt-image-2.6-sunburst` for final information-carrying images, dense labels, exact copy, fine detail, or careful edits.
- Prefer `gpt-image-2.6-flare` when fast drafts or exploring alternatives matters more than final polish. It also supports generation and editing.
- Retain `gpt-image-2` for existing fal workflows; use `gemini-3-pro` for a requested painterly aesthetic or an existing Gemini workflow.
- Text density follows purpose and explicit preferences, not model choice. Atmospheric art usually needs little or no text; information-carrying images need complete content. Respect `minimal`, `balanced`, or `dense` preferences without dropping essential information.
- Choose 16:9 for a banner, 1:1 for a thumbnail, 4:3 for a document illustration, or 9:16 for a mobile/sidebar placement. Adjust for the actual layout.

## Inspection

Open the output, inspect crop, contrast, labels, text spelling, and continuity with nearby visuals. Correct defects with a focused edit when possible; state exactly what changes and what stays fixed. Never describe an uninspected output as verified.
