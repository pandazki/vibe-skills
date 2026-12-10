#!/usr/bin/env python3
"""Look inside the project for the align target before looking anywhere else."""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path


SKIPPED = {".git", "node_modules", "dist", "build", "out", ".next", ".nuxt", ".svelte-kit", "vendor", "target",
           ".venv", "venv", "__pycache__", "coverage", ".cache", ".turbo", "Pods", "DerivedData"}
EXTENSIONS = r"\.(css|scss|less|json|js|cjs|mjs|ts)$"
KINDS = (
    ("规范", re.compile(r"(^|/)(design|style[-_ ]?guide|brand|ui[-_ ]?guidelines?)[^/]*\.(md|mdx|markdown|txt)$"
                       r"|(^|/)design[-_ ]?(system|tokens|docs)?/[^/]+\.(md|mdx)$", re.I)),
    ("token", re.compile(r"(^|/)([\w-]+[-_.])?(tokens?|theme|variables|colors|typography|palette)(\.[\w-]+)*" + EXTENSIONS
                         + r"|(^|/)((design[-_]?)?tokens?|themes?)/([^/]+/)*[^/]+" + EXTENSIONS
                         + r"|(^|/)tailwind\.config\.(js|cjs|mjs|ts)$", re.I)),
    ("示例", re.compile(r"\.stor(y|ies)\.(js|jsx|ts|tsx|mdx|vue|svelte)$", re.I)),
)
READABLE = re.compile(r"\.(md|mdx|markdown|txt|css|scss|less|html?|vue|svelte|astro|jsx?|tsx?|mjs|cjs|json"
                      r"|swift|kt|dart|py|rb|erb|php|xml|ya?ml)$", re.I)
VALUE = r"""["']?(#[0-9a-f]{3,8}\b|\d*\.?\d+(px|rem|em|pt|dp|sp)\b|(rgba?|hsla?|oklch)\()"""
DECLARED = re.compile(r"""^\s*(--[\w-]+\s*:|\$[\w-]+\s*:|["']?[$\w.-]+["']?\s*:\s*""" + VALUE + ")", re.I)
SIZE_LIMIT = 400_000
STANDARDS_EACH = 2


def words(phrase):
    return [word for word in re.split(r"[\s,，、/|]+", phrase.lower()) if len(word) > 1 or not word.isascii()]


def listed_files(root):
    try:
        listed = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
                                capture_output=True, check=True, timeout=30).stdout.decode("utf-8", "replace").split("\0")
    except (OSError, subprocess.SubprocessError):
        listed = []
    # Git also lists nothing for a project kept in a folder an outer repository ignores. Its files are still the project.
    if not any(listed):
        listed = []
        for folder, folders, names in os.walk(root):
            folders[:] = sorted(name for name in folders if name not in SKIPPED)
            listed.extend(Path(folder, name).relative_to(root).as_posix() for name in sorted(names))
    return sorted(name for name in listed
                  if name and not SKIPPED.intersection(Path(name).parts) and (root / name).is_file())


def walkthroughs(root, listed, skip):
    """Find earlier walkthrough ledgers kept in the project, with how many rows each one closed."""
    found = {}
    for name in listed:
        folder = Path(name).parent
        if Path(name).name != "audit.json" or folder == Path(".") or (skip and (root / folder).resolve().is_relative_to(skip)):
            continue
        try:
            data = json.loads((root / name).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict) and isinstance(data.get("entries"), list) and isinstance(data.get("index"), list):
            states = [row.get("status") for row in data["entries"] if isinstance(row, dict)]
            title = data.get("title") if isinstance(data.get("title"), str) else ""
            found[folder] = f"{title} · 已验收 {states.count('accepted')} · 保留 {states.count('keep')}"
    return found


def project_files(root, listed, ledgers, skip, excluded):
    # A walkthrough kept inside the project describes one run; it is not the project's standard.
    for name in listed:
        path = root / name
        inside = {Path(name), *Path(name).parents}
        if (not ledgers.intersection(inside) and not excluded.intersection(inside)
                and not (skip and path.resolve().is_relative_to(skip))):
            yield name, path


def read(path):
    try:
        if not READABLE.search(path.name) or path.stat().st_size > SIZE_LIMIT:
            return []
        return path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return []


