"""Rehearse both versions of The Second Handle with an isolated stereo sink."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect
from loom_sound import OFFLINE
from views import WORK, browser_page


def study(page, output=None):
    # The existing loom probe supplies an OfflineAudioContext instead of a device.
    page.add_init_script(OFFLINE)
    page.set_default_timeout(5500)
    fetched = []
    page.on('request', lambda request: fetched.append(request.url))
    loc = page.locator

    def answer(path):
        for step in path.split():
            loc(f'[data-answer="{step}"]').click()

    def shot(label):
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), label
        if output:
            page.evaluate('document.fonts.ready')
            page.screenshot(path=output / (label + '.png'), full_page=True)

    def scrub(cue, seconds):
        loc(f'[data-cue="{cue}"]').click()
        loc('#clock').evaluate("""(slider,time) => {
            slider.value = time
            slider.dispatchEvent(new Event('input'))
        }""", seconds)

    page.goto('/Story/water-lab.html?lang=en&ending=name')
    expect(loc('#dialogue')).to_contain_text('Martha')
    shot('opening')
    expect(loc('#practice')).to_have_attribute('href', '/?practice=water&at=lift&ending=third&lang=en')
    page.keyboard.press('1')
    expect(loc('#dialogue')).to_contain_text('portico')
    answer('follow tap right')
    expect(loc('#dialogue')).to_contain_text('basin stays dry')
    scrub('right', 1.45)
    expect(loc('#caption')).to_contain_text('stays dry')
    assert loc('#puddle').get_attribute('opacity') == '0'
    answer('leave test left')
    expect(loc('#dialogue')).to_contain_text('already lost the washhouse run')
    scrub('left', 1.69)
    expect(loc('#caption')).to_contain_text('Three drops')
    expect(loc('#drops path').last).to_have_attribute('opacity', '1')
    assert float(loc('#puddle').get_attribute('opacity')) > 0
    shot('proof')
    url = page.url
    page.reload()
    expect(loc('#dialogue')).to_contain_text('already lost the washhouse run')
    assert page.url == url
    answer('buy')
    expect(loc('#dialogue')).to_contain_text('Turn it over')
    loc('#turn-cup').click()
    expect(loc('#foot')).to_have_attribute('opacity', '1')
    answer('account')
    expect(loc('#dialogue')).to_contain_text('little blue fish')
    expect(loc('#stats')).to_contain_text('Coins · 0')
    shot('fish')
    loc('#back').click()
    loc('#back').click()
    expect(loc('#stats')).to_contain_text('Coins · 1')
    answer('repair account')
    expect(loc('#dialogue')).to_contain_text('witness at the spout')
    loc('#jump').select_option('return')
    expect(loc('#dialogue')).to_contain_text('third journey')
    assert page.evaluate('loomProbe.contexts') == 0
    assert not any(url.endswith('water-voice.mjs') for url in fetched)
    assert page.evaluate('localStorage.length') == 0

    page.emulate_media(reduced_motion='reduce')
    page.set_viewport_size(dict(width=320, height=740))
    page.goto('/Story/water-lab.html?lang=pt&ending=pail&letter=supper&coin=0&steps=ask.follow.look.left.buy')
    expect(loc('#practice')).to_have_attribute('href', '/?practice=water&at=lift&ending=supper&lang=pt')
    expect(loc('html')).to_have_attribute('lang', 'pt-BR')
    expect(loc('#dialogue')).to_contain_text('mulher do balde')
    expect(loc('[data-answer=buy]')).to_be_disabled()
    shot('empty-pt')
    answer('carry fill')
    scrub('pour', 1.89)
    expect(loc('#caption')).to_contain_text('Água fresca')
    assert float(loc('#cup-level').get_attribute('y')) < -36
    answer('give')
    expect(loc('#dialogue')).to_contain_text('Até amanhã')
    shot('carry-pt')
    loc('#edit-label').click()
    loc('#line-id').select_option('settlements.carry.close')
    loc('#edit-pt').focus()
    page.keyboard.press('1')
    expect(loc('#dialogue')).to_contain_text('Até amanhã')
    loc('#edit-pt').fill('Leve um abraço. <em>Volte amanhã.</em>')
    page.get_by_role('button', name='Aplicar par').click()
    expect(loc('#dialogue blockquote')).to_contain_text('Leve um abraço. <em>')
    assert loc('#dialogue em').count() == 0
    shot('editor-pt')
    with page.expect_download() as saved:
        page.get_by_role('button', name='Exportar JSON').click()
    payload = saved.value.path().read_bytes()
    data = json.loads(payload)
    assert data['format'] == 'water.lines.1' and len(data['lines']) == 73
    assert data['lines']['settlements.carry.close']['pt'].startswith('Leve')
    page.get_by_role('button', name='Restaurar fala').click()
    expect(loc('#dialogue blockquote')).not_to_contain_text('Leve um abraço.')

    def load(contents):
        loc('#draft-file').set_input_files(dict(name='test.json', mimeType='application/json', buffer=contents))

    load(b'{"coins":7}')
    expect(loc('#edit-state')).to_contain_text('Confira')
    load(payload)
    expect(loc('#dialogue blockquote')).to_contain_text('Leve um abraço.')
    assert page.evaluate('localStorage.length') == 0
    page.set_viewport_size(dict(width=1024, height=768))
    loc('#jump').select_option('proof')
    scrub('look', 1.2)
    expect(loc('#caption')).to_contain_text('alça direita')
    shot('lab-pt')
    scrub('tap', 1.23)
    loc('#listen').click()
    page.wait_for_function('loomProbe.starts.length===1')
    peak, duration, count = page.evaluate('loomRender()')
    assert .035 < peak <= .08 and count == 2 and duration == 1, peak
    loc('#listen').click()
    scrub('tap', .36)
    expect(loc('#caption')).to_contain_text('Esquerda')
    assert page.evaluate('loomProbe.starts.length') == 1
    assert all(urlsplit(url).hostname in (None, '127.0.0.1') for url in fetched)
    print(f'EN/PT, all four terms, empty purse, cutaway, text roundtrip, stereo peak {peak:.4f}.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--output', type=Path, default=WORK / 'Story' / 'QA' / 'Water')
    args = parser.parse_args()
    if args.captures:
        args.output.mkdir(parents=True, exist_ok=True)
    notices = []
    with browser_page(1440, 900, software=True, errors=notices) as browser:
        study(browser, args.output if args.captures else None)
    assert not notices, notices
