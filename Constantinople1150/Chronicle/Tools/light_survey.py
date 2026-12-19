"""Measure named lighting views without changing gameplay, saves or the bake.

Example from Chronicle:
    python -X utf8 Tools/light_survey.py morning --hour dawn --motion
    python -X utf8 Tools/light_survey.py hearth --hour night Bread.Door Bread.Inside Bread.Fire
    python -X utf8 Tools/light_survey.py neutral --direct --hour dawn WalkFilm.Light WalkFilm.Road
    python -X utf8 Tools/light_survey.py strait --atmosphere coastal --hour dusk Zeuxippos.Church
"""
import argparse
import base64
from io import BytesIO
import json
import re
from urllib.parse import urlencode

import numpy as np
from PIL import Image

from views import browser_page, WORK


def luminance(png):
    with Image.open(BytesIO(png)) as image:
        rgb = np.asarray(image.convert('RGB'), dtype=np.float32) / 255.
    linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
    y = linear @ np.asarray([.2126, .7152, .0722], dtype=np.float32)
    return {
        'linear': np.quantile(y, [.01, .1, .5, .9, .99]).round(4).tolist(),
        'clippedPct': round(100 * float(np.mean(np.min(rgb, axis=-1) >= .99)), 5),
        'crushedPct': round(100 * float(np.mean(np.max(rgb, axis=-1) < .04)), 5),
    }


def save_run(out, label, run):
    for frame in run.pop('frames'):
        data = frame['png'].removeprefix('data:image/png;base64,')
        image = base64.b64decode(data, validate=True)
        name = f'{label}-{frame["index"]:03d}.png'
        (out / name).write_bytes(image)
        run.setdefault('captures', []).append(dict(file=name, **luminance(image)))
    print(label, run['summary'], flush=True)
    return run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series', help='A new label under Work/Chronicle/Light')
    parser.add_argument('stops', nargs='*')
    parser.add_argument('--profile', choices=('light', 'high', 'study'), default='high')
    parser.add_argument('--hour', default='dawn', help='Time of day or comma-separated times')
    parser.add_argument('--atmosphere', choices=('district', 'coastal'), default='district')
    parser.add_argument('--size', type=int, default=1152, help='Horizontal resolution, 16:9')
    parser.add_argument('--sun', type=float, nargs=2, metavar=('AZIMUTH', 'ELEVATION'))
    parser.add_argument('--tune', type=json.loads, default={}, help='JSON object of Lighting.tune values')
    parser.add_argument('--direct', action='store_true', help='Inspect material lighting without the finish pass')
    parser.add_argument('--motion', action='store_true', help='Walk through the bakery and log brightness continuity')
    parser.add_argument('--transition', choices=('dawn', 'day', 'dusk', 'night'),
                        help='Fade to the requested hour at the first camera')
    parser.add_argument('--frames', action='store_true', help='Also capture the walk and hour changes')
    parser.add_argument('--bench', action='store_true', help='Measure a short draw sequence')
    args = parser.parse_intermixed_args()
    names = args.stops or ['WalkFilm.Light', 'WalkFilm.Road', 'Bread.Door', 'Bread.Inside', 'Weavers.Yard', 'Exchange.Stalls']
    hours = args.hour.split(',')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.series) or not all(
            re.fullmatch(r'[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+', entry) for entry in names):
        parser.error('Use a local label and simple route.stop names.')
    if any(hour not in ('dawn', 'day', 'dusk', 'night') for hour in hours):
        parser.error('Use dawn, day, dusk or night.')
    if not isinstance(args.tune, dict) or args.size < 320 or args.size > 3840:
        parser.error('Use a tuning object and a width between 320 and 3840.')
    out = WORK / 'Chronicle' / 'Light' / args.series / args.profile
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.size, int(args.size * .5625), errors=errors) as page:
        query = urlencode(dict(profile=args.profile, hour=hours[0], view=names[0], inspect=1, atmosphere=args.atmosphere))
        page.goto('/Tools/views.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        params = dict(lighting=args.tune, sun=args.sun)
        info = page.evaluate("""async direct => {
          const {renderer, finish, lighting} = window.inspection
          const gl = renderer.getContext()
          const ext = gl.getExtension('WEBGL_debug_renderer_info')
          window.lightTest = await import('/Tools/light_probe.mjs')
          if (direct) finish.enabled = false
          return {gpu: gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER), atmosphere: lighting.atmosphere,
            width: gl.drawingBufferWidth, height: gl.drawingBufferHeight, finish: finish.enabled}
        }""", args.direct)
        print(info, flush=True)
        if info['atmosphere'] != args.atmosphere:
            raise AssertionError('The selected atmosphere did not load')
        for hour in hours:
            results = dict(info=info, settings=params, hour=hour, shots=[])
            for name in names:
                status = page.evaluate('([k, h, p]) => window.view(k,h,p)', [name, hour, params])
                png = page.screenshot(path=out / f'{name}-{hour}.png')
                shot = dict(name=name, **luminance(png), **status, **page.evaluate('window.lightTest.measure()'))
                if args.bench:
                    shot['draw'] = page.evaluate('window.lightTest.benchmark()')
                results['shots'].append(shot)
                print(name, hour, shot['linear'], 'exposure', round(shot['exposure'], 2), 'black/white %',
                      shot['crushedPct'], shot['clippedPct'], shot.get('draw', ''), flush=True)
                if any(status.get(k) for k in ['errors', 'missing', 'loading']):
                    errors.append(f'{name} some models failed to load')
            if args.motion:
                motion = page.evaluate('capture => window.lightTest.motion(capture)', args.frames)
                results['motion'] = save_run(out, 'WalkFilm-' + hour, motion)
            if args.transition and args.transition != hour:
                change = page.evaluate('args => window.lightTest.transition(...args)',
                                       [names[0], hour, args.transition, args.frames])
                results['transition'] = save_run(out, names[0] + '-' + hour + '-' + args.transition, change)
                if not change['summary']['complete']:
                    errors.append('The transition did not finish')
            (out / f'{hour}.json').write_text(json.dumps(results, indent=2), encoding='utf8')
        if errors:
            raise AssertionError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    main()
