#!/usr/bin/env python3
"""Check the lesson's in-page comparison (compare.js) against the skill's gap.py, line for line.

usage: python3 tools/lesson/test_compare.py

Both are run on the probe results the real walkthrough saved. Needs node, or JavaScriptCore's jsc on macOS.
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
GAP = REPO / "bruh-take-notes/skills/bruh-take-notes/scripts/gap.py"
PROBES = REPO / "docs/demos/run-activity/audit/probes"
JSC = Path("/System/Library/Frameworks/JavaScriptCore.framework/Versions/Current/Helpers/jsc")

CASES = [
    ("dashboard-default.json", "runs-default-before.json", None, None),
    ("dashboard-default.json", "runs-default-before.json", "rail,brand,navCurrent,title,subtitle,range", None),
    ("dashboard-default.json", "runs-default-before.json", "metric,metricLabel,metricValue,metricNote", None),
    ("dashboard-default.json", "runs-default-before.json", "listTitle,count,columnHead,toggle", "type,color,shape,space"),
    ("dashboard-default.json", "runs-default-after.json", None, None),
    ("dashboard-range-open.json", "runs-range-open-before.json", None, None),
    ("dashboard-range-open.json", "runs-range-open-after.json", None, None),
    ("dashboard-attention.json", "runs-attention-before.json", "status", None),
    ("dashboard-attention.json", "runs-attention-before.json", "row,rowName,detail,primary", None),
    ("dashboard-attention.json", "runs-attention-after.json", None, None),
    ("dashboard-done.json", "runs-done-before.json", None, None),
    ("dashboard-done.json", "runs-done-after.json", "receipt,undo", "type,color,shape,space,size"),
    # Different states on the two sides: most parts exist on one side only.
    ("dashboard-default.json", "runs-attention-before.json", None, None),
    ("dashboard-done.json", "runs-range-open-after.json", None, None),
]


def python_lines(reference, host, parts, only):
    command = [sys.executable, str(GAP), str(PROBES / reference), str(PROBES / host)]
    if parts:
        command += ["--parts", parts]
    if only:
        command += ["--only", only]
    done = subprocess.run(command, capture_output=True, text=True)
    return [line for line in done.stdout.splitlines() if " · " in line]


def port_lines(reference, host, parts, only):
    arguments = json.dumps([str(HERE / "compare.js"), str(PROBES / reference), str(PROBES / host),
                            only.split(",") if only else None, parts.split(",") if parts else None])
    body = """
const result = gapCompare(reference, host, only || GAP_DEFAULT, 0.5, parts);
for (const gap of result.differences) say(`${gap.part} · ${gap.property} · 对象 ${gap.reference} · 现状 ${gap.host}`);
"""
    if shutil.which("node"):
        driver = (f"const [port, a, b, only, parts] = {arguments};\nconst fs = require('fs');\n"
                  "const { gapCompare, GAP_DEFAULT } = new Function(fs.readFileSync(port, 'utf8') + '; return { gapCompare, GAP_DEFAULT };')();\n"
                  "const reference = JSON.parse(fs.readFileSync(a, 'utf8')), host = JSON.parse(fs.readFileSync(b, 'utf8')), say = console.log;" + body)
        runner = ["node"]
    elif JSC.is_file():
        driver = (f"const [port, a, b, only, parts] = {arguments};\nload(port);\n"
                  "const reference = JSON.parse(readFile(a)), host = JSON.parse(readFile(b)), say = print;" + body)
        runner = [str(JSC)]
    else:
        raise SystemExit("needs node, or jsc on macOS")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as handle:
        handle.write(driver)
    done = subprocess.run(runner + [handle.name], capture_output=True, text=True)
    Path(handle.name).unlink()
    if done.returncode:
        raise SystemExit(f"{runner[0]} failed: {done.stderr}")
    return [line for line in done.stdout.splitlines() if " · " in line]


failed = 0
for reference, host, parts, only in CASES:
    expected, actual = python_lines(reference, host, parts, only), port_lines(reference, host, parts, only)
    ok = expected == actual
    failed += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {reference} vs {host} parts={parts} only={only}: gap.py {len(expected)} · compare.js {len(actual)}")
    if not ok:
        for line in expected:
            if line not in actual:
                print("   only in gap.py:    ", line)
        for line in actual:
            if line not in expected:
                print("   only in compare.js:", line)
raise SystemExit(1 if failed else 0)
