"""Select affectUI references by task and verify them before shared ledger operations."""

import argparse
import csv
import getpass
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import textwrap
from urllib.request import HTTPRedirectHandler, Request, build_opener, urlopen


SKILL = Path(__file__).resolve().parents[1]
BASE = "https://www.affectui.com"
MCP = BASE + "/api/mcp"
ITEM = re.compile(
    r"^- \[([^\]]+)\]\((https://www\.affectui\.com/"
    r"(?:components|screens|blocks|illustrations|motion)/([a-z0-9-]+))\): (.*?) "
    r"\((Free|Pro), ([^)]+)\)\s*$"
)


def routes():
    with (SKILL / "assets/routes.tsv").open(encoding="utf-8", newline="") as stream:
        return {row["key"]: row for row in csv.DictReader(stream, delimiter="\t")}


def catalog():
    with urlopen(BASE + "/llms.txt", timeout=15) as response:
        lines = response.read().decode("utf-8").splitlines()
    items = {}
    for line in lines:
        match = ITEM.fullmatch(line)
        if match:
            name, url, slug, summary, tier, category = match.groups()
            items[slug] = {"name": name, "url": url, "tier": tier, "category": category, "summary": summary}
    if not any(item["tier"] == "Free" for item in items.values()):
        raise ValueError("官方目录未返回可核实的免费条目，请核对目录格式或连接。")
    return items


def configured_token(client):
    if client == "claude":
        path = Path(os.environ.get("CLAUDE_CONFIG_DIR", str(Path.home()))) / ".claude.json"
        if not path.exists():
            path = Path.home() / ".claude.json"
        config = json.loads(path.read_text(encoding="utf-8")).get("mcpServers", {}).get("affectui", {})
        headers = config.get("headers", {})
        helper = config.get("headersHelper")
    else:
        try:
            import tomllib
        except ImportError:
            try:
                import tomli as tomllib
            except ImportError:
                try:
                    from pip._vendor import tomli as tomllib
                except ImportError:
                    raise ValueError("读取 Codex 配置需要 Python 3.11+ 或 tomli。") from None
        path = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "config.toml"
        config = tomllib.loads(path.read_text(encoding="utf-8")).get("mcp_servers", {}).get("affectui", {})
        if config.get("enabled") is False:
            raise ValueError("Codex 未启用 affectUI MCP。")
        headers = dict(config.get("http_headers") or {})
        for name, env in (config.get("env_http_headers") or {}).items():
            headers[name] = os.environ.get(env, "")
        helper = config.get("http_headers_helper")
    if config.get("url", "").rstrip("/") != MCP:
        raise ValueError("所选客户端未配置官方 affectUI MCP 地址。")
    if config.get("bearer_token_env_var"):
        return os.environ.get(config["bearer_token_env_var"], "")
    if helper:
        result = subprocess.run(shlex.split(helper), capture_output=True, text=True,
                                stdin=subprocess.DEVNULL, timeout=10, check=False)
        if result.returncode:
            raise ValueError("已配置的 affectUI 凭据助手没有返回请求头。")
        headers = json.loads(result.stdout)
    value = next((v for k, v in headers.items() if k.lower() == "authorization"), "")
    value = os.path.expandvars(value)
    prefix, _, token = value.partition(" ")
    return token.strip() if prefix.lower() == "bearer" else ""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def registry_source(slug, token):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    request = Request(f"{BASE}/r/{slug}.json", headers=headers)
    with build_opener(NoRedirect()).open(request, timeout=15) as response:
        payload = json.load(response)
    if payload.get("name") == slug:
        for file in payload.get("files", []):
            if str(file.get("path", "")).endswith(".tsx") and isinstance(file.get("content"), str) and file["content"].strip():
                return file["content"]
    raise ValueError("官方登记处没有返回匹配的组件源文件。")


def verified_token(items, credential):
    if credential == "free":
        return None
    try:
        if credential == "env":
            token = os.environ.get("AFFECTUI_TOKEN", "").strip()
        elif credential == "prompt":
            if not sys.stdin.isatty():
                raise ValueError("需要交互终端才能隐藏输入。")
            token = getpass.getpass("affectUI key: ").strip()
        else:
            token = configured_token(credential)
            if not token:
                raise ValueError("未取得所选客户端的凭据。")
        if token:
            pro = [slug for slug, item in items.items() if item["tier"] == "Pro"]
            if pro:
                slug = "dropzone" if "dropzone" in pro else pro[0]
                registry_source(slug, token)
                return token
    except (OSError, ValueError, subprocess.SubprocessError, AttributeError, TypeError):
        print("Pro 授权未能验证，本次只使用 Free。", file=sys.stderr)
    return None


