"""Small, synthetic commandlet receipts. The tests never run the engine."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest

import crypt_balance as balance


def example(delay=4, all_lost=False):
    lines = ['Regia Bell Vault commandlet']
    for route, door in (('standard', 2), ('coffer', 3)):
        for rank in (1, 4):
            base = f'crypt balance weapon=sword rank={rank} route={route} seed=1 floor=1 delay={delay}'
            first = (base + ' room=1 roomSeed=100 layout=7 treasure=0 boss=0 kind=sentinel foes=1'
                     ' enemyHP=100 enemyPower=15.4 seconds=3.30 pressure=1.20 overlap=0.00 startHP=160.0'
                     f' flasks=2 used=0 station={door} x=875 y=316')
            if all_lost:
                lines.append(first + ' dealt=40 hp=0 loss=160 alive=1 near=0 walk=0 outcome=loss stage=death')
                continue
            lines.append(first + f' dealt=100 hp=160 loss=0 alive=0 near={door} walk=2.37 outcome=win stage=advance')
            last = (base + f' room=2 roomSeed={door} layout=9 treasure={int(door == 3)} boss=1 kind=keeper'
                    ' foes=1 enemyHP=454 enemyPower=23.6 pressure=2.0 overlap=0 startHP=160.0'
                    ' flasks=2 used=0 station=1 x=884 y=-314')
            if door == 3 and rank == 1:
                lines.append(last + ' seconds=5 dealt=90 hp=0 loss=160 alive=1 near=0 walk=0 outcome=loss stage=death')
            else:
                lines.append(last + f' seconds={10 if rank == 1 else 8} dealt=454 hp=141 loss=19 alive=0'
                             ' near=1 walk=2.47 outcome=win stage=bank')
    totals = 'rooms=4 wins=0 losses=4 deposits=0' if all_lost else 'rooms=8 wins=7 losses=1 deposits=3'
    return '\n'.join([*lines, f'PASS crypt sweep runs=4 {totals} stalls=0 errors=0', 'success=1', ''])


class CryptBalance(unittest.TestCase):
    def test_delays_and_paired_clears(self):
        for delay in (0, 4, 8):
            summary = balance.summarize(*balance.parse(example(delay)))
            self.assertEqual(summary['delay'], delay)
            self.assertEqual(summary['routes']['coffer']['deaths'], 1)
            self.assertEqual(summary['routes']['coffer']['deposits_by_rank'], {'1': 0, '4': 1})
            self.assertEqual(summary['weapons']['sword']['deposits'], 3)
            self.assertEqual(summary['boss_floors']['1']['seconds'], 8)
            self.assertEqual(summary['boss_floors']['1']['loss'], 19)
            self.assertEqual(summary['rank4_minus_rank1']['matched_clears'], 3)
            self.assertEqual(summary['rank4_minus_rank1']['seconds'], 0)
        lost = balance.summarize(*balance.parse(example(all_lost=True)))
        self.assertEqual(lost['totals']['losses'], 4)
        self.assertEqual(lost['boss_floors'], {})
        self.assertIsNone(lost['rank4_minus_rank1']['seconds'])

    def test_legacy_and_alternate_pilots(self):
        settings = dict(first=1, count=1, floors=1, weapons='sword', delay=4)
        original = example()
        self.assertEqual(balance.summarize(*balance.parse(original, settings))['pilot'], 'baseline')

        def label(name):
            return original.replace('commandlet\n', f'commandlet\ncrypt pilot {name}\n')

        for pilot in ('nokite', 'earlyguard'):
            chosen = settings | dict(pilot=pilot)
            for receipt in (chosen, None):
                self.assertEqual(balance.summarize(*balance.parse(label(pilot), receipt))['pilot'], pilot)
            with self.assertRaisesRegex(ValueError, 'pilot'):
                balance.parse(original, chosen)
            with self.assertRaisesRegex(ValueError, 'pilot'):
                balance.parse(label(pilot), settings)
        for invalid in ('unknown', '', 'baseline', 'earlyguard\ncrypt pilot nokite'):
            with self.assertRaises(ValueError):
                balance.parse(label(invalid))

    def test_progression_and_trial_coverage(self):
        lines = example().splitlines()
        for variant in (lines[:1] + lines[2:], lines[:2] + lines[3:], lines[:3] + lines[1:],
                        lines[:2] + lines[1:], lines[:9] + lines[1:], lines[:9] + lines[8:]):
            with self.assertRaises(ValueError):
                balance.parse('\n'.join(variant))
        # Consistent totals alone cannot certify a missing weapon/rank/route combination.
        subset = '\n'.join(lines[:1] + lines[3:]).replace(
            'runs=4 rooms=8 wins=7 losses=1 deposits=3', 'runs=3 rooms=6 wins=5 losses=1 deposits=2')
        with self.assertRaisesRegex(ValueError, 'Missing'):
            balance.parse(subset)
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            balance.parse('\n'.join(lines[:5] + lines[1:3] + lines[5:]))

    def test_next_floor_starts_at_one_and_keeps_the_bonus_flask(self):
        lines = example().splitlines()
        deeper = [lines[0]]
        for i, door in ((1, 2), (3, 2), (5, 3), (7, 3)):
            first, boss = lines[i:i+2]
            boss = boss.replace('station=1', f'station={door}').replace('near=1', f'near={door}')
            deeper.extend([first, boss.replace('stage=bank', 'stage=advance')])
            if 'stage=death' not in boss:
                entry = first.split(' dealt=')[0].replace('floor=1', 'floor=2').replace('flasks=2', 'flasks=3')
                if door == 3:
                    entry = entry.replace('treasure=0', 'treasure=1')
                deeper.append(entry + ' dealt=10 hp=0 loss=160 alive=1 near=0 walk=0 outcome=loss stage=death')
        deeper.extend(['PASS crypt sweep runs=4 rooms=11 wins=7 losses=4 deposits=0 stalls=0 errors=0', 'success=1'])
        two = '\n'.join(deeper)
        self.assertEqual(balance.parse(two)[1]['losses'], 4)
        for text in (two.replace('floor=2', 'floor=3'), two.replace('flasks=3', 'flasks=2')):
            with self.assertRaises(ValueError):
                balance.parse(text)

    def test_inconsistent_data(self):
        for old, new in [('delay=4', 'delay=8'), ('floor=1', 'floor=2'), ('room=2 ', 'room=3 '),
                         ('station=2', 'station=3'), ('near=2', 'near=1'), ('treasure=1', 'treasure=0'),
                         ('flasks=2', 'flasks=1'), ('loss=160', 'loss=0'), ('roomSeed=100', 'roomSeed=99'),
                         ('outcome=win', 'outcome=stall'), ('outcome=win', 'outcome=error'),
                         ('stage=bank', 'stage=advance'), ('stage=death', 'stage=bank'), ('hp=0 ', 'hp=1 '),
                         ('pressure=1.20', 'pressure=nan'), ('overlap=0.00', 'overlap=2.00'),
                         ('seconds=3.30', 'seconds=3 seconds=3'), ('wins=7', 'wins=8'),
                         ('stalls=0', 'stalls=1'), ('success=1', 'success=0'), ('PASS crypt', 'FAILED crypt')]:
            with self.subTest(change=new), self.assertRaises(ValueError):
                balance.parse(example().replace(old, new, 1))
        with self.assertRaises(ValueError):
            balance.parse(example(2))
        failed = example().replace('outcome=win stage=advance', 'outcome=stall stage=door', 1)
        with self.assertRaisesRegex(ValueError, 'stall at door'):
            balance.parse(failed.replace('success=1', 'success=0').replace('PASS crypt', 'FAILED crypt'))

    def test_paired_pilot_receipts(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            engine = dict(executable_sha256='1' * 64, editor_module_sha256='2' * 64)
            settings = dict(first=1, count=1, floors=1, delay=4, weapons='sword')

            def record(group, text, plan=settings, build=engine):
                path = root / 'Checks/Yard' / group / 'CryptBalance' / balance.RESULT
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
                data = dict(schema=1, group=group, target='commandlet', renderer='nullrhi', status='passed',
                            exit_code=0, crypt=plan, result=balance.RESULT, build=build,
                            result_sha256=sha256(path.read_bytes()).hexdigest())
                (path.parents[3] / 'run.json').write_text(json.dumps(data), encoding='utf-8')
                return path

            def comparison(name='Guard', ref='Control'):
                return balance.read(name=name, against=ref, root=root)['comparison']

            record('Control', example(all_lost=True))
            guard = example().replace('commandlet\n', 'commandlet\ncrypt pilot earlyguard\n')
            target = settings | dict(pilot='earlyguard')
            path = record('Guard', guard, target)
            result = comparison()
            self.assertEqual((result['group'], result['pilot'], result['delay']), ('Control', 'baseline', 4))
            self.assertEqual(result['groups']['all'],
                             dict(runs=4, shared_rooms=4, before=0, after=3, gained=3, lost=0))
            self.assertEqual(result['groups']['other'], result['groups']['sword'])
            self.assertEqual(result['groups']['rank_1']['gained'], 1)
            self.assertEqual(result['groups']['rank_4']['gained'], 2)
            self.assertEqual(result['groups']['standard']['gained'], 2)
            self.assertEqual(comparison('Control', 'Guard')['groups']['coffer']['lost'], 1)
            with self.assertRaisesRegex(ValueError, 'named receipts'):
                balance.read(result=path, against='Control', root=root)
            record('Lag', example(8), settings | dict(delay=8))
            self.assertEqual(comparison('Lag')['groups']['all']['after'], 3)
            with self.assertRaisesRegex(ValueError, 'separately'):
                comparison('Lag', 'Guard')
            for build in ({}, engine | dict(editor_module_sha256='3' * 64), engine | dict(executable_sha256=None)):
                record('Bad', example(), settings, build)
                with self.assertRaisesRegex(ValueError, 'editor'):
                    comparison('Bad')
            record('First', example(all_lost=True), settings | dict(floors=4))
            with self.assertRaisesRegex(ValueError, 'target floor'):
                comparison('First')
            record('Other', example().replace('sword', 'bow'), settings | dict(weapons='bow'))
            with self.assertRaisesRegex(ValueError, 'weapons'):
                comparison('Other')
            record('Moved', example().replace('layout=7', 'layout=4'))
            with self.assertRaisesRegex(ValueError, 'Changed encounter'):
                comparison('Moved')
            # Same total, different deposits. Reordering ranks cannot fake an improvement.
            swapped = example().replace('rank=1', 'rank=x').replace('rank=4', 'rank=1').replace('rank=x', 'rank=4')
            record('Swapped', swapped)
            record('Steady', example())
            paired = comparison('Swapped', 'Steady')['groups']['all']
            self.assertEqual(paired, dict(runs=4, shared_rooms=8, before=3, after=3, gained=1, lost=1))
            self.assertEqual(comparison('Other', 'Other')['groups']['bows']['runs'], 4)
            path.write_bytes(path.read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'receipt'):
                comparison('Control', 'Guard')

    def test_named_receipt_and_detached_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / 'Checks/Yard/Walk/CryptBalance'
            path = folder / balance.RESULT
            path.parent.mkdir(parents=True)
            path.write_text(example(), encoding='utf-8-sig')
            self.assertFalse(balance.read(result=path)['receipt_verified'])
            settings = dict(first=1, count=1, floors=1, delay=4, weapons='sword')
            run = dict(schema=1, group='Walk', target='commandlet', renderer='nullrhi', status='passed',
                       exit_code=0, crypt=settings, result=balance.RESULT, result_sha256=sha256(path.read_bytes()).hexdigest())
            receipt = folder / 'run.json'
            receipt.write_text(json.dumps(run), encoding='utf-8-sig')
            self.assertTrue(balance.read(name='Walk', root=root)['receipt_verified'])
            with self.assertRaises(ValueError):
                balance.read(name='../Walk', root=root)
            for change in [dict(status='failed'), dict(exit_code=2), dict(result='../result.txt'), dict(group='Other'),
                           *(dict(crypt=settings | delta) for delta in [dict(count=2), dict(first=2), dict(floors=3),
                                                                       dict(delay=0), dict(weapons='all')])]:
                receipt.write_text(json.dumps(run | change), encoding='utf-8')
                with self.subTest(change=change), self.assertRaises(ValueError):
                    balance.read(name='Walk', root=root)
            receipt.write_text(json.dumps(run), encoding='utf-8')
            path.write_bytes(path.read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'receipt'):
                balance.read(name='Walk', root=root)


if __name__ == '__main__':
    unittest.main()
