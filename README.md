# Bruh! Take notes.

“Bruh, take notes” is what you say when someone gets a detail so right you want your teammate to see it too. Give your coding agent a design you admire, or ask it to find one. It credits the original, explains the design choice, and works out how to implement it with your product’s own components.

Install for Codex and Claude Code in your project.

```sh
npx skills add pandazki/vibe-skills -a codex claude-code -y
```

[Explore two working examples and their design references →](https://pandazki.im/vibe-skills/)

## Agent Chat · bring a webpage

> **Bruh! Take notes, look at [Claude’s Artifacts](https://claude.com/features/artifacts). Who owes me a decision before Friday? Show me right here. I’ll open the handoff when I need it!**

<a href="https://pandazki.im/vibe-skills/demos/agent-chat/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/chat-stack.webp">
  <img src="docs/showcase/chat-wide.webp" alt="Same Friday chat and same decisions. The original has a bulleted reply in a message card. The refined reply lines up Thursday and Friday with the decisions and owners. The handoff opens on demand.">
</picture></a>

Same question, same two decisions. **Thu 3 PM · Priya. Fri 10 AM · Alex.** Read both straight from the reply on your phone. Need to change the handoff? Open the document, edit the deadline on the page, and download it. Your draft is still there when you return.

**[Drag to compare Agent Chat →](https://pandazki.im/vibe-skills/demos/agent-chat/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/agent-chat/?review=1) · [Watch the handoff edit](https://pandazki.im/vibe-skills/showcase/edit-a-handoff.mp4?v=relay2)

## Dashboard · let the agent find a reference

> **Bruh, take notes. Find a good incident queue. Eight runs failed. Which one needs my attention, and what happens when I resolve it?**

<a href="https://pandazki.im/vibe-skills/demos/dashboard/"><picture>
  <source media="(max-width: 960px)" srcset="docs/showcase/dashboard-stack.webp">
  <img src="docs/showcase/dashboard-wide.webp" alt="The same dashboard before and after. Before, four metrics and a donut push the incidents below the charts. After, five of the eight failures point to Payments sync beside Mina’s open incident.">
</picture></a>

**Payments sync accounts for five failures. Search indexing accounts for three.** Resolve Payments sync. The queue moves to Search indexing, and the report still counts all eight failures. The reference for this case was affectUI’s Decision Inbox. Watch what happens to a decision after you answer it, then try resolving Payments in the demo. [Study the original](https://www.affectui.com/components/decision-inbox).

**[Drag to compare Dashboard →](https://pandazki.im/vibe-skills/demos/dashboard/)** · [Open the design notes](https://pandazki.im/vibe-skills/demos/dashboard/?review=1)

Drag the divider to reveal the same part of each page. Choose **Before** or **After** to use it. Open **Review changes** for close-ups of the original, the revision, and the design choice behind each change. GPT-6.2 Sol built the starting pages. GPT-6.2 Astra refined them against the references. Both versions use the same sample data. Two affectUI studies informed the review panel itself. We studied selection contrast in Command Menu and the opening gesture in Glass Folder. [Watch it open](https://pandazki.im/vibe-skills/showcase/design-review.mp4?v=relay2) · [Command Menu](https://www.affectui.com/components/command-menu) · [Glass Folder](https://www.affectui.com/illustrations/glass-folder)

## Try it on your own app

Start with the [general skill](bruh-take-notes/skills/bruh-take-notes/SKILL.md). Bring a screenshot, product, or recording, or describe a user task and let the agent research relevant examples. Ask for a single flow or a full visual audit. By default the agent preserves the product’s design language. You can also ask it to explore a new direction.

Choose a focused edition when you want to study a particular collection. If you install skills individually, include the general skill for its shared audit tools.

| Skill | Where to look |
| --- | --- |
| [bruh-take-notes-affectui](bruh-take-notes/skills/bruh-take-notes-affectui/SKILL.md) | Study affectUI’s interactive previews. The free catalog works out of the box. A verified key adds Pro references. |
| [bruh-take-notes-beautifului](bruh-take-notes/skills/bruh-take-notes-beautifului/SKILL.md) | Explore Beautiful UI’s live examples and compare design choices across variants, such as the task list and capsules. |

## Thank you to the designers

We love the care the **affectUI** team puts into what happens *after* a click. Answer an item in Decision Inbox and watch it fold away. That small decision gives the next item room and taught us something concrete about our own queue. Thank you for making those interactions available to explore. [Visit affectUI](https://www.affectui.com/) · [Try Decision Inbox](https://www.affectui.com/components/decision-inbox)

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
