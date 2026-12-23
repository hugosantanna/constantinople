"""Independent disposable fixtures for CryptDeep and DaphneCarry."""
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import struct
from tempfile import TemporaryDirectory
import unittest
import zlib

from crypt_progress import audit, main
from daphne_receipt_test import changed, take

OLD, NEW = 'a' * 40, 'b' * 40
FIRST, LOAD = 'TestExpedition', 'TestExpeditionLoad'
PAY = (4, 9, 2, 1)


def slot(revision, floor, chest, ranks, equipped=1, departure=1, receipt=PAY):
    bank = int(floor > 0)
    raw = struct.pack('<4sIQ24i', b'MVLT', 1, revision, departure, bank, bank, floor,
                      *chest, *receipt, *map(int, ranks), equipped)
    return raw + struct.pack('<I', zlib.crc32(raw))


def bell(deep):
    lines = ['UI map v1 FirstHill', 'PASS 0 crypt resident upstairs', 'PASS 0 crypt fresh chest']
    for i, label in enumerate(('chest controls', 'longsword selected', 'loft input restored', 'south wing',
                               'landing on foot', 'briefing and fitted weapon', 'map before descent',
                               'expedition display options', 'no practice kit changes', 'pause in the crypt',
                               'first encounter'), 1):
        lines.append(f'PASS {12*i} crypt {label}')
    if deep:
        data = [(1, 0, 7, 1, 1, 2), (1, 1, 12, 2, 2, 5), (2, 0, 6, 4, 3, 7), (2, 1, 3, 5, 4, 11),
                (3, 0, 5, 8, 6, 16), (3, 1, 10, 11, 8, 21), (3, 2, 3, 12, 10, 26),
                (4, 0, 2, 15, 12, 32), (4, 1, 11, 18, 14, 37), (4, 2, 8, 19, 16, 42)]
    else:
        data = [(1, 0, 7, 1, 1, 2), (1, 1, 9, 2, 3, 7), (2, 0, 6, 4, 4, 9)]
    for i, (floor, room, layout, kills, iron, silver) in enumerate(data):
        t, count = 200 + 200*i, 2 + (floor > 2)
        boss = int(room == count-1)
        bells = floor-1+boss
        lines.append(f'crypt room {t} floor={floor} slot={room} count={count} layout={layout} theme={floor%4} '
                     f'boss={boss} treasure={int(not deep and i == 1)} kills={kills} hp=91.2 iron={iron} '
                     f'silver={silver} amber={bells if deep else 2*bells} bells={bells}')
        if boss:
            if deep:
                kind = ('keeper', 'sentinel', 'ferryman', 'sentinel')[floor-1]
                lines += [f'PASS {t} crypt guardian defeated', f'crypt guardian {t} floor={floor} kind={kind} layout=v2']
            prize = ('axe', 'longbow', 'emberblade', 'froststaff')[floor-1] if deep else 'staff'
            lines += [f'PASS {t} crypt boss weapon at risk', f'crypt drop {t} weapon={prize}']
        lines.append(f'PASS {t} crypt room loot at risk')
        if i == 0:
            lines += ['PASS 214 crypt preview doors safely', 'PASS 221 crypt resume at doors']
        door = 1 if i == len(data)-1 else 3 if not deep and not i else 2
        lines += [f'PASS {t+60} crypt reach chosen station', f'crypt choice {t+60} station={door}']
    for j, label in enumerate(('four guardians banked at stairs' if deep else 'banked at stairs',
                               'loft after expedition', 'inspect home chest',
                               'four trophies saved at home' if deep else 'forge paid once',
                               'beside the chest', 'use physical chest', 'ready to leave again')):
        lines.append(f'PASS {t+62+25*j} crypt {label}')
    return '\n'.join([*lines, 'PASS expedition walk', 'complete=1'])


class ProgressTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.deep = take(self.root, 'Deep', FIRST, False)
        self.base = take(self.root, 'Carry', FIRST, False)
        self.load = take(self.root, 'Carry', LOAD, False)
        for path in (self.deep, self.base, self.load):
            meta = path / 'run.json'
            data = json.loads(meta.read_bytes())
            req = data['request']
            base = path == self.base
            digest = ('1' if base else '2') * 64
            data['build'].update(git_commit=OLD if base else NEW, shipping_sha256=digest, executable_sha256=digest)
            report = path / data['evidence']['result']
            if base:
                data['request'] = dict(frames=1100, expedition_walk=False)
            else:
                req.update(crypt_deep=path == self.deep, daphne_carry=path == self.load)
            if path == self.deep:
                req.update(daphne_seed=0, frames=3600)
                loot = (16, 42, 4, 4)
                pair = (slot(3, 4, loot, '11100001011', receipt=loot), slot(2, 0, (0,)*4, '11000000000', receipt=(0,)*4))
            elif base:
                pair = (slot(3, 2, PAY, '11001000000'), slot(4, 2, (3, 9, 2, 1), '12001000000'))
            else:
                pair = (slot(7, 2, (1, 6, 1, 1), '12001000001', 10, 2), slot(6, 2, (1, 6, 1, 1), '12001000001', 10))
            for key, raw in zip('AB', pair):
                (path / f'Saved/ManganaExpeditions/Chest{key}.sav').write_bytes(raw)
            if path != self.load:
                log = bell(not base)
            else:
                # Adapt the existing west walk to use a returning resident.
                log = report.read_text('utf-8-sig')
                after = 'weapon=froststaff rank=1 iron=1 silver=6 amber=1 bells=1'
                log = log.replace('palace chest reloaded', 'bell vault chest reloaded\n'
                                  'daphne carry loaded weapon=longsword rank=2 iron=3 silver=9 amber=2 bells=1')
                log = log.replace('PASS 29 crypt equipped at home', 'PASS 22 crypt guardian bell permits rime\n'
                                  'PASS 26 crypt rime forged without spending bell\nPASS 29 crypt equipped at home\n'
                                  'PASS 29 crypt rime equipped and saved\ndaphne carry equipped ' + after)
                log = log.replace('PASS 830 crypt room', 'PASS 830 crypt rime cleared west patrol\nPASS 830 crypt room')
                log = log.replace('workshop chest saved', 'workshop chest saved\nPASS 1377 crypt rime and bell kept after death\n'
                                  'daphne carry home ' + after).replace('PASS 1418 crypt guardian bell required at forge\n', '')
            report.write_bytes(log.encode())
            data['evidence'].update(result_sha256=sha256(report.read_bytes()).hexdigest(),
                                    pass_lines=sum(s.startswith('PASS ') for s in log.splitlines()))
            meta.write_text(json.dumps(data), encoding='utf-8')

    def run_audit(self):
        return audit('Deep', 'Carry', self.root, OLD, NEW)

    def test_saved(self):
        output = StringIO()
        with redirect_stdout(output):
            main(['--yard-root', str(self.root), '--deep', 'Deep', '--carry', 'Carry',
                  '--from-commit', OLD, '--to-commit', NEW, '--json'])
        result = json.loads(output.getvalue())
        self.assertEqual(result['deep']['revisions'], dict(A=3, B=2))
        self.assertEqual(result['carry']['previous'], dict(A=3, B=4))
        self.assertEqual(result['carry']['revisions'], dict(A=7, B=6))
        self.assertEqual(result['carry']['equipped'], 'froststaff')
        self.assertEqual(result['deep']['stored'], dict(iron=16, silver=42, amber=4, bells=4))
        self.assertEqual(result['carry']['stored'], dict(iron=1, silver=6, amber=1, bells=1))

    def test_reject_rechecksummed_slot_changes(self):
        for path, key, field in [(self.deep, 'A', 16), (self.deep, 'B', 3), (self.base, 'A', 19),
                                 (self.base, 'B', 7), (self.load, 'A', 26), (self.load, 'B', 2),
                                 (self.load, 'B', 12), (self.load, 'A', 10), (self.load, 'A', 25)]:
            f = path / f'Saved/ManganaExpeditions/Chest{key}.sav'
            values = list(struct.unpack('<4sIQ24iI', f.read_bytes()))
            values[field] += 1
            raw = struct.pack('<4sIQ24i', *values[:-1])
            with self.subTest(key=key, field=field), changed(f, raw + struct.pack('<I', zlib.crc32(raw))), self.assertRaises(ValueError):
                self.run_audit()

    def test_reject_patched_report_even_with_new_digest(self):
        for path, old, new in [(self.deep, b'floor=4 kind=sentinel', b'floor=4 kind=keeper'),
                               (self.deep, b'guardian 400', b'guardian 401'), (self.deep, b'weapon=axe', b'weapon=mace'),
                               (self.deep, b'kills=19', b'kills=18'), (self.base, b'station=3', b'station=2'),
                               (self.load, b'carry home', b'carry equipped'), (self.load, b'lost satchel', b'banked at stairs')]:
            meta = path / 'run.json'
            data = json.loads(meta.read_bytes())
            report = path / data['evidence']['result']
            proof = report.read_bytes().replace(old, new)
            self.assertNotEqual(proof, report.read_bytes())
            data['evidence']['result_sha256'] = sha256(proof).hexdigest()
            with self.subTest(old=old), changed(meta, json.dumps(data).encode()), changed(report, proof), self.assertRaises(ValueError):
                self.run_audit()

    def test_reject_receipt_mixups(self):
        for folder, section, key, value in [(self.deep, 'request', 'crypt_deep', 1), (self.base, 'request', 'expedition_walk', True),
                                            (self.load, 'request', 'daphne_carry', False), (self.load, 'request', 'daphne_seed', 1151),
                                            (self.deep, 'build', 'git_commit', OLD), (self.base, 'build', 'stamp', 'missing'),
                                            (self.load, 'build', 'shipping_sha256', '1'*64)]:
            meta = folder / 'run.json'
            data = json.loads(meta.read_bytes())
            data[section][key] = value
            with self.subTest(key=key), changed(meta, json.dumps(data).encode()), self.assertRaises(ValueError):
                self.run_audit()

    def test_reject_group_and_build_aliases(self):
        for group in ('../Deep', 'carry'):
            with self.assertRaises(ValueError):
                audit(group, 'Carry', self.root, OLD, NEW)
        for source, target in [(OLD, OLD), (NEW, OLD), (OLD[:8], NEW)]:
            with self.assertRaises(ValueError):
                audit('Deep', 'Carry', self.root, source, target)

    def test_reject_shared_slot(self):
        try:
            os.link(self.load / 'Saved/ManganaExpeditions/ChestB.sav', self.root / 'Copy')
        except OSError as error:
            self.skipTest(f'Hard links unavailable: {error}')
        with self.assertRaises(ValueError):
            self.run_audit()


if __name__ == '__main__':
    unittest.main()
