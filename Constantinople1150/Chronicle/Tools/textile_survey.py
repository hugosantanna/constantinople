"""Inspect the market stock in place using the same eye positions on each take."""
import argparse
import gzip
import json
import math
import re
from urllib.parse import urlencode, urlsplit

from light_survey import luminance
from prepare import OUTPUT, encode, image_array
from textile_pack import EXTRA, bake_textiles
from views import WORK, browser_page


# Street metres. Each station gives the eye and the point of interest.
CAMERAS = {
    'Tall': (-86.295,-5.412,1.87, -86.238,-6.505,.542),
    'Short': (-86.713,-5.376,1.033, -86.366,-6.504,.542),
    'Slats': (-86.37,-5.267,.342, -86.241,-6.44,.442),
    'Above': (-86.24,-6.49,2.116, -86.24,-6.533,.542),
    'AboveCloth': (-48.49,6.463,2.154, -48.49,6.512,.549),
    'AboveSpindles': (-105.126,7.131,2.731, -105.126,7.179,1.11),
    'Hitch': (-86.18,-6.24,.929, -86.08,-6.566,.64),
    'Grazing': (-86.868,-6.766,1.029,-86.05,-6.542,.615),
    'Yarn': (-86.255,-5.987,.592,-86.36,-6.28,.559),
    'Dyer': (-86.36,-5.06,1.03, -86.24,-6.53,.52),
    'Indigo': (-86.72,-5.84,.67, -86.68,-6.51,.551),
    'Twist': (-86.13,-6.07,1.28, -86.08,-6.55,.57),
    'Store': (-85.67,-7.75,1.23, -86.24,-6.53,.54),
    'Bay': (-88.341,-3.589,.82, -86.307,-6.529,.19),
    'Cloth': (-48.53,5.09,1.13, -48.49,6.51,.541),
    'Flax': (-48.19,5.755,.72, -48.15,6.517,.536),
    'Tie': (-47.54,5.97,.841, -48.09,6.502,.574),
    'Packing': (-48.56,7.596,1.34, -48.49,6.51,.559),
    'Money': (-45.779,7.314,1.32, -48.412,6.597,.538),
    'Spindles': (-105.306,5.72,1.465, -105.137,7.183,1.084),
    'Surface': (-104.698,6.346,1.277, -104.839,7.067,1.125),
    'Table': (-106.257,7.849,1.732, -105.35,7.296,1.134),
}


def camera(row):
    x, y, z, tx, ty, tz = row
    theta = math.radians(-16.15)
    c, s = math.cos(theta), math.sin(theta)
    pitch = math.atan2(tz-z, math.hypot(tx-x, ty-y))
    yaw = math.atan2(ty-y, tx-x) + theta
    return [-128 + c*x - s*y, 116 + s*x + c*y, -.46, math.degrees(pitch), math.degrees(yaw)]


