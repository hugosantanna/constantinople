"""Independent v1 chest samples for the two-process expedition check."""
from hashlib import sha256
import json
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
import zlib

from crypt_receipt import audit, decode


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


if __name__ == '__main__':
    unittest.main()
