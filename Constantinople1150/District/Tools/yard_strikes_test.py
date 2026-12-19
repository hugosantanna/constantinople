"""Synthetic gear contacts. No game install, frames or audio files required."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from yard_balance import find_report
from yard_strikes import WEAPONS, describe, parse


def sample(offset=0):
    frames = []
    sounds = ['frame\tkind\tactor\tweapon\tspell\tframes']
    for n, weapon in enumerate(WEAPONS):
        begin = 60*n
        delay = 39 if weapon in ('bow', 'longbow') else 10
        impact = 7 + delay + (offset if n == 0 else 0)
        sounds.append(f'{begin+impact}\timpact\t0\t{weapon}\tNone\t14720')
        for i in range(60):
            act = 'draw' if weapon in ('bow', 'longbow') else 'Light'
            if i < 7:
                act = 'idle'
            hp = 140 if i < impact else 119.5
            if weapon == 'emberblade' and i > impact + 3:
                hp -= 2.3
            frames.append(f'{begin+i} arena {weapon} {act} 0.000 160.0 longsword idle 0.000 {hp:.1f} 150.0 fight')
    return '\n'.join([*frames, 'mixed=1', 'complete=1']), '\n'.join(sounds), 'TestGear\t120\t660'


class Contact(unittest.TestCase):
    def test_report(self):
        rows = parse(*sample())
        self.assertEqual(len(rows), 11)
        self.assertEqual(rows['sword'].impact, 17)
        self.assertEqual(rows['sword'].delay, 10)
        self.assertEqual(rows['longbow'].delay, 39)
        self.assertEqual(rows['emberblade'].first_hp, 20.5)
        self.assertEqual(rows['emberblade'].later_hp, 2.3)
        out = StringIO()
        with redirect_stdout(out):
            describe(parse(*sample(1)), rows)
        self.assertIn('1 of 11 weapons changed', out.getvalue())
        self.assertIn('delay +1 frame ', out.getvalue())

    def test_bad_take(self):
        log, cues, stamps = sample()
        for original, change in [
            ('complete=1', 'FAILED clock\ncomplete=1'), ('complete=1', 'complete=0'),
            ('complete=1', 'complete=1\ncomplete=1'), ('1 arena', '2 arena'),
            ('sword idle', 'staff idle'), ('7 arena sword Light', '7 arena sword idle'),
            ('0 arena', '0 result'), ('160.0', 'nan'), ('140.0', '139.9'),
            ('140.0', 'inf'), ('150.0', 'nan'), ('119.5', '119.0'),
        ]:
            with self.subTest(original=original, change=change), self.assertRaises(ValueError):
                parse(log.replace(original, change, 1), cues, stamps)
        with self.assertRaises(ValueError):
            parse(log, cues, stamps.replace('660', '659'))

    def test_bad_sound(self):
        log, cues, stamps = sample()
        for broken in [cues.replace('17\timpact', '16\timpact', 1),
                       cues.replace('impact', 'fire', 1),
                       cues.replace('impact\t0', 'impact\t1', 1),
                       cues.replace('weapon', 'kit'),
                       cues + '\n' + cues.splitlines()[-1]]:
            with self.assertRaises(ValueError):
                parse(log, broken, stamps)

    def test_separate_reports(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for shot in ('TestGear', 'Check'):
                path = root/f'Checks/Yard/Shared/{shot}/Saved/DistrictReview/Yard/Shared/{shot}/result.txt'
                path.parent.mkdir(parents=True)
                path.touch()
                self.assertEqual(find_report('Shared', root, shot), path)
            with self.assertRaises(ValueError):
                find_report('Shared', root, '../incorrect')


if __name__ == '__main__':
    unittest.main()
