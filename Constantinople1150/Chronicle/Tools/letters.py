"""Check the correspondence UI in temporary Chrome storage without starting 3D.

Use the live script, generated district, real archive and public chapter
methods. The street results here are simulated. The full game controls and
the patrol itself need their own journey test.
"""
import argparse

from playwright.sync_api import expect
from views import browser_page, WORK

OUT = WORK / 'Story' / 'QA' / 'Letters'

FIXTURE = """async () => {
    const { districtData } = await import('/Engine/assets.mjs')
    const { Archive } = await import('/Engine/store.mjs')
    const { Campaign } = await import('/Engine/campaign.mjs')
    const { readTable, example } = await import('/Story/table-rehearse.mjs')
    const { Knock } = await import('/Story/knock.mjs')
    const { save } = await import('/Systems/index.mjs')
    const { journal, talkPanel } = await import('/Interface/panels.mjs')
    const { mapPage } = await import('/Interface/map.mjs')
    const { commands, savingSlots, pause } = await import('/Interface/menu.mjs')
    const world = await districtData()
    const prior = example(readTable(), 'cords').table
    const q = prior.basket.quay
    const raw = { ...JSON.parse(new Campaign(world).encode()),
        game: JSON.parse(save(q.game)), story:q.story, quay:q.serialize(),
        basket:prior.basket.serialize(), table:prior.serialize() }
    const render = { journal, talk:talkPanel, map:mapPage, help:commands, slots:savingSlots, pause }
    const ui = document.querySelector('#interface')
    const app = window.review = {
        archive:new Archive(), prefs:{ muted:true }, cleanup:[],
        notes:{ found:2,total:6 },
        stage:{ cast:{ library:{ loaded:new Set() } } },
        open(screen) {
            this.screen = screen
            document.body.dataset.screen = screen
            for(const done of this.cleanup.splice(0)) done()
            ui.replaceChildren(render[screen](this))
            ui.scrollTop=0
        },
        play(){ this.played=true },
        language(){ this.lang=this.lang==='en'?'pt':'en'; this.open(this.screen) },
        seed(lang, path, large = false) {
            this.lang=lang
            document.documentElement.lang=lang==='pt'?'pt-BR':'en'
            document.body.classList.toggle('large',large)
            this.c = new Campaign({ ...world, saved:JSON.stringify(raw) })
            this.script=this.c.script
            this.t=(en,pt)=>this.lang==='pt'?pt:en
            this.l=value=>value?.[this.lang] ?? ''
            const k=this.c.knock=new Knock({table:this.c.table, sites:this.c.sites})
            const line=()=>k.talk(k.target??'irene')
            for(const id of path.split(' ').filter(Boolean)){
                const out=k.active?k.resolve(id):k.choose(line().node,id)
                if(!out.ok) throw Error('Unexpected fixture step '+id)
            }
            this.c.lead=k.describe()
            this.c.goals=this.c.lead.targets
            this.c.encounter=k.active?{type:'courier'}:null
            this.dialogue=line()
            this.speaker=this.c.sites[this.dialogue?.speaker ?? 'irene']
            this.c.leaveIntervention=()=>{ this.withdrawn=true }
            this.mapChoice=null
        },
        capture(slot){
            this.archive.open(slot)
            const row={...raw,knock:this.c.knock.serialize(),game:JSON.parse(save(this.c.game))}
            if(!this.archive.put(JSON.stringify(row))) throw Error('Cannot write fresh test archive')
        }
    }
}"""

THIRD = 'workers plain clean keep kin decoy crowd share workers relay guard knock'


