"""Compare a frozen cast pose in classic and district light. Optionally time paired draws."""
import argparse
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from PIL import Image

from filter_review import slug
from serve import MOUNTS
from views import WORK, browser_page


def region(image, actor, offset):
    # Approximate projected eye and cheek region, including some profile hair.
    cx, cy = actor['at'][:2]
    radius = actor['pixels']
    y, x = np.ogrid[:image.shape[0], :image.shape[1]]
    area = ((x-cx-offset*radius)/(.28*radius))**2 + ((y-cy-.06*radius)/(.42*radius))**2 <= 1
    pixels = image[area]
    if not pixels.size:
        return None
    y = pixels @ np.array([.2126,.7152,.0722], dtype='f')
    return dict(count=len(y), mean=round(float(y.mean()), 2),
                spread=round(float(np.ptp(np.percentile(y,[10,90]))), 2),
                clipping=int((pixels.max(axis=1) >= 254).sum()))


def compare(name, row, out, errors, classic):
    images = {}
    for label, text in row.pop('images').items():
        raw = b64decode(text)
        (out/f'{name}-{label}.png').write_bytes(raw)
        images[label] = np.asarray(Image.open(BytesIO(raw)).convert('RGB'), dtype='f')
    info, calls = row['info'], row['metrics']
    samplers = info['samplers']
    if info['error'] or samplers['peak'] > samplers['limit'] or bool(samplers['count']) == classic:
        errors.append(f'{name} WebGL status {info["error"]} or sampler count {samplers}')
    if classic:
        return
    if any(v != calls['base'] for v in calls.values()):
        errors.append(f'{name} unexpected draw count {calls}')
    controls = [('zero','base'),('repeat','return')]
    if row['samples']:
        controls.append(('copy','return'))
    for a, b in controls:
        diff = abs(images[a]-images[b])
        peak, rms = float(diff.max()), float(np.sqrt(np.mean(diff**2)))
        outliers = int((diff.max(axis=2) > 2).sum())
        row[a+'Error'] = dict(peak=peak,rms=rms,outliers=outliers)
        # Two distinct compiled fragment programs can differ by a few
        # code values at isolated edges. Replays should be within one code.
        if peak > 2 or rms > .025 or (a == 'repeat' and peak > 1):
            errors.append(f'{name} {a} differs from {b} by {peak} peak and {rms} RMS')
    row['changed'] = int((abs(images['return']-images['base']).max(axis=2)>1).sum())
    if not row['changed']:
        errors.append(f'{name} had no visible response')
    for key, actor in info['subjects'].items():
        offset = (1 if key != 'player' else -1)*.14 if len(info['subjects'])>1 else 0
        actor['region'] = {k:region(images[k],actor,offset) for k in ['base','return']}
    if row['samples']:
        samples = np.array([[v['base'],v['return']] for v in row['samples']])
        row['timing'] = {k:np.percentile(v,[50,95]).round(3).tolist() for k,v in zip(
            ['base','return','delta'], [samples[:,0],samples[:,1],samples[:,1]-samples[:,0]])}
    print(name,row['changed'],'pixels',samplers,row.get('timing',''),flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('label',type=slug)
    p.add_argument('shots',nargs='*',type=slug)
    p.add_argument('--practice',action='store_true')
    p.add_argument('--classic',action='store_true')
    p.add_argument('--first',action='store_true')
    p.add_argument('--width',type=int,default=1152)
    p.add_argument('--height',type=int,default=648)
    p.add_argument('--profile',default='high',choices=['light','high','study'])
    p.add_argument('--hour',default='dawn',choices=['dawn','day','dusk','night'])
    p.add_argument('--weather',default='clear',choices=['clear','overcast','rain','downpour','after'])
    p.add_argument('--lang',default='en',choices=['en','pt'])
    p.add_argument('--node',type=slug)
    p.add_argument('--zoom',type=float,default=0)
    p.add_argument('--focus',type=slug)
    p.add_argument('--steps',type=int,default=0,help='Time this many alternating pairs per shot')
    args = p.parse_args()
    names = args.shots or (['wide','reach'] if args.practice else ['leon','anna','duel'])
    if args.practice and (args.first or args.node or not set(names) <= {'wide','reach'}):
        p.error('Practice supports wide and reach, in third person only')
    if args.steps < 0 or (args.classic and args.steps) or not 0 <= args.zoom < 110:
        p.error('Require a valid zoom and nonnegative paired steps outside --classic')
    errors = []
    paths = [Path('Engine')/(k+'.mjs') for k in
             ('portrait-light','portrait-return','rain-cast-light','lighting','stage','finish')]
    paths += [Path(__file__),Path(__file__).with_suffix('.mjs'),MOUNTS['assets/district/']/'district.json.gz',
              MOUNTS['assets/characters/']/'manifest.json']
    report = dict(settings=vars(args),scenes={},errors=errors,
                  source={path.name:sha256(path.read_bytes()).hexdigest() for path in paths})
    out = WORK/'Chronicle'/'Reflections'/args.label
    out.mkdir(parents=True,exist_ok=True)
    with browser_page(args.width,args.height,errors=errors) as page:
        query = dict(inspect=1, profile=args.profile, hour=args.hour, weather=args.weather, lang=args.lang)
        if args.classic:
            query.update(portraitLight='classic')
        if args.practice:
            query.update(practice='staff')
            page.goto('/?'+urlencode(query),wait_until='domcontentloaded')
            page.wait_for_function('window.chronicle?.screen==="play" && !!chronicle.c.lesson && chronicle.stage.cast.staffReady')
            page.evaluate('async()=>{for(let i=0;i<24;i++)await new Promise(requestAnimationFrame)}')
        else:
            page.goto('/Tools/blocking.html?'+urlencode(query),wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
        for name in names:
            if args.practice and name == 'reach':
                page.keyboard.press('w')
                page.wait_for_function('chronicle.c.lesson.close && !chronicle.c.lesson.step')
                page.evaluate('async()=>{for(let i=0;i<8;i++)await new Promise(requestAnimationFrame)}')
            options = dict(vars(args),name=name)
            row = page.evaluate("async p => (await import('/Tools/portrait_return.mjs')).compare(p)",options)
            compare(name,row,out,errors,args.classic)
            report['scenes'][name] = row
            (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
            if errors:
                break
    if errors:
        raise RuntimeError(str(errors)[:1600])


if __name__ == '__main__':
    main()