def preview(page):
    # A private route lets a cloth revision run against the existing bake.
    # Work from the original geometry even if this checkout already fits it.
    data = json.loads(gzip.decompress((OUTPUT / 'district.json.gz').read_bytes()))
    old = data.pop('textiles', None)
    if old:
        if old.get('version') != 1:
            raise ValueError('Prepare a matching district before this comparison.')
        for key in old['added']:
            del data['models'][key]
        data['models'].update(old['source'])
        atlas = data['atlas']
        atlas['count'] = old['layers']
        atlas['chunks'] = [c for c in atlas['chunks'] if c['first'] < old['layers']]
        del data['surfaces'][old['surfaces']:]

    files = {}
    def collect(key, payload):
        files['/assets/district/' + key.removesuffix('.gz')] = payload

    bake_textiles(data, OUTPUT, collect, image_array)
    collect('district.json', encode(data))

    def supply(route):
        path = urlsplit(route.request.url).path
        mime = 'application/json' if path.endswith('.json') else (
            'image/webp' if path.endswith('.webp') else 'application/octet-stream')
        route.fulfill(body=files[path], content_type=mime)

    for path in files:
        page.route('**'+path, supply)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series')
    parser.add_argument('names', nargs='*')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    parser.add_argument('--weather', choices=['clear', 'rain', 'overcast', 'downpour', 'after'], default='clear')
    parser.add_argument('--hour', default='day')
    parser.add_argument('--source', action='store_true', help='Use the original stands and crates.')
    parser.add_argument('--preview', action='store_true', help='Bake the material study in memory for this browser.')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--motion', action='store_true', help='Measure subpixel steps over the central crop.')
    parser.add_argument('--bench', action='store_true', help='Time the whole warmed scene.')
    args = parser.parse_intermixed_args()
    names = args.names or list(CAMERAS)
    hours = args.hour.split(',')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.series) or not 320 <= args.width <= 3840:
        parser.error('Use a local label and a width between 320 and 3840.')
    if not all(h in ['dawn', 'day', 'dusk', 'night'] for h in hours):
        parser.error('Use a comma-separated list of hours.')
    if not all(n in CAMERAS for n in names):
        parser.error('Choose one or more of ' + ', '.join(CAMERAS))

    out = WORK / 'Chronicle' / 'Textiles' / args.series / args.profile
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, round(args.width*9/16), errors=errors) as page:
        if args.preview:
            preview(page)
        query = urlencode(dict(inspect=1, view='MarketLight.Street', profile=args.profile,
                               weather=args.weather, hour=hours[0], textiles='source' if args.source else 'district'))
        page.goto('/Tools/views.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        setup = page.evaluate("""async ({routes, models}) => {
            const {renderer, data} = window.inspection
            const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info')
            data.routes.TextileStudy = routes
            window.lights = await import('/Tools/light_probe.mjs')
            window.detail = await import('/Tools/stone_probe.mjs')
            window.textileModels = ['MerchantStands', ...models]
            return { gpu:gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
              width:gl.drawingBufferWidth, height:gl.drawingBufferHeight, source:data.source,
              fitted:models.filter(k => data.models[k]) }
        }""", dict(routes={k: camera(v) for k, v in CAMERAS.items()}, models=EXTRA))
        print(setup, flush=True)
        if setup['fitted'] != ([] if args.source else list(EXTRA)):
            raise AssertionError('Check the prepared market stock or use --preview.')
        for hour in hours:
            shots = {}
            for name in names:
                status = page.evaluate('v=>window.view(...v)', [
                    'TextileStudy.'+name, hour, dict(height=CAMERAS[name][2])])
                if any(status.get(k) for k in ['missing', 'errors', 'loading']):
                    errors.append(name + ' missing stock')
                frame = page.evaluate("""async ({motion, bench}) => {
                    const {renderer, scene, camera, finish, district} = window.inspection
                    renderer.info.reset()
                    finish.render(scene, camera)
                    const {calls, triangles} = renderer.info.render
                    const models = district.levels.filter(l => window.textileModels.includes(l.name) && l.mesh?.visible)
                    const invalid = window.detail.invalidPixels()
                    if (invalid?.count) throw Error('Invalid HDR data '+JSON.stringify(invalid))
                    return { calls, triangles,
                      visible:models.map(l => [l.name, l.mesh.geometry.index.count/3, l.mesh.count]),
                      motion:motion ? await window.detail.stability('Cut') : null,
                      timing:bench ? await window.lights.benchmark() : null }
                }""", dict(motion=args.motion, bench=args.bench))
                png = page.screenshot(path=out/f'{name}-{hour}.png')
                shots[name] = dict(**frame, **luminance(png), camera=CAMERAS[name])
                print(hour, name, frame['calls'], frame['visible'],
                      frame['motion'] or frame['timing'] or shots[name]['linear'], flush=True)
            data = dict(setup=setup, shots=shots, hour=hour, profile=args.profile, weather=args.weather)
            (out/f'{hour}.json').write_text(json.dumps(data, indent=2), encoding='utf8')
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
