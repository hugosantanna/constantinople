"""Exercise The Empty Basket in fresh Chrome slots, or inspect its illustrated choices.

Normal play uses the published controls. The inspection hook reads the state
and the navigation path for a mouse-and-keyboard walk to the quiet side of
the well. --plates exercises the art without a district or game save.
"""
import argparse
from math import atan2, cos, hypot, sin
from time import monotonic

from playwright.sync_api import expect

from journeys import ENDINGS, STEPS
from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page

OUT = WORK / 'Story' / 'QA'


def plates(page, capture):
    page.route('**/Story/sample.html', lambda r: r.fulfill(content_type='text/html', body="""
        <!doctype html><html lang="en"><meta charset="utf-8"><title>Basket</title>
        <link rel="stylesheet" href="/Story/editor.css">
        <style>body{display:block;height:auto}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(410px,100%),1fr));
        gap:1rem;padding:1rem}svg{background:#0d2022}</style><main></main></html>"""))
    page.goto('/Story/sample.html')
    page.evaluate("""async () => {
        const {basketArt} = await import('/Story/basket-art.mjs')
        window.review = (lang) => {
            const panel = document.querySelector('main')
            panel.replaceChildren()
            for (const art of ['basket', 'marked', ...Array.from({length: 4}, (_, seam) =>
              ({type: 'grip', seam, tucked: seam === 0, move: 'roll'})),
              {type:'board', today: 1, move:'add'}, {type:'board', today: 2, move:'back'}]) {
                panel.append(basketArt({node:'basket.sample', art}, lang))
            }
        }
    }""")
    for locale, width, height in [('en', 1280, 720), ('pt', 390, 844), ('pt', 320, 640)]:
        page.set_viewport_size({'width': width, 'height': height})
        page.emulate_media(reduced_motion='reduce' if width == 320 else 'no-preference')
        page.evaluate('lang => window.review(lang)', locale)
        page.wait_for_timeout(310)
        expect(page.get_by_role('img')).to_have_count(8)
        expect(page.locator('animateTransform')).to_have_count(0 if width == 320 else 6)
        failures = page.evaluate("""() => Array.from(document.querySelectorAll('svg')).filter(s => {
            const bounds = s.getBoundingClientRect()
            const bad = Array.from(s.querySelectorAll('text,path,circle')).some(node => {
                const b = node.getBoundingClientRect()
                return b.left < bounds.left || b.right > bounds.right ||
                    b.top < bounds.top || b.bottom > bounds.bottom
            })
            return bad || !s.getAttribute('aria-label') || s.getBoundingClientRect().right > innerWidth
        }).map(s => s.getAttribute('aria-label'))""")
        assert not failures, (locale, width, failures)
        capture('plates-' + str(width), full=True)
    print('Basket plates passed. English, Portuguese, mobile and reduced motion.', flush=True)


def approach_well(page):
    points = page.evaluate("""() => {
        const {c} = window.chronicle
        const well = c.sites.well
        const at = c.ground.nearest(well.x + 1.4, well.y - .7, .15)
        return c.ground.path(c.player, at).slice(1).map(p => [p.x, p.y])
    }""")
    cx = page.viewport_size['width'] // 2
    cy = page.viewport_size['height'] // 2
    start, index, moving = monotonic(), 0, False
    try:
        while monotonic() - start < 75:
            x, y, facing, sensitivity = page.evaluate("""() => {
                const {c,prefs} = window.chronicle
                return [c.player.x, c.player.y, c.view.a, prefs.sensitivity]
            }""")
            while hypot(points[index][0] - x, points[index][1] - y) < .29:
                index += 1
                if index == len(points):
                    return
            angle = atan2(points[index][1] - y, points[index][0] - x) - facing
            angle = atan2(sin(angle), cos(angle))
            dx = max(-cx + 5, min(cx - 5, angle / (.0035 * sensitivity)))
            advance = abs(angle) < .21
            if advance != moving:
                (page.keyboard.down if advance else page.keyboard.up)('w')
                moving = advance
            if abs(dx) > 9:
                page.mouse.move(cx, cy)
                page.mouse.down()
                page.mouse.move(cx + dx, cy)
                page.mouse.up()
            page.wait_for_timeout(48)
        raise TimeoutError('Could not reach the far side of the well')
    finally:
        if moving:
            page.keyboard.up('w')

