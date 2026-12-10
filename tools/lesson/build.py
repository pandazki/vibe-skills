#!/usr/bin/env python3
"""Build docs/learn/index.html, the hands-on lesson, from the files in this folder.

usage: python3 tools/lesson/build.py [--check]

The lesson runs on the Run Activity case of the site. It embeds the three published Relay pages and quotes the
skill and a real walkthrough of that case. Everything it quotes is read here and checked, so the page cannot
drift from its sources without this script saying so:

  docs/demos/dashboard/after.html, docs/demos/run-activity/{before,after}.html   the three live pages
  docs/demos/run-activity/audit/                                                 the walkthrough of the real run
  tools/lesson/run.json                                 which parts that run read, and what the scripts printed
  bruh-take-notes/skills/…                              the origin block, the quoted sentences, the probe itself

--check builds without writing and fails if docs/learn/index.html is out of date.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DOCS = REPO / "docs"
CASE = DOCS / "demos/run-activity"
AUDIT = CASE / "audit"
SKILL = REPO / "bruh-take-notes/skills/bruh-take-notes"
OUT = DOCS / "learn/index.html"


def read(path):
    return Path(path).read_text(encoding="utf-8")


def squeeze(text):
    return re.sub(r"\s+", "", text)


# ---- The three pages: the approved dashboard, and Run activity before and after ----
target, before, after = read(DOCS / "demos/dashboard/after.html"), read(CASE / "before.html"), read(CASE / "after.html")
assert read(AUDIT / "sources/dashboard.html") == target, "the walkthrough studied a different dashboard than the site publishes"
# The first build the lesson hands back leaves one row unchanged: the status labels keep their old pills.
labels = re.search(r"^  \.status-label \{ display: inline-flex;.*?^  \.run-row\[data-status=succeeded\] \.status-label::before \{ display: none; \}\n",
                   after, re.S | re.M)
assert labels and after.count(labels.group(0)) == 1, "the status label rules of the published page were not found"
OLD_LABELS = """  .status-label { justify-self: start; border-radius: 999px; padding: 3px 8px; color: #933753; background: #ffe4ec; font-size: 11px; font-weight: 650; line-height: 1.45; }
  .run-row[data-status=queued] .status-label { color: #5741b2; background: #efebff; }
  .run-row[data-status=succeeded] .status-label { color: #236346; background: #e7f5ed; }
"""

# ---- The probe, unchanged, inside the agent that runs in each embedded page ----
page_agent = read(HERE / "page-agent.js")
assert page_agent.count("__PROBE__") == 2  # once in the comment, once in the code
page_agent = page_agent.replace("(__PROBE__)", "(" + read(SKILL / "scripts/gap-probe.js") + ")")

# ---- The real run: which parts were read in which state, and what the scripts printed ----
run = json.loads(read(HERE / "run.json"))
parts, measured_rows, skeleton, console = run["parts"], run["rows"], run["skeleton"], run["console"]
# How each page reaches a state: the actions the real run performed, as steps the embedded agent follows.
STEPS = {
    "target": {"default": [], "attention": [], "range-open": [["click", "#range"]], "done": [["click", "[data-action=resolve]"]]},
    "before": {"default": [], "range-open": [["focus", "#period"]], "attention": [["click", "#rows .view"]],
               "done": [["click", "#rows .view"], ["click", "#retry"]]},
    "after": {"default": [], "attention": [], "range-open": [["click", "#range"]],
              "done": [["click", ".run-panel[data-expanded] [data-action=retry]"]]},
}
# For a reader to look at, a handled item has to stay open: both pages move on to the next item after a second.
# Closing and reopening its row cancels that, without changing what the row shows.
STAGE = json.loads(json.dumps(STEPS))
STAGE["target"]["done"] += [["click", ".incident-toggle"], ["click", ".incident-toggle"]]
STAGE["after"]["done"] += [["click", ".run-toggle"], ["click", ".run-toggle"]]
# Where on each 1440 × 900 page a row's moment happens: [x, y, width]; the height follows the window's proportions.
REGIONS = {
    "target": {"date-range": [900, 0, 540], "status-label": [820, 470, 620], "run-detail": [205, 440, 680], "retry-receipt": [205, 440, 680]},
    "before": {"date-range": [900, 62, 540], "status-label": [780, 330, 620], "run-detail": [380, 235, 680], "retry-receipt": [900, 0, 540]},
    "after": {"date-range": [900, 0, 540], "status-label": [820, 230, 620], "run-detail": [205, 215, 680], "retry-receipt": [205, 215, 680]},
}
# Every selector the lesson uses must still name something in the page it is used on.
SOURCES = {"target": target, "before": before, "after": after}
for side, states in list(STAGE.items()) + [(side, {state: [[None, selector] for selector in mapping.values()]})
                                            for side, by_state in parts.items() for state, mapping in by_state.items()]:
    for steps in states.values():
        for _, selector, *_ in steps:
            names = re.findall(r"#([\w-]+)|\.([\w-]+)|\[([\w-]+)(?:=([\w-]+))?\]", selector)
            for identifier, class_name, attribute, value in names:
                needle = (f'id="{identifier}"' if identifier else class_name if class_name
                          else f'{attribute}="{value}"' if value else attribute)
                # Three part names stand for things the old page does not have; that absence is the gap.
                absent = side == "before" and needle in ('data-action="undo"', "open-count")
                assert absent or needle in SOURCES[side] or needle in ("data-expanded", "aria-current"), (side, selector, needle)

# ---- The origin block of SKILL.md, word for word ----
skill = read(SKILL / "SKILL.md")
block = re.search(r"## 原点[^\n]*\n.*?```\n(.*?)```", skill, re.S).group(1)
terms, goals = [], []
for line in filter(None, (line.rstrip() for line in block.splitlines())):
    pieces = re.split(r"\s{2,}", line, maxsplit=2)
    if len(pieces) == 3 and len(pieces[0]) == 1:
        terms.append(pieces)
    else:
        goals.append(re.split(r"\s{2,}", line, maxsplit=1))
assert [term[0] for term in terms] == list("THAΔP") and [goal[0] for goal in goals] == ["目标", "一圈", "再来"]
EXAMPLES = {
    "T": "Overview 仪表盘。团队看过，说「这版对了」",
    "H": "Run activity 页现在的样子：紫色外壳，彩色卡片，点 View 才读得到失败原因",
    "A": "外壳、标题块、数字卡、状态标签，以及「在行内处理一件事」的做法。运行列表的四列不在里面",
    "Δ": "「看第一条失败的运行。Run activity 要点 View 进弹窗才读得到原因，Overview 的第一条待处理事故进页面时已经在行内展开。」",
    "P": "「打开 Run activity 不点任何东西，第一行下面就写着超时原因和一个墨色的 Retry。」",
}
terms_html = "\n".join(
    f'      <li><p class="sym"><b>{html.escape(symbol)}</b>{html.escape(name)}</p>'
    f'<p class="def">{html.escape(meaning)}</p>'
    f'<p class="eg"><span>Relay 里</span>{html.escape(EXAMPLES[symbol])}</p></li>'
    for symbol, name, meaning in terms)
goals_html = "\n".join(f"      <dt>{html.escape(name)}</dt><dd>{html.escape(text)}</dd>" for name, text in goals)


# ---- What the scripts printed during the run ----
def said(section, needle):
    found = [line for line in console[section]["lines"] if needle in line]
    assert len(found) == 1, (section, needle, found)
    return re.sub(r"（共 \d+ 项，.*?）$", "", found[0])


def counted(section):
    return int(re.fullmatch(r"共 (\d+) 处不同。.*", console[section]["lines"][-1]).group(1))


FOLLOWED = ["date-range", "status-label", "run-detail", "retry-receipt"]
refused = console["改 · brief before a prediction exists"]
assert refused["exit"] == 1 and len(refused["lines"]) == 1
search = console["定 · project search"]
assert search["exit"] == 0 and any("project://dashboard.html" in line for line in search["lines"])
real = {
    "search": {"command": 'python3 scripts/project_standard.py . "Run activity" --job "retry a failed run" --audit 走查目录 --exclude runs.html',
               "output": "\n".join(search["lines"])},
    "briefRefused": refused["lines"][0],
    "briefs": {key: console[f"改 · brief {key}"]["lines"][0] for key in FOLLOWED},
    "next": {
        "undecided": said("next (fresh)", "定 · "),
        "measure": said("next (target set)", "条目 run-detail"),
        "predict": said("next (gap recorded)", "条目 run-detail"),
        "brief": said("next (predicted)", "条目 run-detail"),
        "implement": said("next (briefed)", "条目 run-detail"),
        "review": said("next (implemented)", "条目 run-detail"),
        "done": said("next (accepted)", "队列暂无待办"),
    },
    "finish": said("finish", "终验"),
    "skeleton": [counted("量 · the page skeleton, default state · before"), counted("评 · the page skeleton, default state · after")],
}
for stage, line in (("measure", "停在「量」"), ("predict", "能被推翻的 prediction"), ("brief", "运行 brief"),
                    ("implement", "转为 implemented"), ("review", "停在「评」")):
    assert line in real["next"][stage], stage
assert real["finish"] == "终验通过。已复核 9 / 9 项（改动 8，保留 1）。" and real["skeleton"] == [74, 1], (real["finish"], real["skeleton"])
for entry, line in real["briefs"].items():
    assert line == f"{entry} 的对象、差距和预测已锁定，可以动手或派工。", line

# ---- The rows of the run's ledger that the lesson follows: four changes and the one that was kept ----
audit = json.loads(read(AUDIT / "audit.json"))
EXTRA = {
    "date-range": {"label": "日期范围", "look": "现状用的是浏览器自己的下拉菜单，点开它：里面只有两个名字。对象的列表在名字下面写着日期。",
                   "agree": "Overview 有同一个控件，它在选之前就回答了「最近 7 天算到哪天」。这一条在对齐面里。",
                   "disagree": "保留要写得出依据。同一个产品里，相邻两页的日期范围用了两种控件，这没有出处。"},
    "status-label": {"label": "状态标签", "scene": "default", "look": "现状每一行都有一枚彩色胶囊。对象只给等人处理的状态上色。",
                     "agree": "Overview 只给等人决定的状态上色。满屏的彩色胶囊正好相反，这一条在对齐面里。",
                     "disagree": "保留要写得出依据。12 行里 7 行绿色、5 行粉色，两种一样重，要处理的那几行并不显眼。"},
    "run-detail": {"label": "失败详情", "look": "现状要先点 View，原因才出现在弹窗里。对象进页面时就已经展开。",
                   "agree": "Overview 把待处理的事放在行内展开。读原因要先进弹窗，这一步可以省掉，这一条在对齐面里。",
                   "disagree": "保留要写得出依据。弹窗里的四格在行里本来就有，它只是让人多点了一下。"},
    "retry-receipt": {"label": "重试回执", "look": "现状的绿色提示只停 3 秒，没看到就再点一次。对象的回执和撤销留在那一行里。",
                      "agree": "Overview 把回执和撤销留在被操作的那一行。提示三秒就走，写的还是「成功」，这一条在对齐面里。",
                      "disagree": "保留要写得出依据。提示消失以后，页面上没有任何地方说刚才发生过什么，也撤销不了。"},
    "columns": {"label": "列表的四列", "gap": "运行列表有 Run、Started、Duration、Status 四列。Overview 的队列列的是 Incident、Affected runs、Owner、Status。",
                "agree": "运行的编号、开始时间和时长是这一页自己的信息，在对齐面以外。保留也是一行：写明依据，最后同样要验收。",
                "disagree": "Overview 的队列列的是事故，这一页列的是运行。把列改成和队列一样，就读不出哪次运行在什么时候跑了多久。对齐面是做法，内容不在里面。"},
}
by_id = {entry["id"]: entry for entry in audit["entries"]}
rows, recorded = [], {}
for key in FOLLOWED + ["columns"]:
    entry, extra = by_id[key], EXTRA[key]
    decision, alignment = entry["takeNote"], entry.get("alignment", {})
    row = {"id": key, "status": entry["status"], "title": entry["title"], "label": extra["label"],
           "gap": alignment.get("before") or extra["gap"], "after": alignment.get("after", ""),
           "translation": decision["translation"], "prediction": decision.get("prediction", ""),
           "acceptance": entry["acceptance"]["verdict"], "agree": extra["agree"], "disagree": extra["disagree"],
           "scene": extra.get("scene"), "look": extra.get("look", "")}
    if key in measured_rows:
        row.update(measured_rows[key])
        recorded[key] = [len(json.loads(read(AUDIT / entry["measured"][side]))["differences"]) for side in ("before", "after")]
        row["recorded"] = recorded[key]
    rows.append(row)
assert [row["status"] for row in rows] == ["accepted"] * 4 + ["keep"]
assert recorded == {"date-range": [3, 0], "status-label": [10, 0], "run-detail": [37, 0], "retry-receipt": [17, 0]}, recorded
study = audit["referenceStudies"][0]
questions = [{"id": question["id"], "question": question["question"], "before": question["before"], "actionsBefore": question["actions"],
              "answer": study["review"]["answers"][question["id"]]["answer"], "locator": study["review"]["answers"][question["id"]]["locator"],
              "actionsAfter": study["review"]["answers"][question["id"]]["actions"]} for question in study["questions"]]
assert [(question["actionsBefore"], question["actionsAfter"]) for question in questions] == [(0, 0), (0, 0), (1, 0)]

data = {
    "pages": {"target": target, "before": before, "after": after},
    "variant": {"from": labels.group(0), "to": OLD_LABELS},
    "pageAgent": page_agent,
    "probe": {"frame": "body", "parts": parts, "steps": STEPS, "stage": STAGE, "regions": REGIONS, "skeleton": skeleton},
    "rows": rows,
    "questions": questions,
    "walk": "../demos/run-activity/audit/index.html",
    "real": {**real, "entries": len(audit["entries"])},
}

# ---- Sentences the lesson gives as the skill's own: each must still be in the skill's documents ----
docs = squeeze(skill + "".join(read(path) for path in sorted((SKILL / "references").glob("*.md")))
               + read(SKILL.parent / "bruh-take-notes-affectui" / "SKILL.md"))
template, script = read(HERE / "lesson.html"), read(HERE / "lesson.js")
QUOTED = [
    "Bruh，你看看人家这一下做得多好。而你呢？",
    "没有 T，方向就成了 agent 自己的口味，用户没见过，也没法同意或反对。",
    "没有 A，对齐会滑向照抄，改完用户认不出自己的产品。",
    "没量 Δ，改动没有依据，只剩「我觉得这样更好」。",
    "没有 P，改成什么样都能说成功。",
    "不回同一个 T 再量，没人知道近了没有。",
    "Δ′ 里还有不该留的差距，或者 P 落空，就带着 Δ′ 回到「量」",
    "在 A 上，H 离 T 更近了，原来做对的也没丢。",
    "这三项定错了，后面每一步都在朝错的方向优化。",
    "对象要从比较里选出来，碰巧先看到的那一个不算。",
    "间距收多紧，反馈说几句，状态色用多重。",
    "没给参考时，「人家」就是项目里已经做对的那一页。",
    "外部产品做得再好，也是别人的取舍，带着另一套密度、语气和节奏。",
    "执行器报告完成，说的是它改了什么",
]
lesson = squeeze(template + script)
for sentence in QUOTED:
    assert squeeze(sentence) in docs, f"not in the skill documents: {sentence}"
    assert squeeze(sentence) in lesson, f"not in the lesson: {sentence}"

# ---- One page ----
# The headings use the site's display face. A page opened from a folder may not fetch a font from a sibling folder,
# so the lesson carries its own copy of the same file; on the site the result is identical.
face = base64.b64encode((DOCS / "showcase/type/instrument-serif.woff2").read_bytes()).decode("ascii")
font = ('@font-face{font-family:"Instrument Serif";src:url("data:font/woff2;base64,%s") format("woff2");'
        "font-style:normal;font-weight:400;font-display:swap}\n" % face)
payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
pieces = {
    "{{CSS}}": font + read(HERE / "lesson.css").strip(),
    "{{TERMS}}": terms_html,
    "{{GOALS}}": goals_html,
    "{{DATA}}": payload,
    "{{COMPARE_JS}}": read(HERE / "compare.js").strip(),
    "{{LESSON_JS}}": script.strip(),
}
page = template
for mark, value in pieces.items():
    assert page.count(mark) == 1, mark
    assert "</script" not in value.lower() or mark == "{{CSS}}", mark
    page = page.replace(mark, value)
assert "{{" not in page.split('<script type="application/json"')[0], "unfilled placeholder"
assert "/Users/" not in page and "/home/" not in page, "a local path must not reach the published page"
if "--check" in sys.argv:
    if not OUT.is_file() or read(OUT) != page:
        raise SystemExit(f"{OUT.relative_to(REPO)} is out of date. Run python3 tools/lesson/build.py")
    print(f"{OUT.relative_to(REPO)} is up to date")
else:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(page, encoding="utf-8")
    print(f"wrote {OUT.relative_to(REPO)} · {len(page.encode('utf-8')) / 1024:.0f} KB")
