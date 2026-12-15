"""A Walk is an observed task, before any alignment decision. Reuse it on replay."""
from ledger_notes import objects, stable_id

BASIS = {"observed": "实走", "source": "源码", "requirement": "需求", "inferred": "推测", "unknown": "未验证"}


def by_id(data, key):
    return {row["id"]: row for row in objects(data.get(key)) if stable_id(row.get("id"))}


def walk_only(data):
    return bool(data.get("walks")) and data.get("intakeConfirmed") is False and not data.get("entries")


def steps(walk):
    yield from objects(walk.get("steps"))
    for branch in objects(walk.get("branches")):
        yield from objects(branch.get("steps"))


def validate_capture(ledger, capture, loc):
    if not isinstance(capture, dict):
        ledger.error(loc, "记录动作后的结果和依据")
        return
    ledger.text(capture, "result", loc)
    ledger.text(capture, "action", loc, required=False)
    basis = capture.get("basis")
    if not isinstance(basis, str) or basis not in BASIS:
        ledger.error(loc, "basis 使用 " + "、".join(BASIS))
    if basis == "observed":
        ledger.evidence(capture.get("image"), loc + ".image", kind="image")
        if "video" in capture:
            ledger.evidence(capture["video"], loc + ".video", kind="video")
    else:
        ledger.text(capture, "locator", loc)
        if "image" in capture or "video" in capture:
            ledger.error(loc, "只有实际走到的结果可附实拍")


def validate_walks(ledger):
    data = ledger.data
    cases, entries, stories = (by_id(data, key) for key in ("index", "entries", "stories"))
    walk_ids = set()
    for walk, loc in ledger.objects(data, "walks", ""):
        ledger.identify(walk, loc, walk_ids)
        for key in ("title", "intent", "context", "build"):
            ledger.text(walk, key, loc)
        ledger.text(walk, "afterBuild", loc, required=any("after" in s for s in steps(walk)))
        if "story" in walk and (not stable_id(walk["story"]) or walk["story"] not in stories):
            ledger.error(loc, "story 须指向已有用户故事")
        ids = set()
        main = by_id(walk, "steps")
        if not main:
            ledger.error(loc, "从真实入口记录主线 steps")
        for path, pos in [(walk, loc), *ledger.objects(walk, "branches", loc)]:
            if path is not walk:
                ledger.text(path, "title", pos)
                if not stable_id(path.get("from")) or path["from"] not in main:
                    ledger.error(pos, "from 须指向本旅程的主线步骤")
                if not path.get("steps"):
                    ledger.error(pos, "分支须记录动作及其去向")
            for step, at in ledger.objects(path, "steps", pos, required=True):
                ledger.identify(step, at, ids)
                ledger.text(step, "action", at)
                ledger.text(step, "question", at, required=False)
                if "case" in step and (not stable_id(step["case"]) or step["case"] not in cases):
                    ledger.error(at, "case 须指向已登记的清单项")
                for ref in ledger.list(step, "entries", at):
                    if not stable_id(ref) or ref not in entries:
                        ledger.error(at, f"未知条目 {ref}")
                    elif "case" in step and step["case"] != entries[ref].get("case"):
                        ledger.error(at, f"条目 {ref} 不属于本清单项")
                validate_capture(ledger, step.get("before"), at + ".before")
                if "after" in step:
                    validate_capture(ledger, step["after"], at + ".after")
                    if isinstance(step["after"], dict) and isinstance(step.get("before"), dict):
                        for key in ("image", "video"):
                            old, new = step["before"].get(key), step["after"].get(key)
                            if (isinstance(old, str) and old in ledger.media and isinstance(new, str)
                                    and new in ledger.media and (ledger.root / old).samefile(ledger.root / new)):
                                ledger.error(at, f"改后 {key} 须重新采集")


def replay_issues(data):
    """Only an improvement linked to a Walk needs a final replay. An audit can stop at any state."""
    stories = by_id(data, "stories")
    for walk in objects(data.get("walks")):
        name = walk.get("id", "")
        linked = set()
        for step in steps(walk):
            if isinstance(step.get("entries"), list):
                linked.update(ref for ref in step["entries"] if stable_id(ref))
        if not linked and "story" not in walk:
            continue
        story = stories.get(str(walk.get("story")), {})
        if not story or not isinstance(story.get("entries"), list) or not linked.issubset(
                ref for ref in story["entries"] if stable_id(ref)):
            yield f"旅程 {name} · 关联覆盖这些条目的终验故事 story"
        for step in steps(walk):
            capture = step.get("after")
            if not isinstance(capture, dict) or capture.get("basis") != "observed":
                yield f"旅程 {name} · {step.get('id', '')} 未在最新版本实走，补 after 实拍"
