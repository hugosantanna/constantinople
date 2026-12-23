"""Motion regression controls using synthetic poses and verified Yard receipts."""
from hashlib import sha256
import json
import math
from pathlib import Path
import tempfile
import unittest

import contact
import motion


def fixture(angle=180, actor=2, body=True, stride=True, run=0., lift=2.):
    """Two attacks separated by a single abrupt yaw step, with idle at both ends."""
    rows = []
    for f in range(8):
        y = math.radians(angle if f >= 4 else 0)
        c, s = math.cos(y), math.sin(y)

        def xyz(a, b, z):
            return f'{f*run+c*a-s*b:.2f} {s*a+c*b:.2f} {z:.2f}'

        feet, haft, tip = xyz(0, 0, 0), xyz(20, 0, 90), xyz(100, 0, 90)
        weapon = f'{feet} {haft} {tip}'
        idle = f in (0, 7)
        act = 'idle' if idle else 'light'
        rows.append(f'vault {f} 1 {f/30:.3f} sword {act} 100 100 100 0 2 0 0 0 0 -54')
        if body:
            rows.append(f'motion {f} {weapon} {xyz(0,0,80)} {xyz(0,-20,120)} '
                        f'{xyz(0,20,120)} {xyz(12,20,100)}')
        if idle:
            continue
        t = (f-1) % 3
        target = actor if f >= 4 else 1
        dims = ' 30 120 100 0 0 100 0 90 100 0 110' if target else ''
        rows.append(f'blade {f} sword Light {t/30:.4f} .0333 .1 {target} {weapon} '
                    f'{xyz(10,-15,90)} {haft}{dims}')
        if stride:
            rows.append(f'stride {f} {int(f>=4)} {t/3:.4f} 0 0 {feet} '
                        f'{xyz(0,-10,9)} {xyz(0,10,9)} {xyz(0,-10,lift)} {xyz(0,10,2)}')
    return rows + ['PASS vault encounter', 'complete=1']


def report(rows, frame=None):
    states, _ = contact.timeline(rows, 8)
    return motion.measure(rows, states, frame)[0]


def receipt(root, rows, *, weapon='sword'):
    relative = contact.RECEIPT.format('Study', 'VaultPack')
    txt = root / relative
    txt.parent.mkdir(parents=True)
    txt.write_text('\n'.join(rows), encoding='utf-8')
    run = dict(schema=1, status='passed', exit_code=0, group='Study', shot='VaultPack',
               language='en', target='packaged', renderer='offscreen',
               request=dict(fps=30, frames=8, width=1280, height=720, vault_weapon=weapon),
               build=dict(stamp='verified', git_commit='a'*40, shipping_sha256='b'*64),
               evidence=dict(result=relative, result_sha256=sha256(txt.read_bytes()).hexdigest()))
    path = root / 'run.json'
    path.write_text(json.dumps(run), encoding='utf-8')
    return path


