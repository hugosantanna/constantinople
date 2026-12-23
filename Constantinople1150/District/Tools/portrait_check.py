"""Check a study, its four native LODs and the slider round trip."""
import argparse
import json
import struct

import numpy as np
from scipy.spatial import cKDTree

import bakers
from ensemble import PERSON, digest
from facecheck import check_occlusion
from portrait_study import ROOT, groom, sculpt


def check(folder):
    data = json.loads((folder / 'study.json').read_text('utf-8'))
    record = json.loads((folder / 'mesh.json').read_text('utf-8'))
    raw = (folder / (record['key'] + '.person')).read_bytes()
    assert digest(raw + json.dumps(record['materials']).encode()) == record['hash']
    assert data['mats'] == record['materials']
    magic, count, sections, levels = struct.unpack_from('<4i', raw)
    assert (magic, count, sections, levels) == (115071, len(data['bones']), len(data['mats']), 4)
    with np.load(folder / (data['actor'] + '.npz')) as a:
        heads, parents = a['heads'], a['parents']
        offset = 16
        for i, name in enumerate(data['bones']):
            text, parent, *p = struct.unpack_from('<32si3f', raw, offset)
            assert text.rstrip(b'\0').decode() == name and parent == parents[i] and parent < i
            assert np.allclose(np.array(p) / 100., heads[i] - (heads[parent] if parent >= 0 else 0.))
            offset += 48
        for level in range(4):
            n, m = struct.unpack_from('<2i', raw, offset)
            assert [n, m] == record['lods'][level]
            offset += 8
            v = np.frombuffer(raw, PERSON, n, offset)
            offset += n * PERSON.itemsize
            f = np.frombuffer(raw, '<i4', m * 4, offset).reshape(m, 4)
            offset += m * 16
            assert f[:, :3].min() >= 0 and f[:, :3].max() < n
            assert set(f[:, 3]) == set(range(sections))
            assert v['bones'].max() < count and (v['weights'].sum(axis=1) == 255).all()
            assert all(np.isfinite(v['corner'][k]).all() for k in ('pos', 'normal', 'uv', 'detail'))
            if level == 0:
                delta = np.einsum('i,ijk->jk', list(data['controls'].values()), a['targets'])
                error = np.linalg.norm(v['corner']['pos'] - (a['xyz'] + delta), axis=1).max()
                assert error < 1.e-6, error
                for key in ('bones', 'weights'):
                    assert np.array_equal(a[key], v[key])
                assert np.array_equal(a['faces'], f)
                print(data['actor'], 'maximum LOD0 slider error (mm)', round(error * 1000, 6))
        assert offset == len(raw)
    if data['look'] == 'fine':
        o = bakers.outfit('Wayfarer')
        assert o.rig.names == data['bones'] and [s[0] for s in o.data()] == record['materials']
        groom(o)
        sculpt(o, list(data['controls'].values()))
        check_occlusion(o, .272)
        eye = np.mean(o.a.eye, axis=0)
        anatomy = o.a.V[o.a.real]
        x, y, z = ((anatomy - eye) / o.k).T
        helix = (abs(x) > .084) & (abs(y + .078) < .046) & (abs(z) < .041)
        assert np.any(helix & (x > 0)) and np.any(helix & (x < 0))
        skin = o.buffers[o.pieces['visible'][0]][1]
        assert cKDTree(skin).query(anatomy[helix])[0].max() < 1.e-6
        print('PASS bilateral blink occlusion, ear rims and original rig/slot order')
    print('PASS', record['key'], record['hash'][:12], count, 'joints', levels, 'LODs')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('labels', nargs='+')
    for label in parser.parse_args().labels:
        if not label.replace('_', '').isalnum():
            parser.error('Expected a portrait label')
        check(ROOT / label)
