"""Prepare a local Chronicle workspace from a verified district bake.

No engine or internet access is needed after npm ci and the geometry build.
All generated files stay under Work. Run from any directory with Python 3.10.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import inspect
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image
from residents import bake_residents
from stone_pack import bake_stone
from lamp_coating import bake_coating
from counter_contact import bake_contacts
from rain_roofs import bake_roofs
from street_sound import bake_street_sound
from textile_pack import bake_textiles

HERE = Path(__file__).resolve().parent
CHRONICLE = HERE.parent
DISTRICT = CHRONICLE.parent / 'District'
SCENE = DISTRICT / 'Art' / 'Scene'
TEXTURES = DISTRICT / 'Art' / 'Textures'
WORK = CHRONICLE.parents[1] / 'Work'
OUTPUT = WORK / 'Chronicle' / 'District'
SITES = ['Bread', 'Weavers', 'Exchange', 'WellHouse', 'Headway', 'WalkFilm', 'Landmarks',
         'HousePortrait', 'Passage', 'Joined', 'CloakLight', 'PorticoVault', 'RelicStudy',
         'RenewalFlight', 'BreadTrade', 'Shoulder', 'MarketLight', 'Civic', 'Courts', 'Zeuxippos']
MISSING = -32768
cv2.setNumThreads(2)


def digest(data):
    return hashlib.sha256(data).hexdigest()[:24]


def recipe(*functions):
    # Editing a route or a CLI option should not invalidate a lighting bake.
    source = '\n'.join(inspect.getsource(fn) for fn in functions)
    return digest(source.encode())


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def publish(name, data):
    path = OUTPUT / name
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix('.' + str(os.getpid()) + '.part')
    part.write_bytes(gzip.compress(data, compresslevel=4, mtime=0) if name.endswith('.gz') else data)
    part.replace(path)


def read_json(path):
    return json.loads(path.read_bytes())


def image_array(name, dimension, channels='RGB'):
    if not name or not name.replace('_', '').replace('-', '').isalnum():
        raise ValueError(f'Unexpected texture name {name!r}')
    with Image.open(TEXTURES / (name + '.png')) as source:
        return np.asarray(source.convert(channels).resize((dimension,) * 2, Image.Resampling.LANCZOS))


def surface_layer(row):
    # Each mesh carries a single material index per corner. For a mosaic the
    # packer selects the second UV set, where the original picture is fitted.
    return (row.get('mosaic', row.get('colorMap')), row.get('normalMap') if not row.get('mosaic') else None,
            row.get('armMap') if not row.get('mosaic') else None)


def bake_surfaces(world, size, force):
    names = sorted(world['materials'])
    layers = {}
    surfaces = []
    for name in names:
        row = world['materials'][name]
        maps = surface_layer(row)
        layers.setdefault(maps, len(layers))
        flags = int(bool(row.get('cutout'))) + 2 * int(bool(row.get('foliage'))) + 4 * int(bool(row.get('thin')))
        surfaces.append(dict(name=name, layer=layers[maps], rgb=row['color'], rough=row['rough'],
                             metal=row['metal'], flags=flags, glow=row.get('glow', [0, 0, 0]),
                             alpha=row.get('opacity', 1.0)))
    if len(layers) > 256:
        raise ValueError('The material library exceeds the guaranteed WebGL 2 array texture depth')
    layers = list(layers)
    files = sorted({name for group in layers for name in group if name})
    stamp = digest(encode([size, recipe(bake_surfaces, image_array, surface_layer), layers,
                           [(k, (TEXTURES / (k + '.png')).stat().st_mtime_ns) for k in files]]))
    cache = OUTPUT / 'surfaces.json'
    if not force and cache.is_file():
        prior = read_json(cache)
        if stamp == prior['stamp'] and all((OUTPUT / entry['color']).is_file() and
                                           (OUTPUT / (entry['pbr']+'.gz')).is_file()
                                           for entry in prior['chunks']):
            print('Reusing', len(layers), 'surface layers.')
            return names, surfaces, prior

    # WebP is limited to 16383 pixels per side. Short strips keep peak
    # memory low and preserve cutout alpha on leaves and grilles.
    chunks = []
    normal_size = size // 2
    strip_size = min(16, 8192 // size)
    for start in range(0, len(layers), strip_size):
        group = layers[start:start+strip_size]
        colors = np.full((len(group), size, size, 4), 255, dtype='u1')
        pbr = np.empty((len(group), normal_size, normal_size, 4), dtype='u1')
        pbr[:] = [128, 128, 255, 255]
        for i, (diffuse, normal, arm) in enumerate(group):
            if diffuse:
                colors[i] = image_array(diffuse, size, 'RGBA')
            if normal:
                pbr[i, :, :, :2] = image_array(normal, normal_size)[:, :, :2]
            if arm:
                channels = image_array(arm, normal_size)
                pbr[i, :, :, 2:] = channels[:, :, 1:]
                ao = cv2.resize(channels[:, :, 0], (size, size), interpolation=cv2.INTER_LINEAR)
                colors[i, :, :, :3] = np.rint(colors[i, :, :, :3] * (.52 + .48 * ao[:, :, None] / 255)).astype('u1')
        output = io.BytesIO()
        strip = Image.fromarray(colors.reshape(len(group)*size, size, 4))
        strip.save(output, format='WEBP', quality=94, method=4, exact=True)
        cbytes = output.getvalue()
        pbytes = pbr.tobytes()
        key = 'materials/' + digest(cbytes)
        channels = 'materials/' + digest(pbytes)
        publish(key + '.webp', cbytes)
        publish(channels + '.bin.gz', pbytes)
        chunks.append(dict(first=start, count=len(group), color=key+'.webp', pbr=channels+'.bin'))
        print('Surface layers', start + len(group), '/', len(layers), flush=True)
    atlas = dict(stamp=stamp, size=size, normalSize=normal_size, count=len(layers), chunks=chunks)
    publish('surfaces.json', encode(atlas))
    return names, surfaces, atlas


def bake_walk():
    with np.load(DISTRICT / 'Checks' / 'MapAll.npz') as survey:
        height = survey['z']
        free = survey['reach'] & np.isfinite(height) & (np.abs(height) < 32)
        field = np.full(height.shape, MISSING, '<i2')
        field[free] = np.rint(height[free] * 1000).astype('<i2')
        config = dict(width=field.shape[1], height=field.shape[0],
                      x=float(survey['x']), y=float(survey['y']), step=float(survey['unit']))
    if not free.any():
        raise ValueError('No accessible surface found')
    raw = field.tobytes()
    key = 'walk-' + digest(raw) + '.bin'
    publish(key + '.gz', raw)
    print('Connected ground', round(free.sum() * config['step']**2), 'square metres')
    return {**config, 'path': key, 'blocked': MISSING}


def bake_sky(world, nav, force):
    """Low-frequency skylight visibility at four elevations, in local metres."""
    sys.path.insert(0, str(DISTRICT / 'Tools'))
    from sight import Probe
    signature = digest(encode([nav, recipe(bake_sky, Probe),
                               [(name, desc['hash']) for name, desc in world['meshes'].items()],
                               world['actors'], world['materials']]))
    key = 'sky-' + signature + '.bin'
    pitch = .5
    width = math.ceil(nav['width'] * nav['step'] / pitch)
    height = math.ceil(nav['height'] * nav['step'] / pitch)
    config = dict(width=width, height=height, pitch=pitch, x=nav['x'], y=nav['y'], path=key)
    if not force and (OUTPUT / (key+'.gz')).is_file():
        return config

    def structure(name, description):
        extent = np.ptp(description['bbox'], axis=0)
        return (max(extent) > 2.45 and description.get('cast', True)
                and not any(world['materials'][m].get('foliage') or world['materials'][m].get('thin')
                            for m in description['materials']))

    probe = Probe(visual=True, filter=structure, manifest=world, bounds=([-328, -99, -.6], [125, 218, 51]))
    heights = [.35, 2.4, 5.8, 12.]
    result = np.empty((height, width, len(heights)), 'u1')
    # Cosine-weighted golden-angle quadrature. Objects much further away
    # affect the horizon, while nearby returns dim reflected light in alleys.
    for ch, z in enumerate(heights):
        for top in range(0, height, 64):
            j, i = np.mgrid[top:min(top+64, height), 0:width].astype('f')
            origins = np.stack([nav['x'] + (i + .5) * pitch, nav['y'] + (j + .5) * pitch, 0*i + z], axis=2)
            visible = np.zeros_like(i)
            samples = 18
            for sample in range(samples):
                r = math.sqrt((sample + .5) / samples)
                angle = 2.39996323 * sample
                ray = [r * math.cos(angle), r * math.sin(angle), math.sqrt(1 - r*r)]
                dist, _ = probe.cast(origins, ray)
                visible += .8 * np.clip(dist / 26, 0, 1) + .2 * np.clip(dist / 2.4, 0, 1)
            result[top:top+len(j), :, ch] = np.rint(visible * 255 / samples).astype('u1')
        result[:, :, ch] = cv2.GaussianBlur(result[:, :, ch], (5, 5), .81)
        print('Skylight at', z, 'm', flush=True)
    publish(key+'.gz', result.tobytes())
    return config


def collect_routes():
    routes = {}
    for route in SITES:
        file = DISTRICT / 'Saved' / 'DistrictReview' / (route + '.json')
        if not file.is_file():
            continue
        routes[route] = {p[0]: [round(x, 5) for x in p[1:6]] for p in read_json(file)['stops']}
    for person, site in read_json(CHRONICLE / 'Story' / 'story.json')['speakers'].items():
        if site.get('route') and site['stop'] not in routes.get(site['route'], {}):
            raise ValueError('Missing district stop for ' + person)
    return routes


def prepare(force=False, size=512, skip_models=False):
    world_path = SCENE / 'world.json'
    if not world_path.is_file() or not (DISTRICT / 'Checks' / 'MapAll.npz').is_file():
        sys.exit('Build the base district first with Develop.cmd Geometry.')
    data = world_path.read_bytes()
    world = json.loads(data)
    OUTPUT.mkdir(parents=True, exist_ok=True)
    nav = bake_walk()
    names, surfaces, atlas = bake_surfaces(world, size, force)
    sky = bake_sky(world, nav, force)
    routes = collect_routes()
    if not skip_models:
        subprocess.run(['node', str(HERE / 'pack.mjs')] + (['--force'] if force else []), check=True)
    packed = read_json(OUTPUT / 'geometry.json')
    if packed['input'] != digest(data):
        raise RuntimeError('District files changed during the build. Run the preparation again.')
    index = {k: i for i, k in enumerate(names)}
    models = {}
    for key, item in packed['models'].items():
        record = world['meshes'][key]
        models[key] = dict(bounds=record['bbox'], levels=item['levels'],
                           materials=[index[n] for n in record['materials']],
                           casts=record.get('cast', True), instances=[])
    for key, x, y, z, heading, sx, sy, sz, limit, _, kind in world['actors']:
        if key not in models:
            continue
        models[key]['instances'].append([round(a, 5) for a in [x, y, z, heading, sx, sy, sz, limit]] + [kind])
    payload = dict(version=1, source=packed['input'], models=models, surfaces=surfaces, atlas=atlas,
                   stone=bake_stone(TEXTURES, publish),
                   coating=bake_coating(OUTPUT, publish),
                   contacts=bake_contacts(world, models, DISTRICT, OUTPUT, packed['input'], publish, force),
                   rain=bake_roofs(world, nav, DISTRICT, OUTPUT, packed['input'], atlas,
                                   publish, image_array, force),
                   acoustics=bake_street_sound(world, DISTRICT, OUTPUT, packed['input'], sky, publish, force),
                   navigation=nav, sky=sky, routes=routes, sun=world['sun'], lights=world['lights'])
    if 'wares' in world:
        payload['wares'] = world['wares']
    if world.get('people'):
        payload['residents'] = bake_residents(world, SCENE, index, publish, image_array, size)
    bake_textiles(payload, OUTPUT, publish, image_array)
    publish('district.json.gz', encode(payload))
    print('District ready.', len(models), 'renderable models and', len(routes), 'inspection routes.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true', help='Regenerate cached resources')
    parser.add_argument('--size', type=int, choices=(256, 512, 1024), default=512)
    parser.add_argument('--skip-models', action='store_true', help='Reuse a matching pack.mjs result')
    parser.add_argument('--skip-cast', action='store_true', help='Keep existing character exports')
    args = parser.parse_args()
    if not args.skip_cast:
        subprocess.run([sys.executable, '-X', 'utf8', str(CHRONICLE / 'Characters' / 'build.py'),
                        '--courier'], check=True)
    prepare(args.force, args.size, args.skip_models)


if __name__ == '__main__':
    main()
