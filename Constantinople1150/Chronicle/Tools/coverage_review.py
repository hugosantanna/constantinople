"""Inspect thin geometry and translucent lamp coverage at identical camera poses."""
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


def capture(out, label, sample):
    images = {}
    for key in ['capture', 'bare', 'final']:
        raw = sample.pop(key, None)
        if raw:
            data = b64decode(raw)
            (out/f'{label}-{key}.png').write_bytes(data)
            images[key] = np.asarray(Image.open(BytesIO(data)).convert('RGB'), dtype='f')
    values = images['capture']
    if 'bare' in images:
        delta = values-images['bare']
        sample['glassPixels'] = int((abs(delta).max(axis=2) > 1).sum())
        if 'final' in images:
            sample['repeatPeak'] = float(abs(values-images['final']).max())
        return values, delta
    data = b64decode(sample['control'].pop('data'))
    return values, np.frombuffer(data,dtype='<f2').reshape(-1,4)


def compare(name, entry, frames, errors):
    old, new = entry['centre'], entry['covered']
    before, control0 = frames['centre']
    after, control1 = frames['covered']
    delta = abs(before-after).max(axis=2)
    diff = dict(changed=int((delta > 1).sum()), peak=int(delta.max()),
                mean=float(delta.mean()))
    entry['difference'] = diff
    if old['calls'] != new['calls']:
        errors.append(f'{name} changed draw calls')
    if 'glassPixels' in new:
        diff['glassPeak'] = float(abs(control1-control0).max())
        diff['glassMean'] = float(abs(control1-control0).mean())
        if diff['glassMean'] > .01:
            errors.append(f'{name} changed the contribution from glass')
        for frame in [old,new]:
            if (frame.get('changedDepth', 0) or frame.get('repeatPeak', 0) > 1
                    or not frame['glassPixels'] or frame['sweep']['p95'] > 3):
                errors.append(f'{name} changed glass coverage, movement, depth or paused frame')
        print(name, 'glass delta', diff['glassMean'], 'covered', new['glassPixels'],
              'depth', new.get('changedDepth'), 'sweep', new['sweep']['p95'], flush=True)
        return
    if old['programs'] != new['programs'] or old['samples'] != new['samples']:
        errors.append(f'{name} changed program count or sample count')
    diff['sameSingleSample'] = old['control']['hash'] == new['control']['hash']
    linear = abs(control1.astype('f')-control0.astype('f'))[:,:3].max(axis=1)
    diff['singleMean'] = float(linear.mean())
    diff['singlePeak'] = float(linear.max())
    diff['singleCount'] = int((linear > 0).sum())
    if diff['singleMean'] > 1e-6:
        errors.append(f'{name} changed single-sample colour')
    for key, clean in new['clean'].items():
        raw = new[key]
        if (clean['invalid'] or clean['negative'] or raw['invalid'] or raw['minimum'] < -.00197):
            errors.append(f'{name} invalid {key} radiance beyond Three dither')
    print(name, 'samples', new['samples'], 'negatives',
          old['hdr'] and old['hdr']['negative'], new['hdr'] and new['hdr']['negative'],
          'undithered', new['clean'].get('hdr',{}).get('negative'),
          'single exact', diff['sameSingleSample'], 'display delta', diff['changed'], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('label',type=slug)
    parser.add_argument('shots',nargs='*',type=slug)
    parser.add_argument('--width',type=int,default=640)
    parser.add_argument('--height',type=int,default=360)
    parser.add_argument('--hour',choices=['dawn','day','dusk','night'],default='dawn')
    parser.add_argument('--profile',choices=['light','high','study'],default='high')
    parser.add_argument('--weather',choices=['clear','rain','downpour','after'],default='clear')
    args = parser.parse_args()
    out = WORK/'Chronicle'/'Coverage'/args.label
    out.mkdir(parents=True,exist_ok=True)
    names = args.shots or ['leon','anna','start','duel','gallery','cone']
    errors = []
    paths = [Path('Engine')/(key+'.mjs') for key in
             ('coverage','crowd-material','portrait-light','surfaces','finish','lamp-glass')]
    paths += [Path(__file__).with_suffix('.mjs'), MOUNTS['assets/district/']/'district.json.gz',
              MOUNTS['assets/characters/']/'manifest.json']
    report = dict(settings=vars(args),scenes={name:{} for name in names},errors=errors,
                  source={p.name:sha256(p.read_bytes()).hexdigest() for p in paths})
    frames = {name:{} for name in names}
    route = '**/Engine/coverage.mjs'
    # Rebuild a reference page with only the interpolation qualifier removed.
    # This keeps the control in the test harness, out of the game's options.
    source = paths[0].read_text(encoding='utf8')
    if source.count("'centroid varying'") != 1:
        raise RuntimeError('Recheck coverage reference qualifier')
    reference = source.replace("'centroid varying'", "'varying'")
    with browser_page(args.width,args.height,errors=errors) as page:
        for mode in ['centre','covered']:
            if mode == 'centre':
                page.route(route, lambda q: q.fulfill(body=reference,content_type='text/javascript'))
            else:
                page.unroute(route)
            query = urlencode(dict(profile=args.profile,shot='start',hour=args.hour,
                                   weather=args.weather,inspect=1))
            page.goto('/Tools/blocking.html?'+query,wait_until='domcontentloaded')
            page.wait_for_function('window.initial !== undefined')
            for name in names:
                options = dict(name=name,weather=args.weather,hour=args.hour)
                data = page.evaluate("async p => (await import('/Tools/coverage_review.mjs')).sample(p)",options)
                frames[name][mode] = capture(out,name+'-'+mode,data)
                row = report['scenes'][name]
                row[mode] = data
                if mode == 'covered':
                    compare(name,row,frames.pop(name),errors)
                (out/'report.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if errors:
        raise RuntimeError(str(errors)[:700])


if __name__ == '__main__':
    main()
