"""Photograph the Milion and check street finishes in a disposable profile."""
import argparse
import json
import re
from urllib.parse import urlencode, urlsplit

from light_survey import luminance
from views import WORK, browser_page
from stone_pack import bake_stone
from prepare import TEXTURES

# Derived from Zeuxippos.Milion, Headway.Mile and WalkFilm. The lower cameras
# isolate the joint between the footing and paving and the work at the curb.
STOPS = {
    'Turn': ('Zeuxippos.Milion', dict(height=2.01, yaw=78, pitch=-12)),
    'Pier': ('Headway.Mile', dict(height=1.26, yaw=39, pitch=-13)),
    'Cut': ('Headway.Mile', dict(height=.64, yaw=21, pitch=-38)),
    'West': ('Headway._Near', dict(pitch=-4)),
    'Arcade': ('WalkFilm.Light', {}),
    'Road': ('WalkFilm.Road', dict(pitch=-17)),
    'Curb': ('WalkFilm.Gutter', dict(height=.56, pitch=-24)),
    'Lintel': ('WalkFilm.Portico', dict(pitch=-11)),
    'Baker': ('Bread.Inside', dict(pitch=-13)),
    'Market': ('Exchange.Stalls', dict(pitch=-10)),
    'Nave': ('PorticoVault.Nave', {}),
}


def preview(page):
    # A private browser route lets artists test a change without rewriting
    # another contributor's prepared district or restarting the game service.
    files = {}
    def publish(key, content):
        files['/assets/district/' + key.removesuffix('.gz')] = content

    charts = bake_stone(TEXTURES, publish)
    def district(route):
        request = route.fetch()
        data = request.json()
        data['stone'] = charts
        route.fulfill(json=data)

    page.route('**/assets/district/district.json', district)
    def mask(route):
        content = files[urlsplit(route.request.url).path]
        route.fulfill(body=content, content_type='application/octet-stream')

    for url in files:
        page.route('**' + url, mask)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series')
    parser.add_argument('names', nargs='*')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    parser.add_argument('--hour', default='dawn')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--bench', action='store_true')
    parser.add_argument('--motion', action='store_true', help='Measure two one-pixel substep sweeps')
    parser.add_argument('--crowd', action='store_true', help='Also compile the live resident materials with every speaker')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--preview', action='store_true', help='Supply the masks through the test browser only')
    mode.add_argument('--source', action='store_true', help='Compare the original single slab and baked surface maps')
    args = parser.parse_intermixed_args()
    hours = args.hour.split(',')
    names = args.names or list(STOPS)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.series) or not 320 <= args.width <= 3840:
        parser.error('Use a local label and a width between 320 and 3840.')
    if not all(h in ['dawn', 'day', 'dusk', 'night'] for h in hours):
        parser.error('Use a comma-separated list of hours.')
    if not all(n in STOPS for n in names):
        parser.error('Use one or more of ' + ', '.join(STOPS))
    out = WORK / 'Chronicle' / 'Stone' / args.series / args.profile
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, round(args.width * 9 / 16), errors=errors) as page:
        if args.preview:
            preview(page)
        page.set_default_timeout(35000)
        query = urlencode(dict(inspect=1, view=STOPS[names[0]][0], hour=hours[0], profile=args.profile,
                               stone='source' if args.source else 'district'))
        page.goto('/Tools/views.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        setup = page.evaluate("""async () => {
            const {renderer, finish, data} = window.inspection
            const gl = renderer.getContext()
            const ext = gl.getExtension('WEBGL_debug_renderer_info')
            window.probe = await import('/Tools/light_probe.mjs')
            window.detail = await import('/Tools/stone_probe.mjs')
            return {gpu: gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
                width: gl.drawingBufferWidth, height: gl.drawingBufferHeight, finish: finish.enabled,
                source: data.source, stone: Boolean(window.inspection.district.textures.stone)}
        }""")
        print(setup, flush=True)
        if setup['stone'] == args.source:
            raise AssertionError('Check the prepared stone masks or use --preview.')
        for hour in hours:
            shots = {}
            for name in names:
                stop, overrides = STOPS[name]
                status = page.evaluate('args => window.view(...args)', [stop, hour, overrides])
                if any(status.get(k) for k in ['errors', 'missing', 'loading']):
                    errors.append(f'{name} missing models')
                png = page.screenshot(path=out / f'{name}-{hour}.png')
                row = shots[name] = dict(stop=stop, overrides=overrides, **status,
                                         **luminance(png), **page.evaluate('window.probe.measure()'))
                invalid = page.evaluate('window.detail.invalidPixels()')
                if invalid and invalid['count']:
                    print(name, 'invalid HDR samples', invalid, flush=True)
                    errors.append(f'{name} produced invalid samples')
                if args.motion:
                    row['motion'] = page.evaluate('name => window.detail.stability(name)', name)
                    print(name, row['motion'], flush=True)
                if args.bench:
                    row['draw'] = page.evaluate('window.probe.benchmark()')
                print(name, hour, row['linear'], row.get('draw', ''), flush=True)
            result = dict(info=setup, profile=args.profile, hour=hour, shots=shots)
            (out / f'{hour}.json').write_text(json.dumps(result, indent=2), encoding='utf8')
        if args.crowd:
            from portraits import FRAME, MARKS
            page.goto('/Tools/blocking.html?' + query, wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            for name in MARKS:
                info = page.evaluate(FRAME, [name, *MARKS[name], 1.18, 0])
                print(name, info['pose'], info['draws'], flush=True)
                page.screenshot(path=out / f'{name}.png')
    if errors:
        raise AssertionError(errors)


if __name__ == '__main__':
    main()
