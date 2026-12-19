"""Exercise the saved pottery assets, including the float32 round trip."""
import json
import struct
import numpy as np
from stonework import DATA,VERTEX
from potsherds import closed,measure


def triangles(name):
    with open(DATA/(name+'.regia'),'rb') as f:
        tag,n,m,_=struct.unpack('<4i',f.read(16))
        assert tag==115023,name
        points=np.fromfile(f,VERTEX,n)['pos'].astype('f8')
        indices=np.fromfile(f,'<i4',m*4).reshape(-1,4)
        assert not f.read(),name
    return points[indices[:,2::-1]]


def verify():
    world=json.loads((DATA/'world.json').read_text(encoding='utf-8'))
    shop=world['wares']
    seen=set()
    broken=0
    for key,v in shop['types'].items():
        source=world['meshes'][v['mesh']]
        if not v['fracture']:
            assert not v['pieces'],key
            continue
        count=len(v['pieces'])
        assert v['sound']=='clay' and 5<=count<=12,key
        assert abs(sum(p['fraction'] for p in v['pieces'])-1.)<.00001,key
        body=triangles(v['mesh'])
        volume=measure(body)
        assert volume>0.,key
        pieces=[]
        for p in v['pieces']:
            name=p['mesh']
            assert name not in seen,name
            seen.add(name)
            meta=world['meshes'][name]
            assert meta['materials']==source['materials'] and not meta['nanite'],name
            hull,=meta['convex']
            assert 4<=len(hull)<=64,name
            part=triangles(name)
            assert closed(part),name
            assert abs(measure(part)/volume-p['fraction'])<.00001,name
            pieces.append(part+p['at'])
        restored=np.concatenate(pieces)
        assert abs(measure(restored)/volume-1.)<.00001,key
        for op in (np.min,np.max):
            assert np.max(abs(op(restored,axis=(0,1))-op(body,axis=(0,1))))<.00001,key
        broken+=1
    assert broken==8 and {k for k in world['meshes'] if k.startswith('Sherd_')}==seen
    print(broken,'breakable models,',len(seen),'closed pottery pieces with matched bounds, mass and volume.')


if __name__=='__main__':verify()
