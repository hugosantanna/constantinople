"""Exercise the live staff lesson, both cameras and its isolated timing viewer."""
import argparse
import json
from urllib.parse import urlencode
from views import WORK, browser_page
from trial_cast import trial_cast, cast_argument, capture_argument


def study(page, args):
    out=args.output
    page.set_default_timeout(45000)
    page.goto('/?'+urlencode(dict(practice='staff',inspect=1,profile=args.profile,
                                 hour=args.hour,lang=args.lang,weather=args.weather,tempo=args.tempo)),
              wait_until='domcontentloaded')
    page.wait_for_function('["problem","play"].includes(window.chronicle?.screen)')
    assert page.evaluate('chronicle.screen==="play" && !!chronicle.c?.lesson')
    visit=page.evaluate('JSON.stringify(localStorage)')
    key=page.keyboard.press
    def sel(name):
        return page.locator('[data-action="'+name+'"]')
    def wait(js):
        page.wait_for_function('()=>{const e=chronicle.c.lesson;return '+js+'}')
    def settle(n=8):
        page.evaluate('async n=>{while(n-->0) await new Promise(requestAnimationFrame)}',n)
    def pic(name):
        page.screenshot(path=out/(name+'.png'))
        print(name,flush=True)
    def board(label):
        page.wait_for_function('document.querySelector(".staff-study")?.open')
        settle()
        assert page.evaluate('''()=>{const node=document.querySelector('.staff-study')
          return node.scrollWidth<=node.clientWidth+2}''')
        pic(label)
    def start():
        page.wait_for_function('chronicle.screen==="play"')
        assert page.evaluate('''()=>{const {stage}=chronicle
          return stage.cast.staffReady && !stage.district.stats.errors}''')
    start()
    settle(20)
    lamp=page.evaluate('''()=>{const a=chronicle.stage.practiceLight,g=a.model?.geometry
      return {body:a.stand,total:g?.index.count,lit:g?.drawRange.count===Infinity,
         visible:a.model?.visible,rain:chronicle.stage.rain.sound.rain||0}}''')
    assert lamp['visible'] and 0<lamp['body']<lamp['total'],lamp
    if args.weather in ('clear','rain'):
        assert lamp['lit']==(args.hour in ('dusk','night') and args.weather=='clear'),lamp
    print(lamp,flush=True)
    pic('wide')
    key('v')
    settle()
    assert page.evaluate('chronicle.stage.first && chronicle.stage.cast.arms.object.parent===chronicle.stage.scene')
    pic('eyes')
    key('v')
    key('w')
    wait('e.close && !e.step')
    pic('reach')
    saved=page.evaluate('[chronicle.c.time,chronicle.c.encode()]')
    key('F4')
    board('wood')
    if not args.short:
        change=sel('change-take')
        change.click()
        tune=lambda key: page.locator('[data-field="'+key+'"]')
        tune('yaw').fill('-93')
        tune('scale').fill('2.05')
        tune('elevation').fill('1.63')
        tune('hour').select_option('day')
        assert page.evaluate('''()=>{const a=chronicle.stage.practiceLight
            return a.model.geometry.drawRange.count===a.stand}''')
        assert page.locator('.stroke-actions a').get_attribute('href')=='/Story/staff-audio.html?lang='+args.lang
        pic('setup')
        change.click()
        pic('wood-side')
        change.click()
        with page.expect_download() as request:
            sel('staff-data').click()
        actual=request.value
        actual.save_as(out/'take.json')
        take=json.loads((out/'take.json').read_text())
        assert take['version']==1 and take['hz']==100
        assert len(take['stamps'])==127
        assert take['stamps'][60]['leon']['action']=='staff_answer'
        assert take['point'] and take['view'] and take['casts']['player']
        tune('actor').select_option('leon')
        tune('target').select_option('linen')
        tune('weight').select_option('light')
        change.click()
        pic('sleeve')
        key('v')
        settle()
        pic('sleeve-eyes')
        sel('commit-frame').click()
        assert page.locator('.stroke-range').input_value()=='20'
        sel('impact-frame').click()
        assert page.locator('.stroke-range').input_value()=='32'
        key('v')
        change.click()
        tune('target').select_option('air')
        change.click()
        pic('air')
        sel('stroke-play').click()
        page.wait_for_function('document.querySelector(".stroke-range").value==="86"')
        key('Escape')
    else:
        key('F4')
    page.wait_for_function('!document.querySelector(".staff-study")')
    assert page.evaluate('''([time,save])=>{
        const info=s=>{const {savedAt,time,...other}=JSON.parse(s);return JSON.stringify(other)}
        return info(chronicle.c.encode())===info(save) && chronicle.c.time-time<.9
    }''',saved)
    start()
    if args.short:
        return
    def hit(what):
        if args.click:
            sel(dict(z='tap',c='press',x='catch',e='three')[what]).click()
        else:
            key(what)
    hit('z')
    wait('e.phase==="lead" && e.cue==="bind"')
    pic('pressure')
    hit('c')
    wait('e.phase==="lead" && e.cue==="read"')
    key('Escape')
    page.wait_for_function('chronicle.screen==="pause"')
    key('Escape')
    page.wait_for_function('chronicle.screen==="play"')
    def answer():
        wait('e.parry && e.clock>=6')
        hit('x')
        wait('e.verdict==="caught"')
        hit('z')
    answer()
    wait('e.intermission')
    pic('ready')
    hit('e')
    answer()
    wait('e.round===1 && e.phase==="lead"')
    hit('z')
    wait('e.round===2 && e.phase==="lead"')
    hit('c')
    wait('e.verdict==="pressed"')
    hit('z')
    wait('e.phase==="score"')
    pic('three')
    assert page.evaluate('chronicle.c.staff')==dict(v=1,wins=1,best=0)
    assert page.evaluate('chronicle.c.lesson.result')=='player'
    assert page.evaluate('JSON.stringify(localStorage)')==visit
    print('Verified',args.lang,args.profile,args.width,args.height,'3-0',flush=True)


