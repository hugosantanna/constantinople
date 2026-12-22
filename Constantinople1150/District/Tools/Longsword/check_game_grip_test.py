"""Numerical checks and deliberately bad fits on the current Wayfarer bake."""
import unittest

import numpy as np

from check_game_grip import close_hand, hand_pose, measure, minimum_radius, wayfarer


class GripGeometry(unittest.TestCase):
    def test_edge_midpoint_and_collapsed_edge(self):
        xy = np.array([[[1., -1.], [1., 1.], [4., 1.]],
                       [[3., 4.], [3., 4.], [3., 6.]]])
        np.testing.assert_allclose(minimum_radius(xy), [1., 5.])

    def test_triangle_crossing_the_axis(self):
        with self.assertRaisesRegex(AssertionError, 'crosses'):
            minimum_radius(np.array([[[1., -1.], [1., 1.], [-1., 0.]]]))


class BakedHands(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        model, pose = wayfarer(False), hand_pose()
        cls.hands = {side: close_hand(model, pose, side) for side in ('_l', '_r')}

    def test_grip_radius(self):
        for side, (points, faces, digits) in self.hands.items():
            with self.subTest(side=side):
                lower, gap, _ = measure(points, faces, digits, 0)
                self.assertGreater(lower, -1.)
                self.assertLess(gap, 1.)
                tight = points * [.86, .86, 1.]
                loose = points * [1.13, 1.13, 1.]
                self.assertLess(measure(tight, faces, digits, 0)[0], -1.)
                self.assertGreater(measure(loose, faces, digits, 0)[1], 1.)

    def test_fittings(self):
        for side, (points, faces, digits) in self.hands.items():
            with self.subTest(side=side):
                slide = [0., 0., -4. if side == '_l' else 6.]
                with self.assertRaisesRegex(AssertionError, 'guard or pommel'):
                    measure(points + slide, faces, digits, 0)


if __name__ == '__main__':
    unittest.main()
