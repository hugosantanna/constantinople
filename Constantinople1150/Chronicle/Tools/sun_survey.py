"""Repeat street shadows and measure a reference edge in the same renderer."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import re
from urllib.parse import urlencode

import numpy as np
from PIL import Image

from light_survey import luminance
from stone_survey import STOPS as STONE
from views import browser_page, WORK


STOPS = {**STONE,
         'Wall': ('WalkFilm.Road', dict(yaw=-113, pitch=11, height=1.54)),
         'Awning': ('WalkFilm.Light', dict(yaw=-104, pitch=17, height=1.69)),
         'Beam': ('WalkFilm.Start', dict(yaw=-104, pitch=7, height=1.48)),
         'Face': ('WalkFilm.Portico', dict(yaw=-31, pitch=6, height=1.52))}
ROUTE = ['Road', 'Curb', 'Arcade', 'Wall', 'Turn', 'Baker', 'Market']


def save(path, report):
    path.write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf8')


def reference(page, out, grid):
    report = page.evaluate('grid=>window.sunProbe.panel(grid)', grid)
    if report is None:
        print('The Light profile uses a single directional map. Skipping the cascade panel.')
        return
    save(out/'panel.json', report)
    for row in report['cases'][:2]:
        label = 'Cutout' if row['packed'] else 'Solid'
        samples = row['samples']
        for sample in samples:
            if sample['widthM'] is None:
                print(label, sample['distanceM'], 'm  insufficient contrast')
            else:
                print(label, sample['distanceM'], 'm  width', round(sample['widthM']*1000, 2),
                      'mm  centre', round(sample['centerM']*1000, 2), 'mm')
        close, far = samples[1], samples[-2]
        if not close['widthM'] or not far['widthM'] or close['exposed'] < .95 or far['blocked'] > .1:
            raise AssertionError('No measurable reference edge in '+label)
        if report['contact']:
            if abs(close['centerM']) > .005 or far['widthM'] <= 2*close['widthM']:
                raise AssertionError('Check contact centring and penumbra growth in '+label)


def cast(page, out, query, hour, softness):
    # Repose the local blocking page. No game, save or district files change.
    from portraits import FRAME, MARKS
    page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
    page.wait_for_function('window.initial !== undefined')
    page.evaluate("""async softness => {
        const {stage} = window.blocking
        const {readWeather} = await import('/Engine/weather.mjs')
        if (!await stage.rain.set(readWeather(new URLSearchParams(location.search)))) throw stage.rain.error
        stage.lighting.tune({softness})
    }""", softness)
    # A sunny gap between the awnings at the WalkFilm curb. The hero's
    # current game costume and pose also run through the ordinary shadow pass.
    for name, look in [('Cart', [-.41,.76,1.16]), ('Lower', [.15,.31,.67])]:
        page.evaluate("""async ([dx,dz,dy]) => {
            await window.shot('start', {time:.76})
            const {stage:s,game:c,state} = window.blocking
            const {camera,scene,district,cast} = s
            const x=-148.28, y=126.348
            Object.assign(c.player, {x,y,z:c.ground.height(x,y)})
            c.view.a=0
            c.view.pitch=-.1
            s.paint(c,0,state)
            const actor=cast.actors.player.object
            if (!actor.visible) throw Error('The traveller is missing')
            const p=actor.position
            camera.position.set(p.x+dx,p.y+dz,p.z+dy)
            camera.lookAt(p.x-.19,p.y+dz*.23,p.z)
            camera.fov=50
            camera.updateProjectionMatrix()
            camera.updateMatrixWorld()
            await Promise.all([district.warm(camera),s.crowd?.warm(c,camera)])
            s.crowd?.update(c,camera,0)
            s.rain.update(camera,0)
            district.update(camera,0)
            s.finish.render(scene,camera)
        }""", look)
        page.screenshot(path=out/f'{name}-{hour}.png')
    for name, mark in MARKS.items():
        page.evaluate(FRAME, [name, *mark, 1.18, 0])
        page.screenshot(path=out/f'{name}-{hour}.png')
    info = page.evaluate("""async () => {
        const probe = await import('/Tools/sun_probe.mjs')
        return probe.resources(window.blocking.stage.renderer)
    }""")
    save(out/f'cast-{hour}.json', info)


def compare(root, series, profile, hour):
    """Read matching A B or A B B A series without starting a browser."""
    if profile not in ('high', 'study', 'light') or hour not in ('dawn', 'day', 'dusk', 'night'):
        raise ValueError('Choose a supported profile and hour.')
    if len(series) not in (2, 4) or len(set(series)) != len(series):
        raise ValueError('Use two or four distinct series in A B or A B B A order.')
    if not all(re.fullmatch(r'[a-zA-Z0-9_-]+', label) for label in series):
        raise ValueError('Choose local survey labels.')
    folders = [root / label / profile for label in series]
    rows = [json.loads((folder / (hour + '.json')).read_bytes()) for folder in folders]
    setup = rows[0]['setup']
    names = list(rows[0]['shots'])

    def same(field, items):
        first = items[0]
        if any(item != first for item in items[1:]):
            raise ValueError('Surveys differ in ' + field)
        return first

    def pair(items):
        if len(items) == 2:
            return items
        return [None if a is None or b is None else round((a+b)/2, 5)
                for a, b in zip(items[:2], reversed(items))]

    for field in ('source', 'manifest', 'size', 'gpu', 'panel'):
        same(field, [r['setup'].get(field) for r in rows])
    if not setup.get('manifest') or not setup.get('source'):
        raise ValueError('No district manifest fingerprint. Repeat each capture with this survey.')
    if same('hour', [r['hour'] for r in rows]) != hour:
        raise ValueError('Wrong hour in the saved report.')
    weather = same('weather', [r['weather'] for r in rows])
    same('camera order', [list(r['shots']) for r in rows])
    modes = [r['setup']['contact'] for r in rows]
    if len(rows) == 4 and modes[2:] != list(reversed(modes[:2])):
        raise ValueError('Use A B B A order for repeated captures.')
    result = dict(series=series, manifest=setup['manifest'], hour=hour, weather=weather, profile=profile,
                  size=setup['size'], gpu=setup['gpu'], contact=modes[:2], shots={})
    for name in names:
        if name not in STOPS:
            raise ValueError('Unknown camera ' + name)
        shots = [r['shots'][name] for r in rows]
        for field in ('stop', 'correction', 'spread', 'cascades'):
            same(name + ' ' + field, [s[field] for s in shots])
        item = {k: pair([s[k] for s in shots]) for k in ('calls', 'triangles')}
        result['shots'][name] = item
        if same(name + ' timing', [s['timing'] is not None for s in shots]):
            item['sampleFrames'] = same('sample count', [s['timing']['samples'] for s in shots])
            for metric in ('medianMs', 'p90Ms'):
                item[metric] = pair([s['timing'][metric] for s in shots])
        if same(name + ' motion', [s['motion'] is not None for s in shots]):
            same(name + ' sweep', [s['motion']['box'] for s in shots])
            for axis in ('across', 'along'):
                item[axis + 'Rms'] = pair([s['motion'][axis]['rms'] for s in shots])
        # Keep both runs visible. Repeated frames reveal nondeterminism.
        pixels = []
        for folder, shot in zip(folders, shots):
            png = (folder / f'{name}-{hour}.png').read_bytes()
            if sha256(png).hexdigest() != shot['imageDigest']:
                raise ValueError(f'Stale image at {name} in {folder.parent.name}')
            with Image.open(BytesIO(png)) as image:
                if list(image.size) != setup['size']:
                    raise ValueError('Wrong image size at ' + name)
                pixels.append(np.asarray(image.convert('RGB'), dtype=np.int16))
        delta = np.abs(pixels[1] - pixels[0])
        item['changedPixels'] = int(np.count_nonzero(delta.max(axis=2)))
        item['meanRgbDelta'] = round(float(delta.mean()), 6)
        if len(rows) == 4:
            item['repeatChangedPixels'] = [
                int(np.count_nonzero(np.any(a != b, axis=2))) for a, b in zip(pixels[:2], reversed(pixels))]
    timed = [s['medianMs'] for s in result['shots'].values() if 'medianMs' in s]
    if timed:
        result['meanMs'] = np.mean(timed, axis=0).round(4).tolist()
    if setup.get('panel'):
        panels = []
        for folder, row in zip(folders, rows):
            panel = (folder/'panel.json').read_bytes()
            if sha256(panel).hexdigest() != row['setup']['panelDigest']:
                raise ValueError('Stale panel in ' + folder.parent.name)
            panels.append(json.loads(panel))
        same('panel pitch', [p['pitch'] for p in panels])
        same('panel mode', [modes, [p['contact'] for p in panels]])
        result['widthMm'] = {}
        for case, label in enumerate(['solid', 'cutout']):
            samples = [panel['cases'][case] for panel in panels]
            for field in ('turn', 'slope', 'packed'):
                same('panel ' + field, [s[field] for s in samples])
            distance = same('panel distances', [[r['distanceM'] for r in s['samples']] for s in samples])
            widths = result['widthMm'][label] = {}
            for index, gap in enumerate(distance):
                values = [s['samples'][index]['widthM'] for s in samples]
                widths[str(gap)] = pair([None if x is None else round(1000*x, 2) for x in values])
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('series')
    p.add_argument('names', nargs='*')
    p.add_argument('--compare', action='store_true', help='Compare saved A B or A B B A series as JSON.')
    p.add_argument('--source', action='store_true', help='Use the standard five comparisons.')
    p.add_argument('--profile', choices=['high', 'study', 'light'], default='high')
    p.add_argument('--width', type=int, default=1280)
    p.add_argument('--hour', default='dawn')
    p.add_argument('--weather', choices=['clear', 'overcast', 'rain', 'downpour', 'after'], default='clear')
    p.add_argument('--softness', type=float, default=1.)
    p.add_argument('--motion', action='store_true', help='Measure two subpixel sweeps.')
    p.add_argument('--bench', action='store_true', help='Time warmed scene draws.')
    p.add_argument('--panel', action='store_true', help='Measure the straight edge on two kinds of caster.')
    p.add_argument('--grid', action='store_true', help='Include nine further sun angles on the panel.')
    p.add_argument('--cast', action='store_true', help='Check the player and five speakers at the first hour.')
    args = p.parse_intermixed_args()
    names = args.names or ROUTE
    hours = args.hour.split(',')
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.series) or not 480 <= args.width <= 3840:
        p.error('Use a local series name and a width from 480 to 3840.')
    if not all(h in ['dawn', 'day', 'dusk', 'night'] for h in hours):
        p.error('Use a comma-separated list of hours.')
    if args.compare:
        try:
            print(json.dumps([compare(WORK/'Chronicle'/'Sun', [args.series, *args.names], args.profile, hour)
                              for hour in hours], indent=2, allow_nan=False))
        except (ValueError, OSError, KeyError, IndexError) as error:
            p.error(str(error))
        return
    if not all(n in STOPS for n in names):
        p.error('Choose one or more of '+', '.join(STOPS))
    if not .3 <= args.softness <= 2.:
        p.error('Softness must lie between .3 and 2.')
    query = urlencode(dict(inspect=1, view=STOPS[names[0]][0], profile=args.profile, hour=hours[0],
                           weather=args.weather, penumbra='source' if args.source else 'contact'))
    out = WORK / 'Chronicle' / 'Sun' / args.series / args.profile
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, round(args.width*9/16), errors=errors) as page:
        page.goto('/Tools/views.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        setup = page.evaluate("""async () => {
            const {renderer,lighting,data} = window.inspection
            window.sunProbe = await import('/Tools/sun_probe.mjs')
            window.probe = await import('/Tools/light_probe.mjs')
            window.detail = await import('/Tools/stone_probe.mjs')
            // The source ID can survive a change to the district pack.
            // Fingerprint the exact manifest consumed by this page.
            const bytes = new TextEncoder().encode(JSON.stringify(data))
            const fingerprint = new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))
            const manifest = Array.from(fingerprint, b=>b.toString(16).padStart(2,'0')).join('')
            return {...window.sunProbe.resources(renderer), source:data.source, manifest,
              contact:Boolean(lighting.uniforms.sunCaster)}
        }""")
        print(setup['gpu'], setup['size'], 'contact', setup['contact'], flush=True)
        expect = not args.source and args.profile != 'light'
        if setup['contact'] != expect or any(('cityCasterMap' in ids) != expect for ids in setup['programs']):
            raise AssertionError('Check contact mode, the renderer and the current shader signatures.')
        if args.grid or args.panel:
            reference(page, out, args.grid)
            if args.profile != 'light':
                setup['panel'] = 'grid' if args.grid else 'panel'
                setup['panelDigest'] = sha256((out/'panel.json').read_bytes()).hexdigest()
        for hour in hours:
            shots = {}
            for name in names:
                stop, overrides = STOPS[name]
                correction = dict(overrides, lighting=dict(softness=args.softness))
                status = page.evaluate('a=>window.view(...a)', [stop, hour, correction])
                if any(status.get(k) for k in ['errors', 'missing', 'loading']):
                    errors.append(name+' missing district assets')
                png = page.screenshot(path=out/f'{name}-{hour}.png')
                row = page.evaluate("""async ({motion,bench}) => {
                    const {renderer,lighting}=window.inspection
                    const invalid=window.detail.invalidPixels()
                    if (invalid?.count) throw Error('Invalid HDR samples '+JSON.stringify(invalid))
                    const shadow=lighting.sun.shadow
                    const cascades=[]
                    if (lighting.sun.isSunLight) for (let i=0;i<2;i++) {
                        const m=shadow.getMatrix(i).elements
                        cascades.push({texelsPerM:shadow.mapSize.y*Math.hypot(m[1],m[5],m[9]),
                            depthPerM:Math.hypot(m[2],m[6],m[10])})
                    }
                    return {calls:renderer.info.render.calls, triangles:renderer.info.render.triangles,
                        cascades, spread:shadow.radius,
                        motion:motion ? await window.detail.stability('Cut') : null,
                        timing:bench ? await window.probe.benchmark() : null}
                }""", dict(motion=args.motion, bench=args.bench))
                shots[name] = dict(stop=stop, correction=correction, imageDigest=sha256(png).hexdigest(),
                                   **row, **luminance(png))
                print(hour, name, row['calls'], row['timing'] or row['motion'] or shots[name]['linear'], flush=True)
            save(out/f'{hour}.json', dict(setup=setup, weather=args.weather, hour=hour, shots=shots))
        if args.cast:
            cast(page, out, query, hours[0], args.softness)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