def campaign(page,args):
    page.set_default_timeout(60000)
    key=page.keyboard.press
    def click(name):
        page.locator(f'[data-action="{name}"]:visible').first.click()
    def wait(state):
        page.wait_for_function('()=>{const {c,screen}=chronicle,e=c?.lesson;return '+state+'}')
    def pic(name):
        page.screenshot(path=args.output/(name+'.png'))
        print(name,flush=True)
    def ledger():
        return page.evaluate('''()=>{const {c}=chronicle
            const {coins,xp,equipment,inventory,hp}=c.game
            return [coins,xp,equipment,inventory,hp,c.story,c.table.serialize(),c.knock.serialize(),c.status.stage]}''')
    def resume():
        page.reload(wait_until='domcontentloaded')
        click('continue')
        wait('screen==="play" && c.nearby()?.id==="leon" && !e')
        assert ledger()==before
    page.goto('/?'+urlencode(dict(inspect=1,profile=args.profile,lang=args.lang)),wait_until='domcontentloaded')
    mute='Mute' if args.lang=='en' else 'Silenciar'
    page.locator(f'button[aria-label="{mute}"]:visible').first.click()
    for k in ('new','runner','enter'):
        click(k)
    wait('screen==="play"')
    key('m')
    click('leon')
    click('visit')
    wait('screen==="play"')
    before=ledger()
    key('e')
    wait('screen==="talk"')
    pic('offer')
    click('borrow')
    wait('screen==="play" && !!e')
    key('w')
    wait('e.close && !e.step')
    key('z')
    wait('e.phase==="swing"')
    key('Escape')
    wait('screen==="pause"')
    pic('paused')
    click('withdraw')
    wait('screen==="play" && !e && c.nearby()?.id==="leon"')
    assert ledger()==before
    key('e')
    click('borrow')
    key('w')
    wait('e.close && !e.step')
    key('z')
    wait('e.cue==="bind"')
    key('c')
    wait('e.parry && e.clock>=6')
    key('x')
    wait('e.verdict==="caught"')
    key('z')
    wait('e.phase==="complete"')
    pic('lesson')
    assert page.evaluate('chronicle.stage.practiceLight.model?.visible')
    assert page.evaluate('chronicle.c.staff')==dict(v=1,wins=0,best=None)
    key('e')
    wait('e.match')
    key('Escape')
    wait('screen==="pause"')
    resume()
    key('e')
    wait('screen==="talk"')
    pic('rematch')
    click('three')
    wait('e?.match')
    wait('e.phase==="score"')
    assert page.evaluate('chronicle.c.lesson.result')=='leon'
    assert page.evaluate('chronicle.c.staff')==dict(v=1,wins=0,best=None)
    pic('lost')
    click('return-staff')
    wait('screen==="play" && !e')
    wait('!chronicle.stage.practiceLight.model?.visible')
    resume()
    key('e')
    click('spar')
    wait('screen==="offer" && !e')
    pic('old-offer')
    assert not page.evaluate('chronicle.stage.district.stats.errors')
    assert not page.evaluate('chronicle.stage.practiceLight.model?.visible')
    print('Verified campaign',args.lang,'withdraw, lesson, reload, loss, return and original offer',flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--height',type=int,default=720)
    p.add_argument('--hour',default='dawn')
    p.add_argument('--profile',default='high')
    p.add_argument('--weather',default='clear')
    p.add_argument('--lang',default='en')
    p.add_argument('--tempo',type=float,default=.74)
    p.add_argument('--click',action='store_true')
    p.add_argument('--short',action='store_true')
    p.add_argument('--campaign',action='store_true',help='Borrow, leave, reload, play a set and return the staffs')
    cast_argument(p)
    capture_argument(p,WORK/'Chronicle'/'Staff')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    errors=[]
    with trial_cast(args.library), browser_page(args.width,args.height,errors=errors) as page:
        try:
            if args.campaign:
                campaign(page,args)
            else:
                study(page,args)
        except Exception:
            print('Browser',errors[:4],flush=True)
            print('Last state',page.evaluate('''()=>{const e=window.chronicle?.c?.lesson
              return [window.chronicle?.screen,e?.cue,e?.phase,e?.clock,e?.score,document.body.innerText.slice(0,400)]}'''))
            page.screenshot(path=args.output/'failure.png')
            raise
    if errors:
        raise RuntimeError(errors[:4])


if __name__=='__main__':
    main()
