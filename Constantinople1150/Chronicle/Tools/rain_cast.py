"""Compare garment absorption in one frozen lighting and weather state."""
import argparse
from base64 import b64decode
from io import BytesIO
import json
from urllib.parse import urlencode

import numpy as np
from PIL import Image

from portraits import FRAME, MARKS
from views import browser_page, WORK


TRAVELLER = {
    'cloak': [-1.91, 1.24, .40, 1.14],
    'boots': [.55, .31, .75, .24],
    'vest': [1.61, 1.34, .55, 1.16],
    'hands': None,
}

PLAYER = """async ([name, view]) => {
    const first = name === 'hands'
    await window.shot('start', {first, time:.76})
    const {stage:s, game:c, state} = window.blocking
    const {camera, district, cast} = s
    const x=-148.28, y=126.348
    Object.assign(c.player, {x,y,z:c.ground.height(x,y),a:0})
    Object.assign(c.game.equipment, {armor:'quilted',accessory:first?'wraps':'sash'})
    c.view.a=0
    c.view.pitch=-.1
    s.paint(c,0,state)
    const actor = first ? cast.arms : cast.actors.player
    if (first ? !cast.showHands : !actor.object.visible) throw Error('Missing traveller')
    if (!actor.wearing?.includes(first?'wraps_view':'quilted')) throw Error('Missing fitting')
    if (view) {
      const p = actor.object.position, [dx,dy,dz,h] = view
      camera.position.set(p.x+dx,p.y+dy,p.z+dz)
      camera.lookAt(p.x,p.y+h,p.z)
      camera.fov=39
      camera.updateProjectionMatrix()
      camera.updateMatrixWorld()
      s.finish.tune({focus:Math.hypot(dx,dy-h,dz), aperture:1.4})
    }
    await Promise.all([district.warm(camera),s.crowd?.warm(c,camera)])
    s.crowd?.update(c,camera,0)
    district.update(camera,0)
    return {pose:actor.current, fittings:actor.wearing}
}"""

COMPARE = """async ([name, setup]) => {
    const {stage:s,game:c}=window.blocking
    const {renderer:r,portraits:t,cast,scene,camera,rain}=s
    const render=()=>{
        r.info.reset()
        s.finish.render(scene,camera)
        cast.renderArms(r,camera,s.lighting)
        const {calls,triangles}=r.info.render
        return {image:r.domElement.toDataURL('image/png').split(',')[1], calls,triangles}
    }
    if (setup) {
        // Keep lighting, water, camera, pose and drops identical across
        // the first opt-in recompile. Check zero against the dry program.
        rain.clock.paused=true
        if (!await rain.set(setup)) throw rain.error
    }
    rain.update(camera,0)
    const slots=t.outdoors.slots
    if (setup) {
        if (t.outdoors.enabled) throw Error('Wet code active on startup')
        const before=render()
        t.weather(cast.actors,rain,c.player)
        for (const slot of slots.values()) slot.water.value.set(0,0,0,0)
        return {before,after:render()}
    }
    if (!t.outdoors.enabled) throw Error('Inactive rain materials')
    const water=slots.get(name).water.value
    const amount=water.toArray()
    water.set(0,0,0,0)
    const before=render()
    water.fromArray(amount)
    return {before,after:render(),amount,lift:t.outdoors.viewLift.value}
}"""

MOTION = """frames => {
    // Hold the scene, pose and falling drops. Advance only the moisture
    // clock to isolate facial motion from the camera and rain sprites.
    const {stage:s,game:c}=window.blocking
    const {renderer:r,cast,scene,camera,rain,portraits:t}=s
    const gl=r.getContext(), time=rain.clock.elapsed
    const draw=(i,pixels)=>{
        rain.clock.elapsed=time+i/30
        t.weather(cast.actors,rain,c.player)
        s.finish.render(scene,camera)
        gl.readPixels(0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,
            gl.RGBA,gl.UNSIGNED_BYTE,pixels)
    }
    const compare=(a,b)=>{
        let peak=0, over=0
        for(let i=0;i<a.length;i+=4) {
            const d=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]))
            if (d>3) over++
            peak=Math.max(d,peak)
        }
        return {peak,over}
    }
    const first=new Uint8Array(gl.drawingBufferWidth*gl.drawingBufferHeight*4)
    draw(0,first)
    let prev=first.slice(),next=new Uint8Array(first.length)
    const steps=[]
    for(let i=1;i<=frames;i++) {
        draw(i,next)
        steps.push(compare(prev,next))
        const temp=prev
        prev=next
        next=temp
    }
    const drift=compare(first,prev)
    draw(0,next)
    return {steps,drift,repeat:compare(first,next)}
}"""

