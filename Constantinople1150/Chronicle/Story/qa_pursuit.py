"""Check the 2D pursuit rehearsal against the prepared district in a fresh browser."""

import argparse
import json
from pathlib import Path
import sys

from playwright.sync_api import expect

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'Tools'))
from views import browser_page, WORK  # noqa: E402

OUT = WORK / 'Story' / 'QA'


def exercise(page, captures):
    page.set_default_timeout(12000)
    loc = page.locator

    def idle():
        expect(loc('#rehearsal')).to_have_attribute('aria-busy', 'false', timeout=18000)
        expect(loc('#loading')).to_be_hidden()
        expect(loc('#saveRun')).to_be_enabled()

    def shot(name):
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(60)
        if captures:
            OUT.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=OUT / f'pursuit-{name}.png', full_page=True, animations='disabled')
        overflow = page.evaluate("""() => Array.from(document.querySelectorAll(
            'body, #desk, #rehearsal, #model, #legend, #timeline, .turns, #settings, #approach, #plot'
        )).filter(el => el.scrollWidth > el.clientWidth + 2).map(el => el.id || el.tagName)""")
        assert not overflow, (name, overflow)

    def result(walker, expected):
        expect(loc('#case-' + walker)).to_have_attribute('data-outcome', expected)

    page.goto('/Story/editor.html?lang=pt', wait_until='networkidle')
    launch = loc('#pursuit')
    expect(launch).to_be_visible()
    expect(launch).to_have_attribute('target', '_blank')
    href = launch.get_attribute('href')
    assert href.endswith('pursuit-lab.html?lang=pt')
    page.goto(launch.evaluate('a => a.href'))
    idle()
    expect(loc('html')).to_have_attribute('lang', 'pt-BR')
    result('steady', 'heard')
    result('close', 'caught')
    result('late', 'lost')
    shot('pt')
    loc('#locale').click()
    expect(loc('html')).to_have_attribute('lang', 'en')
    loc('#case-close').click()
    expect(loc('#case-close')).to_have_attribute('aria-pressed', 'true')
    expect(loc('#gap')).to_have_value('6')
    expect(loc('#turn-2')).to_be_disabled()
    shot('close')
    loc('#endRun').click()
    expect(loc('#cue')).to_have_text('Spotted')
    loc('#case-steady').click()
    expect(loc('#gap')).to_have_value('10.8')
    loc('#turn-1').click()
    shot('arch')
    loc('#survey').focus()
    page.keyboard.press('ArrowUp')
    expect(loc('#pinStatus')).to_contain_text('m')
    page.keyboard.press('Escape')
    expect(loc('#pinStatus')).to_have_count(0)
    loc('#survey').click()
    expect(loc('#pinStatus')).to_be_visible()
    shot('probe')
    loc('#probe button').click()
    loc('#speed').click()
    loc('#playRun').click()
    start = float(loc('#scrub').input_value())
    page.wait_for_timeout(350)
    loc('#playRun').click()
    assert float(loc('#scrub').input_value()) > start
    loc('#gap').fill('14')
    idle()
    result('test', 'heard')
    loc('#beyondCover').fill('14')
    idle()
    result('test', 'lost')
    loc('#endRun').click()
    expect(loc('#clock')).to_have_text('52.4 s')
    shot('old-corner')
    with page.expect_download() as collect:
        loc('#saveRun').click()
    payload = collect.value.path().read_bytes()
    parsed = json.loads(payload)
    assert parsed['stride']['gap'] == 14 and parsed['tuning']['beyondCover'] == 14
    loc('#resetRun').click()
    idle()
    result('test', 'heard')
    file = {'name': 'test.json', 'mimeType': 'application/json', 'buffer': b'{"version": 3}'}
    loc('#tuningFile').set_input_files(file)
    expect(loc('#alert')).to_have_class('error')
    file['buffer'] = payload
    loc('#tuningFile').set_input_files(file)
    expect(loc('#alert')).to_contain_text('Settings loaded')
    idle()
    result('test', 'lost')
    loc('#resetRun').click()
    idle()
    loc('#turn-2').click()
    loc('#locale').click()
    for width, height in [(390, 844), (320, 640), (768, 1024), (1024, 600), (1440, 900), (1920, 1080)]:
        page.set_viewport_size({'width': width, 'height': height})
        if width <= 390:
            assert loc('#model').bounding_box()['y'] < loc('#approach').bounding_box()['y']
            loc('#sections a[href="#settings"]').click()
            expect(loc('#pace')).to_be_in_viewport()
            loc('#sections a[href="#model"]').click()
            expect(loc('#survey')).to_be_in_viewport()
            page.evaluate('window.scrollTo(0, 0)')
        shot(str(width))
    page.route('**/assets/district/district.json', lambda route: route.fulfill(json={}))
    page.reload()
    expect(loc('#loading')).to_contain_text('Prepare o distrito')
    expect(loc('#saveRun')).to_be_disabled()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true', help='Save review frames to Work/Story/QA')
    args = parser.parse_args()
    errors = []
    with browser_page(1280, 720, errors=errors) as active:
        try:
            exercise(active, args.captures)
        except Exception:
            print(active.locator('body').inner_text()[:760], flush=True)
            if args.captures:
                OUT.mkdir(parents=True, exist_ok=True)
                active.screenshot(path=OUT / 'pursuit-failure.png', full_page=True)
            raise
    if errors:
        raise RuntimeError(errors)
    print('Pursuit rehearsal passed. Timing, visibility probe, comparison, import, export and layouts checked.')
