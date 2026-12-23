"""Build an isolated Regia portrait, motion study and optional .person candidate.

Use the district Python. Blender reads only plain arrays, images and JSON.
Never write to Art/Scene, the motion library, or installed Unreal content.
"""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

import atelier
import bakers
import ensemble
import street_faces as faces
import visitor
from motion import LR, ease, motion, unitrow
from tailor import normals as vertex_normals
from wardrobe import TAILORS

ROOT = Path(__file__).resolve().parents[1] / 'Checks' / 'Portraits'
CONTROLS = ('Jaw width', 'Chin projection', 'Cheekbones', 'Nose bridge',
            'Nose width', 'Lip fullness', 'Mouth width', 'Brow ridge')


def ear_rims(o, skin):
    """Recover both helices clipped by the legacy 84 mm shoulder cut."""
    mat, v, w, uv, f, c, n = skin
    a = o.a
    quads = a.quads()
    center = a.V[quads].mean(axis=1)
    x = abs(center[:, 0]) / o.k
    mask = (x >= .084) & (x < .109) & (center[:, 2] > a.joint('neck_01')[2] + .041 * o.k)
    if not mask.any():
        return skin
    pairs, ids = np.unique(np.stack((quads[mask], a.uvw[:, ::-1][mask]), -1).reshape(-1, 2),
                           axis=0, return_inverse=True)
    rows = ids.reshape(-1, 4) + len(v)
    points = a.V[pairs[:, 0]]
    distance, closest = cKDTree(v).query(points)
    if distance.max() > .018 or not np.any(distance < 1.e-6):
        raise ValueError('Check ear landmarks on the base head')
    tex = a.uv[pairs[:, 1]].copy()
    tex[:, 1] = 1. - tex[:, 1]
    normal = vertex_normals(a.V, np.vstack((quads[:, [0, 1, 2]], quads[:, [0, 2, 3]])))
    return (mat, np.vstack((v, points)), np.vstack((w, w[closest])), np.vstack((uv, tex)),
            np.vstack((f, rows[:, [0, 1, 2]], rows[:, [0, 2, 3]])), np.vstack((c, c[closest])),
            np.vstack((n, normal[pairs[:, 0]])))


def groom(o):
    """Fit the shared fine groom to the hero's own skin and expression rig."""
    # Keep the original material order. The bakery uses different expression
    # UVs, facial joints and garment weights from ordinary street characters.
    replace = {'eyes', 'sheen', 'brows', 'lashes', 'cap', 'locks', 'stray', 'beard', 'moust'}
    order = list(dict.fromkeys(b[0] for b in o.buffers))
    tags = {i: name for name, indices in o.pieces.items() for i in indices}
    keep = [(tags.get(i, ''), buf) for i, buf in enumerate(o.buffers) if tags.get(i) not in replace]
    assert keep[0][0] == 'visible'
    slot, pos, weights, uv, tri, rgb, normals = ear_rims(o, keep[0][1])
    # Split long cheek edges without breaking the existing relief atlas.
    pos, weights, fields, tri, normals = faces.cheek_surface(
        o, pos, weights, np.column_stack((uv, rgb)), tri, normals)
    o.cut.age = float(ease((o.a.years - 24.) / 44.))
    o.cut.male = True
    o.cut.rise, o.cut.tilt, o.cut.thickness = 1.04, -.12, 1.12
    o.cut.street = True
    try:
        for i, (side, _) in enumerate(LR):
            lid, head = o.rig.b['lid' + side], o.rig.b['head']
            available = weights[:, head] + weights[:, lid]
            weights[:, lid] = available * faces.eyelid_weight(o, pos, i)
            weights[:, head] = available - weights[:, lid]
        o.buffers = [(slot, pos, weights, fields[:, :2], tri, fields[:, 2:], normals)]
        o.pieces = defaultdict(list, visible=[0])
        faces.brows(o)
        for i in range(2):
            faces.eye(o, i)
        faces.hairline(o, visitor.TRAVELLER.cut)
        faces.whiskers(o, visitor.TRAVELLER.beard)
    finally:
        o.cut.street = False
    # Each hair ribbon follows its root through a smile or brow raise.
    # The shared groom otherwise binds every hair rigidly to the head.
    tree = cKDTree(pos)
    for group in ('brows', 'beard', 'moust'):
        for i in o.pieces[group]:
            mat, v, _, uv, f, c, n = o.buffers[i]
            starts = np.flatnonzero(uv[:, 1] == 0.)[::2]
            root = (v[starts] + v[starts + 1]) * .5
            counts = np.diff(np.r_[starts, len(v)])
            w = np.repeat(weights[tree.query(root)[1]], counts, axis=0)
            o.buffers[i] = (mat, v, w, uv, f, c, n)
    for tag, buf in keep[1:]:
        o.pieces[tag].append(len(o.buffers))
        o.buffers.append(buf)
    # The lower tear line uses Iris before the brows use Lock. Keep slot
    # numbers stable for game code which hides hair under a helmet.
    indices = sorted(range(len(o.buffers)), key=lambda i: order.index(o.buffers[i][0]))
    remap = {old: new for new, old in enumerate(indices)}
    o.buffers = [o.buffers[i] for i in indices]
    for tag, ids in o.pieces.items():
        o.pieces[tag] = [remap[i] for i in ids]


