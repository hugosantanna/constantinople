"""Review the final image on real district cameras with optional motion tests.

Captures belong under ignored Work/Chronicle/Filters. No district rebake.
A frozen copy of the lighting modules makes a finishing change comparable
while the lighting artist works. Only use trusted local review copies.
"""
import argparse
from base64 import b64decode
import hashlib
import json
from pathlib import Path
import re
import shutil
import statistics
import time
from urllib.parse import urlencode

import cv2
import numpy as np

from views import WORK, browser_page


OUT = WORK / 'Chronicle' / 'Filters'
ENGINE = Path(__file__).resolve().parent.parent / 'Engine'
CAMERAS = ['WalkFilm.Light', 'WalkFilm.Road', 'Bread.Door', 'Bread.Inside',
           'Weavers.Yard', 'Exchange.Stalls']
MODULES = ['finish.mjs', 'lighting.mjs', 'surfaces.mjs', 'district.mjs', 'assets.mjs', 'lens.mjs']
cv2.setNumThreads(1)


def slug(name):
    if not re.fullmatch(r'[A-Za-z0-9][a-zA-Z0-9_.-]{0,71}', name):
        raise argparse.ArgumentTypeError('Use a short camera or review name.')
    return name


def image_stats(png):
    rgb = cv2.imdecode(np.frombuffer(png, dtype=np.uint8), cv2.IMREAD_COLOR)
    y = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY)
    sharp = np.abs(cv2.Laplacian(y, cv2.CV_32F))
    return {
        'luma': [round(float(x), 2) for x in np.percentile(y, [1, 10, 50, 90, 99])],
        'black_pct': round(float((y <= 4).mean() * 100), 4),
        'white_pct': round(float((y >= 251).mean() * 100), 4),
        'high_frequency': round(float(np.mean(sharp)), 3),
        'rgb': [round(float(x), 1) for x in cv2.mean(rgb)[:3][::-1]],
    }


def module_source(page, reference, lighting, snapshot=None):
    sources = {}
    dependencies = list(ENGINE.glob('illumination-*.mjs'))
    if lighting:
        dependencies.extend((OUT / lighting).glob('illumination-*.mjs'))
    for filename in sorted(set(MODULES + [f.name for f in dependencies])):
        folder = reference if filename in ('finish.mjs', 'lens.mjs') else lighting
        src = OUT / folder / filename if folder else ENGINE / filename
        if not src.exists() and filename not in MODULES[:3]:
            src = ENGINE / filename
        if snapshot:
            target = snapshot / filename
            if target.exists():
                raise FileExistsError(f'Choose another baseline label. {target} exists.')
            shutil.copyfile(src, target)
            src = target
        sources[filename] = hashlib.sha256(src.read_bytes()).hexdigest()[:12]
        if folder or snapshot:
            page.route('**/Engine/' + filename, lambda route, request, f=src: route.fulfill(
                path=str(f), content_type='text/javascript'))
    return sources


PORTRAIT = """async ([name, hour, tune]) => {
    const stage = window.inspection
    if (!stage.cast) {
        const { Cast } = await import('/Engine/actors.mjs')
        const { Campaign } = await import('/Engine/campaign.mjs')
        const { Stage } = await import('/Engine/stage.mjs')
        const { districtData } = await import('/Engine/assets.mjs')
        stage.cast = await Cast.load(stage.scene, () => {})
        stage.face = Stage.prototype.face
        stage.conversation = Stage.prototype.conversation
        stage.campaign = new Campaign(await districtData())
    }
    const { campaign: c, lighting, finish, cast, camera, scene, district, renderer } = stage
    const speaker = c.sites[name]
    c.travel(speaker)
    c.hour = hour
    if (lighting.hour !== hour) lighting.setHour(hour)
    lighting.adapted = null
    lighting.select = 0
    stage.conversation(c, speaker, camera.aspect < 1.15)
    finish.tune(tune)
    await district.warm(camera)
    for (let i = 0; i < 42; i++) cast.update(c, camera, 1/60, { speaker })
    for (let i = 0; i < 3; i++) {
        lighting.update(camera, 1/60)
        renderer.info.reset()
        finish.render(scene, camera)
        await new Promise(resolve => requestAnimationFrame(resolve))
    }
    const node = cast.actors[name].object.getObjectByName('eyes')
    const eye = node.getWorldPosition(camera.position.clone()).applyMatrix4(camera.matrixWorldInverse)
    return { ...district.stats, depth: -eye.z, focus: finish.settings?.focus }
}"""


