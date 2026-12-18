"""Pinned CC0 geometry inputs only. No software or community add-ons.
Download once prior to a clean production build. Hash pins in the manifest.
"""
from stonework import *
import requests,gzip,concurrent.futures
COMMIT='232321450cb8f1090efb30dd70465c6749dc94d6'
BASE='https://raw.githubusercontent.com/makehumancommunity/mpfb2/'+COMMIT+'/'
HERE=ART/'PublicDomain'/'Body'
def file_list():
    data=['3dobjs/base.obj','rigs/standard/rig.game_engine.json','rigs/standard/weights.game_engine.json']
    targets=[]
    for gender in ['male','female']:
        for age in ['old','young']:
            for pref in ['caucasian','african','asian']:
                targets.append(f'macrodetails/{pref}-{gender}-{age}')
            for muscle,weight in [('average','average'),('max','average'),('average','max'),('average','min')]:
                targets.append(f'macrodetails/universal-{gender}-{age}-{muscle}muscle-{weight}weight')
    for k in ['head-round','head-oval','head-fat-incr','head-fat-decr','head-rectangular','head-square','nose-curve-convex','nose-hump-incr','nose-scale-depth-incr','nose-point-down','nose-point-up','nose-greek-incr','chin-triangle','chin-width-incr','chin-cleft-incr','chin-prominent-incr','mouth-angles-up','mouth-laugh-lines-in','mouth-scale-horiz-incr','mouth-lowerlip-volume-incr','mouth-upperlip-volume-incr']:
        targets.append(k.split('-')[0]+'/'+k)
    data+=['targets/'+k+'.target.gz' for k in targets]
    return ['LICENSE.md']+['src/mpfb/data/'+f for f in data]
def collect():
    HERE.mkdir(parents=True,exist_ok=True)
    record=HERE/'source.json'
    old={r['name']:r['sha256'] for r in json.loads(record.read_text('utf8'))['files']} if record.exists() else {}
    def loadfile(name):
        u=BASE+name
        dst=HERE/name.split('/')[-1]
        if dst.exists():raw=dst.read_bytes()
        else:
            for attempt in range(3):
                response=requests.get(u,timeout=30)
                if response.ok:break
            response.raise_for_status()
            raw=response.content
            if name.endswith('.gz'):gzip.decompress(raw)
            if name.endswith('.json'):json.loads(raw)
        if name in old and digest(raw)!=old[name]:raise ValueError('Verify upstream change for '+name)
        writebytes(dst,raw)
        return dict(name=name,url=u,sha256=digest(raw),size=len(raw))
    with concurrent.futures.ThreadPoolExecutor(4) as t:
        files=list(t.map(loadfile,file_list()))
    emit(record,dict(source='MakeHuman Community, MPFB2',usage='Core mesh, weight, skeleton and shape data',license='CC0 1.0',revision=COMMIT,licensePage='https://www.makehumancommunity.org/about/license.html',files=files))
    print(len(files),sum(r['size'] for r in files))
if __name__=='__main__':collect()
