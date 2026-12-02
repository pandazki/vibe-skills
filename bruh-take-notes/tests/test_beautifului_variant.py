import argparse
import contextlib
import io
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

VARIANT = Path(__file__).resolve().parents[1] / 'skills/bruh-take-notes-beautifului'
sys.path.insert(0, str(VARIANT / 'scripts'))
import beautifului


class Response(io.BytesIO):
    def geturl(self):
        return beautifului.BASE


class BeautifulUIVariantTests(unittest.TestCase):
    def setUp(self):
        self.url = beautifului.BASE + '#task-rows'
        self.items = {'task-rows': {'name': 'Task Rows', 'url': self.url}}

    def test_catalog_requires_navigation_and_matching_section(self):
        html = '<a href="#task-rows">Task Rows</a><section id="task-rows"></section>'
        html += '<a href="#missing">Missing</a><a href="https://example.test/#fake">Fake</a>'
        with patch.object(beautifului, 'urlopen', return_value=Response(html.encode())):
            self.assertEqual(beautifului.catalog(), self.items)
        with patch.object(beautifului, 'urlopen', return_value=Response(b'<a href="#fake">Fake</a>')):
            with self.assertRaises(ValueError):
                beautifului.catalog()

    def test_glance_includes_every_live_item_and_pick_find_use_actual_hash(self):
        items = dict(self.items, **{'chat-composer': {'name': 'Chat', 'url': beautifului.BASE + '#chat-composer'}})
        with patch.object(beautifului, 'catalog', return_value=items):
            for args, expected in [
                (argparse.Namespace(command='glance'), ('2 demos', 'task-rows', 'chat-composer')),
                (argparse.Namespace(command='pick', topic='compose'), ('#chat-composer',)),
                (argparse.Namespace(command='find', terms=['Task']), ('#task-rows',)),
            ]:
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(beautifului.run(args), 0)
                for value in expected:
                    self.assertIn(value, output.getvalue())

    def test_sources_reject_wrong_domain_wrong_hash_and_missing_notes(self):
        row = {'id': 'entry', 'takeNote': {'id': 'note'}}
        note = {'id': 'note', 'sourceId': 'task-rows', 'source': self.url}
        data = {'referencePolicy': {'mode': 'supplied', 'sources': {'task-rows': self.url}}, 'takeNotes': [note]}
        beautifului.check_sources(data, [row], self.items)
        for source in ('https://example.test/#task-rows', beautifului.BASE + '#chat', 'https://www.affectui.com/components/task-rows'):
            note['source'] = data['referencePolicy']['sources']['task-rows'] = source
            with self.assertRaises(ValueError):
                beautifului.check_sources(data, [row], self.items)
        with self.assertRaises(ValueError):
            beautifului.check_sources(data, [{'id': 'keep', 'referenceExemption': 'skip'}], self.items)

    def test_shared_brief_finish_require_intake_and_revision_receipt(self):
        with TemporaryDirectory() as work, patch.object(beautifului, 'catalog', return_value=self.items):
            root = Path(work) / 'audit'
            shutil.copytree(VARIANT.parents[1] / 'examples/bookshop', root)
            args = argparse.Namespace(command='finish', audit=root)
            with self.assertRaises(ValueError):
                beautifului.run(args)
            path = root / 'audit.json'
            data = json.loads(path.read_text())
            data['referencePolicy'] = {'mode': 'supplied', 'sources': {'task-rows': self.url}}
            data['takeNotes'][0].update(sourceId='task-rows', source=self.url)
            path.write_text(json.dumps(data))
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertNotEqual(beautifului.run(args), 0)
                accepted = data['entries'][0]
                draft = dict(accepted, status='open', revision=accepted['revision'] + 1)
                for key in ('acceptance', 'after', 'video'):
                    draft.pop(key)
                draft['alignment'] = {'before': accepted['alignment']['before']}
                data['entries'][0] = draft
                path.write_text(json.dumps(data))
                args.command, args.entries = 'brief', [draft['id']]
                self.assertEqual(beautifului.run(args), 0)
                accepted['revision'] = accepted['acceptance']['revision'] = draft['revision']
                data['controlSurfaces'][0]['revisions'][accepted['id']] = draft['revision']
                data['entries'][0] = accepted
                path.write_text(json.dumps(data))
                args.command = 'finish'
                self.assertEqual(beautifului.run(args), 0)
            data['intakeConfirmed'] = False
            path.write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError, '启动尚未确认'):
                beautifului.run(args)


if __name__ == '__main__':
    unittest.main()
