"""Match reference evidence to the target surface and verify its visible answers."""
import json
from urllib.parse import urlsplit

from ledger_notes import CHANGED, claim, comparable, objects, receipt_path, stable_id


INTAKE_FILE = "reference-intake.json"
LAYOUT = ("layout", "first-party")
# Verified single-component demos in the unsectioned Beautiful UI directory.
# Unclassified new demos can qualify with actual multi-region evidence.
LOCAL_BEAUTIFULUI = frozenset("""
    loading-state thinking-state streaming-text approval-card tool-chips task-rows chat-composer
    prompt-bar recommendation-card context-cards diff-table records-table filter-table sidebar-nav
    search flowchart insight-cards code-block fine-tune-card selection-actions
""".split())


def read_intake(root, data):
    path = root / INTAKE_FILE
    if not path.exists() and "referenceProtocol" not in data:
        return None
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{INTAKE_FILE} · 缺少本轮原始参考范围")
    intake = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(intake, dict) or intake.get("version") != 1:
        raise ValueError(f"{INTAKE_FILE} · 未知协议")
    if "continuityProtocol" in intake and (
            type(intake["continuityProtocol"]) is not int or intake["continuityProtocol"] not in (1, 2)):
        raise ValueError(f"{INTAKE_FILE} · 未知状态对照协议")
    if data.get("intakeConfirmed") is True:
        if (intake.get("target") != data.get("target") or intake.get("scope") != data.get("scope")
                or intake.get("scale") not in ("component", "screen", "product")
                or (data.get("scope") == "product") != (intake["scale"] == "product")
                or intake.get("provider") not in ("general", "affectui", "beautifului")
                or not isinstance(intake.get("supplied"), list)
                or not all(isinstance(source, str) and source.strip() for source in intake["supplied"])):
            raise ValueError(f"{INTAKE_FILE} · 参考范围与启动记录不符")
    elif "scale" in intake or data.get("intakeConfirmed") is not False:
        raise ValueError(f"{INTAKE_FILE} · 请用 init 确认本轮范围，与启动凭据核对")
    return intake


def candidate_list(value):
    if not isinstance(value, list) or not all(isinstance(c, dict) for c in value):
        raise ValueError("candidates · 逐项记录来源、去向和理由")
    by_source = {}
    for candidate in value:
        source = claim(candidate.get("source"), "candidate.source", allow_url=True)
        if source in by_source or candidate.get("use") not in (*LAYOUT, "detail", "skip", "unavailable"):
            raise ValueError(f"candidate {source} · 去向重复或未知")
        claim(candidate.get("why"), "candidate.why")
        by_source[source] = candidate
    return by_source


def selected_note(evidence, candidate):
    key = candidate.get("note")
    if not stable_id(key) or not evidence.notes.get(key):
        raise ValueError("candidate.note · 采用的参考须指向已打开原件的笔记")
    note = evidence.note(key)
    if note["record"]["source"] != candidate["source"]:
        raise ValueError("candidate.source · 须与所选笔记的原件地址一致")
    return note


def component_candidates(evidence, intake):
    data = evidence.ledger.data
    required = set(intake["supplied"])
    policy = evidence.policy or {}
    if policy.get("mode") == "supplied":
        required.update(policy["sources"].values())
    candidates = candidate_list(data.get("referenceCandidates", []))
    notes = []
    for candidate in candidates.values():
        if candidate["use"] in (*LAYOUT, "detail"):
            notes.append(selected_note(evidence, candidate))
    # The existing row decision already records why this one widget was chosen.
    used = set()
    for row in objects(data.get("entries")):
        decision = row.get("takeNote")
        if isinstance(decision, dict) and stable_id(decision.get("id")):
            note = evidence.notes.get(decision["id"])
            if note and isinstance(note.get("source"), str):
                used.add(note["source"])
    missing = required - used - candidates.keys()
    if missing:
        raise ValueError(f"referenceCandidates · 用户指定来源缺少去向：{', '.join(sorted(missing))}")
    return {"candidates": list(candidates.values()), "notes": notes}


def require_text_capture(evidence, path, strings, field):
    proof = evidence.file_fingerprint(path, field)
    try:
        text = evidence.source_text(path)
    except (OSError, UnicodeError) as error:
        raise ValueError(f"{field} · 保存可读的原始搜索结果或屏幕文本") from error
    if not text or any(" ".join(string.split()) not in text for string in strings):
        raise ValueError(f"{field} · 原始记录中找不到查询、来源地址或所述可见标签")
    return proof


def search_paths(study):
    more = study.get("moreSearches", [])
    if not isinstance(more, list):
        raise ValueError("moreSearches · 填写后续实际检索的文件路径数组")
    paths = [study.get("search"), *more]
    if not all(isinstance(p, str) and p.strip() for p in paths) or len(set(paths)) != len(paths):
        raise ValueError("referenceStudies.search · 保存整页名称与任务查询；后续检索可列入 moreSearches")
    return paths


