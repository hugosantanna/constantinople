"""Check the public street faces in motion and exercise the import plan.

This runs the editor's Python registration and parent-selection branches
against a recording stub. It does not launch Unreal or compile shaders.
No private head assets, editor packages or personal actor data are read.
"""
import ast
from collections import defaultdict
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import cv2
import numpy as np
from scipy.spatial import cKDTree

import bakers
import ensemble
from motion import LR, motion
from stonework import TEXTURES, seedfor, surfaces
import street_faces as faces
from wardrobe import TAILORS


def check_registration(recipes):
    """Record the actual texture references, parent keys and cache hits."""
    source = Path(__file__).with_name('install.py')
    code = ast.parse(source.read_text('utf-8'))
    functions = {'texture', 'sample', 'scalar', 'vector', 'makeparent', 'use', 'stamp', 'req'}
    plan = [node for node in code.body if (
        isinstance(node, ast.FunctionDef) and node.name in functions) or (
        isinstance(node, ast.For) and isinstance(node.target, ast.Name)
        and node.target.id == 'recipe')]
    assert sum(isinstance(node, ast.For) for node in plan) == 1
    textures, cache, assets, samples = {}, {}, {}, defaultdict(dict)
    u = Mock()
    u.Texture2D = SimpleNamespace

    def props(obj, **kw):
        vars(obj).update(kw)
        return obj

    def node(name, *_args, **kwargs):
        return SimpleNamespace(name=name, **kwargs)

    def wire(src, dst, socket):
        if socket == 'UVs':
            samples[env['master'].name][dst.texture.name] = getattr(src, 'coordinate_index', 0)

    def create(name, folder, *_):
        assets[folder + '/' + name] = node(name)
        return assets[folder + '/' + name]

    # Registration uses the live file stamps and texture loader logic.
    # Only Unreal object creation, expression math and editor I/O are
    # replaced. An unregistered sample or slot will fail the lookup.
    env = dict(world={'materials': recipes}, root=TEXTURES.parent.parent,
               texfolder='/T/', matfolder='/M/', u=u, textures=textures, cache=cache,
               hashlib=hashlib, json=json, os=os, defaultdict=defaultdict,
               asset=lambda path, dest: node(path.stem), lookup=assets.get,
               factory=SimpleNamespace(create_asset=create), lib=Mock(), edit=Mock(),
               info=Mock(), savecache=Mock(), save=Mock(), setprops=props, expr=node,
               plug=Mock(), wire=wire, op=Mock(), add=Mock(), mul=Mock(), C=Mock(),
               parents={}, version='test', SURFACES=False)
    exec(compile(ast.Module(body=plan, type_ignores=[]), str(source), 'exec'), env)
    for key, rec in recipes.items():
        result = env['use'](key, rec)
        parent = env['edit'].set_material_instance_parent.call_args.args[1].name
        assert result.name == 'MI_' + key
        if rec.get('relief'):
            street = bool(rec.get('streetRelief'))
            atlas = 'StreetExpression01' if street else 'Expression'
            assert parent.endswith('_StreetExpression01' if street else '_Expression01')
            assert samples[parent] == {'Visage_M': 0, 'Visage_N': 0,
                                       atlas + '_M': 1, atlas + '_N': 1}
            assert cache['/M/' + parent] == env['version']
            assert cache['/M/MI_' + key].endswith('-StreetExpression01') == street
        # A repeat must hit both the parent and instance caches.
        count = env['edit'].set_material_instance_parent.call_count
        env['parents'].clear()
        assert env['use'](key, rec) is result
        assert env['edit'].set_material_instance_parent.call_count == count
    for stem in ('Expression', 'StreetExpression01', 'Visage'):
        mask, normal = textures[stem + '_M'], textures[stem + '_N']
        assert not mask.srgb and not normal.srgb and not normal.flip_green_channel
        assert mask.compression_settings is u.TextureCompressionSettings.TC_MASKS
        assert normal.compression_settings is u.TextureCompressionSettings.TC_NORMALMAP
    assert textures['EyeGlass_C'].srgb and recipes['Iris']['colorMap'] == 'EyeGlass_C'
    assert len({id(textures[n]) for n in textures}) == len(textures)
    print('Registration OK', len(textures), 'texture bindings in', len(recipes), 'recipes')