def offsets(o, xyz):
    """Bounded, smooth changes in local millimetres, shared by skin and hair."""
    unit = .001 * o.k
    x, y, z = ((xyz - np.mean(o.a.eye, axis=0)) / unit).T
    a = abs(x)
    z = np.interp(z, *faces.heights(o))
    front = ease((y + 46.) / 38.) * ease((80. - a) / 13.) * ease((z + 119.) / 19.)
    # Keep the rim of both eyes fixed at the measured closure line.
    front *= 1. - ease((20. - abs(a - 31.)) / 5.) * ease((13. - abs(z)) / 5.)
    side = np.tanh(x / 10.)
    def field(cx, cz, width, height):
        return front * np.exp(-((a - cx) / width)**2 - ((z - cz) / height)**2)
    def delta(dx=0., dy=0., dz=0.):
        return np.stack(np.broadcast_arrays(dx, dy, dz), axis=1) * unit
    cheek = field(43., -26., 22., 19.)
    return np.stack((
        delta(5.2 * side * field(49., -71., 28., 29.)),
        delta(dy=5.4 * field(0., -94., 26., 16.)),
        delta(2.4 * side * cheek, 3.4 * cheek, .9 * cheek),
        delta(dy=4.7 * field(0., -22., 10., 22.)),
        delta(3.4 * side * field(14., -39., 9., 9.)),
        delta(dy=2.7 * field(0., -65., 22., 9.)),
        delta(3.6 * side * field(20., -66., 15., 11.)),
        delta(dy=3.1 * field(25., 16., 24., 10.)),
    ))


def sculpt(o, settings):
    """Apply the same sliders before the native packer builds the four LODs."""
    if not any(settings):
        return
    def change(x):
        return np.einsum('i,ijk->jk', settings, offsets(o, x))
    for i, (mat, v, w, uv, f, c, n) in enumerate(o.buffers):
        if mat not in (o.skin, 'Lock'):
            continue
        # Transform authored normals with the inverse transpose of the warp.
        step = 1.e-5
        jac = np.eye(3) + np.stack([(change(v + d) - change(v - d)) / (2 * step)
                                   for d in np.eye(3) * step], axis=1)
        if np.min(np.linalg.det(jac)) <= 0.:
            raise ValueError('Face controls produced a folded surface')
        normal = unitrow(np.linalg.solve(jac, n[:, :, None])[:, :, 0])
        o.buffers[i] = (mat, v + change(v), w, uv, f, c, normal)


def read_preset(path, actor, look):
    data = json.loads(path.read_text('utf-8'))
    if (data.get('schema') != 1 or data.get('actor') != actor or data.get('look') != look
            or set(data['controls']) != set(CONTROLS)):
        raise ValueError('Preset version, subject, look or controls do not match')
    values = [data['controls'][key] for key in CONTROLS]
    if any(type(x) not in (int, float) or not math.isfinite(x) or abs(x) > 1 for x in values):
        raise ValueError('Each slider must be a finite number between -1 and 1')
    return values


def clips(o):
    h = o.rig
    if o.name == 'Wayfarer':
        yield 'Idle', 105, 5.8, lambda t: atelier.garment(motion(h, t, 'Idle', o.name), t, idle=True)
        yield 'Walk', 48, .83, lambda t: visitor.stride(h, t)
        yield 'Run', 48, .548, lambda t: visitor.stride(h, t, True)
        # A facial acting exercise using the project's original expression
        # curves. This take is intentionally absent from the street library.
        def expression(t):
            p = motion(h, 0., 'Idle', o.name)
            bakers.portrait.expression(p, t, 'waiting')
            return p
        yield 'Expression study', 144, 4.8, expression
    else:
        for name, count, seconds in [('Idle', 116, 6.2), ('Talk', 109, 5.95), ('Walk', 36, 1.047)]:
            yield name, count, seconds, lambda t, key=name: motion(h, t, key, o.name)


