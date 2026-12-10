# Bruh! Take notes.

Refine your UI with Codex or Claude Code. Bring a design reference, ask your agent to find one, or start from a page you already approved.

```sh
npx skills add pandazki/vibe-skills -a codex claude-code -y
```

## Agent Chat · bring a webpage

> Bruh, take notes on [Claude Artifacts](https://claude.com/features/artifacts). Let me edit Alex’s deadline right in the handoff.

<a href="https://pandazki.im/vibe-skills/demos/agent-chat/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/chat-stack.webp">
  <img src="docs/showcase/chat-wide.webp" alt="Same Friday chat and same decisions. The original has a bulleted reply in a message card. The refined reply lines up Thursday and Friday with the decisions and owners. The handoff opens on demand.">
</picture></a>

The reply shows who owes each decision and when. Open the handoff, change Alex’s deadline to Friday at 2 PM, and download the updated document.

**[Drag to compare Agent Chat →](https://pandazki.im/vibe-skills/demos/agent-chat/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/agent-chat/?review=1) · [Watch the handoff edit](https://pandazki.im/vibe-skills/showcase/edit-a-handoff.mp4?v=relay2)

## Dashboard · start with a reference library

> Bruh, take notes. Give our dashboard the affectUI treatment. Open the date picker, too.

<a href="https://pandazki.im/vibe-skills/demos/dashboard/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/dashboard-stack.webp">
  <img src="docs/showcase/dashboard-wide.webp" alt="Two light dashboards showing the same week. The original uses colored KPI cards. The revised view groups four figures above the blue run chart and shows the first incident with its actions.">
</picture></a>

Open the date range on each dashboard. The original opens the browser’s menu. The new field shows the exact dates under each option and marks the current period. In the queue, resolve Payments sync to see the next incident while the week’s failure count stays at eight.

The dashboard studies [affectUI Agent / Model Usage](https://www.affectui.com/screens/agent-analytics), [Analytics](https://www.affectui.com/screens/analytics) and [Metrics Dashboard](https://www.affectui.com/blocks/metrics-dashboard). The date picker follows [Select](https://www.affectui.com/components/select?style=clean). The queue takes its cue from [Decision Inbox](https://www.affectui.com/components/decision-inbox).

**[Drag to compare Dashboard →](https://pandazki.im/vibe-skills/demos/dashboard/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/dashboard/?review=1)

## Run Activity · start with a page you approved

> Bruh, take notes. Run activity still looks like the old Relay. Let me retry right there.

<a href="https://pandazki.im/vibe-skills/demos/run-activity/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/runs-stack.webp">
  <img src="docs/showcase/runs-wide.webp" alt="The same week of runs on two pages. The original has tinted cards, with a pill and a View button on every row. The revised page uses the dashboard’s frame and cards, and opens the newest failed run in its row with a Retry button.">
</picture></a>

Nobody supplied a reference this time, so the skill looked inside the project first. The dashboard above was already approved, and it became the target. Run activity now opens on the same frame as Overview. The newest failed run shows its reason and Retry in the row; retry it, and the receipt and Undo stay there. Read part by part against the dashboard, the page differed in 74 places before and 1 after.

**[Drag to compare Run Activity →](https://pandazki.im/vibe-skills/demos/run-activity/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/run-activity/?review=1) · [Read the audit the skill handed back](https://pandazki.im/vibe-skills/demos/run-activity/audit/) (in Chinese)

[Explore all three examples](https://pandazki.im/vibe-skills/) · [Watch the design review](https://pandazki.im/vibe-skills/showcase/design-review.mp4?v=review9)

## Try it on your own app

Use the [general skill](bruh-take-notes/skills/bruh-take-notes/SKILL.md) with a link, screenshot, recording, or just a task. Ask for one interaction or a full UI audit. Your current style is the default.

New to the method? [Walk through one loop yourself](https://pandazki.im/vibe-skills/learn/) on the Run Activity pages. The lesson is in Chinese; its source is in [tools/lesson](tools/lesson/).

Choose a focused edition when you want to study a particular collection. If you install skills individually, include the general skill for its shared audit tools.

| Skill | Where to look |
| --- | --- |
| [bruh-take-notes-affectui](bruh-take-notes/skills/bruh-take-notes-affectui/SKILL.md) | Study affectUI’s interactive previews. The free catalog works out of the box. A verified key adds Pro references. |
| [bruh-take-notes-beautifului](bruh-take-notes/skills/bruh-take-notes-beautifului/SKILL.md) | Explore Beautiful UI’s live examples and compare design choices across variants, such as the task list and capsules. |

## Thank you to the designers

We love the care the **affectUI** team puts into what happens *after* a click. Answer an item in Decision Inbox and watch it fold away. That small decision gives the next item room and taught us something concrete about our own queue. Thank you for making those interactions available to explore. [Visit affectUI](https://www.affectui.com/) · [Try Decision Inbox](https://www.affectui.com/components/decision-inbox)

The review panel also draws on affectUI’s [Command Menu](https://www.affectui.com/components/command-menu) and [Glass Folder](https://www.affectui.com/illustrations/glass-folder).

We love **Beautiful UI** by **Turbo Product design studio** for a different reason. Switch Task Rows between *Capsules* and *List*. The tasks stay the same, so you can feel how much their grouping changes what catches your eye. Thank you, Turbo, for putting that level of craft into examples people can play with and learn from. [Explore Beautiful UI](https://www.beautifului.dev/#task-rows) · [Meet Turbo](https://turbodesign.co/)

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

The Bruh plugin includes the general skill, both library-specific editions, and the `take-a-cue` alias. For the image plugin, install `contextual-illustrator@vibe-skills`.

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
