"""Rehearse the live costume, motion, inspection and export controls."""
from pathlib import Path
import json
import sys

from views import browser_page, WORK

OUT = WORK / 'Chronicle' / 'Workshop'
sys.path.append(str(Path(__file__).resolve().parents[1] / 'Characters'))
from costume import read_cast


def exercise():
    OUT.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(1392, 840, errors=errors) as page:
        page.set_default_timeout(12500)
        page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{
            async writeText(text) { window.copiedPose = text }
        }})""")

        def click(key):
            page.locator(f'[data-action="{key}"]').first.click()

        def capture(name):
            page.wait_for_timeout(225)
            page.screenshot(path=OUT / (name + '.png'), animations='disabled')
            layout = page.evaluate("""() => [...document.querySelectorAll(
              '#inspector,.entries,.line-up,#score,#top,.contents,.cameras,.looks,.settings,.switcher')]
              .filter(n => n.scrollWidth > n.clientWidth+2 && !n.classList.contains('entries'))
              .map(n => [n.id || n.className, n.scrollWidth - n.clientWidth])""")
            print(name, page.evaluate("""() => {
                const {id,clip,prop,time} = window.workshop?.desk || {}
                return [id,clip,prop,time?.toFixed(3)]
            }"""), 'overflow', layout, flush=True)
            assert not layout, layout

        def active(key):
            page.wait_for_function("""id => window.workshop?.desk.id === id &&
                document.querySelector('#view-id span')?.textContent === id+'.glb'""", arg=key)
        try:
            page.goto('/workshop.html?inspect=1&asset=anna&clip=show_loaf&time=1.2')
            active('anna')
            page.locator('.thumbnail canvas').nth(3).wait_for()
            capture('01-studio')
            click('view-grip')
            click('cue')
            assert page.evaluate('window.workshop.desk.time') == 1.2
            click('next')
            assert abs(page.evaluate('window.workshop.desk.time') - 1.2 - 1/30) < 1.e-5
            click('prev')
            capture('02-hand')
            click('view-bust')
            click('tab-outfit')
            swatch = page.locator('[data-dye="dye"]')
            def paint(code):
                swatch.evaluate("""(input, code) => {
                    input.value = code
                    input.dispatchEvent(new Event('input'))
                    input.dispatchEvent(new Event('change'))
                }""", code)
            before = swatch.input_value()
            paint('#297674')
            click('save-trial')
            capture('03-trial')
            page.locator('#undo').click()
            assert swatch.input_value() == before
            page.locator('#redo').click()
            assert swatch.input_value() == '#297674'
            with page.expect_download() as saved:
                click('export')
            trial = OUT / 'trial.json'
            saved.value.save_as(trial)
            assert read_cast(trial)['anna']['dye'] == '#297674'
            click('reset-cast')
            assert swatch.input_value() == before
            page.locator('input[type=file]').set_input_files(trial)
            page.wait_for_function("window.workshop.books.data.anna.dye === '#297674'")
            click('reset-cast')
            click('load-trial')
            assert swatch.input_value() == '#297674'
            data = json.loads(trial.read_text('utf8'))
            data['anna']['age'] = -1
            page.locator('input[type=file]').set_input_files({
                'name': 'invalid.json', 'mimeType': 'application/json', 'buffer': json.dumps(data).encode()})
            page.wait_for_function("document.getElementById('message').textContent.includes('rejected')")
            assert page.evaluate('window.workshop.books.data.anna.age') > 0
            click('tab-light')
            click('light-lamp')
            page.locator('.portrait-light summary').click()
            assert page.locator('[data-material=amount]').input_value() == '1'
            click('portrait-compare')
            assert page.evaluate('window.workshop.library.portraits.settings.amount') == 0
            click('portrait-compare')
            assert page.evaluate('window.workshop.library.portraits.settings.amount') == 1
            page.locator('[data-material=cloth]').fill('1.45')
            page.locator('.portrait-light summary').click()
            capture('04-lamp')
            with page.expect_download() as shot:
                click('png')
            shot.value.save_as(OUT / 'cutout.png')
            assert (OUT / 'cutout.png').stat().st_size > 20000
            click('asset-player')
            active('player')
            page.locator('#motion').select_option('attack')
            page.locator('#prop').select_option('sword')
            click('cue')
            if page.evaluate("!!window.workshop.library.assets.quilted"):
                click('tab-outfit')
                page.locator('[data-garment=armor]').select_option('quilted')
                page.locator('[data-garment=accessory]').select_option('sash')
                assert page.evaluate('window.workshop.desk.worn') == ['quilted','sash_quilted']
                capture('05-tailoring')
                click('tab-pose')
            capture('05-sword')
            target = page.evaluate('window.workshop.desk.time')
            click('pose-url')
            page.wait_for_function("document.getElementById('message').textContent.length > 0")
            pose = page.evaluate('window.copiedPose')
            assert 'asset=player' in pose and 'prop=sword' in pose
            page.goto(pose + '&inspect=1')
            active('player')
            assert abs(page.evaluate('window.workshop.desk.time') - target) < .00001
            assert page.evaluate('window.workshop.desk.light.angle') == -51
            assert page.evaluate('window.workshop.library.portraits.settings.cloth') == 1.45
            if page.evaluate("!!window.workshop.library.assets.quilted"):
                assert page.evaluate('window.workshop.desk.worn') == ['quilted','sash_quilted']
                click('tab-outfit')
                page.locator('[data-garment=accessory]').select_option('wraps')
            click('asset-player_view')
            active('player_view')
            if page.evaluate("!!window.workshop.library.assets.wraps_view"):
                assert page.evaluate('window.workshop.desk.worn') == ['wraps_view']
            click('cue')
            capture('06-hands')
            click('props')
            click('asset-coin')
            active('coin')
            capture('07-coin')
            click('asset-board')
            active('board')
            capture('08-board')
            click('people')
            click('asset-zoe')
            active('zoe')
            click('cue')
            assert page.evaluate('window.workshop.desk.time') == 4.25
            capture('08-gallery')
            assert page.evaluate("""() => {
              const {actor, floor} = window.workshop.desk
              return actor.cord.visible && actor.cord.scale.y > 3 && !floor.visible
            }""")
            click('view-grip')
            capture('08-knot')
            page.locator('#motion').select_option('idle')
            assert page.evaluate('!window.workshop.desk.actor.cord.visible')
            click('asset-stranger')
            active('stranger')
            click('cue')
            click('view-bust')
            capture('08-proof')
            if page.evaluate('!!workshop.library.assets.maria'):
                for actor, clip, prop in [('changer','rub_coin','coin'), ('changer','show_purse','purse_light'),
                                          ('maria','show_purse','purse_heavy'), ('maria','return_purse','purse_heavy'),
                                          ('petros','shove',None), ('petros','ready',None)]:
                    click('asset-'+actor)
                    active(actor)
                    page.locator('#motion').select_option(clip)
                    if prop:
                        click('cue')
                    assert page.evaluate('workshop.desk.prop || null') == prop
                    capture('08-'+actor+'-'+clip)
                    click('tab-outfit')
                    assert page.evaluate('Object.keys(workshop.books.data).length === 9')
                    click('tab-pose')
            click('asset-irene')
            active('irene')
            click('lang')
            click('cue')
            for w, h in [(1080,700),(870,640),(768,1024),(390,844),(320,568)]:
                page.set_viewport_size({'width': w, 'height': h})
                capture('09-pt-' + str(w))
            page.locator('#inspector').scroll_into_view_if_needed()
            capture('10-pt-settings')
        except Exception:
            page.screenshot(path=OUT / 'failure.png')
            print('Failed on', page.locator('body').inner_text()[:500], flush=True)
            raise
    if errors:
        raise RuntimeError(f'{len(errors)} browser errors')


if __name__ == '__main__':
    exercise()
