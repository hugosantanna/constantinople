"""Review all frames of the studio's street-to-bakery camera on the actual cast."""
import argparse
from base64 import b64decode
import json
from urllib.parse import urlencode

from filter_panel import ready
from filter_review import OUT, slug
from views import browser_page


TRACE = """async () => {
    const {stage:s, panel:p} = window.gradeReview
    const {renderer:r, district:d, lighting:l, camera, scene, finish, canvas} = s
    const track = p.options.track()
    const ground = s.world.ground
    const marks = new Map(track.stops.map(({mark, frame}) => [frame, mark]))
    const gl = r.getContext()
    const ext = gl.getExtension('WEBGL_debug_renderer_info')
    const gpu = gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER)
    const screen = document.createElement('canvas')
    const w = screen.width = 160, h = screen.height = 90
    const ctx = screen.getContext('2d', { willReadFrequently:true })
    const capture = () => {
        ctx.drawImage(canvas,0,0,w,h)
        return ctx.getImageData(0,0,w,h).data
    }
    const round = n => Math.round(n * 1e4) / 1e4
    const trace = [], duplicates = []
    let maxChange = 0, maxExposure = 0, previous, maxMissing = 0
    let closest = Infinity
    p.options.seek(0)
    window.walkProof = {}
    for (let tick=0; tick<=track.end; tick++) {
        if (!(tick % 6)) await new Promise(requestAnimationFrame)
        p.render(tick ? 1/track.fps : 0)
        const now = track.frames[tick]
        if (tick && ground.trace(track.frames[tick-1], now) < 1) throw Error('Blocked path at ' + tick)
        if (track.frame !== tick) throw Error('Lost frame ' + tick)
        const bytes = capture()
        let under=0, over=0, mean=0
        for (let i=0; i<bytes.length; i+=4) {
            const y = bytes[i]*.2126 + bytes[i+1]*.7152 + bytes[i+2]*.0722
            if (y <= 5.1) under++
            if (y >= 249.9) over++
            mean += y
        }
        mean /= w*h
        const exposure = r.toneMappingExposure
        if (previous) {
            maxChange = Math.max(maxChange,Math.abs(mean-previous.mean))
            maxExposure = Math.max(maxExposure,Math.abs(exposure-previous.exposure))
        }
        previous = { mean, exposure }
        maxMissing = Math.max(maxMissing, d.stats.missing)
        const key = marks.get(tick)
        if (key) {
            window.walkProof[key] = canvas.toDataURL('image/png').split(',')[1]
            // Repeat the identical camera and actor matrices without ticking
            // simulation. Any residual exposes frame history or unstable taps.
            finish.render(scene,camera)
            const second = capture()
            let diff=0
            for (let i=0; i<bytes.length; i++) diff=Math.max(diff,Math.abs(bytes[i]-second[i]))
            duplicates.push({ key, maxRepeatError:diff })
            if (finish.enabled) closest=Math.min(closest,finish.distanceAt(.5,.5))
        }
        trace.push([tick,round(mean),round(under*100/(w*h)),round(over*100/(w*h)),
                    round(exposure),d.stats.missing])
    }
    return {
        gpu, resolution:[canvas.width,canvas.height], hour:l.hour, profile:s.profile,
        distance:track.distance, frames:trace.length, fps:track.fps, marks:track.stops,
        faults:d.faults, glError:gl.getError(), repeat:duplicates, closest:finish.enabled ? closest : null,
        maxChange:round(maxChange), maxExposure:round(maxExposure), maxMissing,
        fields:['frame','displayMean','under2pct','over98pct','exposure','missing'], trace
    }
}"""


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('label', type=slug)
    cli.add_argument('--hours', nargs='+', choices=['dawn','day','dusk','night'], default=['dawn','night'])
    cli.add_argument('--profile', choices=['high','light','study'], default='high')
    args = cli.parse_args()
    folder = OUT / args.label
    folder.mkdir(exist_ok=True, parents=True)
    errors = []
    with browser_page(1280, 720, errors=errors) as page:
        for hour in args.hours:
            query = urlencode(dict(view='walk', inspect=1, hour=hour, profile=args.profile))
            page.goto('/Tools/grade.html?' + query, wait_until='domcontentloaded')
            ready(page)
            page.evaluate('gradeReview.panel.toggleFull(true)')
            ready(page)
            result = page.evaluate(TRACE)
            for entry in result['marks']:
                mark = slug(entry['mark'])
                data = page.evaluate('name => window.walkProof[name]', mark)
                (folder / f'{hour}-{mark}.png').write_bytes(b64decode(data))
            (folder / f'{hour}.json').write_text(json.dumps(result), encoding='utf-8')
            repeat = max(item['maxRepeatError'] for item in result['repeat'])
            print(hour, result['frames'], 'frames', 'mean step', result['maxChange'],
                  'max repeat error', repeat, 'missing', result['maxMissing'], flush=True)
            assert not errors and not result['faults'] and not result['glError']
            assert result['frames'] > 1 and all(row[1] > 1 for row in result['trace'])
            assert not result['maxMissing'], 'A visible mesh was missing during the walk'
            assert repeat <= 1, 'Camera changed while paused'


if __name__ == '__main__':
    main()
