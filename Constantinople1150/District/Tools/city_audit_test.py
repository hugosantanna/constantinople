"""In-memory negative controls for the independent city audit."""
from pathlib import Path
from unittest import TestCase, main
from unittest.mock import MagicMock, patch
import numpy as np
import shapely as geo

import city_audit as city
import city_audit_life as life
from city_audit_scene import Visits, surface
import city_audit_sight as sight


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


class LifeAuditTest(TestCase):
    def test_screen(self):
        delta = np.array([[1, .99, .3], [1, 1.01, 0.], [1, 0., .51], [-1, 0, 0]], float)
        np.testing.assert_array_equal(sight.framed(delta, 0., 0., 90., 2.),
                                      [True, False, False, False])
        self.assertTrue(sight.framed(np.array([[0., 1., -1.]]), 90., -45., 10., 1.)[0])

    def test_finite_rays(self):
        # A rotated wall blocks the first probe only. The second target is
        # in front of it, the third above it and the last behind the viewer.
        points = np.array([[0., -1., 0.], [0., 1., 0.], [0., 0., 3.]])
        face = np.array([[0, 1, 2, 0]])
        scene = city.Scene(Path(), dict(
            actors=[['wall', 0., 4., 0., 90., .5, 1.2, 2., 0., True, '']],
            meshes={'wall': dict(proxy=False, bbox=[points.min(0), points.max(0)], materials=['stone'])},
            materials={'stone': {}}))
        target = np.array([[0., 5., 1.], [0., 3., 1.], [0., 6., 10.], [0., -5., 1.]])
        eye = np.tile([0., 0., 1.], (4, 1))
        with patch.object(scene, 'mesh', return_value=(points, face)):
            np.testing.assert_array_equal(sight.unobstructed(scene, eye, target), [False, True, True, True])

    def test_skip_warps(self):
        stops = [[str(i), x, 0., 0., 0., 0., 1., cut, False]
                 for i, (x, cut) in enumerate(((0., True), (3., False), (99., True), (101., False)))]
        frames = life.route_probes('fixture', stops, 1.)
        self.assertEqual(sum(f.length for f in frames), 5.)
        self.assertEqual(life.longest_empty(frames, [False]*len(frames)), (3., [.5, 0.]))

    def test_trace(self):
        cast = Visits([], np.array([5]), np.array([False]), np.array([False]),
                      np.array([False]), np.array([1.55]), '')
        def sample(t, x=None):
            prefix = f'{t},,0,0,0,0,1.7,0,0,82,0,0,.9,'
            marker = prefix+'-1,-1,0,0,0,0,0,0,-1,0,0,0\n'
            return marker if x is None else marker+prefix+f'0,5,{x},0,0,1,0,0,0,1,0,0\n'

        header = ','.join(life.HEADER)+'\n'
        stream = header+sample(.5, 1)+sample(1., 1.5)+sample(1.5)+sample(2., 3.)
        f, i, visit, xyz, flags = life.read_trace(stream, cast)
        self.assertEqual((len(f), len(i)), (4, 3))
        moved, jumps = life.observed_change(f, i, visit, xyz)
        np.testing.assert_array_equal(moved, [False, True, False])
        self.assertFalse(jumps.any())
        with self.assertRaisesRegex(ValueError, 'Wrong bake'):
            life.read_trace(stream.replace(',0,5,', ',0,2,'), cast)
        with self.assertRaisesRegex(ValueError, 'repeated visit'):
            life.read_trace(stream + stream.splitlines(keepends=True)[-1], cast)
        f, i, v, xyz, flags = life.read_trace(header+sample(.5)+sample(1.)+sample(2.), cast)
        self.assertEqual(len(i), 0)
        self.assertEqual(life.no_candidates(f, [True]*3, [False]*3), (.5, .5))

    def test_trace_report(self):
        scene = city.Scene(Path(), dict(actors=[], materials={}, people=[dict(lods=[1])]))
        cast = Visits([], np.array([0]), np.array([False]), np.array([False]),
                      np.array([False]), np.array([1.55]), '12345678')
        trace = MagicMock()
        trace.with_name.return_value.read_text.return_value = 'passed=1\nvisitCount=1\nvisitCrc32=12345678'
        marker = '-1,-1,0,0,0,0,0,0,-1,0,0,0\n'
        first = '0.1,Marker,0,1,0,0,1.7,0,0,82,0,0,.9,'
        second = '0.6,,0,1,0,0,1.7,0,0,82,0,0,.9,'
        payload = ','.join(life.HEADER)+'\n'+first+marker+first+'0,0,84,0,0,1,0,0,0,0,0,1\n'+second+marker
        trace.read_bytes.return_value = payload.encode()
        audit = city.Audit('fixture')
        life.trace_summary(scene, audit, cast, trace, 16/9)
        result = audit.data['runtime']['day_flight']
        self.assertEqual(result['samples'], 2)
        self.assertEqual(result['extension_only_samples'], 1)
        self.assertEqual(result['clear_and_recent_samples'], 0)
        self.assertEqual(result['clear_displaced_visits'], 0)
        self.assertEqual(result['within24_samples'], 0)
        self.assertEqual(result['max_outside24_s'], .5)
        # Behind the camera at exactly 24 m, then just outside the sphere.
        for x, count in [(-24, 1), (-24.01, 0)]:
            trace.read_bytes.return_value = payload.replace(',84,0,0,1,', f',{x},0,1.7,1,').encode()
            life.trace_summary(scene, audit, cast, trace, 16/9)
            result = audit.data['runtime']['day_flight']
            self.assertEqual(result['within24_samples'], count)
            self.assertEqual(result['max_outside24_s'], 0. if count else .5)
            self.assertEqual(result['clear_samples'], 0)
        trace.with_name.return_value.read_text.return_value = 'passed=1\nvisitCount=1\nvisitCrc32=12345679'
        with self.assertRaisesRegex(ValueError, 'visit CRC differs'):
            life.trace_summary(scene, audit, cast, trace, 16/9)


if __name__ == '__main__':
    main()
