"""Record which reference evidence informed each revision before implementation."""

import hashlib
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from ledger_media import evidence_path, media_kind


STABLE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\Z")
URL_ONLY = re.compile(r"(?:https?://|www\.)\S+\Z", re.IGNORECASE)
CHANGED = ("implemented", "accepted")


def stable_id(value):
    return isinstance(value, str) and STABLE_ID.fullmatch(value) is not None


def claim(value, field, *, allow_url=False):
    if (not isinstance(value, str) or not value.strip()
            or not allow_url and URL_ONLY.fullmatch(value.strip())):
        raise ValueError(f"{field} 需要可复核的具体文本")
    return value


def comparable(value):
    return " ".join(value.split()).strip(" .!?。！？").casefold()


def note_index(data):
    rows = data.get("takeNotes", [])
    if not isinstance(rows, list):
        return {}, ["takeNotes · 填写参考笔记数组"]
    notes, issues = {}, []
    for index, note in enumerate(rows, 1):
        note_id = note.get("id") if isinstance(note, dict) else None
        if not stable_id(note_id):
            issues.append(f"takeNotes[{index}].id · 填写稳定的 ASCII ID")
        elif note_id in notes:
            notes[note_id] = None
            issues.append(f"takeNotes[{index}].id · 笔记 ID 重复（{note_id}）")
        else:
            notes[note_id] = note
    return notes, issues


def reference_policy(value):
    if not isinstance(value, dict) or value.get("mode") not in ("undecided", "supplied", "fallback"):
        raise ValueError("referencePolicy.mode 使用 undecided、supplied 或 fallback")
    sources = value.get("sources")
    if not isinstance(sources, dict):
        raise ValueError("referencePolicy.sources 按稳定 ID 登记参考材料")
    for source_id, label in sources.items():
        if not stable_id(source_id):
            raise ValueError("referencePolicy.sources 使用稳定的 ASCII ID")
        claim(label, f"referencePolicy.sources.{source_id}", allow_url=True)
    return value


def objects(value):
    return [row for row in value if isinstance(row, dict)] if isinstance(value, list) else []


def decision_key(row):
    decision = row.get("takeNote")
    if not isinstance(decision, dict) or not stable_id(decision.get("id")):
        return None
    translation, prediction = decision.get("translation"), decision.get("prediction")
    if isinstance(translation, str) and isinstance(prediction, str):
        return decision["id"], comparable(translation), comparable(prediction)
    return None


class EvidencePass:
    """Share file reads and indexes within one brief or one validation pass."""

    def __init__(self, ledger, *, preparing=False):
        self.ledger = ledger
        self.notes, self.issues = note_index(ledger.data)
        self.policy = None
        if "referencePolicy" in ledger.data:
            try:
                self.policy = reference_policy(ledger.data["referencePolicy"])
            except ValueError as error:
                self.issues.append(str(error))
        self.cases = defaultdict(list)
        for case in objects(ledger.data.get("index")):
            if stable_id(case.get("id")):
                self.cases[case["id"]].append(case)
        decision_cases = defaultdict(set)
        statuses = (*CHANGED, "open") if preparing else CHANGED
        for row in objects(ledger.data.get("entries")):
            if row.get("status") in statuses and stable_id(row.get("case")):
                key = decision_key(row)
                if key is not None:
                    decision_cases[key].add(row["case"])
        self.duplicated_decisions = {key for key, cases in decision_cases.items() if len(cases) > 1}
        self.files = {}
        self.media_kinds = {}
        self.source_texts = {}
        self.verified_notes = {}
        self.fit = None
        if ledger.reference_intake and "scale" in ledger.reference_intake:
            from ledger_fit import ReferenceFit
            self.fit = ReferenceFit(self, ledger.reference_intake)
        self.continuity = None
        if (ledger.reference_intake or {}).get("continuityProtocol") == 1 or "continuityPlan" in ledger.data:
            from ledger_continuity import Continuity
            self.continuity = Continuity(self)

    def file_fingerprint(self, value, field, *, media=False, kind=None):
        try:
            if not isinstance(value, str):
                raise ValueError("填写相对于台账目录的本地文件路径")
            if value not in self.files:
                path = evidence_path(self.ledger.root, value)
                digest = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                self.files[value] = (path, {"path": value, "sha256": digest.hexdigest()})
            path, fingerprint = self.files[value]
            if media:
                if value not in self.media_kinds:
                    self.media_kinds[value] = media_kind(path)
                actual_kind = self.media_kinds[value]
                if kind and actual_kind != kind:
                    raise ValueError("此处需要截图" if kind == "image" else "此处需要录像")
                self.ledger.media[value] = actual_kind
        except (OSError, RuntimeError, ValueError) as error:
            raise ValueError(f"{field} · {error}") from error
        return fingerprint

    def source_text(self, value):
        if value not in self.source_texts:
            path, _ = self.files[value]
            self.source_texts[value] = " ".join(path.read_text(encoding="utf-8").split())
        return self.source_texts[value]

    def note(self, note_id):
        if note_id not in self.verified_notes:
            try:
                self.verified_notes[note_id] = verify_note(self, self.notes[note_id])
            except ValueError as error:
                self.verified_notes[note_id] = str(error)
        result = self.verified_notes[note_id]
        if isinstance(result, str):
            raise ValueError(result)
        return result

    def policy_for_note(self, note):
        policy = self.policy
        if policy is None or policy["mode"] == "undecided":
            raise ValueError("referencePolicy · 改动前须明确用户指定来源或按项目选择的备选来源")
        source_id = note.get("sourceId")
        if not stable_id(source_id) or source_id not in policy["sources"]:
            raise ValueError("takeNotes.sourceId · 引用 referencePolicy 中已登记的来源")
        source = policy["sources"][source_id]
        if policy["mode"] == "supplied" and comparable(note["source"]) != comparable(source):
            raise ValueError("takeNotes.source 须对应 referencePolicy 中用户指定的材料")
        return {"mode": policy["mode"], "sourceId": source_id, "source": source}


