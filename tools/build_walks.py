"""Build the three public walks with the installed skill's offline renderer."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "docs/demos"
sys.path.insert(0, str(ROOT / "bruh-take-notes/skills/bruh-take-notes/scripts"))
from ledger import Ledger
from ledger_walk import validate_walks
from walk_view import render_walk, walk_script, walk_style

# Each row pairs the same intention. The action may differ or disappear.
CASES = {
    "agent-chat": (
        "Agent Chat", "Move Alex’s deadline", "The rollout moves from 10 AM to 2 PM. Which time will the team see in the handoff?",
        [
            ("thread", "Read Friday handoff", "The reply lists Alex and the original time in a bullet.",
             "Read Friday handoff", "The deadline is in the left column. The handoff opens below the reply."),
            ("edit", "Type the new time", "The draft asks for 2 PM. The original reply still says 10 AM.",
             "Open the handoff and edit Due", "Alex’s cell reads Fri 2 PM. The earlier chat stays beside the draft."),
            ("result", "Send the correction", "The thread now contains both times. The reader has to reconcile them.",
             "Choose Done", "The handoff itself now says Fri 2 PM. The chat preserves the original request.")
        ],
        "thread", "Check the source before editing",
        ("source", "Open the source card", "The entire source excerpt expands below the reply.",
         "Open the page reference", "The citation highlights QA sign-off in the original excerpt."),
        "Claude Artifacts", "Edit the value where the next reader will find it. Keep the conversation available for context."
    ),
    "dashboard": (
        "Dashboard", "Resolve a payment incident", "Two incidents are open. Resolve Payments sync and check what still needs attention.",
        [
            ("overview", "Read the week", "Eight runs failed. Two incidents are open. Their details are below the charts.",
             "Read the week", "The live incident count sits beside the historical failure count."),
            ("incident", "Choose View", "A dialog shows the timeout and the Resolve action over the dashboard.",
             "Read the incident queue", "The first row already shows the timeout, owner and Resolve action."),
            ("resolve", "Choose Resolve", "The dialog stays open. The history records the resolution.",
             "Choose Resolve", "The row offers Undo. One incident remains open and the week still has eight failed runs.")
        ],
        "resolve", "What if you resolved the wrong incident?",
        ("return", "Close the dialog", "Payments sync stays resolved. The list offers View, with no undo action.",
         "Choose Undo resolve", "Payments sync reopens. The queue returns to two open incidents."),
        "affectUI Decision Inbox", "Keep the result and the next available decision beside the item that changed."
    ),
    "run-activity": (
        "Run Activity", "Retry a failed payment run", "Find out why run #49177 failed, retry it and check what actually happened.",
        [
            ("list", "Find Payments sync", "The row says Failed. Each run has a View button.",
             "Find Payments sync", "The latest failure is expanded. Successful runs stay compact."),
            ("cause", "Open View", "A dialog explains the 30-second timeout. Retry run is at the bottom.",
             "Read the open row", "The timeout and Retry are visible without opening a dialog."),
            ("retry", "Choose Retry run", "A success message appears, but the row says Queued. Completion is still unknown.",
             "Choose Retry", "The receipt says Retry queued. Undo retry appears beside it.")
        ],
        "retry", "What if you retried the wrong run?",
        ("undo", "Open View again", "The dialog says Queued. It only offers Close.",
         "Choose Undo retry", "The row returns to Failed. Retry is available again."),
        "Relay’s approved dashboard", "Show the cause in place. Distinguish a queued retry from a successful run and let the operator undo it."
    )
}


def model(app):
    name, title, intent, rows, origin, label, branch, source, decision = CASES[app]
    folder = "media" if app == "run-activity" else "walk-media"

    def step(values):
        key, action, before, new_action, after = values
        return dict(id=key, action=action,
                    before=dict(basis="observed", result=before, image=f"{folder}/walk-{key}-before.webp"),
                    after=dict(basis="observed", action=new_action, result=after, image=f"{folder}/walk-{key}-after.webp"))

    return dict(id=app, title=title, intent=intent, build="before.html", afterBuild="after.html",
                context="Local demo · Chromium · 1440 × 900 · English",
                steps=[step(row) for row in rows], branches=[dict(title=label, **{"from": origin}, steps=[step(branch)])])


def page(app):
    name, _, _, _, _, _, _, source, decision = CASES[app]
    walk = model(app)
    root = DEMOS / app
    prefix = "audit/" if app == "run-activity" else ""
    data = json.loads((root / prefix / "audit.json").read_text()) if prefix else {}
    if prefix:
        source_walk = data["walks"][0]
        for lane, other in zip([source_walk] + source_walk["branches"], [walk] + walk["branches"]):
            assert lane.get("from") == other.get("from")
            for moment in ("before", "after"):
                assert [(s["id"], s[moment]["image"]) for s in lane["steps"]] == [
                    (s["id"], s[moment]["image"]) for s in other["steps"]]
    ledger = Ledger(root / prefix, dict(data, walks=[walk]))
    validate_walks(ledger)
    if ledger.errors:
        raise ValueError(ledger.errors)
    nav = "".join(f'<a href="../{slug}/walk.html" aria-current="{"page" if app == slug else "false"}">{case[0]}</a>'
                  for slug, case in CASES.items())
    extra = '<a href="audit/index.html#walks" lang="zh-CN">中文走查 →</a>' if prefix else ""
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{name} · User journey · Bruh, Take Notes.</title>
  <link rel="stylesheet" href="../../showcase/gallery.css?v=walk2">
  {walk_style()}
</head>
<body class="walk-site">
  <header class="masthead">
    <a class="brand" href="../../index.html#{app}">← Showcase</a>
    <nav aria-label="Try this case"><a class="repository" href="https://github.com/pandazki/vibe-skills">GitHub</a><a href="index.html#compare">Try the demo</a><a class="install-link" href="index.html?review=1">Design notes</a></nav>
  </header>
  <main>
    <nav class="walk-nav" aria-label="User journeys">{nav}</nav>
    {render_walk(walk, ledger.media, {}, english=True, prefix=prefix)}
    <section class="walk-decision"><div><p class="route">What we borrowed</p><h2>{source}</h2></div>
      <div><p>{decision}</p><a href="index.html?review=1">See the design decisions →</a> {extra}</div>
    </section>
  </main>
  {walk_script()}
</body>
</html>
"""


if __name__ == "__main__":
    for case in CASES:
        path = DEMOS / case / "walk.html"
        output = page(case)
        if "--check" in sys.argv:
            if not path.exists() or output != path.read_text():
                raise SystemExit(f"Stale {path.name} in {case}. Run python3 tools/build_walks.py")
        else:
            path.write_text(output)