def check_sources(data, entries, allowed):
    policy = data.get("referencePolicy") or {}
    if policy.get("mode") != "supplied" or not isinstance(policy.get("sources"), dict):
        raise ValueError("请用 referencePolicy.mode=supplied 登记本次选用的官方条目。")
    notes = {note["id"]: note for note in data.get("takeNotes", []) if isinstance(note, dict) and "id" in note}
    for row in entries:
        decision = row.get("takeNote") or {}
        note = notes.get(decision.get("id"), {})
        slug = note.get("sourceId")
        item = allowed.get(slug)
        if (not item or note.get("source") != item["url"]
                or policy["sources"].get(slug) != item["url"]):
            raise ValueError(f"{row.get('id')}：需要本次可用的官方条目，sourceId 用 slug，source 用条目网址。")


def glance(allowed, section=None, category=None):
    groups = {}
    for slug, item in allowed.items():
        area = item["url"].split("/")[-2]
        if section and area != section.casefold():
            continue
        if category and item["category"].casefold() != category.casefold():
            continue
        groups.setdefault(area, {}).setdefault(item["category"], []).append(slug)
    if not groups:
        raise ValueError("当前权限中没有这个分类。运行 glance 查看可用分类。")
    count = sum(len(slugs) for categories in groups.values() for slugs in categories.values())
    print(f"affectUI · {count} 项")
    for area, categories in groups.items():
        print(f"\n{area.capitalize()} · {sum(map(len, categories.values()))}")
        for label, slugs in categories.items():
            print(f"  {label} ({len(slugs)})")
            if category:
                for slug in sorted(slugs):
                    item = allowed[slug]
                    print(f"    {slug} [{item['tier']}]  {item['summary']}  {item['url']}")
            else:
                print(textwrap.fill("  ".join(sorted(slugs)), width=100, initial_indent="    ",
                                    subsequent_indent="    ", break_on_hyphens=False, break_long_words=False))


def run(args):
    if args.command == "routes":
        for key, row in routes().items():
            print(f"{key}\t{row['journey']}")
        return 0
    if args.command in ("brief", "finish"):
        sys.path.insert(0, str(SKILL.parent / "bruh-take-notes/scripts"))
        from ledger import load_ledger, run as run_ledger
        from ledger_intake import require_intake
        root = args.audit.resolve()
        data = load_ledger(root).data
        require_intake(data)
    items = catalog()
    token = verified_token(items, args.credential)
    allowed = {slug: item for slug, item in items.items() if token or item["tier"] == "Free"}
    if args.command == "glance":
        glance(allowed, args.section, args.category)
        return 0
    if args.command == "source":
        item = allowed.get(args.slug)
        if not item:
            raise ValueError("此条目不在当前可用目录中。")
        source = registry_source(args.slug, token if item["tier"] == "Pro" else None)
        with open(args.out, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)) as output:
            output.write(source)
        print(f"已保存参考源码：{args.out}")
        return 0
    if args.command in ("pick", "find"):
        if args.command == "pick":
            route = routes().get(args.topic)
            if not route:
                raise ValueError("未知任务，请用 routes 查看一级索引。")
            print(route["observe"])
            slugs = [slug for slug in route["candidates"].split() if slug in allowed]
        else:
            words = " ".join(args.terms).casefold().split()
            slugs = []
            for slug, item in allowed.items():
                terms = " ".join((slug, item["name"], item["category"], item["url"].split("/")[-2], item["summary"]))
                if all(word in terms.casefold() for word in words):
                    slugs.append(slug)
            slugs.sort(key=lambda slug: sum(word not in slug for word in words))
        if not slugs:
            print("当前范围没有匹配项。换一个动作或英文关键词查找。")
        for slug in slugs[:6]:
            item = allowed[slug]
            print(f"{item['tier']}\t{slug}\t{item['url']}")
        return 0
    entries = data.get("entries", [])
    if args.command == "brief":
        selected = set(args.entries)
        rows = [row for row in entries if row.get("id") in selected]
        if {row.get("id") for row in rows} != selected:
            raise ValueError("brief 包含未知条目。")
        check_sources(data, rows, allowed)
        for row in rows:
            result = run_ledger("brief", root, key=row["id"])
            if result:
                return result
        return 0
    check_sources(data, [row for row in entries if row.get("status") in ("accepted", "implemented", "keep")], allowed)
    return run_ledger("finish", root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("routes")
    for name in ("glance", "pick", "find", "source", "brief", "finish"):
        sub = commands.add_parser(name)
        sub.add_argument("--credential", choices=("env", "free", "prompt", "claude", "codex"), default="env")
        if name == "glance":
            sub.add_argument("--section", help="Only show this library section, e.g. Components")
            sub.add_argument("--category", help="Expand this category with descriptions and official links")
        elif name == "pick":
            sub.add_argument("topic")
        elif name == "find":
            sub.add_argument("terms", nargs="+")
        elif name == "source":
            sub.add_argument("slug")
            sub.add_argument("--out", type=Path, required=True)
        else:
            sub.add_argument("audit", type=Path)
            if name == "brief":
                sub.add_argument("entries", nargs="+")
    try:
        return run(parser.parse_args())
    except (OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
