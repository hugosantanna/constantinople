"""Matched frames for the hair and iris response, with a one-pixel lens shift."""
import argparse
import base64
import json
import re
from urllib.parse import urlencode

from views import browser_page, WORK

# Use the game camera, sun and pose for both sides. No new object or save.
# A lens shift changes sampling phase without moving the light or actor.
FRAME = """([id, motion]) => {
    const {stage:s} = window.take || window.blocking
    const actor = s.cast.actors[id]
    if (!actor?.object.visible) throw Error('Missing ' + id)
    const {loading, missing, errors}=s.district.stats
    if (loading || missing || errors) throw Error('Incomplete district at ' + id)
    const {camera:c,renderer:r,portraits} = s
    const gl = r.getContext()
    if (gl.isContextLost()) throw Error('Graphics context lost')
    const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight
    const eye = actor.eyes.getWorldPosition(c.position.clone())
    const depth = -eye.clone().applyMatrix4(c.matrixWorldInverse).z
    const scale = h*.5*c.projectionMatrix.elements[5]/depth*actor.actor.height/1.731
    const p = eye.project(c)
    const x = w*.5*(1+p.x), y = h*.5*(1-p.y)
    // Approximate windows around a front-facing head. These are not
    // semantic masks and can include a kerchief, veil or shadow.
    function box(dx, start, end) {
        const l=Math.max(0,Math.round(x-dx*scale)), t=Math.max(0,Math.round(y+start*scale))
        const width=Math.min(w,Math.round(x+dx*scale))-l
        const height=Math.min(h,Math.round(y+end*scale))-t
        if (width<3 || height<3) throw Error('Head outside the frame')
        return [l,t,width,height]
    }
    const boxes = {
        crown:box(.045,-.092,-.065), brows:box(.046,-.028,-.011),
        eyes:box(.046,-.009,.011), chin:box(.032,.078,.102)
    }
    function read([left, top, width, height]) {
        const bytes = new Uint8Array(4*width*height)
        gl.readPixels(left, h-top-height, width, height, gl.RGBA, gl.UNSIGNED_BYTE, bytes)
        const values = new Float32Array(width*height)
        for (let i=0,j=0; i<bytes.length; i+=4,j++) {
            values[j]=.2126*bytes[i]+.7152*bytes[i+1]+.0722*bytes[i+2]
        }
        return values
    }
    function metrics(samples) {
        const first=samples[0], last=samples.at(-1)
        const sorted=first.slice().sort()
        const row={ median:sorted[Math.floor(sorted.length*.5)], p99:sorted[Math.floor(sorted.length*.99)] }
        if (motion) {
            let error=0
            for (let n=1;n<8;n++) for (let i=0;i<first.length;i++) {
                const delta=samples[n][i]-(first[i]+n/8*(last[i]-first[i]))
                error+=delta*delta
            }
            row.rms=Math.sqrt(error/(7*first.length))
        }
        return row
    }
    const result = {size:[w,h], boxes, eye:[x,y], cast:actor.actor.sha256, sides:[]}
    const saved = portraits.optics.value
    try {
        for (const amount of [0,1]) {
            portraits.optics.value=amount
            const frames=[]
            const side={}
            for(let step=0;step<=(motion?8:0);step++){
                c.setViewOffset(w,h,step/8,0,w,h)
                r.info.reset()
                s.finish.render(s.scene,c)
                if (!step) {
                    side.draws=r.info.render.calls
                    side.triangles=r.info.render.triangles
                    side.png=r.domElement.toDataURL('image/png')
                }
                frames.push(Object.fromEntries(Object.entries(boxes).map(([k,b])=>[k,read(b)])))
            }
            side.regions=Object.fromEntries(Object.keys(boxes).map(k=>[k,metrics(frames.map(f=>f[k]))]))
            result.sides.push(side)
        }
    } finally {
        portraits.optics.value=saved
        c.clearViewOffset()
    }
    if (gl.getError() !== gl.NO_ERROR) throw Error('WebGL readback failed for ' + id)
    return result
}"""


def capture(page, out, label, actor, motion):
    result = page.evaluate(FRAME, [actor, motion])
    a, b = result['sides']
    if a['draws'] != b['draws'] or a['triangles'] != b['triangles']:
        raise AssertionError('Different geometry on the two sides of ' + label)
    for name, side in zip(('previous', 'current'), [a, b]):
        pixels = side.pop('png').removeprefix('data:image/png;base64,')
        (out / f'{label}-{name}.png').write_bytes(base64.b64decode(pixels, validate=True))
    (out / f'{label}.json').write_text(json.dumps(result, indent=2, allow_nan=False), encoding='utf8')
    print(label, a['draws'], 'draws', flush=True)
    for key in a['regions']:
        print('  ', key, {field: [round(side['regions'][key][field], 3) for side in (a, b)]
                           for field in a['regions'][key]}, flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('series')
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='light')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    p.add_argument('--camera', choices=['street', 'portrait'], default='street')
    p.add_argument('--width', type=int, default=1280)
    p.add_argument('--motion', action='store_true', help='Sweep eight phases of a horizontal pixel.')
    p.add_argument('--cast', action='store_true', help='Also inspect the five standard dialogue poses.')
    args = p.parse_args()
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.series) or not 640 <= args.width <= 3840:
        p.error('Use a simple label and a width between 640 and 3840.')
    out = WORK/'Chronicle'/'Portrait'/args.series/args.profile/args.camera/args.hour
    out.mkdir(parents=True, exist_ok=True)
    query = urlencode(dict(node='table', path='hands', camera=args.camera, profile=args.profile,
                           hour=args.hour, t=.45, inspect=1))
    errors = []
    with browser_page(args.width, round(args.width*9/16), errors=errors) as page:
        page.goto('/Tools/rehearsal.html?'+query, wait_until='domcontentloaded')
        page.wait_for_function('window.take !== undefined')
        page.add_style_tag(content='''
          #picture { position:fixed !important; inset:0 !important; }
          #frame { position:absolute !important; inset:0 !important; width:100% !important; height:100% !important; }
        ''')
        for label, angle in [('west', -.04), ('east', 3.10), ('side', 1.48)]:
            page.evaluate("""async angle=>{
                const {stage:s,state,game,draw}=window.take
                const x=state.speaker.x-1.7*Math.cos(angle), y=state.speaker.y-1.7*Math.sin(angle)
                Object.assign(game.player,{x,y,z:game.ground.height(x,y)})
                s.resize()
                draw(0)
                await Promise.all([s.district.warm(s.camera), s.crowd?.warm(game,s.camera)])
                draw(0)
            }""", angle)
            capture(page, out, label, 'leon', args.motion)
        if args.cast:
            from portraits import FRAME as pose, MARKS
            page.goto('/Tools/blocking.html?'+urlencode(dict(profile=args.profile, hour=args.hour)),
                      wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            for name, mark in MARKS.items():
                page.evaluate(pose, [name, *mark, .69, 1.08])
                capture(page, out, name, name, args.motion)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
