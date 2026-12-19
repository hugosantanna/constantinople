"""Play, scrub and compare a shower in Chrome. Optional GPU-synchronised timing."""
import argparse
import json

from filter_panel import SAMPLE, capture, choose, click, inspect, ready
from filter_review import slug
from views import WORK, browser_page


def differences(page):
    # A bright cloudy sky can cancel the loss of direct sun on the road in
    # a frame-wide average. Compare the same pixels and the ground separately.
    return page.evaluate("""() => {
        // WebGL's back buffer is transient. Copy while it still belongs to
        // this frame, then read with an independent destination for each.
        gradeReview.panel.render()
        const {reference,live} = gradeReview.panel.image
        const canvas = document.createElement('canvas')
        const w = canvas.width = 180, h = canvas.height = 120
        const ctx = canvas.getContext('2d',{willReadFrequently:true})
        function read(image) {
            ctx.clearRect(0,0,w,h)
            ctx.drawImage(image,0,0,w,h)
            return ctx.getImageData(0,0,w,h).data
        }
        const a = read(reference), b = read(live)
        let full=0, street=0
        for (let i=0;i<a.length;i+=4) {
            const d = (Math.abs(a[i]-b[i])+Math.abs(a[i+1]-b[i+1])+Math.abs(a[i+2]-b[i+2]))/3
            full += d
            if(i >= w*h*3) street += d
        }
        return [full/(w*h),4*street/(w*h)]
    }""")


def wait_weather(page):
    page.wait_for_function("""() => {
        const {stage:s,panel:p} = gradeReview
        return !s.rain.pending && !p.pending && !p.busy
    }""")
    assert inspect(page, '!s.rain.error && !s.renderer.getContext().getError()')
    ready(page)


def studio(page, out):
    roofs = []
    page.on('request', lambda r: roofs.append(r.url) if '/roofs-' in r.url else None)
    page.goto('/Tools/grade.html?inspect=1&group=sky&hour=day&view=WalkFilm.Road', wait_until='domcontentloaded')
    ready(page)
    assert not roofs
    assert inspect(page, "p.group==='sky' && !s.rain.roofs")
    click(page, 'Pin frame')
    select = page.locator('select[data-weather=preset]')
    select.select_option('downpour')
    wait_weather(page)
    assert len(roofs) == 1
    assert inspect(page, 's.rain.drops.meshes.every(m => m.visible) && s.rain.sound.shelter < .1')
    wet = inspect(page, 'p.serialize()')
    click(page, 'Compare')
    capture(page, 'comparison', out)
    dry_light, wet_light = page.evaluate(SAMPLE)
    full, street = differences(page)
    assert full > 8 and street > 5, (full, street)
    select.select_option('passing')
    page.locator('input[data-weather=phase]').fill('76')
    wait_weather(page)
    assert inspect(page, 'p.serialize().weather.phase===76 && s.rain.clock.elapsed===76')
    page.evaluate('gradeReview.panel.requestFrame(true)')
    wait_weather(page)
    assert inspect(page, "s.rain.clock.elapsed===76 && p.pinned.weather.name==='clear'")
    before, during = page.evaluate(SAMPLE)
    assert abs(before-dry_light)<.4 and differences(page)[0]>7, (before, dry_light, during)
    click(page, 'Compare')
    capture(page, 'passing', out)
    phase = inspect(page, 'p.serialize().weather')
    page.locator('input[data-weather=rain]').fill('0.21')
    wait_weather(page)
    edited = inspect(page, 'p.serialize()')
    assert edited['weather']['wetness'] == phase['wetness']
    assert edited['weather']['rain'] == .21
    assert select.input_value() == 'edited'
    href = page.locator('.climate-links a').get_attribute('href')
    assert 'rain=0.21' in href and 'inspect' not in href
    page.keyboard.press('Control+z')
    wait_weather(page)
    assert inspect(page, 'p.serialize().weather') == phase
    page.keyboard.press('Control+y')
    wait_weather(page)
    assert inspect(page, 'p.serialize()') == edited, (edited, inspect(page,'p.serialize()'))
    click(page, 'Reset all')
    wait_weather(page)
    assert inspect(page, 's.rain.drops.meshes.every(m=>!m.visible)')
    assert page.evaluate('saved=>gradeReview.panel.restore(saved)', wet)
    wait_weather(page)
    assert inspect(page,'p.serialize()') == wet
    assert not page.evaluate('saved=>gradeReview.panel.restore(saved)', {**wet, 'weather':{**phase, 'gust':2}})
    assert inspect(page,'p.serialize()') == wet
    choose(page, '.camera-tools', 'Bread.Inside')
    wait_weather(page)
    assert inspect(page, 's.rain.sound.shelter > .95')
    capture(page, 'covered', out)
    assert len(roofs) == 1, roofs
    select.select_option('passing')
    page.locator('input[data-weather=phase]').fill('118')
    click(page, 'Play scene')
    page.wait_for_function('gradeReview.stage.rain.clock.elapsed>118.32')
    click(page, 'Pause scene')
    click(page, 'PT')
    for w,h in [(935,680), (390,844), (320,620)]:
        page.set_viewport_size(dict(width=w,height=h))
        capture(page, f'studio-pt-{w}', out)
    print('Exposure comparison', dry_light, wet_light, 'shelter and phase OK', flush=True)
    return dict(clear=dry_light, downpour=wet_light, passing=during, difference=full, street=street)


