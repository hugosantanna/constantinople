"""Compare the district's lamp vessels and oil glow at fixed positions."""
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
from views import WORK, browser_page
from serve import MOUNTS


def compare(out, prefix, shot):
    rgb = []
    for key in ('capture', 'bare'):
        data = b64decode(shot.pop(key))
        (out/(prefix+'-'+key+'.png')).write_bytes(data)
        rgb.append(np.asarray(Image.open(BytesIO(data)).convert('RGB'), dtype='f'))
    delta = np.abs(rgb[0]-rgb[1]).max(axis=2)
    shot['changedColour'] = int((delta > 1).sum())
    final = shot.pop('final')
    if final:
        data = b64decode(final)
        (out/(prefix+'-repeat.png')).write_bytes(data)
        err = abs(np.asarray(Image.open(BytesIO(data)).convert('RGB'), dtype='f')-rgb[0])
        shot['repeatError'] = dict(count=int((err.max(axis=2) > 0).sum()),
                                   peak=float(err.max()), mean=float(err.mean()))
        print(prefix, 'repeat delta', shot['repeatError'], flush=True)
    sweep = shot['sweep']
    print(prefix, 'glass pixels', shot['changedColour'], 'depth changes', shot.get('changedDepth'),
          'repeat', shot['repeat'], 'motion', round(sweep['mean'], 3) if sweep else '-',
          'p95', sweep['p95'] if sweep else '-', flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label', type=slug)
    p.add_argument('shots', nargs='*')
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    p.add_argument('--weather', choices=['clear', 'rain', 'downpour', 'after'], default='clear')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    p.add_argument('--motion', action='store_true')
    p.add_argument('--contact', action='store_true')
    args = p.parse_args()
    names = ['gallery', 'cone', 'silver', 'nave', 'cross', 'disc']
    options = names+['wick', 'porch', 'cup']
    if any(name not in options for name in args.shots):
        p.error('Choose shots from '+', '.join(options))
    out = WORK/'Chronicle'/'LampGlass'/args.label
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    paths = [Path(__file__).with_suffix('.mjs'), Path(__file__).with_name('lamp_coating.py'),
             Path('Engine/lamp-glass.mjs'), Path('Engine/assets.mjs'),
             Path('Engine/surfaces.mjs'), Path('Engine/district.mjs'),
             MOUNTS['assets/district/']/'district.json.gz']
    report = dict(settings=vars(args), scenes={}, errors=errors,
                  source={f.name: sha256(f.read_bytes()).hexdigest() for f in paths})
    with browser_page(390, 844, errors=errors) as page:
        for mode in ('classic', 'glass'):
            query = urlencode(dict(profile=args.profile, shot='well', node='message',
                                   lamp=mode, hour=args.hour,
                                   penumbra='contact' if args.contact else 'standard'))
            page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            for name in args.shots or names:
                options = dict(name=name, weather=args.weather, motion=args.motion)
                shot = page.evaluate("async p => (await import('/Tools/lamp_glass.mjs')).check(p)", options)
                prefix = name+'-'+mode
                compare(out, prefix, shot)
                active = mode == 'glass'
                if any(transparent != active or cast for _, _, transparent, cast in shot['panes']):
                    errors.append('Unexpected glass draw state '+prefix)
                if active and (shot.get('changedDepth', 0) or not shot['changedColour']):
                    errors.append('Check pane coverage or depth '+prefix)
                # Some MSAA blends round a colour channel up or down by
                # one level. Retain those frames and report exact deltas.
                diff = shot.get('repeatError', {})
                if diff.get('peak', 0) > 1 or diff.get('mean', 0) > .001:
                    errors.append('Unstable paused image '+prefix)
                report['scenes'][prefix] = shot
                (out/'report.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    if errors:
        raise RuntimeError(f'{len(errors)} lamp survey errors')


if __name__ == '__main__':
    main()
