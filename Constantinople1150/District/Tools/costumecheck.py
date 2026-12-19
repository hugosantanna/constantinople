"""Check the standard street actors through the runtime mesh packer.

This targeted check writes no .person or motion library. It can be run
independently while preparing a full district bake. Render the matching
poses with character_review.py for visual inspection.
"""
import argparse
import json
from unittest.mock import patch
import numpy as np

import ensemble
import street_faces
from wardrobe import TAILORS
from stonework import OUT, TEXTURES, surfaces


def check_cache():
    # Exercise both paths without writing or disturbing any other cache.
    stale = json.dumps(dict(source='earlier', people=[{}] * len(TAILORS)))
    with patch.object(ensemble.Path, 'read_text', return_value=stale), \
            patch.object(ensemble, 'library', return_value='rebuilt') as bake:
        assert ensemble.prior_library() == 'rebuilt'
        bake.assert_called_once_with(list(TAILORS.values()))
    assert ensemble.street_recipe() != ensemble.street_recipe('squarefolk.py')


def exposed_hose(o, pose):
    """Radial test above the raised hem. This excludes the open bottom
    and does not substitute for looking at the silhouette during a stride.
    """
    from sight import rtcore_scene, TriangleMesh
    _, v, w, _, f, _, n = o.buffers[o.pieces['tunic'][0]]
    points = pose.transform(v, n, w)[0]
    scene = rtcore_scene.EmbreeScene()
    cloth = TriangleMesh(scene, points.astype('f'), f.astype('i'))
    high = points[:f[0, 2], 2].max()
    worst = -1.
    for i in o.pieces['hose']:
        _, v, w, _, _, _, n = o.buffers[i]
        leg = pose.transform(v, n, w)[0]
        leg = leg[leg[:, 2] > high + .008]
        if not len(leg):
            continue
        delta = leg - pose.pos('pelvis')
        delta[:, 2] = 0.
        local = np.linalg.norm(delta, axis=1)
        rays = scene.run((leg - delta).astype('f'),
                         (delta / local[:, None]).astype('f'), output=True)
        worst = max(worst, np.max(local - rays['tfar']))
    return worst


def check_mesh(o, full):
    src = list(ensemble.sections(o))
    rig = o.rig
    assert len(rig.names) == 65 and len(set(rig.names)) == 65, o.name
    assert all(p < i for i, p in enumerate(rig.P))
    counts = []
    for lod in range(4 if full else 1):
        mats, vertices, faces = ensemble.packed(src, lod, street_faces.landmarks(o))
        assert mats == [s[0] for s in src]
        assert len(set(mats)) == len(mats)
        assert (vertices['weights'].sum(axis=1) == 255).all()
        assert vertices['bones'].max() < len(rig.names)
        v = vertices['corner']
        for attr in ('pos', 'uv', 'detail', 'normal'):
            assert np.isfinite(v[attr]).all(), (o.name, lod, attr)
        assert np.max(abs(v['pos'])) < o.a.height + .24, (o.name, lod)
        assert faces[:, :3].min() >= 0 and faces[:, :3].max() < len(v)
        assert set(faces[:, 3]) == set(range(len(mats))), (o.name, lod)
        if counts:
            assert len(faces) < counts[-1], (o.name, lod)
        counts.append(len(faces))
        if lod == 0:
            if o.cut.street:
                assert mats[0].endswith('_Near') and surfaces[mats[0]]['relief']
                assert not np.array_equal(v['detail'], v['uv'])
                for name in ('StreetExpression01_N', 'StreetExpression01_M', 'Visage_N', 'Visage_M',
                             'EyeGlass_C'):
                    assert (TEXTURES / (name + '.png')).is_file(), name
            # Reconstruct the eight quantized influences read by Regia.
            w = np.zeros((len(v), len(rig.names)), dtype='f')
            np.put_along_axis(w, vertices['bones'], vertices['weights'] / 255., axis=1)
            for clip, phase in [('Idle', .387), ('Talk', .272), ('Walk', .01), ('Walk', .13),
                                ('Walk', .23), ('Walk', .53), ('Walk', .63), ('Walk', .73)]:
                pose = ensemble.motion(rig, phase, clip, o.name)
                xyz, n = pose.transform(v['pos'], v['normal'], w)
                assert np.isfinite(xyz).all() and np.isfinite(n).all()
                assert -.05 < xyz[:, 2].min() < .06, (o.name, clip, phase, xyz[:, 2].min())
                assert np.linalg.norm(np.ptp(xyz, axis=0)) < 2.7, (o.name, clip, phase)
                protrusion = exposed_hose(o, pose)
                assert protrusion < .003, (o.name, clip, phase, protrusion)
    if o.name == 'Clerk':
        assert sum(key.startswith('PortraitHead_') for key in mats) == 1
        assert {'Iris', 'Lock'} <= set(mats)
    for key in mats:
        for field in ('colorMap', 'normalMap', 'armMap'):
            if field in surfaces[key]:
                assert (TEXTURES / (surfaces[key][field] + '.png')).is_file(), key
    return counts


def run(cast, levels):
    check_cache()
    report = {}
    for name in cast:
        outfit = TAILORS[name]()
        counts = check_mesh(outfit, levels)
        report[name] = counts
        print(name, *counts, flush=True)
    print('PASS', len(report), 'named street models, triangles by level',
          np.sum(list(report.values()), axis=0), flush=True)
    if set(cast) == set(TAILORS) and levels:
        folder = OUT / 'StreetDress'
        folder.mkdir(exist_ok=True)
        (folder / 'levels.json').write_text(json.dumps(report, indent=2), 'utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cast', nargs='*')
    parser.add_argument('--levels', action='store_true', help='Include all four LODs')
    args = parser.parse_args()
    run(args.cast or list(TAILORS), args.levels)
