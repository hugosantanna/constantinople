"""Compare native resident geometry and portrait charts to a Chronicle bake."""
import argparse
import gzip
import io
import json
from pathlib import Path
import re
import shutil

import numpy as np
from PIL import Image

from residents import PACKED, PERSON, array, skeleton, take

PROJECT = Path(__file__).resolve().parents[2]
ART = PROJECT / 'District' / 'Art'
SCENE = ART / 'Scene'
ROOT = PROJECT.parent / 'Work' / 'Chronicle'
OUT = ROOT / 'CrowdStudy'


def slug(value):
    if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,58}', value):
        raise argparse.ArgumentTypeError('Choose a short study name')
    return value


def binary(root, key):
    return gzip.decompress((root / (key + '.gz')).read_bytes())


def freeze(destination):
    """Keep matching resident payloads for before/after camera comparisons."""
    source = ROOT / 'District'
    manifest = json.loads(binary(source, 'district.json'))
    residents = manifest['residents']
    files = {'district.json'}
    for model in residents['models'].values():
        files.add(model['motion'])
        files.update(level['path'] for level in model['levels'])
    chart = residents.get('complexion')
    if chart:
        files.add(chart['path'])
        if chart.get('light'):
            files.add(chart['light']['path'])
    destination.mkdir()
    (destination / 'residents').mkdir()
    for name in sorted(files):
        if name != 'district.json' and not re.fullmatch('residents/[a-f0-9]{24}[.]bin', name):
            raise ValueError('Invalid resident path')
        shutil.copyfile(source / (name + '.gz'), destination / (name + '.gz'))


def isolated_bake(destination):
    """Only resident data changes. Reuse the active district and its materials."""
    from prepare import digest, encode, image_array
    from residents import bake_residents
    raw = (SCENE / 'world.json').read_bytes()
    world = json.loads(raw)
    manifest = json.loads(binary(ROOT / 'District', 'district.json'))
    assert manifest['source'] == digest(raw), 'Prepare the matching district cache first'
    index = {s['name']:i for i, s in enumerate(manifest['surfaces'])}

    def publish(name, data):
        target = destination / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(gzip.compress(data, compresslevel=4, mtime=0))

    current = manifest['residents']
    residents = bake_residents(world, SCENE, index, publish, image_array, manifest['atlas']['size'])
    assert current['paths'] == residents['paths'], 'Appearance pass changed simulation'
    charts = residents['complexion']
    assert charts['size'] == min(512, manifest['atlas']['size'])
    assert len(binary(destination, charts['path'])) == 12 * charts['size']**2
    compressed = charts['light']
    assert compressed['size'] == min(128, charts['size'])
    assert len(binary(destination, compressed['path'])) == 12 * compressed['size']**2
    for name, rig in residents['models'].items():
        for key in ['motion', 'tracks', 'gait', 'palette', 'joints']:
            assert current['models'][name][key] == rig[key], (name, key)
        assert rig.get('landmarks'), name
    manifest['residents'] = residents
    publish('district.json.gz', encode(manifest))


def report_geometry(folder, data, world):
    rigs = data['residents']['models']
    rows = []
    for record in world['people']:
        name = record['key']
        if name not in rigs:
            continue
        model = rigs[name]
        source = io.BytesIO((SCENE / f'{name}.person').read_bytes())
        keys, _, _ = skeleton(source, record)
        assert len(keys) == model['joints']
        assert [data['surfaces'][i]['name'] for i in model['palette']] == record['materials']
        for lod, level in enumerate(model['levels']):
            n, m = take(source, 'ii')
            assert (level['vertices'], level['triangles']) == (n, m)
            raw = array(source, PERSON, n)
            faces = array(source, '<i', m * 4).reshape(-1, 4)
            baked = binary(folder, level['path'])
            packed = np.frombuffer(baked, PACKED, n)
            order = np.frombuffer(baked, '<u2' if n <= 65535 else '<u4', 3 * m, n * 40).reshape(-1, 3)
            assert np.array_equal(order, faces[:, :3])
            assert np.all(packed['surface'][order] == faces[:, 3, None])
            assert np.array_equal(packed['p'], raw['p'][:, [0, 2, 1]])
            assert np.array_equal(packed['color'], raw['rgba'])
            assert np.array_equal(packed['uv'], raw['uv'].astype('<f2'))
            for key in ['j', 'w']:
                assert np.array_equal(packed[key], raw[key])
            assert np.all(packed['w'].sum(axis=1) == 255)
            if level.get('appearance'):
                extra = np.frombuffer(baked, 'u1', offset=n * 40 + 3 * m * order.itemsize)
                assert extra.size == n * level['appearance']
                if level['appearance'] == 5:
                    extra_uv = extra[:4*n].view('<f2').reshape(n, 2)
                    assert np.array_equal(extra_uv, raw['detail'].astype('<f2'))
            normal = packed['n'].astype('f') / 127
            diff = np.abs(normal - raw['n'][:, [0, 2, 1]]).max()
            assert diff <= .5 / 127 + 1.e-5, (name, lod, diff)
            # Native triangle order is clockwise. The Y/Z swap reflects it
            # into a right-handed mesh. A second winding flip inverts faces.
            a, b, c = packed['p'][order].transpose(1, 0, 2)
            area = np.cross(b-a, c-a)
            size = np.linalg.norm(area, axis=1)
            dots = np.sum(area * normal[order].mean(axis=1), axis=1)
            top = np.max(np.abs(packed['uv'].astype('f') - raw['uv']))
            rows.append(dict(name=name, lod=lod, vertices=n, triangles=m, normal_error=float(diff),
                             degenerate=int((size < 1.e-9).sum()), max_uv_error=float(top),
                             opposed_area_pct=round(float(size[dots < 0].sum()/size.sum() * 100), 4)))
        assert source.read() == b''
    return rows


