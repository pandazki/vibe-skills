"""Assemble the public Cloudflare site. Offline audits and local previews stay offline."""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".wrangler" / "bruh-site"

# Cloudflare's public site identifier, as in the Web Analytics embed snippet.
BEACON = """<!-- Cloudflare Web Analytics -->
<script>
if (window.top === window && location.hostname === "bruh-take-notes.vibecoding.icu") {
  const beacon = document.createElement("script");
  beacon.src = "https://static.cloudflareinsights.com/beacon.min.js";
  beacon.setAttribute("data-cf-beacon", '{"token":"712ad1b793654fc18621881de99a24b7"}');
  document.head.append(beacon);
}
</script>
<!-- End Cloudflare Web Analytics -->"""


def build():
    # Never include untracked local artifacts, other skills, or raw measurements with local file URLs.
    paths = subprocess.check_output(["git", "ls-files", "-z", "docs"], cwd=ROOT).decode().split("\0")
    if OUT.exists():
        shutil.rmtree(OUT)
    count = 0
    for name in filter(None, paths):
        src = ROOT / name
        rel = src.relative_to(ROOT / "docs")
        if rel.name == ".nojekyll" or rel.parts[:4] in {
            ("demos", "run-activity", "audit", "probes"),
            ("demos", "run-activity", "audit", "measured"),
        }:
            continue
        if src.is_symlink() or not src.is_file():
            raise ValueError(f"Expected a regular file in docs: {rel}")
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.suffix != ".html":
            shutil.copyfile(src, dst)
            continue
        page = src.read_text(encoding="utf-8")
        body, closing, tail = page.rpartition("</body>")
        if not closing or "data-cf-beacon" in page:
            raise ValueError(f"Check analytics placement in {rel}")
        dst.write_text(body + BEACON + "\n" + closing + tail, encoding="utf-8")
        count += 1
    print(f"Built {count} HTML pages with Cloudflare Web Analytics")


if __name__ == "__main__":
    build()