def read_search(evidence, path, provider):
    proof = evidence.file_fingerprint(path, "referenceStudies.search")
    report = json.loads(evidence.files[path][0].read_text(encoding="utf-8"))
    if not isinstance(report, dict) or report.get("provider") != provider:
        raise ValueError("search.provider · 保存本轮指定来源的检索结果")
    claim(report.get("catalog"), "search.catalog", allow_url=True)
    host = claim(report.get("hostQuery"), "search.hostQuery")
    job = claim(report.get("jobQuery"), "search.jobQuery")
    if comparable(host) == comparable(job):
        raise ValueError("search · 分别查宿主名称和主要任务")
    results = report.get("results")
    if not isinstance(results, list) or len(objects(results)) != len(results):
        raise ValueError("search.results · 保存此次查询的实际结果")
    sources = {claim(item.get("source"), "search.results.source", allow_url=True) for item in results}
    files = [proof]
    if provider == "general":
        excerpts = [host, job, *sources]
        if not sources:
            empty = claim(report.get("emptyResult"), "search.emptyResult")
            if comparable(empty) in {comparable(host), comparable(job)}:
                raise ValueError("search.emptyResult · 摘录真实检索空态或访问错误")
            excerpts.append(empty)
        files.append(require_text_capture(evidence, report.get("capture"), excerpts, "search.capture"))
    return report, sources, files


def provider_domain(url):
    host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
    return {"affectui.com": "affectui", "beautifului.dev": "beautifului"}.get(host)


def spatial_note(evidence, candidate, intake, study):
    note = selected_note(evidence, candidate)
    record = note["record"]
    source = candidate["source"]
    provider = provider_domain(source)
    address = urlsplit(source)
    path = address.path.strip("/").split("/")
    files = []
    if provider == "affectui" and (len(path) != 2 or path[0] not in ("screens", "blocks")):
        raise ValueError("layout · affectUI 整页证据须来自官方 Screens 或可比较的 Blocks")
    if provider == "beautifului" and urlsplit(source).fragment in LOCAL_BEAUTIFULUI:
        raise ValueError("layout · Beautiful UI 的局部 demo 可登记 detail，整页另取宿主实拍")
    if candidate["use"] == "first-party":
        if provider:
            raise ValueError("first-party · 请打开目标产品、项目内对照页面或用户指定的整页材料")
        local = address.scheme in ("project", "app", "file") or address.hostname in ("localhost", "127.0.0.1", "::1")
        if source not in intake["supplied"] and not local:
            target = claim(study.get("targetURL"), "first-party.targetURL", allow_url=True)
            if not address.hostname or urlsplit(target).hostname != address.hostname:
                raise ValueError("first-party · 线上原件须与目标产品同站，或来自用户指定材料")
            files.append(require_text_capture(evidence, study.get("beforeText"), [target], "first-party.beforeText"))
    elif intake["provider"] != "general" and provider != intake["provider"]:
        raise ValueError("layout · 使用指定参考库；项目对照页面登记为 first-party")
    if not any(evidence.media_kinds.get(p) == "image" for p in record.get("media", [])):
        raise ValueError(f"{record['id']}.media · 保存原件同时展示多个区域的整页截图")
    regions = record.get("regions")
    if not isinstance(regions, list) or len(regions) < 2 or len(regions) != len(objects(regions)):
        raise ValueError(f"{record['id']}.regions · 定位至少两个相关区域及其可见数据")
    labels, positions = set(), set()
    for region in regions:
        labels.add(claim(region.get("label"), "regions.label"))
        positions.add(comparable(claim(region.get("position"), "regions.position")))
    if min(len(labels), len(positions)) != len(regions):
        raise ValueError("regions · 分别定位同一画面上不同的区域")
    if source not in intake["supplied"] or source not in record["media"]:
        files.append(require_text_capture(evidence, record.get("screenText"), [source, *labels], "screenText"))
    return note, files, labels


def context_keys(data, case):
    surface = claim(case.get("surface"), "index.surface")
    component = None
    if data.get("scope") == "product":
        component = claim(case.get("component"), "index.component")
        plan = data.get("productPlan")
        components = objects(plan.get("components")) if isinstance(plan, dict) else []
        hosts = [h for c in components if c.get("id") == component and isinstance(c.get("hosts"), list)
                 for h in c["hosts"] if isinstance(h, str)]
    else:
        hosts = [c.get("host") for c in objects(data.get("controlPlan"))
                 if isinstance(c.get("cases"), list) and case.get("id") in c["cases"] and isinstance(c.get("host"), str)]
    if not hosts:
        raise ValueError(f"{surface} · 先在宿主计划中登记要打开的界面")
    return [(component, h, surface) for h in sorted(set(hosts))]


