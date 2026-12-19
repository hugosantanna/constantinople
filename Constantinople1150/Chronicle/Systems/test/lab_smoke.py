"""Exercise the local sparring yard in headless Chrome using Python Playwright."""
import argparse
import json
import sys
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

CHRONICLE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CHRONICLE))
import serve


def ready(page):
    expect(page.locator('#outcomes')).to_have_attribute('aria-busy', 'false', timeout=15000)
    expect(page.locator('#field')).to_have_attribute('aria-busy', 'false')
    expect(page.locator('#seeds button:enabled')).to_have_count(24)
    expect(page.locator('#trace rect').first).to_be_visible()
    page.evaluate('document.fonts.ready')


def check_layout(page, name, screenshots):
    ready(page)
    overflow = page.evaluate("""() => [...document.querySelectorAll(
       'html, .panel, .scroll, .transport, .score, .mast .wrap, #lessons button, .field-test dl > div')]
       .filter(e => e.scrollWidth > e.clientWidth + 1)
       .map(e => [e.id || e.className || e.tagName, e.clientWidth, e.scrollWidth])""")
    assert not overflow, (name, overflow)
    if screenshots:
        destination = CHRONICLE.parents[1] / 'Work' / 'Systems' / (name + '.png')
        destination.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(destination), full_page=True)


def set_file(page, data):
    page.locator('#file').set_input_files({
        'name': 'balance.json', 'mimeType': 'application/json', 'buffer': data,
    })


def exercise_lessons(page, screenshots):
    loc = page.locator
    original = loc('#scores').inner_text()
    expect(loc('#branches')).to_be_hidden()
    expect(loc('#clear-talent')).to_be_disabled()
    expect(loc('#metric-sprint')).to_have_text('43.9 m')
    loc('#cargo').check()
    ready(page)
    expect(loc('#kit-values')).to_contain_text('14 loaves')
    expect(loc('#metric-sprint')).to_have_text('34.2 m')
    loc('#lesson-road').click()
    expect(loc('#branches')).to_be_visible()
    expect(loc('#specialties button:visible')).to_have_count(2)
    loc('#lesson-relay').click()
    ready(page)
    expect(loc('#lesson-road')).to_have_attribute('aria-pressed', 'true')
    expect(loc('#lesson-relay')).to_have_attribute('aria-pressed', 'true')
    expect(loc('#lesson-summary')).to_contain_text('0.30 s')
    expect(loc('#metric-sprint')).to_have_text('54.4 m')
    expect(loc('#metric-regain')).to_have_text('2.52 s')
    loc('#pin-baseline').click()
    expect(loc('#pinned')).to_contain_text('Relay pace')
    loc('#lesson-slip').click()
    ready(page)
    # The 14-loaf pack also increases the cost of a step and a block.
    expect(loc('#metric-refund')).to_have_text('19')
    expect(loc('#metric-blockCost')).to_have_text('19')
    expect(loc('#prior-sprint')).to_have_text('Pinned 54.4 m')
    expect(loc('#prior-regain')).to_have_text('Pinned 2.52 s')
    expect(loc('#prior-carried')).to_have_count(0)
    loc('#lesson-yard').click()
    expect(loc('#lesson-slip')).to_be_hidden()
    loc('#lesson-riposte').click()
    loc('#pick-strategy').select_option('quick')
    ready(page)
    expect(loc('#metric-returns')).to_have_text('31 / 40')
    assert float(loc('#metric-quickCounters').inner_text()) > 0
    expect(loc('#metric-heavyCounters')).to_have_text('0.00')
    loc('#cargo').uncheck()
    loc('#lesson-bench').click()
    loc('#lesson-grip').click()
    ready(page)
    expect(loc('#metric-parryTime')).to_have_text('120 ms')
    expect(loc('#metric-quotes')).to_have_text('5 / 4')
    expect(loc('#prior-carried')).to_have_text('Pinned 8.05 / 8.20 kg')
    loc('.lesson-jump a[href="#field"]').click()
    assert page.url.endswith('#field')
    loc('#field-lesson').click()
    assert page.url.endswith('#lessons')
    check_layout(page, 'training', screenshots)
    loc('#restore').click()
    ready(page)
    expect(loc('#cargo')).to_be_checked()
    expect(loc('#lesson-relay')).to_have_attribute('aria-pressed', 'true')
    expect(loc('#field-lesson')).to_have_text('Relay pace')
    expect(loc('#field small')).to_have_count(0)
    loc('#clear').click()
    loc('#clear-talent').click()
    loc('#cargo').uncheck()
    ready(page)
    expect(loc('#field-lesson')).to_have_text('No lessons')
    expect(loc('#branches')).to_be_hidden()
    assert loc('#scores').inner_text() == original


