"""Walk through the visible game interface, resolve each ending and reload it.

Uses an ephemeral Chrome profile and local service. The inspection flag lets
assertions read state. All movement, trades and decisions use visible controls.
"""
import argparse
from pathlib import Path

from views import browser_page, WORK

OUT = WORK / 'Chronicle' / 'Journeys'
STEPS = [
    ('anna', 'claims listen'),
    ('irene', 'stitches sister silence pledge'),
    ('leon', 'hear fray thanks'),
    ('anna', 'divide well'),
    ('well', 'bread read count receive')
]
ENDINGS = {
    'thumb': [('milion', 'thirteen leave'), ('irene', 'finish')],
    'thread': [('milion', 'thirteen proof reply'), ('leon', 'hire')],
    'witness': [('milion', 'thirteen witness say'), ('anna', 'finish')]
}


def run(args):
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, args.height, errors=errors) as page:
        page.set_default_timeout(16000)

        def ready(screen, timeout=15000):
            page.locator(f'body[data-screen="{screen}"]').wait_for(state='attached', timeout=timeout)

        def click(action):
            page.locator(f'[data-action="{action}"]:visible').first.click()

        def current():
            return page.evaluate('document.body.dataset.screen')

        def capture(title):
            page.wait_for_timeout(150)
            page.screenshot(path=OUT / f'{args.lang}-{title}.png', animations='disabled')

        def visit(place, screen='talk'):
            ready('play')
            page.keyboard.press('m')
            ready('map')
            click(place)
            click('visit')
            ready('play')
            page.keyboard.press('e')
            ready(screen)
            assert page.evaluate('window.chronicle.speaker.id') == place

        def close():
            page.keyboard.press('Escape')
            ready('pause')
            click('leave')
            ready('home')

        def commission():
            visit('potter', 'errand')
            click('accept')
            visit('scale', 'errand')
            capture('basket')
            for move in ['cup_left','cup_left','bowl_right','bowl_right']:
                click(move)
            assert page.evaluate('window.chronicle.packing') == 12
            capture('balance')
            click('pack')
            visit('table', 'errand')
            click('sash')
            assert page.evaluate('window.chronicle.c.game.inventory.sash === 1')
            capture('sash')
            if current() == 'errand':
                page.keyboard.press('Escape')
            ready('play')
            print('Delivery complete', flush=True)

        def check(ending, slot):
            observed = page.evaluate("""() => {
                const a = window.chronicle
                return [a.c.status.ending?.id, a.slot, a.c.story.history.length, a.c.game.level,
                  a.c.game.coins, a.c.game.inventory.sash || 0, a.stage.district.stats.errors]
            }""")
            assert observed[0] == ending and observed[1] == slot, observed
            assert observed[5] == int(slot == 0) and not observed[6], observed
            print('Verified', observed, flush=True)

        try:
            if args.steady:
                page.emulate_media(reduced_motion='reduce')
            page.goto(f'/?inspect=1&profile={args.profile}&lang={args.lang}', wait_until='domcontentloaded')
            for slot, (ending, steps) in enumerate(ENDINGS.items()):
                click('new')
                ready('origin')
                click('runner')
                click('enter')
                ready('play', 90000)
                if slot == 0:
                    commission()
                for index, (person, choices) in enumerate(STEPS + steps):
                    visit(person)
                    print(ending, person, choices, flush=True)
                    for choice in choices.split():
                        ready('talk')
                        if slot == 0 and choice in ('sister', 'silence', 'read', 'count', 'receive', 'thirteen', 'leave'):
                            if choice in ('read', 'count'):
                                page.wait_for_function('window.chronicle.stage.cast.actors.zoe.elapsed >= 1.2')
                            if choice == 'receive':
                                page.wait_for_function('window.chronicle.stage.cast.actors.zoe.elapsed >= 4.25')
                                assert page.evaluate('window.chronicle.stage.cast.actors.zoe.cord?.visible')
                                focus = page.evaluate("""() => {
                                  const {camera,cast} = window.chronicle.stage
                                  const tablet = cast.actors.zoe.prop
                                  const p = camera.position.clone().setFromMatrixPosition(tablet.matrixWorld).project(camera)
                                  return [(1+p.x)/2, (1-p.y)/2, p.z]
                                }""")
                                assert 0 < focus[2] < 1, focus
                                if args.width <= args.height:
                                    assert .27 < focus[0] < .73 and .14 < focus[1] < .38, focus
                                else:
                                    assert .12 < focus[0] < .45 and .26 < focus[1] < .74, focus
                            capture('choice-' + choice)
                        if slot == 1 and choice == 'reply':
                            page.wait_for_function('window.chronicle.stage.cast.actors.stranger.elapsed >= 1.1')
                            assert page.evaluate("window.chronicle.stage.cast.actors.stranger.current === 'show_tape'")
                            capture('choice-proof')
                        click(choice)
                    if current() == 'talk':
                        page.keyboard.press('Escape')
                    if slot == 0 and index == 2:
                        page.reload(wait_until='domcontentloaded')
                        click('continue')
                        ready('play', 90000)
                ready('ending')
                check(ending, slot)
                capture('end-' + ending)
                click('explore')
                ready('play')
                page.wait_for_function('!window.chronicle.stage.cast.actors.stranger.object.visible')
                close()
            click('new')
            ready('slots')
            click('slot-0')
            ready('replace')
            page.keyboard.press('Escape')
            ready('slots')
            page.keyboard.press('Escape')
            ready('home')
            page.reload(wait_until='domcontentloaded')
            for slot, ending in enumerate(ENDINGS):
                click('slots')
                ready('slots')
                if slot == 0:
                    capture('slots')
                click('slot-' + str(slot))
                ready('play', 90000)
                check(ending, slot)
                close()
        except Exception:
            capture('failure')
            print('Screen', current(), page.locator('body').inner_text()[:550], flush=True)
            raise
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width', type=int, default=1152)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    parser.add_argument('--lang', choices=['en','pt'], default='en')
    parser.add_argument('--steady', action='store_true', help='Verify reduced camera motion')
    run(parser.parse_args())
