"""Small binary glTF 2.0 writer for the metric District outfit buffers.

The district uses X to the wearer's left, Y forward and Z up. The in-game
viewer expects X left, Y up, Z forward. Reflect exactly once, including
triangle winding and the pseudovector portion of quaternions.
"""
from __future__ import annotations

from io import BytesIO
import json
import struct

import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation

from kit import OUTPUT, WEAVE, digest, export_bytes, surface, unit


def xyz(array):
    return np.asarray(array)[..., [0, 2, 1]]


def orientation(rotation):
    return Rotation.from_matrix(xyz(rotation)[..., [0, 2, 1], :]).as_quat()


def compact_weights(w):
    """Limit each vertex to four influences, preserving an exact sum of 255."""
    index = np.argsort(-w, axis=1, kind='stable')[:, :4]
    top = np.take_along_axis(w, index, axis=1).astype('f8')
    discarded = np.abs(1. - top.sum(1))
    top /= top.sum(1, keepdims=True)
    value = np.rint(255 * top).astype('i')
    value[:, 0] += 255 - value.sum(1)
    index[value == 0] = 0
    if value.min() < 0 or value.max() > 255 or index.max() > 65535:
        raise ValueError('Invalid skin weights')
    return index.astype('u1' if index.max() < 256 else '<u2'), value.astype('u1'), float(max(discarded))


def tangents(p, n, uv, tris):
    """Average UV derivatives, orthogonalise and keep tangent-space parity."""
    a, b, c = tris.T
    ab, ac = p[b] - p[a], p[c] - p[a]
    tu, tv = uv[b] - uv[a], uv[c] - uv[a]
    det = tu[:, 0] * tv[:, 1] - tv[:, 0] * tu[:, 1]
    sign = np.sign(det)[:, None]
    derivative_u = unit(ab * tv[:, 1, None] - ac * tu[:, 1, None]) * sign
    derivative_v = unit(ac * tu[:, 0, None] - ab * tv[:, 0, None]) * sign

    def average(values):
        out = np.zeros_like(p, dtype='f8')
        for idx in (a, b, c):
            np.add.at(out, idx, values)
        return out

    u = average(derivative_u)
    u -= (u * n).sum(1, keepdims=True) * n
    fallback = np.linalg.norm(u, axis=1) < 1.e-6
    axis = np.eye(3)[np.abs(n[fallback]).argmin(1)]
    u[fallback] = np.cross(axis, n[fallback])
    u = unit(u)
    parity = np.where((np.cross(n, u) * average(derivative_v)).sum(1) < 0., -1., 1.)
    return np.column_stack((u, parity))


def jpeg(pixels, quality=93):
    data = BytesIO()
    image = Image.fromarray(np.clip(pixels, 0, 255).astype('u1'))
    image.save(data, 'JPEG', quality=quality, subsampling=0)
    return data.getvalue()


def pack(doc, binary):
    """One self-contained GLB with JSON and binary chunks aligned to four bytes."""
    doc['buffers'] = [{'byteLength':len(binary)}]
    packed = json.dumps(doc, separators=(',', ':'), ensure_ascii=False, allow_nan=False).encode('utf8')
    packed += b' ' * (-len(packed) % 4)
    binary.extend(b'\0' * (-len(binary) % 4))
    return (struct.pack('<4sIIII',b'glTF',2,28+len(packed)+len(binary),len(packed),0x4e4f534a)
            + packed + struct.pack('<I4s',len(binary),b'BIN\0') + binary)


