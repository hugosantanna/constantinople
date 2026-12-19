"""Compare nearby dawn bearings and elevations using the same cameras and masks.

The counts are a framing aid. Inspect the faces, glare and shadows before
choosing an angle. See Docs/ChronicleLight.md for conventions.
"""
import argparse
import csv
from io import BytesIO
import re

import numpy as np
from PIL import Image

from views import browser_page, WORK

# Fractions of the viewport. These crops sample the pavement, the counter and
# the lit side of the courtyard at the fixed 16:9 route cameras.
CROPS = {
    'WalkFilm.Light': (.25, .65, .75, .95),
    'WalkFilm.Road': (.10, .62, .57, .95),
    'Bread.Inside': (.15, .65, .66, .97),
    'Weavers.Yard': (.28, .18, .70, .69)
}


def fields(spec):
    values = [float(value) for value in spec.split(',')]
    if any(not np.isfinite(value) or not -180 <= value <= 180 for value in values):
        raise ValueError('Angles must be finite degrees within one half turn')
    return values


def fraction(png, rect):
    with Image.open(BytesIO(png)) as raw:
        bounds = tuple(round(x * (raw.width if i % 2 == 0 else raw.height)) for i, x in enumerate(rect))
        rgb = np.asarray(raw.crop(bounds), dtype=np.float32) / 255.
    y = (rgb ** 2.2) @ np.array([.2126, .7152, .0722], dtype=np.float32)
    return round(float(np.mean(y > .24)) * 100, 1)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('series')
    p.add_argument('--azimuth', type=fields, default='-35,-30,-25,-20,-15,-10,-5,0,5,10')
    p.add_argument('--altitude', type=fields, default='18,23,28')
    p.add_argument('--keep', action='store_true', help='Store all comparison frames under Work')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    args = p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9_-]+', args.series):
        p.error('Use a local label')
    if len(args.azimuth) * len(args.altitude) > 100 or any(x <= 0 or x >= 89 for x in args.altitude):
        p.error('Use 100 cases or fewer and keep altitude between the horizon and 89°')
    out = WORK / 'Chronicle' / 'Light' / args.series
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    tests = {(a, h): {'azimuth': a, 'altitude': h} for a in args.azimuth for h in args.altitude}
    with browser_page(720, 405, errors=errors) as page:
        page.goto('/Tools/views.html?view=WalkFilm.Light&profile=high&hour=' + args.hour + '&inspect=1',
                  wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name, rect in CROPS.items():
            page.evaluate('([key, hour]) => window.view(key,hour)', [name, args.hour])
            for (azimuth, altitude), row in tests.items():
                page.evaluate("""async ([a,h]) => {
                  const {camera, scene, renderer, lighting, finish} = window.inspection
                  lighting.setSun(a,h)
                  lighting.update(camera,0)
                  renderer.info.reset()
                  finish.render(scene,camera)
                  await new Promise(resolve => requestAnimationFrame(resolve))
                }""", [azimuth, altitude])
                shot = page.screenshot()
                row[name] = fraction(shot, rect)
                if args.keep:
                    (out / f'{name}-{azimuth:g}-{altitude:g}.png').write_bytes(shot)
            print('Measured', name, flush=True)
    with (out / f'{args.hour}.csv').open('w', encoding='utf8', newline='') as file:
        writer = csv.DictWriter(file, ['azimuth', 'altitude', *CROPS])
        writer.writeheader()
        writer.writerows(tests.values())
    if errors:
        raise AssertionError(f'{len(errors)} rendering errors')


if __name__ == '__main__':
    main()
