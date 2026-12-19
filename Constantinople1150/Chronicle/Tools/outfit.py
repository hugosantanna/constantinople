"""Fit one owned outfit, cancel another, change colour and reload in Chrome."""
import argparse
from views import browser_page, WORK


def run(test):
    out = WORK / 'Chronicle' / 'Dressing' / test.lang
    out.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1350, 790, errors=errors) as p:
        p.set_default_timeout(17000)

        def click(key):
            p.locator(f'[data-action="{key}"]:visible').first.click()

        def state(name):
            p.locator(f'body[data-screen="{name}"]').wait_for(state='attached', timeout=65000)

        def select(slot, value):
            p.locator(f'select[data-slot="{slot}"]').select_option(value)

        def shot(name):
            p.wait_for_timeout(320)
            p.screenshot(path=out / f'{name}.png', animations='disabled')
            bad = p.evaluate("""() => [...document.querySelectorAll(
                'main,.dressing-layout,.fitting-panel,.fitting-stats,.cloth-samples,.turntable')].filter(n =>
                 n.scrollWidth > n.clientWidth+2).map(n=>n.className)""")
            assert not bad, bad

        def inspect():
            return p.evaluate("""() => {
              const {c,stage} = window.chronicle
              const {actors:{player},arms} = stage.cast
              return {gear:c.game.equipment, shade:c.cloth, money:c.game.coins,
                     visible:player.wearing, arms:arms?.wearing, mobs:stage.crowd.stats.errors}
            }""")

        p.goto(f'/?inspect=1&lang={test.lang}&profile={test.profile}', wait_until='domcontentloaded')
        try:
            click('new')
            click('enter')
            state('play')
            before = inspect()
            p.keyboard.press('k')
            click('wardrobe')
            state('wardrobe')
            click('cloth-plum')
            click('turn')
            shot('preview')
            assert inspect() == before
            p.keyboard.press('Escape')
            state('character')
            p.keyboard.press('Escape')
            state('play')
            assert inspect() == before
            p.keyboard.press('m')
            click('market')
            click('visit')
            state('play')
            p.keyboard.press('e')
            state('shop')
            click('item-wraps')
            click('examine')
            state('specimen')
            shot('merchant')
            assert p.evaluate('!!window.chronicle.display.wearer')
            assert inspect()['money'] == before['money']
            p.keyboard.press('Escape')
            state('shop')
            click('buy')
            p.keyboard.press('Escape')
            state('play')
            assert inspect()['money'] < before['money']
            # In this private test profile only, add the other garments to
            # exercise combinations that normally require a second job.
            assert p.evaluate("""window.chronicle.c.action({type:'grant',
              items:{sash:1,quilted:1,baton:1},key:'check-outfit'}).ok""")
            fitted = p.evaluate("window.chronicle.stage.cast.library.loaded.has('quilted')")
            if test.require_gear:
                assert fitted, 'Rebuild the active cast with matching fittings'
            p.keyboard.press('i')
            state('pack')
            click('wardrobe')
            state('wardrobe')
            select('weapon', 'baton')
            select('armor', 'quilted')
            select('accessory', 'sash')
            click('cloth-indigo')
            click('front')
            shot('vest')
            if fitted:
                assert p.evaluate('window.chronicle.display.wearer.wearing') == ['quilted', 'sash_quilted']
            assert inspect()['shade'] == 'original'
            click('revert')
            assert p.locator('select[data-slot="weapon"]').input_value() == 'staff'
            assert p.locator('[data-action="wear"]').is_disabled()
            select('armor', 'quilted')
            select('accessory', 'wraps')
            click('cloth-cypress')
            for angle in ['front', 'side', 'turn']:
                click(angle)
                shot(angle)
                framing = p.evaluate("""() => {
                    const d = window.chronicle.display
                    const ndc = d.outline.map(v=>v.clone().project(d.camera))
                    return Math.max(...ndc.map(v=>Math.max(Math.abs(v.x),Math.abs(v.y))))
                }""")
                assert framing < .99, framing
            for w,h in [(820,720), (390,844), (320,568)]:
                p.set_viewport_size(dict(width=w, height=h))
                shot(f'layout-{w}')
            click('wear')
            state('pack')
            p.keyboard.press('Escape')
            state('play')
            p.wait_for_timeout(220)
            after = inspect()
            assert after['shade'] == 'cypress' and after['gear']['accessory'] == 'wraps'
            if fitted:
                assert after['visible'] == ['quilted', 'wraps'] and after['arms'] == ['wraps_view'], after
            p.set_viewport_size(dict(width=1350, height=790))
            p.keyboard.press('v')
            p.keyboard.press('q')
            shot('sleeves')
            toast = p.locator('#announcer').bounding_box()
            use = p.locator('[data-action="interact"]').bounding_box()
            if toast and use:
                assert toast['y']+toast['height'] <= use['y'], (toast, use)
            p.reload(wait_until='domcontentloaded')
            click('continue')
            state('play')
            assert inspect() == after
            print('Worn after reload', after, flush=True)
        except Exception:
            p.screenshot(path=out / 'failure.png')
            raise
    assert not errors, errors[:2]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    parser.add_argument('--lang', choices=['en', 'pt'], default='en')
    parser.add_argument('--require-gear', action='store_true')
    run(parser.parse_args())
