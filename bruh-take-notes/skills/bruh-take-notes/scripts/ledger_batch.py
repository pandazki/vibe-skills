"""Bounded single-coordinator edits. The source of truth remains audit.json."""
from ledger_intake import require_intake

from contextlib import contextmanager

import hashlib
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile


SECTIONS = ("walks", "coverageSources", "index", "entries", "stories", "takeNotes", "referenceStudies")


def stamp(record):
    encoded = json.dumps(record, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def select_record(data, section, key):
    for record in data.get(section, []):
        if record.get("id") == key:
            return {"section": section, "base": stamp(record), "record": record}
    raise ValueError(f"{section}/{key} 不存在")


def write_json(path, data):
    with NamedTemporaryFile("w", dir=path.parent, encoding="utf-8", delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.close()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


@contextmanager
def ledger_lock(root):
    lock = root / ".apply.lock"
    try:
        lock.touch(exist_ok=False)
    except FileExistsError as error:
        raise ValueError("另一操作持有 .apply.lock。等待写入完成；若进程异常退出，确认后移除残留锁。") from error
    try:
        yield
    finally:
        lock.unlink()


def apply_batch(root, batch_file, *, validate_transition=None):
    with batch_file.open(encoding="utf-8") as stream:
        edits = json.load(stream)
    if isinstance(edits, dict):
        edits = [edits]
    if not isinstance(edits, list) or not edits:
        raise ValueError("批次文件应含一条或一组 {section, record, base?} 记录")
    # Executor packets are staged separately. Only the coordinator writes the ledger.
    with ledger_lock(root):
        path = root / "audit.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        require_intake(data)
        positions = {}
        submitted = set()
        for edit in edits:
            if not isinstance(edit, dict) or edit.get("section") not in SECTIONS:
                raise ValueError(f"section 选自 {', '.join(SECTIONS)}")
            section, record = edit["section"], edit.get("record")
            if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not record["id"].strip():
                raise ValueError("record 必须有稳定 ID")
            records = data.setdefault(section, [])
            if section not in positions:
                positions[section] = {r["id"]: i for i, r in enumerate(records)}
            by_id = positions[section]
            key = record["id"]
            if section == "entries" and record.get("status") in ("implemented", "accepted", "keep"):
                submitted.add(key)
            if key not in by_id:
                if edit.get("base") is not None:
                    raise ValueError(f"{section}/{key} 原记录已不存在，重新读取")
                by_id[key] = len(records)
                records.append(record)
            elif record != records[by_id[key]]:
                if edit.get("base") != stamp(records[by_id[key]]):
                    raise ValueError(f"{section}/{key} 有新版本，请重新 get；本批次未写入")
                records[by_id[key]] = record
        require_intake(data)
        if submitted and validate_transition:
            validate_transition(data, submitted)
        write_json(path, data)
