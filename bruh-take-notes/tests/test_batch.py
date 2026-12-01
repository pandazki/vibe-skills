"""Separate workers can stage batches; one coordinator advances the canonical queue."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/bruh-take-notes/scripts'))
from ledger_batch import apply_batch, select_record


class BatchTests(unittest.TestCase):
    def test_cli_rejects_implemented_without_prior_note(self):
        from ledger import run
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run('init',root, 'interaction', target='Inbox', mode='refine')
            snapshot = (root/'audit.json').read_bytes()
            batch = root/'packet.json'
            batch.write_text(json.dumps({'section':'entries','record':{
                'id':'unprepared','revision':1,'case':'case-a','status':'implemented'}}))
            with self.assertRaisesRegex(ValueError,'状态转换被拒绝'):
                run('apply',root,batch_file=batch)
            self.assertEqual(snapshot,(root/'audit.json').read_bytes())

    def test_resume_and_retry_without_losing_other_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root/'audit.json'
            packet = root/'packet.json'
            ledger.write_text('{"entries":[]}')
            def apply(edits):
                packet.write_text(json.dumps(edits))
                apply_batch(root, packet)
            first = {'section':'entries','record':{'id':'A','status':'open'}}
            apply(first)
            apply(first)
            current = select_record(json.loads(ledger.read_text()), 'entries', 'A')
            current['record']['status'] = 'implemented'
            apply(current)
            apply(current)
            before = ledger.read_bytes()
            stale = {**current, 'record':{'id':'A','status':'blocked'}}
            with self.assertRaises(ValueError):
                apply([{'section':'entries','record':{'id':'B'}},stale])
            self.assertEqual(before,ledger.read_bytes())
            self.assertFalse((root/'.apply.lock').exists())
