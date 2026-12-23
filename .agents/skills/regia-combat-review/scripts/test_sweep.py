"""Turn, hit pause, translation and interruption controls for the sweep report."""
import json
import math
from pathlib import Path
import tempfile
import unittest

from test_motion import receipt
import sweep


def clip(travel=0, guard=False, short=False):
    # Wind-up ends on the fourth tick. One additional display frame holds the
    # contact. Loading and returning to guard should stay out of the measured arc.
    angles = [15, 90, 45, 0, 0, -45, -90, 15]
    clocks = [0, 1, 2, 3, 3, 4, 5, 6]
    rows = ['participant 0 1 keeper', 'participant 0 2 hound']
    for f, (angle, tick) in enumerate(zip(angles, clocks)):
        if f == 3:
            kind = 'guard' if guard else 'hit'
            rows += ['event 3 4 swing cut 0 0 1', f'event 3 5 {kind} cut 0 1 10',
                     'event 3 6 hit cut 0 2 5']
        idle = short and f > 5
        x = tick * travel
        y = math.sin(math.radians(angle)) * 100
        u = math.cos(math.radians(angle)) * 100
        stamp = tick/30
        rows.append(f'vault {f} 1 {stamp:.4f} sword {"idle" if idle else "light"} '
                    f'100 90 80 {15 if f >= 3 else 0} 2 0 0 {x} 0 -54')
        if idle:
            continue
        rows.append(f'blade {f} sword light {stamp:.4f} .1 .215 1 '
                    f'{x} 0 0 {x} 0 100 {u+x:.3f} {y:.3f} 100 '
                    f'{x} 10 100 {x} 0 100 30 190 100 0 0 75 0 100 100 0 160')
    return rows + ['PASS vault encounter', 'complete=1']


class Sweeps(unittest.TestCase):
    def record(self, rows):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        return receipt(Path(scratch.name), rows)

    def test_lead_one_per_swing(self):
        hit, = sweep.inspect(self.record(clip()))['contacts']
        self.assertEqual((hit['frame'], hit['serial'], hit['creature']), (3, 5, 'keeper'))
        obs = hit['observed']
        self.assertEqual(obs['frames'], [1, 6])
        self.assertEqual(obs['blade_deg'], 180)
        self.assertEqual((obs['approach_deg'], obs['departure_deg']), (90, 90))
        self.assertEqual((obs['holds'], obs['active_ms'], obs['display_ms']), (1, 133.4, 166.7))
        self.assertAlmostEqual(obs['tip_cm'], 800*math.sin(math.pi/8), delta=.03)
        self.assertIsNone(obs['shoulders_deg'])
        self.assertIsNone(obs['stance_deg'])

    def test_one_pose_target_and_two_victims(self):
        hit, = sweep.inspect(self.record(clip()))['contacts']
        self.assertEqual(hit['targets'], [1])
        self.assertEqual([(e['serial'], e['target'], e['creature'], e['amount'])
                          for e in hit['outgoing_at_frame']], [(5, 1, 'keeper', 10), (6, 2, 'hound', 5)])

    def test_coincident_damage_is_not_attributed_to_the_blade(self):
        rows = clip(guard=True)
        i = rows.index('event 3 6 hit cut 0 2 5')
        rows[i:i+1] = ['event 3 6 hit fire 0 2 5', 'event 3 7 kill fire 0 2 5',
                       'event 3 8 crit cut 1 0 9', 'event 3 9 hit cut 1 2 3']
        hit, = sweep.inspect(self.record(rows))['contacts']
        self.assertEqual((hit['serial'], hit['kind'], hit['amount']), (5, 'guard', 10))
        self.assertEqual([(e['serial'], e['type']) for e in hit['outgoing_at_frame']], [(5, 'cut'), (6, 'fire')])

    def test_peak_frames_bracket_impact_and_ignore_the_hold(self):
        hit, = sweep.inspect(self.record(clip(20)))['contacts']
        obs = hit['observed']
        for side, frame in [('approach_peak', 2), ('departure_peak', 5)]:
            self.assertEqual(obs[side]['frame'], frame)
            self.assertEqual(obs[side]['blade_deg'], 45)
            self.assertAlmostEqual(obs[side]['tip_cm'], 200*math.sin(math.pi/8), delta=.01)

    def test_root_translation_changes_world_tip_only(self):
        path = sweep.inspect(self.record(clip(20)))['contacts'][0]['observed']
        self.assertEqual((path['root_cm'], path['haft_cm']), (80, 0))
        self.assertAlmostEqual(path['tip_cm'], 800*math.sin(math.pi/8), delta=.03)
        self.assertGreater(path['world_tip_cm'], path['tip_cm'])

    def test_shortened_recovery(self):
        hit, = sweep.inspect(self.record(clip(short=True)))['contacts']
        self.assertIsNone(hit['observed'])

    def test_guard_stays_separate(self):
        hit, = sweep.inspect(self.record(clip(guard=True)))['contacts']
        self.assertEqual(hit['kind'], 'guard')

    def test_reject_inconsistent_target_and_contact_clock(self):
        for label, changed in [('.215 1 ', '.215 2 '), ('.1 .215', '.11 .215')]:
            lines = [s.replace(label, changed) if s.startswith('blade 3 ') else s for s in clip()]
            with self.assertRaises(ValueError):
                sweep.inspect(self.record(lines))

    def test_require_rendered_receipt(self):
        path = self.record(clip())
        run = json.loads(path.read_text())
        run['request']['logic_only'] = True
        path.write_text(json.dumps(run))
        with self.assertRaisesRegex(ValueError, 'rendered'):
            sweep.inspect(path)


if __name__ == '__main__':
    unittest.main()