def study_key(study):
    component = study.get("component")
    if component is not None:
        claim(component, "study.component")
    return (component, claim(study.get("host"), "study.host"), claim(study.get("surface"), "study.surface"))


def action_count(value):
    if type(value) is not int or value < 0:
        raise ValueError("actions · 填写看到答案前的操作次数，首屏为 0")
    return value


class ReferenceFit:
    def __init__(self, evidence, intake):
        self.evidence = evidence
        self.data = evidence.ledger.data
        self.intake = intake
        self.studies = objects(self.data.get("referenceStudies"))
        self.cache = {}

    def study(self, context):
        matches = [s for s in self.studies if study_key(s) == context]
        if len(matches) != 1:
            raise ValueError(f"referenceStudies · 为 {' / '.join(filter(None, context))} 登记一份整页研究")
        return matches[0]

    def snapshot(self, case):
        if self.intake["scale"] == "component":
            return {"intake": self.intake, **component_candidates(self.evidence, self.intake)}
        snapshots = []
        for context in context_keys(self.data, case):
            if context not in self.cache:
                self.cache[context] = self.inspect(self.study(context))
            snapshots.append(self.cache[context])
        return {"intake": self.intake, "studies": snapshots}

    def inspect(self, study):
        evidence = self.evidence
        candidates = candidate_list(study.get("candidates"))
        searches = [read_search(evidence, path, self.intake["provider"]) for path in search_paths(study)]
        report = searches[0][0]
        found = set().union(*(sources for _, sources, _ in searches))
        files = [file for _, _, proof in searches for file in proof]
        missing = found - candidates.keys()
        if missing:
            raise ValueError(f"candidates · 搜索结果缺少去向：{', '.join(sorted(missing))}")
        required = set(self.intake["supplied"])
        policy = evidence.policy or {}
        if policy.get("mode") == "supplied":
            required.update(policy["sources"].values())
        considered = set()
        for other in self.studies:
            for candidate in objects(other.get("candidates")):
                if isinstance(candidate.get("source"), str) and candidate["source"] in required:
                    considered.update(candidate_list([candidate]))
        if required - considered:
            raise ValueError(f"candidates · 指定来源缺少去向：{', '.join(sorted(required - considered))}")
        notes, landmarks = [], {}
        for candidate in candidates.values():
            use = candidate["use"]
            if use in LAYOUT:
                if use == "layout" and candidate["source"] not in found | set(self.intake["supplied"]):
                    raise ValueError("layout · 请保存发现该原件的检索结果或在启动时登记用户资料")
                note, proof, labels = spatial_note(evidence, candidate, self.intake, study)
                notes.append(note)
                files.extend(proof)
                landmarks[candidate["note"]] = labels
            elif use == "detail":
                notes.append(selected_note(evidence, candidate))
        if not landmarks:
            raise ValueError("referenceStudies · 屏幕、模块和产品需要同尺度的 layout 或 first-party 整页实拍")
        files.append(evidence.file_fingerprint(study.get("before"), "study.before", media=True, kind="image"))
        claim(study.get("translation"), "study.translation")
        questions = objects(study.get("questions"))
        if not questions or questions != study["questions"]:
            raise ValueError("study.questions · 记录原页面可回答的重要问题及其实际位置")
        seen = set()
        for question in questions:
            key, note, region = question.get("id"), question.get("note"), question.get("region")
            if not stable_id(key) or key in seen:
                raise ValueError("questions.id · 每个问题需要唯一 ID")
            seen.add(key)
            if not stable_id(note) or not isinstance(region, str) or region not in landmarks.get(note, ()):
                raise ValueError("questions.region · 指向本宿主已选整页原件中实际可见的数据区域")
            texts = [claim(question.get(k), "questions." + k) for k in ("question", "before", "prediction")]
            if len(set(map(comparable, texts))) != 3:
                raise ValueError("questions · 分别写用户问题、改前可见的答案和改后可验证的预测")
            action_count(question.get("actions"))
        return {"study": {k: v for k, v in study.items() if k != "review"}, "notes": notes, "files": files,
                "query": [comparable(report["hostQuery"]), comparable(report["jobQuery"])]}

    def finish(self):
        if self.intake["scale"] == "component":
            component_candidates(self.evidence, self.intake)
            return
        expected = {}
        for case in objects(self.data.get("index")):
            for context in context_keys(self.data, case):
                expected.setdefault(context, set()).add(claim(case.get("id"), "index.id"))
        if not expected or len(self.studies) != len(expected):
            raise ValueError("referenceStudies · 逐项对齐计划中的不同宿主、页面与组件")
        signatures = set()
        searched = {}
        for context, cases in expected.items():
            study = self.study(context)
            if context not in self.cache:
                self.cache[context] = self.inspect(study)
            query = tuple(self.cache[context]["query"])
            target = (context[0], context[2])
            if searched.setdefault(query, target) != target:
                raise ValueError("search · 不同页面须分别按本页名称和主要任务检索")
            signature = (comparable(study["translation"]), tuple(comparable(q["prediction"]) for q in study["questions"]))
            if signature in signatures:
                raise ValueError("referenceStudies · 不同宿主应记录各自的页面改法和可见结果")
            signatures.add(signature)
            rows = [r for r in objects(self.data.get("entries")) if r.get("case") in cases]
            self.review(study, rows)

    def review(self, study, rows):
        review = study.get("review")
        current = {claim(r.get("id"), "entry.id"): r.get("revision") for r in rows}
        if not isinstance(review, dict) or review.get("revisions") != current:
            listed = "、".join(f"{key}={value}" for key, value in list(current.items())[:8])
            more = f" 等 {len(current)} 项" if len(current) > 8 else ""
            raise ValueError(f"{study.get('surface')}.review · 对照当前修订重新打开原件和目标页面；"
                             f"revisions 须列出本页全部条目（含保留项）的修订：{listed}{more}")
        image = self.evidence.file_fingerprint(review.get("image"), "review.image", media=True, kind="image")
        if any(r.get("status") == "accepted" for r in rows):
            before = self.evidence.file_fingerprint(study["before"], "study.before")
            if before["sha256"] == image["sha256"]:
                raise ValueError("review.image · 与改前基线相同，请实拍整合后的结果")
        revisited = review.get("revisited")
        notes = {c["note"] for c in study["candidates"] if c["use"] in LAYOUT}
        if not isinstance(revisited, dict) or notes != revisited.keys():
            raise ValueError("review.revisited · 逐一重开所选整页原件并对照成品")
        for key in notes:
            comparison = claim(revisited[key], "review.revisited")
            if comparable(comparison) in {comparable(study["translation"]), comparable(self.evidence.notes[key]["observation"])}:
                raise ValueError("review.revisited · 记录实拍后的新比较")
        answers = review.get("answers")
        if not isinstance(answers, dict) or answers.keys() != {q["id"] for q in study["questions"]}:
            raise ValueError("review.answers · 在改后画面上逐个找到改前能答的问题")
        for question in study["questions"]:
            result = answers[question["id"]]
            if not isinstance(result, dict):
                raise ValueError("review.answers · 填写答案、画面位置和操作次数")
            claim(result.get("answer"), "review.answer")
            claim(result.get("locator"), "review.locator")
            if action_count(result.get("actions")) > question["actions"]:
                raise ValueError(f"{question['question']} · 旧答案需要更多操作才能找到，须修正后复验")


