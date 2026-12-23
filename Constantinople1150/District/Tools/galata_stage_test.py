"""Offline checks for the public Galata approval record."""
import json
import tempfile
import unittest
from pathlib import Path

from galata_stage import PARTS, SITE, published_masters, sha


class PublishedApprovals(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.atelier = self.root / SITE / 'Atelier'
        self.masters = {}
        for key, relative in PARTS.items():
            file = self.atelier / relative / 'master.blend'
            file.parent.mkdir(parents=True)
            file.write_bytes(key.encode())
            self.masters[key] = sha(file)
        self.record = self.atelier / 'Approved.json'
        self.write(self.masters)

    def write(self, masters):
        self.record.write_text(json.dumps(dict(format='galata-masters-1', masters=masters)),
                               encoding='utf-8')

    def test_complete_set(self):
        self.assertEqual(published_masters(self.root), self.masters)

    def test_changed_master(self):
        (self.atelier / PARTS['W'] / 'master.blend').write_bytes(b'new edit')
        with self.assertRaisesRegex(ValueError, 'changed or missing: W'):
            published_masters(self.root)

    def test_missing_or_ambiguous_master(self):
        folder = self.atelier / PARTS['S']
        (folder / 'master.blend').unlink()
        with self.assertRaisesRegex(ValueError, 'changed or missing: S'):
            published_masters(self.root)
        for name in ('one.blend', 'two.blend'):
            (folder / name).write_bytes(b'S')
        with self.assertRaisesRegex(ValueError, 'changed or missing: S'):
            published_masters(self.root)

    def test_invalid_record(self):
        missing = dict(self.masters)
        del missing['P']
        for masters in (missing, dict(self.masters, F=self.masters['P']),
                        dict(self.masters, R='invalid'), dict(self.masters, X='1' * 64)):
            with self.subTest(masters=masters):
                self.write(masters)
                with self.assertRaisesRegex(ValueError, 'five distinct'):
                    published_masters(self.root)


if __name__ == '__main__':
    unittest.main()
