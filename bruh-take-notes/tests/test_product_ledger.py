"""Synthetic evidence tests validate structure, never the quality of a real design."""
import base64
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / 'skills/bruh-take-notes/scripts'
sys.path.insert(0, str(SCRIPTS))
from ledger import Ledger, run


def fixture():
    capture = dict(host='Desktop app 1440x900', build='fixture-build',
                   sourceEntry='Launch app and open inbox', captureOrigin='real-host',
                   evidence=['media/fixture.png'])
    data = dict(title='Synthetic product fixture', scope='product', index=[], entries=[], stories=[])
    for component in ('inbox', 'settings'):
        data['index'].append(dict(id=component, component=component, surface=component, state='ready'))
        data['entries'].append(dict(id=component, case=component, title=component, status='keep',
            revision=1, steps=['Launch', 'Open '+component], verdict='Readable and usable in the fixture',
            reference=dict(source='Product design spec', reason='Existing spacing and navigation'),
            referenceExemption='The recorded interaction matches the fixture product specification and remains in place.',
            after='media/fixture.png', acceptance=dict(by='Fixture reviewer', revision=1, verdict='Reviewed')))
    data['stories'] = [dict(id='first-result', title='Read first message', result='passed',
        steps=['Launch', 'Read message'], expected='Read the message body', observed='Message body visible',
        entries=['inbox'], **capture)]
    data['productPlan'] = dict(primaryProduct='inbox', components=[
        dict(id='inbox', scope='Main inbox and message reading', visualMandate='Calm, readable message hierarchy', hosts=[capture['host']]),
        dict(id='settings', parent='inbox', scope='Notification preferences', visualMandate='Match inbox typography', hosts=[capture['host']])],
        journeys=[dict(id='read', tier='primary', components=['inbox'], cases=['inbox'],
            frequency=dict(basis='assumption', detail='Reading messages is expected on every visit; no analytics available'),
            firstUsefulOutcome='Read first message body', story='first-result'),
            dict(id='preferences', tier='secondary', components=['settings'], cases=['settings'],
            frequency=dict(basis='source', detail='Product spec: notification preferences are optional'),
            firstUsefulOutcome='Save notification preference')])
    data['productReviews'] = [dict(component=component, host=capture['host'],
        usability=dict(result='passed', verdict='Main task and secondary controls have a clear order', **capture),
        visual=dict(result='passed', verdict='Typography and density match the declared direction', **capture))
        for component in ('inbox', 'settings')]
    data['coverageSources'] = [
        dict(id='requirements', kind='specs', scope='Message reading and notification preferences',
             version='fixture-build', locator='fixture://requirements', status='complete', discovered=2,
             endEvidence='Read both feature sections through the end of the requirements.', candidates=[
                 dict(id='reading', locator='Read messages', cases=['inbox']),
                 dict(id='preferences', locator='Notification preferences', cases=['settings'])]),
        dict(id='end-to-end', kind='tests', scope='Application flows', version='fixture-build',
             locator='fixture://tests', status='complete', discovered=1,
             endEvidence='Listed all cases in the synthetic test suite.', candidates=[
                 dict(id='read-message', locator='Open and read a message', cases=['inbox'])]),
        dict(id='contracts', kind='api', scope='Product API and event contracts', version='fixture-build',
             locator='fixture://runtime', status='inapplicable', discovered=0,
             reason='This fixture reads local data and declares no API or event contracts.'),
        dict(id='desktop', kind='ui', scope='All desktop entries', version='fixture-build',
             locator='fixture://navigation', status='complete', discovered=2,
             endEvidence='Followed every entry in the application menu.', candidates=[
                 dict(id='inbox', locator='Open primary inbox', cases=['inbox']),
                 dict(id='settings', locator='Open preferences from the menu', cases=['settings'])]),
    ]
    data['controlSurfaces'] = [dict(host=capture['host'], entry='Read the two static fixture views', revisions={'inbox':1, 'settings':1}, cases=['inbox', 'settings'], method='native', inventory='controls.json', hostImage='media/fixture.png', emptyReason='These synthetic views contain text only.')]
    data['controlPlan'] = [{k:s[k] for k in ('host','entry','cases')} for s in data['controlSurfaces']]
    return data


class ProductLedgerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / 'controls.json').write_text(json.dumps({'schema': 1, 'controls': []}))
        (self.root / 'media').mkdir()
        (self.root / 'media/fixture.png').write_bytes(base64.b64decode(
            'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aRZkAAAAASUVORK5CYII='))

    def issues(self, data):
        ledger = Ledger(self.root, data)
        ledger.validate()
        return ledger.errors + ledger.finish_issues()

    def test_small_product_fixture_passes(self):
        self.assertEqual(self.issues(fixture()), [])

    def test_copied_observation_does_not_certify_a_product_change(self):
        data = fixture()
        entry = data['entries'][0]
        baseline = self.root / 'media/before.png'
        baseline.write_bytes((self.root / 'media/fixture.png').read_bytes())
        entry.update(status='accepted', before='media/before.png', observed='Saved',
                     verdict='Saved', alignment={'before':'Compare controls', 'after':'Read confirmation'})
        entry['acceptance']['verdict'] = 'Saved'
        from ledger_product import product_issues
        # Isolate the product-level review; pre-edit receipts are exercised in test_note_gate.
        self.assertTrue(any('完全重复' in issue for issue in product_issues(Ledger(self.root, data))))
        entry['acceptance']['verdict'] = 'The host still shows the result after returning to the inbox.'
        self.assertEqual(product_issues(Ledger(self.root, data)), [])

    def test_another_primary_journey_can_belong_to_an_auxiliary_host(self):
        data = fixture()
        second = data['productPlan']['journeys'][1]
        second.update(tier='primary', story='manage')
        data['stories'].append(dict(data['stories'][0], id='manage', entries=['settings']))
        self.assertEqual(self.issues(data), [])
        data['stories'][0]['host'] = 'isolated component gallery'
        self.assertTrue(any('story.host' in issue for issue in self.issues(data)))

    def test_known_false_completions_fail(self):
        for name in ('plan', 'main', 'frequency', 'visual', 'usability', 'screenshot', 'host', 'story', 'coverage', 'hierarchy', 'copied-verdict'):
            with self.subTest(name=name):
                data = fixture()
                if name == 'plan': del data['productPlan']
                if name == 'main': data['productPlan']['journeys'][0]['cases'] = ['settings']
                if name == 'frequency': del data['productPlan']['journeys'][0]['frequency']
                if name in ('visual', 'usability'): del data['productReviews'][0][name]
                if name == 'screenshot': data['stories'][0]['evidence'] = []
                if name == 'host': data['productReviews'][0]['visual']['captureOrigin'] = 'mockup'
                if name == 'story': data['stories'][0]['result'] = 'failed'
                if name == 'coverage': data['productPlan']['components'][0]['hosts'].append('Phone')
                if name == 'hierarchy': data['productPlan']['components'][1]['parent'] = 'settings'
                if name == 'copied-verdict': data['productReviews'][0]['visual']['verdict'] = '  '+data['productReviews'][0]['usability']['verdict']+'\n'
                self.assertTrue(self.issues(data))

    def test_malformed_product_values_remain_visible_diagnostics(self):
        mutations = [
            lambda d: d['productPlan'].update(primaryProduct=[]),
            lambda d: d['productPlan']['components'][0].update(hosts=None),
            lambda d: d['productPlan']['journeys'][0].update(cases=[[]]),
            lambda d: d['productPlan']['journeys'][0].update(components=[{}]),
            lambda d: d['productPlan']['journeys'][0].update(tier=[]),
        ]
        for mutate in mutations:
            data = fixture()
            mutate(data)
            self.assertTrue(self.issues(data))

    def test_single_purpose_exception_is_explicit(self):
        data = fixture()
        data['productPlan']['journeys'].pop()
        self.assertTrue(self.issues(data))
        data['productPlan']['singleJourneyReason'] = 'This one-purpose viewer only reads messages; settings is auxiliary.'
        self.assertEqual(self.issues(data), [])

    def test_discovery_renders_missing_gates_and_scope_persists(self):
        self.assertEqual(run('init', self.root, 'product'), 0)
        self.assertEqual(run('check', self.root), 0)
        self.assertEqual(run('render', self.root), 0)
        self.assertIn('productPlan', (self.root/'index.html').read_text())
        self.assertNotIn('<p>终验通过</p>', (self.root/'index.html').read_text())
        with self.assertRaisesRegex(ValueError, '启动尚未确认'):
            run('finish', self.root)
        with self.assertRaises(ValueError): run('check', self.root, 'interaction')
        self.assertEqual(json.loads((self.root/'audit.json').read_text())['scope'], 'product')

    def test_legacy_interaction_still_passes_without_product_plan(self):
        data = fixture()
        for key in ('scope', 'productPlan', 'productReviews'): del data[key]
        self.assertEqual(self.issues(data), [])

    def test_legacy_completed_rows_cannot_finish_as_product(self):
        data = fixture()
        del data['productPlan']
        del data['productReviews']
        del data['scope']
        (self.root/'audit.json').write_text(json.dumps(data))
        self.assertEqual(run('finish', self.root, 'product'), 1)
        self.assertEqual(json.loads((self.root/'audit.json').read_text())['scope'], 'product')

    def test_plan_precedes_implementation_and_can_fail_independently(self):
        data = fixture()
        data['entries'] = []
        data['productReviews'] = []
        data['stories'] = [dict(id='first-result', title='Read first message', result='open')]
        def save():
            (self.root/'audit.json').write_text(json.dumps(data))
        save()
        self.assertEqual(run('plan', self.root), 0)
        self.assertEqual(run('finish', self.root), 1)
        del data['productPlan']['journeys'][0]['firstUsefulOutcome']
        save()
        self.assertEqual(run('plan', self.root), 1)

    def test_exact_cli_scope_commands(self):
        for command in ('init', 'check', 'render'):
            result = subprocess.run([sys.executable, str(SCRIPTS/'ledger.py'), command, str(self.root/'new-audit'), '--scope', 'product'], capture_output=True)
            self.assertEqual(result.returncode, 0, result.stderr)
        data = fixture()
        (self.root/'audit.json').write_text(json.dumps(data))
        result = subprocess.run([sys.executable, str(SCRIPTS/'ledger.py'), 'finish', str(self.root), '--scope', 'product'], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