GPU = """() => {
    const { renderer, finish } = window.inspection
    const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info')
    return {
        gpu: gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
        format: finish.enabled ? 'HDR' : 'direct', samples: finish.hdr?.samples ?? 0,
        timer: !!gl.getExtension('EXT_disjoint_timer_query_webgl2'),
        game: window.inspection.data.source
    }
}"""

# Measure repeated whole frames with synchronous completion at the ends of
# each batch. Individual browser timers include driver and scheduling overhead.
BENCH = """async frames => {
    const { renderer: r, scene, camera, finish, lighting } = window.inspection
    const gl = r.getContext()
    const pixel = new Uint8Array(4)
    function sync() {
        gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel)
        const error = gl.getError()
        if (error) throw Error('WebGL ' + error)
    }
    function draw(active) {
        if (active) finish.render(scene, camera)
        else r.render(scene, camera)
    }
    for (let i = 0; i < 6; i++) draw(i % 2)
    sync()
    const result = { direct: [], finish: [] }
    for (let block = 0; block < 6; block++) {
        for (let active of block % 2 ? [true, false] : [false, true]) {
            await new Promise(resolve => requestAnimationFrame(resolve))
            draw(active)
            sync()
            const start = performance.now()
            for (let n = 0; n < frames; n++) draw(active)
            sync()
            result[active ? 'finish' : 'direct'].push((performance.now() - start) / frames)
        }
    }
    finish.render(scene, camera)
    sync()
    return result
}"""

# A constant subpixel camera pan, with unchanged scene, light and geometry.
# The projection shift lets us compare exactly matching surfaces one pixel
# and one half pixel apart without a depth-dependent optical flow estimate.
MOTION = """offset => {
    const { scene, camera, finish, renderer } = window.inspection
    const { width, height } = renderer.domElement
    if (offset === null) camera.clearViewOffset()
    else camera.setViewOffset(width, height, offset, 0, width, height)
    camera.updateMatrixWorld()
    finish.render(scene, camera)
    if (offset === null) return ''
    return renderer.domElement.toDataURL('image/png').split(',')[1]
}"""

DIAGNOSTIC = """async mode => {
    const { scene, camera, finish } = window.inspection
    if (!finish.preview(mode)) throw Error('View unavailable: ' + mode)
    finish.render(scene, camera)
    const distance = finish.distanceAt(.5, .5)
    if (!(distance >= camera.near - .001 && distance <= 100)) throw Error('Invalid depth')
    await new Promise(resolve => requestAnimationFrame(resolve))
    return distance
}"""


def motion_test(page, base, frames=10):
    last, previous = None, None
    series = []
    for i in range(frames):
        data = b64decode(page.evaluate(MOTION, i / 2))
        if i in [0, 1, frames-1]:
            base.with_name(base.name + f'-pan{i:02}.png').write_bytes(data)
        gray = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE).astype('f')
        if i > 1:
            expected = previous[4:-4, 5:-4]
            prior = last[4:-4, 4:-5]
            next_prior = last[4:-4, 5:-4]
            actual = gray[4:-4, 4:-5]
            residual = np.abs(actual - expected)
            sub = np.abs(actual - .5*(prior + next_prior))
            flats = np.abs(next_prior - prior) < 8.
            series.append([residual.mean(), np.percentile(residual, 95), sub[flats].mean(),
                           np.percentile(sub[flats], 95), sub.mean()])
        previous, last = last, gray
    page.evaluate(MOTION, None)
    return dict(zip(['integer_mean', 'integer_p95', 'half_smooth_mean', 'half_smooth_p95', 'half_mean'],
                    [round(float(x), 3) for x in np.mean(series, axis=0)]))


