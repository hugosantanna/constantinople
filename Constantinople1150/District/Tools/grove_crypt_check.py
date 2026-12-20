"""Standalone CPU preflight of just the Mangana grove crypt.

Run after the city's ordinary material library exists. Every generated
payload is redirected to memory, including the two original PBR sets.
The terrain fixture models only the local interface to the parent site.
Pass --patrols after a complete bake to include the six actual vault paths.
"""
import argparse
import json
import struct
from unittest.mock import patch

import numpy as np

import footcheck
import grove_crypt as crypt
import sight
import stonework as sw
from mason import Frame


from grove_site import X, Y, Z
ORIGIN = (X, Y, Z)
RADIUS = .31
HEIGHT = 1.83


def _fixture():
    w, a, b = crypt.OPENING
    p = Frame(sw.Piece('LocalTerrainFixture', mode='Solid', df=False))
    p.slab('Shady', 0., a-10., 0., 44., 20., .057)
    p.slab('Shady', 0., b+18., 0., 44., 36., .057)
    for s in (-1., 1.):
        p.slab('Shady', s*(22.+w)*.5, (a+b)*.5, 0., 22.-w, b-a, .057)
    p.mesh.save(at=ORIGIN)


def _data(payload):
    magic, n, count, slots = struct.unpack('<4i', payload[:16])
    assert magic == 115023 and slots > 0
    v = np.frombuffer(payload, sw.VERTEX, n, offset=16)
    f = np.frombuffer(payload, '<i4', count*4,
                      offset=16+n*sw.VERTEX.itemsize).reshape(-1, 4)
    assert np.max(f[:, 3]) < slots
    return v, f


def collect():
    """Capture the same export payload used by the game, before level import."""
    assets = json.loads((sw.DATA/'world.json').read_text('utf8'))['materials']
    textures, blobs = {}, {}

    def memory(path, data):
        blobs[path.name] = data

    with patch.dict(sw.surfaces, assets), patch.dict(sw.mesh_records, {}, clear=True), \
            patch.object(sw, 'writebytes', memory), patch.object(sw, 'chunks', []), \
            patch.object(sw, 'lights', []):
        crypt._assemble(ORIGIN, textures)
        _fixture()
        meshes = dict(sw.mesh_records)
        world = dict(actors=sw.chunks, lights=sw.lights, meshes=meshes,
                     materials={m: sw.surfaces[m] for mesh in meshes.values()
                                for m in mesh['materials']})
    data = {key: _data(blobs[key+'.regia']) for key in meshes}
    routes = {name: json.loads(blobs[name+'.json'])['stops']
              for name in ('CryptWalk', 'CryptNight')}
    assert all(tuple(a[1:4]) == ORIGIN for a in world['actors'])
    assert all(tuple(a[5:8]) == (1., 1., 1.) for a in world['actors'])
    for v, f in data.values():
        assert np.isfinite(v['pos']).all() and np.isfinite(v['uv']).all()
        assert (np.linalg.norm(v['normal'], axis=1) > .999).all()
    assert len(textures) == 6
    for material in world['materials'].values():
        for key in ('colorMap', 'normalMap', 'armMap'):
            if key in material:
                name = material[key]
                assert name in textures or (sw.TEXTURES/(name+'.png')).is_file(), name
    return world, data, textures, routes


def _capsules(probe, points, title, test_width=False, render=False):
    """Sample a headroom cylinder containing the gameplay capsule.

    Vertical rays run through the outer rim and centre. The origin adapts to
    each tread, preventing false step errors on the first and last stair.
    """
    pos = np.array(points, dtype='f8')+ORIGIN
    a = np.arange(24)*2.*np.pi/24.
    ring = np.column_stack((np.cos(a), np.sin(a), np.zeros_like(a)))*RADIUS
    rim = np.vstack([np.zeros((1, 3)), ring])
    loc = pos[:, None, :]+rim[None, :, :]
    down, ids, _ = probe.cast(loc+[0., 0., .86], [0., 0., -1.], True)
    floor = loc[:, :, 2]+.86-down
    error = floor-loc[:, :, 2]
    # The capsule can straddle two 307 mm treads. At bevels the exposed
    # structural bed is 22 mm below the tread's nominal support height.
    rim_limit = .383 if render else .361
    good_feet = ((np.abs(error[:, 0]) < .074)
                 & (np.abs(error) <= rim_limit).all(axis=1))
    foot = loc.copy()
    # At a shared vertical riser, two neighbouring faces can both report a
    # valid intersection. Start the upward ray one acceptable step higher.
    foot[:, :, 2] = floor+.211
    up, index = probe.cast(foot, [0., 0., 1.])
    clear = up+.211
    valid = good_feet & (clear.min(axis=1) > HEIGHT)
    if test_width:
        # A rail, chain or upright wholly inside the rim could be missed
        # by the outer tests. Shoot out from the cylinder's axis too.
        for z in (.46, .77, 1.17, 1.51, 1.72):
            rays = pos[:, None, :]+[0, 0, z]
            dist, hits = probe.cast(rays, ring/RADIUS)
            valid &= (dist > RADIUS).all(axis=1)
            if dist.min() <= RADIUS:
                r, k = np.unravel_index(np.argmin(dist), dist.shape)
                print('  Obstruction', pos[r]-ORIGIN, z, probe.names[hits[r, k]])
    if not valid.all():
        bad = np.where(~valid)[0]
        for i in bad[:5]:
            k = int(np.argmin(clear[i]))
            print('  At', pos[i]-ORIGIN, 'foot', round(error[i, 0], 4),
                  probe.names[ids[i, 0]], 'ceiling', round(clear[i, k], 4),
                  probe.names[index[i, k]])
    minimum = float(clear.min())
    clearance = 'open sky' if minimum > 1e6 else f'{minimum:.3f} m headroom'
    print(title, len(pos), 'positions,', clearance, 'failed', np.sum(~valid))
    assert valid.all(), title