def check_images():
    def read(name, shape):
        data = cv2.imread(str(TEXTURES / (name + '.png')))
        assert data is not None and data.shape == shape, name
        return data[:, :, ::-1]

    eye = read('EyeGlass_C', (512, 512, 3))
    assert eye[:16, :16].min() == 255 and eye[256, 256].max() < 64
    assert eye[256, 390].min() > 155
    for suffix, value in (('_M', [.14, .19, .42]), ('_N', [.5, .5, 1.])):
        old = read('Expression' + suffix, (1024, 1024, 3))
        both = read('StreetExpression01' + suffix, (1024, 2048, 3))
        for half in np.split(both, 2, axis=1):
            assert not np.array_equal(half, old)
            assert np.max(np.abs(half[:, :5] / 255. - value)) < .009
            assert np.std(half[170:770, 274:681, 0]) > 6.
        assert not np.array_equal(*np.split(both, 2, axis=1))


def check_occlusion(o, peak):
    """Probe each cornea from the front as the upper lid descends."""
    from sight import rtcore_scene, TriangleMesh
    counts = []
    for phase in [peak - .016, peak - .006, peak]:
        pose = motion(o.rig, phase, 'Idle', o.name)
        xyz, tris = [], []
        offset = 0
        for ix in [o.pieces['visible'][0], *o.pieces['cornea']]:
            _, v, w, _, f, _, n = o.buffers[ix]
            q = pose.transform(v, n, w)[0]
            head = (q - pose.pos('head')) @ pose.R[o.rig.b['head']]
            xyz.append((head + o.rig.H[o.rig.b['head']]) * (1000. / o.k))
            tris.append(f + offset)
            offset += len(v)
        scene = rtcore_scene.EmbreeScene()
        mesh = TriangleMesh(scene, np.vstack(xyz).astype('f'), np.vstack(tris).astype('i'))
        samples = []
        for i in range(2):
            cx, _, cz = faces.optical_fit(o, i)
            x, z = np.meshgrid(cx + np.arange(-9., 9.1, .31), cz + np.arange(-6.5, 6.51, .25))
            rays = np.stack([x.ravel(), np.full(x.size, 80.), z.ravel()], axis=-1)
            rays += o.a.eye[i] * (1000. / o.k)
            hit = scene.run(rays.astype('f'), np.tile([0., -1., 0.], (len(rays), 1)).astype('f'),
                            output=True)
            samples.append(np.count_nonzero((hit['primID'] >= len(tris[0])) & (hit['geomID'] >= 0)))
        counts.append(samples)
    for opened, closing, shut in zip(*counts):
        assert opened > closing > shut and shut == 0, (o.name, counts)


