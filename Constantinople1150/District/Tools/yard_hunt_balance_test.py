"""Offline integrity and presentation checks for the hunt review."""
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from yard_hunt_balance import ALL_KEYS, CURRENT_KEYS, KEYS, describe, html, main, parse, stats


def sample():
    rows = [f'hunt {level.upper()} {build} {foe} 10.45 winner={int(level == "expert")} moves=4'
            for level, build, foe in KEYS]
    return '\n'.join(['Hunt audio cases=30 distinct=1 timing=1',
                      'checks=292 duels=108 finished=108 attackerWins=64', *rows,
                      'huntChecks=192 hunts=72 finished=72 hunterWins=48', 'success=1'])


class Hunts(unittest.TestCase):
    def test_guardians(self):
        rows = [f'hunt {d} {b} {f} 13.27 winner={int(d == "expert")} moves=5'
                for d, b, f in CURRENT_KEYS]
        stamp = ['huntChecks=372 hunts=144 finished=144 hunterWins=96', 'success=1']
        new = parse('\n'.join(rows + stamp), 'Guardians')
        self.assertEqual(stats(new)[0], '96/144')
        first = parse(sample())
        self.assertIn('72 shared matchups', html(first, new))
        self.assertIn('Keeper', html(new, first))
        self.assertIn('Lion', html(new, first))
        six = [row for row in rows if ' keeper ' not in row and ' lion ' not in row]
        prior = parse('\n'.join(six + ['huntChecks=324 hunts=108 finished=108 hunterWins=72', 'success=1']))
        self.assertIn('108 shared matchups', html(new, prior))
        self.assertIn('108 shared matchups', html(prior, new))
        with self.assertRaises(ValueError):
            parse('\n'.join(rows[:-1] + stamp))

    def test_two_rosters(self):
        extra = [f'hunt {d} {b} {f} 11.10 winner={int(d == "expert")} moves=3'
                 for d, b, f in ALL_KEYS if (d, b, f) not in KEYS]
        lines = sample().splitlines()[:-2] + extra + [
            'huntChecks=300 hunts=108 finished=108 hunterWins=72', 'success=1']
        old = parse(sample(), 'Four')
        new = parse('\n'.join(lines), 'Six')
        self.assertEqual(stats(new)[0], '72/108')
        page = html(new, old)
        self.assertIn('72 shared matchups', page)
        self.assertIn('Archer', page)
        self.assertIn('Hound', page)
        self.assertNotIn('From 48/72', page)
        self.assertIn('72 shared matchups', html(old, new))
        self.assertIn('72/108', html(new, new))
        with self.assertRaises(ValueError):
            parse('\n'.join(lines[:-3] + lines[-2:]))

    def test_audit_and_compare(self):
        first = parse('\ufeff' + sample(), 'Old')
        newer = sample().replace('10.45 winner=0 moves=4', '12.21 winner=1 moves=6', 1)
        second = parse(newer.replace('hunterWins=48', 'hunterWins=47'), 'Latest')
        self.assertEqual(len(first.rows), 72)
        self.assertEqual(stats(first), ('48/72', '10.45s', '4', '0'))
        self.assertEqual(stats(second), ('47/72', '10.45s', '4', '0'))
        with redirect_stdout(StringIO()) as out:
            describe(second, first)
        self.assertIn('W 10.45s / 4 -> L 12.21s / 6', out.getvalue())
        self.assertIn('Warden against Ferryman, +1.76s', out.getvalue())
        self.assertIn('Winner changes · 1 total', out.getvalue())
        page = html(second, first)
        self.assertEqual(page.count('<table>'), 6)
        self.assertEqual(page.count('class="loss flip"'), 1)
        self.assertEqual(page.count('<td class="win'), 47)
        self.assertNotIn('<script', page)
        self.assertNotIn('<invalid>', html(parse(sample(), '<invalid>')))

    def test_moves_only_and_older_run(self):
        first = parse(sample().split('\n', 1)[1])
        second = parse(sample().replace('moves=4', 'moves=1', 1))
        self.assertEqual(stats(second)[3], '1')
        self.assertIn('From W 10.45s / 4</small>W 10.45s / 1', html(second, first))
        self.assertNotIn('class="win flip"', html(second, first))

    def test_incomplete_and_malformed(self):
        lines = sample().splitlines()
        for data in [lines[3:], lines[:-1], lines[:2] + lines[3:], [lines[2]] + lines,
                     lines[:-2] + lines[-1:], lines[:-1] + lines[-2:],
                     ['FAILED hunt progress'] + lines, ['success=0'] + lines, lines + ['success=1']]:
            with self.assertRaises(ValueError):
                parse('\n'.join(data))
        for search, replacement in [
            ('moves=4', 'moves=0'), ('moves=4', 'moves=-1'), ('10.45', '0.00'),
            ('10.45', '70.01'), ('10.45', 'nan'), ('winner=0', 'winner=-1'),
            ('warden', 'mystery'), ('ferryman', 'gryphon'), ('EASY', 'invalid'),
            ('huntChecks=192', 'huntChecks=1'), ('hunts=72', 'hunts=73'),
            ('finished=72', 'finished=71'), ('hunterWins=48', 'hunterWins=49'),
            ('success=1', 'success=0')]:
            with self.subTest(change=replacement), self.assertRaises(ValueError):
                parse(sample().replace(search, replacement, 1))

    def test_export_preserves_existing_file(self):
        with TemporaryDirectory() as tmp, redirect_stdout(StringIO()), redirect_stderr(StringIO()):
            report = Path(tmp) / 'Example' / 'Check' / 'result.txt'
            report.parent.mkdir(parents=True)
            report.write_text(sample(), encoding='utf-8-sig')
            output = Path(tmp) / 'hunt.html'
            with patch('yard_hunt_balance.find_report', return_value=report), \
                    patch('sys.argv', ['hunt', '--group', 'Example', '--html', str(output)]):
                main()
                self.assertIn('Hunt balance · Example', output.read_text(encoding='utf-8'))
                output.write_text('keep', encoding='utf-8')
                with self.assertRaises(SystemExit):
                    main()
                self.assertEqual(output.read_text(encoding='utf-8'), 'keep')


if __name__ == '__main__':
    unittest.main()
