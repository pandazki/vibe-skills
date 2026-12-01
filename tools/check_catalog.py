"""Verify that both marketplaces publish the same installable local skills."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    claude = load(ROOT / ".claude-plugin/marketplace.json")
    codex = load(ROOT / ".agents/plugins/marketplace.json")
    assert claude["name"] == codex["name"]
    claude_paths = {row["name"]: row["source"] for row in claude["plugins"]}
    codex_paths = {row["name"]: row["source"]["path"] for row in codex["plugins"]}
    assert claude_paths == codex_paths
    assert all(row["source"]["source"] == "local" for row in codex["plugins"])
    for name, path in claude_paths.items():
        plugin = (ROOT / path).resolve()
        assert plugin.is_relative_to(ROOT) and path.startswith("./"), path
        portable = load(plugin / "plugin.json")
        native = load(plugin / ".claude-plugin/plugin.json")
        assert portable["name"] == native["name"] == name
        assert portable["version"] == native["version"], name
        assert portable["description"] == native["description"], name
        skills = sorted((plugin / "skills").glob("*/SKILL.md"))
        assert skills, name
        for skill in skills:
            sections = skill.read_text(encoding="utf-8").split("---", 2)
            assert len(sections) == 3 and not sections[0], skill
            assert re.search(r"^name: " + re.escape(skill.parent.name) + r"$", sections[1], re.M), skill
            assert re.search(r"^description: \S", sections[1], re.M), skill
            print(f"{name}/{skill.parent.name}")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    links = re.findall(r"!?\[[^\]]*\]\(([^)]+)\)", readme)
    for attr in re.findall(r'<(?:img|source)\b[^>]*?\b(?:src|srcset)="([^"]+)"', readme):
        links.extend(candidate.strip().split()[0] for candidate in attr.split(",") if candidate.strip())
    for link in links:
        if "://" not in link and not link.startswith("#"):
            assert (ROOT / link.split("#", 1)[0]).exists(), link


if __name__ == "__main__":
    main()
