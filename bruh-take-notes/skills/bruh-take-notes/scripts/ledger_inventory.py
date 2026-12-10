"""Trace product coverage to enumerated sources and report the next batch."""

import json
import re
from collections import Counter, defaultdict
from html import escape
from pathlib import Path

from ledger_loop import BLOCKED, DONE, entry_stage


KINDS = {"stories": "用户故事", "specs": "产品规范", "tests": "测试", "api": "API 与事件",
         "ui": "界面入口", "other": "其他"}
REQUIRED_KINDS = (("stories", "specs"), ("tests",), ("api",), ("ui",))
SOURCE_STATES = {"pending": "待枚举", "in-progress": "枚举中", "blocked": "受阻",
                 "complete": "已枚举", "inapplicable": "不适用"}
PHASES = ("定", "登记来源", "枚举", "映射", "规划", "检查", "实作", "复核", "故事", "受阻")
ORIGIN_PREVIEW = 3
ISSUE_PREVIEW = 12


def text(value):
    return isinstance(value, str) and bool(value.strip())


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", value) is not None


def rows(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def by_id(value):
    return {row["id"]: row for row in rows(value) if identifier(row.get("id"))}


class Work:
    def __init__(self, limit, planning=False):
        self.limit = limit
        self.planning = planning
        self.counts = Counter()
        self.items = defaultdict(list)

    def add(self, phase, message, *, planning=False):
        if self.planning and not planning:
            return
        self.counts[phase] += 1
        if len(self.items[phase]) < self.limit:
            self.items[phase].append(message)

    def batch(self, *, show_counts=False):
        lines = [f"{phase} · {message}" for phase in PHASES for message in self.items[phase]][:self.limit]
        total = sum(self.counts.values())
        if lines and (show_counts or total > len(lines)):
            phases = "、".join(f"{phase} {self.counts[phase]}" for phase in PHASES if self.counts[phase])
            more = " 用 next 分批查看。" if total > len(lines) and not show_counts else ""
            lines[0] += f"（共 {total} 项，本批 {len(lines)} 项。{phases}。{more}）"
        return lines


class Inventory:
    def __init__(self, data, root, work, *, origin_case=None, origin_limit=ORIGIN_PREVIEW):
        self.root = Path(root).resolve() if root is not None else None
        self.work = work
        self.local = data.get("intakeConfirmed") is True and data.get("scope") == "interaction"
        self.sources = []
        self.cases = by_id(data.get("index"))
        self.origin_case = origin_case
        self.origin_limit = origin_limit
        self.origin_counts = Counter()
        self.origins = defaultdict(list)
        self.used_shards = set()
        self.read_sources(data.get("coverageSources"))

    def read_sources(self, sources):
        kinds, ids = set(), set()
        if not isinstance(sources, list):
            self.work.add("登记来源", "coverageSources 需要来源数组。", planning=True)
            sources = []
        for number, source in enumerate(sources, 1):
            position = f"coverageSources[{number}]"
            if not isinstance(source, dict):
                self.work.add("登记来源", f"{position} 需要来源对象。", planning=True)
                continue
            prior_issues = sum(self.work.counts.values())
            key = source.get("id")
            valid_id = identifier(key) and key not in ids
            if not valid_id:
                self.work.add("登记来源", f"{position} 需要唯一的稳定 ID（{key!r}）。", planning=True)
            if identifier(key):
                ids.add(key)
            kind = source.get("kind")
            if isinstance(kind, str) and kind in KINDS:
                kinds.add(kind)
            else:
                self.work.add("登记来源", f"{position}.kind 需要已定义的来源类型。", planning=True)
            label = key if valid_id else position
            counts = self.read_source(source, label, valid_id)
            counts["issues"] = sum(self.work.counts.values()) - prior_issues
            self.sources.append((label, source, counts))
        for group in (() if self.local else REQUIRED_KINDS):
            if not kinds.intersection(group):
                label = "或".join(KINDS[kind] for kind in group)
                self.work.add("登记来源", f"coverageSources 缺少{label}来源。", planning=True)
        if not self.origin_counts and self.work.planning:
            self.work.add("映射", "先为计划试做登记有来源依据的 index 项。", planning=True)
        for case in self.cases:
            if case not in self.origin_counts:
                self.work.add("映射", f"index/{case} 缺少反向来源。")

    def read_source(self, source, label, valid_id):
        missing = [key for key in ("scope", "version", "locator") if not text(source.get(key))]
        if missing:
            self.work.add("登记来源", f"{label} 缺少 {'、'.join(missing)}。", planning=True)
        counts = Counter()
        seen = set()
        for position, candidate in self.candidates(source, label):
            counts["discovered"] += 1
            outcome = self.read_candidate(candidate, seen, label, position, valid_id)
            counts[outcome] += 1
        state, found = source.get("status"), counts["discovered"]
        if not isinstance(state, str) or state not in SOURCE_STATES:
            self.work.add("登记来源", f"{label}.status 需要有效的枚举状态。", planning=True)
            return counts
        declared = source.get("discovered")
        if ("discovered" in source or state in ("complete", "inapplicable")) and (
                type(declared) is not int or declared != found):
            self.work.add("枚举", f"{label}.discovered 声明 {declared!r}，实际读取 {found} 条。", planning=True)
        if state == "pending":
            detail = "记录断点并更新状态" if found else "开始枚举"
            self.work.add("枚举", f"{label} 待{detail}。")
        elif state == "in-progress":
            cursor = source.get("cursor")
            detail = f"从 {cursor} 继续" if text(cursor) else "补上 cursor 后继续"
            self.work.add("枚举", f"{label} 已发现 {found} 条，{detail}。")
        elif state == "blocked":
            reason, cursor = source.get("reason"), source.get("cursor")
            detail = reason if text(reason) else "补上 reason 并记录解除阻塞的动作"
            checkpoint = f"，断点 {cursor}" if text(cursor) else "，补上 cursor" if found else ""
            self.work.add("受阻", f"来源 {label} 已发现 {found} 条{checkpoint}。{detail}")
        elif state == "inapplicable":
            if found or not text(source.get("reason")):
                self.work.add("枚举", f"{label} 只有在确认无候选项并填写 reason 后才可标为不适用。", planning=True)
        elif not found or not text(source.get("endEvidence")):
            self.work.add("枚举", f"{label} 需登记候选项并填写 endEvidence，说明如何确认枚举到末尾。", planning=True)
        return counts

    def candidates(self, source, label):
        candidates = source.get("candidates", [])
        if not isinstance(candidates, list):
            self.work.add("枚举", f"{label}.candidates 需要数组。", planning=True)
        else:
            for number, candidate in enumerate(candidates, 1):
                yield f"audit.json / {label}.candidates[{number}]", candidate
        shards = source.get("shards", [])
        if not isinstance(shards, list):
            self.work.add("枚举", f"{label}.shards 需要数组。", planning=True)
            return
        for shard in shards:
            yield from self.read_shard(shard, label)

    def read_shard(self, shard, label):
        path = shard.get("path") if isinstance(shard, dict) else None
        if not text(path):
            self.work.add("枚举", f"{label}.shards 需要含 path 和 count 的对象。", planning=True)
            return
        relative = Path(path)
        if relative.is_absolute() or ".." in relative.parts or relative.suffix != ".jsonl":
            self.work.add("枚举", f"{label} 的分片 {path} 需要台账目录内的 .jsonl 相对路径。", planning=True)
            return
        if self.root is None:
            self.work.add("枚举", f"{label} 的分片 {path} 需从台账目录读取。", planning=True)
            return
        count = 0
        try:
            file = (self.root / relative).resolve()
            file.relative_to(self.root)
            if not file.is_file():
                raise ValueError("需要可读取的普通文件")
            if file in self.used_shards:
                self.work.add("枚举", f"{label} 的分片 {path} 已登记。", planning=True)
                return
            self.used_shards.add(file)
            with file.open(encoding="utf-8") as stream:
                for number, line in enumerate(stream, 1):
                    if not line.strip():
                        continue
                    position = f"{path}:{number}"
                    count += 1
                    try:
                        candidate = json.loads(line)
                    except (ValueError, RecursionError):
                        self.work.add("枚举", f"{label} 的 {position} 需要一个 JSON 对象。", planning=True)
                    else:
                        yield position, candidate
        except (OSError, RuntimeError, ValueError) as error:
            self.work.add("枚举", f"{label} 无法读取分片 {path}（{error}）。", planning=True)
            return
        if type(shard.get("count")) is not int or shard["count"] != count:
            self.work.add("枚举", f"{label} 的分片 {path} 声明 {shard.get('count')!r}，实际 {count} 条。", planning=True)

    def read_candidate(self, candidate, seen, source, position, valid_source):
        candidate = candidate if isinstance(candidate, dict) else {}
        key, locator = candidate.get("id"), candidate.get("locator")
        reference = f"{source}/{key}（{position}）" if identifier(key) else f"{source}（{position}）"
        if not identifier(key) or key in seen:
            self.work.add("映射", f"{reference} 需要来源内唯一的稳定候选 ID。", planning=True)
            return "unresolved"
        seen.add(key)
        if not text(locator):
            self.work.add("映射", f"{reference} 缺少定位候选项的 locator。", planning=True)
            return "unresolved"
        cases, exemption = candidate.get("cases", []), candidate.get("exemption")
        if not isinstance(cases, list) or any(not identifier(case) or case not in self.cases for case in cases):
            self.work.add("映射", f"{reference} 的 cases 需要现有 index ID 数组。", planning=True)
        elif len(cases) != len(set(cases)) or cases and "exemption" in candidate:
            self.work.add("映射", f"{reference} 的 cases 须去重，且只能选择映射或豁免。", planning=True)
        elif "blocker" in candidate:
            blocker = candidate.get("blocker")
            detail = blocker if text(blocker) else "填写 blocker，解决后移除此字段。"
            self.work.add("受阻", f"候选项 {reference} · {detail}")
        elif cases and valid_source:
            for case in cases:
                self.origin_counts[case] += 1
                if self.origin_limit != 0 and (self.origin_case is None or self.origin_case == case):
                    origins = self.origins[case]
                    if self.origin_limit is None or len(origins) < self.origin_limit:
                        origins.append(f"{source}/{key} · {locator} · {position}")
            return "mapped"
        elif "exemption" in candidate:
            if (isinstance(exemption, dict) and exemption.get("kind") in ("outside-ui", "out-of-scope")
                    and text(exemption.get("reason"))):
                return "exempt"
            self.work.add("映射", f"{reference} 的 exemption 需要有效的 kind 和具体 reason。", planning=True)
        else:
            self.work.add("映射", f"{reference} 待关联 index 或填写明确豁免。")
        return "unresolved"


def inventory_issues(ledger, planning=False):
    work = Work(ISSUE_PREVIEW, planning)
    Inventory(ledger.data, ledger.root, work, origin_limit=0)
    return work.batch()


def add_product_work(data, work):
    plan = data.get("productPlan")
    if not isinstance(plan, dict):
        work.add("规划", "登记 productPlan 的主产品、组件、宿主和分层旅程。")
        return
    stories = by_id(data.get("stories"))
    for key, journey in by_id(plan.get("journeys")).items():
        story = journey.get("story")
        if journey.get("tier") == "primary" and (not identifier(story) or story not in stories):
            work.add("规划", f"主要旅程 {key} 待登记终验故事。")
    reviews = {(row.get("component"), row.get("host")): row for row in rows(data.get("productReviews"))
               if identifier(row.get("component")) and text(row.get("host"))}
    for key, component in by_id(plan.get("components")).items():
        hosts = component.get("hosts")
        if not isinstance(hosts, list):
            continue
        for host in dict.fromkeys(host for host in hosts if text(host)):
            review = reviews.get((key, host))
            if review is None:
                work.add("复核", f"组件 {key} · {host} 待复核任务/信息层级和视觉。")
                continue
            for dimension, name in (("usability", "任务/信息层级"), ("visual", "视觉")):
                verdict = review.get(dimension)
                result = verdict.get("result") if isinstance(verdict, dict) else None
                if result == "blocked":
                    work.add("受阻", f"组件 {key} · {host} 的{name}复核受阻。")
                elif result != "passed":
                    work.add("复核", f"组件 {key} · {host} 的{name}复核待通过。")


def next_work(data, limit, *, root=None, errors=()):
    if type(limit) is not int or limit < 1:
        raise ValueError("limit 需要正整数")
    work = Work(limit)
    policy = data.get("referencePolicy")
    if isinstance(policy, dict) and policy.get("mode") == "undecided":
        work.add("定", "对齐对象还没定。用户给了参考就登记它；没给，先在项目里找（project_standard.py）。")
    if data.get("scope") == "product" or "coverageSources" in data:
        Inventory(data, root, work, origin_limit=0)
        if not (data.get("intakeConfirmed") is True and data.get("scope") == "interaction"):
            add_product_work(data, work)
    for error in errors:
        work.add("检查", error)
    cases, entries, stories = (by_id(data.get(field)) for field in ("index", "entries", "stories"))
    recorded = {row["case"] for row in entries.values() if identifier(row.get("case"))}
    for case in cases:
        if case not in recorded:
            work.add("检查", f"清单项 {case} 待走查并登记条目。")
    if not cases:
        work.add("检查", "登记要走查的 index 项。")
    notes = by_id(data.get("takeNotes"))
    for key, row in entries.items():
        stage, _, step = entry_stage(row, notes, root)
        if stage == BLOCKED:
            work.add("受阻", f"条目 {key} · {step}")
        elif stage != DONE:
            work.add("复核" if stage == "评" else "实作", f"条目 {key} · 停在「{stage}」：{step}。")
    for key, story in stories.items():
        if story.get("result") == "blocked":
            work.add("受阻", f"用户故事 {key} 受阻。")
        elif story.get("result") != "passed":
            work.add("故事", f"用户故事 {key} 待在实际宿主执行并验收。")
    if not stories:
        work.add("故事", "登记并实走终验用户故事。")
    return work.batch(show_counts=True) or ["队列暂无待办。运行 finish 检查终验门槛。"]


def coverage_for_case(data, case_id, *, root=None, limit=None):
    if limit is not None and (type(limit) is not int or limit < 1):
        raise ValueError("limit 需要正整数")
    work = Work(0)
    inventory = Inventory(data, root, work, origin_case=case_id, origin_limit=limit)
    if case_id not in inventory.cases:
        return [f"index/{case_id} 未登记。"]
    origins = inventory.origins[case_id] or [f"index/{case_id} 暂无已登记来源。"]
    count = inventory.origin_counts[case_id]
    if count > len(origins):
        origins[0] += f"（共 {count} 条来源，显示 {len(origins)} 条。）"
    if sum(work.counts.values()):
        origins[0] += " 仍有覆盖待办，可用 next 查看。"
    return origins


def html(value):
    return escape(value if isinstance(value, str) else "", quote=True)


def inventory_panel(data, *, root=None):
    if data.get("scope") != "product" and "coverageSources" not in data:
        return ""
    work = Work(0)
    inventory = Inventory(data, root, work)
    sources = []
    for label, source, counts in inventory.sources:
        kind, state = source.get("kind"), source.get("status")
        kind = KINDS.get(kind, "待填类型") if isinstance(kind, str) else "待填类型"
        state = SOURCE_STATES.get(state, "待填状态") if isinstance(state, str) else "待填状态"
        metadata = (("范围", source.get("scope")), ("版本", source.get("version")),
                    ("定位", source.get("locator")), ("断点", source.get("cursor")),
                    ("末尾证据", source.get("endEvidence")), ("原因", source.get("reason")))
        details = "".join(f"<dt>{name}</dt><dd>{html(value)}</dd>" for name, value in metadata if text(value))
        shards = ", ".join(html(row.get("path")) for row in rows(source.get("shards")) if text(row.get("path")))
        if shards:
            details += f"<dt>候选分片</dt><dd>{shards}</dd>"
        open_issues = f'（{counts["issues"]} 项待办）' if counts["issues"] else ""
        sources.append(f'<details class="entry"><summary>{html(label)} · {kind} · {state}{open_issues} · '
                       f'发现 {counts["discovered"]}，映射 {counts["mapped"]}，'
                       f'豁免 {counts["exempt"]}，待处理 {counts["unresolved"]}</summary><dl>{details}</dl></details>')
    reverse = []
    for case in inventory.cases:
        origins = inventory.origins.get(case, [])
        listed = "".join(f"<li>{html(origin)}</li>" for origin in origins)
        reverse.append(f'<li><a href="#case-{html(case)}">{html(case)}</a> · {inventory.origin_counts[case]} 条来源'
                       + (f"<ul>{listed}</ul>" if listed else "") + "</li>")
    reverse_panel = ('<details><summary>清单项的来源（每项最多展示前三条）</summary><ul>'
                     + "".join(reverse) + "</ul></details>") if reverse else ""
    return ('<section id="coverage-sources"><h2>覆盖来源</h2>' + "".join(sources or ["<p>尚未登记来源。</p>"])
            + reverse_panel + "</section>")