def verify_note(evidence_pass, note):
    note_id = note["id"]
    source = claim(note.get("source"), f"takeNotes.{note_id}.source", allow_url=True)
    locator = claim(note.get("locator"), f"takeNotes.{note_id}.locator", allow_url=True)
    observation = claim(note.get("observation"), f"takeNotes.{note_id}.observation")
    if comparable(source) == comparable(locator) or comparable(observation) in (
        comparable(source), comparable(locator)
    ):
        raise ValueError(f"takeNotes.{note_id} · 分别记录来源、具体位置和实际观察")
    media = note.get("media", [])
    if not isinstance(media, list):
        raise ValueError(f"takeNotes.{note_id}.media · 填写本地媒体路径数组")
    evidence = [evidence_pass.file_fingerprint(path, f"takeNotes.{note_id}.media[{index}]", media=True)
                for index, path in enumerate(media, 1)]
    excerpt = note.get("excerpt")
    if "excerpt" in note:
        excerpt = claim(excerpt, f"takeNotes.{note_id}.excerpt")
        if comparable(excerpt) in (comparable(source), comparable(locator), comparable(observation)):
            raise ValueError(f"takeNotes.{note_id}.excerpt · 保存文档或代码中的实际原文")
    if "sourceFile" in note:
        evidence.append(evidence_pass.file_fingerprint(note["sourceFile"], f"takeNotes.{note_id}.sourceFile"))
        if excerpt:
            try:
                source_text = evidence_pass.source_text(note["sourceFile"])
            except (OSError, UnicodeError) as error:
                raise ValueError(f"takeNotes.{note_id}.sourceFile · 无法读取 UTF-8 原文") from error
            if " ".join(excerpt.split()) not in source_text:
                raise ValueError(f"takeNotes.{note_id}.excerpt · 在保存的原文中找不到该摘录")
    if not media and not excerpt:
        raise ValueError(f"takeNotes.{note_id} · 保存本地参考画面、录像或文档、代码原文摘录")
    claim_type = note.get("claimType", "appearance")
    if claim_type not in ("appearance", "behavior"):
        raise ValueError(f"takeNotes.{note_id}.claimType · 使用 appearance 或 behavior")
    if claim_type == "behavior" and not excerpt and not any(
        evidence_pass.media_kinds[path] == "video" for path in media
    ):
        raise ValueError(f"takeNotes.{note_id} · 行为观察须提供参考录像或可定位的文档、代码原文")

    return {"record": note, "files": evidence}