def provider_studies(ledger, rows, provider, make_report, *, finishing=False):
    """Replay saved catalog queries. Return the official notes used by these hosts."""
    intake = ledger.reference_intake
    if not intake or "scale" not in intake:
        return []
    if intake["provider"] != provider:
        raise ValueError(f"新走查须在 init 指定 --provider {provider}")
    if intake["scale"] == "component":
        candidates = candidate_list(ledger.data.get("referenceCandidates", []))
        return [c for c in candidates.values() if c["use"] in (*LAYOUT, "detail") and provider_domain(c["source"]) == provider]
    from ledger_media import evidence_path
    case_ids = {claim(row.get("case"), "entry.case") for row in rows}
    receipted = {row["case"] for row in rows if finishing and row.get("status") in CHANGED
                 and receipt_path(ledger.root, row).is_file()}
    contexts, locked = set(), set()
    for case in objects(ledger.data.get("index")):
        if case.get("id") in case_ids:
            keys = context_keys(ledger.data, case)
            contexts.update(keys)
            if case["id"] in receipted:
                locked.update(keys)
    official = []
    for study in objects(ledger.data.get("referenceStudies")):
        if study_key(study) not in contexts:
            continue
        # Final receipt validation recomputes the original file hashes. Unrelated
        # additions to the live catalog do not change an already briefed decision.
        for path in ([] if study_key(study) in locked else search_paths(study)):
            report = json.loads(evidence_path(ledger.root, path).read_text(encoding="utf-8"))
            if not isinstance(report, dict):
                raise ValueError("search · 读取本轮官方目录查询结果失败")
            host, job = (claim(report.get(k), "search." + k) for k in ("hostQuery", "jobQuery"))
            if report != make_report(host, job):
                raise ValueError("search · 与当前官方目录、权限下的查询结果不符，重新运行 find --job … --save … 并预检")
        for candidate in candidate_list(study.get("candidates")).values():
            if candidate["use"] in ("layout", "detail") and provider_domain(candidate["source"]) == provider:
                official.append(candidate)
    return official
