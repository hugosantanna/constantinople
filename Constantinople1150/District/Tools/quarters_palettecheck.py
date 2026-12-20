"""Read-only audit of house surfaces and the pre-join construction geometry.

Run on a completed district or a saved baseline. With --record, write a small
local comparison file. With --compare, assert the same geometry, doors, plots,
occupied house finishes and shared material definitions after re-building.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re

import numpy as np
from PIL import Image

from joins import record
from quarters_palette import WASHES, CLAYS
from stonework import ROOT, srgb


def stamp(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()


def geometry(root, name, info):
    attrs = {key: value for key, value in info.items() if key != 'hash'}
    prefix = json.dumps(attrs, sort_keys=True).encode()
    for folder in ('Art/Scene', 'Checks/Joins/Raw'):
        file = root / folder / (name+'.regia')
        if not file.exists():
            continue
        data = file.read_bytes()
        if hashlib.sha256(prefix+data).hexdigest() == info['hash']:
            vertices, faces = record(data)
            # UVs and slot indices can legitimately change with the texture.
            digest = hashlib.sha256(vertices['pos'].tobytes())
            digest.update(vertices['normal'].tobytes())
            digest.update(faces[:, :3].tobytes())
            return digest.hexdigest()
    raise ValueError('Matching construction mesh not found for '+name)


def audit(root):
    stage = json.loads((root/'Checks/Stages/Blocks.json').read_text('utf8'))
    rows = stage['parcels']
    up = Counter(r['materials'][1] for r in rows if len(r['heights']) > 1)
    ground = Counter(r['materials'][0] for r in rows)
    print('Plots', len(rows), 'upper', sum(up.values()))
    print('Ground', dict(ground))
    print('Upper', dict(up))
    print('Covers', dict(Counter(r.get('cover', 'unrecorded') for r in rows)))
    materials = stage['surfaces']
    base = ('PanCovers', 'BurntTiles', 'StrawTiles', 'Tiles', 'TileShade',
            'Lime', 'Flaking', 'Milk', 'Ivory', 'Ash', 'HoneyLime', 'RedLime',
            'OldBrick', 'PaleBrick', 'Rubble', 'Battered', 'Wood', 'Cedar')
    palette = list(WASHES)+[c+k for k in ('Pans', 'Tiles') for c in CLAYS]
    sample = {}
    for name in list(base)+palette:
        if name not in materials:
            continue
        desc = materials[name]
        path = root/'Art/Textures'/(desc['colorMap']+'.png')
        if path not in sample:
            with Image.open(path) as im:
                rgb = np.asarray(im.convert('RGB'))[::12, ::12]
            sample[path] = srgb(np.median(rgb, axis=(0, 1)))
        linear = sample[path]*desc['color']
        rgb = np.where(linear > .0031308, 1.055*linear**(1/2.4)-.055, 12.92*linear)
        print(name, np.rint(255*rgb).astype(int).tolist())
    # Check the underlying homes independent of changes to the scenery.
    plots = {r['name']: stamp({k: v for k, v in r.items()
                              if k != 'cover' and (k != 'materials' or r.get('household'))})
             for r in rows}
    buildings = {k: geometry(root, k, info) for k, info in stage['meshes'].items()
                 if re.fullmatch(r'Domus_\d+(_Wall)?|House_\d+(_Trim|_Body)?|Prospect\d+', k)}
    original = {k: stamp(materials[k]) for k in base}
    print('Measured', len(buildings), 'meshes and', len(original), 'shared materials')
    return dict(meshes=buildings, plots=plots, shared=original)


def rendered(image, fields):
    with Image.open(image) as im:
        if im.size != (1680, 947):
            raise ValueError('Use the original 1680 x 947 flight frames')
        rgb = np.asarray(im.convert('RGB'))
    for title, x, y, right, bottom in fields:
        print(title, np.median(rgb[y:bottom, x:right], axis=(0, 1)).tolist())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--district', type=Path, default=ROOT)
    parser.add_argument('--flights', nargs=2, type=Path, metavar=('GATE', 'COURT'))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--record', type=Path)
    mode.add_argument('--compare', type=Path)
    opt = parser.parse_args()
    result = audit(opt.district)
    if opt.record:
        opt.record.write_text(json.dumps(result, indent=1), encoding='utf8')
    if opt.compare:
        previous = json.loads(opt.compare.read_text('utf8'))
        for group, hashes in result.items():
            changed = [k for k in sorted(set(hashes) | set(previous[group]))
                       if previous[group].get(k) != hashes.get(k)]
            if changed:
                raise ValueError(group+' changes '+str(changed))
        print('Construction geometry, plots and shared recipes unchanged')
    if opt.flights:
        rendered(opt.flights[0], [('Roof', 394, 289, 435, 302),
                                  ('Wall', 429, 325, 449, 334),
                                  ('Empty ground', 1242, 461, 1326, 512)])
        rendered(opt.flights[1], [('Arcade roof', 357, 320, 398, 339),
                                  ('Arcade wall', 331, 354, 342, 369)])
