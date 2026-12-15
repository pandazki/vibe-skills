"""The same Walk can stop at a read-only review or inform a later change."""
import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/bruh-take-notes/scripts"))
from ledger import Ledger, run
from ledger_walk import replay_issues
from test_note_gate import png


class WalkTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = self.root / "audit.json"
        self.invoke("init")
        self.data = json.loads(self.path.read_text())
        for i in range(2):
            (self.root / f"{i}.png").write_bytes(png(i))
        self.start = dict(id="open", action="Open", before=dict(
            result="3 available", basis="observed", image="0.png"))
        self.retry = dict(id="retry", action="Retry", before=dict(
            basis="unknown", result="Cannot check", locator="No test account"))
        self.walk = dict(id="save", title="Save <script>", intent="Save a draft", context="Test",
                         build="v1", steps=[self.start],
                         branches=[{"from": "open", "title": "Timeout", "steps": [self.retry]}])
        self.data["walks"] = [self.walk]

    def invoke(self, command, *args, **kwargs):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return run(command, self.root, *args, **kwargs)

    def validate(self):
        ledger = Ledger(self.root, self.data)
        ledger.validate()
        return " ".join(ledger.errors)

    def test_standalone_and_resume(self):
        self.path.write_text(json.dumps(self.data))
        original = self.path.read_bytes()
        self.assertEqual(self.invoke("walk"), 0)
        self.assertEqual(self.path.read_bytes(), original)
        report = (self.root / "index.html").read_text()
        self.assertIn("Save &lt;script&gt;", report)
        self.assertIn('id="walk-save.retry"', report)
        self.assertIn("No test account", report)
        self.assertNotIn("终验通过", report)
        self.assertNotIn('id="entries"', report)
        with self.assertRaises(ValueError):
            self.invoke("finish")
        self.invoke("init", "interaction", target="Draft", mode="refine", scale="component")
        self.assertEqual(json.loads(self.path.read_text())["walks"], [self.walk])
        self.assertEqual(self.invoke("render"), 0)
        report = (self.root / "index.html").read_text()
        self.assertLess(report.index('id="walks"'), report.index('id="overview"'))
        self.assertEqual(self.invoke("finish"), 1)

    def test_invalid_walk_stops_before_receipt(self):
        self.walk.pop("build")
        self.path.write_text(json.dumps(self.data))
        self.invoke("init", "interaction", target="Draft", mode="refine", scale="component")
        with contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(run("brief", self.root, key="save"), 1)
        self.assertIn("walks[1].build", errors.getvalue())
        self.assertFalse((self.root / "preflight").exists())

    def test_no_fabricated_media_or_dangling_branches(self):
        self.assertFalse(self.validate())
        self.retry["before"]["image"] = "0.png"
        self.assertIn("只有实际走到", self.validate())
        self.retry["before"].pop("image")
        self.retry["before"].pop("locator")
        self.assertIn("locator", self.validate())
        self.walk["branches"][0]["from"] = "retry"
        self.assertIn("from", self.validate())
        self.retry["id"] = "open"
        self.assertIn("ID 重复", self.validate())

    def test_missing_and_aliased_media(self):
        self.start["before"]["image"] = "../0.png"
        self.assertIn("路径", self.validate())
        self.start["before"]["image"] = "0.png"
        self.start["after"] = dict(self.start["before"], image="./0.png")
        self.assertIn("重新采集", self.validate())
        self.assertIn("afterBuild", self.validate())

    def test_replay_covers_the_linked_decision_and_all_paths(self):
        self.start.update(entries=["edit"], case="draft")
        self.assertIn("未知条目", self.validate())
        self.assertIn("清单项", self.validate())
        self.data.update(index=[dict(id="draft", surface="Editor", state="New")],
                         entries=[dict(id="edit", case="draft", revision=1, status="open", title="Save")],
                         stories=[dict(id="done", title="Saving", result="open", entries=["edit"])])
        self.walk.update(story="done", afterBuild="v2")
        self.assertFalse(self.validate())
        self.assertEqual(len(list(replay_issues(self.data))), 2)
        self.start["after"] = dict(basis="observed", image="1.png", result="Saved")
        self.retry["after"] = self.retry["before"].copy()
        self.assertIn("retry", next(replay_issues(self.data)))
        self.retry["after"] = dict(self.start["after"])
        self.assertFalse(self.validate())
        self.assertFalse(list(replay_issues(self.data)))
        self.data["stories"][0]["entries"].clear()
        self.assertIn("story", next(replay_issues(self.data)))

    def test_invalid_input_still_renders_diagnostics(self):
        self.retry.update(before=[], after=7, entries=[{}])
        self.path.write_text(json.dumps(self.data))
        self.assertEqual(self.invoke("walk"), 1)
        self.assertIn("记录动作后的结果", (self.root / "index.html").read_text())


if __name__ == "__main__":
    unittest.main()