def run(args):
    folder = OUT / args.label
    folder.mkdir(parents=True, exist_ok=True)
    errors = []
    setup = args.tune
    log = {'profile': args.profile, 'width': args.width, 'height': args.height,
           'tuning': setup, 'captures': {}, 'errors': errors}
    with browser_page(args.width, args.height, args.software, errors) as page:
        log['modules'] = module_source(page, args.reference, args.fixed_light, folder if args.freeze else None)
        query = urlencode(dict(profile=args.profile, hour=args.hours[0], view=args.stops[0], inspect=1))
        page.goto('/Tools/views.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        log.update(page.evaluate(GPU))
        print('GPU', log['gpu'], log['format'], 'samples', log['samples'], 'timer', log['timer'], flush=True)
        for hour in args.hours:
            for name in args.stops + args.portraits:
                start = time.monotonic()
                key = f'{name}-{hour}'
                if name in args.portraits:
                    details = page.evaluate(PORTRAIT, [name, hour, setup])
                else:
                    details = page.evaluate('([name, hour, tune]) => view(name,hour,{finish:tune})',
                                            [name, hour, setup])
                png = page.screenshot(path=folder / (key + '.png'))
                measured = image_stats(png)
                if details['missing'] or details['errors']:
                    raise RuntimeError(f'{key} missing model data')
                if args.motion:
                    measured['shift'] = motion_test(page, folder / key)
                if args.bench:
                    batches = page.evaluate(BENCH, args.bench)
                    measured['bench_ms'] = {k: round(statistics.median(v), 2) for k, v in batches.items()}
                    measured['raw_ms'] = batches
                if args.diagnostics:
                    for mode in ['contact', 'focus', 'bloom', 'limits']:
                        measured['center_m'] = page.evaluate(DIAGNOSTIC, mode)
                        page.screenshot(path=folder / (key + '-' + mode + '.png'))
                    page.evaluate(DIAGNOSTIC, 'final')
                log['captures'][key] = {**details, **measured}
                (folder / 'assessment.json').write_text(json.dumps(log, indent=2), encoding='utf8')
                print(key, measured['luma'], measured.get('shift', ''), measured.get('bench_ms', ''),
                      round(time.monotonic() - start, 1), 's', flush=True)
            if args.portraits:
                page.evaluate("""() => {
                    const stage = window.inspection
                    stage.cast.release()
                    stage.cast = null
                    stage.finish.tune({ aperture: 0 })
                }""")
    if errors:
        raise RuntimeError(f'{len(errors)} console errors')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label', type=slug)
    cli.add_argument('--stops', nargs='+', type=slug, default=CAMERAS)
    cli.add_argument('--portraits', nargs='+', choices=['anna', 'irene', 'leon'], default=[])
    cli.add_argument('--hours', nargs='+', choices=['dawn', 'day', 'dusk', 'night'], default=['dawn'])
    cli.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    cli.add_argument('--width', type=int, default=1280)
    cli.add_argument('--height', type=int, default=720)
    cli.add_argument('--software', action='store_true')
    cli.add_argument('--freeze', action='store_true', help='Keep copies of current render modules with these frames')
    cli.add_argument('--fixed-light', type=slug, help='A frozen local review to supply lighting and surfaces')
    cli.add_argument('--reference', type=slug, help='A frozen local review to supply the finish shader')
    cli.add_argument('--motion', action='store_true', help='Ten half-pixel camera pans')
    cli.add_argument('--diagnostics', action='store_true', help='Shade, focus, bloom and exposure views')
    cli.add_argument('--bench', type=int, default=0, help='Frames per timed batch, zero skips it')
    cli.add_argument('--tune', type=json.loads, default={}, help='A JSON object passed to finish.tune')
    run(cli.parse_args())
