"""Play The Overturned Table through visible controls in fresh local Chrome slots.

The inspection hook only reads live state. Every branch starts with the first
day at the bakery. Use --only quiet for a short noncombat smoke test.
"""
import argparse
from math import atan2, cos, sin
from time import monotonic

from playwright.sync_api import expect

from basket import approach_well
from journeys import ENDINGS, STEPS
from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page

# A prior bargain and final decision for each route. Batches use up to three
# empty slots in a temporary Chrome profile. No saves or actors are injected.
CASES = {
    'quiet': ('trial', 'hired'),
    'pair': ('pair', 'knots'),
    'reload': ('water', 'pail'),
    'broken': ('trial', 'escort'),
    'caught': ('circle', 'cords'),
    'named': ('trial', 'name'),
    'lost': ('six', 'oven'),
    'cloak': ('trial', 'cords'),
    'withdraw': ('pair', 'knots'),
    'release': ('water', 'pail'),
    'restart': ('trial', 'escort'),
}


class Walk:
    def __init__(self, page, args, locale):
        self.page = page
        self.args = args
        self.lang = locale
        self.title = 'The Overturned Table' if self.lang == 'en' else 'A banca virada'
        self.key = page.keyboard.press
        self.find = page.locator
        self.case = 'startup'

    def wait(self, name, timeout=20000):
        self.find(f'body[data-screen="{name}"]').wait_for(state='attached', timeout=timeout)

    def screen(self):
        return self.page.evaluate('document.body.dataset.screen')

    def click(self, choices):
        for key in choices.split():
            self.find(f'[data-action="{key}"]:visible').first.click()

    def capture(self, name):
        if self.args.captures or name == 'failure':
            path = self.args.output / f'table-{self.lang}-{self.case}-{name}.png'
            self.page.screenshot(path=path, animations='disabled')

    def speak(self, person):
        self.wait('play')
        self.key('e')
        self.wait('talk')
        assert self.page.evaluate('window.chronicle.speaker.id') == person, person

    def visit(self, person):
        self.wait('play')
        self.key('m')
        self.wait('map')
        self.click(person + ' visit')
        self.speak(person)

    def follow(self, person):
        self.wait('play')
        self.key('f')
        self.page.wait_for_function(
            'id => !window.chronicle.c.guide && window.chronicle.c.nearby()?.id === id',
            arg=person, timeout=65000)
        self.speak(person)

    def reach(self, person):
        """A result may present its witness directly or leave them in reach."""
        if self.screen() != 'talk':
            self.wait('play')
            if self.page.evaluate('window.chronicle.c.nearby()?.id') == person:
                self.speak(person)
            else:
                self.follow(person)
        assert self.page.evaluate('window.chronicle.speaker.id') == person, person

    def resume(self):
        seen = self.state()
        self.page.reload(wait_until='domcontentloaded')
        self.click('slots')
        self.wait('slots')
        slot = 'slot-' + str(seen['slot'])
        label = self.find(f'[data-action="{slot}"] .slot-story')
        expect(label).to_contain_text(self.title + ' · ')
        assert label.evaluate('e => e.scrollWidth - e.clientWidth') <= 1, label.inner_text()
        self.capture('slot-' + seen['chapter']['phase'])
        self.click(slot)
        self.wait('play', 90000)

    def state(self):
        return self.page.evaluate("""() => {
            const {c, slot} = window.chronicle
            return { slot, ending:c.story.ending, quay:c.quay.outcome.id, basket:c.basket.outcome.id,
                chapter:c.table.state, outcome:c.table.outcome, xp:c.game.xp, coins:c.game.coins,
                claims:c.game.claimed.filter(k => k.startsWith('district.table.')) }
        }""")

    def check_line(self, actor, motion=None):
        self.wait('talk')
        hold = 1.9 if self.args.captures and motion in ('show_purse', 'return_purse', 'rub_coin') else .4
        self.page.wait_for_function("""([id, required, hold]) => {
            const a = window.chronicle
            const role = a.stage.cast.actors[id]
            return a.speaker.id === id && a.dialogue?.node.startsWith('table.') &&
                ((!role && !required) || (role?.object.visible && role.elapsed > hold))
        }""", arg=[actor, self.args.require_cast or actor == 'leon', hold])
        facts = self.page.evaluate(r"""() => {
            const {dialogue:d, speaker, stage, l} = window.chronicle
            const skin = stage.cast.actors[speaker.id]
            const text = document.body.innerText.replace(/\s+/g, ' ')
            return { id:speaker.id, present:!!skin, node:d.node, motion:d.gesture, clip:skin?.current,
              dish:stage.cast.library.loaded.has('coin_bowl'), prop:skin?.equipped,
              text:text.includes(l(d.text).replace(/\s+/g, ' ')),
              overflow:document.documentElement.scrollWidth - innerWidth,
              offers:d.choices.every(choice => text.includes(l(choice.text).replace(/\s+/g, ' '))) }
        }""")
        assert facts['text'] and facts['offers'] and facts['overflow'] <= 2, facts
        if self.args.require_cast or actor == 'leon':
            assert facts['present'], facts
        if motion:
            assert facts['motion'] == motion, facts
        if self.args.require_cast and motion in ('show_purse', 'return_purse', 'rub_coin'):
            assert facts['clip'] == motion, facts
        if actor=='leon' and facts['dish'] and not facts['node'].startswith('table.done'):
            assert facts['prop']=='coin_bowl',facts
            assert facts['clip']==('point_bowl' if motion=='point' else 'hold_bowl'),facts
        return facts

    def basket(self, favor):
        carried = favor in ('circle', 'six')
        end = 'thread' if carried else 'thumb'
        self.click('new runner enter')
        self.wait('play', 90000)
        for place, words in STEPS + ENDINGS[end]:
            self.visit(place)
            self.click(words)
            if self.screen() == 'talk':
                self.key('Escape')
        self.wait('ending')
        self.click('explore')
        self.speak(place)
        if carried:
            self.click('investigate')
            self.visit('milion')
            self.click('copy wage')
            self.visit('leon')
            self.click('round')
        else:
            self.click('decide relief')
        self.key('Escape')
        self.visit('well')
        self.click('terms')
        if carried:
            self.click('carry')
            self.visit('anna')
            self.click('help')
            self.follow('scale')
            self.click('test guide keep')
            self.wait('play')
            if favor == 'six':
                approach_well(self.page)
                self.speak('well')
            else:
                self.follow('well')
            self.click('hand ' + favor)
        else:
            self.click('board add')
            if favor == 'pair':
                self.click('add')
            self.click('ask ' + favor)
        self.wait('talk')
        self.key('Escape')
        self.wait('play')
        assert self.page.evaluate('window.chronicle.c.basket.outcome.id') == favor

    def opening(self):
        self.visit('changer')
        self.check_line('changer', 'point')
        self.capture('opening')
        self.click('witness')
        self.check_line('changer', 'show_purse')
        self.capture('witness')

    def encounter(self, mode, passive):
        self.page.wait_for_function('kind => window.chronicle.c.encounter?.type === kind', arg=mode)
        meter = self.find('.exchange-meter')
        expect(meter).to_be_visible(timeout=2200)
        expect(meter.locator('[aria-live="polite"]')).not_to_be_empty(timeout=1800)
        assert meter.evaluate('e => e.scrollWidth - e.clientWidth') <= 1
        if mode == 'chase':
            # Her name is the stake. Someone who loses sight of the runner
            # must not learn it from the instructions.
            assert 'maria' not in meter.inner_text().lower(), meter.inner_text()
        if self.args.require_cast:
            self.page.wait_for_function("""id => {
                const { c, stage } = window.chronicle
                return c.table.active && !c.game.duel && stage.cast.actors[id]?.object.visible
            }""", arg='petros' if mode == 'rush' else 'maria', timeout=3000)
        if self.args.captures and passive:
            self.page.wait_for_function('time => window.chronicle.c.encounter?.elapsed > time',
                                        arg=1.4 if mode == 'rush' else 2.2, timeout=6000)
            self.capture(mode)

    def withdraw(self):
        self.key('Escape')
        self.wait('pause')
        expect(self.find('.pause-page')).to_contain_text(self.title + ' · ')
        watch = 'window.chronicle.c.encounter.elapsed'
        before = self.page.evaluate(watch)
        self.page.wait_for_timeout(350)
        assert self.page.evaluate(watch) == before
        self.capture('paused')
        self.click('withdraw')
        self.page.wait_for_function('!window.chronicle.c.table.active')

    def rush(self, expected):
        self.click('step')
        self.encounter('rush', self.case == 'broken')
        if self.case == 'reload':
            self.resume()
            assert self.state()['chapter']['phase'] == 'offer'
            assert self.page.evaluate('!window.chronicle.c.encounter')
            self.reach('changer')
            self.check_line('changer', 'point')
            self.capture('restored')
            self.click('hands')
            return
        if expected == 'withdraw':
            self.withdraw()
        elif expected == 'held':
            self.intervene('rush')
        self.page.wait_for_function('!window.chronicle.c.table.active', timeout=45000)
        assert self.state()['chapter']['stand'] == expected, self.state()

    def pursuit(self, expected):
        self.reach('leon')
        self.check_line('leon', 'point')
        self.click('chase')
        self.encounter('chase', self.case == 'lost')
        if expected == 'restart':
            self.resume()
            assert self.state()['chapter']['phase'] == 'held'
            self.reach('leon')
            self.check_line('leon', 'point')
            self.capture('restored')
            self.click('stay')
            assert self.state()['chapter']['chase'] is None
            return
        if expected == 'withdraw':
            self.withdraw()
        elif expected == 'caught':
            self.intervene('chase')
        self.page.wait_for_function('!window.chronicle.c.table.active', timeout=45000)
        assert self.state()['chapter']['chase'] == expected, self.state()

    def backward(self):
        """Keep watching the bowl so Menas has to offer his cloak."""
        cx = self.args.width // 2
        cy = self.args.height // 2
        moving = False
        try:
            deadline = monotonic() + 45
            while monotonic() < deadline:
                end, angle, scale = self.page.evaluate("""() => {
                    const {c, prefs} = window.chronicle
                    const at = c.sites.changer
                    const heading = Math.atan2(c.player.y - at.y, c.player.x - at.x)
                    return [c.nearby()?.id === 'changer', heading - c.view.a, prefs.sensitivity]
                }""")
                if end:
                    return
                delta = atan2(sin(angle), cos(angle))
                dx = max(-cx + 5, min(cx - 5, delta / (.0035 * scale)))
                if abs(dx) > 10:
                    self.page.mouse.move(cx, cy)
                    self.page.mouse.down()
                    self.page.mouse.move(cx + dx, cy)
                    self.page.mouse.up()
                if abs(delta) < .24 and not moving:
                    self.page.keyboard.down('s')
                    moving = True
                self.page.wait_for_timeout(55)
            raise TimeoutError('Could not approach Menas with the bowl in view')
        finally:
            if moving:
                self.page.keyboard.up('s')

    def quiet(self):
        self.click('hands')
        self.reach('leon')
        self.check_line('leon', 'inspect')
        self.capture('holding')
        self.click('offer')
        self.check_line('leon', 'interact')
        self.click('turn')
        self.wait('play')
        assert self.page.evaluate('window.chronicle.c.table.blind')
        expect(self.find('.bowl-cue')).to_be_visible()
        assert self.page.evaluate("""() => {
            const cast=chronicle.stage.cast
            const a=cast.actors.leon
            return !cast.library.loaded.has('coin_bowl') ||
                (a.equipped==='coin_bowl' && a.pouch?.visible && !cast.dish.object?.visible)
        }""")
        self.capture('handoff')
        self.key('m')
        self.wait('map')
        visit = self.find('[data-action=visit]:visible').first
        assert not visit.count() or not visit.is_enabled()
        self.key('Escape')
        self.wait('play')
        if self.case == 'cloak':
            self.backward()
            self.speak('changer')
            self.check_line('changer', 'point')
            self.capture('cloak')
            self.click('cloak')
        else:
            self.follow('changer')
        self.check_line('changer', 'rub_coin')
        assert self.state()['chapter']['screen'] == ('cloak' if self.case == 'cloak' else 'turned')
        assert self.page.evaluate("""() => {
            const cast=chronicle.stage.cast
            const lid=cast.dish.object
            return !cast.library.loaded.has('coin_bowl') ||
                (lid?.visible && !lid.getObjectByName('loose_coins').visible)
        }""")
        self.capture('returned')

    def settlement(self, ident, before):
        assert self.page.evaluate("window.chronicle.c.lead?.chapter === 'table'")
        self.click(ident)
        self.wait('talk')
        self.capture('settled')
        after = self.state()
        received = after['outcome']
        assert received['id'] == ident, after
        assert len(after['claims']) == 1, after
        for key in ['slot', 'ending', 'quay', 'basket']:
            assert after[key] == before[key], after
        xp = 34 if received['chase'] == 'caught' else 32 if received['stand'] == 'held' else 30
        fee = 1 if ident == 'name' else -1 if ident == 'escort' else 0
        assert after['xp'] == before['xp'] + xp and after['coins'] == before['coins'] + fee
        assert self.page.evaluate("""() => {
            const a = window.chronicle
            return document.body.innerText.includes(a.l(a.dialogue.text)) &&
                a.l(a.dialogue.text) !== a.l(a.c.table.outcome.text)
        }""")
        self.key('Escape')
        self.wait('play')
        expect(self.find('.exchange-meter')).not_to_be_visible()
        expect(self.find('.bowl-cue')).not_to_be_visible()
        self.key('j')
        self.wait('journal')
        expect(self.find('body')).to_contain_text(self.title)
        expect(self.find('body')).to_contain_text(received['text'][self.lang])
        # The next chapter is available immediately. It must not hide the
        # settlement, issue a second receipt or take over this slot label.
        assert self.page.evaluate("""() => {
            const {c} = window.chronicle
            return c.lead?.chapter === 'knock' && c.knock.target === 'irene' &&
                c.knock.serialize() === null && !c.game.claimed.some(key => key.startsWith('district.knock.'))
        }""")
        expect(self.find('.letter-receipt:visible')).to_contain_text(received['text'][self.lang])
        expect(self.find('.letter-card h2')).to_have_text(
            'The Third Knock' if self.lang == 'en' else 'A terceira batida')
        self.capture('journal')
        self.click('letter-past')
        expect(self.find('.letter-prior').first).to_contain_text(received['text'][self.lang])
        expect(self.find('.letter-prior')).to_have_count(3)
        self.key('Escape')
        self.wait('play')
        self.resume()
        assert after == self.state()
        assert not self.page.evaluate('window.chronicle.stage.district.stats.errors')
        self.visit('leon')
        assert self.page.evaluate("""() => {
            const a = window.chronicle
            return document.body.innerText.includes(a.l(a.c.table.echo('leon')))
        }""")
        self.key('Escape')
        self.wait('play')
        self.key('Escape')
        self.wait('pause')
        self.click('leave')
        self.wait('home')
        print('Verified', self.lang, self.case, after['claims'][0], flush=True)

    def journey(self, case, slot):
        self.case = case
        previous, ident = CASES[case]
        print('Table', self.lang, case, flush=True)
        self.basket(previous)
        assert self.page.evaluate('!!window.chronicle.c.table'), 'Load a Chronicle build with Table campaign support'
        before = self.state()
        assert before['slot'] == slot and not before['claims'] and before['chapter']['phase'] == 'offer'
        self.opening()
        if case in ('quiet', 'cloak'):
            self.quiet()
        elif case in ('pair', 'broken', 'reload', 'withdraw'):
            if case == 'pair':
                self.click('hands')
            else:
                self.rush('withdraw' if case == 'withdraw' else 'broken')
            self.reach('leon')
            self.check_line('leon', 'inspect')
        else:
            self.rush('held')
            self.pursuit({'lost': 'lost', 'release': 'withdraw', 'restart': 'restart'}.get(case, 'caught'))
            if case in ('lost', 'release', 'restart'):
                self.reach('leon')
                self.check_line('leon', 'inspect')
            else:
                self.reach('maria')
                self.check_line('maria', 'show_purse')
                self.capture('found')
                self.click('listen')
                self.check_line('maria', 'return_purse')
                self.capture('listen')
                self.click('return')
                self.reach('changer')
                self.check_line('changer', 'rub_coin')
        self.settlement(ident, before)

    def intervene(self, mode):
        """Use real keys. Read side changes, without writing into c.encounter."""
        keys = self.page.keyboard
        held = set()

        def press(key, enabled):
            if enabled and key not in held:
                keys.down(key)
                held.add(key)
            elif not enabled and key in held:
                keys.up(key)
                held.remove(key)

        try:
            started = monotonic()
            if mode == 'rush':
                press('x', True)
            else:
                for key in ['Shift', 'w', 'f']:
                    press(key, True)
            while monotonic() - started < 32:
                view = self.page.evaluate("""() => {
                    const { c } = window.chronicle
                    if (!c.encounter || !c.table.active) return null
                    const {side, offset, phase} = c.encounter.observed()
                    return {side, offset, phase, defenses:c.encounter.defenses, time:c.encounter.elapsed}
                }""")
                if not view:
                    return
                if mode == 'rush':
                    side = view.get('side', 0) if view.get('defenses') else 0
                    if abs(view.get('offset', 0)) < .08:
                        side = 0
                    press('a', side == -1)
                    press('d', side == 1)
                self.page.wait_for_timeout(35)
            raise TimeoutError(f'Could not finish {mode} with the district controls')
        finally:
            for key in held:
                keys.up(key)


