"""Check real controls, repeated samples and sharing in the street rehearsal."""
import argparse
from urllib.parse import parse_qs, urlparse

from trial_cast import capture_argument, cast_argument, trial_cast
from views import browser_page, WORK


def check(args):
    errors = []
    args.output.mkdir(exist_ok=True, parents=True)
    with trial_cast(args.library), browser_page(1310, 812, errors=errors) as page:
        page.set_default_timeout(14000)
        page.add_init_script("""Object.defineProperty(navigator,'clipboard',{value:{
            async writeText(text) {window.sharedTake=text}
        }})""")

        def open_take(url):
            page.goto(url, wait_until='domcontentloaded')
            page.wait_for_function('window.streetStudy', timeout=75000)
            page.wait_for_function('!streetStudy.stage.district.stats.loading', timeout=34000)

        def click(name):
            page.locator(f'[data-action="{name}"]:visible').first.click()

        def choose(key, value):
            page.locator(f'[data-field="{key}"]').select_option(value)

        def shot(name):
            page.wait_for_timeout(280)
            data = page.evaluate("""() => {
                const {exercise:f,stage:s,time}=streetStudy
                const overflow=[...document.querySelectorAll('main,aside,#transport,#script,#camera,#top,#keys')]
                  .filter(node=>node.clientWidth && node.scrollWidth>node.clientWidth+2).map(n=>n.id)
                const role=f.e.type==='rush'?'petros':'maria'
                const actor=s.cast.actors[role]
                return [f.finished,time,actor.current,actor.object.visible,
                    s.renderer.getContext().getError(),s.district.stats.errors,
                    document.documentElement.scrollWidth-innerWidth,overflow]
            }""")
            print(name, data, flush=True)
            assert data[3:] == [True, 0, 0, 0, []], data
            if args.captures:
                page.screenshot(path=args.output/(name+'.png'), animations='disabled')
            return data

        def sample():
            return page.evaluate("""() => {
                const {exercise,stage}=streetStudy
                const pose=id=>{
                    const a=stage.cast.actors[id]
                    const hand=a.object.getObjectByName('grip_r')||a.eyes
                    return [a.current,hand.matrixWorld.elements.map(v=>+v.toFixed(5))]
                }
                return [exercise.finished,exercise.e.elapsed,exercise.c.game.stamina,
                        exercise.c.player.x,exercise.c.player.y,pose('player'),pose('petros'),pose('maria')]
            }""")

        try:
            open_take('/Tools/exchange.html?inspect=1&profile='+args.profile)
            assert shot('opening')[:3] == ['held', 2.94, 'shove']
            click('camera-close')
            shot('hands')
            before = sample()
            click('event-626')
            assert shot('second')[:2] == ['held', 6.26]
            click('contact')
            shot('rewind')
            assert sample() == before
            click('camera-eyes')
            shot('eyes')
            # Both passes use the actual camera and decoded GLBs. At contact
            # the two pairs of hands should coincide in district coordinates.
            mount = page.evaluate("""() => {
                const {cast:{arms,actors:{player},handsCamera},camera}=streetStudy.stage
                if(!arms?.clips.brace?.eye)return null
                const parts=['hand','middle_03','index_03','thumb_03','upperarm']
                function position(actor,part){
                    const item=actor.object.getObjectByName(part)
                    return item.getWorldPosition(item.position.clone())
                }
                let worst=0
                for(const part of parts)for(const side of ['_r','_l']){
                    const a=position(player,part+side),b=position(arms,part+side)
                    worst=Math.max(worst,a.distanceTo(b))
                }
                return [worst*1000,camera.fov,handsCamera.fov]
            }""")
            if mount:
                print(f'Guard alignment {mount[0]:.4f} mm across ten joints',flush=True)
                assert mount[0]<.01 and mount[1]==mount[2],mount
            choose('weather', 'passing')
            page.wait_for_function('!streetStudy.stage.rain.pending')
            assert page.evaluate('streetStudy.stage.rain.clock.profile.name') == 'passing'
            shot('rain')
            click('camera-high')
            shot('high')
            choose('take', 'turn')
            assert shot('turned')[0] == 'held'
            choose('build', 'porter')
            choose('favor', 'circle')
            assert shot('circle')[1] == 3.22
            choose('hour', 'dawn')
            choose('take', 'still')
            assert shot('unguarded')[0] == 'broken'
            click('language')
            if page.locator('[data-action="camera-bowl"]').count():
                click('camera-bowl')
                def inspect_bowl(offset,name):
                    page.evaluate("""delta => {
                        const {exercise,seek}=streetStudy
                        const mark=exercise.marks.find(m=>m.target==='leon')
                        seek(mark.time+delta)
                    }""",offset)
                    shot(name)
                    return page.evaluate("""()=>{
                        const a=streetStudy.stage.cast.actors.leon
                        if(a.equipped!=='coin_bowl')throw Error('Leon dropped the bowl')
                        return a.clips.save_bowl.toss.map(n=>a.prop.getObjectByName(n).position.y)
                    }""")
                at_rest=inspect_bowl(0,'dish')
                flying=inspect_bowl(.16,'toss')
                assert all(y-y0>.03 for y,y0 in zip(flying,at_rest))
                assert inspect_bowl(.67,'catch')==at_rest
                assert inspect_bowl(.16,'repeat')==flying
                page.set_viewport_size(dict(width=320,height=568))
                shot('pt-bowl')
                page.set_viewport_size(dict(width=1310,height=812))
            click('camera-street')
            choose('act', 'chase')
            choose('take', 'call')
            for w,h in [(940,665),(768,1024),(390,844),(320,568)]:
                page.set_viewport_size(dict(width=w,height=h))
                shot('pt-'+str(w))
            page.set_viewport_size(dict(width=1180,height=715))
            click('try')
            page.wait_for_function('streetStudy.recording')
            for k in ['Shift','w','f']:
                page.keyboard.down(k)
            page.wait_for_function('streetStudy.exercise.e.phase==="run"')
            shot('moving')
            page.wait_for_function('!streetStudy.recording',timeout=30000)
            for k in ['Shift','w','f']:
                page.keyboard.up(k)
            assert shot('caught')[0] == 'caught'
            after = sample()
            click('share')
            link = page.evaluate('window.sharedTake')
            fields = parse_qs(urlparse(link).query)
            assert fields['take']==['own'] and fields['keys'] and fields['lang']==['pt']
            assert fields['weather']==['passing'] and fields['phase']==['62']
            open_take(link+'&inspect=1')
            shot('returned')
            assert sample()==after
            click('try')
            page.keyboard.press('Escape')
            assert not page.evaluate('streetStudy.recording')
            assert page.evaluate('localStorage.length')==0
            assert not errors, errors
        except Exception:
            page.screenshot(path=args.output/'failure.png', full_page=True)
            raise


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile',choices=('high','light','study'),default='high')
    parser.add_argument('--captures',action='store_true')
    cast_argument(parser)
    capture_argument(parser,WORK/'Chronicle'/'Exchange'/'Street')
    check(parser.parse_args())
