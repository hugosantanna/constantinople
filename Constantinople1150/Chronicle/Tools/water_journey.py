"""Walk The Second Handle from the letter deliveries in a fresh Chrome profile.

The regular journey uses the bakery, earlier chapters and three public readings.
--practice starts at the well using the isolated preview. Both paths use visible
controls throughout. No slot, speaker position or choice is injected.
"""
import argparse
from urllib.parse import urlencode

from playwright.sync_api import expect

from knock_journey import Post
from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page


class Enquiry(Post):
    def capture(self, name):
        if name == 'failure' or self.args.captures and self.case != 'prior':
            prefix = 'practice' if self.args.practice else 'water'
            path = self.args.output / f'{prefix}-{self.lang}-{self.case}-{name}.png'
            self.page.screenshot(path=path, animations='disabled')

    def observe(self):
        """Count requested gestures on the muted game bus. Never unmute the device."""
        assert self.page.evaluate("""() => {
            const {sound,prefs}=chronicle
            if (sound.volume || !prefs.muted || !sound.water) return false
            const original=sound.water.play
            window.waterVoices=[]
            sound.water.play=function (...args) {
                waterVoices.push(args[0].hand || args[0].kind)
                return original.apply(this,args)
            }
            return true
        }""")

    def heard(self):
        seen = self.page.evaluate("""() => {
            const w=chronicle.sound.water
            return [waterVoices,!!w.pending || !!w.current || w.audible()]
        }""")
        assert seen[1] is False
        return seen[0]

    def account(self):
        return self.page.evaluate("""() => {
            const {c}=chronicle
            return {
                earlier:[c.story.ending,c.quay.outcome.id,c.basket.outcome.id,c.table.outcome.id,c.knock.outcome.id],
                letters:c.knock.serialize(), amount:c.game.coins, xp:c.game.xp,
                receipts:c.game.claimed.filter(key=>key.startsWith('district.water.')),
                phase:c.water.phase, state:c.water.serialize(), target:c.waterLead?.target,
                carry:c.carryingCup, outcome:c.water.outcome?.id
            }
        }""")

    def prior_letters(self):
        self.case = 'prior'
        self.begin()
        self.read('share')
        self.read('keep')
        self.read('share', True)
        assert self.snapshot()['decision'] == 'chorus'
        self.cues('chorus')

    def inspect_line(self, phase):
        self.wait('talk')
        self.page.wait_for_function("""phase => {
            const {dialogue:d,speaker}=chronicle
            return d?.node.startsWith('water.'+phase+'.') && d.speaker===speaker?.id
        }""", arg=phase, timeout=5500)
        row = self.page.evaluate(r"""() => {
            const {dialogue:d,l}=chronicle
            const panel=document.querySelector('.dialogue')
            const visible=panel.innerText.replace(/\s+/g,' ')
            return [d.node,[d.text,...d.choices.map(c=>c.text)].every(t=>visible.includes(l(t).replace(/\s+/g,' '))),
                panel.scrollWidth-panel.clientWidth, document.querySelector('#interface').scrollWidth-innerWidth]
        }""")
        assert row[1] and max(row[2:]) <= 1, row

    def journal(self, phase, on_foot=False):
        self.wait('play')
        self.key('j')
        self.wait('journal')
        page = self.page.evaluate('chronicle.c.waterLead')
        assert page['phase'] == phase, page
        target = page['target']
        cards = self.find('.letter-band')
        card = cards.filter(has_text=page['title'][self.lang])
        expect(card).to_have_count(1)
        expect(card).to_contain_text(page['objective'][self.lang])
        for entry in page['clues']:
            expect(card).to_contain_text(entry[self.lang])
        self.capture('journal-' + phase)
        if not target:
            expect(card).to_contain_text(page['outcome']['title'][self.lang])
            self.key('Escape')
            self.wait('play')
            return
        card.locator(f'[data-action="map-{target}"]').click()
        self.wait('map')
        expect(self.find(f'.destinations [data-action="{target}"]')).to_have_attribute('aria-current', 'true')
        visit = self.find('[data-action="visit"]')
        if on_foot:
            expect(visit).to_be_disabled()
            self.capture('on-foot')
            self.click('follow')
            self.wait('play')
            self.page.wait_for_function("""target => {
                const c=chronicle.c
                return !c.guide && c.nearby()?.id===target
            }""", arg=target, timeout=35000)
        else:
            expect(visit).to_be_enabled()
            visit.click()
        self.speak(target)
        if target in ('well', 'leon'):
            self.click('water')
        self.inspect_line(phase)
        self.capture('question-' + phase)

    def leave(self):
        self.key('Escape')
        self.wait('play')
        assert self.page.evaluate('chronicle.waterStart===null && !chronicle.bottom')

    def replay(self, key):
        before = self.account()
        heard = self.heard()
        assert heard and heard[-1] == key, heard
        self.click('repeat-water')
        # Require proof on the muted visual channel, including the second
        # contact and the difference between a dry and a leaking lift.
        phrase = {
            'arch': ('higher note', 'mais agudo'), 'tap': ('dull knock', 'toque surdo'),
            'look': ('right handle', 'alça direita'), 'right': ('stays dry', 'continua seca'),
            'left': ('Three drops', 'Três gotas'), 'pour': ('water hits', 'água fresca'),
        }[key][int(self.lang == 'pt')]
        self.page.wait_for_function("""phrase => {
            const words=document.querySelector('#water-caption')?.textContent || ''
            return words.toLowerCase().includes(phrase.toLowerCase())
        }""", arg=phrase, timeout=3450)
        if key != 'arch':
            self.page.wait_for_function("""key => {
                const {stage}=chronicle, set=stage.water
                if (!stage.waterView || !set?.root.visible) return false
                if (key==='pour') return set.cup.visible && set.drops.plume.visible
                if (!set.jar.visible) return false
                if (key==='left') return set.drops.puddle.visible
                if (key==='right') return !set.drops.puddle.visible
                return set.wet.trail.visible
            }""", arg=key, timeout=2800)
        assert self.account() == before
        assert self.heard() == [*heard, key]
        self.capture('cue-' + key)

    def water_choice(self, option, key=None):
        self.click('water-' + option)
        self.inspect_line('lift' if option == 'right' else 'close')
        if key:
            self.replay(key)
        if option == 'buy':
            expect(self.find('[data-action="turn-cup"]')).to_be_visible()
            before = self.account()
            self.click('turn-cup')
            assert self.page.evaluate('chronicle.bottom === true')
            self.page.wait_for_function("""() => {
                const {stage}=chronicle, set=stage.water
                return stage.waterView && set?.root.visible && set.cup.visible && set.invert>.97
            }""", timeout=4500)
            self.capture('fish')
            self.click('turn-cup')
            assert self.page.evaluate('!chronicle.bottom')
            assert self.account() == before

    def trial_start(self, base):
        # Silence via the normal home control, then use the public rehearsal link.
        self.listen(initial=True)
        self.storage = self.page.evaluate('JSON.stringify(localStorage)')
        params = {**base, 'practice': 'water', 'at': 'offer', 'ending': 'third'}
        self.page.goto('/?' + urlencode(params), wait_until='domcontentloaded')
        self.wait('play', 90000)
        assert self.page.evaluate('chronicle.practice && chronicle.waterTrial')
        assert self.account()['earlier'][-1] == 'third'
        self.listen()

    def run(self, case):
        self.case = case
        print('Water', self.lang, case, 'practice' if self.args.practice else 'slot', flush=True)
        base = dict(inspect=1, profile=self.args.profile, lang=self.lang)
        self.page.goto('/?' + urlencode(base), wait_until='domcontentloaded')
        if self.args.practice:
            self.trial_start(base)
        else:
            self.prior_letters()
            self.case = case
        self.wait('play')
        self.observe()
        initial = self.account()
        assert initial['phase'] == 'offer' and initial['receipts'] == []
        assert initial['amount'] > 0, initial
        print('Starting at the well', initial['earlier'], initial['amount'], initial['xp'], flush=True)
        self.journal('offer')
        self.water_choice('ask')
        self.leave()
        self.journal('arch')
        self.replay('arch')
        self.water_choice('follow')
        self.leave()
        self.journal('clue')
        key = 'tap' if case == 'buy' else 'look'
        self.water_choice(key, key)
        self.leave()
        self.journal('lift')
        if case == 'buy':
            self.water_choice('right', 'right')
            self.water_choice('leave')
            self.leave()
            self.journal('terms')
            expect(self.find('[data-action="water-repair"]')).to_have_count(0)
            self.water_choice('test')
            self.leave()
            self.journal('lift')
        self.water_choice('left', 'left')
        self.leave()
        self.journal('terms')
        print('Verified the split after', key, flush=True)
        expect(self.find('[data-action="water-repair"]')).to_be_enabled()
        expect(self.find('[data-action="water-buy"]')).to_be_enabled()
        expect(self.find('[data-action="water-carry"]')).to_be_enabled()
        self.water_choice(case)
        if case == 'carry':
            self.leave()
            self.journal('carry')
            self.water_choice('fill', 'pour')
        pending = self.account()
        assert pending['phase'] == 'delivery'
        assert pending['carry'] == (case == 'carry')
        assert pending['amount'] == initial['amount'] - int(case == 'buy')
        assert pending['receipts'] == (['district.water.cup'] if case == 'buy' else [])
        self.capture('settled')
        print('Taking the account to Zoe', pending['state'], flush=True)
        if self.args.practice:
            self.leave()
        else:
            # Reload directly from the closing line. The journal and transaction
            # must already be saved, even if the player has not dismissed it.
            chapter = self.chapter
            self.chapter = 'The Second Handle' if self.lang == 'en' else 'A segunda alça'
            subtitle = {
                'buy': ('A cup paid for', 'Caneca comprada'),
                'carry': ('Carrying the cup', 'Levando a caneca'),
            }[case][int(self.lang == 'pt')]
            self.reload_slot('water-' + case, subtitle)
            self.chapter = chapter
            self.observe()
            assert self.heard() == []
            assert self.account() == pending
            assert self.page.evaluate('chronicle.waterStart==null && !chronicle.bottom')
        self.journal('delivery', on_foot=case == 'carry')
        self.water_choice('give' if case == 'carry' else 'account')
        self.capture('closing')
        self.leave()
        self.journal('done')
        done = self.account()
        assert done['outcome'] == case and not done['carry']
        for key in ('xp', 'letters', 'earlier'):
            assert done[key] == initial[key], key
        assert done['receipts'] == pending['receipts'] and done['amount'] == pending['amount']
        assert not self.page.evaluate('chronicle.stage.district.stats.errors')
        if self.args.practice:
            assert self.storage == self.page.evaluate('JSON.stringify(localStorage)')
        else:
            self.reload_slot('water-' + case + '-done')
            assert self.account() == done
            self.journal('done')
        print('Verified', self.lang, done['earlier'], case, done['amount'], done['xp'], flush=True)


def run(args):
    args.output.mkdir(parents=True, exist_ok=True)
    for lang in ('en', 'pt') if args.lang == 'both' else (args.lang,):
        for case in args.only:
            errors = []
            with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
                page.set_default_timeout(16000)
                walk = Enquiry(page, args, lang)
                try:
                    walk.run(case)
                except Exception:
                    walk.capture('failure')
                    print(page.locator('body').inner_text()[:760], flush=True)
                    print(page.evaluate("""() => {
                        const a=window.chronicle
                        return {screen:a?.screen, phase:a?.c?.water.phase, target:a?.c?.waterLead?.target,
                            near:a?.c?.nearby()?.id,node:a?.dialogue?.node}
                    }"""), flush=True)
                    raise
            if errors:
                raise RuntimeError(errors[:3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--practice', action='store_true', help='Use the public well preview instead of a slot')
    parser.add_argument('--lang', choices=['en', 'pt', 'both'], default='both')
    parser.add_argument('--only', nargs='+', choices=['buy', 'carry'], default=['buy', 'carry'])
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--require-cast', action='store_true')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Story' / 'QA' / 'Water')
    run(parser.parse_args())
