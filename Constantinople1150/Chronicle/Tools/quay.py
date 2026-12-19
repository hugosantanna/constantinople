"""Drive all three quay leads through the real game controls and save slots.

Use --walk for a full length pursuit. Nothing is injected into the campaign.
The inspector reads distances and the local route so the test can steer with
mouse drag and W. The rendered district and Chrome are required.
"""
import argparse
from math import atan2, cos, hypot, sin
from time import monotonic

from journeys import STEPS, ENDINGS
from views import WORK, browser_page

OUT = WORK / 'Story' / 'QA'


def pursue(page, capture):
    points = page.evaluate("""() => {
        const c = window.chronicle.c
        const {legs, looks} = c.quay.walk.route
        const cart = legs.find(l => l.end === looks[0].length).to
        return [...c.ground.path(c.player, cart).slice(1),
            ...legs.filter(l => l.start >= looks[0].length).map(l => l.to)].map(p => [p.x, p.y])
    }""")
    assert points
    index, moving, seen = 0, False, set()
    start = monotonic()
    cx, cy = (d // 2 for d in page.viewport_size.values())
    try:
        while monotonic() - start < 230:
            state = page.evaluate("""() => {
                const {c, prefs} = window.chronicle
                const observation = c.quay.observe(c.player)
                if (!observation) return {result: c.quay.state}
                const {gap, cue} = observation
                return {x: c.player.x, y: c.player.y, a: c.view.a, t: c.quay.walk.live.time,
                    sensitivity: prefs.sensitivity, gap, cue}
            }""")
            if 'result' in state:
                assert state['result']['proof'] == 'heard', state
                assert 'turn' in seen and 'walk' in seen, seen
                return
            if state['cue'] not in seen:
                seen.add(state['cue'])
                print('Pursuit', state['cue'], round(state['t'], 1),
                      round(state['gap'], 1), 'm', flush=True)
                if state['cue'] in ('cross', 'warn', 'turn', 'walk'):
                    capture(state['cue'])
            x, y = state['x'], state['y']
            while index < len(points) - 1 and hypot(points[index][0] - x, points[index][1] - y) < .38:
                index += 1
            angle = atan2(points[index][1] - y, points[index][0] - x) - state['a']
            angle = atan2(sin(angle), cos(angle))
            dx = max(-cx + 5, min(cx - 5, angle / (.0035 * state['sensitivity'])))
            advance = state['t'] > 16 and abs(angle) < .23 and state['gap'] > (10.3 if moving else 10.9)
            if advance != moving:
                (page.keyboard.down if advance else page.keyboard.up)('w')
                moving = advance
            if abs(dx) > 9 and state['t'] > 13:
                page.mouse.move(cx, cy)
                page.mouse.down()
                page.mouse.move(cx + dx, cy)
                page.mouse.up()
            page.wait_for_timeout(65)
        raise TimeoutError('No conclusion on the route to the stalls')
    finally:
        if moving:
            page.keyboard.up('w')


def run(args):
    errors = []
    OUT.mkdir(parents=True, exist_ok=True)
    with browser_page(args.width, args.height, errors=errors) as page:
        page.set_default_timeout(16000)
        key = page.keyboard.press

        def ready(screen, timeout=15000):
            page.locator(f'body[data-screen="{screen}"]').wait_for(state='attached', timeout=timeout)

        def click(action):
            page.locator(f'[data-action="{action}"]:visible').first.click()

        def capture(title):
            if args.captures or title == 'failure':
                page.screenshot(path=OUT / f'quay-{args.lang}-{title}.png', animations='disabled')

        def visit(place):
            ready('play')
            key('m')
            ready('map')
            click(place)
            click('visit')
            ready('play')
            key('e')
            ready('talk')
            assert page.evaluate('window.chronicle.speaker.id') == place

        def reload():
            page.reload(wait_until='domcontentloaded')
            click('continue')
            ready('play', 90000)

        def chapter():
            return page.evaluate("""() => {
                const {c, slot} = window.chronicle
                return {ending: c.status.ending?.id, state: c.quay.state, result: c.quay.outcome?.id,
                    claims: c.quay.claims(), coins: c.game.coins, xp: c.game.xp, goals: c.goals, slot}
            }""")

        def check_pursuit():
            click('shadow')
            ready('play')
            key('f')
            page.locator('.quay-meter:visible').wait_for()
            capture('meter')
            key('j')
            ready('journal')
            now = page.evaluate('window.chronicle.c.quay.walk.live.time')
            page.wait_for_timeout(250)
            assert now == page.evaluate('window.chronicle.c.quay.walk.live.time')
            capture('paused')
            click('quay-resume')
            ready('play')
            key('m')
            ready('map')
            assert page.locator('[data-action="visit"]:visible').count() == 0
            click('quay-stop')
            ready('play')
            assert chapter()['state']['failure'] == 'lost'
            visit('milion')
            click('repeat')
            ready('play')
            page.wait_for_function('window.chronicle.c.quay.walk.live.time >= 1')
            key('Escape')
            ready('pause')
            reload()
            state = chapter()['state']
            assert state['phase'] == 'shadow' and state['rounds'] == 2, state
            assert page.evaluate('window.chronicle.c.quay.walk.live.time >= 1')
            if args.walk:
                pursue(page, capture)
                ready('play')
                capture('heard')
            else:
                key('e')
                ready('journal')
                click('quay-stop')
                visit('milion')
                click('copy')
                click('wage')

        try:
            page.goto(f'/?inspect=1&profile={args.profile}&lang={args.lang}', wait_until='domcontentloaded')
            for slot, ending in enumerate([args.only] if args.only else ENDINGS):
                print('Quay', args.lang, ending, flush=True)
                click('new')
                ready('origin')
                click('runner')
                click('enter')
                ready('play', 90000)
                for place, words in STEPS + ENDINGS[ending]:
                    visit(place)
                    for choice in words.split():
                        ready('talk')
                        click(choice)
                    if page.evaluate('document.body.dataset.screen') == 'talk':
                        key('Escape')
                ready('ending')
                click('explore')
                ready('play')
                before = chapter()
                assert before['goals'] == [place] and before['ending'] == ending, before
                key('e')
                ready('talk')
                capture(ending + '-offer')
                click('decide' if ending == 'thumb' else 'investigate')
                if ending != 'thumb':
                    visit('milion')
                    page.wait_for_function('window.chronicle.stage.cast.actors.stranger.object.visible')
                    capture(ending + '-signal')
                if ending == 'witness':
                    click('copy')
                    click('berth')
                    click('letter')
                    capture('hint')
                    click('wage')
                if ending == 'thread':
                    check_pursuit()
                if ending != 'thumb':
                    ready('play')
                    visit(place)
                ready('talk')
                capture(ending + '-settle')
                decision = {'thumb': 'relief', 'thread': 'round', 'witness': 'call'}[ending]
                click(decision)
                ready('talk')
                capture(ending + '-result')
                key('Escape')
                ready('play')
                key('j')
                ready('journal')
                capture(ending + '-journal')
                key('Escape')
                ready('play')
                after = chapter()
                assert after['slot'] == slot and after['ending'] == ending and after['result'] == decision, after
                assert len(after['claims']) == 1 and after['goals'] == ['well'], after
                assert page.evaluate("window.chronicle.c.lead.chapter === 'basket'")
                xp = 16 if ending == 'thumb' else 28 if ending == 'thread' and args.walk else 24
                assert after['xp'] == before['xp'] + xp and after['coins'] == before['coins'] - int(ending == 'thumb')
                reload()
                assert chapter() == after, after
                key('e')
                ready('talk')
                assert page.evaluate("""() => {
                    const a = window.chronicle
                    return document.body.innerText.includes(a.l(a.c.quay.outcome.echo))
                }""")
                assert not page.evaluate('window.chronicle.stage.district.stats.errors')
                print('Verified', after['claims'][0], xp, 'XP', flush=True)
                key('Escape')
                ready('play')
                key('Escape')
                ready('pause')
                click('leave')
                ready('home')
        except Exception:
            capture('failure')
            print(page.locator('body').inner_text()[:640], flush=True)
            raise
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    parser.add_argument('--lang', choices=['en', 'pt'], default='en')
    parser.add_argument('--only', choices=list(ENDINGS))
    parser.add_argument('--walk', action='store_true', help='Follow the clerk on foot in the thread lead')
    parser.add_argument('--captures', action='store_true', help='Save QA frames to Work/Story/QA')
    run(parser.parse_args())
