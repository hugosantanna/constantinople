"""Exercise the real lighting panel in Chrome. Captures stay in Work/Chronicle/Filters."""
import argparse
import json
from urllib.parse import urljoin

from filter_review import slug
from views import browser_page, WORK

CHECK = """() => {
  const { panel:p, stage:s } = window.gradeReview
  const box = node => { const b=node.getBoundingClientRect(); return [b.x,b.y,b.width,b.height].map(Math.round) }
  const cut = [...p.dialog.querySelectorAll('button,input,label,.choice,.heading,.control,main,aside,header,.screen-tools,footer')]
    .filter(n => n.clientWidth && n.scrollWidth - n.clientWidth > 2)
    .map(n => [n.tagName,n.className,n.textContent.slice(0,18),n.scrollWidth - n.clientWidth])
  return {
    lang:p.lang, view:p.camera, hour:s.lighting.hour, preview:p.diagnostic, compare:p.image.comparing,
    active:p.active, hdr:p.hdr, render:[p.image.live.width,p.image.live.height],
    viewport:box(p.image.frame), page:[innerWidth,innerHeight], cut,
    errors:s.district.faults, frame:s.renderer.info.render.frame
  }
}"""


def ready(page):
    page.wait_for_function("""() => {
        const root = window.gradeReview
        if (!root) return false
        const { panel:p, stage:s } = root
        return p.active && !p.pending && !p.busy && !p.dialog.style.visibility &&
               !s.district.pending && !s.district.dirty && p.image.live.width > 2 &&
               s.renderer.info.render.frame > 0
    }""", timeout=90000)
    page.evaluate('document.fonts.ready')
    page.evaluate('new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve(1))))')


def capture(page, name, out):
    ready(page)
    state = page.evaluate(CHECK)
    print(name, state['render'], state['hour'], state['view'], state['cut'], flush=True)
    assert state['viewport'][2] > 0 and state['viewport'][3] > 0 and not state['errors']
    assert not state['cut'], state['cut']
    page.screenshot(path=out / (name + '.png'))
    return state


def click(page, name):
    page.get_by_role('button', name=name, exact=True).click(timeout=5500)


def choose(page, selector, value):
    page.locator(selector + ' select').select_option(value, timeout=5500)


def inspect(page, expr):
    return page.evaluate('() => { const {panel:p,stage:s,campaign:c}=window.gradeReview; return (' + expr + ') }')


def exercise(page, out, checks, quick):
    page.goto('/Tools/grade.html?inspect=1', wait_until='domcontentloaded')
    checks['initial'] = capture(page, 'initial', out)
    click(page, 'Pin frame')
    choose(page, '.preset-line', 'hearth')
    click(page, 'Compare')
    click(page, 'Meter')
    checks['split'] = capture(page, 'split', out)
    assert inspect(page, "p.image.comparing && p.image.reference.width === p.image.live.width && c.hour === 'night'")
    page.set_viewport_size(dict(width=1280,height=720))
    choose(page, '.camera-tools', 'Bread.Inside')
    click(page, 'PT')
    checks['bakery'] = capture(page, 'bakery', out)
    choose(page, '.camera-tools', 'Bread.Counter')
    checks['counter'] = capture(page, 'counter', out)
    assert inspect(page, """(() => {
      const slider=p.dialog.querySelector('#light-counter')
      return slider.getBoundingClientRect().bottom <= p.dialog.querySelector('footer').getBoundingClientRect().top
    })()""")
    choose(page, '.camera-tools', 'Bread.Inside')
    for w, h in [(920,680), (390,844), (320,568), (780,390)]:
        page.set_viewport_size(dict(width=w, height=h))
        name = f'size-{w}'
        checks[name] = capture(page, name, out)
    page.set_viewport_size(dict(width=1280,height=720))
    click(page, 'EN')
    click(page, 'Compare')
    click(page, 'Meter')
    click(page, 'Dawn')
    choose(page, '.camera-tools', 'anna')
    ready(page)
    click(page, 'Lens')
    checks['portrait'] = capture(page, 'portrait', out)
    if not quick:
        controls(page, out, checks)


