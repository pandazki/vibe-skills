#!/usr/bin/env python3
"""Create, render, and validate a local UI refinement evidence ledger."""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

from ledger_batch import SECTIONS, apply_batch, select_record, write_json, ledger_lock
from ledger_controls import control_issues
from ledger_inventory import coverage_for_case, inventory_issues, next_work
from ledger_notes import note_issues, prepare_note, receipt_path
from ledger_media import evidence_path, media_kind
from ledger_fit import INTAKE_FILE, read_intake
from ledger_intake import confirm_intake, require_intake
from ledger_product import product_issues
from ledger_walk import validate_walks, walk_only, replay_issues
from ledger_view import ENTRY_STATES, STORY_STATES, write_dashboard


DETAILS = {
    "journey": "用户旅程",
    "build": "构建版本",
    "sourceEntry": "进入方式",
    "projectSpec": "项目规范",
    "expected": "期望",
    "observed": "实测",
    "platform": "平台",
    "host": "运行环境",
    "batch": "批次",
}
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")
CHANGED = {"implemented", "accepted"}
REVIEWED = {"accepted", "keep"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def identifier(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def revision_number(value):
    return type(value) is int and value > 0


def object_rows(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


class Ledger:
    def __init__(self, root, data):
        self.root = root
        self.data = data
        self.reference_intake = read_intake(root, data)
        self.errors = []
        self.media = {}
        self.media_errors = {}
        self.gaps = {}
        self._checked_all_notes = False

    def error(self, location, message):
        self.errors.append(f"{location} · {message}")

    def text(self, row, field, location, required=True):
        if (required or field in row) and not nonempty(row.get(field)):
            self.error(f"{location}.{field}", "填写非空文本")

    def list(self, row, field, location, required=False):
        if field not in row and not required:
            return []
        value = row.get(field)
        if not isinstance(value, list):
            self.error(f"{location}.{field}", "填写数组")
            return []
        return value

    def objects(self, row, field, location, required=False):
        for index, value in enumerate(self.list(row, field, location, required), 1):
            position = f"{location}.{field}[{index}]".lstrip(".")
            if isinstance(value, dict):
                yield value, position
            else:
                self.error(position, "填写对象")

    def identify(self, row, location, ids):
        value = row.get("id")
        if not identifier(value):
            self.error(f"{location}.id", "使用稳定的 ASCII ID，可包含字母、数字、- 和 _")
            return
        if value in ids:
            self.error(f"{location}.id", f"ID 重复（{value}）")
        ids.add(value)

    def steps(self, row, location, required):
        if not required and "steps" not in row:
            return
        steps = self.list(row, "steps", location, required=True)
        if not steps or not all(nonempty(step) for step in steps):
            self.error(f"{location}.steps", "用非空字符串数组记录具体操作步骤")

    def details(self, row, location):
        for field in DETAILS:
            self.text(row, field, location, required=False)

    def evidence(self, value, location, kind=None):
        if not nonempty(value):
            self.error(location, "填写本地媒体文件路径")
            return
        if value not in self.media and value not in self.media_errors:
            try:
                self.media[value] = media_kind(evidence_path(self.root, value))
            except (OSError, RuntimeError, ValueError) as error:
                self.media_errors[value] = str(error)
        if value in self.media_errors:
            self.error(location, self.media_errors[value])
        elif kind and self.media[value] != kind:
            expected = "截图" if kind == "image" else "录像"
            self.error(location, f"此处需要{expected}")

    def evidence_list(self, row, field, location, required=False):
        paths = self.list(row, field, location)
        if required and not paths:
            self.error(f"{location}.{field}", "提供终验执行时的本地截图或录像")
        for index, value in enumerate(paths, 1):
            self.evidence(value, f"{location}.{field}[{index}]")

    def evidence_fields(self, row, location, changed=False, kept=False):
        temporal = row.get("temporal", False)
        if type(temporal) is not bool:
            self.error(f"{location}.temporal", "使用 true 或 false")
        self.text(row, "videoBeforeException", location, required=False)
        required = {"before": changed, "after": changed or kept,
                    "videoBefore": changed and temporal is True and not nonempty(
                        row.get("videoBeforeException")),
                    "video": changed and temporal is True}
        kinds = {"before": "image", "after": "image", "videoBefore": "video", "video": "video"}
        for field, kind in kinds.items():
            if required[field] or field in row:
                self.evidence(row.get(field), f"{location}.{field}", kind)
        for before, after in (("before", "after"), ("videoBefore", "video")):
            first, second = row.get(before), row.get(after)
            if not all(isinstance(path, str) and path in self.media for path in (first, second)):
                continue
            if (self.root / first).samefile(self.root / second):
                self.error(f"{location}.{after}", f"使用与 {before} 不同的实拍文件")

    def measured(self, row, location):
        if "measured" not in row:
            return
        files = row["measured"]
        if not isinstance(files, dict) or not files or set(files) - {"before", "after"}:
            self.error(f"{location}.measured", "按 before、after 填写 gap.py --save 的输出路径")
            return
        for moment, value in files.items():
            try:
                report = json.loads(evidence_path(self.root, value).read_text(encoding="utf-8"))
                if not isinstance(report, dict) or not isinstance(report.get("differences"), list):
                    raise ValueError("保存 gap.py --save 的输出")
                self.gaps[value] = report
            except (OSError, ValueError) as error:
                self.error(f"{location}.measured.{moment}", str(error))

    def pair(self, row, field, keys, location, required):
        value = row.get(field)
        if not required and field not in row:
            return
        if not isinstance(value, dict):
            self.error(f"{location}.{field}", "填写对象")
            return
        for key in keys:
            self.text(value, key, f"{location}.{field}")

    def review(self, row, location, required):
        self.pair(row, "acceptance", ("by", "verdict"), location, required)
        review = row.get("acceptance")
        if isinstance(review, dict):
            version = review.get("revision")
            if not revision_number(version) or version != row.get("revision"):
                self.error(f"{location}.acceptance.revision", "验收版本须与条目版本一致")

    def history(self, row, location):
        versions = set()
        current = row.get("revision")
        for old, position in self.objects(row, "history", location):
            version = old.get("revision")
            if (not revision_number(version) or version in versions
                    or revision_number(current) and version >= current):
                self.error(f"{position}.revision", "使用唯一且早于当前版本的正整数")
            else:
                versions.add(version)
            self.text(old, "verdict", position)
            self.pair(old, "alignment", ("before", "after"), position, required=False)
            self.evidence_fields(old, position)
            self.review(old, position, required=False)

    def validate(self):
        self.text(self.data, "title", "audit")
        self.text(self.data, "build", "audit", required=False)
        self.text(self.data, "journey", "audit", required=False)
        case_ids = set()
        for case, location in self.objects(self.data, "index", "", required=True):
            self.identify(case, location, case_ids)
            self.text(case, "surface", location)
            self.text(case, "state", location)
            if "family" in case and not identifier(case["family"]):
                self.error(f"{location}.family", "使用同组状态共用的稳定 ASCII ID")
            self.details(case, location)

        entry_ids = set()
        for row, location in self.objects(self.data, "entries", "", required=True):
            self.identify(row, location, entry_ids)
            case = row.get("case")
            if not identifier(case) or case not in case_ids:
                self.error(f"{location}.case", "填写已在 index 登记的 ID")
            status = row.get("status")
            if not isinstance(status, str) or status not in ENTRY_STATES:
                self.error(f"{location}.status", f"使用 {'、'.join(ENTRY_STATES)}")
                status = "open"
            self.text(row, "title", location)
            if not revision_number(row.get("revision")):
                self.error(f"{location}.revision", "填写正整数")
            self.steps(row, location, required=status != "open")
            self.text(row, "verdict", location, required=status != "open")
            self.text(row, "blocker", location, required=status == "blocked")
            self.details(row, location)
            self.pair(row, "reference", ("source", "reason"), location,
                      required=status in CHANGED | REVIEWED and not (row.get("takeNote") or row.get("referenceExemption")))
            if isinstance(row.get("reference"), dict):
                self.evidence_list(row["reference"], "media", f"{location}.reference")
            self.pair(row, "alignment", ("before",) if status == "open" else ("before", "after"),
                      location, required=status in CHANGED)
            self.evidence_fields(row, location, changed=status in CHANGED, kept=status == "keep")
            self.measured(row, location)
            self.review(row, location, required=status in REVIEWED)
            self.history(row, location)

        story_ids = set()
        for story, location in self.objects(self.data, "stories", "", required=True):
            self.identify(story, location, story_ids)
            self.text(story, "title", location)
            self.text(story, "build", location, required=False)
            self.text(story, "journey", location, required=False)
            result = story.get("result")
            if not isinstance(result, str) or result not in STORY_STATES:
                self.error(f"{location}.result", f"使用 {'、'.join(STORY_STATES)}")
            self.steps(story, location, required=result != "open")
            self.text(story, "expected", location, required=result != "open")
            self.text(story, "observed", location, required=result != "open")
            related = self.list(story, "entries", location)
            if result == "passed" and not related:
                self.error(f"{location}.entries", "关联实际检验过的条目")
            for entry in related:
                if not identifier(entry) or entry not in entry_ids:
                    self.error(f"{location}.entries", f"未知条目（{entry}）")
            self.evidence_list(story, "evidence", location, required=result == "passed")

        validate_walks(self)
        self.errors.extend(note_issues(self))
        self._checked_all_notes = "takeNotes" in self.data

    def finish_issues(self):
        cases = object_rows(self.data.get("index"))
        rows = [row for row in object_rows(self.data.get("entries")) if identifier(row.get("id"))]
        stories = object_rows(self.data.get("stories"))
        covered_cases = {row["case"] for row in rows
                         if row.get("status") in ("accepted", "keep") and identifier(row.get("case"))}
        issues = []
        try:
            require_intake(self.data)
        except ValueError as error:
            issues.append(str(error))
        if not cases:
            issues.append("在 index 中登记本轮要覆盖的界面与状态。")
        for case in cases:
            case_id = case.get("id")
            if identifier(case_id) and case_id not in covered_cases:
                issues.append(f"清单项 {case_id} 缺少已验收或保留的条目。")
        for row in rows:
            if row.get("status") not in ("accepted", "keep"):
                issues.append(f"条目 {row['id']} 仍待关闭。")
        if not stories:
            issues.append("至少执行一个最终用户故事并保存证据。")
        for story in stories:
            if story.get("result") != "passed":
                issues.append(f"用户故事 {story.get('id', '')} 尚未通过。")
        if self.data.get("scope") == "product":
            issues.extend(product_issues(self))
            issues.extend(inventory_issues(self))
        elif self.data.get("intakeConfirmed") is True and "coverageSources" in self.data:
            issues.extend(inventory_issues(self))
        if self.reference_intake or not self._checked_all_notes or "continuityPlan" in self.data:
            reported = set(self.errors)
            issues.extend(msg for msg in note_issues(self, finishing=True) if msg not in reported)
        issues.extend(replay_issues(self.data))
        issues.extend(control_issues(self))
        return issues


def load_ledger(root):
    with (root / "audit.json").open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError("audit.json 顶层需要一个对象")
    return Ledger(root, data)


def apply_scope(root, data, requested):
    stored = data.get("scope")
    if data.get("intakeConfirmed") is True and requested is not None and requested != stored:
        raise ValueError("scope 与已确认范围冲突，请新建走查目录")
    if stored not in (None, "interaction", "product"):
        raise ValueError("scope 使用 interaction 或 product")
    product = stored == "product" or "productPlan" in data or "productReviews" in data or "coverageSources" in data
    if data.get("intakeConfirmed") is True:
        require_intake(data)
        return
    if product and requested == "interaction":
        raise ValueError("产品走查不能降级为 interaction；继续使用 --scope product")
    if product or requested == "product":
        if stored != "product":
            data["scope"] = "product"
            write_json(root / "audit.json", data)


def initialize(root, scope=None, *, target=None, mode=None, style_reference=None,
               scale=None, provider=None, supplied=None, new_round=None):
    if new_round is not None:
        if not identifier(new_round) or not (root / "audit.json").is_file():
            raise ValueError("--new-round 需要已有台账和稳定的轮次 ID")
        root = root / "rounds" / new_round
    root.mkdir(parents=True, exist_ok=True)
    with ledger_lock(root):
        path = root / "audit.json"
        if path.exists():
            existing = load_ledger(root)
            data, intake = existing.data, existing.reference_intake
            original = json.dumps(data, sort_keys=True, ensure_ascii=False)
        else:
            intake = {"version": 1, "continuityProtocol": 2}
            data = {"referenceProtocol": 1, "title": "界面走查", "index": [], "entries": [], "stories": [], "takeNotes": [],
                    "controlProtocol": 1, "controlPlan": [], "continuityPlan": [],
                    "referencePolicy": {"mode": "undecided", "sources": {}}, "intakeConfirmed": False}
            original = None
        confirm_intake(data, scope, target, mode, style_reference)
        options = (scale, provider, supplied)
        if intake is None and any(v is not None for v in options):
            raise ValueError("历史台账请用 init 原目录 --new-round ID 启动新的参考研究")
        if intake is not None:
            if data.get("intakeConfirmed") is True:
                chosen = scale or intake.get("scale") or ("product" if data["scope"] == "product" else "screen")
                if chosen not in ("screen", "component", "product") or (data["scope"] == "product") != (chosen == "product"):
                    raise ValueError("--scale 与本轮 --scope 不符")
                library = provider or intake.get("provider", "general")
                if library not in ("general", "affectui", "beautifului"):
                    raise ValueError("未知 --provider")
                sources = supplied if supplied is not None else intake.get("supplied", [])
                if not isinstance(sources, list) or not all(nonempty(v) for v in sources):
                    raise ValueError("--supplied 逐项填写真实材料")
                updated = dict(version=1, scope=data["scope"], target=data["target"], scale=chosen,
                               provider=library, supplied=sorted(set(sources)))
                if "continuityProtocol" in intake:
                    updated["continuityProtocol"] = intake["continuityProtocol"]
                if "scale" in intake and intake != updated:
                    raise ValueError("已确认参考范围；使用 --new-round 开始新一轮")
                intake = updated
            elif any(v is not None for v in options):
                raise ValueError("确认范围和深度后才能登记参考")
            ipath = root / INTAKE_FILE
            if not ipath.exists() or json.loads(ipath.read_text(encoding="utf-8")) != intake:
                write_json(ipath, intake)
        if data.get("scope") == "product":
            data.setdefault("coverageSources", [])
        (root / "media").mkdir(exist_ok=True)
        if json.dumps(data, sort_keys=True, ensure_ascii=False) != original:
            write_json(path, data)
    print(f"已保存 {path}")


def report_issues(issues, limit):
    for issue in issues[:limit]:
        print(issue, file=sys.stderr)
    if len(issues) > limit:
        print(f"另有 {len(issues) - limit} 项；用 next 按批接续。", file=sys.stderr)
    return int(bool(issues))


def run(command, root, scope=None, *, key=None, section=None, batch_file=None, limit=12, target=None, mode=None, style_reference=None,
        scale=None, provider=None, supplied=None, new_round=None, verified_provider=None):
    if command == "init":
        initialize(root, scope, target=target, mode=mode, style_reference=style_reference,
                   scale=scale, provider=provider, supplied=supplied, new_round=new_round)
        return 0

    if any(value is not None for value in (target, mode, style_reference, scale, provider, supplied, new_round)):
        raise ValueError("--target、--mode 和 --style-reference 仅用于 init")
    if limit < 1:
        raise ValueError("--limit 必须大于零")
    if command in {"apply", "plan", "brief", "finish", "inventory"}:
        initial = load_ledger(root)
        intake_data = initial.data
        library = (initial.reference_intake or {}).get("provider")
        if command in ("brief", "finish") and library in ("affectui", "beautifului") and library != verified_provider:
            raise ValueError(f"本轮请用 {library}.py {command} 核对当前官方目录与访问范围")
        require_intake(intake_data)
        if intake_data.get("intakeConfirmed") is True and scope is not None and scope != intake_data.get("scope"):
            raise ValueError("scope 与已确认范围冲突，请新建走查目录")
    if command == "apply":
        if batch_file is None:
            raise ValueError("apply 需要 --file 批次.json")
        def validate_transition(data, submitted):
            prefixes = tuple(f"条目 {key} ·" for key in submitted)
            problems = [issue for issue in note_issues(Ledger(root, data), finishing=True, final_reviews=False)
                        if issue.startswith(prefixes) or not issue.startswith("条目 ")]
            if problems:
                raise ValueError("状态转换被拒绝，本批未写入：" + "；".join(problems[:limit]))
        apply_batch(root, batch_file, validate_transition=validate_transition)
        return 0
    ledger = load_ledger(root)
    if command == "inventory":
        local_inventory = ledger.data.get("intakeConfirmed") is True and ledger.data.get("scope") == "interaction"
        if scope == "interaction" and not local_inventory:
            raise ValueError("inventory 用于整项产品；单项走查使用 check")
        apply_scope(root, ledger.data, None if local_inventory else "product")
        issues = inventory_issues(ledger)
        if not issues:
            print("已登记来源及候选去向核对完毕。功能与视觉仍需逐项实走。")
        return report_issues(issues, limit)
    if command == "origins":
        if not key:
            raise ValueError("origins 需要 --id 清单项")
        for line in coverage_for_case(ledger.data, key, root=root, limit=limit):
            print(line)
        return 0
    if command == "get":
        if section not in SECTIONS or not key:
            raise ValueError("get 需要 --section 和 --id")
        print(json.dumps(select_record(ledger.data, section, key), ensure_ascii=False, indent=2))
        return 0
    apply_scope(root, ledger.data, "product" if command == "plan" and scope is None else scope)
    if command == "brief":
        if not key:
            raise ValueError("brief 需要 --entry 条目ID")
        issues = []
        if ledger.data.get("scope") == "product":
            issues = product_issues(ledger, planning=True) + inventory_issues(ledger, planning=True)
        if not issues and ledger.data.get("walks"):
            validate_walks(ledger)
            issues = ledger.errors
        if not issues:
            issues = prepare_note(ledger, key)
        if not issues:
            if ledger.data.get("walks"):
                print("请按本次回执复走。时序或焦点预测需在改动前锁定 temporal、录像和 continuityPlan；复验填写 controlSurfaces。")
            print(f"{key} 的对象、差距和预测已锁定，可以动手或派工。")
        return report_issues(issues, limit)
    if command == "plan" and scope == "interaction":
        raise ValueError("plan 用于产品路线；单项走查使用 check")
    if command == "next":
        if walk_only(ledger.data):
            ledger.validate()
            if not ledger.errors:
                print("只读走查 · 用 walk 查看旅程和未验证的步骤。")
            return report_issues(ledger.errors, limit)
        # Leave full reference and video validation to finish.
        def unprepared():
            yield from replay_issues(ledger.data)
            yield from control_issues(ledger, check_images=False)
            for row in object_rows(ledger.data.get("entries")):
                if row.get("status") in CHANGED:
                    try:
                        if not receipt_path(root, row).is_file():
                            yield f"条目 {row.get('id')} 已经改完，却没有本修订的开工回执。"
                    except ValueError as error:
                        yield str(error)
        for line in next_work(ledger.data, limit, root=root, errors=unprepared()):
            print(line)
        return 0
    ledger.validate()
    if command == "plan":
        issues = ledger.errors + product_issues(ledger, planning=True) + inventory_issues(ledger, planning=True)
        if issues:
            return report_issues(issues, limit)
        print("产品路线检查通过。可进入试做；实际任务和视觉仍待验证。")
        return 0
    if command == "walk" and not ledger.data.get("walks"):
        raise ValueError("在 audit.json 的 walks 登记至少一条旅程，见 references/walk.md")
    standalone = walk_only(ledger.data) and command != "finish"
    finish_issues = [] if standalone else ledger.finish_issues()
    if command in {"walk", "render", "finish"}:
        path = write_dashboard(root, ledger.data, ledger.media, ledger.errors, finish_issues, DETAILS, ledger.gaps)
        print(f"已生成 {path}")
    issues = ledger.errors + (finish_issues if command == "finish" else [])
    if issues:
        return report_issues(issues, limit)
    if standalone or command == "walk":
        print(f"旅程结构检查通过，共 {len(ledger.data.get('walks', []))} 条。实走范围见各步依据。")
        return 0
    counts = Counter(row.get("status") for row in object_rows(ledger.data["entries"]))
    action = {"check": "台账检查通过", "finish": "终验通过", "render": "台账已更新"}[command]
    print(f"{action}。已复核 {counts['accepted'] + counts['keep']} / {sum(counts.values())} 项"
          f"（改动 {counts['accepted']}，保留 {counts['keep']}）。")
    return 0


def main():
    parser = argparse.ArgumentParser(description="维护本地界面走查证据台账")
    parser.add_argument("command", choices=("init", "walk", "plan", "inventory", "next", "origins", "get", "apply", "brief", "render", "check", "finish"))
    parser.add_argument("audit_dir", type=Path, metavar="台账目录")
    parser.add_argument("--scope", choices=("interaction", "product"),
                        help="产品级走查使用 product；记录后继续沿用，不能降级")
    parser.add_argument("--scale", choices=("component", "screen", "product"))
    parser.add_argument("--provider", choices=("general", "affectui", "beautifului"))
    parser.add_argument("--supplied", action="append", help="用户给的一个精确网址或文件，每项重复一次")
    parser.add_argument("--request-file", type=Path, help="从用户原请求自动登记其中所有 HTTP(S) 链接")
    parser.add_argument("--new-round", help="在已有台账的 rounds/ID 下从当前宿主开新一轮")
    parser.add_argument("--target")
    parser.add_argument("--mode", choices=("refine", "redesign"))
    parser.add_argument("--style-reference")
    parser.add_argument("--entry", "--id", dest="key")
    parser.add_argument("--section", choices=SECTIONS)
    parser.add_argument("--file", dest="batch_file", type=Path)
    parser.add_argument("--limit", type=int, default=12, help="终端列出的待办或诊断条数")
    args = parser.parse_args()
    try:
        if args.request_file:
            if args.command != "init":
                raise ValueError("--request-file 仅用于 init")
            request = args.request_file.read_text(encoding="utf-8")
            urls = [u.rstrip(").,，。；;！!") for u in re.findall(r'https?://[^\s<>"《》【】、，。；]+', request)]
            args.supplied = [*(args.supplied or []), *urls]
        return run(args.command, args.audit_dir.resolve(), args.scope, key=args.key, section=args.section,
                   batch_file=args.batch_file, limit=args.limit, target=args.target, mode=args.mode,
                   style_reference=args.style_reference, scale=args.scale, provider=args.provider,
                   supplied=args.supplied, new_round=args.new_round)
    except (OSError, ValueError) as error:
        print(f"台账操作失败 · {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