def export(o, folder, actor, look, controls):
    rig = o.rig
    mats, v, f = ensemble.packed(list(ensemble.sections(o)), 0, faces.landmarks(o))
    corner = v['corner']
    targets = np.zeros((len(CONTROLS), len(v), 3), 'f')
    selected = np.unique(f[np.isin(f[:, 3], [i for i, mat in enumerate(mats)
                         if mat in (o.skin, 'Lock', 'PortraitHead_' + o.skin)]), :3])
    targets[:, selected] = offsets(o, corner['pos'][selected])
    tracks, samples = [], []
    for name, count, seconds, fn in clips(o):
        samples.extend(fn(i / count).local() for i in range(count))
        tracks.append(dict(name=name, count=count, seconds=seconds))
    poses = np.stack(samples)
    if not np.isfinite(poses).all() or not (v['weights'].sum(axis=1) == 255).all():
        raise ValueError('Invalid pose or influence data')
    # Reconstruct the exact bind pose written by rig_mesh. Tool sockets
    # such as HeldLoaf have a zero offset relative to the root.
    heads = rig.offsets.copy()
    for i, parent in enumerate(rig.P):
        if parent >= 0:
            heads[i] += heads[parent]
    np.savez(folder / (actor + '.npz'), xyz=corner['pos'], normal=corner['normal'], uv=corner['uv'],
             detail=corner['detail'], rgba=corner['rgba'], faces=f, bones=v['bones'], weights=v['weights'],
             heads=heads, parents=rig.P, targets=targets, poses=poses)
    data = dict(schema=1, actor=actor, look=look, name=actor, mats=mats, bones=rig.names, tracks=tracks,
                controls=dict(zip(CONTROLS, controls)), recipes={k: ensemble.surfaces[k] for k in mats})
    (folder / 'study.json').write_text(json.dumps(data, indent=2), 'utf-8')
    print(actor, len(rig.names), 'bones', len(v), 'vertices', len(f), 'triangles', len(poses), 'keys')


def reference(o, folder):
    mats, v, f = ensemble.packed(list(ensemble.sections(o)), 0, faces.landmarks(o))
    c = v['corner']
    np.savez(folder / 'Original.npz', xyz=c['pos'], normal=c['normal'], uv=c['uv'],
             detail=c['detail'], rgba=c['rgba'], faces=f, bones=v['bones'], weights=v['weights'])
    return mats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', help='New output folder under Checks/Portraits')
    parser.add_argument('--actor', choices=['Wayfarer', *TAILORS], default='Wayfarer')
    parser.add_argument('--fine', action='store_true', help='Try the finer hero groom and eye fit')
    parser.add_argument('--preset', type=Path, help='Blender slider file for this subject and look')
    parser.add_argument('--bake', action='store_true', help='Also build an isolated four-level Regia mesh')
    opt = parser.parse_args()
    if not opt.label.replace('_', '').isalnum() or (opt.fine and opt.actor != 'Wayfarer'):
        parser.error('Use letters, numbers and underscores. Only Wayfarer has an alternate groom.')
    look = 'fine' if opt.fine else 'original'
    settings = read_preset(opt.preset, opt.actor, look) if opt.preset else [0.] * len(CONTROLS)
    folder = ROOT / opt.label
    folder.mkdir(parents=True, exist_ok=False)
    o = bakers.outfit('Wayfarer') if opt.actor == 'Wayfarer' else TAILORS[opt.actor]()
    if opt.fine:
        original = reference(o, folder)
        groom(o)
        assert [s[0] for s in ensemble.sections(o)] == original
    export(o, folder, opt.actor, look, settings)
    if opt.bake:
        sculpt(o, settings)
        old = ensemble.DATA
        try:
            ensemble.DATA = folder
            record = ensemble.rig_mesh(o)
            (folder / 'mesh.json').write_text(json.dumps(record, indent=2), 'utf-8')
        finally:
            ensemble.DATA = old


if __name__ == '__main__':
    main()