SAMPLE = """() => {
    const {panel:p} = window.gradeReview
    p.render()
    const canvas=document.createElement('canvas')
    canvas.width=72
    canvas.height=48
    const ctx=canvas.getContext('2d',{willReadFrequently:true})
    function light(source) {
        ctx.drawImage(source,0,0,72,48)
        const image=ctx.getImageData(0,0,72,48).data
        let total=0
        for (let i=0;i<image.length;i+=4) total+=image[i]*.2126+image[i+1]*.7152+image[i+2]*.0722
        return Math.round(100*total/(72*48))/100
    }
    return [light(p.image.reference),light(p.image.live)]
}"""


def controls(page, out, checks):
    method = page.locator('#light-layered')
    before = inspect(page, 's.finish.settings.layered')
    method.select_option(str(1-before))
    ready(page)
    assert inspect(page, 'p.serialize().filters.layered') == 1-before
    click(page, 'Undo')
    ready(page)
    assert method.input_value() == str(before)
    method.select_option('1')
    checks['layered'] = capture(page, 'layered', out)
    assert inspect(page, 's.finish.layers.film.width === s.renderer.domElement.width')
    method.select_option(str(before))
    frame = page.locator('.image')
    frame.focus()
    frame.press('f')
    frame.press('Enter')
    ready(page)
    assert inspect(page, "p.group==='lens' && !p.picking && s.finish.settings.aperture > 0")
    choose(page, '.screen-tools', 'focus')
    checks['focus'] = capture(page, 'focus', out)
    click(page, 'Pick focus')
    target = inspect(page, "s.project(c.sites.anna, s.cast.actors.anna.actor.height - .115)")
    rect = frame.bounding_box()
    frame.click(position={'x': target['x'] * rect['width'], 'y': target['y'] * rect['height']})
    ready(page)
    depth = inspect(page, "s.finish.settings.focus")
    assert .65 < depth < 1.9, depth
    checks['eyeDepth'] = depth
    page.locator('#light-focus').press('ArrowRight')
    assert abs(inspect(page, 's.finish.settings.focus') - depth - .01) < .00001
    page.locator('#light-focus').press('ArrowLeft')
    assert inspect(page, 's.finish.settings.focus') == depth
    choose(page, '.screen-tools', 'final')
    click(page, 'Light')
    exposure = page.locator('#light-exposure')
    previous = inspect(page, 'p.serialize()')
    exposure.focus()
    exposure.press('ArrowRight')
    assert inspect(page,'p.serialize()') != previous
    click(page, 'Undo')
    assert inspect(page,'p.serialize()') == previous
    click(page, 'Redo')
    assert inspect(page,'p.serialize()') != previous
    click(page, 'Reset · Exposure')
    assert inspect(page,'s.lighting.options.exposure') == 1

    counter = page.locator('#light-counter')
    assert float(counter.input_value()) == .8
    counter.press('Home')
    assert inspect(page,'p.serialize().lighting.counter') == 0
    assert inspect(page,'!s.district.contacts || !s.lighting.uniforms.tableMaterial.visible')
    click(page, 'Undo')
    assert float(counter.input_value()) == .8
    counter.press('ArrowLeft')
    assert inspect(page,'p.serialize().lighting.counter') == .79

    # JSON import is atomic and strict. Invalid data may never partially alter a scene.
    click(page, 'Save look')
    assert inspect(page, "JSON.parse(localStorage.getItem('chronicle.grade.v1')).filters.focus") == depth
    with page.expect_download() as task:
        click(page, 'Export')
    file = out / 'study.json'
    task.value.save_as(file)
    saved = json.loads(file.read_text(encoding='utf-8'))
    assert saved['lighting']['counter'] == .79
    assert saved == inspect(page,'p.serialize()')
    click(page, 'Reset all')
    default = inspect(page,'p.serialize()')
    assert default != saved
    upload = page.locator('input[type=file]')
    upload.set_input_files(dict(name='invalid.json',mimeType='application/json',buffer=b'{}'))
    page.wait_for_function("gradeReview.panel.image.status.textContent === gradeReview.panel.words.loadError")
    assert inspect(page,'p.serialize()') == default
    assert page.evaluate("""config => {
      const p = gradeReview.panel
      return [
        { ...config, hour:'midday' }, { ...config, schema:'v0' }, { ...config, extra:true },
        { ...config, sun: { ...config.sun, altitude:99 } },
        { ...config, lighting: { ...config.lighting, adaptation:NaN } },
        { ...config, lighting: { ...config.lighting, counter:1.01 } },
        { ...config, filters: { ...config.filters, aperture:'1' } },
        { ...config, filters: { ...config.filters, focus:Infinity } }, ' '.repeat(16385)
      ].every(c=>!p.restore(c))
    }""", saved)
    assert inspect(page,'p.serialize()') == default
    upload.set_input_files(file)
    page.wait_for_function("gradeReview.panel.image.status.textContent === gradeReview.panel.words.loadOk")
    assert inspect(page,'p.serialize()') == saved

    choose(page, '.camera-tools', 'WalkFilm.Light')
    ready(page)
    click(page, 'Reset all')
    click(page, 'Pin frame')
    frame.focus()
    frame.press('c')
    ready(page)
    same = page.evaluate(SAMPLE)
    assert same[0] > 5 and abs(same[1]-same[0]) < .5, same
    click(page, 'Night')
    ready(page)
    ab = page.evaluate(SAMPLE)
    assert abs(ab[0]-same[0]) < .25 and ab[1] < ab[0]*.75, ab
    checks['meterPair'] = [same,ab]
    divider = page.locator('.divider')
    divider.focus()
    divider.press('Shift+ArrowLeft')
    assert inspect(page, 'p.image.split') == .4
    box = frame.bounding_box()
    x, y = box['x'], box['y'] + box['height'] * .5
    page.mouse.move(x+box['width']*.4,y)
    page.mouse.down()
    page.mouse.move(x+box['width']*.68,y,steps=4)
    page.mouse.up()
    assert .66 < inspect(page, 'p.image.split') < .7
    frame.focus()
    frame.press('h')
    frame.press('u')
    checks['fullscreen'] = capture(page, 'fullscreen', out)
    assert checks['fullscreen']['render'] == [1280,720]
    page.keyboard.press('Escape')
    ready(page)
    assert inspect(page,"!p.dialog.classList.contains('full')")
    previous = inspect(page,'s.camera.quaternion.toArray()')
    frame.press('ArrowLeft')
    ready(page)
    assert inspect(page,'s.camera.quaternion.toArray()') != previous
    assert inspect(page,'p.image.comparing')
    ab = page.evaluate(SAMPLE)
    assert ab[1] < ab[0]*.75, ab
    click(page, 'Play scene')
    page.wait_for_function('gradeReview.stage.lighting.clock > .35')
    click(page, 'Pause scene')
    assert inspect(page,'!p.playing && !p.image.comparing')
    with page.expect_download() as shot:
        click(page, 'Save frame')
    frame_file = out / 'source.png'
    shot.value.save_as(frame_file)
    assert frame_file.stat().st_size > 10000

    # A second page has the conservative fallback, including hour and sun controls.
    page.goto('/Tools/grade.html?inspect=1&profile=light&view=Weavers.Yard&lang=pt', wait_until='domcontentloaded')
    checks['light'] = capture(page, 'light', out)
    assert not inspect(page,'p.hdr')
    assert page.locator('[data-group=lens]').is_disabled()
    click(page, 'Dia')
    assert inspect(page,"c.hour === 'day'")


