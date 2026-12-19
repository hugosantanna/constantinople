"""Compare real district conversations across builds at identical story times.

Run on a complete local library. The HTML report and frames remain local
under Work/Characters/QA. The viewer can play the captured sequence offline.
"""
from __future__ import annotations

import argparse
from html import escape
import json
import os
from pathlib import Path
import sys
from urllib.parse import quote, urlencode

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Tools'))
from views import WORK, browser_page
from serve import MOUNTS

ROOT = (WORK/'Characters').resolve()
QA = ROOT/'QA'
SPEAKERS = {
    'anna': ('anna','dawn','debt','oven'),
    'leon': ('leon','dusk','lift','price'),
    'irene': ('irene','day','loom','skein'),
    'zoe': ('well','dusk','message','wax'),
    'stranger': ('milion','night','voice','proof'),
}
SETUP = """async ([site,node,hour]) => {
    await window.initial
    if (!window.blocking.stage.lighting.setHour(hour,0)) throw Error('Unavailable hour')
    const result = await window.shot(site,{node,hour,time:0})
    if (result.missing || result.errors) throw Error('Missing district assets')
    const light=window.blocking.stage.lighting
    if (light.hour!==hour || light.transition) throw Error('Unsettled hour')
    return result.pose
}"""
# Seek through the production delivery curve rather than advancing the
# animation mixer directly. The same timestamp may be sampled repeatedly.
FRAME = """async ([id,language,seconds,range,measure]) => {
    const {stage:s,game,state}=window.blocking
    const actor=s.cast.actors[id],camera=s.camera
    s.paint(game,0,{...state,take:seconds,lang:language})
    const at=actor.eyes.getWorldPosition(camera.position.clone())
    if (!actor.object.visible || !actor.part || actor.part.lang!==language)
        throw Error('Unexpected actor or language')
    if (range) {
        const toward=camera.position.clone().sub(at).normalize()
        camera.position.copy(at).addScaledVector(toward,range)
        const aim=at.clone()
        aim.y-=.016
        camera.lookAt(aim)
        camera.fov=26
        camera.updateProjectionMatrix()
        camera.updateMatrixWorld()
        s.finish.tune({focus:range-.012,aperture:1.65})
        await s.district.warm(camera)
        s.lighting.update(camera,0)
        s.district.update(camera,0)
        s.finish.render(s.scene,camera)
    }
    const eye=at.clone().project(camera)
    if (Math.abs(eye.x)>1 || Math.abs(eye.y)>1) throw Error('Speaker outside the frame')
    const bone=id=>actor.object.getObjectByName(id)
    let gaze
    if (measure) {
        const frame=bone('head').matrixWorld.clone().invert()
        const local=o=>o.matrixWorld.clone().premultiply(frame).toArray()
        const pose={}
        actor.object.traverse(o=>{ if (o.isBone) pose[o.name]=local(o) })
        gaze={pose,view:local(camera)}
    }
    return {
        gaze,
        line:actor.part.text,clip:actor.current,
        eye:eye.toArray(),jaw:actor.cue?.jaw,
        lid:['l','r'].map(side=>bone('lid_'+side).quaternion.x),
        brow:['l','r'].map(side=>bone('brow_'+side).position.y),
        head:bone('head').quaternion.toArray(),
    }
}"""


def atomic(path,data):
    temp = path.with_name(path.name+f'.{os.getpid()}.part')
    temp.write_bytes(data)
    temp.replace(path)


def capture(page,args):
    report = []
    for role in args.speakers:
        instrument = None
        if args.gaze:
            from check import File
            from check_gaze import Aperture
            assets = json.loads((args.library/'manifest.json').read_text('utf8'))['assets']
            instrument = Aperture(File(args.library,role,assets[role]))

        def sample(language,seconds,distance):
            data = page.evaluate(FRAME,[role,language,seconds,distance,args.gaze])
            pose = data.pop('gaze',None)
            if instrument:
                data['aperture'] = instrument.on_stage(**pose)
            return data

        site,hour,say,show = SPEAKERS[role]
        cases = [('reply',say,'en',1.12),('object',show,'pt',1.85)]
        for kind,node,lang,time in cases:
            pose = page.evaluate(SETUP,[site,node,hour])
            if not pose:
                raise RuntimeError('Missing speaker '+role)
            for camera in ('street','portrait'):
                image = f'{role}-{kind}-{camera}.png'
                data = sample(lang,time,.68 if camera=='portrait' else 0.)
                atomic(args.output/image,page.screenshot(type='png'))
                report.append(dict(id=role,hour=hour,node=node,lang=lang,camera=camera,
                                   kind=kind,seconds=time,file=image,**data))
        if args.motion:
            page.evaluate(SETUP,[site,say,hour])
            for i in range(round(args.motion*args.fps)):
                time = round(i/args.fps,6)
                image = f'{role}-motion-{i:04}.png'
                data = sample('en',time,.68)
                atomic(args.output/image,page.screenshot(type='png'))
                report.append(dict(id=role,hour=hour,node=say,lang='en',camera='motion',
                                   kind='reply',seconds=time,file=image,**data))
        print(f'{role} · {hour} · {sum(1 for r in report if r["id"]==role)} frames',flush=True)
    return report


