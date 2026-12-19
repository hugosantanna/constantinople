"""Play the street loom in a temporary profile and inspect the roller in both views."""
import argparse
from urllib.parse import urlencode
from views import WORK, browser_page
from trial_cast import capture_argument


def study(page, args):
    site = page.locator('[data-action="interact"]')
    control = lambda key: page.locator('[data-loom="' + key + '"]')
    page.goto('/?' + urlencode(dict(inspect=1, practice='loom', ending=args.ending,
                                  profile=args.profile, hour=args.hour, lang=args.lang, weather=args.weather)),
              wait_until='domcontentloaded')
    page.wait_for_function('window.chronicle?.screen==="play" && chronicle.c?.band?.ready')
    storage = page.evaluate('JSON.stringify(localStorage)')
    def capture(name):
        assert page.evaluate('''()=>{
            const ui=document.querySelector('#interface')
            return ui.scrollWidth<=ui.clientWidth+2
        }'''), name
        page.screenshot(path=args.output / (name + '.png'))
    def wait(label):
        page.wait_for_function('name=>chronicle.screen===name', arg=label)
    def frame():
        if page.evaluate('chronicle.screen==="play"'):
            page.wait_for_function('''()=>{
                const {stage,c}=chronicle, roll=stage.band
                return roll?.mesh?.visible && roll.state===c.band.state &&
                    roll.mesh.userData.draft===JSON.stringify(c.band.cloth)
            }''')
        page.evaluate('''async ()=>{for(let i=0;i<20;i++) await new Promise(r=>requestAnimationFrame(r))}''')
    def phase(name):
        page.wait_for_selector('[data-loom=frame][data-phase='+name+']')
    seat = page.evaluate('''()=>{const {c}=chronicle;return [c.band.ending, c.nearby()?.id,c.band.scene.fault,
        c.game.coins, c.game.xp, c.view.first, c.band.site.frame]}''')
    print('Roller', seat,flush=True)
    assert seat[:2] == [args.ending,'loom']
    frame()
    capture('front')
    page.keyboard.press('v')
    frame()
    capture('back')
    page.keyboard.press('v')
    page.keyboard.press('e')
    phase('locate')
    frame()
    capture('locate')
    if args.short:
        return
    for i in range(seat[2], 24):
        if i==seat[2]:
            control('row-'+str(i+1)).click()
        if i==23:
            phase('choose')
            control(args.mark).click()
        phase('lift')
        control('even' if i%2 else 'odd').click()
        phase('pass')
        control('pass').click()
        phase('beat')
        if i==seat[2]:
            capture('comb')
            page.keyboard.press('Escape')
            wait('play')
            site.click()
            phase('beat')
        control('beat').click()
    phase('finished')
    capture('finished')
    assert page.evaluate('chronicle.c.band.result.mark') == args.mark
    control('open-band').click()
    control('preset').select_option('quay')
    frame()
    capture('design')
    if args.preview:
        control('drape').click()
        control('folds').wait_for()
        frame()
        capture('drape')
        control('back-to-draft').click()
        wait('loom')
        before=page.evaluate('[chronicle.c.encode(),chronicle.c.time,chronicle.c.hour]')
        page.locator('[data-action="inspect-roller"]').click()
        wait('roller')
        roller=page.locator('.roller-controls')
        page.wait_for_function('''()=>{
            const {stage,c}=chronicle
            return stage.band.mesh?.userData.draft===JSON.stringify(c.band.state.draft)
        }''')
        frame()
        capture('roller')
        roller.locator('select').last.select_option('night')
        roller.locator('input').nth(0).fill('-26')
        roller.locator('input').nth(1).fill('2.6')
        frame()
        capture('close-night')
        roller.locator('select').last.select_option('day')
        roller.locator('input').nth(1).fill('5.5')
        frame()
        capture('detail')
        assert page.evaluate('chronicle.c.time')==before[1]
        assert page.evaluate('chronicle.c.hour')==before[2]
        assert not page.evaluate('chronicle.c.band.work')
        page.keyboard.press('Escape')
        wait('loom')
        page.wait_for_function('chronicle.stage.lighting.hour===chronicle.c.hour')
        assert page.evaluate('''saved=>{
            const json=s=>{const {savedAt,...other}=JSON.parse(s);return JSON.stringify(other)}
            return json(saved)===json(chronicle.c.encode())
        }''',before[0])
    page.locator('[data-action="show-draft"]').click()
    wait('play')
    frame()
    capture('custom')
    check=page.evaluate('''()=>{const {c}=chronicle;return [c.band.ending,c.band.result.mark,
        c.game.coins,c.game.xp,c.band.work?.warp,c.band.state.draft.warp]}''')
    assert check[:4]==[args.ending,args.mark,seat[3],seat[4]] and check[4]==check[5], check
    page.keyboard.press('e')
    page.locator('[data-action="show-band"]').click()
    wait('play')
    frame()
    capture('restored')
    assert page.evaluate('chronicle.c.band.work') is None
    page.keyboard.press('j')
    wait('journal')
    page.locator('[data-action="map-loom"]').click()
    wait('map')
    frame()
    assert page.evaluate('''()=>{
        const row=document.querySelector('.destinations .chosen')
        const bounds=row.parentElement.getBoundingClientRect(), r=row.getBoundingClientRect()
        return row.dataset.action==='loom' && r.top+1>=bounds.top && r.bottom<=bounds.bottom+1
    }''')
    capture('map')
    assert storage==page.evaluate('JSON.stringify(localStorage)')
    print('Verified',check,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--height',type=int,default=720)
    p.add_argument('--ending',default='third')
    p.add_argument('--hour',default='day')
    p.add_argument('--weather',default='clear')
    p.add_argument('--profile',default='high')
    p.add_argument('--lang',default='en')
    p.add_argument('--mark',choices=['match','sign'],default='sign')
    p.add_argument('--short',action='store_true')
    p.add_argument('--preview',action='store_true')
    capture_argument(p,WORK/'Chronicle'/'Band')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    errors=[]
    with browser_page(args.width,args.height,errors=errors) as page:
        try:
            study(page,args)
        except Exception:
            print('Last state',page.evaluate('''()=>({screen:window.chronicle?.screen,
                text:document.body.innerText.slice(0,420)})'''))
            page.screenshot(path=args.output/'failure.png')
            raise
    if errors:
        raise RuntimeError(errors[:4])


if __name__=='__main__':
    main()
