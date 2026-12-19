"""Walk from the first loaf to the courier chapter using live controls.

Each case starts in a fresh Chrome profile and never writes a fixture or
advances a clock. Inspect the same hand cue as the HUD and count attempts
to play the knock while muted. Run --only public for a short untimed journey.
Use --only split --loom to follow four deliveries with a street repair.
Use --only split --lamp for the repair and the next day's household visit.
"""
import argparse
from time import monotonic

from playwright.sync_api import expect

from table_journey import Walk
from trial_cast import capture_argument, cast_argument, trial_cast
from views import WORK, browser_page


class Post(Walk):
    def __init__(self, page, args, locale):
        super().__init__(page, args, locale)
        self.chapter = 'The Third Knock' if locale == 'en' else 'A terceira batida'
        self.passed = set()
        self.lifts = 0

    def listen(self, initial=False):
        """Observe the real player call while muted, including around slot restore."""
        if initial:
            silence = 'Mute' if self.lang == 'en' else 'Silenciar'
            self.find(f'button[aria-label="{silence}"]:visible').first.click()
        assert self.page.evaluate("""() => {
            const {prefs, sound}=chronicle
            if (!prefs.muted || !sound.knocks || sound.volume>0) return false
            const real=sound.knocks.play
            window.observedKnocks=[]
            sound.knocks.play=function (...args) {
                observedKnocks.push(args[0])
                return real.apply(this,args)
            }
            return true
        }""")

    def cues(self, *expected):
        state = self.page.evaluate("""() => {
            const k=chronicle.sound.knocks
            return [observedKnocks, !!k.pending || !!k.source || k.audible()]
        }""")
        assert state == [list(expected), False], state

    def capture(self, name):
        if self.args.captures or name == 'failure':
            path = self.args.output / f'knock-{self.lang}-{self.case}-{name}.png'
            self.page.screenshot(path=path, animations='disabled')

    def snapshot(self):
        return self.page.evaluate("""() => {
            const {c} = window.chronicle, k = c.knock
            return {
                ending:c.story.ending, quay:c.quay.outcome.id, basket:c.basket.outcome.id,
                table:c.table.outcome.id, state:k.state, interrupted:k.interrupted, target:k.target,
                complete:k.complete, round:k.round, xp:c.game.xp, coins:c.game.coins,
                history:k.history.map(r=>[r.id,r.to,r.plan,r.result,r.decision]), decision:k.outcome?.id,
                claims:c.game.claimed.filter(s=>s.startsWith('district.knock.'))
            }
        }""")

    def line(self, actor, phase, packet=False):
        self.wait('talk')
        role = {'milion': 'stranger', 'well': 'zoe'}.get(actor, actor)
        self.page.wait_for_function("""([speaker, phase]) => {
            const a=window.chronicle
            return a.speaker?.id===speaker && a.dialogue?.node.startsWith('knock.'+phase+'.')
        }""", arg=[actor, phase], timeout=4500)
        check = self.page.evaluate(r"""() => {
            const {dialogue:d,l}=window.chronicle
            const text=document.body.innerText.replace(/\s+/g,' ')
            return [d.text,...d.choices.map(c=>c.text)].every(s=>text.includes(l(s).replace(/\s+/g,' ')))
                && document.querySelector('#interface').scrollWidth<=innerWidth+1
        }""")
        assert check, (actor, phase)
        if packet and self.args.require_cast:
            self.page.wait_for_function("""id => {
                const a=chronicle.stage.cast.actors[id]
                return a?.object.visible && a.current==='show_letter' && a.equipped==='letter' && a.prop?.visible && a.elapsed>.8
            }""", arg=role, timeout=7500)
        self.capture(f'{self.snapshot()["round"]}-{phase}-{actor}')

    def begin(self):
        self.listen(initial=True)
        self.basket('trial')
        self.opening()
        self.quiet()
        self.click('hired')
        self.wait('talk')
        self.key('Escape')
        self.wait('play')
        self.prior = self.snapshot()
        assert self.prior['table'] == 'hired' and self.prior['claims'] == []
        self.visit('irene')
        self.line('irene', 'offer', True)
        self.click('read back')

    def reload_slot(self, name, ending=None):
        self.page.reload(wait_until='domcontentloaded')
        self.click('slots')
        self.wait('slots')
        self.listen()
        label = self.find('[data-action="slot-0"] .slot-story')
        expect(label).to_contain_text(self.chapter + ' · ')
        if ending:
            expect(label).to_contain_text(ending)
        assert label.evaluate('e => e.scrollWidth - e.clientWidth') <= 1, label.inner_text()
        self.capture('slot-' + name)
        self.click('slot-0')
        self.wait('play', 90000)
        self.cues()

    def reload_delivery(self, ending=None):
        before = self.snapshot()
        self.cues(*([before['decision']] if ending else []))
        self.reload_slot(before['state']['phase'], ending)
        after = self.snapshot()
        if before['state']['phase'] == 'courier':
            assert after['interrupted'] == 'courier' and after['state']['phase'] == 'plan', after
            assert after['state']['to'] == before['state']['to']
            for key in ['history', 'claims', 'xp', 'coins']:
                assert before[key] == after[key]
            assert not self.page.evaluate('!!chronicle.c.encounter')
        else:
            assert before == after

    def enter_street(self, choice, plan):
        self.click(choice)
        self.line('irene', 'plan')
        self.start_delivery(plan)

    def start_delivery(self, plan):
        self.click(plan)
        self.wait('play')
        self.page.wait_for_function("chronicle.c.encounter?.type==='courier' && chronicle.c.knock.active")
        assert self.page.evaluate("""plan => {
            const c=chronicle.c, e=c.encounter
            return e.challenge.plan===plan && e.watchers.length===3 && c.mustWalk && !c.game.duel
        }""", plan)
        if self.args.require_cast and self.page.evaluate('!!chronicle.c.encounter?.pass'):
            self.handoff('irene')
        self.page.wait_for_function('chronicle.c.encounter?.running', timeout=10000)
        expect(self.find('.letter-route')).to_be_visible()
        expect(self.find('.letter-alert[aria-live="polite"]')).not_to_be_empty()
        if self.args.require_watch:
            assert self.page.evaluate("""() => {
                const {c,stage}=chronicle
                return c.encounter.watchers.every(n=>{
                    const a=stage.cast.actors[n.id]
                    return a?.id===n.id && ['signal','reach','search','stagger'].every(id=>a.clips[id])
                })
            }"""), 'Missing dedicated watcher takes'
        self.capture('street-' + plan)

    def handoff(self, reader):
        """A blocked mark can legitimately cut straight to the street."""
        if reader == 'zoe':
            if self.args.require_gallery:
                self.gallery()
            return
        result = self.page.evaluate("""id => new Promise(resolve=>{
            const {stage,c}=chronicle
            const actors=stage.cast.actors, player=actors.player, receiver=actors[id]
            const packet=actor=>actor.equipped==='letter' && actor.prop?.visible
            const seen=new Set()
            const deadline=performance.now()+10000
            function frame() {
                if (performance.now()>deadline) return resolve(['timeout'])
                const beat=c.encounter?.pass
                if(!beat || beat.time>1.24) return resolve([...seen])
                if(!beat.walking && beat.time>.1 && player.object.visible && receiver?.object.visible &&
                  player.current==='pass_letter' && receiver.current==='show_letter') {
                    if(packet(receiver) && packet(player)) return resolve(['duplicate'])
                    if(packet(receiver)) seen.add(id)
                    if(packet(player)) seen.add('player')
                }
                requestAnimationFrame(frame)
            }
            frame()
        })""", reader)
        if not result:
            return
        expected = [reader, 'player'] if reader == 'irene' else ['player', reader]
        assert result == expected, (reader, result)
        self.passed.add(reader)
        self.capture(f'handoff-{reader}')

    def gallery(self):
        """Follow the single physical letter from the pavement over the rail."""
        self.page.evaluate("""() => {
            const {stage,c}=chronicle
            const {player,zoe}=stage.cast.actors
            const packet=a=>a.object.visible && a.equipped==='letter' && a.prop?.visible
            const result=window.observedLift={held:[], errors:[], bottom:Infinity, top:-Infinity}
            function frame() {
                const beat=c.encounter?.pass
                if (!beat?.gallery) { result.done=true; return }
                requestAnimationFrame(frame)
                if(beat.walking || beat.time<.12) return
                const t=result.time=beat.time
                const holder=packet(player) ? 'player' : packet(zoe) ? 'zoe' : null
                if(!holder || (packet(player) && packet(zoe))) result.errors.push(['ownership',t])
                if(holder!==result.held.at(-1)) result.held.push(holder)
                if(zoe.current!=='lift_letter' || !zoe.object.visible) result.errors.push(['take',t])
                if(t<.92 && holder==='player' && player.current==='pass_letter' && zoe.cord?.visible)
                    result.waiting=true
                if(t>1.1 && t<4.45 && holder==='zoe') {
                    const y=zoe.prop.matrixWorld.elements[13]
                    result.bottom=Math.min(result.bottom,y)
                    result.top=Math.max(result.top,y)
                    if(!zoe.cord?.visible) result.errors.push(['cord',t])
                }
                if(t>4.85 && holder==='zoe' && !zoe.cord?.visible) result.released=true
            }
            frame()
        }""")
        for name, t in [('receive', .91), ('cord', 2.6), ('rail', 4.95)]:
            self.page.wait_for_function('t=>observedLift.done || observedLift.time>=t', arg=t, timeout=24000)
            self.capture(f'gallery-{self.lifts + 1}-{name}')
        self.page.wait_for_function('observedLift.done', timeout=10000)
        data = self.page.evaluate('observedLift')
        if not data['held']:
            return  # a passer-by blocked this particular offer
        assert not data['errors'] and data['held'] == ['player', 'zoe'], data
        assert data.get('waiting') and data.get('released'), data
        assert data['top'] - data['bottom'] > 2.9, data
        print('Lift', self.lang, round(data['top'] - data['bottom'], 3), flush=True)
        self.lifts += 1

    def pause_and_return(self):
        self.key('j')
        self.wait('journal')
        expect(self.find('[data-action="knock-resume"]')).to_be_visible()
        self.key('m')
        self.wait('map')
        expect(self.find('.destination')).to_have_count(1)
        expect(self.find('.map-page [data-action="visit"]')).to_have_count(0)
        expect(self.find('.map-page [data-action="follow"]')).to_have_count(0)
        self.click('knock-resume')
        self.wait('play')
        self.key('Escape')
        self.wait('pause')
        expect(self.find('.pause-page')).to_contain_text(self.chapter)
        current = 'chronicle.c.encounter.elapsed'
        old = self.page.evaluate(current)
        self.page.wait_for_timeout(300)
        assert self.page.evaluate(current) == old
        self.click('withdraw')
        self.wait('play')
        assert self.snapshot()['state']['result'] == 'withdraw'
        self.retry()

    def retry(self):
        self.visit('irene')
        self.line('irene', 'retry')

    def move(self, defend=True, throw=False, challenge=False):
        """Guard on the reaching arm. Stop sprinting before exhaustion."""
        keys = self.page.keyboard
        held = set()
        actions = set()
        arriving = False

        def press(name, on):
            if on and name not in held:
                keys.down(name)
                held.add(name)
            elif not on and name in held:
                keys.up(name)
                held.remove(name)

        try:
            for name in ('w', 'f'):
                press(name, True)
            deadline = monotonic() + 105
            while monotonic() < deadline:
                data = self.page.evaluate("""() => {
                    const {c,stage}=chronicle, e=c.encounter
                    if(!e || !c.knock.active) return null
                    const g=e.observed()
                    const actor=stage.cast.actors[g.watcher.id]
                    return { contact:g.contact, time:e.elapsed, target:g.watcher.gap, stamina:c.game.stamina,
                        decoys:g.decoys, busy:!!e.hand, defended:e.defended,
                        reader:e.pass?.reader.id, action:actor?.object.visible && actor.current,
                        chased:e.watchers.some(n=>['signal','chase','reach'].includes(n.mode)) }
                }""")
                if not data:
                    break
                first_seen = data['action'] not in actions
                actions.add(data['action'])
                if self.args.require_cast and data.get('reader') and not arriving:
                    arriving = True
                    self.handoff(data['reader'])
                    continue
                if throw and data['target'] < 8 and data['decoys'] > 0 and not data['busy']:
                    self.key('e')
                    self.page.wait_for_function('chronicle.c.encounter?.hand?.action==="drop_decoy"', timeout=1800)
                    if self.args.require_cast:
                        self.page.wait_for_function("""() => {
                            const a=chronicle.stage.cast.actors.player
                            return a.current==='drop_decoy' && a.equipped==='decoy' && a.prop?.visible
                        }""", timeout=1500)
                    self.page.wait_for_function('n=>chronicle.c.encounter?.decoys<n', arg=data['decoys'], timeout=3200)
                    if self.args.require_cast:
                        self.page.wait_for_function("""() => {
                            const cast=chronicle.stage.cast
                            const d=chronicle.c.encounter?.drops?.at(-1)
                            return !cast.actors.player.equipped && cast.post.paper.some(p=>p.visible) && d?.age>.29
                        }""", timeout=2000)
                        self.capture('decoy-' + str(self.snapshot()['round']))
                    throw = False
                contact = data['contact']
                # Readiness remains latched at contact even if the next frame
                # comes late. A plain block costs stamina, so save a margin.
                # For the two interception checks, draw attention by running,
                # then stand where the watcher can see the letter. A quiet
                # walk may slip by unnoticed and never test the reaching arm.
                invite = (challenge or not defend) and not data['defended']
                press('w', not (invite and data['chased']))
                press('Shift', invite or (defend and data['time'] < 4 and data['stamina'] > 60))
                press('x', defend and contact is not None and contact < .31)
                if not defend and first_seen and data['action'] in ('signal', 'reach'):
                    self.capture('watch-' + data['action'])
                self.page.wait_for_timeout(28)
            else:
                raise TimeoutError('The courier is still on the road')
            assert not throw, 'No packet was cast'
        finally:
            for name in held:
                keys.up(name)
        end = self.snapshot()['state']
        print('Street', self.lang, self.case, end, flush=True)
        if self.args.require_watch and (not defend or challenge):
            assert {'signal', 'reach'} <= actions, actions
        if not defend:
            assert end['result'] == 'lost', end
            self.retry()
            return
        assert end['result'] in ('guard', 'crowd', 'clean'), end
        if challenge:
            assert end['result'] == 'guard', end
        self.reach(end['to'])
        self.line(end['to'], 'reply', True)

    def answer(self, id, expect_end=False):
        before = self.snapshot()
        self.click(id)
        self.line(before['state']['to'], 'close')
        self.key('Escape')
        self.wait('play')
        after = self.snapshot()
        assert after['complete'] == expect_end, after
        for key in ('ending', 'basket', 'table', 'quay'):
            assert after[key] == self.prior[key]
        n = before['round']
        assert len(after['claims']) == min(n, 3), after
        assert after['history'][-1][-1] == id
        if n <= 3:
            self.cues(*([after['decision']] if n == 3 else []))
            xp = (22 if n == 3 else 16) + (2 if before['state']['result'] == 'clean' else 0)
            coins = 0 if before['state']['result'] == 'public' else 2 if n == 3 else 1
            assert after['xp'] == before['xp'] + xp and after['coins'] == before['coins'] + coins
        else:
            self.cues('neighbour')
            assert after['claims'] == before['claims']
            assert after['xp'] == before['xp'] and after['coins'] == before['coins']
        if not expect_end:
            self.visit('irene')
            self.line('irene', 'offer', True)

    def read(self, id, expect_end=False):
        self.click('public')
        self.line('irene', 'reply')
        self.answer(id, expect_end)

    def journal(self):
        self.key('j')
        self.wait('journal')
        expect(self.find('.letter-card h2')).to_have_text(self.chapter)
        expect(self.find('.letter-card')).to_contain_text(self.page.evaluate('chronicle.l(chronicle.c.knock.outcome.text)'))
        self.capture('journal')
        for i in [1, 2, 3]:
            self.click('letter-' + str(i))
            expect(self.find('.letter-face:visible blockquote')).to_have_text(
                self.page.evaluate('i=>chronicle.l(chronicle.c.knock.history[i].letter)', i - 1))
        self.click('letter-past')
        expect(self.find('.letter-prior')).to_have_count(3)
        expect(self.find('.letter-prior').first).to_contain_text(self.title)
        self.key('Escape')
        self.wait('play')

    def roller(self, name):
        self.wait('play')
        self.page.wait_for_function("""() => {
            const {c,stage}=chronicle, roll=stage.band
            return c.nearby()?.id==='loom' && roll?.mesh?.visible && roll.state===c.band.state
                && roll.mesh.userData.draft===JSON.stringify(c.band.cloth)
        }""")
        self.capture('loom-' + name)

    def reload_band(self, name, ledger):
        before = self.page.evaluate('chronicle.c.band.serialize()')
        assert before and before['state']['lang'] == self.lang, before
        assert self.snapshot() == ledger
        self.reload_slot('loom-' + name)
        after = self.page.evaluate('chronicle.c.band.serialize()')
        assert before == after, (before, after)
        assert self.snapshot() == ledger
        assert self.page.evaluate("""() => {
            const {band}=chronicle.c
            return band.ready && !band.damaged && band.ending==='third'
                && !localStorage.getItem('chronicle.loom.v1')
        }""")
        self.roller('loaded-' + name)

    def loom_journey(self):
        """Save mid-pick, finish a household band and swap a custom cloth back out."""
        ledger = self.snapshot()
        assert len(ledger['history']) == 4 and ledger['decision'] == 'third', ledger
        assert len(ledger['claims']) == 3
        mark = 'sign' if self.lang == 'en' else 'match'

        def control(key):
            return self.find(f'[data-loom="{key}"]')

        def phase(name):
            expect(control('frame')).to_have_attribute('data-phase', name)

        self.key('m')
        self.wait('map')
        self.click('loom visit')
        self.roller('arrival')
        assert self.page.evaluate('chronicle.c.band.site===chronicle.c.sites.loom && chronicle.c.band.offered')
        fault = self.page.evaluate('chronicle.c.band.scene.fault')
        self.key('e')
        self.wait('loom')
        phase('locate')
        expect(control('ending')).to_have_count(0)
        control('row-' + str(fault + 1)).click()
        for row in range(fault, 24):
            if row == 23:
                phase('choose')
                control(mark).click()
            phase('lift')
            control('even' if row % 2 else 'odd').click()
            phase('pass')
            control('pass').click()
            phase('beat')
            if row == fault:
                self.capture('loom-interrupt')
                assert self.page.evaluate('chronicle.c.band.state.repair.row') == fault
                self.cues('neighbour')
                self.reload_band('comb', ledger)
                self.key('e')
                self.wait('loom')
                phase('beat')
            control('beat').click()
        phase('finished')
        expect(control('again')).to_have_count(0)
        result = self.page.evaluate('chronicle.c.band.result')
        assert result['mark'] == mark and result['ending'] == 'third'
        self.capture('loom-finished')
        control('open-band').click()
        control('preset').select_option('quay')
        control('hex-1').fill('#d6d1b9')
        control('hex-1').press('Enter')
        expect(control('swatch')).to_have_attribute('aria-busy', 'false')
        self.capture('loom-design')
        self.click('show-draft')
        self.roller('custom')
        custom = self.page.evaluate('chronicle.c.band.work')
        assert custom == self.page.evaluate('chronicle.c.band.state.draft') != result['draft']
        assert custom['palette'][0] == '#d6d1b9'
        self.cues()
        self.reload_band('custom', ledger)

        # Leave the loom and follow the journal entry back to the same roller.
        self.key('m')
        self.wait('map')
        self.click('irene visit')
        self.wait('play')
        assert self.page.evaluate('chronicle.c.nearby()?.id') == 'irene'
        self.key('j')
        self.wait('journal')
        expect(self.find('.letter-band:has([data-action="map-loom"])')).to_contain_text(result['text'][self.lang])
        self.click('map-loom')
        self.wait('map')
        expect(self.find('[data-action="loom"]')).to_have_attribute('aria-current', 'true')
        self.capture('loom-map')
        self.click('visit')
        self.roller('return')
        self.key('e')
        self.wait('loom')
        expect(control('swatch')).to_have_attribute('aria-busy', 'false')
        self.click('show-band')
        self.roller('restored')
        assert self.page.evaluate('chronicle.c.band.work') is None
        assert self.page.evaluate('chronicle.c.band.cloth') == result['draft']
        assert self.page.evaluate('chronicle.c.band.result') == result
        assert self.page.evaluate('chronicle.c.band.state.draft') == custom
        assert self.snapshot() == ledger
        self.cues()
        assert not self.page.evaluate('chronicle.stage.district.stats.errors')
        print('Street loom', self.lang, mark, 'preserved', ledger['coins'], 'coins and', ledger['xp'], 'XP', flush=True)

    def lamp_journal(self, phase):
        self.key('j')
        self.wait('journal')
        page = self.page.evaluate('chronicle.c.household.describe(chronicle.c.hour)')
        assert page['phase'] == phase, page
        for key in ('title', 'section', 'objective', 'evidence'):
            expect(self.find('body')).to_contain_text(page[key][self.lang])
        return page

    def lamp_visit(self, site, phase, wait_in_journal=False):
        stage = self.lamp_journal(phase)
        assert stage['target'] == site
        if wait_in_journal:
            assert not stage['available']
            self.click('visit-hour')
            expect(self.find('[data-action="visit-hour"]')).to_have_count(0)
        self.click('map-lamp')
        self.wait('map')
        expect(self.find(f'[data-action="{site}"]')).to_have_attribute('aria-current', 'true')
        self.click('visit')
        self.speak(site)
        if not wait_in_journal and not stage['available']:
            self.click('wait-lamp')
        self.click('last-lamp')
        self.lamp_line(site, phase)
        self.capture('lamp-' + phase)

    def lamp_line(self, site, phase):
        self.wait('talk')
        line = self.page.evaluate('chronicle.dialogue')
        assert line['node'].startswith('household.' + phase + '.' + site + '.'), line
        actor = {'well': 'zoe', 'leon': 'leon'}[site]
        assert line['speaker'] == site and line['blocking']['actor'] == actor
        assert len(line['choices']) == (0 if phase == 'close' else 2)
        self.page.wait_for_function("""id => {
            const a=chronicle.stage.cast.actors[id]
            return a?.object.visible && a.line===chronicle.dialogue.node && a.lineTime>.55
        }""", arg=actor, timeout=6500)
        expect(self.find('body')).to_contain_text(line['text'][self.lang])
        for option in line['choices']:
            expect(self.find('[data-action="' + option['id'] + '"]')).to_contain_text(option['text'][self.lang])
        assert self.find('#interface').evaluate('e => e.scrollWidth <= innerWidth + 1')

    def lamp_roller(self, display):
        self.key('m')
        self.wait('map')
        self.click('loom visit')
        self.roller('before-' + display)
        self.key('e')
        self.wait('loom')
        self.click('show-' + display)
        self.roller('after-' + display)
        assert self.page.evaluate('!!chronicle.c.band.work') == (display == 'draft')

    def lamp_journey(self):
        ledger = self.snapshot()
        en = self.lang == 'en'
        display = 'draft' if en else 'band'
        mark = 'sign' if en else 'match'
        decision = 'measure' if en else 'share'
        self.lamp_visit('well', 'invite', wait_in_journal=en)
        self.click('wait')
        self.lamp_line('well', 'close')
        assert self.page.evaluate('chronicle.c.household.serialize()') is None
        self.key('Escape')
        self.wait('play')
        if en:
            self.lamp_roller(display)
        self.lamp_visit('well', 'invite')
        self.click('show')
        self.lamp_line('well', 'close')
        visit = dict(v=1, ending='third', mark=mark, display=display, choice=None)
        assert self.page.evaluate('chronicle.c.household.serialize()') == visit
        self.cues()
        self.reload_slot('lamp-visit')
        assert self.page.evaluate('chronicle.c.household.serialize()') == visit
        assert self.snapshot() == ledger

        # The neighbour must remember the evening even after we switch
        # the installed sample before hearing their response.
        self.lamp_roller('band' if en else 'draft')
        self.lamp_visit('leon', 'morning', wait_in_journal=not en)
        observation = 'She traced your work' if en else 'Passei a mão na amostra'
        expect(self.find('body')).to_contain_text(observation)
        self.click(decision)
        self.lamp_line('leon', 'close')
        self.capture('lamp-choice')
        visit['choice'] = decision
        assert self.page.evaluate('chronicle.c.household.serialize()') == visit
        self.cues()
        self.reload_slot('lamp-done')
        assert self.page.evaluate('chronicle.c.household.serialize()') == visit
        final = self.lamp_journal('done')
        assert final['complete'] and final['outcome']['id'] == decision and not final['target']
        expect(self.find('[data-action="map-lamp"], [data-action="visit-hour"]')).to_have_count(0)
        self.capture('lamp-done')
        self.key('Escape')
        self.wait('play')
        for site, action in [('leon', 'spar'), ('anna', 'provisions'), ('irene', 'round')]:
            self.visit(site)
            expect(self.find('[data-action="' + action + '"]')).to_be_visible()
            expect(self.find('[data-action="last-lamp"]')).to_have_count(0)
            self.key('Escape')
            self.wait('play')
        assert self.snapshot() == ledger
        self.cues()
        assert not self.page.evaluate('chronicle.stage.district.stats.errors')
        print('Last lamp', self.lang, visit, flush=True)

    def journey(self, case):
        self.case = case
        print('Knock', self.lang, self.case, flush=True)
        self.begin()
        if case == 'public':
            self.read('share')
            self.click('read last back')
            self.read('keep')
            self.read('share', True)
            expected = ('chorus', 'The square replies', 'A praça responde')
        elif case == 'retry':
            self.enter_street('workers', 'decoy')
            self.pause_and_return()
            self.click('retry')
            self.start_delivery('plain')
            self.reload_delivery()
            self.visit('irene')
            self.line('irene', 'plan')
            self.start_delivery('plain')
            self.move(defend=False)
            assert self.snapshot()['claims'] == []
            self.read('keep')
            self.read('share')
            self.read('keep', True)
            expected = ('threshold', 'The open door', 'A porta aberta')
        else:
            self.enter_street('kin', 'relay')
            self.key('q')
            self.page.wait_for_function('chronicle.c.encounter?.observed().checking', timeout=3000)
            if self.args.require_cast:
                self.page.wait_for_function("""() => {
                    const cast=chronicle.stage.cast
                    const a=cast.showHands ? cast.arms : cast.actors.player
                    return a?.object.visible && a.current==='check_letter' && a.equipped==='letter'
                        && a.prop?.visible && a.elapsed>.75
                }""", timeout=4500)
            else:
                self.page.wait_for_timeout(600)
            self.capture('inspecting')
            self.key('q')
            self.move(throw=True)
            self.answer('keep')
            self.enter_street('workers', 'plain')
            self.move()
            self.answer('share')
            self.enter_street('kin', 'decoy')
            self.move(throw=True)
            self.answer('knock', True)
            expected = ('third', 'Two marks together', 'Duas marcas juntas')
        assert self.snapshot()['decision'] == expected[0]
        self.journal()
        self.reload_delivery(expected[1 if self.lang == 'en' else 2])
        self.visit('irene')
        self.line('irene', 'done', True)
        self.click('round')
        self.cues('neighbour')
        if self.case == 'split':
            self.enter_street('workers', 'plain')
            self.move(challenge=True)
            self.answer('share', True)
            self.journal()
            assert len(self.snapshot()['history']) == 4
            assert self.snapshot()['decision'] == expected[0]
            if self.args.require_cast:
                assert self.passed == {'irene', 'stranger'}, self.passed
            if self.args.require_gallery:
                assert self.lifts >= 1, 'No gallery transfer on either well route'
        else:
            self.click('enough')
            self.key('Escape')
            self.wait('play')
        self.visit('leon')
        expect(self.find('body')).to_contain_text(self.page.evaluate("chronicle.l(chronicle.c.table.echo('leon'))"))
        self.key('Escape')
        self.wait('play')
        assert not self.page.evaluate('chronicle.stage.district.stats.errors')
        self.cues('neighbour')
        if self.args.loom and self.case == 'split':
            self.loom_journey()
            if self.args.lamp:
                self.lamp_journey()
        print('Verified', self.lang, self.case, self.snapshot()['history'], flush=True)