def integrated(page, out, checks):
    page.goto('/Tools/views.html?inspect=1&view=WalkFilm.Road&hour=dusk', wait_until='domcontentloaded')
    page.wait_for_function('window.initial')
    page.evaluate("""async () => {
        const {mountGrade} = await import('/Interface/filter-panel.mjs')
        const stage = window.inspection
        const {renderer, scene, camera, lighting, finish} = stage
        stage.canvas = renderer.domElement
        const campaign = { hour:lighting.hour, accepted:null }
        const panel = mountGrade({
            stage, getLanguage: ()=>'en', getHour: ()=>campaign.hour, setHour:h=>{campaign.hour=h},
            redraw:()=>{ lighting.update(camera,0); finish.render(scene,camera) },
            onChange:data=>{campaign.accepted=data}, onFocus:v=>{campaign.opened=v}
        })
        window.gradeReview={panel,stage,campaign}
        panel.open()
    }""")
    ready(page)
    entry = inspect(page,'p.serialize()')
    click(page,'Night')
    click(page,'Compare')
    checks['embedded'] = capture(page,'embedded',out)
    contrast = page.evaluate(SAMPLE)
    assert contrast[0] > 10 and contrast[1] < contrast[0]*.75, contrast
    click(page,'Cancel edits')
    assert inspect(page,'p.serialize()') == entry
    assert inspect(page,"!c.opened && !p.active && c.accepted === null")
    page.evaluate('gradeReview.panel.open()')
    ready(page)
    click(page,'Day')
    click(page,'Apply')
    assert inspect(page,"!p.active && c.accepted.hour === 'day' && c.hour === 'day' && s.lighting.hour === c.hour")
    page.evaluate('gradeReview.panel.dispose()')
    assert not page.locator('[data-chronicle-grade]').count()