def _line(a, b):
    return np.linspace(a, b, int(np.ceil(np.linalg.norm(np.subtract(a, b))/.045))+1)


def _routes(probe, routes):
    with patch.object(footcheck, 'path', routes.__getitem__):
        for name in routes:
            assert footcheck.examine(probe, name), name
    for i, path in enumerate(crypt.LOOPS):
        assert path[0] == path[-1]
        pts = np.vstack([_line(a, b) for a, b in zip(path, path[1:])])
        _capsules(probe, pts, 'Interior loop '+str(i), True)
    _capsules(probe, [p[:3] for p in crypt.SPAWNS], 'Spawn anchors', True)


def _patrols(collision, visual):
    data = json.loads((sw.OUT/'GrovePeople.json').read_text(encoding='utf8'))
    underground = [p['path'] for p in data['night'] if p['inside']]
    assert len(underground) == 6
    samples = np.vstack([_line(a, b) for path in underground
                         for a, b in zip(path, path[1:])]) - ORIGIN
    _capsules(collision, samples, 'Vault patrols', True)
    _capsules(visual, samples, 'Rendered vault patrols', True, True)


def preflight(patrols=False):
    world, data, _, routes = collect()
    with patch.object(sight, 'read_mesh', data.__getitem__):
        collision = sight.Probe(False, manifest=world)
        visual = sight.Probe(True, manifest=world)
    _routes(collision, routes)
    if patrols:
        _patrols(collision, visual)
    center = 1.75-RADIUS
    flight = [(x, y, crypt.floor(y)) for x in np.linspace(-center, center, 13)
              for y in np.arange(-.9, 15.1, .043)]
    _capsules(collision, flight, '3.5 m wide entry and stair', True)
    _capsules(visual, flight, 'Rendered entry and stair', True, True)
    _capsules(visual, [p[:3] for p in crypt.SPAWNS], 'Rendered anchors', True, True)
    # A missed vault seam would show open sky or a terrain underside.
    grid = np.array([(x, y, crypt.FLOOR+1.57) for x in np.arange(-9.9, 10., .313)
                     for y in np.arange(15., 35., .314)])+ORIGIN
    up, ids = visual.cast(grid, [0., 0., 1.])
    assert np.all((ids >= 0) & (visual.names[ids] != 'LocalTerrainFixture'))
    print(len(grid), 'covered vault samples,', len(world['lights']), 'local lights')
    # Check the sides and diagonal vault seams, too. Any direct line of
    # sight to sky must run back up the stair and through the open entrance.
    i = np.arange(12000)
    z = (i+.5)*2/len(i)-1.
    r, a = np.sqrt(1.-z*z), i*2.39996322973
    directions = np.column_stack((r*np.cos(a), r*np.sin(a), z))
    for x in (-7., 0., 7.):
        for y in (18., 25., 32.):
            eye = np.array([x, y, crypt.FLOOR+1.61])
            _, ids = visual.cast(eye+ORIGIN, directions)
            assert not (visual.names[ids] == 'LocalTerrainFixture').any()
            sky = directions[ids < 0]
            assert np.all(sky[:, 1] < 0)
            opening = eye - sky*(y/sky[:, 1])[:, None]
            assert np.all(abs(opening[:, 0]) < 2.1)
            assert np.all((opening[:, 2] >= 0.) & (opening[:, 2] <= 3.65))
    print('No lateral light leaks in', len(i)*9, 'sightlines')
    # No retaining wall or invisible body may spill above grade behind the
    # entrance once the closed barrel has passed beneath intact terrain.
    courtyard = [(x, y, 0.) for y in np.arange(11.1, 37., .252)
                 for x in np.arange(-13., 13., .21)]
    _capsules(collision, courtyard, 'Surface over underground rooms', True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--patrols', action='store_true')
    preflight(parser.parse_args().patrols)
