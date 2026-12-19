"""In-memory negative controls for the independent city audit."""
from unittest import TestCase, main
from unittest.mock import patch
import numpy as np
import shapely as geo

import city_audit as city
from city_audit_scene import surface


class CityAuditTest(TestCase):
    def test_orientation(self):
        # The later hill tower and the water fort must stay distinct.
        self.assertLess(city.local(28.98, 41.008333).distance(geo.Point(0, 0)), .001)
        self.assertLess(city.local(28.97415319, 41.025632324).distance(
            geo.Point(-1466.34, -1333.60)), 6.)
        self.assertLess(city.local(28.97648333, 41.02253333).distance(
            geo.Point(-1109.11, -1143.83)), 12.)

    def test_ground_does_not_bridge_missing_cells(self):
        # A saddle distinguishes the two diagonals. An incomplete cell
        # distinguishes testing the mesh from interpolating its bounding box.
        grid = np.array([[0., 0., 0.], [2., 0., 0.], [0., 3., 0.], [2., 3., 12.]])
        points = np.array([[.5, .75], [1., 1.5], [1.5, 2.25], [2.1, 1.]])
        ix = np.array([[0, 1, 2], [1, 3, 2]])
        np.testing.assert_allclose(surface(grid, ix, points), [0, 0, 6, -np.inf])
        np.testing.assert_allclose(surface(grid, ix[:1], points), [0, 0, -np.inf, -np.inf])
        ix = np.array([[0, 1, 3], [0, 3, 2]])
        np.testing.assert_allclose(surface(grid, ix, points), [3, 6, 9, -np.inf])

    def test_nonuniform_scale_before_rotation(self):
        actor = ['Case', -80., 90., 5., 90., .5, 2., 3.]
        placed = city.transform(np.array([[2., 1., 1.]]), actor)
        np.testing.assert_allclose(placed, [[-82., 91., 8.]])

    def test_road_surface(self):
        face = np.array([[0., 0., 2.], [0., 1., 4.], [2., 0., 10.]])
        triangles = np.stack((face, face - [0., 0., .2]))
        tree = geo.STRtree(geo.polygons(triangles[:, :, :2]))
        hits = city.road_heights(np.array([[1., .5], [0., 0.], [.5, .25]]), tree, triangles)
        np.testing.assert_allclose(hits, [7., 2., 4.5])
        with self.assertRaisesRegex(ValueError, 'misses the actual road'):
            city.road_heights(np.array([[1., .51]]), tree, triangles)

    def probe(self, extent=12., lot=None, lane=None, baked=None):
        far = geo.box(60., -1., 61., 1.)
        audit = city.Audit('fixture')
        with patch.object(city, 'WATCH', {'Q1': ('test', 10.)}):
            city.pin_clearance(audit, {'Q1': geo.Point(0, 0)},
                               {'zone': geo.box(-extent, -extent, extent, extent)},
                               [far if lot is None else lot], [far if lane is None else lane],
                               [far if baked is None else baked], np.array([.03]))
        return audit.data['failures']

    def test_site_controls_are_independent(self):
        self.assertFalse(self.probe())
        self.assertTrue(self.probe(extent=9.))
        self.assertTrue(self.probe(lot=geo.box(9.5, -1., 11., 1.)))
        self.assertTrue(self.probe(lot=geo.box(10., -1., 11., 1.)))  # contact
        strip = geo.box(-40., -1., 40., 1.)
        self.assertTrue(self.probe(lane=strip))
        # The declared road stays clear. All vertices of this baked triangle
        # are outside too, but an edge runs right across the site.
        self.assertTrue(self.probe(baked=geo.Polygon([(-30., 0.), (30., 0.), (30., 1.)])))


if __name__ == '__main__':
    main()