def run(args):
    args.output.mkdir(exist_ok=True, parents=True)
    cases = list(dict.fromkeys(args.only or CASES))
    errors = []
    for lang in ('en', 'pt') if args.lang == 'both' else [args.lang]:
        for base in range(0, len(cases), 3):
            with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
                page.set_default_timeout(20000)
                walk = Walk(page, args, lang)
                try:
                    page.goto(f'/?inspect=1&profile={args.profile}&lang={lang}', wait_until='domcontentloaded')
                    for slot, case in enumerate(cases[base:base + 3]):
                        walk.journey(case, slot)
                except Exception:
                    walk.capture('failure')
                    print(page.locator('body').inner_text()[:800], flush=True)
                    print(page.evaluate("""() => {
                        const c = window.chronicle?.c
                        return {phase:c?.table?.state, action:c?.encounter?.type, guide:c?.guide?.site?.id,
                            near:c?.nearby()?.id, elapsed:c?.encounter?.elapsed}
                    }"""), flush=True)
                    raise
            if errors:
                raise RuntimeError(errors[:3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='+', choices=CASES)
    parser.add_argument('--lang', choices=['en', 'pt', 'both'], default='both')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--require-cast', action='store_true', help='Require the speaking actors to be visible')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Story' / 'QA' / 'Table')
    run(parser.parse_args())
