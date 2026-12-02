"""Render an offline HTML evidence dashboard."""

import os
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from string import Template
from tempfile import NamedTemporaryFile
from urllib.parse import quote, urlsplit

from ledger_inventory import inventory_panel


ENTRY_STATES = {
    "open": "待处理",
    "implemented": "待验收",
    "accepted": "已验收",
    "keep": "保留",
    "blocked": "受阻",
}
STORY_STATES = {
    "open": "待验证",
    "passed": "通过",
    "failed": "未通过",
    "blocked": "受阻",
}
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "dashboard.html"


def html(value):
    return escape(value if isinstance(value, str) else "", quote=True)


def rows(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def tag(state, labels):
    valid = isinstance(state, str) and state in labels
    return f'<span class="tag {state if valid else "invalid"}">{labels[state] if valid else "待补录"}</span>'


def pair(label, value, is_html=False):
    value = value if is_html else html(value)
    return f"<dt>{html(label)}</dt><dd>{value}</dd>" if value else ""


def steps_list(items):
    if not isinstance(items, list):
        return ""
    steps = "".join(f"<li>{html(item)}</li>" for item in items if isinstance(item, str))
    return f"<ol>{steps}</ol>" if steps else ""


def revision(value):
    return str(value) if type(value) is int and value > 0 else ""


def asset(path, media, label):
    if not isinstance(path, str):
        return ""
    if path not in media:
        return f'<p class="missing">证据不可用 · {html(path)}</p>'
    href = html(quote(path))
    full = "打开原图" if media[path] == "image" else "打开录像"
    link = f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
    if media[path] == "image":
        preview = f'{link}<img loading="lazy" src="{href}" alt="{html(label)}"></a>'
    else:
        preview = f'<video controls preload="metadata" src="{href}" aria-label="{html(label)}"></video>'
    return f'<figure>{preview}<figcaption>{link}{full}</a></figcaption></figure>'


def assets(paths, media, label):
    return "".join(asset(path, media, label) for path in paths) if isinstance(paths, list) else ""


def evidence_panel(row, media, historical=False, note=None):
    columns = []
    alignment = row.get("alignment") if isinstance(row.get("alignment"), dict) else {}
    reference = row.get("reference")
    reference = note or reference
    reference_media = assets(reference.get("media"), media, "设计参考") if isinstance(reference, dict) else ""
    if reference_media:
        columns.append(f'<div class="evidence reference"><h4>参考画面</h4>{reference_media}</div>')
    for field, video, label in (
        ("before", "videoBefore", "变更前"),
        ("after", "video", "变更后"),
    ):
        if row.get("status") == "keep" and field == "after":
            label = "当前界面"
        image = asset(row.get(field), media, f"{label}截图")
        movie = asset(row.get(video), media, f"{label}录像")
        observation = html(alignment.get(field))
        exception = html(row.get("videoBeforeException")) if field == "before" else ""
        if not any((image, movie, observation, exception)):
            continue
        check_label = "初次对齐" if field == "before" else "二次对齐"
        check = (
            f'<p class="observation"><strong>{check_label}</strong> {observation}</p>'
            if observation else ""
        )
        note = f'<p class="missing">变更前录像缺失 · {exception}</p>' if exception else ""
        heading = f"历史版本 · {label}" if historical else label
        columns.append(f'<div class="evidence"><h4>{heading}</h4>{image}{movie}{note}{check}</div>')
    layout = "comparison with-reference" if len(columns) == 3 else "comparison"
    return f'<div class="{layout}">' + "".join(columns) + "</div>" if columns else ""


def reference_source(value):
    if not isinstance(value, str):
        return ""
    try:
        parts = urlsplit(value)
    except ValueError:
        return html(value)
    if parts.scheme in {"http", "https"} and parts.hostname:
        return f'<a href="{html(value)}" target="_blank" rel="noopener noreferrer">{html(value)}</a>'
    return html(value)


def review_details(review):
    if not isinstance(review, dict):
        return ""
    return (pair("验收人", review.get("by")) + pair("验收版本", revision(review.get("revision")))
            + pair("验收结论", review.get("verdict")))


def render_history(row, media):
    history = []
    for old in rows(row.get("history")):
        history.append(
            f'<li><h4>版本 {revision(old.get("revision"))}</h4>'
            f'<p>{html(old.get("verdict"))}</p><dl>{review_details(old.get("acceptance"))}</dl>'
            f'{evidence_panel(old, media, historical=True)}</li>'
        )
    return '<details class="history"><summary>历史版本</summary><ol>' + "".join(history) + "</ol></details>" if history else ""


def render_entry(row, case, media, fields, notes):
    entry_id = html(row.get("id"))
    status = html(row.get("status"))
    reference = row.get("reference") if isinstance(row.get("reference"), dict) else {}
    decision = row.get("takeNote")
    decision = decision if isinstance(decision, dict) else {}
    note = notes.get(str(decision.get("id")), {})
    details = (pair("参考原件", reference_source(note.get("source")), is_html=True)
               + pair("原件定位", note.get("locator"))
               + pair("参考原文", note.get("excerpt"))
               + pair("亲眼观察到的机制", note.get("observation"))
               + pair("如何用项目原语实现", decision.get("translation"))
               + pair("预期可见结果", decision.get("prediction"))
               + pair("保留依据", row.get("referenceExemption"))
               + pair("操作步骤", steps_list(row.get("steps")), is_html=True)
               + pair("结论", row.get("verdict"))
               + pair("阻塞原因", row.get("blocker"))
               + pair("设计参考", reference_source(reference.get("source")), is_html=True)
               + pair("选用理由", reference.get("reason"))
               + "".join(pair(label, row.get(field)) for field, label in fields.items())
               + review_details(row.get("acceptance")))
    details_panel = (
        f'<details class="entry-details" open><summary>操作与验收记录</summary><dl>{details}</dl></details>'
        if details else ""
    )
    return (
        f'<article class="entry" id="entry-{entry_id}" data-status="{status}" data-case="{html(row.get("case"))}">'
        f'<div class="entry-heading"><div><p class="eyebrow">{case_label(case)}</p>'
        f'<h3><a href="#entry-{entry_id}">{html(row.get("title"))}</a></h3>'
        f'<p class="entry-id">{entry_id} · 版本 {revision(row.get("revision"))}</p></div>'
        f'{tag(row.get("status"), ENTRY_STATES)}</div>'
        f'{evidence_panel(row, media, note=note)}{details_panel}'
        f'{render_history(row, media)}</article>'
    )


def case_label(case):
    return " · ".join(filter(None, (html(case.get("surface")), html(case.get("state")))))


def render_case(case, related, fields):
    case_id = html(case.get("id"))
    title = case_label(case)
    linked = "".join(
        f'<li><a href="#entry-{html(row.get("id"))}">{html(row.get("title"))}</a>'
        f' {tag(row.get("status"), ENTRY_STATES)}</li>'
        for row in related
    )
    details = "".join(pair(label, case.get(field)) for field, label in fields.items())
    return (
        f'<li id="case-{case_id}"><strong>{title}</strong>'
        f'<span class="entry-id">{case_id}</span>'
        f'{f"<dl>{details}</dl>" if details else ""}'
        f'{f"<ul>{linked}</ul>" if linked else "<p>暂无记录</p>"}</li>'
    )


def render_story(story, media, by_id):
    number = html(story.get("id"))
    related = story.get("entries")
    if isinstance(related, list):
        linked = "".join(
            f'<li><a href="#entry-{html(entry)}">{html(by_id.get(entry, {}).get("title") or entry)}</a></li>'
            for entry in related if isinstance(entry, str)
        )
    else:
        linked = ""
    shots = assets(story.get("evidence"), media, "终验记录")
    details = (pair("操作步骤", steps_list(story.get("steps")), is_html=True)
               + pair("用户旅程", story.get("journey")) + pair("构建版本", story.get("build"))
               + pair("期望", story.get("expected")) + pair("实测", story.get("observed"))
               + pair("关联条目", f"<ul>{linked}</ul>" if linked else "", is_html=True))
    return (
        f'<article class="entry" id="story-{number}"><div class="entry-heading">'
        f'<h3><a href="#story-{number}">{html(story.get("title"))}</a></h3>'
        f'{tag(story.get("result"), STORY_STATES)}</div><dl>{details}</dl>'
        f'<div class="comparison">{shots}</div></article>'
    )


def metrics(entries, stories):
    counts = Counter(row["status"] for row in entries if isinstance(row.get("status"), str))
    return "".join(
        f"<div><dt>{label}</dt><dd>{count}</dd></div>"
        for label, count in (
            ("已复核 / 全部条目", f"{counts['accepted'] + counts['keep']} / {len(entries)}"),
            ("已验收变更", counts["accepted"]),
            ("保留", counts["keep"]),
            ("待处理", counts["open"]),
            ("已实现待验收", counts["implemented"]),
            ("阻塞", counts["blocked"]),
            ("通过的用户故事", sum(story.get("result") == "passed" for story in stories)),
        )
    )


def render_diagnostics(entries, errors, finish_issues):
    blocked = [
        f'<li><a href="#entry-{html(row.get("id"))}">{html(row.get("title"))}</a>'
        f' · {html(row.get("blocker"))}</li>'
        for row in entries if row.get("status") == "blocked"
    ]
    issues = "".join(f"<li>{html(issue)}</li>" for issue in (*errors, *finish_issues))
    notes = '<div class="warning"><h2>当前阻塞</h2><ul>' + "".join(blocked) + "</ul></div>" if blocked else ""
    if issues:
        notes += f'<details class="warning" open><summary>终验待办</summary><ul>{issues}</ul></details>'
    return notes


def render_product(data, media):
    if data.get("scope") != "product":
        return ""
    plan = data.get("productPlan")
    plan = plan if isinstance(plan, dict) else {}
    components = "".join(
        '<article class="entry"><h3>' + html(row.get("id")) + '</h3><dl>'
        + pair("上级组件", row.get("parent")) + pair("产品范围", row.get("scope"))
        + pair("视觉方向", row.get("visualMandate"))
        + pair("真实宿主", ", ".join(x for x in row.get("hosts", []) if isinstance(x, str))
               if isinstance(row.get("hosts"), list) else "") + '</dl></article>'
        for row in rows(plan.get("components")))
    journeys = []
    for row in rows(plan.get("journeys")):
        frequency = row.get("frequency")
        frequency = frequency if isinstance(frequency, dict) else {}
        journeys.append('<article class="entry"><h3>' + html(row.get("id")) + '</h3><dl>'
                        + pair("任务分层", row.get("tier"))
                        + pair("频率依据类型", frequency.get("basis"))
                        + pair("来源或假设", frequency.get("detail"))
                        + pair("首次有用结果", row.get("firstUsefulOutcome"))
                        + pair("终验故事", row.get("story")) + '</dl></article>')
    reviews = []
    for row in rows(data.get("productReviews")):
        dimensions = []
        for field, label in (("usability", "任务可用性与信息层级"), ("visual", "视觉方向")):
            verdict = row.get(field)
            verdict = verdict if isinstance(verdict, dict) else {}
            dimensions.append('<div class="evidence"><h4>' + label + '</h4>'
                              + tag(verdict.get("result"), STORY_STATES)
                              + '<dl>' + pair("判断", verdict.get("verdict"))
                              + pair("宿主", verdict.get("host")) + pair("构建", verdict.get("build"))
                              + pair("进入方式", verdict.get("sourceEntry")) + '</dl>'
                              + assets(verdict.get("evidence"), media, label) + '</div>')
        reviews.append('<article class="entry"><h3>' + html(row.get("component")) + ' · '
                       + html(row.get("host")) + '</h3><div class="comparison">'
                       + ''.join(dimensions) + '</div></article>')
    return ('<section id="product"><h2>产品级质量门槛</h2><p>结构检查不评判审美；完成数量和测试通过不能代替以下两维实机复核。</p><dl class="hero-details">'
            + pair("主产品", plan.get("primaryProduct"))
            + pair("单旅程说明", plan.get("singleJourneyReason")) + '</dl><div class="stack">'
            + components + ''.join(journeys) + ''.join(reviews)
            + '</div></section>')


def render_controls(data, media):
    sections = []
    for surface in rows(data.get("controlSurfaces")):
        groups = []
        for group in rows(surface.get("groups")):
            states = group.get("states")
            if not isinstance(states, dict):
                continue
            captures = []
            for name, record in states.items():
                if isinstance(record, dict):
                    captures.append('<div><strong>' + html(name) + '</strong><p>' +
                                    html(record.get("observed")) + '</p>' +
                                    asset(record.get("image"), media, name) + '</div>')
            groups.append('<details><summary>' + html(group.get("primitive")) +
                          '</summary><div class="comparison">' + ''.join(captures) + '</div></details>')
        sections.append('<article class="entry"><h3>' + html(surface.get("host")) +
                        '</h3><p>' + html(surface.get("entry")) + '</p>' +
                        html(surface.get("emptyReason")) + ''.join(groups) + '</article>')
    return ('<section><h2>输入控件状态</h2>' + ''.join(sections) + '</section>') if sections else ''


def render_continuity(data, media):
    groups = []
    for plan in rows(data.get("continuityPlan")):
        states = plan.get("states")
        if not isinstance(states, dict) or len(states) < 2:
            continue
        review = plan.get("review")
        review = review if isinstance(review, dict) else {}
        frames = review.get("frames")
        frames = frames if isinstance(frames, dict) else {}
        captures = []
        for key, step in states.items():
            frame = frames.get(key)
            frame = frame if isinstance(frame, dict) else {}
            captures.append(f'<div><strong>{html(key)}</strong><p>{html(step)}</p>'
                            + asset(frame.get("image"), media, key) + '</div>')
        motion = review.get("motion")
        motion = motion if isinstance(motion, dict) else {}
        phases = motion.get("phases")
        observations = [
            f'{key} · {phase.get("at")}s · {phase.get("direction")} · {phase.get("observed")}'
            for key, phase in phases.items() if isinstance(phase, dict)
        ] if isinstance(phases, dict) else []
        groups.append(f'<article class="entry"><h3>{html(plan.get("id"))} · {html(plan.get("host"))}</h3><dl>'
                      + pair("允许变化", plan.get("variation")) + pair("实测", review.get("observed"))
                      + '</dl><div class="comparison">' + ''.join(captures) + '</div>'
                      + asset(motion.get("video"), media, "切换实拍") + steps_list(observations) + '</article>')
    return '<section><h2>同组状态对照</h2>' + ''.join(groups) + '</section>' if groups else ''


def render_reference_studies(data, notes, media):
    studies = []
    for study in rows(data.get("referenceStudies")):
        review = study.get("review")
        review = review if isinstance(review, dict) else {}
        answers = review.get("answers")
        answers = answers if isinstance(answers, dict) else {}
        questions = []
        for q in rows(study.get("questions")):
            answer = answers.get(str(q.get("id")))
            answer = answer if isinstance(answer, dict) else {}
            reference = notes.get(str(q.get("note")), {})
            location = reference_source(reference.get("source")) + " · " + html(q.get("region"))
            before, after = q.get("actions"), answer.get("actions")
            actions = f"改前 {before} 次" if type(before) is int else ""
            if type(after) is int:
                actions += f" · 改后 {after} 次"
            questions.append('<h4>' + html(q.get("question")) + '</h4><dl>'
                             + pair("原页", q.get("before")) + pair("原件区域", location, is_html=True)
                             + pair("预期", q.get("prediction")) + pair("成品答案", answer.get("answer"))
                             + pair("实拍位置", answer.get("locator")) + pair("看到答案前的操作", actions) + '</dl>')
        candidates = []
        for c in rows(study.get("candidates")):
            note = notes.get(str(c.get("note")), {})
            candidates.append('<li>' + reference_source(c.get("source")) + ' · ' + html(c.get("use"))
                              + '<p>' + html(c.get("why")) + '</p>' + html(note.get("locator"))
                              + '<p>' + html(note.get("observation")) + '</p>'
                              + assets(note.get("media"), media, "参考实拍") + '</li>')
        studies.append('<article class="entry"><h3>' + html(study.get("surface")) + ' · '
                       + html(study.get("host")) + '</h3><p>' + html(study.get("translation")) + '</p>'
                       + ''.join(questions) + '<div class="comparison">'
                       + asset(study.get("before"), media, "整页改前") + asset(review.get("image"), media, "整页改后")
                       + '</div><details><summary>参考原件与取舍</summary><ul>' + ''.join(candidates)
                       + '</ul></details></article>')
    return '<section><h2>页面参考与实测答案</h2>' + ''.join(studies) + '</section>' if studies else ''


def write_dashboard(root, data, media, errors, finish_issues, fields):
    entries, cases, stories = (rows(data.get(key)) for key in ("entries", "index", "stories"))
    notes = {n["id"]: n for n in rows(data.get("takeNotes")) if isinstance(n.get("id"), str)}
    by_case = {case["id"]: case for case in cases if isinstance(case.get("id"), str)}
    by_id = {row["id"]: row for row in entries if isinstance(row.get("id"), str)}
    case_entries = defaultdict(list)
    for row in entries:
        if isinstance(row.get("case"), str):
            case_entries[row["case"]].append(row)
    status_options = "".join(f'<option value="{key}">{value}</option>' for key, value in ENTRY_STATES.items())
    case_options = "".join(f'<option value="{html(key)}">{case_label(case)}</option>' for key, case in by_case.items())
    metadata = pair("用户旅程", data.get("journey")) + pair("构建版本", data.get("build"))
    if data.get("intakeConfirmed") is True:
        scope = "整个系统" if data.get("scope") == "product" else "局部"
        mode = "彻底重做" if data.get("mode") == "redesign" else "Refine"
        metadata = (pair("范围", f"{scope} · {data.get('target', '')}") + pair("改动深度", mode)
                    + pair("风格参考", data.get("styleReference")) + metadata)
    view = Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        title=html(data.get("title")) or "界面走查",
        metadata=f'<dl class="hero-details">{metadata}</dl>' if metadata else "",
        product=(inventory_panel(data, root=root) + render_product(data, media)
                 + render_reference_studies(data, notes, media) + render_controls(data, media)
                 + render_continuity(data, media)),
        state="终验通过" if not (errors or finish_issues) else "走查进行中",
        metrics=metrics(entries, stories),
        status_options=status_options,
        case_options=case_options,
        diagnostics=render_diagnostics(entries, errors, finish_issues),
        cases="".join(render_case(case, case_entries[key], fields) for key, case in by_case.items())
        or "<li>暂无清单项</li>",
        entries="".join(render_entry(row, by_case.get(str(row.get("case")), {}), media, fields, notes) for row in entries),
        stories="".join(render_story(story, media, by_id) for story in stories) or "<p>暂无终验记录</p>",
    )
    path = root / "index.html"
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=root, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(view)
            stream.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
    return path
