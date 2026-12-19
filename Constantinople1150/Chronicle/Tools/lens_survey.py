"""Compare both focus filters against a physical aperture sweep of the same scene."""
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
from portraits import FRAME, MARKS
from views import browser_page, WORK


def scores(images, optics):
    limit = optics['limit']
    coc = (images['coc'][:, :, 0]/127.5-1)*limit
    clipped = images['coc'][:, :, 2] > 128
    edge = np.abs(np.diff(coc, axis=0, append=coc[-1:, :])) > .6
    edge |= np.abs(np.diff(coc, axis=1, append=coc[:, -1:])) > .6
    for _ in range(int(limit)):
        edge[1:] |= edge[:-1]
        edge[:-1] |= edge[1:]
        edge[:, 1:] |= edge[:, :-1]
        edge[:, :-1] |= edge[:, 1:]
    regions = {'all': np.ones_like(edge), 'edge': edge, 'front': coc < -.7,
               'far': coc > .7, 'focus': np.abs(coc) < .5, 'unclipped': ~clipped}
    metrics = {}
    for key in ('half', 'classic', 'layered'):
        delta = np.abs(images[key]-images['reference'])
        metrics[key] = {}
        for label, mask in regions.items():
            if not np.any(mask):
                continue
            d = delta[mask]
            metrics[key][label] = dict(
                mean=float(d.mean()), rms=float(np.sqrt(np.mean(d*d))),
                p95=float(np.percentile(d, 95)), above10=float((d.max(axis=-1) > 10).mean()))
    return metrics, float(clipped.mean())


def inspect(out, name, row):
    images = {}
    for kind, encoded in row.pop('frames').items():
        data = b64decode(encoded)
        (out/f'{name}-{kind}.png').write_bytes(data)
        images[kind] = np.asarray(Image.open(BytesIO(data)).convert('RGB'), dtype='f')
    if 'reference' in images:
        optics = row['optics']
        if optics['error'] > .0001:
            raise AssertionError('Pupil samples did not preserve the focus plane')
        metrics, clipped = scores(images, optics)
        row.update(metrics=metrics, clipped=clipped)
        print(name, 'RMS', {k: round(m['all']['rms'], 3) for k, m in metrics.items()},
              'clipped', round(clipped, 4), flush=True)
    for label, batches in row.get('timing', {}).items():
        a, b = [np.array(batches[k]) for k in ('classic', 'layered')]
        print(name, label, 'ms', round(float(np.median(a)), 3), round(float(np.median(b)), 3),
              'paired delta', round(float(np.median(b-a)), 3), flush=True)
    if 'motion' in row:
        print(name, 'motion', row['motion'], flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label', type=slug)
    p.add_argument('names', nargs='*')
    p.add_argument('--count', type=int, default=64, help='Aperture samples, 0 skips the reference')
    p.add_argument('--profile', choices=['high', 'study'], default='high')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='day')
    p.add_argument('--range', type=float, default=0, help='0 keeps the dialogue camera')
    p.add_argument('--aperture', type=float)
    p.add_argument('--focus', type=float)
    p.add_argument('--width', type=int, default=1280)
    p.add_argument('--height', type=int, default=720)
    p.add_argument('--bench', type=int, default=0, help='Frames per timing batch')
    p.add_argument('--motion', action='store_true', help='Pan the same scene by half a pixel per frame')
    args = p.parse_args()
    if args.count and not (8 <= args.count <= 512 and args.count % 4 == 0):
        p.error('Choose a multiple of four from 8 to 512')
    if not 0 <= args.bench <= 64 or min(args.width, args.height) < 64:
        p.error('Choose a batch of 0 to 64 frames and a viewport of at least 64 pixels per side')
    if args.aperture is not None and not 0 < args.aperture <= 8:
        p.error('Choose an aperture above zero and at most 8')
    if args.focus is not None and not .15 <= args.focus <= 100:
        p.error('Choose a focus distance between .15 and 100 metres')
    names = args.names or ['board', *MARKS]
    if any(n not in MARKS and n != 'board' for n in names):
        p.error('Choose names from board, '+', '.join(MARKS))
    out = WORK/'Chronicle'/'Lens'/args.label
    out.mkdir(parents=True, exist_ok=True)
    sources = [Path(__file__).with_name('lens_probe.mjs'), Path('Engine/finish.mjs'),
               Path('Engine/lens.mjs'), WORK/'Characters'/'manifest.json',
               WORK/'Chronicle'/'District'/'district.json.gz']
    errors = []
    report = dict(settings=vars(args), scenes={}, errors=errors,
                  source={src.name: sha256(src.read_bytes()).hexdigest() for src in sources})
    with browser_page(args.width, args.height, errors=errors) as page:
        query = urlencode(dict(profile=args.profile, hour=args.hour, lens='classic'))
        page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name in names:
            if name != 'board':
                page.evaluate(FRAME, [name, *MARKS[name], .76, args.range])
            options = dict(name=name, count=args.count, bench=args.bench, motion=args.motion,
                           focus=args.focus, aperture=args.aperture)
            row = page.evaluate("async p => (await import('/Tools/lens_probe.mjs')).render(p)", options)
            inspect(out, name, row)
            report['scenes'][name] = row
            (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf8')
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    main()