def touch_controls(desktop, out, checks, errors):
    # Emulate actual touch pointer capture, including a simultaneous two-finger spread.
    mobile = desktop.context.browser.new_page(viewport={'width':390,'height':844},
        is_mobile=True, has_touch=True, device_scale_factor=1)
    mobile.on('pageerror', lambda error: errors.append(error.stack or str(error)))
    mobile.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    mobile.set_default_timeout(12000)
    try:
        base = desktop.request.get('/Interface/seal.svg').url
        mobile.goto(urljoin(base, '/Tools/grade.html?inspect=1&view=walk&lang=pt'),
                    wait_until='domcontentloaded')
        ready(mobile)
        slider = mobile.locator('.timeline input')
        slider.tap()
        ready(mobile)
        before = inspect(mobile, 'p.options.track().frame')
        assert 0 < before < inspect(mobile, 'p.options.track().end')
        mobile.get_by_role('button', name='Próximo quadro').tap()
        assert inspect(mobile, 'p.options.track().frame') == before + 1
        mobile.get_by_role('button', name='Quadro anterior').tap()
        assert inspect(mobile, 'p.options.track().frame') == before
        camera = mobile.locator('.image')
        rect = camera.bounding_box()
        x = rect['x'] + rect['width']/2
        y = rect['y'] + rect['height']/2
        driver = mobile.context.new_cdp_session(mobile)
        driver.send('Emulation.setTouchEmulationEnabled', {'enabled':True, 'maxTouchPoints':2})

        def gesture(kind, offsets):
            points = [dict(x=x+dx,y=y,id=i+1) for i,dx in enumerate(offsets)]
            driver.send('Input.dispatchTouchEvent', {'type':kind,'touchPoints':points})

        fov = inspect(mobile, 's.camera.fov')
        gesture('touchStart', [-34,34])
        for step in [40,44,55,65]:
            gesture('touchMove', [-step,step])
        gesture('touchEnd', [])
        ready(mobile)
        assert inspect(mobile,'s.camera.fov') < fov
        mobile.get_by_role('button',name='Comparar').tap()
        mobile.get_by_role('button',name='Noite').tap()
        ready(mobile)
        gesture('touchStart', [0])
        for dx in [10,28,45,60]:
            gesture('touchMove',[dx])
        gesture('touchEnd', [])
        ready(mobile)
        assert inspect(mobile,'p.image.split') > .60
        driver.detach()
        checks['touch'] = capture(mobile,'touch',out)
        # A rapid synthetic fling can suppress the next compatibility click
        # in Chrome even after pointerup. Allow that gesture to settle.
        mobile.wait_for_timeout(650)
        mobile.get_by_role('button',name='Focar aqui').tap()
        mobile.wait_for_function('gradeReview.panel.picking',timeout=3000)
        mobile.touchscreen.tap(x,y)
        ready(mobile)
        state = inspect(mobile, "[p.group, p.picking, s.finish.settings.aperture, p.image.status.textContent]")
        assert state[0] == 'lens' and state[2] > 0, state
        mobile.get_by_role('button',name='Animar a cena').tap()
        mobile.wait_for_function('gradeReview.panel.options.track().frame > ' + str(before+2))
        mobile.get_by_role('button',name='Pausar a cena').tap()
        assert inspect(mobile,'!p.playing')
    finally:
        mobile.close()


