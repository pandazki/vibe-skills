# Bruh! Take notes.

Install in your project for Codex and Claude Code:

```sh
npx skills add pandazki/vibe-skills -a codex claude-code -y
```

[See what the agent borrowed in two working examples →](https://pandazki.im/vibe-skills/)

## Agent Chat · bring a webpage

> **Bruh! Take notes, look at [Claude’s Artifacts](https://claude.com/features/artifacts). Who owes me a decision before Friday? Show me right here. I’ll open the handoff when I need it!**

<a href="https://pandazki.im/vibe-skills/demos/agent-chat/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/chat-stack.webp">
  <img src="docs/showcase/chat-wide.webp" alt="Same Friday chat and same decisions. The original has a bulleted reply in a message card. The refined reply lines up Thursday and Friday with the decisions and owners. The handoff opens on demand.">
</picture></a>

Same question, same two decisions. **Thu 3 PM · Priya. Fri 10 AM · Alex.** Read both straight from the reply on your phone. Need to change the handoff? Open the document, edit the deadline on the page, and download it. Your draft is still there when you return.

**[Drag to compare Agent Chat →](https://pandazki.im/vibe-skills/demos/agent-chat/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/agent-chat/?review=1) · [Watch the handoff edit](https://pandazki.im/vibe-skills/showcase/edit-a-handoff.mp4)

## Dashboard · bring nothing

> **Bruh! Take notes, use affectUI to refine this dashboard. Eight runs failed. Why am I scrolling past a donut to find out what needs me?!**

<a href="https://pandazki.im/vibe-skills/demos/dashboard/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/dashboard-stack.webp">
  <img src="docs/showcase/dashboard-wide.webp" alt="The same dashboard before and after. Before, four metrics and a donut push the incidents below the charts. After, five of the eight failures point to Payments sync beside Mina’s open incident.">
</picture></a>

**Payments sync accounts for five failures. Search indexing accounts for three.** Resolve Payments sync. The queue moves to Search indexing, and the report still counts all eight failures. The agent found its own reference in affectUI’s free catalog. [See the Decision Inbox it borrowed from](https://www.affectui.com/components/decision-inbox).

**[Drag to compare Dashboard →](https://pandazki.im/vibe-skills/demos/dashboard/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/dashboard/?review=1)

Drag the divider to reveal the same part of each page. Choose **Before** or **After** to use it. Open **Review changes** for close-ups of the original, the revision, and the design choice behind each change. GPT-6.2 Sol built the starting pages. GPT-6.2 Astra refined them against the references. Both versions use the same sample data. The smoked-glass frame takes its tonal selection from affectUI’s dark Command Menu. The folder opens into a sheet of annotated screenshot pairs. [Watch it open](https://pandazki.im/vibe-skills/showcase/design-review.mp4?v=graphite1) · [Command Menu](https://www.affectui.com/components/command-menu) · [Glass Folder](https://www.affectui.com/illustrations/glass-folder)

## Try it on your own app

Use [bruh-take-notes](bruh-take-notes/skills/bruh-take-notes/SKILL.md) with a screenshot, webpage or recording. Use [bruh-take-notes-affectui](bruh-take-notes/skills/bruh-take-notes-affectui/SKILL.md) when you want the agent to pick references itself. Free works out of the box; a verified key adds Pro. Pick a module or the whole app, then **refine** the existing design or **redesign** it. A full pass leaves a searchable audit with screenshots, progress and replayable user journeys.

More real captures: version conflict [before](docs/showcase/refine-compare-before.png) / [after](docs/showcase/refine-compare-after.png), decision queue [before](docs/showcase/refine-inbox-before.png) / [after](docs/showcase/refine-inbox-after.png), and the [runnable bookshop audit](bruh-take-notes/examples/bookshop/).

## Also in the box

[Contextual Illustrator](contextual-illustrator/skills/contextual-illustrator/README.md) generates and edits illustrations in the style of the surrounding content. GPT Image 2.6 Sunburst is the default on OpenAI, fal.ai and OpenRouter; choose Flare for quick drafts. Web Explorer is retired.

<details>
<summary>Install through the native plugin marketplace</summary>

Claude Code:

```sh
claude plugin marketplace add pandazki/vibe-skills && claude plugin install bruh-take-notes@vibe-skills
```

Codex:

```sh
codex plugin marketplace add pandazki/vibe-skills && codex plugin add bruh-take-notes@vibe-skills
```

The Bruh plugin includes both editions and the `take-a-cue` alias. For the image plugin, install `contextual-illustrator@vibe-skills`.

</details>

<details>
<summary>Run the repository checks</summary>

```sh
python3 tools/check_catalog.py
python3 -m unittest discover -s bruh-take-notes/tests
node --test contextual-illustrator/skills/contextual-illustrator/tests/generate_image.test.mjs
```

</details>

MIT
