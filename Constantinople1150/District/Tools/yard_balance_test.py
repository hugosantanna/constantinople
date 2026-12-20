"""Exercise the read-only matchup report with synthetic Unreal output."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from yard_balance import KEYS, describe, find_report, parse


def sample():
    return '\n'.join([f'duel {level.upper()} {player} {trainer} 10.25 winner=0'
                     for level, player, trainer in KEYS] +
                     ['checks=292 duels=108 finished=108 attackerWins=108', 'success=1'])


class Balance(unittest.TestCase):
    def test_full_comparison(self):
        first = parse(sample())
        second = parse(sample().replace('10.25 winner=0', '11.35 winner=1', 1)
                       .replace('attackerWins=108', 'attackerWins=107'))
        buf = StringIO()
        with redirect_stdout(buf):
            describe(second, first)
        self.assertIn('35/36 wins', buf.getvalue())
        self.assertIn('easy / warden / warden   W 10.25 -> L 11.35   +1.10s', buf.getvalue())

    def test_reject_partial_or_inconsistent(self):
        rows = sample().splitlines()
        for bad in (rows[1:], rows[:-1], [rows[0]]+rows, rows[:-2]+rows[-1:]):
            with self.assertRaises(ValueError):
                parse('\n'.join(bad))
        for text in ('nan', '-2', '0.00', '1.04 winner=-1', '4.02 winner=1'):
            with self.subTest(row=text), self.assertRaises(ValueError):
                parse(sample().replace('10.25 winner=0', text, 1))
        with self.assertRaises(ValueError):
            parse(sample().replace('success=1', 'success=0'))

    def test_reports(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                find_report('../elsewhere', root)
            with self.assertRaises(ValueError):
                find_report(None, root)
            for base in (root, root/'Checks/Yard/Pass/Check'):
                path = base/'Saved/DistrictReview/Yard/Pass/Check/result.txt'
                path.parent.mkdir(parents=True)
                path.write_text(sample(), encoding='utf8')
                if base == root:
                    self.assertEqual(find_report(None, root), path)
                    self.assertEqual(find_report('Pass', root), path)
            with self.assertRaises(ValueError):
                find_report('Pass', root)
            self.assertEqual(len(parse(find_report(None, root).read_text('utf8'))), 108)


if __name__ == '__main__':
    unittest.main()
