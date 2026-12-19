"""Measure wet and drying paving using identical district cameras and lamps."""
import argparse
import io
import json
import re
from urllib.parse import urlencode

from PIL import Image, ImageChops

from views import WORK, browser_page
from light_survey import luminance
from stone_survey import STOPS as STONE

STOPS = {
    'Road': STONE['Road'], 'Curb': STONE['Curb'], 'West': STONE['West'],
    'Turn': STONE['Turn'], 'Market': STONE['Market'], 'Baker': STONE['Baker'], 'Nave': STONE['Nave'],
    'Gutter': ('WalkFilm.Gutter', dict(height=.72, pitch=-14, yaw=-13)),
    'Awning': ('MarketLight.Outside', dict(height=1.13, pitch=-8)),
    'Money': ('MarketLight.Money', dict(height=1.32, pitch=-16, yaw=-158)),
    'Colonnade': ('WellHouse.Colonnade', dict(height=.93, pitch=-12)),
    'Baths': ('Zeuxippos._Arch', dict(height=1.43, pitch=-15, yaw=183)),
    'Square': ('Headway.West', dict(height=1.48, pitch=-13, yaw=168)),
    'Span': ('WalkFilm.Road', dict(height=.62, yaw=20, pitch=-5)),
    'Side': ('WalkFilm.Gutter', dict(height=.63, yaw=122, pitch=-7)),
    'Bay': ('MarketLight.Street', dict(height=.82, yaw=-43, pitch=-10)),
    'Queue': ('WalkFilm.Light', dict(height=.60, yaw=31, pitch=-9)),
    'Gallery': ('MarketLight.Bays', dict(height=.80, yaw=-37, pitch=-9)),
}
STATES = {
    'original': None,
    'dry': dict(rain=0, wetness=0),
    'rain': 'rain',
    'downpour': 'downpour',
    'after': 'after',
    'drying': dict(rain=0, wetness=.35),
    'restored': dict(rain=0, wetness=0),
}
ROOT = WORK / 'Chronicle' / 'RainSurface'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('series')
    parser.add_argument('names', nargs='*')
    parser.add_argument('--profile', default='high', choices=['light', 'high', 'study'])
    parser.add_argument('--hour', default='dawn')
    parser.add_argument('--state', default='original,dry,rain,downpour,after,drying,restored')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--bench', action='store_true')
    parser.add_argument('--motion', action='store_true')
    parser.add_argument('--cycle', action='store_true', help='Sample a complete shower with frozen lighting.')
    parser.add_argument('--weather', default='clear', choices=['clear', 'overcast', 'rain', 'downpour', 'after'],
                        help='Hold the sky and airborne rain fixed while changing the paving.')
    parser.add_argument('--crowd', action='store_true', help='Recompile the resident variants with wet ground active.')
    args = parser.parse_intermixed_args()
    names = args.names or list(STOPS)
    hours = args.hour.split(',')
    states = args.state.split(',')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.series) or not 320 <= args.width <= 3840:
        parser.error('Use a local label and a width between 320 and 3840.')
    if not all(h in ['dawn', 'day', 'dusk', 'night'] for h in hours):
        parser.error('Use a comma-separated list of hours.')
    if not all(key in STATES for key in states):
        parser.error('Choose from ' + ', '.join(STATES))
    if not all(n in STOPS for n in names):
        parser.error('Use one or more of ' + ', '.join(STOPS))
    out = ROOT / args.series / args.profile
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    with browser_page(args.width, round(args.width * 9 / 16), errors=failures) as page:
        query = urlencode(dict(inspect=1, view=STOPS[names[0]][0], hour=hours[0], profile=args.profile,
                               weather=args.weather))
        page.goto('/Tools/views.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        info = page.evaluate("""async () => {
            window.rainStudy = await import('/Tools/rain_surface_probe.mjs')
            return window.rainStudy.device()
        }""")
        print(info, flush=True)
        for hour in hours:
            shots = {}
            cycles = {}
            for name in names:
                stop, correction = STOPS[name]
                status = page.evaluate('args => window.view(...args)', [stop, hour, correction])
                if any(status.get(k) for k in ['missing', 'errors', 'loading']):
                    failures.append(f'{name} missing models')
                if args.cycle:
                    cycle = cycles[name] = page.evaluate('() => window.rainStudy.cycle()')
                    print(hour, name, 'cycle', cycle['peak'], cycle['p99'], cycle['fromDry'], flush=True)
                results = shots[name] = {}
                baseline = None
                for label in states:
                    state = STATES[label]
                    if isinstance(state, str):
                        state = info['presets'][state]
                    options = dict(name=name, state=state, motion=args.motion, bench=args.bench)
                    row = page.evaluate('options => window.rainStudy.capture(options)', options)
                    png = page.screenshot(path=out / f'{name}-{hour}-{label}.png')
                    results[label] = dict(**row, **luminance(png), state=state, stop=stop,
                                          correction=correction)
                    if not args.bench and label in ['original', 'dry', 'restored']:
                        if baseline and baseline != png:
                            # A driver may contract an extra multiply-add in the larger
                            # shader. Allow one output code on at most 0.1% of channels.
                            a = Image.open(io.BytesIO(baseline)).convert('RGB')
                            b = Image.open(io.BytesIO(png)).convert('RGB')
                            delta = ImageChops.difference(a, b)
                            peak = max(value[1] for value in delta.getextrema())
                            mismatches = sum(v for i, v in enumerate(delta.histogram()) if i % 256)
                            results[label]['dryComparison'] = dict(peak=peak, channels=mismatches)
                            if peak > 1 or mismatches > .003 * a.width * a.height:
                                failures.append(f'{name} {hour} {label} changed dry output')
                        baseline = png
                    print(hour, name, label, row['calls'], len(row['samplers']),
                          row.get('timing', row.get('motion', results[label]['linear'])), flush=True)
            result = dict(info=info, profile=args.profile, hour=hour, weather=args.weather, shots=shots)
            if cycles:
                result['cycles'] = cycles
            (out / f'{hour}.json').write_text(json.dumps(result, indent=2), encoding='utf8')
        if args.crowd:
            from portraits import FRAME, MARKS
            page.goto('/Tools/blocking.html?' + query, wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            page.evaluate("""async () => {
                const {stage} = window.blocking
                if (!await stage.rain.set('rain')) throw stage.rain.error
                // Exercise even the foreground residents created before rain was available.
                for (const {lit} of stage.crowd?.materials ?? []) lit.needsUpdate = true
            }""")
            for name in MARKS:
                shot = page.evaluate(FRAME, [name, *MARKS[name], 1.18, 0])
                page.screenshot(path=out / f'{name}-rain.png')
                print(name, shot['pose'], shot['draws'], flush=True)
    if failures:
        raise AssertionError(failures)


if __name__ == '__main__':
    main()
