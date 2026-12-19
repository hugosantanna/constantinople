"""Review residents on the playable district, including time-step and sightline checks."""
import argparse
from base64 import b64decode
import io
import json
from pathlib import Path
import shutil
from urllib.parse import urlparse

import numpy as np
from PIL import Image

from crowd_audit import OUT, ROOT, binary, slug
from people import SHOT
from views import browser_page

ENGINE = Path(__file__).resolve().parents[1] / 'Engine'
SHOTS = {
    'road': ('WalkFilm.Road', 'dawn', 0, False),
    'market': ('Exchange.Stalls', 'day', 22, False),
    'mile': ('Headway.Mile', 'dusk', 32, True),
    'night': ('WalkFilm.Road', 'night', 24, False),
    'seller': ('Shoulder.Seller', 'dawn', 5.7, False),
    'counter': ('Bread.Sale', 'day', 0, True),
    'baker': ('Bread.Knead', 'day', 1.22, True),
    'peel': ('Bread.Peel', 'day', 3.82, True)
}
CLOSE = {
    'face': ('BreadSeller', 0, .90, -.62),
    'buyer': ('BreadBuyer', 5.7, .92, .61),
    'hands': ('Kneader', 1.22, 1.54, .52),
    'cloak': ('Traveller', 2.1, 2.5, -.35),
    'boots': ('Tavern', .36, 1.89, .65),
    'guest': ('Guest', .51, 1.18, -.4),
    'walk': ('Tavern', .36, 3.62, .65),
}
DIALOGUE = ['anna', 'irene', 'leon', 'well', 'milion']


def load(page, profile, isolated=None, reference=None):
    if isolated:
        root = OUT / isolated / 'District'
        page.route('**/assets/district/district.json', lambda route:route.fulfill(
            body=binary(root,'district.json'), content_type='application/json'))

        def asset(route):
            file = Path(urlparse(route.request.url).path).name
            route.fulfill(body=binary(root, 'residents/' + slug(file)), content_type='application/octet-stream')

        page.route('**/assets/district/residents/*.bin', asset)
    if reference:
        if not (OUT / reference / 'crowd.mjs').is_file():
            raise FileNotFoundError('First capture a reference renderer with --freeze')
        for source in (OUT / reference).glob('crowd*.mjs'):
            page.route('**/Engine/' + source.name, lambda route, request, src=source:route.fulfill(
                path=str(src), content_type='text/javascript'))
    page.goto('/Tools/blocking.html?profile=' + profile, wait_until='domcontentloaded')
    page.wait_for_function('window.initial !== undefined')


def shot(page, info):
    name, hour, seconds, first = info
    return page.evaluate(SHOT, dict(name=name, hour=hour, seconds=seconds, first=first))


