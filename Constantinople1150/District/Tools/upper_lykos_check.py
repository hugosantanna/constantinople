"""Read-only check of UpperLykos.h against the exported Unreal district.

Run in the project Python environment, following district generation.
Use --grid to print the replacement C++ terrain table after a terrain edit.
"""
from pathlib import Path
import json
import re
import struct
import sys

import numpy as np
import shapely as shp

HERE = Path(__file__).resolve().parent
DISTRICT = next((p for p in HERE.parents if (p / 'Regia.uproject').is_file()), None)
if DISTRICT is None:
    DISTRICT = next(p / 'Constantinople1150/District' for p in HERE.parents
                    if (p / 'Constantinople1150/District/Regia.uproject').is_file())
SCENE = DISTRICT / 'Art/Scene'
HEADER = HERE / 'UpperLykos.h'
if not HEADER.is_file():
    HEADER = DISTRICT / 'Source/Regia/UpperLykos.h'
sys.path.insert(0, str(DISTRICT / 'Tools'))
import landmark_sites as sites
from city_audit_scene import surface
from quarters_plan import placed_bounds, zone


def mesh(key):
    data = (SCENE / (key+'.regia')).read_bytes()
    magic, n, m, _ = struct.unpack_from('<4i', data)
    assert magic == 115023 and len(data) == 16+n*44+m*16
    vertices = np.ndarray((n, 3), dtype='<f4', buffer=data, offset=16, strides=(44, 4))
    indices = np.frombuffer(data, '<i4', m*4, 16+44*n).reshape(m, 4)[:, :3]
    return vertices, indices


def terrain():
    vertices, faces = mesh('Peninsula')
    # Match the float multiplication before conversion to a world coordinate.
    vertices = (vertices * np.float32(100)).astype(float)
    x, y = vertices[:, :2].T
    keep = (x >= -347800) & (x <= -311800) & (y >= 77900) & (y <= 107300)
    f = faces[keep[faces].all(axis=1)]
    return vertices[keep], np.searchsorted(np.flatnonzero(keep), f)


def table(v, f):
    x, y = (np.unique(a) for a in v[:, :2].T)
    xy = np.array([(a, b) for b in y for a in x])
    z = surface(v, f, xy).reshape(len(y), len(x))
    assert np.isfinite(z).all() and np.max(np.abs(z)) < 3276.
    mm = np.rint(10.*z).astype(int)
    lines = []
    for key, axis in (('X', x), ('Y', y)):
        lines.append('        static constexpr double '+key+'[]={')
        for i in range(0, len(axis), 10):
            lines.append('            '+','.join(str(int(a))+'.' for a in axis[i:i+10])+',')
        lines.append('        };')
    lines.append('        static constexpr int16 Z[][%d]={' % len(x))
    lines.extend('            {'+','.join(map(str, row))+'},' for row in mm)
    lines.append('        };')
    return x, y, mm/10., '\n'.join(lines)


def fixtures(source, v, f, x, y, z):
    # Compare the two triangles of each grid cell with independent ray hits.
    rng = np.random.default_rng(1150)
    xy = rng.uniform((x[0], y[0]), (x[-1], y[-1]), (10000, 2))
    i, j = (np.searchsorted(axis, p)-1 for axis, p in zip((x, y), xy.T))
    u, w = ((p-axis[k])/(axis[k+1]-axis[k]) for axis, p, k in zip((x, y), xy.T, (i, j)))
    a, b, c, d = z[j, i], z[j, i+1], z[j+1, i], z[j+1, i+1]
    predicted = np.where(u+w <= 1., a+u*(b-a)+w*(c-a), d+(1.-u)*(c-d)+(1.-w)*(b-d))
    error = abs(surface(v, f, xy)-predicted).max()
    assert error <= .05001, error
    print(f'{len(xy):,} terrain samples, maximum error {error:.5f} cm')

    world = json.loads((SCENE / 'world.json').read_text(encoding='utf8'))
    actors, models = world['actors'], world['meshes']
    for key in ('Peninsula', 'QuarterLanes'):
        assert not models[key]['collision'] and not models[key]['proxy']
        assert [r[1:8] for r in actors if r[0] == key] == [[0., 0., 0., 0., 1., 1., 1.]]

    # Verify the river line and the Lykos zoning against local source records.
    geo = sites.geography()
    river = np.array([sites.local(*p) for p in geo.lycus])
    def pairs(key):
        body = source.split(' '+key+'[][2]={', 1)[1].split('};', 1)[0]
        return np.array(re.findall(r'\{([-\d.]+),([-\d.]+)\}', body), dtype=float) / 100.
    np.testing.assert_allclose(pairs('River'), river[8:13], rtol=0., atol=1.e-6)
    course = shp.LineString(river)
    horn = shp.LineString([sites.local(*p) for p in geo.horn])
    avenues = shp.MultiLineString([[sites.local(*p) for p in route] for _, route in geo.main_routes])
    pockets = pairs('Pockets')
    assert pockets.shape == (12, 2)
    # Include the chapel's rear wall and lane frontages beyond the walk bounds.
    apron = shp.box(-3340., 995., -3276., 1036.)
    sites_to_test = [apron]+[shp.Point(p) for p in pockets]
    margins = np.array([0.]+[12.]*12)
    for shape, margin in zip(sites_to_test, margins):
        l, t, r, b = shape.bounds
        assert -3472. <= l-margin and r+margin <= -3120.
        assert shape.distance(course) > 24.+margin
        for px, py in ((l, t), (r, t), (l, b), (r, b)):
            p = shp.Point(px, py)
            assert p.distance(course) <= 120.-margin
            assert zone(px, py, p.distance(avenues), p.distance(horn)) == 'Lykos'

    # Avoid both planning reserves and actual placed bounds. Lanes share one
    # city-sized bounding box, so test the projected triangle faces directly.
    _, bounds = placed_bounds([a for a in actors if a[0] != 'QuarterLanes'], models)
    roads, faces = mesh('QuarterLanes')
    lanes = shp.polygons(roads[faces, :2])
    reserves = [shp.Polygon(r['polygon']) for r in sites.reservations()]
    tree = shp.STRtree(np.concatenate((bounds, lanes, reserves)))
    for index, (shape, margin) in enumerate(zip(sites_to_test, margins)):
        distance = shape.distance(tree.geometries[tree.nearest(shape)])
        if index:
            distance = min(distance, shape.distance(apron))
        assert distance > margin, (index, distance)
        print(f'Site {index:2d} minimum clearance {distance:.2f} m, required {margin:g} m')


if __name__ == '__main__':
    vertices, indices = terrain()
    xs, ys, heights, text = table(vertices, indices)
    if '--grid' in sys.argv:
        print(text)
    else:
        cpp = HEADER.read_text(encoding='utf8')
        assert text in cpp, 'Height table changed. Check the scene, then run with --grid.'
        fixtures(cpp, vertices, indices, xs, ys, heights)
