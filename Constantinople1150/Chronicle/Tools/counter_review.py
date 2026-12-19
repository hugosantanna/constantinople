"""Compare fixed tabletop and counter views with and without contact."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from PIL import Image

from filter_review import slug
from serve import MOUNTS
from views import WORK, browser_page


SHOTS = {
    'supper': ([-173.08, .378, 170.04], [.28, .52, .87], 46),
    'silver': ([-198.096, .604, 149.158], [-.65, .227, .192], 36),
    'goblet': ([-188.83, .402, 119.728], [.51, .233, -.087], 32),
    'grazing': ([-188.83, .413, 119.728], [.387, .017, -.14], 29),
    'loaf': ([-136.687, .529, 129.49], [-.071, .24, .51], 36),
    'ring': ([-136.929, .556, 129.575], [-.045, .364, .161], 44),
    'stack': ([-134.979, 1.043, 134.938], [-.741, .194, -.089], 33),
    'clay': ([-158.731, .589, 114.302], [-.257, .293, -.715], 46),
    'Bread.Counter': None,
    'Bread.Sale': None,
    'Headway.Mile': None,
}


def compare(out, name, shot, errors):
    images = {}
    for side, text in shot.pop('frames').items():
        raw = b64decode(text)
        images[side] = np.asarray(Image.open(BytesIO(raw)).convert('RGB'), dtype='f')
        if side != 'repeat':
            (out/(name+'-'+side+'.png')).write_bytes(raw)
    base = images['source']
    effect = np.max(base - images['table'], axis=2)
    repeat = np.abs(base - images['repeat'])
    shot['changed'] = int((effect > 2).sum())
    shot['repeat'] = dict(mean=float(repeat.mean()), peak=float(repeat.max()))
    active = shot['packed'] and name != 'Headway.Mile'
    if (shot['extra'] > 0) != active or (shot['changed'] > 0) != active:
        errors.append('Unexpected contact coverage at '+name)
    if repeat.mean() > .001 or repeat.max() > 1 or shot.get('changedDepth'):
        errors.append('Check paused image or depth at '+name)
    if shot['stats']['errors'] or shot['stats']['missing']:
        errors.append('Incomplete district at '+name)
    print(name, shot['extra'], 'draws,', shot['triangles'], 'triangles,', shot['changed'],
          'changed pixels, motion', shot['pan'], flush=True)
    if shot['timing']:
        print('Median ms', {k: round(float(np.median(v)), 3) for k, v in shot['timing'].items()}, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label', type=slug)
    p.add_argument('shots', nargs='*')
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    p.add_argument('--weather', choices=['clear', 'rain', 'downpour', 'after'], default='clear')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='day')
    p.add_argument('--crust', choices=['source', 'bend'], default='bend')
    p.add_argument('--motion', action='store_true')
    p.add_argument('--frames', type=int, default=0)
    args = p.parse_args()
    if any(name not in SHOTS for name in args.shots):
        p.error('Choose shots from '+', '.join(SHOTS))
    if not 0 <= args.frames <= 120:
        p.error('Choose 0 to 120 frames per timing batch')
    out = WORK/'Chronicle'/'Counter'/args.label
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    paths = [Path(__file__), Path(__file__).with_suffix('.mjs'), Path('Tools/counter_contact.py'),
             Path('Engine/counter-contact.mjs'), Path('Engine/bread-crust.mjs'), Path('Engine/district.mjs'),
             Path('Engine/lighting.mjs'), MOUNTS['assets/district/']/'district.json.gz']
    report = dict(settings=vars(args), scenes={}, errors=errors,
                  source={f.name: sha256(f.read_bytes()).hexdigest() for f in paths})
    query = urlencode(dict(view='Bread.Counter', inspect=1, weather=args.weather, hour=args.hour,
                           profile=args.profile, crust=args.crust))
    with browser_page(960, 540, errors=errors) as page:
        page.goto('/Tools/views.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name in args.shots or SHOTS:
            opts = dict(name=name, pose=SHOTS[name], motion=args.motion, frames=args.frames)
            shot = page.evaluate("async p => (await import('/Tools/counter_review.mjs')).review(p)", opts)
            compare(out, name, shot, errors)
            report['scenes'][name] = shot
            (out/'report.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    if errors:
        raise RuntimeError('; '.join(map(str, errors)))


if __name__ == '__main__':
    main()