def check_eye(o):
    """Use the quantized skin weights of the actual close mesh."""
    eye, scale, _ = faces.landmarks(o)
    mats, packed, tris = ensemble.packed(list(ensemble.sections(o)), 0, faces.landmarks(o))
    skin = 'PortraitHead_' + o.skin if o.name == 'Clerk' else o.skin
    ids = np.unique(tris[tris[:, 3] == mats.index(skin), :3])
    near = packed['corner'][ids]
    # Keep the full outer rim of the ear when cropping the shoulders.
    anatomy = o.a.V[o.a.real]
    X, Y, Z = ((anatomy - eye) / scale).T
    helix = (abs(X) > .081) & (abs(X) < .101) & (abs(Y + .078) < .046) & (abs(Z) < .041)
    if helix.any():
        assert cKDTree(near['pos']).query(anatomy[helix])[0].max() < 1.e-6, o.name
    # The active chart is registered to four landmarks on each head.
    x, y, z = ((near['pos'] - eye) / scale).T
    local = (abs(x) < .063) & (y > .002) & (abs(z) < .085)
    assert np.all((near['detail'][local, 0] > .5) == o.cut.male)
    assert np.ptp(near['rgba'][local, 3]) > 19
    tree = cKDTree(near['pos'])
    peak = .192 + (seedfor(o.name + '/stance') % 19) / 190.
    check_occlusion(o, peak)
    closed = motion(o.rig, peak, 'Idle', o.name)
    worst_gap = 0.
    for i, (s, side) in enumerate(LR):
        top, low = faces.rims(o, i)
        dist, ix = tree.query(np.concatenate([top, low]))
        assert dist.max() < 1.e-6
        v = packed[ids[ix]]
        w = np.zeros((len(v), len(o.rig.names)))
        np.put_along_axis(w, v['bones'], v['weights'] / 255., axis=1)
        assert np.allclose(w.sum(axis=1), 1.)
        pos = closed.transform(v['corner']['pos'], v['corner']['normal'], w)[0]
        p = (pos - closed.pos('globe' + s)) @ closed.R[o.rig.b['head']] * (1000. / scale)
        top, low = np.split(p, 2)
        mid = faces.optical_fit(o, i)[0]
        across = abs(top[:, 0] - mid) < 6.1
        gap = top[:, 2] - np.interp(top[:, 0] * side, low[:, 0] * side, low[:, 2])
        worst_gap = max(worst_gap, float(np.max(np.abs(gap[across]))))
        assert np.max(gap[across]) < .16 and np.min(gap[across]) > -.65, (o.name, gap)
    widest = 0.
    axes = []
    for i, ix in enumerate(o.pieces['cornea']):
        # UVs project through both hemispheres. Sample the outer apex
        # and avoid double-counting the first vertex along the UV seam.
        _, xyz, _, uv, _, _, normal = o.buffers[ix]
        middle = (np.linalg.norm(uv - .5, axis=1) < .001) & (xyz[:, 1] > o.a.eye[i][1])
        _, unique = np.unique(xyz[middle], axis=0, return_index=True)
        axis = normal[middle][unique].mean(axis=0)
        assert axis[1] > .96, (o.name, axis)
        axes.append(axis)
    assert len(axes) == 2
    # Check synchronous gaze in the head frame across head turns.
    for clip in ('Idle', 'Talk', 'Walk'):
        for phase in np.arange(9) / 9.:
            pose = motion(o.rig, phase, clip, o.name)
            local = pose.R[o.rig.b['head']].T
            glances = []
            reflections = []
            for i, (s, side) in enumerate(LR):
                optical = faces.optical_fit(o, i)
                relative = local @ pose.R[o.rig.b['globe' + s]]
                delta = relative @ optical - optical
                glances.append(delta[[0, 2]])
                axis = relative @ axes[i]
                reflections.append(np.rad2deg(np.arctan2(axis[0], axis[1])))
            error = np.linalg.norm(glances[0] - glances[1])
            widest = max(widest, float(error))
            assert error < .52, (o.name, clip, phase, error)
            convergence = reflections[1] - reflections[0]
            assert 1.04 < convergence < 1.36, (o.name, clip, phase, convergence)
    return worst_gap, widest


def run():
    calls = []
    for name, make in TAILORS.items():
        o = make()
        if o.cut.street:
            assert o.skin.endswith('_Street_Near')
            calls.append(check_eye(o))
    print('Eyes OK', len(calls), 'actors, maxima in mm for blink seam and gaze difference',
          np.round(np.max(calls, axis=0), 3))
    # A newly named resident can be authored without changing a central
    # list of role names. A dedicated task must keep its original rig.
    new = replace(TAILORS['Clerk'], key='MarketCopyist')()
    assert new.rig.street_person == new.name
    check_eye(new)
    task = replace(TAILORS['Clerk'], key='BalePorter')()
    assert not hasattr(task.rig, 'street_person')
    for make in list(bakers.CREW.values()) + [bakers.visitor.TRAVELLER]:
        o = make()
        assert not hasattr(o.rig, 'street_person')
        bakers.portrait.finish_skin(o)
        assert not o.cut.street and 'streetRelief' not in surfaces[o.skin]
        assert faces.landmarks(o)[2] is None
        for mat, _, _, uv, *_ in o.buffers:
            if mat == 'Iris':
                assert np.all((uv >= .015) & (uv < .026))
    recipes = {k: v for k, v in surfaces.items() if k.endswith('_Near') or k == 'Iris'}
    check_images()
    check_registration(recipes)
    check_registration(dict(reversed(list(recipes.items()))))
    print('PASS street face checks')


if __name__ == '__main__':
    run()
