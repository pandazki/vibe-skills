# Bruh! Take notes.

Install in your project for Codex and Claude Code:

```sh
npx skills add pandazki/vibe-skills -a codex claude-code -y
```

Then say it.

## Agent Chat · bring a webpage

> **Bruh! Take notes, give our chat [Claude’s Artifacts](https://claude.com/features/artifacts). It’s Friday. I need a handoff I can edit and send!**

<a href="https://pandazki.im/vibe-skills/demos/agent-chat/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/chat-stack.webp">
  <img src="docs/showcase/chat-wide.webp" alt="The original Relay chat returns a paragraph. The refined chat opens the same Friday decisions in an editable handoff beside the conversation.">
</picture></a>

The original chat tells you who owes what. The new one gives you **Friday handoff** beside the conversation. Click **Edit**, change Alex’s deadline right on the page, then download the Markdown. On a phone, tap the document in the reply and return to your draft when you’re done.

**[Try the Agent Chat before and after →](https://pandazki.im/vibe-skills/demos/agent-chat/)** · [Watch the six-second edit](https://pandazki.im/vibe-skills/showcase/edit-a-handoff.mp4)

## Dashboard · bring nothing

> **Bruh! Take notes, use affectUI to refine this dashboard. Eight runs failed. Why am I scrolling past a donut to find out what needs me?!**

<a href="https://pandazki.im/vibe-skills/demos/dashboard/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/dashboard-stack.webp">
  <img src="docs/showcase/dashboard-wide.webp" alt="The same dashboard before and after. Four KPI cards and a donut used to push incidents below the charts. After refinement the two incidents and their actions appear above the trend.">
</picture></a>

**Payments sync accounts for five failures. Search indexing accounts for three.** Resolve one and watch the open count drop. The agent found its own reference in affectUI’s free catalog. [See the Decision Inbox it borrowed from](https://www.affectui.com/components/decision-inbox).

**[Try the Dashboard before and after →](https://pandazki.im/vibe-skills/demos/dashboard/)**

Both demos use ordinary agent-built starting pages and the same fixture data before and after. You can play with them in your browser without an account.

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