class Model:
    def __init__(self, key, folder=None):
        self.key = key
        self.folder = folder or OUTPUT
        self.bin = bytearray()
        self.doc = {
            'asset': {'version': '2.0', 'generator': 'Constantinople 1150 / Chronicle'},
            'scene': 0, 'scenes': [{'name': key, 'nodes': []}],
            'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': [],
        }
        self.images = {}
        self.materials = {}
        self.resource = {}
        self.rig = None
        self.triangles = 0
        self.vertices = 0
        self.bounds = []
        self.parents = []
        self.loss = 0.
        self.actions = {}

    def put(self, where, value):
        array = self.doc.setdefault(where, [])
        array.append(value)
        return len(array) - 1

    def view(self, data, target=None):
        self.bin.extend(b'\0' * (-len(self.bin) % 4))
        record = {'buffer': 0, 'byteOffset': len(self.bin), 'byteLength': len(data)}
        if target is not None:
            record['target'] = target
        self.bin.extend(data)
        return self.put('bufferViews', record)

    def accessor(self, data, dtype='<f4', *, target=None, normalized=False, bound=False):
        a = np.ascontiguousarray(data, dtype=dtype)
        count = len(a)
        if not count or not np.isfinite(a).all():
            raise ValueError('Empty or nonfinite accessor')
        if a.ndim == 1:
            kind = 'SCALAR'
        else:
            kind = {2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}[a.shape[1]]
        record = {
            'bufferView': self.view(a.tobytes(), target), 'count': count,
            'componentType': {'<f4': 5126, '<u4': 5125, '<u2': 5123, 'u1': 5121}[dtype],
            'type': kind,
        }
        if normalized:
            record['normalized'] = True
        if bound:
            record.update(min=a.reshape(count, -1).min(0).tolist(), max=a.reshape(count, -1).max(0).tolist())
        return self.put('accessors', record)

    def node(self, name, parent=None, **options):
        ix = self.put('nodes', {'name': name, **options})
        self.parents.append(parent)
        if parent is None:
            self.doc['scenes'][0]['nodes'].append(ix)
        else:
            self.doc['nodes'][parent].setdefault('children', []).append(ix)
        return ix

    def skin(self, rig, sockets):
        if self.doc['nodes']:
            raise ValueError('The skeleton must be exported first')
        self.rig = rig
        for i, name in enumerate(rig.names):
            parent = int(rig.P[i])
            if parent >= i:
                raise ValueError(f'Parent must precede {name}')
            self.node(name, None if parent == -1 else parent, translation=xyz(rig.offsets[i]).tolist())
        for name, (bone, offset, basis) in sockets.items():
            self.node(name, int(rig.b[bone]), translation=xyz(offset).tolist(),
                      rotation=orientation(basis).tolist(), extras={'socket': name})
        # glTF matrices are stored column-major. Rest pose rotations are identity.
        inverse = np.tile(np.eye(4), (len(rig.H), 1, 1))
        inverse[:, 3, :3] = -xyz(rig.H)
        self.doc['skins'] = [dict(name=self.key + '_rig', joints=list(range(len(rig.H))),
                                  skeleton=0, inverseBindMatrices=self.accessor(inverse.reshape(-1, 16)))]

    def texture(self, name):
        if name not in self.images:
            if name in self.resource:
                raw = self.resource[name]
            else:
                with Image.open(WEAVE / (name + '.png')) as im:
                    image = im.convert('RGB')
                    if name.endswith('_N'):
                        image = image.resize((512, 512), Image.Resampling.LANCZOS)
                        pixels = np.array(image)
                        pixels[:, :, 1] = 255 - pixels[:, :, 1]
                    else:
                        pixels = np.array(image)
                raw = jpeg(pixels, 93 if name.endswith('_N') else 88)
            ix = self.put('images', {'name': name, 'mimeType': 'image/jpeg', 'bufferView': self.view(raw)})
            self.images[name] = self.put('textures', {'source': ix})
        return {'index': self.images[name]}

    def material(self, name):
        if name in self.materials:
            return self.materials[name]
        rec = surface[name]
        albedo = list(np.clip(rec['color'], 0., 1.)) + [1.]
        pbr = dict(baseColorFactor=albedo, metallicFactor=min(1., rec['metal']),
                   roughnessFactor=min(1., rec['rough']))
        result = dict(name=name, pbrMetallicRoughness=pbr, doubleSided=bool(rec.get('both')))
        if rec.get('colorMap'):
            pbr['baseColorTexture'] = self.texture(rec['colorMap'])
        if rec.get('normalMap'):
            result['normalTexture'] = dict(self.texture(rec['normalMap']), scale=rec.get('normalScale', .65))
        if rec.get('armMap'):
            pbr['metallicRoughnessTexture'] = self.texture(rec['armMap'])
            result['occlusionTexture'] = dict(self.texture(rec['armMap']), strength=.68)
        self.materials[name] = self.put('materials', result)
        return self.materials[name]

    def primitive(self, name, mat, positions, weights, uv, faces, colour, normals, *, view='prop',
                  instances=None):
        # Skip zero-area seams and discard any vertices made redundant by a trim.
        points = xyz(positions).astype('f8')
        a, b, c = points[faces].transpose(1, 0, 2)
        area = np.cross(b - a, c - a)
        live = np.sum(area * area, axis=1) > 1.e-24
        if not live.any():
            raise ValueError('Empty primitive ' + name)
        keep, index = np.unique(faces[live, ::-1], return_inverse=True)
        f = index.reshape(-1, 3)
        p, t = points[keep], uv[keep]
        n = unit(xyz(normals[keep]).astype('f8'))
        # A pinched cap can have no averaged normal at the apex.
        singular = np.linalg.norm(n, axis=1) < .99
        if singular.any():
            corrected = np.zeros_like(n)
            for tri in f.T:
                np.add.at(corrected, tri, -area[live])
            n[singular] = unit(corrected[singular])
            n[np.linalg.norm(n, axis=1) < .99] = [0., 1., 0.]

        def vertex(a, dtype='<f4', **kw):
            return self.accessor(a, dtype, target=34962, **kw)

        # Vertex tint is linear. A fourth channel keeps every vertex 4-byte aligned.
        tint = np.ones((len(p), 4), 'u1') * 255
        tint[:, :3] = np.rint(np.clip(colour[keep, :3] * 255, 0, 255))
        attributes = dict(POSITION=vertex(p, bound=True), NORMAL=vertex(n),
                          COLOR_0=vertex(tint, 'u1', normalized=True))
        spec = surface[mat]
        if any(spec.get(k) for k in ('colorMap', 'normalMap', 'armMap')):
            attributes['TEXCOORD_0'] = vertex(t)
        if spec.get('normalMap'):
            attributes['TANGENT'] = vertex(tangents(p, n, t, f))
        if self.rig is not None:
            joints, quantized, error = compact_weights(weights[keep])
            self.loss = max(self.loss, error)
            attributes['JOINTS_0'] = vertex(joints, 'u1' if joints.itemsize == 1 else '<u2')
            attributes['WEIGHTS_0'] = vertex(quantized, 'u1', normalized=True)
        indices = self.accessor(f.ravel(), '<u2' if len(p) < 65536 else '<u4', target=34963)
        primitive = dict(attributes=attributes, indices=indices, material=self.material(mat))
        mesh = self.put('meshes', dict(name=name, primitives=[primitive]))
        if instances and self.rig is not None:
            raise ValueError('Only rigid geometry may share instance transforms')
        options = {'skin': 0} if self.rig is not None else {}
        for place in instances or [dict(name=name)]:
            node = self.node(**place, mesh=mesh, extras=dict(view=view, finish=mat), **options)
            # Count the geometry on screen. The same mesh can appear many
            # times, e.g. thirty checkers, with one vertex buffer per colour.
            points = p
            while node is not None and instances:
                tr = self.doc['nodes'][node]
                if 'rotation' in tr:
                    points = points @ Rotation.from_quat(tr['rotation']).as_matrix().T
                if 'translation' in tr:
                    points = points + tr['translation']
                node = self.parents[node]
            self.bounds.extend([points.min(0), points.max(0)])
            self.vertices += len(keep)
            self.triangles += len(f)

    def animation(self, key, seconds, poses, **metadata):
        # Pose.local() outputs parent-relative translations in centimetres.
        data = np.asarray(poses, dtype='f')
        rotations = data[:, :, [0, 2, 1, 3]].copy()
        rotations[:, :, :3] *= -1.
        translations = xyz(data[:, :, 4:]) * .01
        reverse = (rotations[:-1] * rotations[1:]).sum(2) < 0
        rotations[1:] *= np.cumprod(np.where(reverse, -1., 1.), axis=0)[..., None]
        timeline = np.linspace(0., seconds, len(data), dtype='f')
        track = self.accessor(timeline, bound=True)
        animation = {'name': key, 'samplers': [], 'channels': [], 'extras': metadata}
        for i in range(len(self.rig.H)):
            for action, values, rest in (
                ('rotation', rotations[:, i], [0., 0., 0., 1.]),
                ('translation', translations[:, i], xyz(self.rig.offsets[i]))
            ):
                if np.max(np.abs(values - rest)) < 1.e-6:
                    continue
                target = self.accessor(values)
                index = len(animation['samplers'])
                animation['samplers'].append(dict(input=track, output=target, interpolation='LINEAR'))
                animation['channels'].append(dict(sampler=index, target=dict(node=i, path=action)))
        self.put('animations', animation)
        self.actions[key] = dict(seconds=seconds, frames=len(data), **metadata)

    def save(self, **metadata):
        if metadata.get('kind') in ('actor', 'view', 'fitting'):
            from skylight import bake
            bake(self)
        self.doc['asset']['extras'] = {'id':self.key,'metres':True,'forward':'+Z','up':'+Y',**metadata}
        data = pack(self.doc,self.bin)
        path = self.folder / (self.key + '.glb')
        export_bytes(path, data)
        bounds = np.stack([np.min(self.bounds, 0), np.max(self.bounds, 0)]).round(6).tolist()
        result = dict(file=path.name, sha256=digest(data), bytes=len(data), triangles=self.triangles,
                      vertices=self.vertices, bounds=bounds, **metadata)
        if self.rig is not None:
            result.update(joints=len(self.rig.H), clips=self.actions,
                          maxDroppedInfluence=round(self.loss, 6))
        return result