def gallery(args,report):
    # Read only the matching frame names in a sibling capture. A report
    # never needs the server, the game install or a connection to GitHub.
    prefix = None
    if args.reference:
        old = json.loads((args.reference/'frames.json').read_text('utf8'))
        for n in ('profile','width','height','fps'):
            if old[n] != report[n]:
                raise ValueError(f'Retake the reference with the same {n}')
        found = {r['file']:r for r in old['frames']}
        for r in report['frames']:
            other = found.get(r['file'])
            if not other or any(other[k]!=r[k] for k in ('seconds','node','lang','hour','line')):
                raise ValueError('Mismatched story or time for '+r['file'])
        prefix = quote(os.path.relpath(args.reference,args.output).replace(os.sep,'/'))+'/'
    rows = json.dumps(report['frames'],ensure_ascii=False).replace('<','\\u003c')
    content = (HERE/'speaker_review.html').read_text('utf8')
    return (content.replace('<!-- rows -->',rows)
            .replace('<!-- reference -->',json.dumps(prefix))
            .replace('<!-- fps -->',str(args.fps))
            .replace('<!-- old -->',escape(args.reference.name if args.reference else ''))
            .replace('<!-- new -->',escape(args.output.name)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('speakers',nargs='*',default=['anna','leon'])
    p.add_argument('--library',type=Path,default=ROOT)
    p.add_argument('--reference',type=Path,help='Folder from a previous run under Work/Characters/QA')
    p.add_argument('--output',type=Path,required=True,help='New comparison folder under Work/Characters/QA')
    p.add_argument('--profile',choices=('light','high','study'),default='high')
    p.add_argument('--motion',type=float,default=0.,help='Include this many seconds of the first line')
    p.add_argument('--fps',type=int,default=25)
    p.add_argument('--gaze',action='store_true',help='Measure lid and iris coverage from the game camera')
    p.add_argument('--width',type=int,default=1024)
    p.add_argument('--height',type=int,default=576)
    args = p.parse_args()
    if not set(args.speakers)<=SPEAKERS.keys():
        p.error('Available speakers are '+', '.join(SPEAKERS))
    if not (0.<=args.motion<=15. and 1<=args.fps<=60 and args.width>0 and args.height>0):
        p.error('Check resolution, duration and frame rate')
    args.library = args.library.resolve()
    if not args.library.is_relative_to(ROOT) or not (args.library/'manifest.json').is_file():
        p.error('Choose a cast under Work/Characters')
    for key in ('output','reference'):
        folder = getattr(args,key)
        if folder is None:
            continue
        folder = folder.resolve()
        if not folder.is_relative_to(QA) or folder==QA:
            p.error('Choose a capture directory under Work/Characters/QA')
        setattr(args,key,folder)
    if args.output==args.reference:
        p.error('Use a separate output directory for comparisons')
    args.output.mkdir(parents=True,exist_ok=True)
    manifest = json.loads((args.library/'manifest.json').read_text('utf8'))
    MOUNTS['assets/characters/'] = args.library
    errors = []
    with browser_page(args.width,args.height,errors=errors) as page:
        query = urlencode(dict(profile=args.profile))
        page.goto('/Tools/blocking.html?'+query,wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        frames = capture(page,args)
    if errors:
        raise RuntimeError(errors)
    hashes = {k:manifest['assets'][k]['sha256'] for k in args.speakers}
    report = dict(profile=args.profile,width=args.width,height=args.height,
                  fps=args.fps,actors=hashes,frames=frames)
    atomic(args.output/'frames.json',json.dumps(report,ensure_ascii=False,indent=2).encode())
    out = args.output/'index.html'
    atomic(out,gallery(args,report).encode())
    print(out)


if __name__=='__main__':
    main()
