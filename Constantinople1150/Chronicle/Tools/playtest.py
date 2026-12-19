"""Play the browser game through visible controls, using an isolated profile."""
import argparse
from pathlib import Path
from views import browser_page, WORK

OUT = WORK / 'Chronicle' / 'Playtest'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width', type=int, default=1280)
    p.add_argument('--height', type=int, default=720)
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    p.add_argument('--lang', choices=['en', 'pt'], default='en')
    p.add_argument('--brief', action='store_true')
    args = p.parse_args()
    errors = []
    out = OUT / f'{args.width}-{args.lang}-{args.profile}'
    out.mkdir(parents=True, exist_ok=True)
    with browser_page(args.width, args.height, errors=errors) as page:
        page.set_default_timeout(15000)
        def ready(name, timeout=15000):
            page.locator(f'body[data-screen="{name}"]').wait_for(state='attached', timeout=timeout)
        def click(name):
            page.locator(f'[data-action="{name}"]:visible').first.click()
        def snap(name):
            page.evaluate('document.fonts.ready')
            page.evaluate("""Promise.all(document.getAnimations().filter(a => a.effect?.getTiming().iterations === 1)
                            .map(a => a.finished.catch(() => {})))""")
            page.wait_for_timeout(240)
            print(name, page.evaluate("""() => [document.body.dataset.screen,
                ...[...document.querySelectorAll('main, .page, .paper, .dialogue, .item-row, .tabs, .quest-link, .map-layout')]
                  .filter(n=>n.clientWidth && n.scrollWidth>n.clientWidth+2).map(n=>n.className)]"""), flush=True)
            page.screenshot(path=out / (name + '.png'), animations='disabled')
        def visit(site):
            page.keyboard.press('m')
            ready('map')
            click(site)
            click('visit')
            ready('play')
            page.keyboard.press('e')
        try:
            page.goto(f'/?inspect=1&profile={args.profile}&lang={args.lang}', wait_until='domcontentloaded')
            page.locator('[data-action="new"]').wait_for()
            snap('01-home')
            click('new')
            ready('origin')
            snap('02-origin')
            click('enter')
            ready('play', 60000)
            snap('03-walk')
            page.keyboard.press('f')
            page.locator('[data-action="interact"]:visible').wait_for(timeout=24000)
            page.wait_for_function('!window.chronicle.c.guide', timeout=14000)
            page.keyboard.press('e')
            ready('talk')
            page.wait_for_function("window.chronicle.stage.cast.actors.anna.elapsed >= 1.45")
            snap('04-anna')
            click('examine')
            ready('specimen')
            snap('05-loaf')
            page.keyboard.press('Escape')
            click('claims')
            click('listen')
            if page.evaluate('document.body.dataset.screen') == 'talk':
                page.keyboard.press('Escape')
            ready('play')
            page.keyboard.press('i')
            ready('pack')
            snap('06-pack')
            page.keyboard.press('k')
            ready('character')
            snap('07-skills')
            page.keyboard.press('j')
            ready('journal')
            snap('08-journal')
            page.keyboard.press('m')
            ready('map')
            click('irene')
            snap('09-map')
            click('visit')
            ready('play')
            page.keyboard.press('e')
            ready('talk')
            page.wait_for_function("window.chronicle.stage.cast.actors.irene.elapsed >= 1.45")
            snap('10-irene')
            page.keyboard.press('Escape')
            page.keyboard.press('F3')
            ready('dev')
            if page.evaluate('!!window.chronicle.stage.crowd'):
                toggle = page.locator('.dev-body input[type=checkbox]').first
                toggle.uncheck()
                page.wait_for_function('window.chronicle.stage.crowd.stats.visible === 0')
                toggle.check()
                page.wait_for_function('window.chronicle.stage.crowd.stats.visible > 0')
                assert page.evaluate('!window.chronicle.stage.crowd.errors.length')
            snap('11-dev')
            click('lighting')
            sky = page.locator('.dev-body select:has(option[value="coastal"])')
            for choice in ['coastal', 'district']:
                sky.select_option(choice)
                assert page.evaluate('window.chronicle.stage.lighting.atmosphere') == choice
            snap('12-light')
            page.locator('.portrait-light summary').click()
            page.locator('[data-material=amount]').fill('0.69')
            click('portrait-compare')
            assert page.evaluate('window.chronicle.stage.portraits.settings.amount') == 0
            click('portrait-compare')
            assert page.evaluate('window.chronicle.stage.portraits.settings.amount') == .69
            snap('12-materials')
            click('portrait-reset')
            page.locator('.portrait-light summary').click()
            click('compare')
            page.wait_for_function('window.chronicle.grade.active && !window.chronicle.grade.busy')
            snap('12-lens')
            page.keyboard.press('Escape')
            page.wait_for_function('!window.chronicle.grade.active')
            ready('dev')
            click('rules')
            snap('13-rules')
            page.keyboard.press('F3')
            ready('play')
            if not args.brief:
                visit('market')
                ready('shop')
                click('item-baton')
                click('buy')
                snap('14-trade')
                page.keyboard.press('Escape')
                visit('leon')
                ready('talk')
                snap('15-leon')
                click('spar')
                ready('offer')
                click('begin-bout')
                ready('play')
                page.keyboard.down('x')
                snap('16-duel')
                page.keyboard.up('x')
                page.keyboard.press('v')
                page.keyboard.press('c')
                snap('17-first')
                page.keyboard.press('Escape')
                ready('pause')
                click('yield')
                ready('result')
                page.wait_for_function('window.chronicle.stage.cast.concession.played')
                snap('18-result')
                click('after')
                ready('play')
            page.keyboard.press('Escape')
            ready('pause')
            click('leave')
            ready('home')
            page.reload(wait_until='domcontentloaded')
            click('continue')
            ready('play', 60000)
            snap('19-continue')
            print('Resume', page.evaluate("""() => {
              const {c, stage, archive} = window.chronicle
              return [c.game.build, c.story.history, c.game.coins, c.game.inventory, archive.latest, stage.district.stats.errors]
            }"""), flush=True)
        except Exception:
            page.screenshot(path=out / 'failure.png')
            print('Failed on', page.locator('body').inner_text()[:700], flush=True)
            raise
    if errors:
        raise RuntimeError(f'{len(errors)} page errors')


if __name__ == '__main__':
    main()