def game_controls(page, out, checks):
    # Keep this separate from the embeddable fixture so the studio can be
    # exercised even while the game's home screen is being rebuilt.
    def action(key):
        page.locator(f'[data-action="{key}"]:visible').first.click(timeout=15000)

    page.goto('/?inspect=1&lang=en&profile=high', wait_until='domcontentloaded')
    action('new')
    action('enter')
    page.wait_for_function("window.chronicle?.screen === 'play'", timeout=90000)
    page.keyboard.press('F3')
    action('lighting')
    action('compare')
    page.evaluate("""() => {
        const {grade:panel,stage,c:campaign} = window.chronicle
        window.gradeReview = {panel,stage,campaign}
    }""")
    ready(page)
    entry = inspect(page,'p.serialize()')
    click(page, 'Night' if entry['hour'] != 'night' else 'Dawn')
    click(page, 'Compare')
    checks['inGame'] = capture(page,'inGame',out)
    a, b = page.evaluate(SAMPLE)
    assert abs(a-b) > 5 and min(a,b) > 1, (a,b)
    page.keyboard.press('Escape')
    page.wait_for_function("!chronicle.grade.active && chronicle.screen === 'dev'")
    assert inspect(page,'p.serialize()') == entry
    action('compare')
    ready(page)
    click(page,'Day')
    click(page,'Colour')
    page.locator('#light-temperature').press('ArrowRight')
    applied = inspect(page,'p.serialize()')
    click(page,'Apply')
    page.wait_for_function("!chronicle.grade.active && chronicle.screen === 'dev'")
    page.keyboard.press('F3')
    page.wait_for_function("chronicle.screen === 'play'")
    page.evaluate('new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve(1))))')
    assert inspect(page,'p.serialize()') == applied
    assert inspect(page,"c.hour === 'day' && !p.active")
    page.screenshot(path=out/'playing.png')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', type=slug)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--quick', action='store_true')
    mode.add_argument('--touch-only', action='store_true')
    mode.add_argument('--game-only', action='store_true', help='Exercise the F3 menu and return to gameplay')
    args = parser.parse_args()
    dest = WORK / 'Chronicle' / 'Filters' / args.label
    dest.mkdir(parents=True, exist_ok=True)
    errors, checks = [], {}
    size = (1280, 720) if args.game_only else (1440, 900)
    with browser_page(*size, errors=errors) as page:
        try:
            if args.game_only:
                game_controls(page, dest, checks)
            elif args.touch_only:
                touch_controls(page, dest, checks, errors)
            else:
                exercise(page, dest, checks, args.quick)
                if not args.quick:
                    integrated(page, dest, checks)
                    touch_controls(page, dest, checks, errors)
            assert not errors, errors
        finally:
            (dest / 'controls.json').write_text(json.dumps({'checks': checks, 'errors': errors},
                indent=2, ensure_ascii=False), encoding='utf-8')


if __name__ == '__main__':
    main()
