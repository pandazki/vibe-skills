"""Without a supplied reference, the align target is searched for inside the project first."""

import contextlib
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/bruh-take-notes/scripts"
sys.path.insert(0, str(SCRIPTS))
import project_standard
from ledger import run
from test_note_gate import png

FILES = {
    "DESIGN.md": "# Relay design notes\n## Dialogs\nPrimary action sits on the right.\n",
    "docs/design/motion.md": "# Motion\nFades take 120ms.\n",
    "src/styles/tokens.css": ":root {\n  --space-4: 16px;\n  --ink: #18252c;\n}\n",
    "src/styles/theme.ts": "export function useTheme() { return 'light'; }\n",
    "tokens/spacing.json": '{\n  "md": {\n    "value": "16px"\n  }\n}\n',
    "src/components/Dialog.tsx": "export function Dialog() { return null; }\n",
    "src/components/Dialog.stories.tsx": "export const Confirm = () => <Dialog title=\"Confirm\" />;\n",
    "src/components/Toast.stories.tsx": "export const Saved = () => <div>Saved</div>;\n",
    "src/pages/settings/index.tsx": "export default function Settings() { return <main>Settings</main>; }\n",
    "src/pages/reports/ExportDialog.tsx": "export function ExportDialog() { return <Dialog title=\"Export report\" />; }\n",
    "src/pages/reports/export.ts": "export function exportReport() {}\n",
    "node_modules/kit/dialog.js": "module.exports = 'dialog';\n",
    "reports/audit.json": '{"vulnerabilities": {}}\n',
    "rounds/settings/audit.json": json.dumps({"title": "Settings polish", "index": [{"id": "save"}], "stories": [],
                                               "entries": [{"id": "a", "status": "accepted"}, {"id": "b", "status": "keep"},
                                                           {"id": "c", "status": "open"}]}),
    "rounds/settings/design-brief.md": "# The settings dialog\n",
}


