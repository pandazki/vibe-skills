"""Exercise normal audit entry points with synthetic layouts and catalog responses."""
import argparse
import contextlib
from copy import deepcopy
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[1] / "skills"
for skill in ("bruh-take-notes", "bruh-take-notes-affectui", "bruh-take-notes-beautifului"):
    sys.path.insert(0, str(SKILLS / skill / "scripts"))
import affectui
import beautifului
from ledger import run
from ledger_continuity import traced_direction
from test_note_gate import png
from test_product_ledger import fixture as product


def item(key, section, tier="Free"):
    return {"name": key, "tier": tier, "category": "Analytics", "summary": "compare weekly data",
            "url": f"{affectui.BASE}/{section}/{key}"}


class ReferenceFitTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.items = {name: item(name, section) for name, section in (
            ("analytics", "screens"), ("metrics-dashboard", "blocks"), ("decision-inbox", "components"))}
        self.urls = {k: v["url"] for k, v in self.items.items()}
        self.output = io.StringIO()
        for stream in (contextlib.redirect_stdout, contextlib.redirect_stderr):
            self.enter(stream(self.output))

    def enter(self, manager):
        value = manager.__enter__()
        self.addCleanup(manager.__exit__, None, None, None)
        return value

    def save(self):
        (self.root / "audit.json").write_text(json.dumps(self.data))

    def start(self, scale=None, provider="affectui", supplied=None, full=False):
        scope = "product" if full else "interaction"
        run("init", self.root, scope, target="Operations", mode="refine", scale=scale, provider=provider, supplied=supplied)
        self.data = json.loads((self.root / "audit.json").read_text())
        for n, name in enumerate(("before", "after", "reference")):
            (self.root / "media" / (name + ".png")).write_bytes(png(n))
        self.data.update(index=[dict(id="ops", surface="Operations", state="Monday")],
                         controlPlan=[dict(host="Web", entry="Open overview", cases=["ops"])],
                         continuityPlan=[dict(id="ops-web", host="Web", cases=["ops"], states={"monday": "Open Overview"},
                                              independent="The fixture overview has one view and no view switch.")],
                         controlSurfaces=[dict(host="Web", entry="Open overview", method="dom", cases=["ops"],
                             revisions={"overview": 1}, inventory="controls.json", emptyReason="Fixture uses static rows.")],
                         referencePolicy={"mode": "supplied", "sources": {}},
                         stories=[dict(id="read", title="Compare workload", result="passed", entries=["overview"],
                             steps=["Open overview"], observed="Monday shows five delayed runs", expected="Count delayed runs",
                             evidence=["media/after.png"])])
        (self.root / "controls.json").write_text('{"schema":1,"controls":[],"switchers":[]}')
        self.row = dict(id="overview", title="Compare workload", status="open", case="ops", revision=1,
                        before="media/before.png", captureOrigin="real-host", alignment={"before": "Backlog is in the header"},
                        takeNote=dict(id="decision-inbox", translation="Move the acknowledged item below outstanding work",
                                      prediction="After resolving the first row, the next delay leads the queue"))
        self.data["entries"] = [self.row]
        self.make_note("decision-inbox", self.urls["decision-inbox"])
        self.save()

    def make_note(self, key, source, spatial=False):
        self.data["referencePolicy"]["sources"][key] = source
        note = dict(id=key, source=source, sourceId=key, locator="Preview, Monday sample, top and second rows",
                    observation="The overview puts weekly counts above the comparison rows.", media=["media/reference.png"])
        if spatial:
            note.update(regions=[dict(label="Week total", position="Above the trend plot"),
                                 dict(label="Delays", position="Right column aligned to Monday")], screenText=key + ".txt")
            (self.root / note["screenText"]).write_text(source + "\nheading Week total\nrow Delays")
        self.data["takeNotes"].append(note)
        return note

    def study(self):
        report = affectui.find_report("dashboard", "compare weekly data", self.items, "Free")
        (self.root / "search.json").write_text(json.dumps(report))
        self.study_row = dict(id="ops-web", host="Web", surface="Operations", search="search.json",
                              before="media/before.png", translation="Keep the weekly total over its trend.",
                              candidates=[], questions=[])
        for key, source in self.urls.items():
            use = "detail" if key == "decision-inbox" else "layout"
            if use == "layout":
                self.make_note(key, source, spatial=True)
                self.study_row["questions"].append(dict(id=key, question=f"What is Monday's count for {key}?",
                    before=f"Monday header shows the current {key} total", actions=0, note=key, region="Week total",
                    prediction=f"Opening Overview shows the {key} total and last week's difference."))
            self.study_row["candidates"].append(dict(source=source, use=use, note=key,
                                                     why=f"The {key} preview shows how this count is grouped."))
        self.data["referenceStudies"] = [self.study_row]
        self.save()

    def provider(self, command):
        self.save()
        args = argparse.Namespace(command=command, audit=self.root, credential="free", entries=["overview"])
        with patch.object(affectui, "catalog", return_value=self.items):
            return affectui.run(args)

    def accepted(self):
        self.row.update(status="accepted", after="media/after.png", steps=["Open overview"], verdict="Compared daily counts",
                        acceptance=dict(by="Reviewer", revision=1, verdict="The return visit shows Monday first."))
        self.row["alignment"]["after"] = "The next pending job stays at the top after acknowledgement."
        if self.data.get("referenceStudies"):
            self.study_row["review"] = dict(image="media/after.png", revisions={"overview": 1},
                revisited={q["note"]: "I compared the top number with the final Monday header."
                           for q in self.study_row["questions"]},
                answers={q["id"]: dict(answer="Five delayed jobs", locator="Monday header", actions=0)
                         for q in self.study_row["questions"]})

    def test_page_brief_and_finish_require_layout_and_actual_original_answers(self):
        self.start()
        self.assertEqual(self.provider("brief"), 1)
        self.study()
        self.assertEqual(self.provider("brief"), 0)
        self.accepted()
        self.assertEqual(self.provider("finish"), 0)
        report = (self.root / "index.html").read_text()
        for value in ("Monday header", "Week total", "改前 0 次 · 改后 0 次"):
            self.assertIn(value, report)
        self.study_row["review"]["answers"]["analytics"]["actions"] = 1
        self.assertEqual(self.provider("finish"), 1)
        self.assertIn("更多操作", self.output.getvalue())
        self.study_row["review"]["answers"]["analytics"]["actions"] = 0
        (self.root / "analytics.txt").write_text(self.urls["analytics"] + "\nWeek total\nDelays\nrange changed")
        self.assertEqual(self.provider("finish"), 1)
        self.assertIn("回执与当前", self.output.getvalue())

    def test_catalog_changes_do_not_invalidate_briefed_work_but_still_check_adopted_sources(self):
        self.start()
        self.study()
        self.assertEqual(self.provider("brief"), 0)
        self.accepted()
        self.items["dashboard-new"] = item("dashboard-new", "screens")
        self.assertEqual(self.provider("finish"), 0)
        self.row["status"] = "keep"
        with self.assertRaisesRegex(ValueError, "目录"):
            self.provider("finish")
        self.row["status"] = "accepted"
        del self.items["metrics-dashboard"]
        with self.assertRaisesRegex(ValueError, "官方条目"):
            self.provider("finish")

    def test_nominal_url_wrong_section_unrelated_region_and_stale_search_fail(self):
        self.start()
        self.study()
        c = next(c for c in self.study_row["candidates"] if c["note"] == "decision-inbox")
        c["use"] = "layout"
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("Screens", self.output.getvalue())
        c["use"] = "detail"
        q = self.study_row["questions"][0]
        q["region"] = "Invisible region"
        self.assertEqual(self.provider("brief"), 1)
        q["region"] = "Week total"
        path = self.root / "analytics.txt"
        saved = path.read_text()
        path.write_text(self.urls["analytics"])
        self.assertEqual(self.provider("brief"), 1)
        path.write_text(saved)
        report = json.loads((self.root / "search.json").read_text())
        report["results"].pop()
        (self.root / "search.json").write_text(json.dumps(report))
        with self.assertRaisesRegex(ValueError, "目录"):
            self.provider("brief")

    def test_an_additional_catalog_search_can_select_a_layout_outside_the_first_results(self):
        self.start()
        self.study()
        key = "agent-usage"
        extra = item(key, "screens")
        extra.update(category="Model operations", summary="tokens and cost per model")
        self.items[key] = extra
        # This new screen was found browsing the official category after the first query.
        self.assertNotIn(extra["url"], (self.root / "search.json").read_text())
        note = self.make_note(key, extra["url"], spatial=True)
        self.study_row["candidates"].append(dict(source=note["source"], use="layout", note=key, why="Groups cost by model"))
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("检索结果", self.output.getvalue())
        follow_up = affectui.find_report("agent usage", "compare tokens and cost", self.items, "Free")
        (self.root / "models.json").write_text(json.dumps(follow_up))
        self.study_row["moreSearches"] = ["models.json"]
        self.assertEqual(self.provider("brief"), 0)
        self.accepted()
        self.study_row["review"]["revisited"][key] = "Checked the cost grouping against the model column."
        self.assertEqual(self.provider("finish"), 0)
        follow_up["access"] = "Pro"
        (self.root / "models.json").write_text(json.dumps(follow_up))
        self.assertEqual(self.provider("finish"), 1)
        self.assertIn("回执", self.output.getvalue())

    def test_supplied_urls_extracted_from_request_cannot_be_dropped(self):
        source = self.root / "request.txt"
        source.write_text("参考 [第一张](" + self.urls["analytics"] + ")、" + self.urls["metrics-dashboard"] + "。")
        command = [sys.executable, str(SKILLS / "bruh-take-notes/scripts/ledger.py"), "init", str(self.root),
                   "--scope", "interaction", "--target", "Operations", "--mode", "refine",
                   "--provider", "affectui", "--request-file", str(source)]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertCountEqual(json.loads((self.root / "reference-intake.json").read_text())["supplied"],
                              [self.urls["analytics"], self.urls["metrics-dashboard"]])
        self.start()
        self.study()
        self.study_row["candidates"].pop(1)
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("去向", self.output.getvalue())

    def test_widget_can_brief_and_finish_using_only_inbox(self):
        self.start(scale="component")
        self.data.pop("continuityPlan")
        self.assertEqual(self.provider("brief"), 0)
        self.accepted()
        self.assertEqual(self.provider("finish"), 0)

    def test_switched_view_requires_measured_peer_frames_and_motion_in_both_directions(self):
        self.start()
        self.study()
        self.data.pop("continuityPlan")
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("continuityPlan", self.output.getvalue())
        self.data["index"][0]["family"] = "operations-views"
        self.data["index"].append(dict(id="detail", surface="Operations", state="Details", family="operations-views"))
        self.data["controlPlan"][0]["cases"].append("detail")
        self.data["continuityPlan"] = [
            dict(id="ops-web", host="Web", cases=["ops"], states={"monday": "Open Overview"},
                 independent="The overview has one view."),
            dict(id="detail-web", host="Web", cases=["detail"], states={"detail": "Open Details"},
                 independent="Details has one view."),
        ]
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("detail", self.output.getvalue())
        self.data["index"].pop()
        self.data["controlPlan"][0]["cases"].remove("detail")
        self.data["build"] = "release-candidate"
        (self.root / "controls.json").write_text('{"schema":1,"controls":[],"switchers":["#operations-tabs"]}')
        self.assertEqual(self.provider("brief"), 1)
        self.assertIn("#operations-tabs", self.output.getvalue())
        plan = dict(id="ops-web", host="Web", cases=["ops"],
                    states={"summary": "Open Overview", "detail": "Press Down to show detail"},
                    anchors={"column": "Width of the main content column", "shell": "Height of the panel frame"},
                    variation="The detail note may wrap and scroll inside the panel.",
                    switch=dict(locator="#operations-tabs",
                                directions={"forward": "up", "reverse": "down", "interrupted": "down"},
                                shell=["shell"], steps="Press Down, Up, then reverse Down midway."))
        self.data["continuityPlan"] = [plan]
        self.assertEqual(self.provider("brief"), 0)
        receipt = json.loads((self.root / "preflight/overview/1.json").read_text())
        self.assertEqual(receipt["case"]["continuity"][0]["states"], plan["states"])
        self.accepted()
        self.assertEqual(self.provider("finish"), 1)
        self.assertIn("continuityPlan.ops-web.review", self.output.getvalue())

        (self.root / "media/detail.png").write_bytes(png(4))
        shutil.copyfile(SKILLS.parent / "examples/bookshop/evidence/after-keyboard.webm",
                        self.root / "media/switch.webm")
        detail = dict(image="media/detail.png", anchors={"column": 680, "shell": 480})
        motion = {
            phase: dict(at=second, direction=direction, trace=dict(layer="#incoming-detail", samples=[
                            [32, 100, 110, None], [48, 100, 95 if direction == "up" else 125, None],
                            [64, 100, 80 if direction == "up" else 140, None]]),
                        distorted=False, shell={"shell": [480, 480]},
                        observed=f"{phase} shows the heading moving {direction} inside the stationary border.")
            for second, (phase, direction) in enumerate(plan["switch"]["directions"].items(), 1)
        }
        plan["review"] = dict(build="release-candidate", revisions={"overview": 1}, by="Scene reviewer",
                              observed="The detail wraps on a second line while the left edge and frame align.",
                              viewport=[1, 1], frames={
                                  "summary": dict(image="media/after.png", anchors={"column": 680, "shell": 480}),
                                  "detail": detail,
                              }, motion=dict(video="media/switch.webm", rate=1, pair=["summary", "detail"], phases=motion))
        self.assertEqual(self.provider("finish"), 0)
        report = (self.root / "index.html").read_text()
        self.assertIn("media/detail.png", report)
        self.assertIn("media/switch.webm", report)

        for row, key, value, issue in (
            (detail["anchors"], "column", 704, "column"),
            (detail, "image", "media/after.png", "相同画面"),
            (plan["review"], "viewport", [1, 2], "viewport"),
            (plan["review"]["motion"], "rate", 0.25, "rate"),
            (motion["forward"], "direction", "right", "direction"),
            (motion["forward"]["trace"], "samples",
             [[16, 100, 110, None], [32, 125, 110, None], [48, 150, 110, None]], "direction"),
            (motion["forward"]["trace"], "samples", [[16, 100, 110, None], [48, 100, 110, None]], "samples"),
            (motion["reverse"], "shell", {"shell": [462, 480]}, "shell"),
            (motion["interrupted"], "distorted", True, "distorted"),
            (motion, "interrupted", None, "interrupted"),
            (plan["review"], "build", "previous-release", "build"),
        ):
            with self.subTest(key=key):
                original = row[key]
                row[key] = value
                self.output.truncate(0)
                self.output.seek(0)
                self.assertEqual(self.provider("finish"), 1)
                self.assertIn(issue, self.output.getvalue())
                row[key] = original

        intake_path = self.root / "reference-intake.json"
        intake = json.loads(intake_path.read_text())
        traces = {name: phase.pop("trace") for name, phase in motion.items()}
        for name, phase in motion.items():
            phase["points"] = [sample[1:3] for sample in traces[name]["samples"][::2]]
        self.assertEqual(self.provider("finish"), 1)
        intake["continuityProtocol"] = 1
        intake_path.write_text(json.dumps(intake))
        draft = {key: value for key, value in self.row.items() if key not in ("acceptance", "after")}
        draft.update(status="open", alignment={"before": self.row["alignment"]["before"]})
        self.data["entries"] = [draft]
        (self.root / "preflight/overview/1.json").unlink()
        self.assertEqual(self.provider("brief"), 0)
        self.data["entries"] = [self.row]
        self.assertEqual(self.provider("finish"), 0)

        plan["states"]["detail"] = "Press Right to show detail"
        self.assertEqual(self.provider("finish"), 1)
        self.assertIn("回执与当前", self.output.getvalue())

    def test_motion_trace_distinguishes_fades_instant_swaps_and_unknown(self):
        fade = dict(layer=".incoming", signal="opacity",
                    samples=[[16, 100, 110, "0"], [32, 100, 110, "0.5"], [48, 100, 110, "1"]])
        self.assertEqual(traced_direction(fade, "trace"), "none")
        visits_same_endpoint = dict(fade, samples=[[16, 100, 110, "1"], [32, 125, 110, "1"], [48, 100, 110, "1"]])
        self.assertEqual(traced_direction(visits_same_endpoint, "trace"), "right")
        with self.assertRaisesRegex(ValueError, "未知"):
            traced_direction(dict(fade, samples=[[16, 100, 110, "1"], [32, 100, 110, "1"], [48, 100, 110, "1"]]), "trace")
        swap = dict(layer="#next-tab", instant=True, signal="aria-selected",
                    samples=[[16, 100, 110, "false"], [32, 100, 110, "true"]])
        self.assertEqual(traced_direction(swap, "trace"), "none")

    def test_distinct_jobs_can_have_separate_groups_on_the_same_surface(self):
        self.start()
        self.study()
        self.data["index"].append(dict(id="preferences", surface="Operations", state="Alerts preference"))
        self.data["controlPlan"].append(dict(host="Web", entry="Toggle alerts", cases=["preferences"]))
        self.data["continuityPlan"].append(dict(id="preferences-web", host="Web", cases=["preferences"],
                                               states={"default": "Open alert settings"},
                                               independent="Alert settings are a separate view with one state."))
        self.assertEqual(self.provider("brief"), 0)
        receipt = json.loads((self.root / "preflight/overview/1.json").read_text())
        self.assertEqual([group["id"] for group in receipt["case"]["continuity"]], ["ops-web"])

    def test_replacing_a_new_draft_with_unmarked_old_json_cannot_bypass_intake(self):
        run("init", self.root)
        (self.root / "audit.json").write_text(json.dumps(product()))
        for command in ("brief", "finish"):
            with self.assertRaisesRegex(ValueError, "启动凭据"):
                run(command, self.root, key="inbox")

    def test_new_run_cannot_drop_protocol_or_downgrade_product(self):
        self.start()
        self.data.pop("referenceProtocol")
        self.assertEqual(self.provider("brief"), 1)
        self.save()
        with self.assertRaisesRegex(ValueError, "affectui.py"):
            run("brief", self.root, key="overview")
        with self.assertRaisesRegex(ValueError, "已确认参考范围"):
            run("init", self.root, "interaction", target="Operations", mode="refine", scale="component")
        with self.assertRaisesRegex(ValueError, "scale"):
            run("init", self.root, "product", target="All", mode="refine", scale="component", new_round="new")
        original = (self.root / "audit.json").read_bytes()
        run("init", self.root, "interaction", target="Queue", mode="refine", scale="component", new_round="queue")
        self.assertEqual(original, (self.root / "audit.json").read_bytes())
        self.assertEqual(json.loads((self.root / "rounds/queue/reference-intake.json").read_text())["scale"], "component")

    def test_product_finish_covers_every_distinct_surface_even_when_rows_are_kept(self):
        self.start(provider="general", full=True)
        self.data.update(product())
        self.data["continuityPlan"] = [
            dict(id=case["id"], host="Desktop app 1440x900", cases=[case["id"]],
                 states={case["id"]: f'Navigate to {case["surface"]}'},
                 independent="This text-only fixture has no sibling or in-place view switch.")
            for case in self.data["index"]
        ]
        self.data["referencePolicy"] = {"mode": "fallback", "sources": {}}
        # A valid comparable first-party view after an unsuccessful public search.
        self.study()
        self.data["referencePolicy"] = {"mode": "fallback", "sources": {}}
        self.data["takeNotes"] = []
        s = self.study_row
        s.update(surface="inbox", component="inbox", host="Desktop app 1440x900")
        (self.root / "capture.txt").write_text("Search: inbox | read messages\nNo matching layouts.")
        (self.root / "search.json").write_text(json.dumps(dict(provider="general", catalog="https://example.test/search",
            hostQuery="inbox", jobQuery="read messages", results=[], emptyResult="No matching layouts.", capture="capture.txt")))
        self.make_note("first", "project://mail/week", spatial=True)
        s["candidates"] = [dict(source="project://mail/week", use="first-party", note="first", why="Adjacent reader has a full inbox.")]
        s["questions"] = [dict(id="unread", question="How many are unread?", before="Header shows three unread",
                               actions=0, note="first", region="Week total", prediction="Count stays above messages")]
        s["review"] = dict(image="media/after.png", revisions={"inbox": 1}, revisited={"first": "Count is still visible"},
                           answers={"unread": dict(answer="Three", locator="Header", actions=0)})
        (self.root / "media/fixture.png").write_bytes(png(3))
        self.save()
        self.assertEqual(run("finish", self.root), 1)
        self.assertIn("逐项对齐", self.output.getvalue())
        second = deepcopy(s)
        second.update(surface="settings", component="settings", translation="Group notification options by account")
        second["questions"][0].update(prediction="Preferences appear under the account heading")
        second["review"]["revisions"] = {"settings": 1}
        self.data["referenceStudies"].append(second)
        self.save()
        self.assertEqual(run("finish", self.root), 1)
        self.assertIn("不同页面", self.output.getvalue())
        settings = "project://mail/preferences"
        self.make_note("preferences", settings, spatial=True)
        (self.root / "preferences-search.txt").write_text("settings | configure notifications: No layouts found")
        (self.root / "preferences-search.json").write_text(json.dumps(dict(provider="general", catalog="https://example.test/search",
            hostQuery="settings", jobQuery="configure notifications", results=[], emptyResult="No layouts found", capture="preferences-search.txt")))
        second.update(id="preferences", search="preferences-search.json",
            candidates=[dict(source=settings, use="first-party", note="preferences", why="This view groups account options")],
            questions=[dict(id="enabled", question="Are notifications enabled?", before="The account row shows enabled",
                            actions=0, note="preferences", region="Delays", prediction="Account setting remains readable")])
        second["review"].update(revisited={"preferences": "Checked the account row"},
            answers={"enabled": dict(answer="Enabled", locator="Top account row", actions=0)})
        self.save()
        self.assertEqual(run("finish", self.root), 0)
        (self.root / "capture.txt").unlink()
        self.assertEqual(run("finish", self.root), 1)

    def test_beautiful_ui_workspace_and_component_use_the_same_gate(self):
        self.start(provider="beautifului")
        urls = {k: beautifului.BASE + "#" + k for k in ("agent-screen", "task-rows")}
        items = {k: {"name": k, "url": u} for k, u in urls.items()}
        report = beautifului.find_report("workspace", "task", items)
        (self.root / "search.json").write_text(json.dumps(report))
        self.data["referencePolicy"]["sources"].clear()
        self.data["takeNotes"].clear()
        self.make_note("agent-screen", urls["agent-screen"], spatial=True)
        self.make_note("task-rows", urls["task-rows"])
        self.row["takeNote"]["id"] = "task-rows"
        self.study_row = dict(id="workspace", surface="Operations", host="Web", search="search.json", before="media/before.png",
             translation="Keep the active agent beside its work", candidates=[
                 dict(source=urls["agent-screen"], use="layout", note="agent-screen", why="Work stays beside its owner"),
                 dict(source=urls["task-rows"], use="detail", note="task-rows", why="The queue holds pending tasks")],
             questions=[dict(id="work", question="Who owns this work?", before="Owner appears in first row", actions=0,
                             region="Delays", note="agent-screen", prediction="Agent name remains beside pending work")])
        self.data["referenceStudies"] = [self.study_row]
        args = argparse.Namespace(command="brief", audit=self.root, entries=["overview"])
        with patch.object(beautifului, "catalog", return_value=items):
            self.study_row["candidates"][1]["use"] = "layout"
            self.save()
            self.assertEqual(beautifului.run(args), 1)
            self.study_row["candidates"][1]["use"] = "detail"
            self.save()
            self.assertEqual(beautifului.run(args), 0)
            self.accepted()
            self.save()
            args.command = "finish"
            self.assertEqual(beautifului.run(args), 0)
