"""Reconcile observed input surfaces with their visual state evidence."""
import hashlib
import json

from ledger_media import evidence_path, media_kind


ACTIVE_STATE = {"text": "editing", "choice": "open", "toggle": "changed", "drag": "dragging"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def inventory(root, path):
    source = json.loads(evidence_path(root, path).read_text(encoding="utf-8"))
    if not isinstance(source, dict) or source.get("schema") != 1 or not isinstance(source.get("controls"), list):
        raise ValueError("清点文件须包含 schema 1 和 controls 数组")
    found = {}
    for item in source["controls"]:
        if not isinstance(item, dict) or not nonempty(item.get("locator")) or item.get("kind") not in ACTIVE_STATE:
            raise ValueError("控件缺少定位或有效种类")
        loc = item["locator"]
        if loc in found:
            raise ValueError(f"重复控件 {loc}")
        found[loc] = item
    return found


def shows_browser_chrome(item):
    if item.get("tag") == "select":
        return True
    if item.get("tag") == "textarea" and item.get("resize") not in ("none", None):
        return True
    return (item.get("tag") == "input" and item.get("appearance") == "auto" and
            (item.get("kind") in ("toggle", "drag") or item.get("borderStyle") == "inset"))


def planned_contexts(data, case):
    plan = data.get("controlPlan")
    if not isinstance(plan, list) or not plan:
        raise ValueError("controlPlan · 从本次用户故事列出要打开的宿主和状态。")
    contexts = set()
    for item in plan:
        if (not isinstance(item, dict) or not nonempty(item.get("host")) or
                not nonempty(item.get("entry")) or not isinstance(item.get("cases"), list) or
                not item["cases"] or not all(nonempty(key) for key in item["cases"])):
            raise ValueError("controlPlan · 每个场景填写 host、entry 和清单项 cases。")
        if case in item["cases"]:
            context = (item["host"], item["entry"])
            if context in contexts:
                raise ValueError(f"controlPlan · 清单项 {case} 中宿主和状态重复。")
            contexts.add(context)
    if not contexts:
        raise ValueError(f"controlPlan · 清单项 {case} 尚未规划宿主与状态。")
    return sorted(contexts)


def control_issues(ledger, *, check_images=True):
    surfaces = ledger.data.get("controlSurfaces")
    if not isinstance(surfaces, list) or not surfaces:
        return ["controlSurfaces · 打开范围内的目标界面，登记输入控件清点及其实际状态截图。"]
    cases = {row["id"] for row in ledger.data.get("index", []) if isinstance(row, dict) and nonempty(row.get("id"))}
    covered = set()
    actual_contexts = set()
    issues = []
    hashes = {}

    def screenshot(path):
        file = evidence_path(ledger.root, path)
        if path not in hashes:
            if media_kind(file) != "image":
                raise ValueError("需要实拍截图")
            hashes[path] = hashlib.sha256(file.read_bytes()).hexdigest()
        ledger.media[path] = "image"
        return hashes[path]

    entries = [row for row in ledger.data.get("entries", []) if isinstance(row, dict)]
    for number, surface in enumerate(surfaces, 1):
        where = f"controlSurfaces[{number}]"
        if not isinstance(surface, dict) or not all(nonempty(surface.get(k)) for k in ("host", "entry")):
            issues.append(f"{where} · 填写宿主与此次清点的入口、状态。")
            continue
        mapped = surface.get("cases")
        if not isinstance(mapped, list) or not mapped or any(not nonempty(c) or c not in cases for c in mapped):
            issues.append(f"{where}.cases · 关联已登记的清单项。")
        else:
            covered.update(mapped)
            actual_contexts.update((key, surface["host"], surface["entry"]) for key in mapped)
            revisions = {r["id"]: r.get("revision") for r in entries if nonempty(r.get("id")) and r.get("case") in mapped}
            if surface.get("revisions") != revisions:
                listed = "、".join(f"{key}={value}" for key, value in list(revisions.items())[:8])
                issues.append(f"{where}.revisions · 控件复核与当前清单的条目修订不符；"
                              f"须列出这些清单项下全部条目（含保留项）的修订：{listed}{' 等' if len(revisions) > 8 else ''}。")
        try:
            found = inventory(ledger.root, surface.get("inventory"))
            if surface.get("method") == "native":
                if check_images:
                    screenshot(surface.get("hostImage"))
            elif surface.get("method") != "dom":
                raise ValueError("method 使用 dom 或 native")
        except (OSError, ValueError, TypeError, RuntimeError) as exc:
            issues.append(f"{where}.inventory · {exc}")
            continue
        if not found and not nonempty(surface.get("emptyReason")):
            issues.append(f"{where} · 此状态未发现输入控件，说明实际检查的位置。")
        reviewed = set()
        groups = surface.get("groups", [])
        if not isinstance(groups, list):
            issues.append(f"{where}.groups · 填写控件复核数组。")
            continue
        for index, group in enumerate(groups, 1):
            pos = f"{where}.groups[{index}]"
            if not isinstance(group, dict) or not nonempty(group.get("primitive")):
                issues.append(f"{pos} · 指出本项目与参考中核对的控件原语。")
                continue
            members = group.get("controls")
            if not isinstance(members, list) or not members or any(not nonempty(k) or k not in found for k in members):
                issues.append(f"{pos}.controls · 定位必须来自该宿主的实测清点。")
                continue
            if reviewed.intersection(members) or len(set(members)) != len(members):
                issues.append(f"{pos} · 同一控件被重复认领。")
            reviewed.update(members)
            required = {"rest", "focus"} | {ACTIVE_STATE[found[key]["kind"]] for key in members}
            uses_native = any(shows_browser_chrome(found[k]) for k in members)
            if uses_native and not nonempty(group.get("platformIntent")):
                issues.append(f"{pos}.platformIntent · 清点发现系统控件外观，修正或给出项目保留它的实际依据。")
            if group.get("result") != "passed":
                issues.append(f"{pos}.result · 当前控件仍待视觉复核。")
            states = group.get("states")
            seen = set()
            for state in sorted(required):
                record = states.get(state) if isinstance(states, dict) else None
                if not isinstance(record, dict) or not nonempty(record.get("observed")):
                    issues.append(f"{pos}.{state} · 缺少这一状态的画面观察。")
                    continue
                try:
                    if not nonempty(record.get("image")):
                        raise ValueError("缺少状态截图")
                    digest = screenshot(record["image"]) if check_images else record["image"]
                    if digest in seen:
                        raise ValueError("不同状态使用了相同画面")
                    seen.add(digest)
                except (OSError, RuntimeError, ValueError) as exc:
                    issues.append(f"{pos}.{state} · {exc}")
        issues.extend(f"{where} · 清点到的控件尚未复核：{key}" for key in sorted(found.keys() - reviewed))
    issues.extend(f"controlSurfaces · 清单项 {key} 尚未清点输入控件。" for key in sorted(cases - covered))
    expected_contexts = set()
    try:
        for key in sorted(cases):
            expected_contexts.update((key, host, entry) for host, entry in planned_contexts(ledger.data, key))
        for key, host, entry in sorted(expected_contexts - actual_contexts):
            issues.append(f"controlSurfaces · 尚未实走 {key} / {host} / {entry}。")
        for key, host, entry in sorted(actual_contexts - expected_contexts):
            issues.append(f"controlPlan · 新发现的场景 {key} / {host} / {entry} 须纳入范围。")
    except ValueError as exc:
        issues.append(str(exc))
    return issues