def decision_and_note(evidence_pass, row, *, changed):
    decision = row.get("takeNote")
    note_id = decision.get("id") if isinstance(decision, dict) else None
    if not stable_id(note_id) or evidence_pass.notes.get(note_id) is None:
        raise ValueError("takeNote.id 须指向一条唯一的参考笔记")
    note = evidence_pass.note(note_id)
    # Old receipts fingerprint an omitted mode as "borrow".
    mode = decision.get("mode", "borrow")
    if mode not in ("adapt", "visual-match", "borrow", "recreate"):
        raise ValueError("takeNote.mode 使用 adapt 或 visual-match")
    observation = note["record"]["observation"]
    translation = claim(decision.get("translation"), "takeNote.translation")
    if comparable(translation) == comparable(observation):
        raise ValueError("takeNote.translation 须写当前条目的具体决定")
    decision = {"id": note_id, "mode": mode, "translation": translation}
    if changed:
        prediction = claim(row["takeNote"].get("prediction"), "takeNote.prediction")
        if comparable(prediction) in (comparable(observation), comparable(translation)):
            raise ValueError("takeNote.prediction 须单独写出实测可以推翻的结果")
        if decision_key(row) in evidence_pass.duplicated_decisions:
            raise ValueError("takeNote · 不同清单项共用了同一取舍和预测；填写各自宿主的改法和结果")
        decision["prediction"] = prediction
    return decision, note


def preflight_snapshot(evidence_pass, row):
    if "referenceExemption" in row:
        raise ValueError("改动条目须使用参考笔记")
    decision, note = decision_and_note(evidence_pass, row, changed=True)
    policy = evidence_pass.policy_for_note(note["record"])
    if row.get("captureOrigin") != "real-host":
        raise ValueError("captureOrigin 须标为 real-host，并保存目标宿主实拍基线")
    baseline = evidence_pass.file_fingerprint(row.get("before"), "before", media=True, kind="image")
    alignment = row.get("alignment")
    before = claim(alignment.get("before") if isinstance(alignment, dict) else None, "alignment.before")
    if comparable(before) == comparable(decision["prediction"]):
        raise ValueError("alignment.before 记录现状和取舍；takeNote.prediction 记录待验证结果")
    temporal = row.get("temporal", False)
    if type(temporal) is not bool:
        raise ValueError("temporal 使用 true 或 false")
    footage = None
    exception = None
    if "videoBefore" in row:
        footage = evidence_pass.file_fingerprint(row["videoBefore"], "videoBefore", media=True, kind="video")
    if "videoBeforeException" in row:
        exception = claim(row["videoBeforeException"], "videoBeforeException")
    if temporal and not footage and not exception:
        raise ValueError("时序改动须保存改前录像，或记录具体录像限制")
    case = row.get("case")
    cases = evidence_pass.cases.get(case, ()) if stable_id(case) else ()
    if len(cases) != 1:
        raise ValueError("case 须指向唯一的清单项")
    target = {field: claim(cases[0].get(field), f"case.{field}") for field in ("id", "surface", "state")}
    if evidence_pass.ledger.data.get("controlProtocol") == 1:
        from ledger_controls import planned_contexts
        target["controlContexts"] = planned_contexts(evidence_pass.ledger.data, case)
    if evidence_pass.continuity:
        contexts = evidence_pass.continuity.snapshot(case)
        switchers = evidence_pass.continuity.switcher_issues(case)
        if switchers:
            raise ValueError(switchers[0])
        if contexts:
            target["continuity"] = contexts
    if evidence_pass.fit:
        target["referenceFit"] = evidence_pass.fit.snapshot(cases[0])
    return {"schema": 1, "entry": row["id"], "revision": row["revision"], "case": target,
            "decision": decision, "note": note, "referencePolicy": policy,
            "beforeAlignment": before, "baseline": baseline,
            "temporal": temporal, "beforeVideo": footage, "videoBeforeException": exception,
            "captureOrigin": row["captureOrigin"]}


def receipt_path(root, row):
    entry_id, revision = row.get("id"), row.get("revision")
    if not stable_id(entry_id) or type(revision) is not int or revision < 1:
        raise ValueError("预检回执需要稳定 ID 和正整数版本")
    folder = root / "preflight"
    entry = folder / entry_id
    path = entry / f"{revision}.json"
    if any(part.is_symlink() for part in (folder, entry, path)):
        raise ValueError("预检回执路径不能使用符号链接")
    return path


def check_receipt(path, snapshot):
    try:
        with path.open(encoding="utf-8") as stream:
            saved = json.load(stream)
    except FileNotFoundError as error:
        raise ValueError("当前版本缺少改前预检回执，须先在 open 条目上运行 brief") from error
    except (OSError, ValueError) as error:
        raise ValueError("无法读取改前预检回执") from error
    if json.dumps(saved, sort_keys=True) != json.dumps(snapshot, sort_keys=True):
        raise ValueError("改前预检回执与当前参考、决定或基线不一致；须在新版本重新预检")


