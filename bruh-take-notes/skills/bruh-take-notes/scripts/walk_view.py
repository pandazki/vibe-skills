"""Render the same local walk in a read-only report, a full audit or a showcase."""
from html import escape
from pathlib import Path
from urllib.parse import quote

from ledger_notes import objects, stable_id
from ledger_walk import BASIS, steps

ASSETS = Path(__file__).resolve().parents[1] / "assets"


def h(value):
    return escape(value) if isinstance(value, str) else ""


def walk_style():
    return "<style>" + "\n".join((ASSETS / path).read_text(encoding="utf-8")
                                  for path in ("walk.css", "viewer.css")) + "</style>"


def walk_script():
    return "<script>" + (ASSETS / "walk.js").read_text(encoding="utf-8") + "</script>"


def render_walk(walk, media, entries, *, english=False, prefix=""):
    def label(zh, en):
        return en if english else zh

    def capture(step, moment):
        raw = step.get(moment)
        shot = raw if isinstance(raw, dict) else {}
        basis = str(shot.get("basis", "unknown"))
        result = h(shot.get("result")) or label("待实走", "Not yet checked")
        image, video = shot.get("image"), shot.get("video")
        tag = label(BASIS.get(basis, "未验证"), basis.capitalize())
        action = h(shot.get("action") or step.get("action"))
        content = f'<p class="walk-action">{action}</p>'
        if basis == "observed" and isinstance(image, str) and media.get(image) == "image":
            url = h(prefix + quote(image))
            content += (f'<a class="walk-shot" href="{url}" aria-label="{label("放大", "Inspect")} · {action}">'
                        f'<img loading="lazy" src="{url}" alt="{result}"></a>')
        else:
            content += f'<div class="walk-placeholder">{tag}</div>'
        if isinstance(video, str) and media.get(video) == "video":
            tag += f' · <a href="{h(prefix + quote(video))}" data-media="video">{label("看录像", "Recording")}</a>'
        if shot.get("locator"):
            tag += " · " + h(shot["locator"])
        return (f'<div data-capture="{moment}">{content}<p class="walk-result">{result}</p>'
                f'<small>{tag}</small></div>')

    wid = h(walk.get("id"))
    paired = any("after" in s for s in steps(walk))

    def lane(path):
        cards = []
        for step in objects(path.get("steps")):
            sid = wid + "." + h(step.get("id"))
            links = []
            if isinstance(step.get("entries"), list):
                for ref in step["entries"]:
                    if stable_id(ref) and ref in entries:
                        links.append(f'<a href="#entry-{ref}">{h(entries[ref].get("title"))} →</a>')
            extra = f'<p class="walk-question">{h(step["question"])}</p>' if step.get("question") else ""
            cards.append(f'<li id="walk-{sid}"><a class="walk-num" href="#walk-{sid}">{len(cards)+1:02}</a>'
                         + capture(step, "before") + (capture(step, "after") if paired else "")
                         + extra + "".join(links) + "</li>")
        return '<ol class="walk-lane">' + "".join(cards) + "</ol>"

    buttons = ""
    if paired:
        buttons = (f'<div class="walk-switch" role="group" aria-label="{label("旅程版本", "Journey version")}">'
                   f'<button type="button" data-moment="before" aria-pressed="true">{label("改前", "Before")}</button>'
                   f'<button type="button" data-moment="after" aria-pressed="false">{label("改后", "After")}</button></div>')
    actions = {s.get("id"): i for i, s in enumerate(objects(walk.get("steps")), 1) if stable_id(s.get("id"))}
    branches = ""
    for branch in objects(walk.get("branches")):
        origin = actions.get(str(branch.get("from")), 0)
        branches += (f'<details class="walk-branch" data-origin="{origin}"><summary>{h(branch.get("title"))}'
                     f'<span>↳ {label("从主线", "From step")} {origin:02}</span></summary>{lane(branch)}</details>')
    more = ""
    if stable_id(walk.get("story")):
        more = f'<a href="#story-{walk["story"]}">{label("查看终验故事", "Final story")} →</a>'
    route = list(steps(walk))
    missing = []
    for moment, name in [("before", label("改前", "Before")), ("after", label("改后", "After"))]:
        if not paired and moment == "after":
            break
        count = sum(1 for step in route if isinstance(step.get(moment), dict)
                    and step[moment].get("basis") == "observed" and str(step[moment].get("image")) in media)
        if count < len(route):
            missing.append((name + " " if paired else "") + str(len(route)-count) + label(" 步缺实拍", " missing captures"))
    gaps = f'<p class="walk-gaps">{" · ".join(missing)}</p>' if missing else ""
    build = h(walk.get("build")) + (" → " + h(walk.get("afterBuild")) if paired else "")
    return (f'<article class="walk" id="walk-{wid}" data-active-version="before">'
            f'<header><h3>{h(walk.get("title"))}</h3>{buttons}</header>'
            f'<p class="walk-intent">{h(walk.get("intent"))}</p>'
            f'{gaps}{lane(walk)}{branches}<footer><small>{h(walk.get("context"))} · {build}</small>{more}</footer></article>')


def walk_report(data, media, entries):
    walks = objects(data.get("walks"))
    if not walks:
        return ""
    return ('<section id="walks"><h2>用户旅程</h2>'
            + "".join(render_walk(w, media, entries) for w in walks) + "</section>")