def texture_orientation(folder, data, world):
    atlas = data['atlas']
    size = atlas['size']
    indices = {q for rig in data['residents']['models'].values() for q in rig['palette']}
    surfaces = [data['surfaces'][i] for i in sorted(indices)]
    rows = []
    checked = set()
    for entry in atlas['chunks']:
        subset = [s for s in surfaces if entry['first'] <= s['layer'] < entry['first'] + entry['count']]
        if not subset:
            continue
        with Image.open(folder / entry['color']) as photo:
            baked = np.asarray(photo.convert('RGB')).astype('f')
        for surface in subset:
            name = world['materials'][surface['name']].get('colorMap')
            if not name or name in checked:
                continue
            checked.add(name)
            with Image.open(ART / 'Textures' / (name + '.png')) as source:
                raw = np.asarray(source.convert('RGB')).astype('f')
            # Compare averaged source texels to the packed, lossy web atlas.
            # A vertical flip should never be a better match.
            h, w = raw.shape[:2]
            if h % size or w % size:
                continue
            mean = raw.reshape(size, h//size, size, w//size, 3).mean(axis=(1, 3))
            first = (surface['layer'] - entry['first']) * size
            dst = baked[first:first+size]
            same, flipped = [float(np.abs(dst-q).mean()) for q in [mean, mean[::-1]]]
            assert same <= flipped + .02, (name, same, flipped)
            rows.append(dict(name=name, mae=round(same, 3), flipped=round(flipped, 3)))
    return rows


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label', type=slug)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument('--isolated', type=slug, help='Study containing an isolated District bake')
    mode.add_argument('--bake', action='store_true', help='Prepare an isolated crowd in the study folder')
    mode.add_argument('--freeze', action='store_true', help='Keep current resident data in a new study')
    args = cli.parse_args()
    out = OUT / args.label
    out.mkdir(parents=True, exist_ok=True)
    folder = OUT / args.isolated / 'District' if args.isolated else ROOT / 'District'
    if args.bake:
        folder = out / 'District'
        isolated_bake(folder)
    if args.freeze:
        folder = out / 'District'
        freeze(folder)
    data = json.loads(binary(folder, 'district.json'))
    world = json.loads((SCENE / 'world.json').read_bytes())
    rows = report_geometry(folder, data, world)
    textures = texture_orientation(ROOT / 'District', data, world)
    result = {'residents':len(data['residents']['paths']), 'meshes':rows, 'textures':textures}
    (out/'geometry.json').write_text(json.dumps(result, indent=2), encoding='utf8')
    print('Residents', result['residents'], 'meshes', len(rows), 'textures', len(textures))
    for lod in sorted({r['lod'] for r in rows}):
        subset = [r for r in rows if r['lod'] == lod]
        print('LOD', lod, 'vertices', sum(r['vertices'] for r in subset),
              'max opposed area %', max(r['opposed_area_pct'] for r in subset),
              'normal error', max(r['normal_error'] for r in subset))
    print('Texture samples', textures[:4])


if __name__ == '__main__':
    main()
