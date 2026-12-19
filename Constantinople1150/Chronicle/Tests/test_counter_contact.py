"""Contact is determined from real object feet in district metres."""
from pathlib import Path
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from counter_contact import footprint, occlusion, supports


class Planks:
    def cast(self, rays, direction, normal):
        assert normal and direction == [0, 0, -1]
        x, y, z = rays.transpose(2, 0, 1)
        rise = z - .8
        ids = np.where(np.abs(x) < .012, -1, 1)
        normals = np.zeros_like(rays)
        normals[:, :, 2] = 1
        normals[2, :, 0] = 3
        ids[3, :] = np.arange(36) // 9
        return rise, ids, normals


class CounterContact(unittest.TestCase):
    def test_foot_ignores_handle_and_tall_rim(self):
        points = np.array([[.05, 0, 0], [0, -.05, 0], [-.05, 0, 0],
                           [.28, 0, .12], [0, -.09, .19]])
        base, h = footprint(points)
        self.assertEqual(base.shape, (36, 2))
        np.testing.assert_allclose(np.linalg.norm(base, axis=1), .05)
        self.assertEqual(h, 0)

    def test_board_gap_accepts_the_foot_and_rejects_a_stack_slope_or_split_support(self):
        theta = np.arange(36) * np.pi/18
        foot = np.c_[.05*np.cos(theta), .05*np.sin(theta), np.full(36, .802)]
        feet = [foot, foot + [0, 0, .08], foot, foot]
        self.assertEqual(list(supports(Planks(), feet)), [(0, 1, .8)])

    def test_occlusion_is_local_and_follows_the_whole_foot(self):
        # A narrow rectangular foot with a clear orientation. Elevation and
        # triangle winding are immaterial to this two-sided hemisphere test.
        vertices = np.array([[-.07, -.018, 0], [-.07, .018, 0],
                             [.07, .018, 0], [.07, -.018, 0]], 'f')
        faces = np.array([[0, 1, 2], [0, 2, 3]], 'i')
        span, shade = occlusion(vertices, faces)
        self.assertGreater(span, .14)
        self.assertEqual(shade.dtype, np.uint8)
        self.assertEqual(shade.shape, (96, 96))
        self.assertGreater(shade[48, 48], 220)
        self.assertGreater(shade[48, 58], shade[58, 48] + 100)
        self.assertFalse(np.any(shade[[0, -1]]))
        self.assertFalse(np.any(shade[:, [0, -1]]))


if __name__ == '__main__':
    unittest.main()
