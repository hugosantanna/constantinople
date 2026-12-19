"""Check the courier author desk in isolated Chrome. No district or cast needed."""
import argparse
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect

from trial_cast import capture_argument
from views import WORK, browser_page


def review(page, args):
    page.set_default_timeout(9000)
    page.add_init_script("""Object.defineProperty(navigator, 'clipboard', {
        value: { writeText: async url => window.copied = url }
    })""")
    art = []
    page.on('request', lambda req: art.append(req.url) if '/assets/characters/' in req.url else None)
    find = page.locator

    def choose(id, value):
        find('#' + id).select_option(value)
        expect(find('#' + id)).to_be_focused()

    def endings(a, b):
        expect(find('#left article')).to_have_attribute('data-outcome', a)
        expect(find('#right article')).to_have_attribute('data-outcome', b)

    def layout(tag, full=False):
        page.evaluate('async()=>{await document.fonts.ready; await new Promise(requestAnimationFrame)}')
        gaps = page.evaluate("""() => {
            const ui=[...document.querySelectorAll('p,select,summary,button,h1,h2,blockquote,.receipt,a,main')].filter(e=>e.offsetWidth)
            return [document.documentElement.scrollWidth-innerWidth, ...ui.map(e=>e.scrollWidth-e.clientWidth)]
        }""")
        assert max(gaps) <= 2, (tag, max(gaps))
        if args.captures:
            page.screenshot(path=args.output / ('letters-' + tag + '.png'), full_page=full, animations='disabled')

    page.goto('/Story/table-lab.html?lang=en&path=hands.offer.turn.away.cords')
    find('#letters').click()
    endings('wake', 'third')
    layout('en')
    choose('i-plan', 'relay')
    choose('ii-to', 'irene')
    endings('wake', 'third')
    expect(find('#ii-practice')).to_have_count(0)
    choose('ending', 'name')
    expect(find('#i-plan')).to_have_value('decoy')
    expect(find('#i-plan option[value=relay]')).to_have_count(0)
    expect(find('#alt-decision option[value=knock]')).to_have_count(0)
    expect(find('.repaired')).to_have_count(2)
    endings('wake', 'mornings')
    find('#solve').focus()
    page.keyboard.press('Enter')
    endings('wake', 'third')
    expect(find('#ii-to')).to_have_value('well')
    expect(find('#alt-decision')).to_be_focused()
    find('#undo').click()
    endings('wake', 'mornings')
    find('#solve').click()
    choose('iii-to', 'irene')
    choose('iii-decision', 'share')
    expect(find('#iii-practice')).to_have_count(0)
    expect(find('.changed')).to_have_count(2)
    endings('chorus', 'third')
    find('#locale').click()
    expect(find('html')).to_have_attribute('lang', 'pt-BR')
    href = find('#alt-practice').get_attribute('href')
    assert parse_qs(urlparse(href).query) == dict(practice=['letter'], to=['well'], plan=['decoy'],
                                                   ending=['name'], round=['3'], lang=['pt'])
    find('#copy').click()
    url = page.evaluate('window.copied')
    assert url == page.url
    page.goto(url)
    endings('chorus', 'third')
    expect(find('#right article')).to_contain_text('Duas marcas juntas')
    layout('pt')
    for width, height in [(390, 844), (320, 640), (844, 390), (1440, 900)]:
        page.set_viewport_size(dict(width=width, height=height))
        page.evaluate('window.scrollTo(0, 0)')
        layout('pt-' + str(width), True)
    page.set_viewport_size(dict(width=390, height=844))
    find('#skip').click()
    expect(find('#proof')).to_be_focused()
    expect(find('#iii-to')).to_be_in_viewport()
    find('#alt-lines summary').click()
    expect(find('#alt-lines .transcript')).to_contain_text('Zoé')
    find('#locale').click()
    expect(find('#alt-lines .transcript')).to_contain_text('Later')
    layout('en-script', True)
    find('#bar .back').click()
    expect(find('body')).to_have_attribute('data-result', 'name')
    expect(find('#letters')).to_be_visible()
    page.goto('/Story/knock-lab.html?lang=pt&ending=__proto__&alt=unavailable')
    endings('wake', 'third')
    expect(find('#notice')).to_contain_text('válidas')
    assert not art and not page.evaluate('Object.keys(localStorage).length')
    print('All letter desk links, replay, controls, arithmetic and bilingual layouts checked.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    capture_argument(parser, WORK / 'Story' / 'QA' / 'KnockDesk')
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        review(page, args)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
