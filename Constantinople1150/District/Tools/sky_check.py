"""Validate the sky masks, camera schedule and optional live SkyCycle capture.

Use --capture with the folder containing result.txt and sky.csv. Add
--images for a first-pass scan. A human should still compare the frames.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image
from sky_charts import ROOT, SIZE, route, masks

def require(ok,what):
    if not ok:
        raise ValueError(what)

def source():
    atlas=np.asarray(Image.open(ROOT/'Art'/'Textures'/'VaultSky_M.png'))
    require(atlas.shape==(SIZE,SIZE,3),'sky atlas size')
    require(np.array_equal(atlas,masks()),'stale or nondeterministic sky atlas')
    for i,name in enumerate(('cirrus','moon','dust')):
        layer=atlas[:,:,i].astype(float)
        require(25.<layer.std()<105.,name+' contrast')
        if i!=1:
            for k in (0,1):
                join=np.abs(np.take(layer,0,k)-np.take(layer,-1,k)).mean()
                internal=np.abs(np.diff(layer,axis=k)).mean()
                require(join<internal*1.65,name+' seam')
    path=ROOT/'Saved'/'DistrictReview'/'SkyCycle.json'
    require(json.loads(path.read_text('utf8'))==route(),'stale sky route')
    shots=route()['stops']
    require(len(set(s[0] for s in shots))==len(shots),'duplicate shot')
    for row in shots:
        t=int(row[0][-4:])
        require(0<=t<1200 and row[7] and row[8]==(t>=720) and row[10]==(t>=1020),row)
    for match in ('East','West','Pier'):
        group=[tuple(row[1:6]) for row in shots if row[0].startswith(match)]
        require(len(group)>1 and len(set(group))==1,match+' cameras differ')
    print(f'Atlas deterministic at {SIZE} x {SIZE}. Checked {len(shots)} stops and three repeated cameras.')

def check_capture(path,images):
    result=dict(row.split('=',1) for row in (path/'result.txt').read_text('utf8').splitlines() if '=' in row)
    require(result['passed']=='1','engine reported a failed sky run')
    with (path/'sky.csv').open(encoding='utf8',newline='') as file:
        rows=list(csv.DictReader(file))
    shots=route()['stops']
    require(int(result['skyChecks'])>=24009 and int(result['skyShots'])==len(rows)==len(shots),'sky checks or samples')
    for entry,shot in zip(rows,shots):
        label=entry['view']
        require(shot[0]==label and int(label[-4:])==float(entry['seconds']),label+' sampled wrong hour')
        require(shot[8]==bool(int(entry['night'])) and shot[10]==bool(int(entry['late'])),label+' street flags')
        require(all(math.isfinite(float(v)) for k,v in entry.items() if k!='view'),label+' non-finite value')
        for key in ('dusk','twilight','stars'):
            require(0.<=float(entry[key])<=1.,label+' '+key)
    by_id={r['view']:{k:float(v) for k,v in r.items() if k!='view'} for r in rows}
    require(abs(by_id['East0122']['sunAltitude']-23.)<.1,'opening sunlight')
    require(by_id['East0360']['sunAltitude']>55. and by_id['East0360']['sunLux']>=25.,'midday')
    require(by_id['East1062']['sunLux']==0. and by_id['East1062']['moonLux']>.37,'night lighting')
    require(by_id['Stars0910']['stars']==1.,'absent star field')
    for key,threshold in [('sunAltitude',.5),('sunLux',2.),('dusk',.07),('moonLux',.04)]:
        require(abs(by_id['West0719'][key]-by_id['West0721'][key])<threshold,'dusk discontinuity in '+key)
    print(f"Validated {result['skyChecks']} engine checks and {len(rows)} samples.")
    if not images:return
    skies={}
    for item in rows:
        label=item['view']
        picture=np.asarray(Image.open(path/(label+'.png')).convert('RGB'))
        h,w,_=picture.shape
        stripe=picture[:max(1,h//4)].astype('f')
        require(stripe.max()>5 and stripe.mean()<253,label+' blank or blown out')
        skies[label]=stripe.mean(axis=(0,1))
        print(label,w,h,*np.round(skies[label],1))
    require(np.linalg.norm(skies['East0360']-skies['East1062'])>35,'day/night sky unchanged')
    require(np.linalg.norm(skies['West0719']-skies['West0721'])<65,'inspect dusk pair for a jump')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture',type=Path)
    parser.add_argument('--images',action='store_true')
    args=parser.parse_args()
    source()
    if args.capture:check_capture(args.capture,args.images)
    elif args.images:parser.error('--images needs --capture')