def stability(page):
    """Pan the projection over a fixed central subject at half-pixel intervals."""
    from filter_review import MOTION as PAN
    page.evaluate('window.inspection = window.blocking.stage; true')
    frames = []
    errors = []
    try:
        for i in range(8):
            raw = b64decode(page.evaluate(PAN, .5*i))
            with Image.open(io.BytesIO(raw)) as image:
                w, h = image.size
                subject = image.crop((w*3//8, h//5, w*5//8, h*4//5))
                frames.append(np.asarray(subject.convert('L'), dtype='f'))
            if i >= 2:
                current = frames[-1][:,:-1]
                expected = frames[-3][:,1:]
                left = frames[-2][:,:-1]
                right = frames[-2][:,1:]
                pixel = np.abs(current - expected)
                half = np.abs(current - .5*(left + right))
                errors.append([pixel.mean(), np.percentile(pixel, 95), half.mean(),
                               np.percentile(half, 95)])
    finally:
        page.evaluate(PAN, None)
    return {k:round(float(v), 3) for k,v in zip(['pixelMean','pixel95','halfMean','half95'],
                                                np.mean(errors, axis=0))}


PORTRAIT = """async ([name, seconds, radius, offset, landmarks, shot]) => {
    const {stage:s, game:c} = window.blocking
    const {sample, writePose} = await import('/Engine/streets.mjs')
    const {camera,district,crowd,lighting,cast,renderer,finish,scene} = s
    c.hour = 'day'
    c.street.reset()
    c.street.advance(seconds,c)
    const moving = ['boots','guest','walk'].includes(shot)
    const actor = c.street.people.find(p=>p.name===name && (!moving || p.way))
    const pose = sample(actor,c.street.alpha)
    const group = crowd.groups[name]
    crowd.need(group,group.levels.at(-1))
    await Promise.all([...crowd.jobs])
    const joints = new Float32Array(group.info.joints*12)
    writePose(joints,0,pose,group.tracks)
    const {sin,cos} = Math
    function point([i,x,y,z]){
        const joint = j => {
            const off = i*12+j*4
            return (joints[off]*x+joints[off+1]*y+joints[off+2]*z+joints[off+3])*actor.scale
        }
        return [pose.x+sin(pose.a)*joint(0)+cos(pose.a)*joint(2), pose.z+joint(1),
                pose.y-cos(pose.a)*joint(0)+sin(pose.a)*joint(2)]
    }
    const left = point(landmarks.eye_l), right = point(landmarks.eye_r)
    const [x,h,z] = left.map((v,i)=>(v+right[i])*.5)
    const az = pose.a+offset
    camera.position.set(x+cos(az)*radius,h+.017,z+sin(az)*radius)
    camera.fov = radius > 2 ? 46 : radius > 1.2 ? 48 : 29
    camera.lookAt(x,h-(radius > 2 ? .68 : radius > 1.2 ? .37 : .06),z)
    if (shot==='boots') {
        camera.position.y=pose.z+.60
        camera.fov=28
        camera.lookAt(pose.x,pose.z+.23,pose.y)
    }
    camera.updateProjectionMatrix()
    camera.updateMatrixWorld()
    finish.tune({aperture:0})
    lighting.setHour(c.hour)
    lighting.adapted = null
    await Promise.all([district.warm(camera), crowd.warm(c,camera)])
    function render() {
        renderer.info.reset()
        cast.update(c,camera,0,{first:true})
        crowd.update(c,camera,0)
        lighting.update(camera,0)
        district.update(camera,0)
        finish.render(scene,camera)
    }
    for(let i=0;i<3;i++) {render();await new Promise(requestAnimationFrame)}
    await Promise.all([...crowd.jobs])
    render()
    const projected = camera.position.clone().set(x,h,z).project(camera)
    const levels = group.levels.map(l=>l.count)
    return {...crowd.stats, eye:[x,h,z], levels, projection:projected.toArray(), errors:crowd.errors,
            ready:district.stats.missing===0, camera:camera.position.toArray()}
}"""

# Synchronized batch clocks include browser, driver, CPU and GPU work. Fixed
# simulation deltas measure the same elapsed time at two update rates.
MOTION = """async ({hz,seconds,draw}) => {
    const {stage:s,game:c} = window.blocking
    const {crowd,renderer:r}=s
    const gl = r.getContext(), rgba = new Uint8Array(4)
    const sync=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,rgba)
    const dt=1/hz, batch=Math.max(3,Math.round(hz/6))
    const cpu=[], ms=[], calls=[], triangles=[], seen=[], faults=[]
    let misses=0, peakHidden=0
    crowd.on=draw
    const update = crowd.update.bind(crowd)
    const frame=()=>{
        c.step(dt)
        s.paint(c,dt,{playing:true})
    }
    for (let k=0;k<6;k++) frame()
    await Promise.all([...crowd.jobs])
    sync()
    c.street.reset()
    crowd.update = (...args)=>{
        const t=performance.now()
        update(...args)
        cpu.push(performance.now()-t)
    }
    try {
        for (let loop=0; loop<seconds*6; loop++){
            await new Promise(requestAnimationFrame)
            const start=performance.now()
            for(let n=0;n<batch;n++){
                frame()
                misses=Math.max(misses,crowd.stats.missing)
                peakHidden=Math.max(peakHidden,crowd.stats.hidden || 0)
                calls.push(crowd.stats.calls)
                triangles.push(crowd.stats.triangles)
                seen.push(crowd.stats.visible)
            }
            sync()
            ms.push((performance.now()-start)/batch)
            if(gl.getError()) faults.push(loop)
        }
    } finally {
        crowd.update=update
        crowd.on=true
    }
    const stats = xs => {
        xs.sort((a,b)=>a-b)
        return [.5,.95,1].map(q=>Number(xs[Math.min(xs.length-1,Math.floor(xs.length*q))].toFixed(3)))
    }
    return {cpu:stats(cpu), ms:stats(ms), calls:stats(calls), triangles:stats(triangles),
      visible:stats(seen), misses, peakHidden, errors:crowd.errors, faults, clock:c.street.clock,
      state:c.street.people.map(a=>[a.x,a.y,a.z,a.gait,a.rest])}
}"""


WALK = """async hz => {
    const {stage:s,game:c} = window.blocking
    const {renderer:r, crowd, camera, district}=s
    const gl = r.getContext(), rgba = new Uint8Array(4)
    const sync=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,rgba)
    const steps = 5*hz, dt = 1/hz, yaw = c.view.a, batch = hz/6
    const start = {...c.player}, samples={}, trace=[], ms=[]
    let faults=0, walked=0, missing=0, fineMax=0, hidden=0, cameraMin=100
    const shots = new Set([Math.round(hz*.75),Math.round(hz*2.25),hz*4])
    sync()
    for(let i=0; i<steps; i+=batch){
        await new Promise(requestAnimationFrame)
        const tick=performance.now()
        let captured=false
        for(let j=1;j<=batch;j++){
            const frame=i+j
            const x=c.player.x, y=c.player.y
            c.view.a=yaw+.49*Math.sin(2*Math.PI*frame/steps)
            c.step(dt,{ahead:.82})
            s.paint(c,dt,{playing:true})
            walked+=Math.hypot(c.player.x-x,c.player.y-y)
            const high=Object.values(crowd.groups).reduce((n,g)=>n+g.levels[0].count,0)
            fineMax=Math.max(fineMax,high)
            missing+=Number(crowd.stats.missing>0)
            hidden=Math.max(hidden,crowd.stats.hidden||0)
            for (const a of c.street.people) {
                if(a.enabled && a.role!==2) cameraMin=Math.min(cameraMin,
                    Math.hypot(a.x-camera.position.x,a.y-camera.position.z))
            }
            if(shots.has(frame)){
                samples[frame] = r.domElement.toDataURL('image/png').split(',')[1]
                captured=true
            }
        }
        sync()
        if(!captured) ms.push((performance.now()-tick)/batch)
        if(gl.getError()) faults++
        trace.push([i+batch,c.player.x,c.player.y,crowd.stats.visible,crowd.stats.triangles,
                    crowd.stats.missing,crowd.stats.loading,district.stats.missing])
    }
    await Promise.all([...crowd.jobs])
    ms.sort((a,b)=>a-b)
    return {start, stopped:{...c.player}, seconds:c.street.clock, cameraMin, walked, missing,
            hidden, errors:crowd.errors, faults, fineMax, samples, trace,
            timings:[ms[Math.floor(ms.length*.5)],ms[Math.floor(ms.length*.95)]]}
}"""


def exercise(page, out, profile):
    """Walk an actual first-person arc past the Mese shops at two update rates."""
    results = {}
    for hz in [24,60]:
        page.evaluate("window.shot('start',{first:true})")
        shot(page, ('WalkFilm.Road','dawn',0,True))
        row = results[hz] = page.evaluate(WALK,hz)
        for frame, image in row.pop('samples').items():
            (out / f'walk-{hz}-{frame}.png').write_bytes(b64decode(image))
        print('Walk',hz,'travel',round(row['walked'],3),'whole',[round(t,2) for t in row['timings']],
              'frames missing', row['missing'], 'near',row['fineMax'],'hidden',row['hidden'],flush=True)
        assert not row['faults'] and not row['errors']
        assert abs(row['seconds']-5) < .034 and row['walked'] > 3
        if profile == 'light':
            assert row['fineMax'] <= 1, 'More than one finely skinned person in Light'
    ends = [row['stopped'] for row in results.values()]
    results['endpointError'] = np.hypot(*(ends[0][k]-ends[1][k] for k in ['x','y']))
    print('Endpoint difference',round(results['endpointError'],4),'m',flush=True)
    return results


OCCLUSION = """async id => {
    // Use one copy of an existing walker. Neither site, actor nor route
    // is moved or modified in the running campaign.
    await window.shot(id)
    const {stage:s,game:c,state} = window.blocking
    const {camera,crowd,scene,finish,renderer}=s
    const {sightline} = await import('/Engine/crowd-visibility.mjs')
    const target = sightline(state.speaker), p = camera.position
    const all = c.street.people, reference = all.find(n=>n.way && n.role!==2)
    const actor = {...reference, day:false, scale:1, previous:{...reference.previous},a:0,wait:0}
    const group = crowd.groups[actor.name]
    const span = Math.hypot(target.x-p.x,target.y-p.z)
    const ux = (target.x-p.x)/span, uy=(target.y-p.z)/span
    const reports = {}, samples = {}
    const test = (tag,u,v,shield = true) => {
        actor.x = p.x + ux*span*u - uy*v - .087
        actor.y = p.z + uy*span*u + ux*v
        actor.z = p.y + (target.z + 1.36 - p.y) * u - 1.35
        Object.assign(actor.previous,{x:actor.x,y:actor.y,z:actor.z,a:0})
        crowd.update(c,camera,0,shield ? state.speaker : null)
        finish.render(scene,camera)
        reports[tag] = {...crowd.stats}
        if (id==='anna' && (tag==='blocked' || tag==='clear' || tag==='edge')) {
            samples[tag] = renderer.domElement.toDataURL('image/png').split(',')[1]
        }
    }
    try {
        c.street.people = [actor]
        for (const level of group.levels.slice(0,2)) crowd.need(group,level)
        await Promise.all([...crowd.jobs])
        test('blocked',.52,0,false)
        test('clear',.52,0)
        test('edge',.52,.457)
        actor.wait = 1
        test('stationary',.52,.457)
        actor.wait = 0
        test('pass',.52,.96)
        test('inside',0,0,false)
        test('behind',1.6,0)
        return {reports,errors:crowd.errors, samples}
    } finally {
        c.street.people = all
        s.paint(c,0,state)
    }
}"""


def crossings(page, out):
    records = {}
    for key in ['anna','well','milion']:
        data = page.evaluate(OCCLUSION, key)
        assert not data['errors'], data['errors']
        for name, value in data['samples'].items():
            (out/f'cross-{name}.png').write_bytes(b64decode(value))
        report = records[key] = data['reports']
        print('Crossing',key, {tag:[v['visible'],v['hidden'],v['fading']] for tag,v in report.items()},flush=True)
        assert report['blocked']['visible'] == 1, key
        assert report['clear']['hidden'] == 1 and not report['clear']['pads'], key
        assert report['edge']['fading'] == 1, key
        assert report['stationary']['fading'] == 0, key
        assert report['inside']['hidden'] == 1 and not report['inside']['pads'], key
        assert report['behind']['visible'] == 1 and report['pass']['visible'] == 1, key
    return records


def snapshot(page, key, marks, out):
    if key in SHOTS:
        result = shot(page, SHOTS[key])
    elif key in CLOSE:
        k = CLOSE[key][0]
        result = page.evaluate(PORTRAIT, [*CLOSE[key], marks[k]['landmarks'], key])
    else:
        result = page.evaluate("""async id => {
            await window.shot(id)
            const {stage:s,game:c,state} = window.blocking
            c.street.advance(1.1, c)
            await s.crowd.warm(c,s.camera)
            for(let k=0;k<40;k++) s.paint(c,1/60,state)
            await Promise.all([...s.crowd.jobs])
            s.paint(c,0,state)
            await new Promise(requestAnimationFrame)
            return {...s.crowd.stats,errors:s.crowd.errors,ready:s.district.stats.missing===0}
        }""", key)
    assert not result['errors'] and not result['missing'], (key, result)
    page.screenshot(path=out / f'{key}.png')
    print('Shot', key, result['visible'], result['calls'], result['triangles'],
          'hidden',result.get('hidden',0), 'contact',result.get('pads',0),flush=True)
    return result


def timing(page, seconds):
    result = {}
    states = []
    for draw, hz in [(False,60),(True,24),(True,60)]:
        shot(page, SHOTS['road'])
        row = page.evaluate(MOTION, dict(hz=hz,seconds=seconds,draw=draw))
        tag = str(hz) if draw else 'noCrowd'
        state = row.pop('state')
        if draw:
            states.append(state)
        result[tag] = row
        print('Timing',tag,'whole',row['ms'],'crowd CPU',row['cpu'],'peak missing',row['misses'], flush=True)
        assert not row['errors'] and not row['faults']
        assert abs(row['clock']-seconds) < .034
    result['drift'] = max(abs(a-b) for x,y in zip(*states) for a,b in zip(x,y))
    assert result['drift'] < 1.e-6, result['drift']
    return result


def campaign(page, out, profile):
    """Check the public game entry, autoplay to Anna, and the F3 crowd toggle."""
    def action(key):
        page.locator(f'[data-action="{key}"]:visible').first.click()

    def ready(screen):
        page.locator(f'body[data-screen="{screen}"]').wait_for(state='attached', timeout=60000)

    def capture(label):
        result = page.evaluate("""() => {
            const stage = window.chronicle.stage, crowd = stage.crowd
            return {...crowd.stats,charts:crowd.charts?.value.image.width,
                    padsVisible:crowd.contacts.mesh.visible, errors:[...crowd.errors]}
        }""")
        page.screenshot(path=out/f'play-{label}.png', animations='disabled')
        print('Game',label,'people',result['visible'],'pads',result['pads'],
              'charts',result.get('charts'),flush=True)
        assert not result['errors']
        return result

    page.goto(f'/?inspect=1&profile={profile}&lang=en', wait_until='domcontentloaded')
    action('new')
    ready('origin')
    action('enter')
    ready('play')
    page.wait_for_function('window.chronicle.stage.crowd.stats.visible > 0')
    records = {'arrival':capture('arrival')}
    page.keyboard.press('f')
    page.locator('[data-action="interact"]:visible').wait_for(timeout=30000)
    page.wait_for_function('!window.chronicle.c.guide',timeout=20000)
    page.keyboard.press('e')
    ready('talk')
    page.wait_for_function('window.chronicle.stage.cast.actors.anna.elapsed >= 1.45')
    records['talk'] = capture('talk')
    page.keyboard.press('Escape')
    ready('play')
    page.keyboard.press('F3')
    ready('dev')
    toggle = page.locator('.dev-body input[type=checkbox]').first
    toggle.uncheck()
    page.wait_for_function('window.chronicle.stage.crowd.stats.visible === 0')
    records['off'] = capture('off')
    assert not records['off']['padsVisible'] and not records['off']['pads']
    toggle.check()
    page.wait_for_function('window.chronicle.stage.crowd.stats.visible > 0')
    records['on'] = capture('on')
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label', type=slug)
    parser.add_argument('--isolated', type=slug, help='Resident-only bake made with crowd_audit.py --bake')
    parser.add_argument('--landmarks', type=slug, help='Use matching eyes from a separate bake for old code')
    parser.add_argument('--reference', type=slug, help='Use a trusted local frozen crowd renderer')
    parser.add_argument('--freeze', action='store_true')
    parser.add_argument('--profile', choices=['light','high','study'], default='high')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--seconds', type=int, choices=range(1,11), help='Compare at 24 and 60 simulated Hz')
    parser.add_argument('--pan', action='store_true', help='Measure shimmer over the central portrait')
    parser.add_argument('--crossings', action='store_true', help='Check the camera with an isolated passing actor')
    parser.add_argument('--walk', action='store_true', help='Walk a five-second arc on the Mese at 24 and 60 Hz')
    parser.add_argument('--game', action='store_true', help='Inspect the campaign and developer crowd toggle')
    parser.add_argument('--shots', nargs='+', choices=[*SHOTS,*CLOSE,*DIALOGUE],
                        default=['road','market','counter','seller','baker','peel','face','buyer','anna'])
    args = parser.parse_args()
    out = OUT / args.label
    out.mkdir(parents=True, exist_ok=True)
    if args.freeze:
        for source in ENGINE.glob('crowd*.mjs'):
            destination = out / source.name
            if destination.exists():
                raise FileExistsError(f'Use another study name. {destination} exists.')
            shutil.copyfile(source, destination)
    body = args.landmarks or args.isolated
    root = OUT / body / 'District' if body else ROOT / 'District'
    marks = json.loads(binary(root,'district.json'))['residents']['models']
    errors = []
    measurements = {'views':{}, 'errors':errors, 'profile':args.profile, 'dimensions':[args.width,args.height]}
    with browser_page(args.width,args.height,errors=errors) as page:
        try:
            load(page,args.profile,args.isolated,args.reference)
            measurements['renderer'] = page.evaluate("""() => {
                const {stage:s} = window.blocking
                const gl=s.renderer.getContext(), ext=gl.getExtension('WEBGL_debug_renderer_info')
                return {gpu:gl.getParameter(ext?.UNMASKED_RENDERER_WEBGL || gl.RENDERER),
                  maxAttributes:gl.getParameter(gl.MAX_VERTEX_ATTRIBS),
                  hdr:s.finish.enabled,atlas:s.crowd.charts?.value.image.width}
            }""")
            print(measurements['renderer'],flush=True)
            for key in args.shots:
                measurements['views'][key] = snapshot(page,key,marks,out)
                if args.pan and key in CLOSE:
                    pan = stability(page)
                    measurements['views'][key]['pan'] = pan
                    print(key,'projection shift',pan,flush=True)
            if args.seconds:
                measurements['timing'] = timing(page,args.seconds)
            if args.crossings:
                measurements['crossings'] = crossings(page, out)
            if args.walk:
                measurements['walk'] = exercise(page,out,args.profile)
            if args.game:
                measurements['game'] = campaign(page,out,args.profile)
            assert not errors, errors
        finally:
            (out/'study.json').write_text(json.dumps(measurements,indent=2),encoding='utf8')


if __name__ == '__main__':
    main()
