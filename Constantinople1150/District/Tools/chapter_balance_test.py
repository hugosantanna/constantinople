"""Exercise the native chapter encounter report with compact deterministic waves."""
import unittest

import chapter_balance as cb


def fixture():
    lines = []
    for tier, build, step, policy in cb.KEYS:
        maximum = 150
        end = maximum
        for index in range(1, cb.ROOMS[step][1] + 1):
            start = min(maximum, end + 12)
            end = start - 22
            spell = 'Flame' if policy == 'magic' else 'None'
            lines.append(f'chapter {build} step={step} enemy={index} seconds=4.67 winner=0 '
                         f'hp={end}.0 actions=3 tier={tier.capitalize()} start={start}.0 '
                         f'max={maximum}.0 foe=0.0 stamina=20.0 policy={policy} '
                         f'red={int(policy != "light")} spell={spell} casts={int(policy == "magic")}')
    return lines + ['success=1']


class Encounters(unittest.TestCase):
    def setUp(self):
        self.rows = fixture()

    def test_complete(self):
        result = cb.read(self.rows)
        self.assertEqual(len(result), 90)
        self.assertEqual(sum(map(len, result.values())), 180)
        self.assertEqual(result['expert', 'scout', 4, 'light'][-1].hp, 88)
        self.assertEqual(result['regular', 'breaker', 6, 'magic'][0].spell, 'flame')
        self.assertEqual(len(tuple(cb.summaries(result))), 24)

    def test_loss_ends_the_aisle(self):
        self.rows[3] = self.rows[3].replace('winner=0 hp=118.0', 'winner=1 hp=0.0').replace(
            'foe=0.0', 'foe=27.0')
        with self.assertRaisesRegex(ValueError, 'enemy order'):
            cb.read(self.rows)
        del self.rows[4:7]
        result = cb.read(self.rows)
        room = result['easy', 'warden', 4, 'light']
        self.assertFalse(room[-1].won)
        self.assertEqual(len(room), 2)
        self.assertIn('Fell at 2/5', cb.html(result, 'Take'))

    def test_omitted_or_duplicated_enemy(self):
        for index in (0, 1, 4, 6, 7, 8, 9, len(self.rows)-2):
            with self.subTest(index=index):
                for substitute in ([], [self.rows[index]]*2):
                    with self.assertRaises(ValueError):
                        cb.read(self.rows[:index] + substitute + self.rows[index+1:])

    def test_failure_truncation_and_trailing_rows(self):
        for ending in ([], ['success=0'], ['FAILED chapter', 'success=1'],
                       ['success=1', 'success=1'], ['success=1', self.rows[8]]):
            with self.assertRaises(ValueError):
                cb.read(self.rows[:-1] + ending)

    def test_timing_roles_and_result(self):
        for needle, wrong in (('warden', 'founder'), ('4.67', '65.10'), ('winner=0', 'winner=1'),
                              ('foe=0.0', 'foe=10.0'), ('step=2', 'step=7'), ('policy=light', 'policy=magic'),
                              ('spell=None', 'spell=spark'), ('red=0', 'red=1'), ('actions=3', 'actions=nan')):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                cb.read([self.rows[0].replace(needle, wrong)] + self.rows[1:])

    def test_spells_and_resources(self):
        for needle, wrong in (('casts=1', 'casts=0'), ('Flame', 'None'), ('red=1', 'red=4')):
            with self.subTest(wrong=wrong), self.assertRaises(ValueError):
                cb.read(self.rows[:9] + [self.rows[9].replace(needle, wrong)] + self.rows[10:])

    def test_wave_recovery(self):
        self.rows[1] = self.rows[1].replace('start=140.0', 'start=140.1')
        cb.read(self.rows)
        self.rows[1] = self.rows[1].replace('start=140.1', 'start=150.0')
        with self.assertRaisesRegex(ValueError, 'carry forward'):
            cb.read(self.rows)

    def test_matching_baseline(self):
        self.rows[8] = self.rows[8].replace('150.0', '156.0')
        with self.assertRaisesRegex(ValueError, 'starting health'):
            cb.read(self.rows)

    def test_escapes_and_tables(self):
        page = cb.html(cb.read(self.rows), 'test <script>&')
        self.assertIn('test &lt;script&gt;&amp;', page)
        self.assertNotIn('<script', page)
        self.assertNotIn('<!--', page)
        self.assertEqual(page.count('<details'), 54)
        self.assertEqual(page.count('· Keeper rematches'), 3)
        self.assertEqual(page.count('18 / 18 rooms cleared'), 3)


if __name__ == '__main__':
    unittest.main()