def game(page, out):
    def action(key):
        page.locator(f'[data-action="{key}"]:visible').first.click(timeout=15000)

    page.set_viewport_size(dict(width=1280,height=720))
    page.goto('/?inspect=1&lang=en&weather=rain&atmosphere=coastal', wait_until='domcontentloaded')
    action('new')
    action('enter')
    page.wait_for_function("window.chronicle?.screen === 'play'")
    page.wait_for_function('chronicle.sound.rain?.node || chronicle.sound.rain?.error')
    assert page.evaluate('!chronicle.sound.rain.error && chronicle.stage.rain.clock.current.rain===.52')
    page.screenshot(path=out/'playing.png')
    page.keyboard.press('F3')
    action('sky')
    select = page.locator('.tool-panel select[data-weather=preset]')
    select.select_option('passing')
    page.locator('.tool-panel input[data-weather=phase]').fill('92')
    assert page.evaluate('chronicle.stage.rain.clock.paused && chronicle.stage.rain.clock.elapsed===92')
    assert 'phase=92' in page.locator('.tool-panel .climate-links a').get_attribute('href')
    page.screenshot(path=out/'live.png')
    action('compare-weather')
    page.evaluate("""() => {
        const {grade:panel,stage,c:campaign} = chronicle
        window.gradeReview = {panel,stage,campaign}
    }""")
    ready(page)
    before = inspect(page, 'p.serialize()')
    assert inspect(page, "p.group==='sky' && s.lighting.atmosphere==='coastal'")
    page.locator('dialog select[data-weather=preset]').select_option('clear')
    wait_weather(page)
    click(page,'Compare')
    capture(page, 'in-game-comparison', out)
    page.keyboard.press('Escape')
    page.wait_for_function("!chronicle.grade.active && chronicle.screen==='dev'")
    assert inspect(page,'p.serialize()') == before
    action('compare-weather')
    ready(page)
    page.locator('dialog select[data-weather=preset]').select_option('after')
    wait_weather(page)
    click(page,'Apply')
    page.wait_for_function('!chronicle.grade.active')
    assert select.input_value() == 'after'
    page.locator('.tool-panel .climate input[type=checkbox]').uncheck()
    select.select_option('clear')
    page.keyboard.press('F3')
    page.wait_for_function("chronicle.screen==='play' && !chronicle.stage.rain.clock.transition", timeout=8000)
    page.wait_for_function('!chronicle.sound.rain.node && !chronicle.sound.rain.nodes.size', timeout=8000)
    assert inspect(page, 's.rain.drops.meshes.every(m => !m.visible) && !s.renderer.getContext().getError()')
    print('Game controls, sound node lifetime, accept and cancel OK',flush=True)


def bench(page, profile):
    width,height = (960,540) if profile=='light' else (1280,720)
    page.set_viewport_size(dict(width=width,height=height))
    page.goto('/Tools/grade.html?inspect=1&hour=day&profile=' + profile, wait_until='domcontentloaded')
    ready(page)
    page.evaluate('gradeReview.panel.toggleFull(true)')
    ready(page)
    rows = {}
    for view in ['WalkFilm.Road','Exchange.Stalls','Bread.Inside']:
        page.evaluate('view=>gradeReview.panel.changeCamera(view)',view)
        ready(page)
        row = page.evaluate("""async () => {
            const {stage:s,panel:p} = gradeReview
            const {timeStorm} = await import('/Tools/weather_probe.mjs')
            return timeStorm(s,p.options.redraw)
        }""")
        rows[view] = row
        print(profile,view,row['size'],row['dryMs'],row['stormMs'],row['extraMs'],flush=True)
        assert not row['error'] and row['size'] == [width, height], row['size']
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', type=slug)
    parser.add_argument('--mode', choices=['all','game','studio','bench'], default='all')
    args = parser.parse_args()
    out = WORK / 'Chronicle' / 'Weather' / args.label
    out.mkdir(parents=True, exist_ok=True)
    errors, result = [], {}
    with browser_page(1550,900,errors=errors) as page:
        if args.mode in ['all','studio']:
            result['studio'] = studio(page,out)
        if args.mode in ['all','game']:
            game(page,out)
            result['game'] = True
        if args.mode=='bench':
            for profile in ['light','high','study']:
                result[profile] = bench(page,profile)
        assert not errors, errors
    (out/'summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')


if __name__ == '__main__':
    main()
