"""Try the six city notes through the real district UI in a disposable browser.

Requires a prepared district. Only assertions use inspection state. Movement,
language changes, reading, answers and saving all use visible game controls.
"""
import argparse

from playwright.sync_api import expect

from views import browser_page, WORK

QUESTIONS = [
    ('note_loaf', 2), ('note_arch', 3), ('note_scales', 1),
    ('note_dice', 2), ('note_loom', 3), ('note_cords', 1)
]
OUT = WORK / 'Story' / 'QA'


def check(page, args):
    page.set_default_timeout(15000)
    press = page.keyboard.press
    book = page.locator('[data-chronicle-margins]')
    dialog = book.locator('dialog')

    def ready(screen, timeout=15000):
        page.locator(f'body[data-screen="{screen}"]').wait_for(state='attached', timeout=timeout)

    def action(key):
        return page.locator(f'[data-action="{key}"]:visible').first

    def shot(name):
        page.evaluate('document.fonts.ready')
        page.wait_for_timeout(180)
        bad = page.evaluate("""() => [...document.querySelectorAll(
            '#interface, .page, .journal-layout, .map-layout, .interactions, .route-actions, .map-modes'
        )].filter(el => el.clientWidth && el.scrollWidth > el.clientWidth + 2).map(el => el.className || el.id)""")
        assert not bad, (name, bad)
        if args.captures:
            page.screenshot(path=OUT / f'city-{args.lang}-{name}.png', animations='disabled')

    def close(screen):
        press('Escape')
        expect(dialog).to_be_hidden()
        ready(screen)

    def saved():
        return page.evaluate("""() => {
            const app = window.chronicle
            const state = JSON.parse(app.archive.contents(app.slot))
            return [state.notes.found, state.observation, state.story.history.length, state.game.xp]
        }""")

    page.goto(f'/?inspect=1&profile={args.profile}&lang={args.lang}', wait_until='domcontentloaded')
    if args.touch:
        action('settings').click()
        ready('settings')
        for name in (['Show touch controls', 'Large text'] if args.lang == 'en' else
                     ['Mostrar controles de toque', 'Texto grande']):
            page.get_by_role('checkbox', name=name).check()
        press('Escape')
        ready('home')
    action('new').click()
    action('enter').click()
    ready('play', 90000)
    press('v')
    # Out on the road R opens the notebook. A modal must consume shortcuts
    # and leave the clock stopped, even if the user opened it from the street.
    press('r')
    expect(dialog).to_be_visible()
    before = page.evaluate('[chronicle.c.time, chronicle.lang]')
    press('p')
    press('j')
    press('m')
    shot('road')
    assert page.evaluate('[chronicle.c.time, chronicle.lang]') == before
    close('play')
    expect(page.locator('#district')).to_be_focused()

    press('j')
    ready('journal')
    shot('journal')
    action('notes').click()
    close('journal')
    expect(action('notes')).to_be_focused()
    press('r')
    book.locator('[data-note="note_loaf"]').click()
    expect(book.locator('[data-answer]')).to_have_count(0)
    book.locator('[data-map]').click()
    ready('map')
    expect(action('map-notes')).to_have_attribute('aria-pressed', 'true')
    action('map-places').click()
    expect(page.locator('[data-action="note_loaf"]')).to_have_count(0)
    expect(action('anna')).to_be_visible()
    action('map-notes').click()
    expect(page.locator('.destinations button')).to_have_count(6)
    expect(action('note_loaf')).to_have_class('destination chosen')
    shot('from-clue')

    for i, (key, answer) in enumerate(QUESTIONS):
        if i:
            press('m')
            ready('map')
            action('map-notes').click()
            action(key).click()
            if i == 1:
                press('p')
                expect(action(key)).to_have_class('destination chosen')
            if i == 4:
                page.set_viewport_size({'width': 390, 'height': 844})
                shot('phone-map')
                page.set_viewport_size({'width': 1280, 'height': 720})
            action('visit').click()
        else:
            action('follow').click()
        ready('play')
        page.wait_for_function('!chronicle.c.guide', timeout=45000)
        expect(action('study')).to_be_visible()
        assert page.evaluate("""key => {
            const c = chronicle.c, m = c.observation
            return m?.id === key && c.target === m && Math.hypot(c.player.x - m.x, c.player.y - m.y) < .08
                && Math.abs(c.view.a - m.a) < .001 && Math.abs(c.view.pitch - m.pitch) < .001
                && !c.sites[key] && !m.found
        }""", key), key
        if i == 2:
            # The money changer's balance is close to a delivery interaction.
            # A separate key must still open the delivery, with no note reward.
            expect(action('interact')).to_be_visible()
            press('e')
            ready('errand')
            press('Escape')
            ready('play')
            assert saved()[1] == key
            if args.touch:
                page.reload(wait_until='domcontentloaded')
                action('continue').click()
                ready('play', 90000)
                press('p')
                assert page.evaluate('chronicle.c.observation.id') == key
            page.set_viewport_size({'width': 320 if args.touch else 390, 'height': 640 if args.touch else 844})
            shot('phone-interactions')
            if args.touch:
                stick = page.locator('.stick').bounding_box()
                for control in ('interact', 'study'):
                    bounds = action(control).bounding_box()
                    assert bounds['x'] >= stick['x'] + stick['width'], (control, bounds, stick)
                action('study').click()
                expect(dialog).to_be_visible()
                shot('phone-study')
                close('play')
            page.set_viewport_size({'width': 1280, 'height': 720})
        if args.captures:
            page.wait_for_function('!chronicle.stage.district.stats.loading', timeout=25000)
        shot(key)
        if i % 2:
            action('study').click()
        else:
            press('r')
        expect(book.locator('[data-answer]')).to_have_count(3)
        expect(dialog).to_have_attribute('lang', 'pt-BR' if (args.lang == 'pt') != bool(i) else 'en')
        press(str(1 + answer % 3))
        expect(book.locator('.feedback')).to_be_visible()
        assert page.evaluate('chronicle.notes.found') == i
        press(str(answer))
        expect(book.locator('.progress')).to_have_text(f'{i+1} / 6')
        expect(book.locator('.complete')).to_have_count(int(i == len(QUESTIONS) - 1))
        expect(book.locator('a')).to_have_count(0)
        if i % 2:
            expect(book.locator('.joined')).to_be_visible()
            shot('pair-' + str(i))
        assert saved() == [[name for name, _ in QUESTIONS[:i+1]], None, 0, 0]
        close('play')
        expect(page.locator('#district')).to_be_focused()
        expect(page.locator('[data-action="study"]')).to_be_hidden()
        assert page.evaluate('chronicle.c.target.id') == 'anna'
        print('Verified', key, flush=True)

    page.reload(wait_until='domcontentloaded')
    action('continue').click()
    ready('play', 90000)
    press('r')
    expect(book.locator('.finding')).to_be_visible()
    expect(book.locator('.complete')).to_be_visible()
    close('play')
    press('j')
    ready('journal')
    expect(action('notes')).to_contain_text('6 / 6')
    action('notes').click()
    expect(book.locator('.reflection')).to_have_count(3)
    expect(book.locator('.complete')).to_be_attached()
    book.locator('.complete').scroll_into_view_if_needed()
    shot('reloaded')
    close('journal')
    press('Escape')
    ready('play')
    press('Escape')
    ready('pause')
    action('leave').click()
    ready('home')
    expect(book).to_have_count(0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', default='en', choices=['en', 'pt'])
    parser.add_argument('--profile', default='light', choices=['light', 'high', 'study'])
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--touch', action='store_true', help='Enable large text and touch controls, then reload during a detour.')
    args = parser.parse_args()
    if args.captures:
        OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1280, 720, errors=errors) as page:
        try:
            check(page, args)
        except Exception:
            if args.captures:
                page.screenshot(path=OUT / 'city-failure.png')
            raise
    assert not errors, errors
    print('City notes passed in the district. Checked map, walk, visits, six studies and a full reload.')


if __name__ == '__main__':
    main()
