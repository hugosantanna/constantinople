"""Check the baked Boukoleon group, its footing and western gate clearance."""
import argparse
from collections import Counter
import json
from pathlib import Path

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from campaign_mesh import load
import east_lion as group
import marmara_site as sea
from mesh_record import matches_piece
import stonework as sw


def carving(vertices, faces):
    # The first run of PalatineVein ends at the first column base.
    cut = np.flatnonzero(faces[:, 3] != 0)[0]
    tri = faces[:cut, :3]
    count = tri.max()+1
    p = vertices['pos'][:count] - (*group.OFFSET, group.HEIGHT)
    a, b, c = p[tri].transpose(1, 0, 2)
    cross = np.cross(b-a, c-a)
    assert np.linalg.norm(cross, axis=1).min() > 1.e-10
    # Every edge of each sculpted shell must meet its reverse exactly once.
    row, col = tri.ravel(), tri[:, [1, 2, 0]].ravel()
    lines = row.astype(np.int64)*count+col
    assert len(np.unique(lines)) == len(lines)
    assert np.array_equal(np.sort(lines), np.sort(col.astype(np.int64)*count+row))
    links = coo_matrix((np.ones(len(row), 'u1'), (row, col)), shape=(count, count))
    shells, ids = connected_components(links, directed=False)
    volumes = np.bincount(ids[tri[:, 0]], weights=np.sum(cross*a, axis=1)/6.)
    assert np.all(volumes < 0.), 'Expected clockwise winding on every carving'
    # A carved lock may join another lock before it joins the animal.
    # Test segment intersections with the attached shells at each pass.
    attached = -volumes > .5
    bodies = [p[ids == i] for i in np.flatnonzero(attached)]
    assert len(bodies) == 2
    while not attached.all():
        fixed = attached[ids[tri[:, 0]]]
        test = distances(p, tri[fixed])
        edges = tri[~fixed]
        u, t = edges.ravel(), edges[:, [1, 2, 0]].ravel()
        hits = test(p[u], p[t]) < 1.
        assert hits.any(), ('Floating detail', np.flatnonzero(~attached))
        attached[ids[u[hits]]] = True
    bull, lion = sorted(bodies, key=lambda points: points[:, 0].min())
    for animal in bodies:
        assert -.028 < animal[:, 2].min() <= .0, 'Feet must meet the slab'
    tips = (p[:, 0] > 0.) & (p[:, 2] > 2.17)
    horns = [p[ids == i] for i in np.unique(ids[tips])]
    assert len(horns) == 2 and all(h[:, 2].min() < 1.4 for h in horns)
    far = min(horns, key=lambda h: h[:, 1].min())
    grip = far[(far[:, 1] < -.57) & (far[:, 2] > 1.54) & (far[:, 2] < 1.79)]
    muzzle = lion[np.linalg.norm(lion-(1., .334, 1.07), axis=1) < .12]
    jaw = cKDTree(bull).query(muzzle)[0].min()
    paw = cKDTree(lion).query(grip)[0].min()
    assert max(jaw, paw) < .015, 'Check jaw and paw contacts'
    return dict(shells=int(shells), nearestJawMm=round(float(jaw)*1000, 2),
                nearestPawMm=round(float(paw)*1000, 2))


def distances(points, tri):
    rays = EmbreeScene()
    geometry = TriangleMesh(rays, np.ascontiguousarray(points, dtype='f'),
                            np.ascontiguousarray(tri[:, :3]))

    def query(start, stop):
        # Parameter along a finite segment. Embree extends the ray past 1.
        assert geometry is not None
        start, stop = np.broadcast_arrays(np.asarray(start, 'f'), np.asarray(stop, 'f'))
        hit = rays.run(start.copy(), stop-start, output=True)
        return np.where(hit['geomID'] >= 0, hit['tfar'], np.inf)

    return query


