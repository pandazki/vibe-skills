"""A green story cannot hide an unreviewed browser control."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PLUGIN / 'skills/bruh-take-notes/scripts'))
from ledger import load_ledger
from ledger_controls import control_issues


class ControlEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / 'audit'
        shutil.copytree(PLUGIN / 'examples/bookshop', self.root)
        self.ledger = load_ledger(self.root)
        self.surface = self.ledger.data['controlSurfaces'][0]
        self.group = self.surface['groups'][0]

    def test_previous_accepted_story_still_needs_a_census(self):
        del self.ledger.data['controlSurfaces']
        self.assertTrue(any('controlSurfaces' in issue for issue in self.ledger.finish_issues()))

    def test_every_discovered_control_needs_a_review(self):
        path = self.root / self.surface['inventory']
        report = json.loads(path.read_text())
        report['controls'].append({'locator':'#range', 'kind':'choice', 'tag':'select'})
        path.write_text(json.dumps(report))
        self.assertIn('尚未复核：#range', ' '.join(control_issues(self.ledger)))

    def test_pointing_focus_to_a_copy_of_the_idle_image_is_rejected(self):
        states = self.group['states']
        shutil.copyfile(self.root / states['rest']['image'], self.root / states['focus']['image'])
        self.assertIn('相同画面', ' '.join(control_issues(self.ledger)))

    def test_native_menu_requires_open_state_and_a_design_reason(self):
        path = self.root / self.surface['inventory']
        path.write_text(json.dumps({'schema':1, 'controls':[{'locator':'#filter', 'kind':'choice', 'tag':'select'}]}))
        issues = ' '.join(control_issues(self.ledger))
        self.assertIn('.open', issues)
        self.assertIn('platformIntent', issues)

    def test_reopened_entry_requires_a_current_control_review(self):
        self.ledger.data['entries'][0]['revision'] += 1
        self.assertIn('.revisions', ' '.join(control_issues(self.ledger)))

    def test_reviewing_one_surface_does_not_close_other_planned_hosts_and_states(self):
        self.ledger.data['controlPlan'].extend([
            dict(cases=['catalog'], host='Phone', entry='Search'),
            dict(cases=['catalog'], host=self.surface['host'], entry='Edit search settings')])
        issues = ' '.join(control_issues(self.ledger))
        self.assertIn('Phone / Search', issues)
        self.assertIn('Edit search settings', issues)

    def test_passed_state_evidence_appears_in_the_audit(self):
        self.assertEqual(control_issues(self.ledger), [])
        self.assertIn(self.group['states']['editing']['image'], self.ledger.media)