class ProjectStandardTests(unittest.TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.project = Path(work.name) / "relay"
        for name, text in FILES.items():
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.audit = self.project / "audit"
        self.output = io.StringIO()

    def cli(self, *args, project=None):
        argv = ["project_standard.py", str(project or self.project), *args]
        with patch.object(sys, "argv", argv), contextlib.redirect_stdout(self.output), contextlib.redirect_stderr(self.output):
            return project_standard.main()

    def test_standards_lead_and_only_files_about_the_surface_follow(self):
        results, scanned, more, earlier = project_standard.search(self.project, "dialog", "export report")
        self.assertEqual([(row["kind"], row["name"]) for row in results], [
            ("规范", "DESIGN.md"), ("规范", "docs/design/motion.md"),
            ("token", "src/styles/tokens.css"), ("token", "tokens/spacing.json"),
            ("示例", "src/components/Dialog.stories.tsx"),
            ("命中", "src/pages/reports/ExportDialog.tsx"), ("命中", "src/components/Dialog.tsx")])
        self.assertEqual(results[0]["line"], "L2: ## Dialogs")
        self.assertEqual(results[2]["line"], "L2: --space-4: 16px;")
        self.assertEqual((scanned, more), (12, 0))
        self.assertEqual({folder.as_posix(): text for folder, text in earlier.items()},
                         {"rounds/settings": "Settings polish · 已验收 1 · 保留 1"})
        own = [row["name"] for row in project_standard.search(
            self.project, "dialog", "export report", exclude=["src/pages/reports/", "src/components/Dialog.tsx"])[0]]
        self.assertEqual(own[4:], ["src/components/Dialog.stories.tsx"])
        limited, _, more, _ = project_standard.search(self.project, "dialog", "export report", limit=3)
        self.assertEqual((len(limited), more), (3, 4))
        self.assertEqual(project_standard.search(self.project / "src/pages/settings", "kanban", "drag cards")[0], [])

    def test_saved_search_is_accepted_as_the_page_study_for_a_first_party_target(self):
        run("init", self.audit, "interaction", target="Export dialog", mode="refine", provider="general")
        self.assertEqual(self.cli("dialog", "--audit", str(self.audit)), 1)
        self.assertEqual(self.cli("dialog", "--job", "export report", "--audit", str(self.audit)), 0)
        self.assertEqual(self.cli("dialog", "--job", "export report", "--audit", str(self.audit)), 1)
        self.assertIn("换一个 --name", self.output.getvalue())
        self.assertIn("之前的走查\tproject://rounds/settings", self.output.getvalue())
        report = json.loads((self.audit / "discovery/project.json").read_text())
        self.assertNotIn("rounds/settings", (self.audit / "discovery/project.txt").read_text())
        sources = [row["source"] for row in report["results"]]
        self.assertNotIn("project://audit/audit.json", sources)

        settings = "project://src/pages/settings"
        for value, name in enumerate(("before", "after", "settings")):
            (self.audit / "media" / f"{name}.png").write_bytes(png(value))
        (self.audit / "sources").mkdir()
        (self.audit / "sources/tokens.css").write_text(FILES["src/styles/tokens.css"])
        (self.audit / "settings.txt").write_text(settings + "\nheading Notifications\nstatus Saved")
        (self.audit / "controls.json").write_text('{"schema":1,"controls":[],"switchers":[]}')
        data = json.loads((self.audit / "audit.json").read_text())
        row = dict(id="dialog", title="Align the export dialog", status="open", case="export", revision=1,
                   before="media/before.png", captureOrigin="real-host",
                   alignment={"before": "Dialog actions sit 12px apart; the token step is 16px."},
                   takeNote=dict(id="tokens", mode="adapt", translation="Space the dialog actions with the 16px token.",
                                 prediction="The two dialog buttons sit 16px apart at 1440 wide."))
        study = dict(
            id="export-web", host="Web", surface="Export dialog", search="discovery/project.json",
            before="media/before.png", translation="Place the export receipt where the settings page puts its own.",
            candidates=[dict(source=settings, use="first-party", note="approved-settings",
                             why="The user said this save receipt was clear on 2026-12-03.")]
            + [dict(source=source, use="skip", why="Read for the rule; it is not a whole screen.") for source in sources],
            questions=[dict(id="saved", question="Was the report exported?", before="The header shows the last export time",
                            actions=0, note="approved-settings", region="Saved",
                            prediction="The export time stays in the header after the change.")])
        data.update(
            index=[dict(id="export", surface="Export dialog", state="Ready")],
            controlPlan=[dict(host="Web", entry="Open the export dialog", cases=["export"])],
            continuityPlan=[dict(id="export-web", host="Web", cases=["export"], states={"ready": "Open the export dialog"},
                                 independent="The dialog has one view and no view switch.")],
            controlSurfaces=[dict(host="Web", entry="Open the export dialog", method="dom", cases=["export"],
                                  revisions={"dialog": 1}, inventory="controls.json", emptyReason="The dialog has two buttons.")],
            referencePolicy={"mode": "fallback", "sources": {"tokens": "project://src/styles/tokens.css",
                                                              "approved-settings": settings}},
            takeNotes=[
                dict(id="tokens", sourceId="tokens", source="project://src/styles/tokens.css", locator="tokens.css:2, --space-4",
                     observation="Spacing between sibling actions uses the 16px step.",
                     excerpt="--space-4: 16px;", sourceFile="sources/tokens.css"),
                dict(id="approved-settings", sourceId="approved-settings", source=settings, locator="/settings, after saving",
                     observation="The save receipt sits under the field that changed.", media=["media/settings.png"],
                     regions=[dict(label="Notifications", position="First group under the page title"),
                              dict(label="Saved", position="Under the changed field")], screenText="settings.txt")],
            entries=[row], referenceStudies=[study],
            stories=[dict(id="export", title="Export a report", result="passed", entries=["dialog"],
                          steps=["Open the export dialog"], expected="The report downloads",
                          observed="The report downloads and the header shows the time", evidence=["media/after.png"])])

        def save():
            (self.audit / "audit.json").write_text(json.dumps(data))

        save()
        with contextlib.redirect_stdout(self.output), contextlib.redirect_stderr(self.output):
            self.assertEqual(run("brief", self.audit, key="dialog"), 0, self.output.getvalue())
            study["candidates"].pop()
            save()
            self.assertEqual(run("brief", self.audit, key="dialog"), 1)
        self.assertIn("搜索结果缺少去向", self.output.getvalue())

    def test_an_empty_project_search_is_still_a_record(self):
        bare = self.project / "src/pages/settings"
        query = ("kanban", "--job", "drag cards", "--audit", str(self.audit), "--name")
        self.assertEqual(self.cli(*query, "kanban", project=bare), 0)
        report = json.loads((self.audit / "discovery/kanban.json").read_text())
        self.assertEqual(report["results"], [])
        self.assertIn(report["emptyResult"], (self.audit / "discovery/kanban.txt").read_text())
        self.assertEqual(self.cli(*query, "bad name", project=bare), 1)
        self.assertEqual(self.cli(*query, "whole"), 0)
        kinds = [row["kind"] for row in json.loads((self.audit / "discovery/whole.json").read_text())["results"]]
        self.assertEqual(kinds, ["规范", "规范", "token", "token"])

    def test_a_project_in_a_folder_an_outer_repository_ignores_is_still_read(self):
        outer = self.project.parent
        try:
            subprocess.run(["git", "init", "-q", str(outer)], check=True, capture_output=True, timeout=30)
        except (OSError, subprocess.SubprocessError):
            self.skipTest("git is not available")
        (outer / ".gitignore").write_text("relay/\n", encoding="utf-8")
        listed = subprocess.run(["git", "-C", str(self.project), "ls-files", "-co", "--exclude-standard"],
                                capture_output=True, check=True, timeout=30).stdout
        self.assertEqual(listed, b"")
        results, scanned, _, _ = project_standard.search(self.project, "dialog", "export report")
        self.assertGreater(scanned, 0)
        self.assertEqual([row["name"] for row in results][:2], ["DESIGN.md", "docs/design/motion.md"])


if __name__ == "__main__":
    unittest.main()
