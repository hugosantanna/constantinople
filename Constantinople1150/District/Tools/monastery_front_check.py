"""CPU-only export and contract checks. Run as a separate Python process.

The optional --scene world.json supplies existing material declarations.
Only the six local prototypes are written, in a private temporary directory.
"""
import argparse
import json
from pathlib import Path
import struct
import tempfile

import numpy as np

import monastery_fronts as fronts
import stonework as sw


def geometry(name, check_materials):
    rec = sw.mesh_records[name]
    data = (sw.DATA/(name+'.regia')).read_bytes()
    magic, nv, nf, nm = struct.unpack_from('<4i', data)
    assert magic == 115023 and nf == rec['triangles'] > 0
    assert nm == len(rec['materials'])
    assert len(data) == 16+nv*sw.VERTEX.itemsize+nf*16
    v = np.frombuffer(data, sw.VERTEX, nv, 16)
    f = np.frombuffer(data, '<i4', nf*4, 16+nv*sw.VERTEX.itemsize).reshape(nf, 4)
    assert set(f[:, 3]) == set(range(nm))
    for key in ('pos', 'normal', 'uv', 'detail'):
        assert np.isfinite(v[key]).all(), (name, key)
    if check_materials:
        for mat in rec['materials']:
            assert mat in sw.surfaces, (name, mat)
            assert not sw.surfaces[mat].get('person'), (name, mat)
            if rec['nanite']:
                assert sw.surfaces[mat].get('opacity', 1.) == 1., (name, mat)
    # The .regia payload reverses source winding to match Unreal.
    idx = f[:, :3]
    triangles = v['pos'][idx]
    a, b, c = triangles.transpose(1, 0, 2)
    area = np.cross(b-a, c-a)
    dots = np.einsum('ik,ijk->ij', area, v['normal'][idx])
    assert np.all(dots < 0.), (name, 'winding or degenerate face')
    return v['pos'], triangles


def check_hinge(name, pos):
    assert np.allclose(pos.min(0)[[0, 2]], [0., .03]), name
    assert np.allclose(pos.max(0)[[0, 2]], [1.24, 2.26]), name
    assert fronts.HINGE == (-.62, 3.56, 0.)
    # Allow ledges on the inside of the leaf to sit within the reveal
    # when shut. Outside the wall use the clear approach up to the last
    # prop, after which the free end swings beyond the building envelope.
    u, v, _ = pos.T
    for angle in range(111):
        t = np.deg2rad(angle)
        x = fronts.HINGE[0]+u*np.cos(t)-v*np.sin(t)
        y = fronts.HINGE[1]+u*np.sin(t)+v*np.cos(t)
        assert np.all((y > 3.5) | (abs(x) < .61)), (name, angle, 'jamb')
        assert np.all((y > 4.4) | (abs(x) < 1.)), (name, angle, 'approach')


def check_fixed(name, key, pos, triangles):
    x, y, z = pos.T
    assert abs(x).max() <= 5.02 and y.min() >= -4.1 and y.max() <= 4.4, name
    lo, hi = triangles.min(1), triangles.max(1)
    waist = (lo[:, 2] < 2.26) & (hi[:, 2] > .03001)
    approach = ((lo[:, 0] < 1.) & (hi[:, 0] > -1.) & (hi[:, 1] > 3.50001))
    assert not np.any(waist & approach), (name, 'street clearance')
    recess = ((lo[:, 0] < .61) & (hi[:, 0] > -.61) &
              (hi[:, 1] > 1.17) & (lo[:, 1] < 3.5))
    assert not np.any(waist & recess), (name, 'shaded passage')
    if key in ('shell', 'body'):
        step = (abs(x) < 1.) & (y > 3.8) & (z < .1)
        assert step.any() and np.isclose(z[step].max(), .03), (name, 'doorstep')
    if key == 'body':
        corners = (np.isclose(abs(x), 4.5) & np.isclose(abs(y), 3.5) & (z < 0))
        assert len(np.unique(pos[corners], axis=0)) == 4, (name, 'footprint')
        back = np.isclose(y, 1.15) & (z > 2.3)
        assert x[back].min() == -4.5 and x[back].max() == 4.5, (name, 'back wall')
        floor = np.isclose(z, .03) & np.isclose(abs(x), .62)
        assert np.allclose([y[floor].min(), y[floor].max()], [1.15, 3.5]), (name, 'floor')


def check_all(check_materials):
    rows = fronts.register()
    assert len(rows) == 6 and len(sw.mesh_records) == 24
    assert not sw.chunks and not sw.lights
    hashes = {}
    for k, row in enumerate(rows):
        assert set(row) == {'shell', 'details', 'door', 'body'}
        for key, name in row.items():
            assert name.startswith('FH_Abbey') and name not in hashes
            meta = sw.mesh_records[name]
            assert meta['collision'] == meta['proxy'] == (key == 'body')
            if key == 'door':
                assert not meta['df'] and not meta['nanite']
            if key == 'details':
                assert not meta['df']
            pos, triangles = geometry(name, check_materials)
            if key == 'door':
                check_hinge(name, pos)
            else:
                check_fixed(name, key, pos, triangles)
            hashes[name] = meta['hash']
        if k in (1, 3):
            wash = 'FG_Wash' if 'FG_Wash' in sw.surfaces else 'WardManganaPlaster'
            assert wash in sw.mesh_records[row['shell']]['materials']
        print(k, row['shell'], {key: sw.mesh_records[name]['triangles']
                                for key, name in row.items()})
    assert len(set(hashes.values())) == 24
    # Re-export from fresh pieces. Never read existing geometry as input.
    sw.mesh_records.clear()
    assert rows == fronts.register()
    assert hashes == {name: rec['hash'] for name, rec in sw.mesh_records.items()}
    assert not sw.chunks and not sw.lights
    print('Verified 24 local pieces, six hinge sweeps and repeatable output.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene', type=Path, help='read-only city world.json for material verification')
    args = parser.parse_args()
    if args.scene:
        with args.scene.open(encoding='utf8') as handle:
            sw.surfaces.update(json.load(handle)['materials'])
        if 'FG_Wash' not in sw.surfaces:
            print('Older scene supplied. Using the 3.6 m FG_Wash repeat without its maps.')
            sw.surfaces['FG_Wash'] = dict(metres=[3.6, 3.6])
    assert not sw.mesh_records, 'Run this isolated check in a fresh process.'
    with tempfile.TemporaryDirectory(prefix='ManganaFrontCheck_') as tmp:
        sw.DATA = Path(tmp)
        check_all(args.scene is not None)


if __name__ == '__main__':
    main()