BUDGET = """() => {
    const renderer=window.blocking.stage.renderer
    const gl=renderer.getContext()
    const kinds=[gl.SAMPLER_2D,gl.SAMPLER_2D_ARRAY,gl.SAMPLER_3D,gl.SAMPLER_2D_SHADOW,gl.SAMPLER_CUBE]
    const programs=[]
    for (const {program} of renderer.info.programs) {
        if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program))
        if (!gl.getUniformLocation(program,'garmentWater')) continue
        let samplers=0
        for(let i=0;i<gl.getProgramParameter(program,gl.ACTIVE_UNIFORMS);i++){
            const u=gl.getActiveUniform(program,i)
            if (kinds.includes(u.type)) samplers+=u.size
        }
        programs.push({samplers, attributes:gl.getProgramParameter(program,gl.ACTIVE_ATTRIBUTES)})
    }
    if (!programs.length) throw Error('No weather program')
    return {programs,attributes:gl.getParameter(gl.MAX_VERTEX_ATTRIBS),
            fragment:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS)}
}"""


def compare(out, name, pair):
    arrays = []
    for key, side in [('before', 'dry'), ('after', 'rain')]:
        raw = b64decode(pair[key].pop('image'))
        if name != 'zero':
            (out/f'{name}-{side}.png').write_bytes(raw)
        arrays.append(np.asarray(Image.open(BytesIO(raw)).convert('RGB'), dtype='int16'))
    if pair['before'] != pair['after']:
        raise AssertionError(f'Draw count changed on {name}')
    delta = np.abs(arrays[1]-arrays[0])
    pair.update(changed=int(np.count_nonzero(delta.max(axis=2))), peak=int(delta.max()))
    moisture = sum(pair.get('amount', [])[:3])
    if not moisture and (pair['peak'] > 2 or float(delta.mean()) > .01):
        raise AssertionError(f'Unexpected change on dry {name}: {pair}')
    if moisture > .2 and pair['peak'] < 3:
        raise AssertionError(f'No material response on wet {name}: {pair}')
    print(name, pair, flush=True)
    return pair


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--label', default='wardrobe')
    p.add_argument('--weather', choices=['rain', 'downpour', 'after'], default='downpour')
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='day')
    p.add_argument('--range', type=float, default=1.2, help='0 keeps the conversation camera')
    p.add_argument('--size', type=int, default=760)
    p.add_argument('--motion', action='store_true', help='Check one second of face motion on a fixed shot')
    p.add_argument('names', nargs='*')
    a = p.parse_args()
    if not a.label.replace('-', '').replace('_', '').isalnum():
        p.error('Choose a simple folder name')
    names = a.names or [*MARKS, *TRAVELLER]
    if any(n not in MARKS and n not in TRAVELLER for n in names):
        p.error('Choose names from '+', '.join([*MARKS, *TRAVELLER]))
    out = WORK/'Chronicle'/'RainCast'/a.label
    out.mkdir(parents=True, exist_ok=True)
    failures, report = [], {'settings': vars(a)}
    with browser_page(a.size, a.size, errors=failures) as page:
        query = urlencode(dict(hour=a.hour, profile=a.profile))
        page.goto('/Tools/blocking.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        page.evaluate(FRAME, ['leon', *MARKS['leon'], .76, 1.2])
        report['zero'] = compare(out, 'zero', page.evaluate(COMPARE, ['leon', a.weather]))
        for name in names:
            if name in TRAVELLER:
                state = page.evaluate(PLAYER, [name, TRAVELLER[name]])
                actor = 'player'
            else:
                state = page.evaluate(FRAME, [name, *MARKS[name], .76, a.range])
                actor = name
            pair = compare(out, name, page.evaluate(COMPARE, [actor, None]))
            report[name] = {**pair, 'state': state}
        if a.motion:
            page.evaluate(FRAME, ['leon', *MARKS['leon'], .76, .54])
            motion = report['motion'] = page.evaluate(MOTION, 30)
            if motion['repeat']['over']:
                raise AssertionError('The same time did not restore the same face')
            if a.weather == 'after' and motion['drift']['over']:
                raise AssertionError('Facial droplets persist after the shower')
            print('motion', motion['drift'], 'repeat', motion['repeat'], flush=True)
        report['budget'] = page.evaluate(BUDGET)
    (out/'report.json').write_text(json.dumps(report, indent=2, allow_nan=False), encoding='utf8')
    if failures:
        raise RuntimeError(f'{len(failures)} browser errors')


if __name__ == '__main__':
    main()
