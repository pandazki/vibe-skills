# Vibe Skills

**Bruh, Take Notes.** Give your coding agent a reference and a real user task. It compares the same interaction in both products, works out what is worth borrowing, and checks the result in your app. Your product keeps its own visual language unless you ask for a redesign.

## See what changed

### What changed in my draft?

A second editor changed the exhibition date and meeting place. The old conflict view showed the server copy. To decide what to keep, you had to remember what you had written. The refined view puts both versions above the same two actions and marks the changed words. You can see **29 vs. 28** and **South Hall vs. East Hall** before you commit to either version.

![Refined conflict view. The current version and my draft are side by side with the date, hall and wording differences marked.](docs/showcase/refine-compare-after.png)

<details>
<summary>See the original conflict view</summary>

![Original conflict view. Only the current server text is visible above the decision buttons.](docs/showcase/refine-compare-before.png)

</details>

### Which question needs my answer?

The original inbox mixed request type, task, topic and age on one line. The refined queue gives the question its own line, moves age to a consistent position on the right, and keeps the irreversible-action warning beside the approval it belongs to. Same three requests, same paper palette.

![Refined inbox. Each question leads its row, the age is aligned on the right, and the irreversible approval carries its warning.](docs/showcase/refine-inbox-after.png)

<details>
<summary>See the original inbox</summary>

![Original inbox. Each request has a single metadata line beneath its title.](docs/showcase/refine-inbox-before.png)

</details>

Both pairs are desktop application captures using synthetic records. For a small runnable example, the [bookshop audit](bruh-take-notes/examples/bookshop/) includes the original page, the refined page, keyboard recordings and a local report. Open `index.html` in a clone to compare them.

## Run it

**Claude Code** — register the marketplace and install the featured plugin:

```text
/plugin marketplace add pandazki/vibe-skills
/plugin install bruh-take-notes@vibe-skills
```

**Codex** — from the terminal:

```sh
codex plugin marketplace add pandazki/vibe-skills
codex plugin add bruh-take-notes@vibe-skills
```

Try this in a project:

> Use bruh-take-notes on the message composer only. Refine it in our existing style. Compare adding and removing an attachment with the attached recording. Show me the before and after, including what happens when the upload fails.

| Skill in the plugin | When to use it |
| --- | --- |
| [bruh-take-notes](bruh-take-notes/skills/bruh-take-notes/SKILL.md) | Bring a recording, screenshot, prototype, spec or another product. Choose a module or the whole system, then refinement or redesign. Refinement can start from your existing design. |
| [bruh-take-notes-affectui](bruh-take-notes/skills/bruh-take-notes-affectui/SKILL.md) | Use affectUI as the interaction reference. Glance over the accessible catalog, narrow it by user task and open the actual component. Free works without a key. A verified key adds Pro. [Browse the task index](bruh-take-notes/skills/bruh-take-notes-affectui/references/index.md). |

For a larger pass, the agent saves a searchable audit page with stable entries, before/after captures, reference notes and progress. It resumes from that list and replays the main user journeys on the integrated build. `take-a-cue` is an alternate name for the general workflow.

## Contextual Illustrator

[Contextual Illustrator](contextual-illustrator/skills/contextual-illustrator/README.md) makes images for the content around them. It reads nearby examples and their style notes, so a new diagram or illustration belongs with its neighbors. GPT Image 2.6 Sunburst is the default across OpenAI, fal.ai and OpenRouter. Select Flare for quick drafts, or explicitly choose a supported older model to reproduce earlier work.

Install `contextual-illustrator@vibe-skills` with the same client command as above. Web Explorer has been retired from this marketplace.

## Development

Each plugin owns its portable manifest, Claude Code manifest and `skills/<name>/SKILL.md` entry points. Detailed instructions, examples and executable checks live beside the relevant skill. To run the repository checks:

```sh
python3 tools/check_catalog.py
python3 -m unittest discover -s bruh-take-notes/tests
node --test contextual-illustrator/skills/contextual-illustrator/tests/generate_image.test.mjs
```

MIT
