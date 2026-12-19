"""Trace the four gallery mouths and guard against a second false light."""
import json
from itertools import product
import numpy as np
from sight import Probe,DATA,TESTS
from pierlight import AXIS,INFILL

def check():
    world=json.loads((DATA/'world.json').read_text('utf8'))
    route=json.loads((TESTS/'PierFlight.json').read_text('utf8'))['stops']
    assert np.allclose([s[3]+1.699 for s in route[:2]],[16.9164,17.007],rtol=0,atol=.0001)
    probe=Probe(bounds=([-19,-23,13],[19,23,20]),manifest=world)
    for sx,sy in product((-1,1),repeat=2):
        key=('E' if sx>0 else 'W')+('S' if sy>0 else 'N')
        assert 'Glass' not in world['meshes']['Tower_'+key]['materials']
        def depth(xs,z):
            xx,zz=np.meshgrid(xs,z)
            points=np.stack([xx*sx,np.full(xx.shape,14.*sy),zz],-1)
            d,i=probe.cast(points,[0.,sy,0.])
            return d,probe.names[i]
        d,owner=depth(np.linspace(AXIS-.71,AXIS+.71,31),np.linspace(14.83,17.42,21))
        if key not in INFILL:
            assert np.all(d>8.90),(key,float(d.min()),set(owner[d<8.9]))
        else:
            assert np.all((d>1.7)&(d<2.1)),(key,d.min(),d.max())
        stone=np.r_[np.linspace(11.62,AXIS-1.15,19),np.linspace(AXIS+1.15,18.42,19)]
        assert np.max(depth(stone,[15.,16.,17.])[0])<1.66,key
        assert np.max(depth(np.linspace(AXIS-.77,AXIS+.77,19),[13.82,14.39,19.01])[0])<1.98,key
        print(key,'gallery',d.size,'rays, minimum clear depth from nave station %.3f m'%d.min())
if __name__=='__main__':check()
