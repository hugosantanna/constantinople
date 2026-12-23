"""Portable fixtures for the five Daphne Yard takes. No game or player saves."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zlib

from crypt_receipt import RECORD
from daphne_receipt import audit


FIRST, LOAD = 'TestExpedition', 'TestExpeditionLoad'
WEST, SOUTH, EMPTY = (1, 2, 0, 0), (2, 4, 1, 0), (0, 0, 0, 0)


def slot(rev, departure, chest=EMPTY, *, receipt=None, rank=1, equipped=1, returns=None):
    banked = int(chest != EMPTY)
    fields = (int.from_bytes(b'MVLT', 'little'), 1, rev, departure, banked,
              banked if returns is None else returns, banked, *chest,
              *(chest if receipt is None else receipt), 1, rank, *([0] * 9), equipped)
    crc = zlib.crc32(RECORD.pack(*fields, 0)[:-4])
    return RECORD.pack(*fields, crc)


def take(root, group, shot, risk, retreat=False):
    folder = root / group / shot
    result = f'Saved/DistrictReview/Yard/{group}/{shot}/result.txt'
    loading = shot == LOAD
    seed = 1151 if risk else 1150
    records = [
        'UI map v1 FirstHill', 'PASS 0 crypt resident upstairs',
        'PASS 0 crypt palace chest reloaded' if loading else 'PASS 0 crypt fresh chest',
        'PASS 0 crypt palace trail graph',
        f'daphne seed={seed} rich={int(risk)} retreat={int(retreat)} load={int(loading)}',
        'PASS 12 crypt home chest available', 'PASS 29 crypt equipped at home',
        'PASS 62 crypt palace stair', 'daphne path 62 stop=1 at=X=0 target=X=1 left=25',
        'PASS 240 crypt walked down to workshop', 'PASS 320 crypt winch unlatched',
        'daphne puzzle 320 goal=11 weights=5,7,4' if risk else 'daphne puzzle 320 goal=8 weights=3,6,5',
        'PASS 445 crypt winch balanced', 'PASS 480 crypt route selected',
        'PASS 611 crypt landmark on foot', f'daphne landmark 611 room={7 if risk else 3}',
        'PASS 612 crypt palace briefing and patrol',
        'daphne fight 612 metres=61.13 layout=12 foes=3 rooms=3' if risk else
        'daphne fight 612 metres=53.88 layout=10 foes=1 rooms=2',
        'PASS 634 crypt map before descent', 'PASS 653 crypt workshop pause',
        'PASS 667 crypt first encounter', 'PASS 830 crypt room loot at risk',
        'crypt room 830 floor=1 slot=0 count=3 layout=12 theme=0 boss=0 treasure=1 kills=3 '
        'hp=92.4 iron=2 silver=4 amber=1 bells=0' if risk else
        'crypt room 830 floor=1 slot=0 count=2 layout=10 theme=0 boss=0 treasure=0 kills=1 '
        'hp=135.9 iron=1 silver=2 amber=0 bells=0',
    ]
    if retreat:
        records.append('PASS 865 crypt retreat confirmation')
    else:
        records.extend(['PASS 934 crypt reach chosen station', f'crypt choice 934 station={2 if loading else 1}',
                        'PASS 1250 crypt lost satchel' if loading else 'PASS 936 crypt banked at stairs'])
    records.extend(['PASS 1312 crypt safe workshop landing', 'PASS 1357 crypt loft after expedition',
                    'PASS 1377 crypt workshop chest saved'])
    if loading or retreat:
        records.append('PASS 1377 crypt chest protected after ' + ('death' if loading else 'retreat'))
    records.extend(['PASS 1418 crypt guardian bell required at forge', 'PASS 1467 crypt home travel controls',
                    'PASS 1507 crypt home quit confirmation', 'PASS 1538 crypt ready to leave again', 'PASS expedition walk', 'mixed=0', 'complete=1'])
    report = folder / result
    report.parent.mkdir(parents=True)
    proof = ('\r\n'.join(records) + '\r\n').encode('utf-8-sig')
    report.write_bytes(proof)
    run = dict(schema=1, status='passed', group=group, shot=shot, target='packaged', exit_code=0, error=None,
               build=dict(stamp='verified', git_commit='a' * 40, level='FirstHill',
                          executable='Regia-Win64-Shipping.exe', executable_sha256='2' * 64, shipping_sha256='2' * 64),
               request=dict(daphne_seed=seed, daphne_risk=risk, daphne_retreat=retreat, expedition_walk=False, frames=2160),
               evidence=dict(result=result, failed_lines=0, pass_lines=sum(r.startswith('PASS ') for r in records),
                             result_sha256=sha256(proof).hexdigest()))
    (folder / 'run.json').write_text(json.dumps(run), encoding='utf-8')
    saves = folder / 'Saved/ManganaExpeditions'
    saves.mkdir()
    goods = SOUTH if risk else WEST
    (saves / 'ChestA.sav').write_bytes(slot(1, 0) if retreat else slot(3, 1, goods))
    (saves / 'ChestB.sav').write_bytes(slot(4, 2, goods) if loading else slot(2, 1))
    return folder


@contextmanager
def changed(path, data):
    before = path.read_bytes()
    try:
        path.write_bytes(data)
        yield
    finally:
        path.write_bytes(before)


class DaphneReceipts(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.west = take(self.root, 'West', FIRST, False)
        self.west_load = take(self.root, 'West', LOAD, False)
        self.south = take(self.root, 'South', FIRST, True)
        self.south_load = take(self.root, 'South', LOAD, True)
        self.retreat = take(self.root, 'Retreat', FIRST, True, retreat=True)

    def check(self):
        return audit('West', 'South', 'Retreat', self.root)

    def test_bank_death_and_retreat(self):
        result = self.check()
        self.assertEqual(result['binary'], '2' * 64)
        for name, loot in [('west', WEST), ('south', SOUTH), ('retreat', EMPTY)]:
            entry = result[name]
            self.assertEqual(list(entry['stored'].values()), list(loot))
            self.assertEqual(entry['equipped'], 'longsword')
            self.assertEqual(entry['returns'], int(name != 'retreat'))
        self.assertEqual(result['retreat']['at_risk'], result['south']['stored'])

    def test_winch_devices_and_route_commit(self):
        # Older Iron builds emitted the pointer sequence without a device label.
        for folder, renderer, device in [(self.south, 'offscreen', 'pointer'),
                                          (self.retreat, 'offscreen', 'pointer'),
                                          (self.south, 'nullrhi', 'keyboard'),
                                          (self.west, 'offscreen', 'keyboard'),
                                          (self.south_load, 'nullrhi', 'pad'),
                                          (self.south_load, 'offscreen', 'pad')]:
            file = folder / 'run.json'
            run = json.loads(file.read_text('utf-8'))
            run['renderer'] = renderer
            run['request'].update(iron=True, logic_only=renderer == 'nullrhi')
            proof = folder / run['evidence']['result']
            original = proof.read_text('utf-8-sig')
            mode = 'null' if renderer == 'nullrhi' else 'rendered'
            label = f'daphne winch input={device} renderer={mode}\n'
            script = original.replace('PASS 320', label + 'PASS 320')
            if device == 'pointer':
                actions = ('pointer winch language', 'pointer winch language', 'right click frees cursor',
                           'reopen winch with cursor', 'pointer next lever', 'pointer previous lever')
                clicks = ''.join(f'PASS {324 + 4*i} crypt {action}\n' for i, action in enumerate(actions))
                script = script.replace('PASS 445', clicks + 'PASS 445').replace(
                    'PASS 480 crypt route selected\n', 'PASS 464 crypt pointer selected without committing\n'
                    'PASS 480 crypt route selected\nPASS 480 crypt hover preserves chosen route\n'
                    'PASS 484 crypt pointer confirm restores play\n')

            def verify(text):
                data = text.encode('utf-8-sig')
                run['evidence'].update(result_sha256=sha256(data).hexdigest(), pass_lines=data.count(b'PASS '))
                with changed(file, json.dumps(run).encode()), changed(proof, data):
                    self.check()

            with self.subTest(group=folder.name, renderer=renderer, device=device):
                verify(script)
                verify(script.replace(label, ''))
                with self.assertRaises(ValueError):
                    verify(script.replace(label, label + label))
                with self.assertRaises(ValueError):
                    verify(script.replace(f'renderer={mode}', 'renderer=wrong'))
                with self.assertRaises(ValueError):
                    verify(script.replace(f'input={device}', 'input=keyboard' if device != 'keyboard' else 'input=pointer'))
                if device == 'pointer':
                    with self.assertRaises(ValueError):
                        verify(original)
                    for line in script.splitlines(True):
                        if line.startswith('PASS ') and any(word in line for word in ('pointer ', 'hover ', 'cursor')):
                            with self.assertRaises(ValueError):
                                verify(script.replace(line, ''))
                    with self.assertRaises(ValueError):
                        verify(script.replace('480 crypt hover', '481 crypt hover'))

    def test_group_identity(self):
        for names in [('../Resident', 'South', 'Retreat'), ('West', 'west', 'Retreat'),
                      ('South', 'West', 'Retreat'), ('West', 'Retreat', 'South')]:
            with self.subTest(names=names), self.assertRaises(ValueError):
                audit(*names, self.root)
        (self.retreat.parent / LOAD).mkdir()
        with self.assertRaisesRegex(ValueError, 'reload'):
            self.check()

    def test_wrong_request_or_build(self):
        for folder, section, key, value in [
                (self.west, '', 'group', 'South'), (self.south, '', 'target', 'editor'),
                (self.south, '', 'target', 'launcher'), (self.south, 'build', 'executable', 'Regia.exe'),
                (self.west_load, '', 'shot', FIRST), (self.west, '', 'schema', True),
                (self.south_load, 'request', 'daphne_seed', 1150), (self.west, 'request', 'daphne_seed', 1150.0),
                (self.south_load, 'request', 'daphne_risk', 1), (self.west, 'request', 'daphne_risk', True),
                (self.retreat, 'request', 'daphne_retreat', False), (self.south, 'request', 'expedition_walk', True),
                (self.west, 'evidence', 'result', '../../Resident/result.txt'),
                (self.west_load, 'evidence', 'pass_lines', 2), (self.south, 'build', 'level', 'HagiaSophia'),
                (self.south, 'build', 'stamp', 'mismatch'), (self.south_load, 'build', 'git_commit', 'b' * 40),
                (self.retreat, 'build', 'shipping_sha256', '3' * 64), (self.retreat, 'build', 'git_commit', 'b' * 40)]:
            file = folder / 'run.json'
            run = json.loads(file.read_text('utf-8'))
            (run[section] if section else run)[key] = value
            with self.subTest(key=key, value=value), changed(file, json.dumps(run).encode()), self.assertRaises(ValueError):
                self.check()

    def test_duplicate_and_malformed_json(self):
        file = self.south / 'run.json'
        bad = file.read_bytes().replace(b'"daphne_seed"', b'"daphne_seed":1150,"daphne_seed"')
        for data in (bad, b'null', b'[]', b'{', b'{"request":[]}', b'\xff'):
            with self.subTest(data=data[:24]), changed(file, data), self.assertRaises(ValueError):
                self.check()

    def test_changed_reports_even_with_recomputed_digest(self):
        for folder, old, new in [
                (self.west, 'UI map v1 FirstHill', 'UI map v1 HagiaSophia'),
                (self.west, 'stop=1', 'stop=5'),
                (self.west, 'rich=0', 'rich=1'), (self.south_load, 'load=1', 'load=0'),
                (self.retreat, 'retreat=1', 'retreat=0'), (self.west, 'goal=8', 'goal=11'),
                (self.south, 'room=7', 'room=6'), (self.west, 'foes=1', 'foes=3'),
                (self.west, 'layout=10', 'layout=12'), (self.south, 'kills=3', 'kills=2'),
                (self.south, 'silver=4', 'silver=2'), (self.west_load, 'amber=0', 'amber=1'),
                (self.retreat, 'bells=0', 'bells=1'), (self.west_load, 'station=2', 'station=1'),
                (self.west, 'PASS 29', 'PASS 3'), (self.west, 'crypt room 830', 'crypt room 832'),
                (self.south, 'safe workshop landing', 'safe street landing'),
                (self.west_load, 'chest protected after death', 'chest protected after retreat'),
                (self.south, 'PASS expedition walk', 'crypt drop 980 weapon=Axe\nPASS expedition walk'),
                (self.retreat, 'retreat confirmation', 'retreat confirmation\ncrypt choice 940 station=1'),
                (self.west, 'PASS expedition walk', 'PASS expedition walk\nPASS expedition walk'),
                (self.west, 'complete=1', 'complete=0\ncomplete=1')]:
            file = folder / 'run.json'
            run = json.loads(file.read_text('utf-8'))
            proof = folder / run['evidence']['result']
            raw = proof.read_bytes()
            modified = raw.replace(old.encode(), new.encode())
            self.assertNotEqual(modified, raw)
            run['evidence']['result_sha256'] = sha256(modified).hexdigest()
            run['evidence']['pass_lines'] = modified.count(b'PASS ')
            with self.subTest(old=old), changed(file, json.dumps(run).encode()), changed(proof, modified):
                with self.assertRaises(ValueError):
                    self.check()

    def test_changed_digest(self):
        run = json.loads((self.west / 'run.json').read_text('utf-8'))
        proof = self.west / run['evidence']['result']
        proof.write_bytes(proof.read_bytes().replace(b'135.9', b'129.2'))
        with self.assertRaisesRegex(ValueError, 'report'):
            self.check()

    def test_reject_damaged_or_inconsistent_slots(self):
        for folder, key, data in [
                (self.west, 'A', slot(3, 1, SOUTH)), (self.west, 'B', slot(2, 1, WEST)),
                (self.south, 'A', slot(3, 1, SOUTH, receipt=WEST)), (self.south, 'B', slot(2, 1, equipped=0)),
                (self.west_load, 'A', slot(3, 1, WEST, rank=2)), (self.west_load, 'B', slot(4, 2, WEST, returns=2)),
                (self.south_load, 'A', slot(3, 1, SOUTH)[:-1]), (self.south_load, 'B', slot(4, 2, SOUTH) + b'!'),
                (self.retreat, 'A', slot(1, 1)), (self.retreat, 'B', slot(2, 1, SOUTH)),
                (self.retreat, 'A', slot(1, 0)[:-4] + bytes(4)), (self.west_load, 'B', slot(3, 1, WEST))]:
            file = folder / f'Saved/ManganaExpeditions/Chest{key}.sav'
            with self.subTest(folder=folder, key=key), changed(file, data), self.assertRaises(ValueError):
                self.check()

    def test_linked_slot_rejected_before_reading(self):
        file = self.west / 'Saved/ManganaExpeditions/ChestA.sav'
        try:
            os.link(file, self.root / 'other.sav')
        except OSError as error:
            self.skipTest(f'Hard links unavailable: {error}')
        with patch('daphne_receipt.read_take') as read_take:
            with self.assertRaisesRegex(ValueError, 'private file'):
                self.check()
            read_take.assert_not_called()


if __name__ == '__main__':
    unittest.main()
