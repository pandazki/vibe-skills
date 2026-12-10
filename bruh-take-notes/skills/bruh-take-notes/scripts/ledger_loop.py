"""Locate each entry in the align loop: 定 (target) → 量 (gap) → 改 (predict, change) → 评 (re-measure)."""

from ledger_notes import receipt_path


STAGES = ("定", "量", "改", "评")
DONE, BLOCKED = "完成", "受阻"


def text(value):
    return isinstance(value, str) and bool(value.strip())


def has_receipt(root, row):
    if root is None:
        return False
    try:
        return receipt_path(root, row).is_file()
    except ValueError:
        return False


def entry_stage(row, notes, root=None):
    """Return the stage an entry has reached, what it is waiting for, and the step that moves it on.

    The wait is worded for the person reading the page; the step names the fields for whoever does the work.
    """
    status = row.get("status")
    if status == "blocked":
        reason = row.get("blocker") if text(row.get("blocker")) else "记录阻塞原因及下一步。"
        return BLOCKED, reason, reason
    if status in ("accepted", "keep"):
        return DONE, "", ""
    if status == "implemented":
        return "评", "已改完，等回到对象再量一次并验收", "回到对齐对象和改后界面重走预测，协调者填 acceptance"
    decision = row.get("takeNote") if isinstance(row.get("takeNote"), dict) else {}
    alignment = row.get("alignment") if isinstance(row.get("alignment"), dict) else {}
    note = decision.get("id")
    if not isinstance(note, str) or not isinstance(notes.get(note), dict):
        return "定", "还没说清对着什么", "登记对齐对象的笔记并在 takeNote.id 引用；原样保留就写保留依据"
    if not (text(row.get("before")) and text(alignment.get("before"))):
        return "量", "还没量出差距", "留改前实拍，把差距写进 alignment.before"
    if not (text(decision.get("translation")) and text(decision.get("prediction"))):
        return "改", "还没写预测", "写本项目的取舍 translation 和能被推翻的 prediction"
    if not has_receipt(root, row):
        return "改", "预测已写，还没锁定", "运行 brief 锁定本次修订，再动手"
    return "改", "已锁定，等实现", "实现后补 after 和 alignment.after，转为 implemented"


def stage_index(stage):
    """Count the stages already passed; None when the entry is blocked."""
    if stage == BLOCKED:
        return None
    return len(STAGES) if stage == DONE else STAGES.index(stage)
