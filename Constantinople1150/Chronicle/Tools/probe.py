"""Exercise district inspection in all three hosts, including a copied pick and keyboard exit."""
import argparse
import json
from pathlib import Path
import subprocess

from playwright.sync_api import expect

from filter_panel import ready
from views import WORK, browser_page


OUT = WORK / 'Story' / 'QA' / 'Probe'
CHRONICLE = Path(__file__).resolve().parents[1]


def exercise(page, host, captures, profile):
    page.set_viewport_size({'width': 1280, 'height': 720})
    page.set_default_timeout(18000)
    find = page.locator
    press = page.keyboard.press
    case = host
    point = find('dialog.district-probe')
    probe = find('[data-action=probe]:visible')
    canvas = point.locator('.dp-image')
    arrive = 'en' if host == 'game' else 'pt-BR'

    def capture(name):
        if captures:
            page.screenshot(path=OUT / f'{case}-{name}.png', animations='disabled')

    def check_fit():
        overflow = point.evaluate("""d => [d, ...d.querySelectorAll('button,.dp-panel,.dp-pair,.dp-files,.dp-title')]
          .filter(e=>e.clientWidth && e.scrollWidth>e.clientWidth+2)
          .map(e=>[e.className,e.clientWidth,e.scrollWidth])""")
        assert not overflow, (host, overflow)

    def pick(x, y):
        box = canvas.bounding_box()
        canvas.click(position={'x': box['width'] * x, 'y': box['height'] * y})

    if host == 'game':
        page.goto(f'/?profile={profile}&lang=en&inspect=1', wait_until='domcontentloaded')
        for action in ['new', 'runner', 'enter']:
            find(f'[data-action="{action}"]').click()
        find('body[data-screen=play]').wait_for(timeout=90000)
        press('F3')
        find('body[data-screen=dev]').wait_for()
        expect(find('.dev-links a[href="/Tools/exchange.html?lang=en"]')).to_have_count(1)
        state = 'window.chronicle.c.time'
    elif host == 'light':
        page.goto(f'/Tools/grade.html?lang=pt&inspect=1&profile={profile}', wait_until='domcontentloaded')
        ready(page)
        state = 'JSON.stringify(window.gradeReview.panel.serialize())'
    else:
        page.goto(f'/Tools/rehearsal.html?lang=pt&node=table&path=hands&camera=street&profile={profile}&inspect=1',
                  wait_until='domcontentloaded')
        page.wait_for_function('window.take?.actor.id === "leon"', timeout=90000)
        state = 'window.take.state.take'
        expect(find('#telling')).to_be_visible()
    expect(probe).to_be_visible()
    before = page.evaluate(state)
    assert not page.evaluate("""performance.getEntriesByType('resource').some(r=>
        r.name.includes('/district-probe.') || r.name.endsWith('/district-ray.mjs'))""")
    capture('entry')
    probe.click()
    expect(point).to_be_visible()
    expect(point).to_have_attribute('lang', arrive)
    expect(canvas).to_be_focused()
    assert page.evaluate(state) == before
    assert canvas.evaluate("""c => {
        const sample=document.createElement('canvas')
        const brush=sample.getContext('2d')
        brush.drawImage(c,0,0,30,20)
        const data=brush.getImageData(0,0,30,20).data
        return data.some((v,i)=>i%4!==3 && v>25)
    }"""), 'Blank frame'
    check_fit()
    pin = find('[data-action=probe-pin]')
    for x, y in [(.54,.84), (.32,.75), (.73,.57), (.48,.96)]:
        pick(x,y)
        if pin.is_enabled():
            break
    expect(pin).to_be_enabled()
    press('Space')
    expect(pin).to_have_attribute('aria-pressed','true')
    readout = find('.dp-readout').inner_text()
    press('Shift+ArrowLeft')
    assert find('.dp-readout').inner_text() != readout
    if find('[data-action=probe-far]').is_enabled():
        layer = find('.dp-layers').inner_text()
        press('PageDown')
        assert layer != find('.dp-layers').inner_text()
        press('PageUp')
        assert layer == find('.dp-layers').inner_text()
    if find('[data-action=probe-copy]').is_disabled():
        press('Shift+ArrowRight')
    capture('measure')
    find('[data-action=probe-copy]').click()
    page.wait_for_function('window.probeCopied')
    record = json.loads(page.evaluate('window.probeCopied'))
    assert record['kind'] == 'chronicle-district'
    assert record['hit']['surface'] and record['hit']['instance'] is not None
    assert record['metres']['direct'] >= 0
    file = OUT / f'{host}-point.json'
    with page.expect_download() as taking:
        find('[data-action=probe-save]').click()
    taking.value.save_as(file)
    assert json.loads(file.read_text('utf8')) == record
    subprocess.run(['node', 'Tools/probe.mjs', str(file)], cwd=CHRONICLE, check=True)
    check_fit()
    for width, height in [(820, 540), (390, 844), (320, 568)]:
        page.set_viewport_size({'width': width, 'height': height})
        page.evaluate('async () => {for(let i=0;i<3;i++) await new Promise(requestAnimationFrame)}')
        check_fit()
        if width == 390:
            capture('phone')
    press('Escape')
    expect(point).to_have_count(0)
    if host == 'light':
        ready(page)
        for width in [320,390,860,1280]:
            page.set_viewport_size({'width':width,'height':720})
            ready(page)
            assert find('.screen-tools').evaluate('e=>e.scrollWidth-e.clientWidth') <= 2, width
    else:
        page.set_viewport_size({'width':1280,'height':720})
    if host == 'game':
        expect(find('body')).to_have_attribute('data-screen','dev')
        expect(probe).to_be_focused()
        # While editing the camera, character shortcuts must not fire.
        find('.dev-body input[type=range]').first.focus()
        press('g')
        expect(point).to_have_count(0)
        probe.focus()
    press('g')
    expect(point).to_be_visible()
    find('[data-action=probe-close]').click()
    expect(point).to_have_count(0)
    assert page.evaluate(state) == before
    if host == 'game':
        press('F3')
        expect(find('body')).to_have_attribute('data-screen','play')
        press('g')
        expect(point).to_have_count(0)
    print(host, 'passed. Lazy loading, frame, two points, JSON replay, keyboard, mobile and exit.', flush=True)


def run(args):
    OUT.mkdir(parents=True, exist_ok=True)
    issues = []
    with browser_page(1280,720,errors=issues) as page:
        page.add_init_script("""Object.defineProperty(navigator, 'clipboard',
            {value:{writeText:async text=>window.probeCopied=text}})""")
        for host in args.only:
            try:
                exercise(page,host,args.captures,args.profile)
            except Exception:
                page.screenshot(path=OUT / f'{host}-failure.png')
                print(page.locator('body').inner_text()[:700], flush=True)
                raise
    if issues:
        raise RuntimeError(issues[:4])


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    modes = ['game','light','rehearsal']
    cli.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    cli.add_argument('--only',nargs='+',choices=modes,default=modes)
    cli.add_argument('--captures',action='store_true')
    run(cli.parse_args())
