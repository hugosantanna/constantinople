"""Synthetic five-point traces. No captures or Unreal installation required."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import contact
try:
    import numpy as np
except ModuleNotFoundError as exc:
    raise unittest.SkipTest("Board checks need NumPy") from exc

import board
import board_mesh as mesh


def fixture():
    # Frame 3 is another wind-up against the same foe. It has no lead pulse yet.
    rows = ['participant 0 3 sentinel']
    for f, x in enumerate((45, 30, 36, 45)):
        if f == 1:
            rows += ['event 1 5 swing cut 0 0 1', 'event 1 6 guard cut 0 3 10']
        rows += [f'vault {f} 1 {f/30:.3f} sword Light 100 90 60 {10 if f else 0} 1 0 0 0 0 -54',
                 f'blade {f} sword Light {f%3/30:.4f} .0333 .2 3 0 0 0 {x} 0 90 {x} 0 175.6 '
                 '0 0 9 1 2 3 45 205 0 0 0 0 0 130 0 0 185',
                 f'board {f} {6 if f in (1, 2) else -1} 3 0 0 130 30 0 130 0 30 130 0 0 160 {x} 30 90']
        if f in (1, 2):
            rows.append(f'edge {f} 6 3 shield 14.585 10.206 154.639 10 0 120')
    return rows + ['PASS vault encounter', 'complete=1']


class Board(unittest.TestCase):
    def receipt(self, rows, renderer='offscreen'):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / 'run.json'
        rel = contact.RECEIPT.format('Study', 'VaultPack')
        trace = path.parent / rel
        trace.parent.mkdir(parents=True)
        trace.write_text('\n'.join(rows), encoding='utf-8')
        run = dict(schema=1, status='passed', exit_code=0, group='Study', shot='VaultPack',
                   language='en', target='editor', renderer=renderer, checkout=dict(head='a'*40),
                   request=dict(fps=30, frames=4, width=1280, height=720),
                   build=dict(editor_module_sha256='b'*64),
                   evidence=dict(result=rel, result_sha256=sha256(trace.read_bytes()).hexdigest()))
        path.write_text(json.dumps(run), encoding='utf-8')
        return path

    def test_first_guard_and_three_phases_only(self):
        result = board.inspect(self.receipt(fixture()))
        json.dumps(result, allow_nan=False)
        self.assertEqual((result['serial'], result['target'], result['frame']), (6, 3, 1))
        self.assertEqual([(r['frame'], r['stage']) for r in result['track']],
                         [(0, 'approach'), (1, 'impact'), (2, 'recovery')])
        self.assertFalse(result['unobserved_frames'])
        self.assertFalse(result['phases_missing'])
        a, b, c = result['track']
        self.assertEqual(b['part'], 'boss')
        self.assertGreater(b['lower_cm'], 0)
        self.assertLess(b['upper_cm'], min(a['lower_cm'], c['lower_cm']))
        self.assertAlmostEqual(np.linalg.norm(np.subtract(b['blade_local'], b['shield_local'])),
                               b['mesh_gap_cm'], places=3)
        self.assertIn('boss', '\n'.join(board.summary(result)))

    def test_missing_poses_are_never_estimated(self):
        rows = [r for r in fixture() if not r.startswith(('board 0 ', 'board 2 '))]
        result = board.inspect(self.receipt(rows), 6)
        self.assertEqual(result['unobserved_frames'], [0, 2])
        self.assertEqual(result['phases_missing'], ['approach', 'recovery'])
        with self.assertRaisesRegex(ValueError, 'five-point'):
            board.inspect(self.receipt([r for r in rows if not r.startswith('board ')]))

    def test_stale_geometry_headless_tampering_and_serial(self):
        path = self.receipt(fixture())
        with patch.object(mesh, 'GEOMETRY', 'stale'), self.assertRaisesRegex(ValueError, 'Stale geometry'):
            board.inspect(path)
        with self.assertRaisesRegex(ValueError, 'rendered'):
            board.inspect(self.receipt(fixture(), 'nullrhi'))
        with self.assertRaisesRegex(ValueError, 'regular sword'):
            board.inspect(path, 5)
        trace = path.parent / contact.RECEIPT.format('Study', 'VaultPack')
        trace.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'Changed result'):
            board.inspect(path)

    def test_malformed_or_mismatched_evidence(self):
        rows = fixture()
        frame = next(r for r in rows if r.startswith('board 1 '))
        for bad in (frame.rsplit(' ', 3)[0], frame.replace(' 6 ', ' -1 '), frame.replace(' 3 ', ' 4 '),
                    frame.replace('130 30', '130 -30'), frame.replace('130 30', '130 32'),
                    frame.replace('30 90', '0 90'), frame.replace('30 90', 'nan 90'),
                    frame.replace('30 30 90', '30 0 120'), frame+'\n'+frame):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                board.inspect(self.receipt([bad if r == frame else r for r in rows]))
        for change in [('sword', 'sabre'), ('sentinel', 'keeper'), ('board 0 -1', 'board 0 6'),
                       ('14.585', '16.585'), ('175.6', '176.6')]:
            with self.subTest(change=change), self.assertRaises(ValueError):
                board.inspect(self.receipt([r.replace(*change) for r in rows]))

    def test_geometry_envelopes_and_crossing(self):
        self.assertEqual(mesh.fingerprint(board.SOURCE), mesh.GEOMETRY)
        target = np.concatenate(list(mesh.shield().values()))
        blade = mesh.sword()
        self.assertEqual((len(blade), len(target)), (604, 10950))
        self.assertLessEqual(np.linalg.norm(blade[:, :, :2], axis=2).max(), 2.7)
        self.assertLess(np.linalg.norm(target, axis=2).max(), 45)
        # A flat plate at Y = 3.5 sits .8 cm beyond the 2.7 cm cutting edge.
        plate = np.array([[[-20., 3.5, 0.], [20., 3.5, 0.], [0., 3.5, 120.]]])
        self.assertAlmostEqual(board.clearance(blade, plate, np.zeros(3), np.array([0., 0., 1.]))[0], .8)
        hilt = np.array([15., 18., -40.])
        gap, p, q, _ = board.clearance(blade+hilt, target, hilt, np.array([0., 0., 1.]))
        self.assertEqual(gap, 0)
        np.testing.assert_allclose(p, q)

    def test_rounded_rotated_landmarks(self):
        a = np.deg2rad(37)
        c, s = np.cos(a), np.sin(a)
        rotate = np.array([[c, -s, 0.], [s, c, 0.], [0., 0., 1.]])
        origin = np.array([-39.123, 229.648, 151.283])

        def world(point):
            return (rotate @ point + origin).round(2)

        points = np.array([world(p) for p in [(0, 0, 0), (30, 0, 0), (0, 30, 0),
                                               (0, 0, 30), (21, -20, 47)]])
        weapon = dict(root=world([21, -20, 17]), tip=world([21, 65.6, 17]))
        hilt, axes, _ = board.basis(points, weapon)
        np.testing.assert_allclose(hilt, [21, -20, 17], atol=.02)
        np.testing.assert_allclose(axes, [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], atol=.001)

    def test_segment_distances(self):
        face = np.array([[[0., 0., 0.], [4., 0., 0.], [0., 4., 0.]]])
        for a, b, d in [((1, 1, -2), (1, 1, 2), 0), ((1, 1, 2), (1, 1, 3), 2),
                        ((2, -2, 3), (2, -2, -3), 2), ((-3, -4, 0), (-3, -4, 0), 5),
                        ((-1, 1, 0), (5, 1, 0), 0), ((-1, 1, 3), (5, 1, 3), 3)]:
            with self.subTest(a=a, b=b):
                self.assertAlmostEqual(board.nearest(np.array(a, float), np.array(b, float), face)[0][0], d)


if __name__ == '__main__':
    unittest.main()
