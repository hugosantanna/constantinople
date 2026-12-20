"""Bell Vault summaries must preserve deaths and refuse stale controls."""
import unittest

from vault_balance import KEYS, MODES, TARGETS, compare, parse


def example():
    lines = [f'vault run mode={i} weapon={weapon} phase=3 hp=105 time=12.45 damage=684 hits=19 '
             f'kills={TARGETS[i]} chain=14 parries=2 attacks=20 casts=3'
             for mode, weapon in KEYS for i in [MODES.index(mode)]]
    return '\n'.join(lines + ['Bell Vault checks=101 pass=1 live=33 won=33', 'success=1'])


class VaultBalance(unittest.TestCase):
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