def prepare_note(ledger, entry_id):
    """Return errors or publish an immutable receipt for a single open revision."""
    rows = ledger.data.get("entries")
    if not stable_id(entry_id) or not isinstance(rows, list):
        return ["brief · 指定一个现有的条目 ID"]
    matches = [row for row in rows if isinstance(row, dict) and row.get("id") == entry_id]
    if len(matches) != 1:
        return [f"brief · 条目 {entry_id} 不存在或 ID 重复"]
    row = matches[0]
    if row.get("status") != "open":
        return [f"{entry_id} · 只有 open 条目可生成改前预检回执"]
    alignment = row.get("alignment")
    if any(field in row for field in ("after", "video", "acceptance")) or (
        isinstance(alignment, dict) and "after" in alignment
    ):
        return [f"{entry_id} · 当前修订已有改后证据或验收；须在实施前预检新修订"]
    evidence_pass = EvidencePass(ledger, preparing=True)
    if evidence_pass.issues:
        return evidence_pass.issues
    try:
        path = receipt_path(ledger.root, row)
        snapshot = preflight_snapshot(evidence_pass, row)
        if path.exists():
            check_receipt(path, snapshot)
            return []
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as draft:
            temporary = Path(draft.name)
            try:
                json.dump(snapshot, draft, ensure_ascii=False, indent=2)
                draft.write("\n")
                draft.close()
                try:
                    os.link(temporary, path)
                except FileExistsError:
                    check_receipt(path, snapshot)
            finally:
                temporary.unlink(missing_ok=True)
    except (OSError, ValueError) as error:
        return [f"{entry_id} · {error}"]
    return []


def post_comparison(row, snapshot):
    decision = snapshot["decision"]
    claims = {comparable(text) for text in (snapshot["beforeAlignment"], decision["translation"],
              decision["prediction"], snapshot["note"]["record"]["observation"])}
    alignment = row.get("alignment")
    after = claim(alignment.get("after") if isinstance(alignment, dict) else None, "alignment.after")
    if comparable(after) in claims:
        raise ValueError("alignment.after 须根据改后实测对照同一条笔记，写出新的比较")
    if row.get("status") == "accepted" or "acceptance" in row:
        review = row.get("acceptance")
        verdict = claim(review.get("verdict") if isinstance(review, dict) else None, "acceptance.verdict")
        if comparable(verdict) in claims | {comparable(after)}:
            raise ValueError("acceptance.verdict 须记录独立复核的实测结论")


def note_issues(ledger, *, finishing=False, final_reviews=True):
    """Check opted-in rows, including all legacy rows when finishing is true.

    Open drafts can omit evidence. If a draft has a receipt, check that it is
    still current. Verified reference media are registered for offline rendering.
    """
    evidence_pass = EvidencePass(ledger)
    issues = evidence_pass.issues
    for row in objects(ledger.data.get("entries")):
        row_id = row.get("id")
        if not stable_id(row_id):
            continue
        status = row.get("status")
        opted_in = ("takeNotes" in ledger.data or "referencePolicy" in ledger.data
                    or "takeNote" in row or "referenceExemption" in row)
        if not finishing and not opted_in:
            continue
        try:
            if status == "keep":
                if "referenceExemption" in row:
                    if "takeNote" in row:
                        raise ValueError("保留条目只填 takeNote 或 referenceExemption 之一")
                    claim(row["referenceExemption"], "referenceExemption")
                else:
                    decision_and_note(evidence_pass, row, changed=False)
            elif status in CHANGED:
                path = receipt_path(ledger.root, row)
                snapshot = preflight_snapshot(evidence_pass, row)
                check_receipt(path, snapshot)
                post_comparison(row, snapshot)
            elif status == "open":
                path = receipt_path(ledger.root, row)
                if path.exists():
                    check_receipt(path, preflight_snapshot(evidence_pass, row))
                elif "takeNote" in row:
                    try:
                        decision_and_note(evidence_pass, row, changed=False)
                    except ValueError:
                        # A draft may be incomplete while its note media are displayed.
                        pass
        except (OSError, ValueError) as error:
            issues.append(f"条目 {row_id} · {error}")
    if finishing and final_reviews:
        if evidence_pass.fit:
            try:
                evidence_pass.fit.finish()
            except (OSError, ValueError) as error:
                issues.append(f"referenceFit · {error}")
        if evidence_pass.continuity:
            issues.extend(evidence_pass.continuity.finish())
    return issues
