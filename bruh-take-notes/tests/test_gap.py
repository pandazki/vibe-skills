"""Synthetic probe results check that the gap is listed from measurements, not from memory."""

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/bruh-take-notes/scripts"
sys.path.insert(0, str(SCRIPTS))
import gap
from ledger import run


def part(x, y, width=80, height=32, **style):
    values = dict(matches=1, label="", x=x, y=y, width=width, height=height, fontFamily="Georgia", fontSize="16px",
                  fontWeight="400", lineHeight="normal", letterSpacing="normal", textAlign="start",
                  color="rgb(32, 56, 80)", background="rgba(0, 0, 0, 0)", borderStyle="none", borderWidth="0px",
                  borderColor="-", radius="0px", shadow="none", paddingTop="8px", paddingRight="16px",
                  paddingBottom="8px", paddingLeft="16px", rowGap="normal", columnGap="normal")
    values.update(style)
    return values


def probe(**parts):
    return {"schema": 1, "url": "file:///fixture.html", "viewport": [1000, 690], "frame": "main", "parts": parts}


def dialog(**changes):
    parts = dict(panel=part(0, 0, 400, 200), title=part(16, 16, 200, 28), cancel=part(200, 150), confirm=part(296, 150))
    parts.update(changes)
    return probe(**parts)


class GapTests(unittest.TestCase):
    def differences(self, host, groups=gap.DEFAULT, tolerance=0.5):
        _, found, _ = gap.compare(dialog(), host, groups, tolerance)
        return {(row["part"], row["property"]): (row["reference"], row["host"]) for row in found}

    def test_only_visible_differences_are_listed(self):
        self.assertEqual(self.differences(dialog()), {})
        host = dialog(confirm=part(292, 150, paddingLeft="12px", borderWidth="3px", fontSize="16.3px"),
                      title=part(16, 16, 240, 28))
        self.assertEqual(self.differences(host), {("confirm", "paddingLeft"): ("16px", "12px"),
                                                   ("cancel→confirm", "间距"): ("16px", "12px")})
        self.assertEqual(self.differences(host, ("size",)), {("title", "width"): ("200px", "240px")})
        self.assertNotIn(("cancel→confirm", "间距"), self.differences(host, tolerance=4))
        ruled = dialog(confirm=part(296, 150, borderStyle="none none solid none", borderWidth="0px 0px 1px",
                                    borderColor="- - rgb(32, 56, 80) -"))
        self.assertEqual(set(self.differences(ruled)),
                         {("confirm", "borderStyle"), ("confirm", "borderWidth"), ("confirm", "borderColor")})
        _, sliced, _ = gap.compare(dialog(), host, gap.DEFAULT, 0.5, {"title", "cancel"})
        self.assertEqual(sliced, [])

    def test_order_and_missing_parts_are_differences_too(self):
        swapped = dialog(cancel=part(296, 150), confirm=part(200, 150))
        self.assertEqual(self.differences(swapped)[("整体", "阅读顺序")], ("title / cancel、confirm", "title / confirm、cancel"))
        stacked = dialog(cancel=part(16, 110), confirm=part(16, 150))
        self.assertIn(("整体", "阅读顺序"), self.differences(stacked))
        hidden = dialog(confirm={"matches": 0}, help={"matches": 0})
        target = dialog(help={"matches": 0})
        shared, found, absent = gap.compare(target, hidden, gap.DEFAULT, 0.5)
        self.assertEqual((shared, absent), (["panel", "title", "cancel"], ["help"]))
        self.assertEqual([(row["part"], row["property"], row["reference"], row["host"]) for row in found],
                         [("confirm", "可见", "有", "无")])

    def test_saved_comparison_appears_under_the_capture_it_measured(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        (root / "target.json").write_text(json.dumps(dialog()))
        (root / "host.json").write_text(json.dumps(dialog(confirm=part(292, 150, paddingLeft="12px"))))
        (root / "after.json").write_text(json.dumps(dialog()))
        output = io.StringIO()

        def measure(host, saved, *extra):
            argv = ["gap.py", str(root / "target.json"), str(root / host), "--save", str(root / saved), *extra]
            with patch.object(sys, "argv", argv), contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                return gap.main()

        self.assertEqual(measure("host.json", "measured/before.json"), 0)
        self.assertIn("共 2 处不同", output.getvalue())
        self.assertEqual(measure("host.json", "measured/before.json"), 1)
        self.assertEqual(measure("after.json", "measured/after.json"), 0)
        self.assertEqual(measure("after.json", "measured/typo.json", "--only", "colour"), 1)
        row = dict(id="dialog", case="export", title="Align the export dialog", status="open", revision=1,
                   measured={"before": "measured/before.json", "after": "measured/after.json"})
        data = dict(title="Export", index=[dict(id="export", surface="Export dialog", state="Ready")],
                    entries=[row], stories=[])
        (root / "audit.json").write_text(json.dumps(data))
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
            self.assertEqual(run("render", root), 0)
        page = (root / "index.html").read_text()
        self.assertIn("探针量出 2 处差异", page)
        self.assertIn("confirm · paddingLeft · 对象 16px · 现状 12px", page)
        self.assertIn("探针在比较的部件上没有量出差异。", page)
        for wrong in ({"before": "target.json"}, {"during": "measured/before.json"}, {"after": "measured/none.json"}):
            row["measured"] = wrong
            (root / "audit.json").write_text(json.dumps(data))
            with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
                self.assertEqual(run("check", root), 1, wrong)


if __name__ == "__main__":
    unittest.main()
