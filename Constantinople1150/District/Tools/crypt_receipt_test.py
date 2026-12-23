"""Independent v1 chest samples for the two-process expedition check."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

from crypt_receipt import audit, decode, main

OLD, NEW = 'a' * 40, 'b' * 40
UPGRADE = dict(from_commit=OLD, to_commit=NEW)


def slot(rev, *, longsword=2, iron=3, axe=1, equipped=1, departure=1):
    payload = struct.pack('<4sIQ24i', b'MVLT', 1, rev, departure, 1, 1, 2,
                          iron, 9, 2, 1, 4, 9, 2, 1, 1, longsword, axe, *([0] * 8), equipped)
    return payload + struct.pack('<I', zlib.crc32(payload))


class ReceiptTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.first = self.take('TestExpedition', [
            'crypt room 766 floor=2 slot=0 count=2 iron=4 silver=9 amber=2 bells=1',
            'crypt drop 505 weapon=Axe',
            'PASS 505 crypt boss weapon at risk', 'PASS 804 crypt banked at stairs',
            'PASS 906 crypt forge paid once'], slot(3, longsword=1, iron=4), slot(4))
        self.next = self.take('TestExpeditionLoad', [
            'PASS 0 crypt saved boss weapon', 'PASS 796 crypt lost satchel',
            'PASS 899 crypt chest protected after death'], slot(5, departure=2), slot(4))

    def take(self, shot, lines, a, b):
        folder = self.root / 'Door' / shot
        result = f'Saved/DistrictReview/Yard/Door/{shot}/result.txt'
        report = folder / result
        report.parent.mkdir(parents=True)
        report.write_bytes(('\n'.join([*lines, 'PASS expedition walk', 'complete=1']) + '\n').encode())
        run = dict(schema=1, status='passed', group='Door', shot=shot, exit_code=0,
                   build=dict(shipping_sha256='2' * 64), evidence=dict(result=result, failed_lines=0,
                   result_sha256=sha256(report.read_bytes()).hexdigest()))
        (folder / 'run.json').write_text(json.dumps(run), encoding='utf-8')
        saves = folder / 'Saved/ManganaExpeditions'
        saves.mkdir()
        (saves / 'ChestA.sav').write_bytes(a)
        (saves / 'ChestB.sav').write_bytes(b)
        return folder

    def test_carried_gear_survives(self):
        result = audit('Door', self.root)
        self.assertEqual((result['weapon'], result['longsword']), ('axe', 2))
        self.assertEqual(result['after_death'], dict(iron=3, silver=9, amber=2, bells=1))

    def test_record_damage(self):
        data = slot(1)
        for invalid in (data[1:], data + b'!', data[:-1] + bytes([data[-1] ^ 1]), slot(0)):
            with self.subTest(length=len(invalid)), self.assertRaises(ValueError):
                decode(invalid)

    def test_extra_forge_cost_and_loss(self):
        for base, name, wrong in (
                (self.first, 'A', slot(3, longsword=1, iron=4, axe=0)),
                (self.first, 'B', slot(4, iron=2)),
                (self.next, 'A', slot(5, departure=2, iron=4)),
                (self.next, 'A', slot(5, departure=2, equipped=2)),
                (self.next, 'B', slot(4, axe=0))):
            file = base / f'Saved/ManganaExpeditions/Chest{name}.sav'
            original = file.read_bytes()
            file.write_bytes(wrong)
            with self.subTest(base=base.name, slot=name), self.assertRaises(ValueError):
                audit('Door', self.root)
            file.write_bytes(original)

    def test_reject_mixed_build_and_report(self):
        file = self.next / 'run.json'
        data = json.loads(file.read_text(encoding='utf-8'))
        file.write_text(json.dumps(dict(data, build=dict(shipping_sha256='a' * 64))), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'build'):
            audit('Door', self.root)
        file.write_text(json.dumps(data), encoding='utf-8')
        (self.next / data['evidence']['result']).write_bytes(b'complete=1\n')
        with self.assertRaisesRegex(ValueError, 'report'):
            audit('Door', self.root)

    def test_no_profile_path(self):
        with self.assertRaises(ValueError):
            audit('../Resident', self.root)

    def upgrade_pair(self):
        for folder, commit, digest in [(self.first, OLD, '2' * 64), (self.next, NEW, '3' * 64)]:
            file = folder / 'run.json'
            run = json.loads(file.read_text('utf-8'))
            run.update(target='packaged', build=dict(
                executable='Regia-Win64-Shipping.exe', executable_sha256=digest, shipping_sha256=digest,
                stamp='verified', level='FirstHill', git_commit=commit))
            report = folder / run['evidence']['result']
            raw = b'UI map v1 FirstHill\n' + report.read_bytes()
            report.write_bytes(raw)
            run['evidence'].update(result_sha256=sha256(raw).hexdigest(), pass_lines=raw.count(b'PASS '))
            file.write_text(json.dumps(run), encoding='utf-8')

    def test_upgrade_requires_explicit_ordered_pair(self):
        self.upgrade_pair()
        for options in ({}, dict(from_commit=OLD), dict(to_commit=NEW), dict(from_commit=NEW, to_commit=OLD),
                        dict(UPGRADE, from_commit=OLD[:12]), dict(UPGRADE, to_commit=NEW + '\n'),
                        dict(UPGRADE, from_commit=NEW), dict(UPGRADE, to_commit='z' * 40)):
            with self.subTest(options=options), self.assertRaises(ValueError):
                audit('Door', self.root, **options)
        proof = audit('Door', self.root, **UPGRADE)
        self.assertEqual((proof['from_commit'], proof['to_commit']), (OLD, NEW))
        self.assertEqual((proof['from_binary'], proof['to_binary']), ('2' * 64, '3' * 64))
        self.assertEqual((proof['from_revision'], proof['to_revision']), (4, 5))
        self.assertEqual((proof['weapon'], proof['longsword'], proof['after_death']['iron']), ('axe', 2, 3))

    def test_upgrade_requires_verified_distinct_shipping_builds(self):
        self.upgrade_pair()
        for folder in (self.first, self.next):
            file = folder / 'run.json'
            original = json.loads(file.read_text('utf-8'))
            same = '3' * 64 if folder == self.first else '2' * 64
            for update in (dict(stamp='missing'), dict(level='HagiaSophia'), dict(git_commit='c' * 40),
                           dict(executable='Regia.exe'), dict(editor_module_sha256='1' * 64),
                           dict(shipping_sha256='1' * 64), dict(executable_sha256='1' * 64),
                           dict(shipping_sha256=same, executable_sha256=same),
                           dict(shipping_sha256='o' * 64, executable_sha256='o' * 64)):
                run = dict(original, build=dict(original['build'], **update))
                file.write_text(json.dumps(run), encoding='utf-8')
                with self.subTest(shot=folder.name, change=update), self.assertRaises(ValueError):
                    audit('Door', self.root, **UPGRADE)
            for update in (dict(target='editor'), dict(error='failed'), dict(exit_code=False),
                           dict(request=dict(daphne_seed=1150)),
                           dict(evidence=dict(original['evidence'], result='../../Resident/result.txt'))):
                file.write_text(json.dumps(dict(original, **update)), encoding='utf-8')
                with self.subTest(shot=folder.name, change=update), self.assertRaises(ValueError):
                    audit('Door', self.root, **UPGRADE)
            file.write_text(json.dumps(original), encoding='utf-8')

    def test_upgrade_cli_rejects_missing_or_repeated_commits(self):
        self.upgrade_pair()
        command = ['crypt_receipt.py', '--group', 'Door', '--yard-root', str(self.root), '--json']
        options = ['--from-commit', OLD, '--to-commit', NEW]
        for flags in ([], options[:2], options[2:], options + options[:2], options + options[2:]):
            with self.subTest(flags=flags), patch('sys.argv', command + flags), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as error:
                    main()
                self.assertEqual(error.exception.code, 2)
        with patch('sys.argv', command + options), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(json.loads(output.getvalue()), audit('Door', self.root, **UPGRADE))

    def test_upgrade_rejects_edited_or_ambiguous_evidence(self):
        self.upgrade_pair()
        file = self.next / 'run.json'
        receipt = file.read_bytes()
        data = json.loads(receipt)
        proof = self.next / data['evidence']['result']
        original = proof.read_bytes()
        proof.write_bytes(original.replace(b'796', b'797'))
        with self.assertRaisesRegex(ValueError, 'report'):
            audit('Door', self.root, **UPGRADE)
        for bad in (original.replace(b'FirstHill', b'HagiaSophia'), b'UI map v1 FirstHill\n' + original,
                    original + b'complete=0\n', original.replace(b'lost satchel', b'banked at stairs')):
            proof.write_bytes(bad)
            data['evidence']['result_sha256'] = sha256(bad).hexdigest()
            file.write_text(json.dumps(data), encoding='utf-8')
            with self.subTest(bad=bad[:50]), self.assertRaises(ValueError):
                audit('Door', self.root, **UPGRADE)
        proof.write_bytes(original)
        raw = receipt.replace(b'"target":', b'"target":"editor","target":')
        file.write_bytes(raw)
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            audit('Door', self.root, **UPGRADE)

    def test_upgrade_preserves_all_slot_checks(self):
        self.upgrade_pair()
        for folder, key, changed in [(self.first, 'A', slot(3, longsword=1, iron=5)),
                                     (self.first, 'B', slot(4, iron=4)),
                                     (self.next, 'A', slot(5, departure=2, equipped=2)),
                                     (self.next, 'B', slot(4, axe=0))]:
            file = folder / f'Saved/ManganaExpeditions/Chest{key}.sav'
            original = file.read_bytes()
            file.write_bytes(changed)
            with self.subTest(shot=folder.name, slot=key), self.assertRaises(ValueError):
                audit('Door', self.root, **UPGRADE)
            file.write_bytes(original)

    def test_upgrade_rejects_linked_slots_with_identical_bytes(self):
        self.upgrade_pair()
        file = self.next / 'Saved/ManganaExpeditions/ChestB.sav'
        try:
            os.link(file, self.root / 'alias.sav')
        except OSError as error:
            self.skipTest(f'Hard links unavailable: {error}')
        with self.assertRaisesRegex(ValueError, 'private test file'):
            audit('Door', self.root, **UPGRADE)


if __name__ == '__main__':
    unittest.main()
