"""Inspect exact courier marks through the game's own camera and cast.

This is a blocking study. It advances the real campaign from the start of
the rehearsal with fixed input. Use knock_journey.py for live playthroughs.
"""
import argparse
from urllib.parse import urlencode
from trial_cast import cast_argument, capture_argument, trial_cast
from views import WORK, browser_page


START = """async ({side,steady,part})=>{
  const a=chronicle,c=a.c,e=c.encounter,stage=a.stage
  const pause=document.createElement('dialog')
  pause.hidden=true
  pause.open=true
  pause.style.display='none'
  document.body.append(pause)
  a.sound.set(0)
  if (steady) stage.options.bob=0
  if (side==='left') stage.options.shoulder=-.39
  const {tryMove}=await import('/Engine/letter-trace.mjs')
  // The sprint leaves just enough breath for a late deflection. The full
  // guard costs more, so walk the first leg for the early block take.
  const act=()=>c.step(.01,tryMove(e,part==='lost'?'risk':part==='block'?'walk':'rush'))
  const pass=part==='gallery'
  while (c.encounter && e.elapsed<69 && !(pass ? e.pass?.gallery : e.grab)) {
    act()
  }
  if (!c.encounter || !(pass ? e.pass?.gallery : e.grab)) throw Error('Requested mark not reached')
  const mark=e.grab
  const reference=e.elapsed
  const A=stage.cast.actors, player=A.player,z=A.zoe
  const show=dt=>{stage.paint(c,dt,a.stageState());a.hud.update()}
  const age=()=>pass ? e.pass?.time||0 : e.elapsed-reference
  const wait=()=>new Promise(resolve=>requestAnimationFrame(resolve))
  window.arrival=()=>{
    while(c.encounter && e.elapsed-reference<17) act()
    for(let i=0;i<8;i++) show(.04)
    return {near:c.nearby()?.id,holder:z.equipped,action:z.current,
      thread:!!z.cord?.visible,reply:c.knock.state.phase,visible:z.prop?.visible}
  }
  window.atMark=async(t,preload=false)=>{
    if(t>=0) {
      while(c.encounter && (pass && e.pass?.walking || age()+1e-8<t) && e.elapsed-reference<16) {
        if (part==='block') c.step(.01,{guard:true})
        else act()
      }
    }
    if (!c.encounter) throw Error('Performance ended before '+t)
    show(.04)
    if(preload) {
      for(let i=0;i<20;i++) {await wait();show(.02)}
    }
    // Resolve the same target pose as a paused animation scrubber. The
    // previous inspected mark may be several frames earlier in the clip.
    for(let i=0;i<4;i++) show(.04)
    await wait()
    show(0)
    const eye=o=>o.getWorldPosition(stage.camera.position.clone())
    const ndc=o=>o ? eye(o).project(stage.camera).toArray() : null
    const owns=actor=>actor.object.visible && actor.equipped==='letter' && actor.prop?.visible
    const letter=owns(player) ? player.prop : owns(z) ? z.prop : null
    const knot=letter?.getObjectByName('cord')
    const point=knot && eye(knot)
    const line=z.cord?.visible && z.cord
    const bottom=line && line.localToWorld(stage.camera.position.clone().set(0,-.5,0))
    return {time:age(),camera:stage.camera.position.toArray(),first:stage.first,
      player:stage.first ? stage.cast.arms?.current : player.current,
      eyes:ndc(player.eyes),other:pass ? z.current : A[mark.id].current,
      watcher:pass ? null : ndc(A[mark.id].eyes),reaction:e.reaction?.kind,
      arms:!!stage.cast.showHands,body:player.object.visible,
      letter:ndc(letter),holders:[player,z].filter(owns).map(o=>o.id),cord:!!line,
      gap:bottom && point ? point.distanceTo(bottom) : null,high:ndc(z.eyes),
      screen:a.screen,errors:stage.district.stats.errors}
  }
  return {p:c.player,clock:e.elapsed,pass:e.pass?.gallery,watch:mark?.id}
}"""


def study(page, args):
    query = dict(inspect=1, practice='letter', to='well', profile=args.profile, plan='plain',
                 hour=args.hour, weather=args.weather, build='porter', view=args.view)
    page.goto('/?' + urlencode(query), wait_until='domcontentloaded')
    page.wait_for_function('window.chronicle?.screen==="play" && chronicle.c?.encounter?.pass')
    print(page.evaluate(START, {'side': args.side, 'steady': args.steady, 'part': args.part}), flush=True)
    gallery = args.part == 'gallery'
    marks = ([-1,.18,.75,.99,1.,1.02,1.45,2.15,2.85,3.6,4.33,4.66,5.38] if gallery else
             [0,.23,.41,.42,.45,.58,.74,.87])
    if args.part == 'lost':
        marks += [.90, 1.25]
    for i, t in enumerate(marks):
        preload = i < 2 or t == 3.6
        data = page.evaluate('([t,warm])=>atMark(t,warm)', [t, preload])
        print(t, data, flush=True)
        page.screenshot(path=args.output / (args.part + '-' + str(i).zfill(2) + '.png'))
        assert not data['errors']
        if not gallery and args.framing:
            view = args.view == 'first'
            assert data['first'] == view and data['body'] != view, data
            assert data['arms'] == view, data
            if not view:
                for key in ['eyes', 'watcher']:
                    assert all(abs(x) < .94 for x in data[key][:2]), data
            if t < .42:
                assert data['player'] == 'brace' and data['other'] == 'reach', data
            else:
                kind, clip = dict(turn=('turned', 'catch_deflect'), block=('blocked', 'catch_absorbed'),
                                  lost=('broken', 'catch_unbraced'))[args.part]
                assert data['reaction'] == kind and data['player'] == clip, data
                if t < .90:
                    assert data['other'] == ('stagger' if kind == 'turned' else 'reach'), data
        if gallery and t >= 0:
            assert data['holders'] == (['player'] if t < 1 else ['zoe'])
            assert data['cord'] == (t < 4.65)
            if t >= 1 and data['cord']:
                assert data['gap'] < .00001
            if args.framing:
                assert all(abs(x) < .98 for x in data['letter'][:2]), data
                if t >= 4.33:
                    assert all(abs(x) < .98 for x in data['high'][:2]), data
    if gallery:
        arrived = page.evaluate('arrival()')
        print('Arrival', arrived, flush=True)
        page.screenshot(path=args.output / 'arrived.png')
        assert arrived == dict(near='well', holder='letter', action='show_letter',
                               thread=False, reply='reply', visible=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--part', choices=['gallery','turn','lost','block'], default='gallery')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    parser.add_argument('--hour', choices=['day','night','dawn','dusk'], default='day')
    parser.add_argument('--view', choices=['third','first'], default='third')
    parser.add_argument('--weather', choices=['clear','rain','passing','after','downpour'], default='clear')
    parser.add_argument('--side', choices=['right','left'], default='right')
    parser.add_argument('--steady', action='store_true')
    parser.add_argument('--framing', action='store_true')
    cast_argument(parser)
    capture_argument(parser, WORK / 'Chronicle' / 'Post' / 'Marks')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    errors = []
    with trial_cast(args.library), browser_page(args.width, args.height, errors=errors) as page:
        try:
            study(page, args)
        except Exception:
            page.screenshot(path=args.output / 'failure.png')
            raise
    if errors:
        raise RuntimeError(errors[:4])


if __name__ == '__main__':
    main()