class Motion(unittest.TestCase):
    def test_native_grip_tracks_each_light_and_heavy_cut(self):
        lines = []
        for row in fixture(angle=0):
            words = row.split()
            if words[0] in ('motion', 'blade'):
                row = row.replace('100.00 0.00 90.00', '125.20 0.00 90.00')
            if words[0] in ('vault', 'blade'):
                row = row.replace(' sword ', ' longsword ')
                if int(words[1]) >= 4:
                    row = row.replace(' light ', ' heavy ').replace(' Light ', ' Heavy ')
            if words[0] == 'stride' and int(words[1]) >= 4:
                words[2] = '3'  # Heavy footwork
                row = ' '.join(words)
            if words[0] == 'blade':
                lines.append('grip SM_Rosette_Regia M_Rosette lods=3 side=0 haft_cm=0.000 tip_cm=0.000 '
                             f'right_cm=0.001 left_cm=0.002 frame={words[1]}')
                row = row.replace('10.00 -15.00 90.00', '-5.50 0.00 90.00')
            lines.append(row)
        grip = report(lines)['longsword_grip']
        self.assertEqual(grip['frames'], 6)
        self.assertEqual(grip['peak']['left_cm'], .002)
        marker = next(r for r in lines if r.startswith('grip '))
        for bad in (lines + [marker], [r for r in lines if r != marker],
                    [r.replace('side=0', 'side=1') for r in lines],
                    [r.replace('0.002 frame=', '0.501 frame=') for r in lines],
                    [r.replace('-5.50 0.00 90.00', '-4.50 0.00 90.00') for r in lines],
                    [r.replace('125.20 0.00 90.00', '124.20 0.00 90.00') for r in lines]):
            with self.assertRaises(ValueError):
                report(bad)
        # Older baselines remain comparable, but cannot prove what mesh was drawn.
        with tempfile.TemporaryDirectory() as folder:
            current = receipt(Path(folder) / 'new', lines, weapon='longsword')
            prior = receipt(Path(folder) / 'old', [r for r in lines if not r.startswith('grip ')], weapon='longsword')
            self.assertIn('delta', motion.inspect(current, prior, require_grip=True))
            with self.assertRaisesRegex(ValueError, 'No rendered longsword'):
                motion.inspect(prior, require_grip=True)

    def test_exit_tracks_a_late_redirection_without_counting_it_as_a_swing(self):
        lines = fixture(angle=0)
        # The blade is still on the first idle tick. Move it through a
        # right angle on the next tick, just as casting begins.
        for f in range(8, 15):
            lines.append(f'vault {f} 1 {f/30:.3f} sword cast 100 100 100 0 2 0 0 0 0 -54')
            lines.append(f'motion {f} 0 0 0 20 0 90 20 80 90 0 0 80 0 -20 120 0 20 120 12 20 100')
        states, _ = contact.timeline(lines, 15)
        data, _ = motion.measure(lines, states)
        path, = data['exits']
        self.assertEqual((path['frame'], path['beat'], path['target'], path['stop']), (7, 'Return', 2, 'window'))
        self.assertEqual([r['frame'] for r in path['steps']], list(range(7, 13)))
        self.assertEqual([r['action'] for r in path['steps']], ['idle'] + ['cast']*5)
        self.assertEqual([r['blade_deg'] for r in path['steps']], [0, 90, 0, 0, 0, 0])
        self.assertEqual(data['phases']['exit']['peak']['blade_deg']['value'], 0)
        for key, value in [('weapon', 'mace'), ('phase', 2), ('clock', 0.)]:
            changed = [dict(s) for s in states]
            changed[8][key] = value
            short, = motion.measure(lines, changed)[0]['exits']
            self.assertEqual((short['stop'], len(short['steps'])), ('reset', 1))

    def test_exit_never_invents_samples_or_crosses_an_attack(self):
        self.assertNotIn('exits', report(fixture(body=False)))
        single, = report(fixture())['exits']
        self.assertEqual((single['stop'], len(single['steps'])), ('end', 1))
        # Insert one idle frame between the two fixture strokes.
        lines = []
        for row in fixture():
            cells = row.split()
            if cells[0] in ('motion', 'blade', 'stride', 'vault'):
                f = int(cells[1])
                if f == 4 and cells[0] == 'vault':
                    lines.extend(['vault 4 1 .132 sword idle 100 100 100 0 2 0 0 0 0 -54',
                                  'motion 4 0 0 0 20 0 90 100 0 90 0 0 80 0 -20 120 0 20 120 12 20 100'])
                if f >= 4:
                    cells[1] = str(f+1)
            lines.append(' '.join(cells))
        states, _ = contact.timeline(lines, 9)
        first, last = motion.measure(lines, states)[0]['exits']
        self.assertEqual((first['stop'], len(first['steps'])), ('next_cut', 1))
        self.assertEqual((last['stop'], last['frame']), ('end', 8))

    def test_two_handed_elbows_are_separate_and_optional(self):
        rows = [r.replace('sword', 'longsword') for r in fixture()]
        self.assertNotIn('support_elbow_cm', report(rows)['largest_links'][0])
        extra = [f'support {f} {18 if f < 4 else -18} {-20 if f < 4 else 20} 100' for f in range(1, 7)]
        data = report(rows + extra)
        row, = data['largest_links']
        self.assertEqual((row['elbow_cm'], row['support_elbow_cm']), (24, 36))
        self.assertEqual(data['counts']['support'], 6)
        for malformed in (extra[1:], extra + extra[:1], extra[1:] + ['support 1 0 nan 0'],
                          extra[1:] + ['support 1 2 3']):
            with self.assertRaises(ValueError):
                report(rows + malformed)
        with self.assertRaises(ValueError):
            report(fixture() + extra)

    def test_retarget_turn_has_no_intrinsic_swing(self):
        data = report(fixture(), 4)
        self.assertEqual([r['frame'] for r in data['near']], list(range(1, 8)))
        row, = data['largest_links']
        self.assertEqual((row['frame'], row['phase'], row['targets']), (4, 'link_switch', [1, 2]))
        self.assertEqual((row['stance_deg'], row['blade_deg'], row['shoulders_deg']), (180, 180, 180))
        self.assertEqual((row['tip_cm'], row['haft_cm'], row['after_turn_cm']), (200, 40, 0))
        self.assertEqual((row['elbow_cm'], row['pelvis_cm'], row['both_low_cm']), (24, 0, 20))
        self.assertEqual(data['phases']['entry']['steps'], 1)
        self.assertEqual(data['phases']['exit']['steps'], 1)

    def test_translation_is_only_visible_on_floor(self):
        row, = report(fixture(angle=0, actor=1, run=10))['largest_links']
        self.assertEqual((row['phase'], row['tip_cm'], row['haft_cm'], row['both_low_cm']),
                         ('link_same', 0, 0, 10))
        row, = report(fixture(actor=0, lift=6))['largest_links']
        self.assertEqual(row['phase'], 'link_unknown')
        self.assertNotIn('both_low_cm', row)

    def test_legacy_and_absent_data(self):
        for stride in (False, True):
            data = report(fixture(body=False, stride=stride))
            row, = data['largest_links']
            self.assertNotIn('entry', data['phases'])
            self.assertNotIn('shoulders_deg', row)
            self.assertEqual('stance_deg' in row, stride)
        lines = [r for r in fixture() if not r.startswith(('blade ', 'motion ', 'stride '))]
        self.assertIn('rendered', report(lines)['unavailable'])
        self.assertIn('No melee', report([r.replace('sword', 'bow') for r in lines])['unavailable'])

    def test_load_impact_hold_and_recovery(self):
        a = dict(stroke=1, ms=-120)
        b = dict(stroke=1, ms=-90)
        self.assertEqual(motion.category(a, b, False), 'load')
        self.assertEqual(motion.category(a, b, True), 'pause')
        self.assertEqual(motion.category(b, dict(stroke=1, ms=-29), False), 'release')
        self.assertEqual(motion.category(dict(stroke=1, ms=40), dict(stroke=1, ms=69), False), 'recovery')

    def test_delayed_turn_remains_in_window_without_contact_or_gaps(self):
        phases = ['release', 'recovery', 'link_switch', 'load', 'release', 'load', 'load', 'link_same']
        rows = [dict(frame=i, phase=phase) for i, phase in enumerate(phases)]
        self.assertEqual(motion.switch_window(rows), rows[1:4])
        self.assertEqual(motion.switch_window(rows[:3] + rows[5:]), rows[1:3])

    def test_shortest_angle_and_degenerate_axis(self):
        data = report(fixture(angle=355))
        self.assertAlmostEqual(data['largest_links'][0]['stance_deg'], 5., delta=.02)
        with self.assertRaisesRegex(ValueError, 'Degenerate'):
            report([r.replace('100.00 0.00 90.00', '20.00 0.00 90.00') for r in fixture(angle=0)])

    def test_incomplete_invalid_or_inconsistent_sockets(self):
        lines = fixture()
        for prefix in ('motion 4 ', 'blade 6 ', 'stride 1 '):
            row = next(r for r in lines if r.startswith(prefix))
            for bad in (lines + [row], [r for r in lines if r != row],
                        [' '.join(row.split()[:-1]) if r == row else r for r in lines]):
                with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                    report(bad)
        for value in ('inf', '10.00'):
            with self.assertRaises(ValueError):
                report([r.replace('motion 4 0.00', 'motion 4 ' + value)
                        .replace('motion 4 -0.00', 'motion 4 ' + value) for r in lines])
        with self.assertRaisesRegex(ValueError, 'outside'):
            report(lines, 8)

    def test_pairing_controls_and_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first = receipt(root / 'first', fixture(body=False))
            next_run = receipt(root / 'second', fixture(angle=90))
            data = motion.inspect(next_run, first)
            self.assertAlmostEqual(data['delta']['link_switch']['tip_cm'], -58.58)
            self.assertNotIn('shoulders_deg', data['delta']['link_switch'])
            other = receipt(root / 'third', fixture(actor=3))
            self.assertNotIn('delta', motion.inspect(other, first))
            with self.assertRaisesRegex(ValueError, 'options'):
                motion.inspect(receipt(root / 'fourth', fixture(), weapon='axe'), first)
            (next_run.parent / contact.RECEIPT.format('Study', 'VaultPack')).write_text('altered')
            with self.assertRaisesRegex(ValueError, 'Changed result'):
                motion.inspect(next_run)


if __name__ == '__main__':
    unittest.main()
