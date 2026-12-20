"""Bell Vault summaries must preserve deaths and refuse stale controls."""
import json
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from vault_balance import KEYS, MODES, TARGETS, compare, find_report, parse


def example():
    lines = [f'vault run mode={i} weapon={weapon} phase=3 hp=105 time=12.45 damage=684 hits=19 '
             f'kills={TARGETS[i]} chain=14 parries=2 attacks=20 casts=3'
             for mode, weapon in KEYS for i in [MODES.index(mode)]]
    return '\n'.join(lines + ['Bell Vault checks=101 pass=1 live=33 won=33', 'success=1'])


def delayed():
    *rows, total, finished = example().splitlines()
    lines = []
    for offset in (0, 4, 8):
        for row in rows:
            if offset:
                row = row.replace('vault run', 'vault delayed')
            lines.append(f'{row} frames={offset} taken={offset * 10}')
    return '\n'.join(lines + [total, finished])


class VaultBalance(unittest.TestCase):
    def test_commandlet_name_is_explicit_and_separate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            folder = root / 'Checks/Yard/Small/VaultOnly'
            report = 'Saved/DistrictReview/VaultCheck/result.txt'
            path = folder / report
            path.parent.mkdir(parents=True)
            path.write_text(example(), encoding='utf-8')
            with self.assertRaises(ValueError):
                find_report('Small', root)
            receipt = dict(schema=1, group='Small', target='commandlet', status='passed',
                           exit_code=0, result=report, result_sha256=sha256(path.read_bytes()).hexdigest())
            (folder / 'run.json').write_text(json.dumps(receipt), encoding='utf-8-sig')
            self.assertEqual(path, find_report('Small', root))
            with self.assertRaises(ValueError):
                find_report(None, root)
            with self.assertRaises(ValueError):
                find_report('../Small', root)
            path.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                find_report('Small', root)
            path.write_text(example(), encoding='utf-8')
            (folder.parent / 'Check').mkdir()
            with self.assertRaises(ValueError):
                find_report('Small', root)

    def test_same_policy_at_three_delays(self):
        for n in (0, 4, 8):
            table = compare(parse(delayed(), n))
            self.assertEqual(len(table), 33)
            self.assertTrue(all(t['frames'] == n and t['taken'] == n * 10 for t in table))
        with self.assertRaisesRegex(ValueError, 'same input delay'):
            compare(parse(delayed(), 8), parse(delayed(), 4))
        with self.assertRaisesRegex(ValueError, 'No complete trials'):
            parse(example(), 4)

    def test_delayed_losses_are_independent(self):
        lines = delayed().splitlines()
        lines[33] = lines[33].replace('phase=3 hp=105', 'phase=4 hp=0').replace('kills=6', 'kills=3')
        result = '\n'.join(lines)
        self.assertEqual(parse(result, 4)[KEYS[0]].outcome, 'fell')
        self.assertEqual(parse(result, 8)[KEYS[0]].outcome, 'won')
        self.assertEqual(parse(result)[KEYS[0]].outcome, 'won')

    def test_spacing_counts_include_pauses_and_require_complete_grid(self):
        result = []
        for line in delayed().splitlines():
            if line.startswith('vault '):
                data = '0 streak=0 peak=1' if 'mode=1' in line else '16 streak=7 peak=4'
                line += f' combat=91 packed={data} pairs=0'
            result.append(line)
        text = '\n'.join(result)
        self.assertEqual(compare(parse(text, 8))[0]['spacing']['packed'], 16)
        self.assertEqual(parse(text, 4)['Solo', 'axe'].spacing.peak, 1)
        for old, new in [('streak=7', 'streak=19'), ('peak=1', 'peak=2'), ('peak=4', 'peak=2'),
                         ('combat=91', 'combat=15'), ('pairs=0', 'pairs=5'),
                         (' combat=91 packed=16 streak=7 peak=4 pairs=0', '')]:
            with self.subTest(field=old), self.assertRaises(ValueError):
                parse(text.replace(old, new, 1))

    def test_reject_missing_or_inconsistent_delay_controls(self):
        lines = delayed().splitlines()
        for altered in (lines[:33] + lines[34:], lines[:33] + lines[-2:],
                        lines[:66] + lines[-2:], lines[:34] + lines[33:]):
            with self.assertRaises(ValueError):
                parse('\n'.join(altered))
        for old, new in [('frames=4', 'frames=6'), ('taken=80', 'taken=-5'),
                         ('vault delayed', 'vault run'), (' frames=0 taken=0', '')]:
            with self.subTest(change=new), self.assertRaises(ValueError):
                parse(delayed().replace(old, new, 1))

    def test_includes_three_modes_and_all_weapons(self):
        rows = parse(example())
        self.assertEqual(len(rows), 33)
        self.assertEqual(rows['Passage', 'axe'].kills, 6)
        self.assertEqual(rows['Solo', 'bow'].kills, 1)
        self.assertEqual(rows['Pack', 'mace'].kills, 8)
        self.assertEqual(compare(rows)[0]['contacts'], 19)

    def test_comparison_preserves_defeat(self):
        report = example().replace('phase=3 hp=105', 'phase=4 hp=0', 1).replace('won=33', 'won=32')
        report = report.replace('kills=6', 'kills=3', 1).replace('12.45', '10.95', 2)
        result = compare(parse(report), parse(example()))
        self.assertEqual(result[0]['outcome'], 'fell')
        self.assertIsNone(result[0]['change_seconds'])
        self.assertEqual(result[1]['change_seconds'], -1.50)

    def test_bad_data(self):
        for before, after in [('sword', 'missing'), ('hits=19', 'hits=2'), ('time=12.45', 'time=nan'),
                              ('chain=14', 'chain=0'), ('kills=6', 'kills=2'), ('phase=3', 'phase=4'),
                              ('won=33', 'won=31'), ('pass=1', 'pass=0'), ('success=1', 'success=0'),
                              ('success=1', 'FAILED ignored\nsuccess=1')]:
            with self.subTest(field=before), self.assertRaises(ValueError):
                parse(example().replace(before, after, 1))

    def test_missing_and_duplicate_rows(self):
        lines = example().splitlines()
        for altered in (lines[1:], [lines[0]] + lines, lines[:-1] + lines[-2:], lines + ['success=1']):
            with self.assertRaises(ValueError):
                parse('\n'.join(altered))


if __name__ == '__main__':
    unittest.main()