def exercise(page, screenshots):
    loc = page.locator
    check_layout(page, 'desktop', screenshots)
    exercise_lessons(page, screenshots)
    ids = loc('[id]').evaluate_all('nodes => nodes.map(n => n.id)')
    assert len(ids) == len(set(ids)), 'Duplicate control or symbol ID'
    original = loc('#scores').inner_text()
    expect(loc('#scores b').first).to_have_text(str(loc('#seeds .won').count()))
    expect(loc('#pair')).to_have_text('Courier vs Leon')
    expect(loc('#pin-baseline')).to_be_enabled()
    loc('#pin-baseline').click()
    expect(loc('#seed')).to_be_disabled()
    loc('#pick-build').select_option('porter')
    expect(loc('#pick-weapon')).to_have_value('baton')
    loc('#pick-meal').select_option('bread')
    loc('#pick-strategy').select_option('counter')
    loc('#range-damage').press('ArrowRight')
    expect(loc('#number-damage')).to_have_value('1.05')
    loc('#number-enemySpeed').fill('1.4')
    loc('#number-enemySpeed').press('Tab')
    ready(page)
    expect(loc('#pair')).to_have_text('Porter vs Leon')
    expect(loc('#scores .delta')).to_have_count(3)
    expect(loc('#changed')).to_contain_text('2 / 12')
    assert loc('#scores').inner_text() != original
    loc('#language').click()
    ready(page)
    expect(loc('html')).to_have_attribute('lang', 'pt-BR')
    expect(loc('#pair')).to_have_text('Carregador × Leão')
    expect(loc('#number-enemySpeed')).to_have_value('1.4')
    loc('#seeds button').nth(9).click()
    expect(loc('#trace-seed')).to_contain_text('Duelo 10')
    loc('#next').click()
    first = float(loc('#seek').input_value())
    assert first > 0
    loc('#next').click()
    assert float(loc('#seek').input_value()) > first
    loc('#previous').click()
    assert float(loc('#seek').input_value()) == first
    loc('#log button').last.click()
    expect(loc('#log tr').last).to_have_class('active')
    loc('#seek').press('Home')
    expect(loc('#seek')).to_have_value('0')
    loc('#speed').select_option('2')
    loc('#toggle').click()
    page.wait_for_function("Number(document.getElementById('seek').value) > 0")
    loc('#toggle').click()
    expect(loc('#toggle')).to_have_attribute('aria-label', 'Reproduzir')
    loc('#trace').click()
    position = loc('#seek').evaluate('el => Number(el.value) / Number(el.max)')
    assert .48 < position < .52
    page.set_viewport_size({'width': 1280, 'height': 720})
    page.evaluate('scrollTo(0, 0)')
    check_layout(page, 'laptop', screenshots)
    assert loc('#toggle').bounding_box()['y'] < 688
    with page.expect_download() as download:
        loc('#export-patch').click()
    assert download.value.suggested_filename == 'chronicle-balance.json'
    raw = download.value.path().read_bytes()
    data = json.loads(raw)
    assert len(data) == 12 and data['enemySpeed'] == 1.4 and data['damage'] == 1.05
    loc('#restore').click()
    ready(page)
    expect(loc('#number-enemySpeed')).to_have_value('1')
    loc('#clear').click()
    expect(loc('#seed')).to_be_enabled()
    loc('#language').click()
    ready(page)
    assert loc('#scores').inner_text() == original
    loc('#seed').fill('999999')
    loc('#seed').press('Enter')
    loc('#seed').press('Tab')
    ready(page)
    expect(loc('#trace-seed')).to_contain_text('999999')
    # Reject malformed, oversized and partially valid patches without mutating
    # controls. Reset between cases so an old notice cannot mask a failure.
    for bad in [b'{', b'{"damage":2,"unknown":1}', b'{"enemyHealth":0}', b'{}' + b' ' * 16384]:
        set_file(page, raw)
        expect(loc('#notice')).to_contain_text('Tuning loaded')
        ready(page)
        set_file(page, bad)
        expect(loc('#notice.problem')).to_be_visible()
        expect(loc('#number-damage')).to_have_value('1.05')
        expect(loc('#number-enemySpeed')).to_have_value('1.4')
    set_file(page, b'\xef\xbb\xbf{"damage":0.5}')
    ready(page)
    expect(loc('#number-damage')).to_have_value('0.5')
    expect(loc('#number-enemySpeed')).to_have_value('1')
    loc('#reset').click()
    ready(page)
    expect(loc('#number-damage')).to_have_value('1')
    expect(loc('#changed')).to_have_text('Default settings')
    page.reload()
    ready(page)
    expect(loc('#seed')).to_have_value('1150')
    loc('#lesson-bench').click()
    loc('#lesson-ration').click()
    loc('#cargo').check()
    loc('#language').click()
    ready(page)
    expect(loc('#field-lesson')).to_have_text('Refeição na medida')
    expect(loc('#metric-recovery')).to_have_text('16,8')
    expect(loc('#kit-values')).to_contain_text('14 pães')
    loc('#pick-meal').select_option('bread')
    ready(page)
    assert float(loc('#metric-recovery').inner_text().replace(',', '.')) > 22
    for width in [1111, 1024, 920, 821, 820, 760, 581, 580, 390, 320]:
        page.set_viewport_size({'width': width, 'height': 844})
        check_layout(page, 'width-' + str(width), screenshots and width in {920, 390, 320})
    loc('#pin-baseline').click()
    loc('#pick-encounter').select_option('master')
    loc('#pick-strategy').select_option('guard')
    loc('#pick-weapon').select_option('sword')
    loc('#pick-accessory').select_option('wraps')
    loc('#pick-armor').select_option('quilted')
    loc('#lesson-road').click()
    loc('#lesson-slip').click()
    check_layout(page, 'compact', screenshots)
    expect(loc('#prior-recovery')).to_contain_text('Referência')


