"""Each row reports where it stands in the align loop, in the queue and on the page."""

import contextlib
import io
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/bruh-take-notes/scripts"
sys.path.insert(0, str(SCRIPTS))
from ledger import Ledger, run
from ledger_inventory import next_work
from ledger_loop import entry_stage
from ledger_notes import prepare_note
from test_note_gate import png


class LoopTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "media").mkdir()
        for value, name in enumerate(("before", "after", "reference")):
            (self.root / "media" / f"{name}.png").write_bytes(png(value))
        self.note = {"id": "clear", "sourceId": "docs", "source": "Search reference pattern", "locator": "v2 § Clear",
                     "observation": "The reference returns to typing after activation.",
                     "media": ["media/reference.png"]}
        self.row = {"id": "search", "case": "catalog", "title": "Recover from an empty search",
                    "revision": 1, "status": "open"}
        self.data = {"title": "Catalog", "index": [{"id": "catalog", "surface": "Book catalog", "state": "Missing title"}],
                     "referencePolicy": {"mode": "fallback", "sources": {"docs": "Search reference pattern"}},
                     "takeNotes": [self.note], "entries": [self.row], "stories": []}

    def stage(self):
        stage, _, step = entry_stage(self.row, {"clear": self.note}, self.root)
        return stage, step

    def render(self):
        (self.root / "audit.json").write_text(json.dumps(self.data))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(run("render", self.root), 0)
        return (self.root / "index.html").read_text()

    def test_an_open_row_names_the_step_it_is_waiting_on(self):
        self.assertEqual(self.stage()[0], "定")
        self.row["takeNote"] = {"id": "missing-note"}
        self.assertEqual(self.stage()[0], "定")
        self.row["takeNote"] = {"id": "clear"}
        self.assertEqual(self.stage()[0], "量")
        self.row.update(before="media/before.png", captureOrigin="real-host",
                        alignment={"before": "Tab skips the empty-result area in the current catalog."})
        self.assertEqual(self.stage()[0], "改")
        self.assertIn("prediction", self.stage()[1])
        self.row["takeNote"].update(translation="Put a clear action under the empty catalog result.",
                                    prediction="Enter on Clear will restore three books and focus Search.")
        self.assertIn("brief", self.stage()[1])
        self.assertEqual(prepare_note(Ledger(self.root, self.data), "search"), [])
        self.assertIn("implemented", self.stage()[1])
        self.row["revision"] = 2
        self.assertIn("brief", self.stage()[1])

    def test_closed_and_blocked_rows_leave_the_loop(self):
        self.row["status"] = "implemented"
        self.assertEqual(self.stage()[0], "评")
        for status in ("accepted", "keep"):
            self.row["status"] = status
            self.assertEqual(self.stage(), ("完成", ""))
        self.row.update(status="blocked", blocker="Host unavailable")
        self.assertEqual(self.stage(), ("受阻", "Host unavailable"))
        self.row["takeNote"] = {"id": ["not", "an", "id"]}
        self.row["status"] = "open"
        self.assertEqual(self.stage()[0], "定")

    def test_queue_and_page_point_at_the_same_step(self):
        self.row["takeNote"] = {"id": "clear"}
        def queued():
            lines = [line for line in next_work(self.data, 5, root=self.root) if "search" in line]
            self.assertEqual(len(lines), 1)
            return lines[0]

        self.assertTrue(queued().startswith("实作 · 条目 search · 停在「量」"), queued())
        page = self.render()
        self.assertIn('aria-label="对齐进度：停在量"', page)
        self.assertIn('<li class="done">定</li><li class="now">量</li><li class="todo">改</li>', page)
        self.assertIn("停在「量」：还没量出差距", page)
        self.row["status"] = "implemented"
        self.assertTrue(queued().startswith("复核 · 条目 search · 停在「评」"), queued())

    def test_a_run_without_an_align_target_is_asked_for_one_first(self):
        self.data["referencePolicy"] = {"mode": "undecided", "sources": {}}
        self.assertTrue(next_work(self.data, 5, root=self.root)[0].startswith("定 · 对齐对象还没定"))
        self.data["referencePolicy"]["mode"] = "fallback"
        self.assertFalse(any(line.startswith("定 ·") for line in next_work(self.data, 5, root=self.root)))
        self.assertIn("<dt>对齐对象</dt><dd>用户没指定，本轮选定</dd>", self.render())

    def test_page_opens_with_the_align_target_and_one_line_per_row(self):
        self.row.update(takeNote={"id": "clear", "prediction": "Enter on Clear will restore three books."},
                        before="media/before.png", alignment={"before": "Tab skips the empty-result area."})
        page = self.render()
        self.assertIn("<dt>对齐对象</dt><dd>用户没指定，本轮选定<ul><li>Search reference pattern</li></ul></dd>", page)
        overview = page[page.index('id="overview"'):page.index('id="entries"')]
        for value in ("Search reference pattern · v2 § Clear", "Tab skips the empty-result area.",
                      "Enter on Clear will restore three books.", 'href="#entry-search"'):
            self.assertIn(value, overview)
        self.assertIn("<h4>定 · 对着什么</h4>", page)
        self.assertIn("<strong>差距</strong> Tab skips the empty-result area.", page)
        for field in ("takeNote", "alignment"):
            self.row.pop(field)
        self.row.update(status="keep", after="media/after.png", steps=["Open the catalog"], verdict="The label stays.",
                        referenceExemption="The catalog contract fixes this label.",
                        acceptance={"by": "Reviewer", "revision": 1, "verdict": "Read the label on the live catalog."})
        kept = self.render()
        self.assertIn("<td>不改 · The catalog contract fixes this label.</td>", kept)
        self.assertIn("<dt>保留依据</dt><dd>The catalog contract fixes this label.</dd>", kept)
        self.data["entries"] = []
        self.assertIn("暂无条目。", self.render())

    def test_captures_hold_their_place_before_they_load(self):
        # A capture arriving late must not push the row a reader jumped to out of view.
        self.row.update(before="media/before.png", alignment={"before": "Tab skips the empty-result area."})
        (self.root / "media" / "before.png").write_bytes(png(0).replace(b"\x00\x00\x00\x01\x00\x00\x00\x01", b"\x00\x00\x05\xa0\x00\x00\x03\x84", 1))
        page = self.render()
        self.assertIn('<img loading="lazy" src="media/before.png" width="1440" height="900" alt=', page)
        self.assertIn("figure img,figure video{display:block;width:100%;height:auto;", page)


if __name__ == "__main__":
    unittest.main()
