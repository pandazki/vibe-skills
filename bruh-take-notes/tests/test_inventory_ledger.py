"""Synthetic inventory tests cover closure, sharding, and bounded resume."""

import base64
import json
from pathlib import Path
import tempfile
import unittest

from test_product_ledger import fixture

from ledger import Ledger
from ledger_inventory import coverage_for_case, inventory_issues, inventory_panel, next_work


class InventoryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / 'controls.json').write_text(json.dumps({'schema': 1, 'controls': []}))
        (self.root / 'media').mkdir()
        (self.root / 'media/fixture.png').write_bytes(base64.b64decode(
            'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aRZkAAAAASUVORK5CYII='))

    def issues(self, data):
        ledger = Ledger(self.root, data)
        ledger.validate()
        return ledger.errors + ledger.finish_issues()

    def append_test_source(self, data, name, rows, *, batch_size=200):
        directory = self.root / 'coverage' / name
        directory.mkdir(parents=True)
        shards = []
        for offset in range(0, len(rows), batch_size):
            group = rows[offset:offset + batch_size]
            path = directory / f'batch-{offset // batch_size + 1}.jsonl'
            path.write_text(''.join(json.dumps(row) + '\n' for row in group), encoding='utf-8')
            shards.append(dict(path=path.relative_to(self.root).as_posix(), count=len(group)))
        source = dict(id=name, kind='tests', version='fixture-build', scope='All suites',
                      locator='fixture://all-tests', status='complete', discovered=len(rows),
                      endEvidence='Listed suites through the final shard in this build.', shards=shards)
        data['coverageSources'].append(source)
        return source

    def test_all_green_rows_cannot_close_unfinished_inventory(self):
        data = fixture()
        tests = data['coverageSources'][1]
        tests.update(status='in-progress', cursor='suite 2 / inbox API flows')
        self.assertEqual(inventory_issues(Ledger(self.root, data), planning=True), [])
        self.assertTrue(any(tests['cursor'] in issue for issue in self.issues(data)))
        tests.update(status='blocked', reason='Host unavailable')
        self.assertTrue(any('Host unavailable' in issue for issue in self.issues(data)))
        self.assertIn('Host unavailable', next_work(data, 1, root=self.root)[0])
        del data['coverageSources'][0]
        self.assertTrue(any('用户故事或产品规范' in issue for issue in self.issues(data)))

    def test_candidate_dispositions_and_reverse_coverage_are_required(self):
        data = fixture()
        specs, tests, api, ui = data['coverageSources']
        specs['candidates'][1].pop('cases')
        ui['candidates'][1]['exemption'] = dict(kind='outside-ui', reason='No runtime surface')
        self.assertTrue(any('只能选择映射或豁免' in issue for issue in self.issues(data)))
        ui['candidates'][1].pop('cases')
        specs['candidates'][1]['exemption'] = dict(kind='out-of-scope', reason='Optional feature excluded in this build')
        self.assertTrue(any('index/settings' in issue for issue in self.issues(data)))
        tests['candidates'][0]['cases'] = ['inbox', 'settings']
        self.assertEqual(self.issues(data), [])
        self.assertIn('end-to-end/read-message', coverage_for_case(data, 'settings')[0])
        api['reason'] = ''
        self.assertTrue(any('不适用' in issue for issue in self.issues(data)))

    def test_complete_sources_need_a_count_and_evidence_of_the_end(self):
        data = fixture()
        specs = data['coverageSources'][0]
        specs['discovered'] += 1
        specs.pop('endEvidence')
        issues = self.issues(data)
        self.assertTrue(any('实际读取 2 条' in issue for issue in issues))
        self.assertTrue(any('endEvidence' in issue for issue in issues))
        specs['endEvidence'] = 'Reached the end of all sections.'
        specs['discovered'] = len(specs['candidates'])
        self.assertEqual(self.issues(data), [])

    def test_large_sharded_source_passes_and_detects_late_loss(self):
        data = fixture()
        source = self.append_test_source(data, 'application-tests', [
            dict(id=f'test-{number:04}', locator=f'test_spec.py::test_{number}', cases=['inbox'])
            for number in range(1205)
        ])
        self.assertEqual(self.issues(data), [])
        self.assertIn('运行 finish', next_work(data, 1, root=self.root)[0])
        self.assertIn('需从台账目录读取', next_work(data, 1)[0])
        links = coverage_for_case(data, 'inbox', root=self.root, limit=4)
        self.assertEqual(len(links), 4)
        self.assertIn('共 1208 条来源', links[0])
        self.assertIn('coverage/application-tests/batch-1.jsonl:1', links[-1])

        last_shard = self.root / source['shards'][-1]['path']
        lines = last_shard.read_text(encoding='utf-8').splitlines()
        last_shard.write_text('\n'.join(lines[:-1]) + '\n', encoding='utf-8')
        issues = self.issues(data)
        self.assertTrue(any('实际 4 条' in issue for issue in issues))
        self.assertTrue(any('实际读取 1204 条' in issue for issue in issues))
        last_shard.unlink()
        self.assertTrue(any('无法读取分片' in issue for issue in self.issues(data)))

    def test_duplicate_ids_and_malformed_shards_cannot_close(self):
        data = fixture()
        row = dict(id='same', locator='tests.py::test_duplicate', cases=['inbox'])
        source = self.append_test_source(data, 'extra-tests', [row, row], batch_size=1)
        self.assertTrue(any('唯一的稳定候选 ID' in issue for issue in self.issues(data)))
        source['shards'][0]['path'] = '../outside.jsonl'
        last_shard = self.root / source['shards'][1]['path']
        last_shard.write_text('{broken}\n', encoding='utf-8')
        issues = self.issues(data)
        self.assertTrue(any('台账目录内' in issue for issue in issues))
        self.assertTrue(any('需要一个 JSON 对象' in issue for issue in issues))

    def test_next_is_bounded_and_advances_after_saved_resolution(self):
        data = fixture()
        count = 1005
        candidates = [dict(id=f'case-{number:04}', locator=f'Test case {number}') for number in range(count)]
        source = self.append_test_source(data, 'client-tests', candidates)
        source.update(status='in-progress', cursor='Test suite 5')
        initial = next_work(data, 2, root=self.root)
        self.assertEqual(len(initial), 2)
        self.assertIn('Test suite 5', initial[0])
        self.assertIn('共 1006 项', initial[0])
        self.assertIn('client-tests/case-0000', initial[1])
        self.assertLessEqual(len(self.issues(data)), 12)
        self.assertTrue(any('共 1006 项' in issue for issue in self.issues(data)))

        source['status'] = 'complete'
        first_shard = self.root / source['shards'][0]['path']
        candidates[0]['cases'] = ['inbox']
        first_shard.write_text(''.join(json.dumps(row) + '\n' for row in candidates[:200]), encoding='utf-8')
        persisted = json.loads(json.dumps(data))
        resumed = next_work(persisted, 2, root=self.root)
        self.assertEqual(len(resumed), 2)
        self.assertIn('共 1004 项', resumed[0])
        self.assertIn('client-tests/case-0001', resumed[0])
        self.assertIn('client-tests/case-0002', resumed[1])

    def test_next_prioritizes_work_and_keeps_blockers_visible(self):
        data = fixture()
        data['index'].append(dict(id='settings-empty'))
        data['coverageSources'][-1]['candidates'][-1]['cases'].append('settings-empty')
        data['coverageSources'][0].update(status='blocked', cursor='Section 8', reason='Spec unavailable')
        data['entries'][0]['status'] = 'open'
        data['entries'][1]['status'] = 'implemented'
        data['productReviews'].pop(0)
        data['productReviews'][0]['visual']['result'] = 'blocked'
        data['stories'][0]['result'] = 'open'
        work = next_work(data, 10)
        self.assertEqual([line.split(' · ')[0] for line in work],
                         ['检查', '实作', '复核', '复核', '故事', '受阻', '受阻'])
        self.assertTrue(any('settings-empty' in line for line in work))
        self.assertTrue(any('Spec unavailable' in line for line in work))
        self.assertTrue(any('组件 settings' in line and '视觉' in line for line in work))

    def test_inventory_panel_escapes_source_and_candidate_text(self):
        data = fixture()
        specs = data['coverageSources'][0]
        specs['scope'] = '<script>alert(1)</script>'
        specs['candidates'][0]['locator'] = '<b>heading</b>'
        panel = inventory_panel(data)
        self.assertIn('&lt;script&gt;', panel)
        self.assertIn('&lt;b&gt;heading&lt;/b&gt;', panel)
        self.assertIn('href="#case-inbox"', panel)
        self.assertNotIn('<script>', panel)
