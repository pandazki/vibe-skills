"""Run boundaries are confirmed before new work, without migrating historical evidence."""
import json
import sys
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/bruh-take-notes/scripts'))
from ledger import run
from ledger_batch import apply_batch


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'audit'

    def data(self):
        return json.loads((self.root / 'audit.json').read_text())

    def confirm(self, **kwargs):
        return run('init', self.root, 'interaction', target='Inbox', mode='refine', **kwargs)

    def test_draft_blocks_work_and_can_be_confirmed(self):
        run('init', self.root)
        for command in ('plan', 'brief', 'apply', 'finish', 'inventory'):
            with self.subTest(command=command), self.assertRaisesRegex(ValueError, '启动尚未确认'):
                run(command, self.root)
        self.assertEqual(run('check', self.root), 0)
        self.confirm()
        self.assertEqual({key: self.data()[key] for key in ('scope', 'target', 'mode', 'intakeConfirmed')},
                         dict(scope='interaction', target='Inbox', mode='refine', intakeConfirmed=True))
        self.confirm()
        with self.assertRaisesRegex(ValueError, 'scope'):
            run('check', self.root, 'product')
        with self.assertRaisesRegex(ValueError, 'scope'):
            run('plan', self.root)

    def test_invalid_confirmation_never_writes_partial_fields(self):
        run('init', self.root, 'product')
        before = (self.root / 'audit.json').read_bytes()
        for fields in (dict(target='All', mode='redesign'), dict(target=' ', mode='refine'),
                       dict(target='All'), dict(mode='refine')):
            with self.subTest(fields=fields), self.assertRaises(ValueError):
                run('init', self.root, 'product', **fields)
            self.assertEqual(before, (self.root / 'audit.json').read_bytes())
        run('init', self.root, 'product', target='All', mode='redesign', style_reference='affectUI')
        self.assertEqual(self.data()['styleReference'], 'affectUI')
        before = (self.root / 'audit.json').read_bytes()
        for changes in (dict(target='Other', mode='redesign'), dict(target='All', mode='refine')):
            with self.assertRaises(ValueError):
                run('init', self.root, 'product', **changes)
            self.assertEqual(before, (self.root / 'audit.json').read_bytes())

    def test_direct_batch_submission_is_also_gated(self):
        run('init', self.root)
        packet = self.root / 'packet.json'
        packet.write_text(json.dumps(dict(section='index', record=dict(id='inbox'))))
        with self.assertRaisesRegex(ValueError, '启动尚未确认'):
            apply_batch(self.root, packet)
        self.assertEqual(self.data()['index'], [])
        self.assertFalse((self.root / '.apply.lock').exists())

    def test_legacy_remains_readable_without_migration(self):
        self.root.mkdir()
        data = dict(title='Historical', index=[], entries=[], stories=[])
        (self.root / 'audit.json').write_text(json.dumps(data))
        self.assertEqual(run('check', self.root), 0)
        run('init', self.root)
        self.assertNotIn('intakeConfirmed', self.data())

    def test_init_uses_batch_lock_and_retry_does_not_rewrite(self):
        self.confirm()
        before = (self.root / 'audit.json').read_bytes()
        lock = self.root / '.apply.lock'
        lock.touch()
        with self.assertRaisesRegex(ValueError, '.apply.lock'):
            self.confirm()
        self.assertEqual(before, (self.root / 'audit.json').read_bytes())
        lock.unlink()
        with patch('ledger.write_json') as write:
            self.confirm()
            write.assert_not_called()
        self.assertFalse(lock.exists())

    def test_local_inventory_does_not_expand_confirmed_interaction(self):
        from ledger import load_ledger
        from ledger_inventory import next_work, inventory_panel
        self.confirm()
        packet = self.root / 'packet.json'
        source = dict(id='local-entry', kind='ui', scope='Inbox', version='fixture',
                      locator='fixture://inbox', status='complete', discovered=1,
                      endEvidence='Enumerated both module entry points', candidates=[
                          dict(id='outside', locator='fixture://other', exemption=dict(
                              kind='out-of-scope', reason='Opens a separate module'))])
        packet.write_text(json.dumps(dict(section='coverageSources', record=source)))
        apply_batch(self.root, packet)
        self.assertEqual(run('inventory', self.root), 0)
        self.assertEqual(run('inventory', self.root, 'interaction'), 0)
        self.assertEqual(run('check', self.root), 0)
        self.assertEqual(self.data()['scope'], 'interaction')
        self.assertFalse(any('coverageSources' in issue for issue in load_ledger(self.root).finish_issues()))
        self.assertFalse(any('productPlan' in line for line in next_work(self.data(), 12)))
        self.assertIn('local-entry', inventory_panel(self.data(), root=self.root))
        before = (self.root / 'audit.json').read_bytes()
        with self.assertRaisesRegex(ValueError, 'scope'):
            run('inventory', self.root, 'product')
        self.assertEqual(before, (self.root / 'audit.json').read_bytes())
        data = self.data()
        data['coverageSources'][0]['status'] = 'pending'
        (self.root / 'audit.json').write_text(json.dumps(data))
        self.assertTrue(any('待开始枚举' in issue or '待记录断点' in issue
                            for issue in load_ledger(self.root).finish_issues()))

    def test_draft_receives_finish_issue_during_render(self):
        from ledger import load_ledger
        run('init', self.root)
        self.assertTrue(any('启动尚未确认' in issue for issue in load_ledger(self.root).finish_issues()))
        self.assertEqual(run('render', self.root), 0)
        self.assertNotIn('<p>终验通过</p>', (self.root / 'index.html').read_text())
