"""Render the offline walkthrough page: one row per gap, in the order the loop runs."""

import os
from collections import Counter, defaultdict
from html import escape
from pathlib import Path
from string import Template
from struct import error as UnreadableHeader
from tempfile import NamedTemporaryFile
from urllib.parse import quote, urlsplit

from ledger_walk import walk_only
from walk_view import walk_report, walk_script, walk_style
from ledger_inventory import inventory_panel
from ledger_media import evidence_path, image_size
from ledger_loop import BLOCKED, DONE, STAGES, entry_stage, stage_index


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
POLICY_MODES = {"supplied": "用户指定", "fallback": "用户没指定，本轮选定", "undecided": "还没定"}
TEMPLATE = Path(__file__).resolve().parent.parent / "assets" / "dashboard.html"


def html(value):
    return escape(value if isinstance(value, str) else "", quote=True)


def rows(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def record(value):
    return value if isinstance(value, dict) else {}


def tag(state, labels):
    valid = isinstance(state, str) and state in labels
    return f'<span class="tag {state if valid else "invalid"}">{labels[state] if valid else "待补录"}</span>'


def pair(label, value, is_html=False):
    value = value if is_html else html(value)
    return f"<dt>{html(label)}</dt><dd>{value}</dd>" if value else ""


def group(title, body):
    return f"<h4>{title}</h4><dl>{body}</dl>" if body else ""


def steps_list(items):
    if not isinstance(items, list):
        return ""
    steps = "".join(f"<li>{html(item)}</li>" for item in items if isinstance(item, str))
    return f"<ol>{steps}</ol>" if steps else ""


def revision(value):
    return str(value) if type(value) is int and value > 0 else ""


class Media(dict):
    """Media kinds by path, plus each image's pixel size.

    The page loads captures as they scroll into view. Knowing their proportions beforehand lets it hold their
    place, so a link to a row still lands on that row once the captures above it arrive.
    """

    def __init__(self, kinds, root):
        super().__init__(kinds)
        self.sizes = {}
        for path, kind in kinds.items():
            if kind == "image":
                try:
                    self.sizes[path] = image_size(evidence_path(root, path))
                except (OSError, ValueError, UnreadableHeader):
                    pass


def asset(path, media, label):
    if not isinstance(path, str):
        return ""
    if path not in media:
        return f'<p class="missing">证据不可用 · {html(path)}</p>'
    href = html(quote(path))
    full = "放大查看" if media[path] == "image" else "查看录像"
    link = f'<a href="{href}" data-media="{media[path]}">'
    if media[path] == "image":
        size = getattr(media, "sizes", {}).get(path)
        box = f' width="{size[0]}" height="{size[1]}"' if size else ""
        preview = f'{link}<img loading="lazy" src="{href}"{box} alt="{html(label)}"></a>'
    else:
        preview = f'<video controls preload="metadata" src="{href}" aria-label="{html(label)}"></video>'
    return f'<figure>{preview}<figcaption>{link}{full}</a></figcaption></figure>'


def assets(paths, media, label):
    return "".join(asset(path, media, label) for path in paths) if isinstance(paths, list) else ""


def measured_gap(path, gaps):
    """Summarize one saved gap.py comparison under the capture it was measured on."""
    report = gaps.get(path) if isinstance(path, str) else None
    if report is None:
        return ""
    found = rows(report.get("differences"))
    listed = "".join(
        f'<li>{html(str(gap.get("part")))} · {html(str(gap.get("property")))} · '
        f'对象 {html(str(gap.get("reference")))} · 现状 {html(str(gap.get("host")))}</li>' for gap in found)
    if not listed:
        return '<p class="measured">探针在比较的部件上没有量出差异。</p>'
    return f'<details class="measured"><summary>探针量出 {len(found)} 处差异</summary><ul>{listed}</ul></details>'


def evidence_panel(row, media, historical=False, note=None, gaps=None):
    columns = []
    alignment = record(row.get("alignment"))
    measured = record(row.get("measured"))
    reference = note or row.get("reference")
    reference_media = assets(reference.get("media"), media, "对齐对象") if isinstance(reference, dict) else ""
    if reference_media:
        columns.append(f'<div class="evidence reference"><h4>对齐对象</h4>{reference_media}</div>')
    for field, video, label, check_label in (
        ("before", "videoBefore", "改前", "差距"),
        ("after", "video", "改后", "再量"),
    ):
        if row.get("status") == "keep" and field == "after":
            label = "当前界面"
        image = asset(row.get(field), media, f"{label}截图")
        movie = asset(row.get(video), media, f"{label}录像")
        observation = html(alignment.get(field))
        exception = html(row.get("videoBeforeException")) if field == "before" else ""
        probe = measured_gap(measured.get(field), gaps or {})
        if not any((image, movie, observation, exception, probe)):
            continue
        check = (
            f'<p class="observation"><strong>{check_label}</strong> {observation}</p>'
            if observation else ""
        )
        missing = f'<p class="missing">改前录像缺失 · {exception}</p>' if exception else ""
        heading = f"历史版本 · {label}" if historical else label
        columns.append(f'<div class="evidence" data-side="{field}"><h4>{heading}</h4>{image}{movie}{missing}{check}{probe}</div>')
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


def align_target(data):
    """Say what this run aligns to and who chose it, before any row is read."""
    policy = data.get("referencePolicy")
    if not isinstance(policy, dict):
        return ""
    mode = policy.get("mode")
    sources = policy.get("sources")
    listed = "".join(f"<li>{reference_source(value)}</li>" for value in sources.values()
                     if isinstance(value, str)) if isinstance(sources, dict) else ""
    label = POLICY_MODES.get(mode, "还没定") if isinstance(mode, str) else "还没定"
    return html(label) + (f"<ul>{listed}</ul>" if listed else "")


def loop_strip(stage):
    passed = stage_index(stage)
    if passed is None:
        return ""
    steps = "".join(
        f'<li class="{"done" if index < passed else "now" if index == passed else "todo"}">{name}</li>'
        for index, name in enumerate(STAGES))
    label = "已走完" if stage == DONE else f"停在{stage}"
    return f'<ol class="loop" aria-label="对齐进度：{label}">{steps}</ol>'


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


def entry_note(row, notes):
    decision = record(row.get("takeNote"))
    key = decision.get("id")
    return decision, record(notes.get(key)) if isinstance(key, str) else {}


def render_entry(row, case, media, fields, notes, root=None, gaps=None):
    entry_id = html(row.get("id"))
    status = html(row.get("status"))
    reference = record(row.get("reference"))
    decision, note = entry_note(row, notes)
    kept = row.get("status") == "keep"
    target = (pair("参考原件", reference_source(note.get("source")), is_html=True)
              + pair("原件定位", note.get("locator"))
              + pair("参考原文", note.get("excerpt"))
              + pair("亲眼观察到的机制", note.get("observation"))
              + pair("设计参考", reference_source(reference.get("source")), is_html=True)
              + pair("选用理由", reference.get("reason")))
    change = (pair("为什么保留" if kept else "如何用项目原语实现", decision.get("translation"))
              + pair("保留依据", row.get("referenceExemption"))
              + pair("预测改完会看到什么", decision.get("prediction")))
    result = (pair("操作步骤", steps_list(row.get("steps")), is_html=True)
              + pair("结论", row.get("verdict"))
              + pair("阻塞原因", row.get("blocker"))
              + review_details(row.get("acceptance")))
    extra = "".join(pair(label, row.get(field)) for field, label in fields.items())
    details = (group("定 · 对着什么", target) + group("改 · 决定与预测", change)
               + group("评 · 实测与结论", result) + group("其他记录", extra))
    details_panel = (
        f'<details class="entry-details" open><summary>这一行怎么走完的</summary>{details}</details>'
        if details else ""
    )
    stage, _, _ = entry_stage(row, notes, root)
    return (
        f'<article class="entry" id="entry-{entry_id}" data-status="{status}" data-case="{html(row.get("case"))}">'
        f'<div class="entry-heading"><div><p class="eyebrow">{case_label(case)}</p>'
        f'<h3><a href="#entry-{entry_id}">{html(row.get("title"))}</a></h3>'
        f'<p class="entry-id">{entry_id} · 版本 {revision(row.get("revision"))}</p></div>'
        f'<div class="entry-state">{loop_strip(stage)}{tag(row.get("status"), ENTRY_STATES)}</div></div>'
        f'{evidence_panel(row, media, note=note, gaps=gaps)}{details_panel}'
        f'{render_history(row, media)}</article>'
    )


def probe_count(path, gaps):
    report = gaps.get(path) if isinstance(path, str) else None
    return f'<p>探针 {len(rows(report.get("differences")))} 处差异</p>' if report else ""


def render_overview(entries, by_case, notes, root=None, gaps=None):
    """One line per row, so a reviewer can scan the whole run before opening any capture."""
    gaps = gaps or {}
    lines = []
    for row in entries:
        decision, note = entry_note(row, notes)
        alignment = record(row.get("alignment"))
        kept = row.get("status") == "keep"
        stage, waiting, _ = entry_stage(row, notes, root)
        target = " · ".join(filter(None, (html(note.get("source")), html(note.get("locator")))))
        target = target or html(record(row.get("reference")).get("source"))
        kept_because = html(decision.get("translation")) or html(row.get("referenceExemption"))
        where = "" if stage == DONE else waiting if stage == BLOCKED else f"停在「{stage}」：{waiting}"
        entry_id = html(row.get("id"))
        measured = record(row.get("measured"))
        cells = (target,
                 html(alignment.get("before")) + probe_count(measured.get("before"), gaps),
                 "不改 · " + kept_because if kept and kept_because else html(decision.get("prediction")),
                 (html(row.get("verdict")) if kept else html(alignment.get("after")))
                 + probe_count(measured.get("after"), gaps))
        lines.append(
            f'<tr><th scope="row"><a href="#entry-{entry_id}">{html(row.get("title"))}</a>'
            f'<span class="entry-id">{case_label(by_case.get(str(row.get("case")), {}))}</span></th>'
            + "".join(f"<td>{cell}</td>" if cell else '<td class="none">—</td>' for cell in cells)
            + f'<td>{tag(row.get("status"), ENTRY_STATES)}{f"<p>{html(where)}</p>" if where else ""}</td></tr>')
    table = ('<div class="table-wrap"><table><thead><tr><th scope="col">条目</th><th scope="col">对着什么</th>'
             '<th scope="col">改前差在哪</th><th scope="col">预测改完会看到什么</th><th scope="col">改后实测</th>'
             '<th scope="col">进度</th></tr></thead><tbody>' + "".join(lines) + '</tbody></table></div>')
    return ('<section id="overview" aria-labelledby="overview-title"><h2 id="overview-title">总览</h2>'
            '<p class="lede">一行是一条差距走过的一圈：对着什么，差在哪，预测什么，实测如何。点条目名看实拍。</p>'
            + (table if lines else "<p>暂无条目。</p>") + '</section>')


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
        for group_row in rows(surface.get("groups")):
            states = group_row.get("states")
            if not isinstance(states, dict):
                continue
            captures = []
            for name, state in states.items():
                if isinstance(state, dict):
                    captures.append('<div><strong>' + html(name) + '</strong><p>' +
                                    html(state.get("observed")) + '</p>' +
                                    asset(state.get("image"), media, name) + '</div>')
            groups.append('<details><summary>' + html(group_row.get("primitive")) +
                          '</summary><div class="comparison">' + ''.join(captures) + '</div></details>')
        sections.append('<article class="entry"><h3>' + html(surface.get("host")) +
                        '</h3><p>' + html(surface.get("entry")) + '</p>' +
                        html(surface.get("emptyReason")) + ''.join(groups) + '</article>')
    return ('<section id="controls"><h2>输入控件状态</h2><p class="lede">控件点进去以后还是不是同一个产品：每组的静止、聚焦和实际作用状态。</p>'
            + ''.join(sections) + '</section>') if sections else ''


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
    return ('<section id="continuity"><h2>同组状态对照</h2><p class="lede">同组画面共用的基准有没有漂移，切换时内容往哪边走。</p>'
            + ''.join(groups) + '</section>') if groups else ''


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
    return ('<section id="page-study"><h2>页面参考与实测答案</h2><p class="lede">整页改动的底线：原页面一眼能答的问题，'
            '改后要在同一视口找回，操作次数不能变多。</p>' + ''.join(studies) + '</section>') if studies else ''


def write_dashboard(root, data, media, errors, finish_issues, fields, gaps=None):
    media = Media(media, root)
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
    metadata = (pair("对齐对象", align_target(data), is_html=True)
                + pair("用户旅程", data.get("journey")) + pair("构建版本", data.get("build")))
    if data.get("intakeConfirmed") is True:
        scope = "整个系统" if data.get("scope") == "product" else "局部"
        mode = "彻底重做" if data.get("mode") == "redesign" else "Refine"
        metadata = (pair("范围", f"{scope} · {data.get('target', '')}") + pair("改动深度", mode)
                    + pair("风格参考", data.get("styleReference")) + metadata)
    walks = walk_report(data, media, by_id)
    template = TEMPLATE.read_text(encoding="utf-8")
    standalone = walk_only(data)
    if standalone:
        # Keep the same shell and reader without the edit-only filters and sections.
        template = template.split("$overview")[0] + "</main>\n<script>$review_script</script>\n$walk_script</body></html>"
    product = render_product(data, media) + render_reference_studies(data, notes, media)
    support = render_controls(data, media) + render_continuity(data, media)
    coverage = inventory_panel(data, root=root)
    sections = [("walks", "用户旅程", len(rows(data.get("walks"))))] if walks else []
    if not standalone:
        sections.append(("overview", "总览", None))
        optional = (("product", "产品质量"), ("page-study", "页面参考"), ("controls", "输入控件"),
                    ("continuity", "同组状态"), ("coverage-sources", "覆盖来源"))
        sections.extend((key, name, None) for key, name in optional[:2] if f'id="{key}"' in product)
        sections.extend([("entries", "证据条目", len(entries)), ("stories", "最终用户故事", len(stories))])
        sections.extend((key, name, None) for key, name in optional[2:] if f'id="{key}"' in support + coverage)
        sections.append(("inventory", "走查清单", len(cases)))
    navigation = "".join(f'<a href="#{key}">{name}' + (f'<span>{n}</span>' if n is not None else "") + "</a>"
                         for key, name, n in sections)
    ready = not (errors or finish_issues)
    summary = f'<dl class="metrics" aria-label="走查进度">{metrics(entries, stories)}</dl>'
    view = Template(template).substitute(
        walks=walks, navigation=navigation, progress="" if standalone else summary,
        review_style=TEMPLATE.with_name("review.css").read_text(encoding="utf-8"),
        inspector_style=TEMPLATE.with_name("inspector.css").read_text(encoding="utf-8") if walks else "",
        review_script=TEMPLATE.with_name("review.js").read_text(encoding="utf-8"),
        walk_style=walk_style(),
        walk_script=walk_script(),
        title=html(data.get("title")) or "界面走查",
        metadata=f'<dl class="hero-details">{metadata}</dl>' if metadata and not standalone else "",
        overview=render_overview(entries, by_case, notes, root, gaps),
        product=product, support=support, coverage=coverage,
        state="Walk · 只读走查" if standalone else ("终验通过" if ready else "走查进行中"),
        tone="readonly" if standalone else ("passed" if ready else "pending"),
        status_options=status_options,
        case_options=case_options,
        diagnostics=render_diagnostics(entries, errors, finish_issues),
        cases="".join(render_case(case, case_entries[key], fields) for key, case in by_case.items())
        or "<li>暂无清单项</li>",
        entries="".join(render_entry(row, by_case.get(str(row.get("case")), {}), media, fields, notes, root, gaps)
                        for row in entries),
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
