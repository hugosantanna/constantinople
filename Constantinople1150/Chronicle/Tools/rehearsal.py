"""Exercise a real dialogue take, exact frame links and narrow layouts."""
from pathlib import Path
import argparse

from views import browser_page, WORK
from serve import MOUNTS


def review(out, lang, profile):
    errors = []
    out.mkdir(exist_ok=True, parents=True)
    with browser_page(1360, 770, errors=errors) as page:
        page.set_default_timeout(40000)
        page.add_init_script("""Object.defineProperty(navigator,'clipboard',
          {value:{writeText:async url=>window.copied=url}})""")

        def click(name):
            page.locator('[data-action="' + name + '"]').click()

        def set_num(name, value):
            page.locator('#' + name).evaluate("""(e,n)=>{
              e.value=n
              e.dispatchEvent(new Event('input',{bubbles:true}))
            }""", value)

        def settle():
            page.evaluate("""async () => {
              await document.fonts.ready
              for(let i=0;i<4;i++) await new Promise(requestAnimationFrame)
            }""")

        def check(node):
            page.wait_for_selector('body[data-node="' + node + '"]', state='attached')
            settle()

        def capture(name, full=False):
            settle()
            info = page.evaluate("""() => {
              const {actor,stage:s} = take
              const eye = actor.eyes.getWorldPosition(s.camera.position.clone()).project(s.camera)
              return { action:actor.current,t:actor.lineTime,eyes:eye.toArray().map(n=>+n.toFixed(5)),
                gap:document.documentElement.scrollWidth-innerWidth,
                pose:actor.attention.fields.flatMap(({target})=>target.toArray().map(n=>+n.toFixed(5))) }
            }""")
            assert info['gap'] <= 2, (name,info['gap'])
            page.screenshot(path=out / f'{name}.png', full_page=full)
            return info

        try:
            base = '/Tools/rehearsal.html?inspect=1&profile=' + profile + '&lang=' + lang
            page.goto(base + '&node=oven&t=1.08', wait_until='domcontentloaded')
            check('oven')
            initial = capture('offer')
            assert initial['action'] == 'show_loaf'
            click('hands')
            capture('hands')
            click('mouth')
            assert capture('mouth')['pose'] == initial['pose']
            click('portrait')
            click('original')
            unposed = capture('raw')
            assert unposed['pose'] != initial['pose']
            page.keyboard.press('b')
            set_num('time', 8)
            settle()
            set_num('time', 1.08)
            assert capture('return')['pose'] == initial['pose']
            page.locator('#phrases button').nth(1).click()
            assert page.locator('#phrases .current').get_attribute('data-beat') == '1'
            click('after')
            settle()
            before = float(page.locator('#time').input_value())
            click('before')
            assert .032 < before - float(page.locator('#time').input_value()) < .035
            page.locator('#rate').select_option('0.5')
            click('play')
            page.wait_for_function('(s)=>Number(document.querySelector("#time").value)>s+.1', arg=before)
            click('play')
            set_num('tempo', .83)
            set_num('contact', .69)
            set_num('attention', .67)
            set_num('emphasis', .83)
            set_num('time', 2.82)
            pose = capture('adjust')
            click('share')
            page.wait_for_function('!!window.copied')
            url = page.evaluate('window.copied')
            assert 't=2.820' in url and 'contact=0.69' in url and 'tempo=0.83' in url
            assert 'inspect' not in url
            play = page.locator('.play-game').get_attribute('href')
            assert 'contact=0.69' in play and 'node=' not in play
            page.goto(url + '&inspect=1', wait_until='domcontentloaded')
            check('oven')
            assert capture('restored')['pose'] == pose['pose']
            click('reset')
            assert page.locator('#tempo').input_value() == '1'
            for site,node,line in [('irene','loom','needle'),('leon','staff','won'),
                                   ('well','shutter','rope'),('milion','arch','proof')]:
                page.select_option('#role',site)
                check(node)
                page.select_option('#node',line)
                check(line)
                if line == 'rope':
                    click('street')
                    set_num('time',4.25)
                    assert capture('catch')['action']=='lower_tablet'
                    click('portrait')
                    set_num('time',.55)
                else:
                    set_num('time',2.15)
                pic = capture(line)
                assert max(abs(v) for v in pic['eyes']) < 1, (site,pic['eyes'])
            page.select_option('#hour','night')
            page.wait_for_function('take.stage.lighting.hour==="night" && document.querySelector("#loading").hidden')
            capture('night')
            click('lang')
            for width,height in [(1060,660),(890,650),(640,740),(390,844),(320,568)]:
                page.set_viewport_size(dict(width=width,height=height))
                capture('portrait-'+str(width), True)
            assert page.evaluate('localStorage.length') == 0
        except Exception:
            page.screenshot(path=out / 'failure.png', full_page=True)
            raise
    if errors:
        raise RuntimeError(errors[:2])
    print('Dialogue camera, timing, direction, hands, tablet, rewind, sharing and layouts passed', lang)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=['en','pt'], default='en')
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    parser.add_argument('--library',type=Path,help='Trial character set within Work/Characters')
    args = parser.parse_args()
    if args.library:
        folder = args.library.resolve()
        if not folder.is_relative_to((WORK/'Characters').resolve()) or not (folder/'manifest.json').is_file():
            parser.error('Choose a prepared cast')
        MOUNTS['assets/characters/'] = folder
    review(WORK / 'Chronicle' / 'Rehearsal' / args.lang, args.lang, args.profile)
