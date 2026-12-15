"""Prepare a fresh, unlabelled input for one independent agent. Run once per task and version."""
import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
SKILL = Path("bruh-take-notes/skills/bruh-take-notes")


def prepare(case, ref):
    root = Path(tempfile.mkdtemp(prefix="task-")).resolve()
    skill = root / "skill"
    if ref:
        files = subprocess.check_output(["git", "ls-tree", "-r", "--name-only", ref, "--", str(SKILL)],
                                        cwd=PLUGIN.parent).decode().splitlines()
        for name in files:
            dest = skill / Path(name).relative_to(SKILL)
            dest.parent.mkdir(exist_ok=True, parents=True)
            dest.write_bytes(subprocess.check_output(["git", "show", f"{ref}:{name}"], cwd=PLUGIN.parent))
    else:
        shutil.copytree(PLUGIN.parent / SKILL, skill, ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    # The general reference library is allowed. Strip case-specific answers, including worked JSON.
    (skill / "references/ledger-example.md").write_text("字段见 take-note.md。\n")
    for path in skill.rglob("*.md"):
        text = path.read_text()
        if path.name == "take-note.md":
            text = re.sub(r"```json\n.*?\n```", "", text, flags=re.S)
        text = re.sub("「按 Enter 后三本书恢复，焦点回到搜索框」", "「关闭偏好面板后焦点回到原按钮」", text)
        if path.name == "project-standard.md":
            text = re.sub(r"^.*docs/demos/run-activity/.*$", "", text, flags=re.M)
        if re.search("run-activity|49177|月亮|铅蓝|书店|三本书|潮汐图谱|冬日笔记|bookshop", text):
            raise ValueError(f"Inspect example leakage in {path}")
        path.write_text(text)
    if case == "search":
        shutil.copyfile(PLUGIN / "examples/bookshop/original.html", root / "index.html")
    elif case == "retry":
        demos = PLUGIN.parent / "docs/demos"
        shutil.copyfile(demos / "run-activity/before.html", root / "index.html")
        shutil.copyfile(demos / "dashboard/after.html", root / "dashboard.html")
    else:
        text = (PLUGIN / "evals/reading-list.html").read_text()
        text = re.sub(r"  const reference = .*?;\n", "", text)
        text = re.sub('reference \\? "[^"]+" : ', "", text)
        text = text.replace("if (!reference) {", "{")
        assert "reference" not in text and "切到可编辑" not in text
        (root / "index.html").write_text(text)
    print(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("search", "shelf", "retry"))
    parser.add_argument("--ref", help="Git revision. Omit for the working tree.")
    args = parser.parse_args()
    prepare(args.case, args.ref)