def check(page, captures):
    # Keep the game's actual HTML, styles and import map. Only replace the
    # entry point for this temporary browser, so no renderer is created.
    page.route('**/Interface/entry.mjs', lambda r: r.fulfill(content_type='text/javascript', body=''))
    page.goto('/')
    page.evaluate(FIXTURE)
    page.emulate_media(reduced_motion='reduce')

    def capture(name):
        if captures:
            page.screenshot(path=OUT / (name + '.png'))

    def show(lang, path, screen='journal', large=False):
        page.evaluate('([l,p,s,b])=>{review.seed(l,p,b);review.open(s)}', [lang, path, screen, large])
        page.evaluate('document.fonts.ready')
        fits(screen)

    def action(name):
        return page.locator(f'[data-action="{name}"]')

    def fits(screen):
        metric = page.evaluate("""() => {
            const ui = document.querySelector('#interface')
            const list = [...document.querySelectorAll('.letter-leaf,.letter-tabs,.letter-card,.slot-story,.dialogue,.route-actions')]
            return [ui.scrollWidth-ui.clientWidth,...list.map(e=>e.scrollWidth-e.clientWidth)]
        }""")
        assert max(metric) <= 1, (screen, page.viewport_size, metric)

    for lang, width, height, large in [('en', 1280, 720, False), ('pt', 1280, 720, False),
                                      ('pt', 390, 844, True), ('en', 320, 640, False)]:
        page.set_viewport_size({'width': width, 'height': height})
        title = 'A terceira batida' if lang == 'pt' else 'The Third Knock'
        table = 'A banca virada' if lang == 'pt' else 'The Overturned Table'
        key = f'{lang}-{width}'
        show(lang, '', large=large)
        expect(page.locator('.letter-card h2')).to_have_text(title)
        expect(page.locator('.letter-receipt')).to_contain_text(table)
        capture(key + '-opening')
        action('letter-past').focus()
        page.keyboard.press('Enter')
        expect(page.locator('.letter-prior')).to_have_count(3)
        expect(page.locator('.ledger-list')).to_be_visible()
        expect(page.locator('.ledger-list')).to_contain_text(table)
        expect(page.locator('.letter-prior-pay')).to_have_count(3)
        fits('earlier')
        action('language').click()
        expect(page.locator('.ledger-list')).to_be_visible()
        action('language').click()
        action('letter-now').click()
        expect(page.locator('.letter-face:visible')).to_have_count(1)
        show(lang, 'kin relay clean keep workers plain', large=large)
        expect(action('knock-resume')).to_be_visible()
        expect(action('withdraw')).to_be_visible()
        expect(action('notes')).to_have_count(0)
        expect(action('pack')).to_have_count(0)
        expect(action('character')).to_have_count(0)
        action('map').click()
        expect(page.locator('.destination')).to_have_count(1)
        expect(action('visit')).to_have_count(0)
        expect(action('follow')).to_have_count(0)
        fits('map')
        action('withdraw').click()
        assert page.evaluate('review.played && review.withdrawn')
        page.evaluate("review.open('pause')")
        expect(action('withdraw')).to_be_visible()
        page.evaluate("review.open('help')")
        expect(page.locator('.manual')).to_contain_text('W + F')
        fits('help')
        show(lang, 'kin', screen='talk', large=large)
        expect(page.locator('.reply')).to_have_count(4)
        show(lang, THIRD, large=large)
        expect(page.locator('.letter-card')).to_contain_text('+56 XP')
        expect(page.locator('.letter-card')).to_contain_text('+4')
        expect(action('letter-3')).to_have_attribute('aria-pressed', 'true')
        expect(action('map-irene')).to_be_visible()
        expect(action('notes')).to_be_visible()
        capture(key + '-complete')
        for n in [2, 1, 3]:
            action('letter-' + str(n)).click()
            expect(page.locator('.letter-face:visible blockquote')).to_have_text(
                page.evaluate('i=>review.l(review.c.knock.history[i].letter)', n - 1))
            fits('letter')
        action('map-irene').click()
        expect(action('irene')).to_have_attribute('aria-current', 'true')
        expect(action('follow')).to_be_enabled()
        expect(action('visit')).to_be_enabled()
        fits('map offered')
        show(lang, THIRD + ' round kin plain crowd share', large=large)
        expect(action('letter-4')).to_have_attribute('aria-pressed', 'true')
        expect(page.locator('.letter-tabs button')).to_have_count(5)
        show(lang, THIRD + ' round kin plain crowd share round', large=large)
        expect(page.locator('.letter-tabs button')).to_have_count(6)
        expect(action('letter-now')).to_have_attribute('aria-pressed', 'true')
        for slot, path in enumerate(['', 'workers plain', THIRD]):
            page.evaluate('([s,p])=>{review.seed(review.lang,p);review.capture(s)}', [slot, path])
        page.evaluate("review.open('slots')")
        expect(page.locator('.slot-story')).to_have_count(3)
        expect(action('slot-0')).to_contain_text(table)
        expect(action('slot-1')).to_contain_text(title + ' · I · ')
        expect(action('slot-2')).to_contain_text(title + ' · ')
        fits('slots')
        capture(key + '-slots')
        print('Checked', key, 'large text' if large else 'standard', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true', help='Save local QA images under Work/Story/QA/Letters')
    args = parser.parse_args()
    if args.captures:
        OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        try:
            check(page, args.captures)
        except Exception:
            if args.captures:
                page.screenshot(path=OUT / 'failure.png')
            raise
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors. Check the log.')


if __name__ == '__main__':
    main()