def play(page, args, capture):
    key, locate = page.keyboard.press, page.locator

    def ready(screen, timeout=16000):
        locate(f'body[data-screen="{screen}"]').wait_for(state='attached', timeout=timeout)

    def click(action):
        locate(f'[data-action="{action}"]:visible').first.click()

    def speak(place):
        ready('play')
        key('e')
        ready('talk')
        assert page.evaluate('window.chronicle.speaker.id') == place, place

    def visit(place):
        ready('play')
        key('m')
        ready('map')
        click(place)
        click('visit')
        speak(place)

    def guide(place):
        ready('play')
        key('f')
        if place in ('scale', 'well'):
            held(3 if place == 'scale' else 0, place == 'well', body=True)
            capture('loaded-walk' if place == 'scale' else 'empty-walk')
        page.wait_for_function(
            'id => !window.chronicle.c.guide && window.chronicle.c.nearby()?.id === id',
            arg=place, timeout=65000)
        speak(place)

    def state():
        return page.evaluate("""() => {
            const {c, slot} = window.chronicle
            return {ending:c.story.ending, quay:c.quay.outcome.id, chapter:c.basket.state,
                claims:c.game.claimed.filter(k => k.startsWith('district.basket.')),
                xp:c.game.xp, coins:c.game.coins, level:c.game.level, slot}
        }""")

    def resume():
        page.reload(wait_until='domcontentloaded')
        click('continue')
        ready('play', 90000)

    def art():
        plate = locate('.basket-art svg, svg.basket-plate').first
        expect(plate).to_be_visible()
        assert plate.get_attribute('aria-label')
        assert plate.evaluate('e => e.getBoundingClientRect().right <= innerWidth')

    def held(count, marked, body=False):
        page.wait_for_function("""([count, marked, body]) => {
            const {cast, first} = window.chronicle.stage
            // At the bakery wall the lens retracts into first person. Old
            // packs have no view carry take. Exercise the world pose again
            // on the street, regardless of which pack is installed.
            if (body && first) return false
            if (first && !cast.handCarry.available) return !cast.showHands && !cast.carrier.visible
            const carrier = first ? cast.handCarry : cast.carrier
            return carrier.visible && carrier.prop?.object.visible &&
                carrier.prop.bread.filter(o => o.visible).length === count &&
                carrier.prop.mark.visible === marked
        }""", arg=[count, marked, body])

    def begin(case):
        ending = 'thumb' if case == 'board' else 'thread'
        click('new')
        ready('origin')
        click('runner')
        click('enter')
        ready('play', 90000)
        for place, words in STEPS + ENDINGS[ending]:
            visit(place)
            for action in words.split():
                ready('talk')
                click(action)
            if page.evaluate('document.body.dataset.screen') == 'talk':
                key('Escape')
        ready('ending')
        click('explore')
        speak(place)
        if case == 'board':
            click('decide')
            click('relief')
        else:
            click('investigate')
            visit('milion')
            click('copy')
            click('wage')
            visit('leon')
            click('round')
        ready('talk')
        key('Escape')
        ready('play')
        before = state()
        assert before['chapter']['phase'] == 'offer' and not before['claims']
        visit('well')
        art()
        capture(case + '-offer')
        click('terms')
        return before

    def board():
        click('board')
        click('ask')
        assert state()['chapter']['hint'] == 'free'
        click('add')
        click('add')
        art()
        capture('board-two')
        resume()
        assert state()['chapter']['today'] == 2
        speak('well')
        click('ask')
        click('pair')
        return 'pair'

    def carry(case):
        click('carry')
        visit('anna')
        click('help')
        ready('play')
        page.wait_for_function('window.chronicle.c.basket.active')
        held(3, False)
        expect(locate('.basket-watch:visible, #trail:visible').first).to_be_visible()
        capture('show')
        key('m')
        ready('map')
        visit_button = locate('[data-action="visit"]:visible').first
        assert not visit_button.count() or not visit_button.is_enabled()
        key('Escape')
        ready('play')
        guide('scale')
        page.wait_for_function('!window.chronicle.stage.cast.carrier.visible')
        assert state()['chapter']['witness'] == 'seller'
        click('pottery')
        ready('errand')
        key('Escape')
        ready('play')
        speak('scale')
        art()
        click('test')
        assert state()['chapter']['hint'] == 'raised'
        capture('raised')
        click('roll')
        click('roll')
        click('test')
        assert state()['chapter']['hint'] == 'loose'
        click('tuck')
        capture('tucked')
        resume()
        assert state()['chapter']['tucked']
        speak('scale')
        click('test')
        capture('knot')
        click('keep')
        ready('play')
        held(0, True)
        capture('empty')
        if case == 'private':
            approach_well(page)
            speak('well')
        else:
            guide('well')
        now = state()['chapter']
        assert now['diverted'] == 'guest', now
        assert now['seen'] == ('cook' if case == 'public' else None), now
        capture(case + '-return')
        click('hand')
        capture(case + '-offerings')
        decision = 'circle' if case == 'public' else 'six'
        click(decision)
        return decision

    page.goto(f'/?inspect=1&profile={args.profile}&lang={args.lang}', wait_until='domcontentloaded')
    for slot, case in enumerate([args.only] if args.only else ['board', 'public', 'private']):
        print('Basket', case, args.lang, flush=True)
        before = begin(case)
        result = board() if case == 'board' else carry(case)
        ready('talk')
        capture(case + '-end')
        key('Escape')
        ready('play')
        key('j')
        ready('journal')
        capture(case + '-journal')
        key('Escape')
        ready('play')
        after = state()
        assert after['chapter']['decision'] == result and len(after['claims']) == 1, after
        assert after['slot'] == slot and after['ending'] == before['ending'] and after['quay'] == before['quay']
        assert after['xp'] == before['xp'] + (20 if case == 'board' else 24)
        assert after['coins'] == before['coins'] + int(case != 'board')
        resume()
        assert after == state()
        speak('well')
        assert page.evaluate("""() => {
            const {c, l} = window.chronicle
            return document.body.innerText.includes(l(c.basket.echo('well')))
        }""")
        assert not page.evaluate('window.chronicle.stage.district.stats.errors')
        print('Verified', after['claims'][0], flush=True)
        key('Escape')
        ready('play')
        key('Escape')
        ready('pause')
        click('leave')
        ready('home')


def run(args):
    errors = []
    out = getattr(args, 'output', OUT)
    out.mkdir(parents=True, exist_ok=True)
    with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
        page.set_default_timeout(16000)

        def capture(name, full=False):
            if args.captures or name == 'failure':
                page.wait_for_timeout(250)
                page.screenshot(path=out / f'basket-{args.lang}-{name}.png',
                                full_page=full, animations='disabled')

        try:
            if args.plates:
                plates(page, capture)
            else:
                play(page, args, capture)
        except Exception:
            capture('failure')
            print(page.locator('body').inner_text()[:700], flush=True)
            raise
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--plates', action='store_true', help='Review standalone art instead of playing')
    parser.add_argument('--only', choices=['board', 'public', 'private'])
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--lang', choices=['en', 'pt'], default='en')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    parser.add_argument('--captures', action='store_true')
    cast_argument(parser)
    capture_argument(parser, OUT)
    run(parser.parse_args())