def footing(folder):
    v, f = load(folder/'FH_BoukoleonLanding.regia')
    x, y, z = v['pos'].T
    floor = distances(np.column_stack((*sea.local(x, y), z-sea.SEA)), f)
    samples = group.POINT + np.array([(s*group.SUPPORT+i, j, .15)
                                     for s in (-1., 1.) for i in (-.48, 0., .48)
                                     for j in (-.48, 0., .48)])
    assert np.allclose(floor(samples, samples-(0, 0, 1)), .15, atol=.002)
    return len(samples)


def clearance(mesh, proxy):
    v, f = mesh
    view = distances(v['pos']+group.POINT, f)
    # Both faces of the clear rectangle, from the WestGate camera.
    grid = np.mgrid[-68.:-63.999:.025, 1.4:6.4:.025].reshape(2, -1).T
    for y in (0., .78):
        targets = np.column_stack((grid[:, 0], np.full(len(grid), y), grid[:, 1]))
        assert view((-66.753, 12.83, 3.182), targets).min() > 1., 'Obstructed portal'
    v, f = proxy
    walk = distances(v['pos']+group.POINT, f)
    # Check the PalaceQuay and BoukoleonWest walks plus the gap between posts.
    x, y, z = group.POINT
    w, h = np.mgrid[-.44:.45:.11, .05:2.05:.1].reshape(2, -1)
    strip = np.column_stack((np.zeros_like(w), w, z+h))
    for offset, start, end in (
            (strip, (-76., 5.1, 0.), (-55., 5.1, 0.)),
            (strip[:, [1, 0, 2]], (-66., 5.1, 0.), (-66., -24.81, 0.)),
            (strip[:, [1, 0, 2]], (x, y-2., 0.), (x, y+2., 0.))):
        assert walk(offset+start, offset+end).min() > 1., 'Proxy blocks passage'
    legs = np.array([[x+s*group.SUPPORT, y, z+1.] for s in (-1., 1.)])
    assert np.all(walk(legs-(0, 1, 0), legs) < 1.)
    return 2*len(grid)


def verify(world, folder, context=None):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    actors = world['actors']
    copies = Counter(a[0] for a in actors)
    assert copies['FH_BoukoleonLion'] == 2 and copies['FH_BoukoleonServiceGate'] == 1
    assert copies['FH_BoukoleonLanding'] == 1
    meshes = []
    for name, hidden in ((group.NAME, False), (group.BODY, True)):
        assert copies[name] == 1
        at = next(a[1:9] for a in actors if a[0] == name)
        assert np.allclose(at, (*group.ORIGIN, sea.ANGLE, 1., 1., 1., 0.), rtol=0., atol=.00001)
        record = world['meshes'][name].copy()
        path = folder/(name+'.regia')
        digest = record.pop('hash')
        assert matches_piece(name, record, path.read_bytes(), digest)
        assert record['proxy'] == record['collision'] == hidden
        assert record['nanite'] != hidden
        v, f = load(path)
        assert len(f) == record['triangles'] and len(f) <= (500 if hidden else 240000)
        assert f[:, :3].min() >= 0 and f[:, :3].max() < len(v)
        assert set(f[:, 3]) == set(range(len(record['materials'])))
        if not hidden:
            assert record['materials'] == ['PalatineVein', 'Proconnesian', 'MarbleCut']
            assert all(key in world['materials'] for key in record['materials'])
            for key in ('pos', 'normal', 'uv', 'detail'):
                assert np.isfinite(v[key]).all(), key
            assert np.allclose(np.linalg.norm(v['normal'], axis=1), 1., atol=.001)
            a, b, c = v['uv'][f[:, :3]].transpose(1, 0, 2)
            u, t = b-a, c-a
            assert np.all(u[:, 0]*t[:, 1] != u[:, 1]*t[:, 0])
        meshes.append((v, f))
    return dict(carving(*meshes[0]), footingSamples=footing(context or folder),
                gateRays=clearance(*meshes), triangles=[len(f) for _, f in meshes])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene', type=Path, default=sw.OUT/'Campaign'/'Scene')
    root = parser.parse_args().scene
    print(json.dumps(verify(json.loads((root/'world.json').read_bytes()), root), indent=2))
