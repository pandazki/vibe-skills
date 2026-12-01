"""Synthetic files verify the reference gate without claiming design evidence."""

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
import zlib


SCRIPTS = Path(__file__).resolve().parents[1] / "skills/bruh-take-notes/scripts"
sys.path.insert(0, str(SCRIPTS))
from ledger import Ledger
from ledger_notes import note_issues, prepare_note


def png(value):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes([0, value]))) + chunk(b"IEND", b""))


class NoteGateTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        (self.root / "media").mkdir()
        for value, name in enumerate(("before", "after", "reference")):
            (self.root / "media" / f"{name}.png").write_bytes(png(value))
        self.source = self.root / "reference.md"
        self.source.write_text("# Search clear behavior\nKeep the search field focused after clearing.\n", encoding="utf-8")
        self.row = {"id": "search", "case": "catalog", "revision": 1, "status": "open",
                    "captureOrigin": "real-host", "before": "media/before.png",
                    "alignment": {"before": "Tab skips the empty-result area in the current catalog."},
                    "takeNote": {"id": "search-reference", "mode": "borrow",
                                 "translation": "Put a clear action under the empty catalog result.",
                                 "prediction": "Enter on Clear will restore three books and focus Search."}}
        self.note = {"id": "search-reference", "sourceId": "search-docs", "source": "Search reference pattern", "locator": "v2 § Clear",
                     "observation": "The reference returns to typing after activation.",
                     "media": ["media/reference.png"], "excerpt": "Keep the search field focused after clearing.",
                     "sourceFile": "reference.md"}
        self.data = {"index": [{"id": "catalog", "surface": "Book catalog", "state": "Missing title"}],
                     "referencePolicy": {"mode": "fallback", "sources": {"search-docs": "Search reference pattern"}},
                     "takeNotes": [self.note], "entries": [self.row]}
        self.ledger = Ledger(self.root, self.data)
        self.receipt = self.root / "preflight/search/1.json"

    def accepted(self):
        self.row.update(status="accepted", after="media/after.png",
                        acceptance={"by": "Reviewer", "revision": 1,
                                    "verdict": "Replayed on the narrow catalog. Focus rings on Search and the three rows return."})
        self.row["alignment"]["after"] = ("As in the reference, clearing returns to the input. The catalog places "
                                          "the clear action in its empty state only.")

    def test_receipt_is_idempotent_and_binds_each_revision(self):
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        original = self.receipt.read_bytes()
        timestamp = self.receipt.stat().st_mtime_ns
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.assertEqual(self.receipt.read_bytes(), original)
        self.assertEqual(self.receipt.stat().st_mtime_ns, timestamp)
        receipt = json.loads(original)
        self.assertEqual((receipt["entry"], receipt["revision"]), ("search", 1))
        self.assertIn("sha256", receipt["baseline"])
        self.accepted()
        self.assertEqual(note_issues(self.ledger, finishing=True), [])
        other = dict(self.row, id="other-search")
        self.data["entries"].append(other)
        self.assertTrue(any("other-search" in issue and "缺少" in issue for issue in note_issues(self.ledger)))
        self.data["entries"].pop()
        self.row["revision"] = 2
        self.assertTrue(any("当前版本缺少" in issue for issue in note_issues(self.ledger)))
        self.assertTrue(prepare_note(self.ledger, "search"))
        self.assertFalse((self.receipt.parent / "2.json").exists())

    def test_preflight_locks_reachable_control_contexts_for_its_own_case(self):
        self.data["controlProtocol"] = 1
        self.assertIn("controlPlan", " ".join(prepare_note(self.ledger, "search")))
        context = dict(host="Phone", entry="Catalog search", cases=["catalog"])
        self.data["controlPlan"] = [context]
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.accepted()
        self.data["controlPlan"].append(dict(host="Desktop", entry="Edit search", cases=["catalog"]))
        self.assertIn("回执与当前", " ".join(note_issues(self.ledger, finishing=True)))

    def test_preflight_rejects_link_only_draft_and_invalid_baseline(self):
        del self.note["media"]
        self.note["excerpt"] = "https://example.test/search"
        self.assertEqual(note_issues(self.ledger), [])
        self.assertTrue(any("excerpt" in issue for issue in prepare_note(self.ledger, "search")))
        self.note.pop("excerpt")
        self.assertTrue(any("原文摘录" in issue for issue in prepare_note(self.ledger, "search")))
        self.note["media"] = ["media/reference.png"]
        (self.root / self.row["before"]).write_text("image is unavailable", encoding="utf-8")
        self.assertTrue(any("before" in issue for issue in prepare_note(self.ledger, "search")))
        self.assertFalse(self.receipt.exists())

    def test_supplied_policy_prevents_source_substitution(self):
        policy = self.data.pop("referencePolicy")
        self.assertTrue(any("referencePolicy" in issue for issue in prepare_note(self.ledger, "search")))
        policy["mode"] = "undecided"
        self.data["referencePolicy"] = policy
        self.assertTrue(any("referencePolicy" in issue for issue in prepare_note(self.ledger, "search")))
        policy.update(mode="supplied", sources={"supplied-demo": "User's search recording"})
        self.assertTrue(any("sourceId" in issue for issue in prepare_note(self.ledger, "search")))
        self.note["sourceId"] = "supplied-demo"
        self.assertTrue(any("用户指定" in issue for issue in prepare_note(self.ledger, "search")))
        self.note["source"] = "User's search recording"
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.accepted()
        policy["sources"]["another-source"] = "Separate project contract"
        self.assertEqual(note_issues(self.ledger, finishing=True), [])
        policy["mode"] = "fallback"
        self.assertTrue(any("回执与当前" in issue for issue in note_issues(self.ledger, finishing=True)))

    def test_behavior_claim_needs_video_or_source_excerpt(self):
        self.note["claimType"] = "behavior"
        excerpt = self.note.pop("excerpt")
        self.assertTrue(any("行为观察" in issue for issue in prepare_note(self.ledger, "search")))
        self.note["excerpt"] = excerpt
        del self.note["media"]
        self.assertEqual(prepare_note(self.ledger, "search"), [])

    def test_receipt_detects_changes_to_reference_baseline_and_decision(self):
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.accepted()
        for file in (self.root / "media/reference.png", self.root / "media/before.png", self.source):
            with self.subTest(file=file.name):
                saved = file.read_bytes()
                file.write_bytes(png(9) if file.suffix == ".png" else saved + b"New source revision\n")
                self.assertTrue(any("回执与当前" in issue for issue in note_issues(self.ledger, finishing=True)))
                file.write_bytes(saved)
        self.note["locator"] = "v3 § Clear"
        self.assertTrue(any("回执与当前" in issue for issue in note_issues(self.ledger)))
        self.note["locator"] = "v2 § Clear"
        self.row["takeNote"]["translation"] += " Hide it on mobile."
        self.assertTrue(any("回执与当前" in issue for issue in note_issues(self.ledger)))

    def test_implemented_and_reviewed_rows_cannot_copy_preflight_claims(self):
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.accepted()
        actual = self.row["alignment"]["after"]
        self.row["alignment"]["after"] = "  " + self.row["takeNote"]["prediction"].upper() + "\n"
        self.assertTrue(any("alignment.after" in issue for issue in note_issues(self.ledger)))
        self.row["alignment"]["after"] = actual
        self.row["acceptance"]["verdict"] = self.note["observation"]
        self.assertTrue(any("acceptance.verdict" in issue for issue in note_issues(self.ledger)))
        del self.row["acceptance"]
        self.row["status"] = "implemented"
        self.assertEqual(note_issues(self.ledger), [])

    def test_legacy_remains_readable_and_keep_creates_no_receipt(self):
        self.accepted()
        del self.row["takeNote"]
        del self.data["takeNotes"]
        del self.data["referencePolicy"]
        self.assertEqual(note_issues(self.ledger), [])
        self.assertTrue(note_issues(self.ledger, finishing=True))
        self.row["status"] = "keep"
        self.assertTrue(note_issues(self.ledger, finishing=True))
        self.row["referenceExemption"] = "The existing counter matches the catalog display contract exercised in this row."
        self.assertEqual(note_issues(self.ledger, finishing=True), [])
        self.assertFalse(self.receipt.exists())

    def test_shared_note_requires_case_specific_decisions(self):
        self.data["index"].append({"id": "shelf", "surface": "Saved shelf", "state": "Empty filter"})
        second = deepcopy(self.row)
        second.update(id="shelf-search", case="shelf")
        self.data["entries"].append(second)
        self.assertTrue(any("不同清单项" in issue for issue in prepare_note(self.ledger, "search")))
        second["takeNote"]["prediction"] = "Enter on Clear will restore all twelve saved titles."
        self.assertEqual(prepare_note(self.ledger, "search"), [])
        self.assertEqual(prepare_note(self.ledger, "shelf-search"), [])
        self.accepted()
        second.update(status="implemented", alignment=dict(second["alignment"], after="The saved shelf returned to twelve titles."))
        self.assertEqual(note_issues(self.ledger, finishing=True), [])
        second["takeNote"]["prediction"] = self.row["takeNote"]["prediction"]
        self.assertEqual(sum("不同清单项" in issue for issue in note_issues(self.ledger, finishing=True)), 2)

    def test_brief_rejects_current_after_state_and_unsafe_receipt_paths(self):
        self.row["after"] = "media/after.png"
        self.assertTrue(prepare_note(self.ledger, "search"))
        del self.row["after"]
        self.assertTrue(prepare_note(self.ledger, "../search"))
        outside = TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        (self.root / "preflight").symlink_to(outside.name, target_is_directory=True)
        self.assertTrue(prepare_note(self.ledger, "search"))
        self.assertEqual(list(Path(outside.name).iterdir()), [])

    def test_competing_briefs_cannot_overwrite_a_receipt(self):
        competing = Ledger(self.root, deepcopy(self.data))
        competing.data["entries"][0]["takeNote"]["translation"] = "Put a clear action beside Search."
        ready = Barrier(2)

        def write(ledger):
            ready.wait()
            return prepare_note(ledger, "search")

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(write, (self.ledger, competing)))
        self.assertEqual(sum(not result for result in results), 1)
        self.assertTrue(any("回执与当前" in issue for result in results for issue in result))
        self.assertEqual(list(self.receipt.parent.iterdir()), [self.receipt])
