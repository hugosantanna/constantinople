"""Roof survey geometry is in district metres, independent of the renderer."""
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools'))
from rain_roofs import OPEN, reference_height, reflectance, survey_roofs


class Shade:
    """A thin shade crosses Y = 0. A wall hides the floor at X >= 2."""
    def cast(self, locations, vector):
        x, y, z = locations.transpose(2, 0, 1)
        shade = (y < .5) & (x < 2)
        wall = x >= 2
        if vector[-1] < 0:
            top = np.where(wall, 5., np.where(shade, 3., -.25))
            return z - top, np.where(shade, 1, np.where(wall, 2, 0))
        return np.where(shade, 2.9 - z, np.inf), np.where(shade, 1, -1)


class RainRoofs(unittest.TestCase):
    def test_quarter_samples_follow_the_canopy(self):
        values = survey_roofs(Shade(), np.full((65, 3), -.25, 'f'),
                              dict(x=0, y=-1, pitch=1), np.array([0, .25, .5]))
        self.assertEqual(values.shape, (65, 3, 4))
        self.assertEqual(values.dtype, '<f2')
        np.testing.assert_allclose(values[0, 0], [3, 2.9, .25, 1], atol=.001)
        np.testing.assert_allclose(values[1, 0], [-.25, OPEN, 0, .5])
        np.testing.assert_allclose(values[2, 0], [-.25, OPEN, 0, 0])
        # The upper ray also stops high walls even if the upward ray started inside.
        np.testing.assert_allclose(values[64, 2], [5, 5, .5, 0])

    def test_datum_excludes_roofs_and_missing_cells(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'survey.npz'
            z = np.zeros((6, 12), 'f')
            z[1, 1] = -.5
            z[1, 11] = .75
            z[3, 3] = np.nan
            z[3, 9] = 85
            reach = np.zeros_like(z, dtype=bool)
            with self.assertRaises(ValueError):
                np.savez(path, z=z, reach=reach)
                reference_height(path)
            reach[1, [1, 11]] = reach[3, [3, 9]] = True
            np.savez(path, z=z, reach=reach)
            self.assertEqual(reference_height(path).tolist(), [[-.5]*3 + [.75]*3] * 3)

    def test_pigments_are_sampled_once_and_linearized_before_reflecting(self):
        calls = []

        def image(name, size):
            calls.append(name)
            return np.full((size, size, 3), 128, 'u1')

        world = dict(
            materials={'Linen': dict(colorMap='woven', color=[1, 1, 1]),
                       'Shade': dict(colorMap='woven', color=[.5, .5, .5])},
            meshes={'Roof': dict(materials=['Linen', 'Shade']), 'Cord': dict(materials=['Linen'])})
        value = reflectance(world, image, ['Sky', 'Roof', 'Cord', 'Roof'])
        self.assertEqual(calls, ['woven'])
        lum = ((128/255 + .055)/1.055)**2.4
        np.testing.assert_allclose(value, [0, lum*.75, lum, lum*.75], atol=1e-5)


if __name__ == '__main__':
    unittest.main()