def run(url, channel, screenshots):
    errors = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel, headless=True)
        context = browser.new_context(viewport={'width': 1440, 'height': 1000})

        def check_request(route):
            if route.request.url.startswith(url):
                route.continue_()
            else:
                errors.append('External request ' + route.request.url)
                route.abort()

        context.route('**/*', check_request)
        page = context.new_page()
        page.set_default_timeout(10000)
        page.on('pageerror', lambda problem: errors.append(str(problem)))
        page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
        page.goto(url + 'Systems/lab.html')
        exercise(page, screenshots)
        page.add_init_script('window.Worker = undefined')
        page.goto(url + 'Systems/lab.html?lang=pt')
        ready(page)
        expect(page.locator('#pair')).to_have_text('Mensageiro × Leão')
        page.locator('#lesson-yard').click()
        page.locator('#lesson-drive').click()
        ready(page)
        expect(page.locator('#metric-returns')).to_have_text('19 / 61')
        context.close()
        browser.close()
    assert not errors, errors
    print('Passed sparring yard checks for lessons, cargo, controls, replay, JSON, fallback and layouts at 320–1440 px.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--channel', default='chrome', help='Installed Chromium channel, e.g. chrome or msedge')
    parser.add_argument('--screenshots', action='store_true', help='Write previews under Work/Systems')
    args = parser.parse_args()
    with serve.server() as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            run(f'http://127.0.0.1:{server.server_port}/', args.channel, args.screenshots)
        finally:
            server.shutdown()
            thread.join()


if __name__ == '__main__':
    main()
