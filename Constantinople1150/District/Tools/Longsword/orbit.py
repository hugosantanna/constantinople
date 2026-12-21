"""Make an offline WebGL study from the two static meshes exported by Blender."""
from base64 import b64encode
from html import escape
import json
from pathlib import Path
from struct import unpack


def data64(data):
    return b64encode(data).decode('ascii')


def read_glb(path, *, maps=False):
    """Read the specific single primitive, tightly packed GLBs from export.py."""
    with path.open('rb') as stream:
        magic, version, size, n, tag = unpack('<4sIII4s', stream.read(20))
        if (magic, version, size, tag) != (b'glTF', 2, path.stat().st_size, b'JSON'):
            raise ValueError(path)
        gltf = json.loads(stream.read(n))
        length, tag = unpack('<I4s', stream.read(8))
        base = stream.tell()
        if tag != b'BIN\0' or length + base != size:
            raise ValueError(path)

        def chunk(index):
            view = gltf['bufferViews'][index]
            offset, size = view.get('byteOffset', 0), view['byteLength']
            if view['buffer'] or 'byteStride' in view or not 0 <= offset < offset + size <= length:
                raise ValueError(view)
            stream.seek(base + offset)
            return stream.read(size)

        if maps:
            material, = gltf['materials']
            pbr = material['pbrMetallicRoughness']
            result = {}
            for name, slot in (('BaseColor', pbr['baseColorTexture']),
                               ('NormalGL', material['normalTexture']),
                               ('ORM', material['occlusionTexture'])):
                tex = gltf['textures'][slot['index']]
                source = tex.get('source')
                if source is None:
                    source = tex['extensions']['EXT_texture_webp']['source']
                image = gltf['images'][source]
                data = chunk(image['bufferView'])
                if image['mimeType'] != 'image/webp' or data[:4] != b'RIFF' or data[8:12] != b'WEBP':
                    raise ValueError(image)
                result[name] = data
            return result

        mesh, = gltf['meshes']
        primitive, = mesh['primitives']
        if primitive.get('mode', 4) != 4:
            raise ValueError('Expected triangles')
        attrs = primitive['attributes']
        accessors = gltf['accessors']
        vertices = accessors[attrs['POSITION']]['count']
        indices = accessors[primitive['indices']]['count']
        if vertices < 3 or not indices or indices % 3:
            raise ValueError('Invalid geometry')
        raw = bytearray()
        for name, components in (('POSITION', 3), ('NORMAL', 3), ('TEXCOORD_0', 2),
                                 ('TANGENT', 4), ('indices', 1)):
            idx = name == 'indices'
            item = accessors[primitive[name] if idx else attrs[name]]
            count, kind, width = (indices, 5123, 2) if idx else (vertices, 5126, 4)
            if (item['count'], item['componentType'], item['type']) != (
                    count, kind, 'SCALAR' if idx else 'VEC' + str(components)):
                raise ValueError(item)
            data = chunk(item['bufferView'])
            if item.get('byteOffset', 0) or len(data) != components * width * count:
                raise ValueError(item)
            raw.extend(data)
        return dict(encoded=data64(raw), vertices=vertices, indices=indices)


def write(out, poster, embed=True):
    html = Path(__file__).with_name('orbit.html.in').read_text(encoding='utf-8')
    delivery = out / 'Delivery'
    data = json.loads((delivery / 'Rosette.json').read_bytes())
    models = []
    for variant in ('Reference', 'Regia'):
        record = data['variants'][variant]
        model = read_glb(delivery / ('SM_Rosette_' + variant + '.glb'))
        if model['indices'] != 3 * record['lods'][0]['triangles']:
            raise ValueError('Detail count mismatch')
        # The sockets are axial. Z in the Unreal file becomes Y in the GLB.
        if any(x or y for x, y, z in record['sockets'].values()):
            raise ValueError('Unexpected off-axis marker')
        low, high = record['lods'][0]['bounds_cm']
        model['length'] = round(high[2] - low[2], 3)
        model['axis'] = {k: p[2] / 100 for k, p in record['sockets'].items()}
        models.append(model)
    html = html.replace('@MESHES@', json.dumps(models, separators=(',', ':')))
    textures = read_glb(out / 'Orbit' / 'Light.glb', maps=True)
    for key, name in (('BASE', 'BaseColor'), ('NRM', 'NormalGL'), ('ORM', 'ORM'), ('POSTER', None)):
        data = textures[name] if name else poster.read_bytes()
        if embed:
            src = ('data:image/webp;base64,' if name else 'data:image/png;base64,') + data64(data)
        else:
            file = out / 'Orbit' / ('T_Rosette_' + name + '.webp') if name else poster
            if name:
                file.write_bytes(data)
            src = escape(file.resolve().as_posix())
        html = html.replace('@' + key + '@', src)
    path = out / ('Rosette-3D.html' if embed else 'Review.html')
    path.write_bytes(html.encode('utf-8'))
    print('PASS', path.name, path.stat().st_size, 'bytes', flush=True)
    return path