def search(root, host, job, *, skip=None, limit=8, exclude=()):
    """Return the project's own standards plus the files that mention this surface or job."""
    excluded = {Path(os.path.normpath(name)) for name in exclude}
    surface, task = words(host), words(job or "")
    listed = listed_files(root)
    earlier = walkthroughs(root, listed, skip)
    scanned, standards, related = 0, {kind: [] for kind, _ in KINDS[:2]}, []
    for name, path in project_files(root, listed, set(earlier), skip, excluded):
        scanned += 1
        kind = next((label for label, pattern in KINDS if pattern.search(name)), None)
        lines = read(path)
        lowered = [line.lower() for line in lines]
        def mentions(terms):
            return sum(min(sum(word in line for line in lowered), 5) for word in terms)

        def first(test):
            return next((index for index, line in enumerate(lines) if test(line)), None)

        # Task words alone are too common in code ("export", "save"), so the surface has to appear too.
        # A file that cannot be read as text counts only when its own name says what it shows.
        label = name.lower() if READABLE.search(name) else Path(name).name.lower()
        named = sum(word in label for word in surface)
        about = mentions(surface)
        score = named * 10 + about + mentions(task) if named or about else 0
        declared = sum(bool(DECLARED.match(line)) for line in lines) if kind == "token" else 0
        if kind == "token" and not declared and not named:
            kind = None
        hit = first(lambda line: any(word in line.lower() for word in surface))
        if hit is None and kind:
            hit = first(lambda line: bool(DECLARED.match(line)) or line.startswith("#"))
        if hit is None and lines and (kind or score):
            hit = 0
        row = {"source": f"project://{name}", "name": name, "kind": kind or "命中", "score": score,
               "declared": declared, "line": f"L{hit + 1}: {lines[hit].strip()[:120]}" if hit is not None else ""}
        if kind in standards:
            standards[kind].append(row)
        elif row["score"]:
            related.append(row)
    chosen = []
    for kind, found in standards.items():
        found.sort(key=lambda row: (-row["score"], -row["declared"], len(row["name"]), row["name"]))
        chosen.extend(found[:STANDARDS_EACH])
        related.extend(row for row in found[STANDARDS_EACH:] if row["score"])
    related.sort(key=lambda row: (row["kind"] != "示例", -row["score"], row["name"]))
    results = (chosen + related)[:limit]
    return results, scanned, max(0, len(chosen) + len(related) - limit), earlier


def save(audit, name, root, host, job, results, lines):
    if not job or not job.strip():
        raise ValueError("--audit 需要 --job，分别搜索宿主名称和主要任务。")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name):
        raise ValueError("--name 使用字母、数字、- 和 _")
    folder = audit / "discovery"
    folder.mkdir(parents=True, exist_ok=True)
    report = {"provider": "general", "catalog": f"project://{root.name}", "hostQuery": host, "jobQuery": job,
              "results": [{key: row[key] for key in ("source", "name", "kind")} for row in results],
              "capture": f"discovery/{name}.txt"}
    if not results:
        report["emptyResult"] = lines[-1]
    capture, record = folder / f"{name}.txt", folder / f"{name}.json"
    if capture.exists() or record.exists():
        raise ValueError(f"discovery/{name} 已有检索记录；换一个 --name 保存这次查询")
    capture.write_text("\n".join(lines) + "\n", encoding="utf-8")
    with record.open("x", encoding="utf-8") as output:
        json.dump(report, output, ensure_ascii=False, indent=2)
        output.write("\n")
    return f"discovery/{name}.json"


def main():
    parser = argparse.ArgumentParser(description="没给参考时，先在项目里找对齐对象：规范、token、组件示例和提到这个界面的文件")
    parser.add_argument("project", type=Path, metavar="项目目录")
    parser.add_argument("host", metavar="宿主名称", help="界面的短名词，例如 dialog、settings")
    parser.add_argument("--job", help="用户在这个界面上的主要任务，例如 \"export report\"")
    parser.add_argument("--audit", type=Path, metavar="走查目录", help="把这次检索存进走查目录的 discovery/")
    parser.add_argument("--name", default="project", help="保存用的文件名，同一目录每次查询各用一个")
    parser.add_argument("--limit", type=int, default=8, help="最多列出的结果数；每一项都要在候选里写去向")
    parser.add_argument("--exclude", action="append", default=[], metavar="路径",
                        help="要改的界面自己的文件或目录（相对项目目录），它不是自己的对齐对象；可重复")
    args = parser.parse_args()
    try:
        root = args.project.resolve()
        if not root.is_dir() or args.limit < 1 or not words(args.host):
            raise ValueError("给出存在的项目目录、宿主名称和大于零的 --limit")
        audit = args.audit.resolve() if args.audit else None
        results, scanned, more, earlier = search(root, args.host, args.job, skip=audit, limit=args.limit,
                                                  exclude=args.exclude)
        lines = [f"项目内检索 project://{root.name}", f"查询：{args.host} | {args.job or ''}", f"扫描 {scanned} 个文件"]
        lines += [f"{row['kind']}\t{row['source']}\t{row['line']}" for row in results]
        if not results:
            lines.append("项目里没有找到规范、token、组件示例或提到这个界面的文件。")
        saved = save(audit, args.name, root, args.host, args.job, results, lines) if audit else None
        lines += [f"之前的走查\tproject://{folder.as_posix()}\t{summary}" for folder, summary in sorted(earlier.items())]
    except (OSError, ValueError) as error:
        print(f"项目内检索失败 · {error}", file=sys.stderr)
        return 1
    print("\n".join(lines))
    if more:
        print(f"另有 {more} 个文件也提到了查询词；缩小查询或提高 --limit。")
    if earlier:
        print("之前的走查里，用户亲口认可过的条目可以当标杆；验收人不是用户的，先问用户。")
    if saved:
        print(f"已保存 {saved}。把它填进 referenceStudies.search，并为上面每条检索结果写去向。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
