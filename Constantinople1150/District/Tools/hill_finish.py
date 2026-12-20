"""Register First Hill ground surface maps without changing any city material."""
from pathlib import Path
import json
import numpy as np
import stonework as sw
from transfer import writeimage
from finishes import maps
import court_paving
import hill_soil

PAVING={k:'FH_Paving'+k for k in court_paving.STREETS}
EARTH='FH_OrchardFloor'
VERGE='FH_LaneEdge'
RECEIPTS=sw.OUT/'Campaign'/'Paving'


def register(world):
    namespace={}
    seed=b''.join(Path(file).read_bytes() for file in
                  (court_paving.__file__,hill_soil.__file__,__file__))
    RECEIPTS.mkdir(parents=True,exist_ok=True)
    for key,name in [*PAVING.items(),('Orchard',EARTH),('Edge',VERGE)]:
        n=1024 if key=='Edge' else 2048
        stamp=sw.digest(seed+str((key,n)).encode())
        record=RECEIPTS/(name+'.json')
        old=json.loads(record.read_text('utf8')) if record.exists() else {}
        files=[sw.TEXTURES/(name+'_'+c+'.png') for c in 'CNM']
        if old.get('source')!=stamp or any(not p.is_file() for p in files) or (
                old.get('maps')!=[sw.digest(p.read_bytes()) for p in files]):
            generator=court_paving if key in PAVING else hill_soil
            *pics,repeat=generator.make(key,n)
            for p,rgb in zip(files,pics):
                assert rgb.dtype==np.uint8 and rgb.shape==(n,n,3)
                writeimage(p,rgb)
            old=dict(source=stamp,maps=[sw.digest(p.read_bytes()) for p in files],
                     repeat=repeat,pixels=n)
            sw.emit(record,old)
            del pics,rgb
        maps(name,1.,1.,tuple(old['repeat']))
        namespace[name]=sw.surfaces[name]
    assert not set(world['materials']).intersection(namespace)
    world['materials'].update(namespace)
    return dict(textures=len(namespace)*3,paving=list(PAVING),terrain=[EARTH,VERGE])


def hillside(name,mat):
    if name=='Slopes' and mat=='Pasture':
        return EARTH
    return mat


if __name__=='__main__':
    print(register({'materials':{}}))