def run(args):
    args.output.mkdir(exist_ok=True, parents=True)
    for lang in ('en', 'pt') if args.lang == 'both' else [args.lang]:
        for case in args.only:
            errors = []
            with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
                page.set_default_timeout(16000)
                walk = Post(page, args, lang)
                try:
                    page.goto(f'/?inspect=1&profile={args.profile}&lang={lang}', wait_until='domcontentloaded')
                    walk.journey(case)
                except Exception:
                    walk.capture('failure')
                    print(page.locator('body').inner_text()[:700], flush=True)
                    print(page.evaluate("""() => {
                        const c=window.chronicle?.c
                        return {phase:c?.knock?.state, encounter:c?.encounter?.type, near:c?.nearby()?.id,
                            hour:c?.hour, repair:c?.band?.state?.repair, visit:c?.household?.serialize(),
                            time:c?.encounter?.elapsed, stamina:c?.game.stamina, action:window.chronicle?.dialogue?.node}
                    }"""), flush=True)
                    raise
            if errors:
                raise RuntimeError(errors[:3])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    cases = ['public', 'retry', 'split']
    parser.add_argument('--only', nargs='+', choices=cases, default=cases)
    parser.add_argument('--lang', choices=['en', 'pt', 'both'], default='both')
    parser.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--require-cast', action='store_true')
    parser.add_argument('--require-watch', action='store_true', help='Require dedicated hired guards and their gestures')
    parser.add_argument('--require-gallery', action='store_true', help='Require a physical transfer to Zoe on split')
    parser.add_argument('--loom', action='store_true', help='After split, repair a band, reload and restore a custom display')
    parser.add_argument('--lamp', action='store_true', help='Include --loom and two visits with changed hours and samples')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Story' / 'QA' / 'Knock')
    args = parser.parse_args()
    args.require_cast |= args.require_gallery
    args.loom |= args.lamp
    if args.loom and 'split' not in args.only:
        parser.error('--loom and --lamp require split in --only')
    run(args)
