import argparse
import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

VARIANT = Path(__file__).resolve().parents[1] / "skills/bruh-take-notes-affectui"
sys.path.insert(0, str(VARIANT / "scripts"))
import affectui


def make_item(slug, tier):
    return {"name": slug, "tier": tier, "category": "Inputs", "summary": "file attachments",
            "url": f"{affectui.BASE}/components/{slug}"}


class AffectUIVariantTests(unittest.TestCase):
    def setUp(self):
        self.items = {slug: make_item(slug, tier) for slug, tier in (
            ("email-draft", "Free"), ("dropzone", "Pro"))}
        self.args = argparse.Namespace(command="pick", topic="files", credential="env")

    def pick(self):
        output, errors = io.StringIO(), io.StringIO()
        with patch.object(affectui, "catalog", return_value=self.items), contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            self.assertEqual(affectui.run(self.args), 0)
        return output.getvalue(), errors.getvalue()

    def test_no_key_excludes_paid_candidates_without_a_paid_request(self):
        with patch.dict("os.environ", {}, clear=True), patch.object(affectui, "registry_source") as registry:
            output, _ = self.pick()
            registry.assert_not_called()
            self.assertIn("Free\temail-draft", output)
            self.assertNotIn("dropzone", output)
            with TemporaryDirectory() as work:
                self.args.command, self.args.slug, self.args.out = "source", "dropzone", Path(work) / "src.tsx"
                with patch.object(affectui, "catalog", return_value=self.items), self.assertRaises(ValueError):
                    affectui.run(self.args)
                self.assertFalse(self.args.out.exists())
                registry.assert_not_called()

    def test_only_verified_credentials_expand_results_and_denial_is_reported(self):
        with patch.dict("os.environ", {"AFFECTUI_TOKEN": "test-fixture"}):
            with patch.object(affectui, "registry_source", return_value="fixture") as registry:
                out, _ = self.pick()
                registry.assert_called_once_with("dropzone", "test-fixture")
                self.assertIn("Pro\tdropzone", out)
                self.assertIn("Free\temail-draft", out)
            with patch.object(affectui, "registry_source", side_effect=HTTPError("url", 401, "unauthorized", {}, None)):
                out, err = self.pick()
                self.assertNotIn("dropzone", out)
                self.assertNotIn("test-fixture", out + err)
                self.assertIn("Free", err)
            self.args.credential = "free"
            with patch.object(affectui, "registry_source") as registry:
                self.assertNotIn("dropzone", self.pick()[0])
                registry.assert_not_called()

    def test_brief_and_finish_reject_wrong_provenance_and_exemptions(self):
        url = self.items["dropzone"]["url"]
        row = {"id": "upload", "status": "keep", "takeNote": {"id": "note"}}
        note = {"id": "note", "sourceId": "dropzone", "source": url}
        data = {"referencePolicy": {"mode": "supplied", "sources": {"dropzone": url}}, "takeNotes": [note]}
        affectui.check_sources(data, [row], self.items)
        with self.assertRaises(ValueError):
            affectui.check_sources(data, [row], {"email-draft": self.items["email-draft"]})
        note["source"] = "https://example.test/dropzone"
        data["referencePolicy"]["sources"]["dropzone"] = note["source"]
        with self.assertRaises(ValueError):
            affectui.check_sources(data, [row], self.items)
        with self.assertRaises(ValueError):
            affectui.check_sources(data, [{"id": "skip", "referenceExemption": "local style"}], self.items)

    def test_catalog_only_accepts_official_items_with_known_tiers(self):
        lines = [
            "- [Public](https://www.affectui.com/components/public): Attachment preview (Free, Cards)",
            "- [Private](https://www.affectui.com/components/private): Files (Pro, Inputs)",
            "- [Unknown](https://www.affectui.com/components/unknown): Files (Other, Inputs)",
            "- [External](https://example.test/components/external): Files (Free, Inputs)",
        ]
        with patch.object(affectui, "urlopen", return_value=io.BytesIO("\n".join(lines).encode())):
            self.assertEqual(set(affectui.catalog()), {"public", "private"})

    def test_glance_covers_the_entire_allowed_catalog_before_narrowing(self):
        for n in range(10):
            slug = f"unlisted-{n}"
            self.items[slug] = dict(make_item(slug, "Free"), category="Agents",
                                    url=f"{affectui.BASE}/blocks/{slug}")
        self.args.command, self.args.section, self.args.category = "glance", None, None
        with patch.dict("os.environ", {}, clear=True):
            output, _ = self.pick()
            self.assertIn("11 项", output)
            for slug in self.items.keys() - {"dropzone"}:
                self.assertEqual(output.split().count(slug), 1)
            self.assertNotIn("dropzone", output)
        with patch.object(affectui, "verified_token", return_value="synthetic"):
            output, _ = self.pick()
            self.assertIn("12 项", output)
            self.assertIn("dropzone", output)
        self.args.section, self.args.category = "BLOCKS", "agents"
        self.args.credential = "free"
        output, _ = self.pick()
        self.assertIn("10 项", output)
        self.assertNotIn("email-draft", output)
        self.assertIn("file attachments", output)
        self.assertIn(self.items["unlisted-9"]["url"], output)
        self.args.category = "Missing"
        with self.assertRaisesRegex(ValueError, "分类"):
            self.pick()

    def test_variant_cannot_start_a_brief_before_intake(self):
        with TemporaryDirectory() as work, patch.object(affectui, "catalog") as catalog:
            self.args.audit = Path(work)
            (self.args.audit / "audit.json").write_text('{"intakeConfirmed": false}')
            for self.args.command in ("brief", "finish"):
                with self.assertRaisesRegex(ValueError, "启动尚未确认"):
                    affectui.run(self.args)
            catalog.assert_not_called()

    def test_default_finds_an_existing_official_credential_without_printing_it(self):
        with TemporaryDirectory() as work, patch.dict("os.environ", {"CODEX_HOME": work, "UI_TEST": "secret-fixture"}, clear=True):
            Path(work, "config.toml").write_text('[mcp_servers.affectui]\nurl = "' + affectui.MCP
                                                 + '"\nbearer_token_env_var = "UI_TEST"\n')
            self.args.credential = "auto"
            with patch.object(affectui, "registry_source", return_value="verified") as probe:
                out, err = self.pick()
                probe.assert_called_once_with("dropzone", "secret-fixture")
                self.assertIn("affectUI · Pro", out)
                self.assertNotIn("secret-fixture", out + err)
            with patch.object(affectui, "registry_source", side_effect=HTTPError("url", 403, "denied", {}, None)):
                with patch.object(affectui.Path, "home", return_value=Path(work)):
                    out, err = self.pick()
                self.assertIn("affectUI · Free", out)
                self.assertIn("403", err)
                self.assertNotIn("secret-fixture", out + err)

    def test_auto_allows_only_the_official_keychain_read_and_never_an_arbitrary_helper(self):
        with TemporaryDirectory() as work, patch.dict("os.environ", {"CODEX_HOME": work}, clear=True):
            self.args.credential = "auto"
            path = Path(work, "config.toml")
            config = '[mcp_servers.affectui]\nurl = "' + affectui.MCP + '"\nhttp_headers_helper = '
            for helper in ("my-custom-auth-command", "/usr/bin/security find-generic-password -s unrelated -a me -w"):
                path.write_text(config + json.dumps(helper))
                with patch.object(affectui.Path, "home", return_value=Path(work)), patch.object(affectui.subprocess, "run") as execute:
                    out, _ = self.pick()
                    self.assertIn("affectUI · Free", out)
                    execute.assert_not_called()
            helper = "/usr/bin/security find-generic-password -s affectui-test -a affectui -w"
            path.write_text(config + json.dumps(helper))
            reply = argparse.Namespace(returncode=0, stdout='{"Authorization":"Bearer fixture-only"}')
            with patch.object(affectui.subprocess, "run", return_value=reply) as execute, patch.object(affectui, "registry_source"):
                out, err = self.pick()
                self.assertEqual(execute.call_args.args[0], helper.split())
                self.assertIn("affectUI · Pro", out)
                self.assertNotIn("fixture-only", out + err)

    def test_host_noun_surfaces_live_screens_and_blocks_and_limits_free_fallback(self):
        entries = [("analytics", "screens", "Pro", "Revenue dashboard and weekly trends"),
                   ("metrics-dashboard", "blocks", "Pro", "Sales overview with trends and channels"),
                   ("change-summary", "components", "Free", "One metric per row"),
                   ("people", "screens", "Pro", "Team members and owners"),
                   ("team-roster", "blocks", "Pro", "Team roster and owners by role")]
        self.items = {slug: dict(make_item(slug, tier), url=f"{affectui.BASE}/{section}/{slug}", summary=summary)
                      for slug, section, tier, summary in entries}
        self.args.command, self.args.terms, self.args.job = "find", ["dashboard"], "compare trends"
        with patch.object(affectui, "verified_token", return_value="verified"):
            output, _ = self.pick()
            self.assertIn("/screens/analytics", output)
            self.assertIn("/blocks/metrics-dashboard", output)
            self.args.terms, self.args.job = ["team"], "compare owners"
            output, _ = self.pick()
            self.assertIn("/screens/people", output)
            self.assertIn("/blocks/team-roster", output)
        self.args.credential, self.args.terms, self.args.job = "free", ["dashboard"], "compare trends"
        output, _ = self.pick()
        self.assertNotIn("/screens/", output)
        self.assertNotIn("/blocks/", output)
        self.assertIn("change-summary", output)

    def test_configured_key_is_only_read_for_official_endpoint(self):
        with TemporaryDirectory() as work, patch.dict("os.environ", {"CODEX_HOME": work, "TEST_UI_TOKEN": "synthetic"}):
            path = Path(work) / "config.toml"
            header = '[mcp_servers.affectui]\nbearer_token_env_var = "TEST_UI_TOKEN"\n'
            path.write_text(header + 'url = "https://example.test/api/mcp"\n')
            with self.assertRaises(ValueError):
                affectui.configured_token("codex")
            path.write_text(header + 'url = "https://www.affectui.com/api/mcp"\n')
            self.assertEqual(affectui.configured_token("codex"), "synthetic")

    def test_variant_finish_requires_its_own_source_and_shared_revision_receipt(self):
        with TemporaryDirectory() as work, patch.object(affectui, "catalog", return_value=self.items):
            root = Path(work) / "audit"
            shutil.copytree(VARIANT.parents[1] / "examples/bookshop", root)
            self.args.command, self.args.audit, self.args.credential = "finish", root, "free"
            with self.assertRaises(ValueError):
                affectui.run(self.args)
            path = root / "audit.json"
            data = json.loads(path.read_text())
            url = self.items["email-draft"]["url"]
            data["referencePolicy"] = {"mode": "supplied", "sources": {"email-draft": url}}
            data["takeNotes"][0].update(sourceId="email-draft", source=url)
            path.write_text(json.dumps(data))
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(affectui.run(self.args), 0)
                accepted = data["entries"][0]
                draft = dict(accepted, status="open", revision=accepted["revision"] + 1)
                for key in ("acceptance", "after", "video"):
                    draft.pop(key)
                draft["alignment"] = {"before": accepted["alignment"]["before"]}
                data["entries"][0] = draft
                path.write_text(json.dumps(data))
                self.args.command, self.args.entries = "brief", [draft["id"]]
                self.assertEqual(affectui.run(self.args), 0)
                accepted["revision"] = accepted["acceptance"]["revision"] = draft["revision"]
                data["controlSurfaces"][0]["revisions"][accepted["id"]] = draft["revision"]
                data["entries"][0] = accepted
                path.write_text(json.dumps(data))
                self.args.command = "finish"
                self.assertEqual(affectui.run(self.args), 0)

    def test_guide_keys_match_selector_and_free_source_is_not_overwritten(self):
        guide = (VARIANT / "references/index.md").read_text()
        keys = re.findall(r"^\|[^|]+\| `([a-z-]+)` \|", guide, re.MULTILINE)
        self.assertCountEqual(keys, list(affectui.routes()))
        with TemporaryDirectory() as work:
            self.args.command, self.args.slug, self.args.out, self.args.credential = "source", "email-draft", Path(work) / "src.tsx", "free"
            with patch.object(affectui, "catalog", return_value=self.items), patch.object(affectui, "registry_source", return_value="fixture content"), contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(affectui.run(self.args), 0)
                with self.assertRaises(FileExistsError):
                    affectui.run(self.args)
                self.assertEqual(self.args.out.read_text(), "fixture content")
