"""Acceptance checks for the isolated Basilica Cistern level.

Physical tests use the opened crossing. Native CisternWalk and CisternReturn
also exercise the two individual leaves, actor lifetime and recovery.
"""
from collections import Counter
import hashlib
import json

import numpy as np
import stonework as sw
from campaign import DEST
from campaign_life import sample
from basilica_site import CENTRE,LEVEL,register,SITE,STEP,GALLERY,HEADS
from sight import Probe


def geometry(street,hall):
    assert not set(street['meshes']).intersection(hall['meshes'])
    assert not any(r[0] in hall['meshes'] for r in street['actors'])
    assert sum(r[0]=='FH_BasilicaDoor' for r in street['actors'])==1
    assert all(r[0] in hall['meshes'] for r in hall['actors'])
    assert all(k.startswith('FH_') for k in hall['meshes'])
    assert all(not row[3].startswith('Basin')for row in street['lights'])
    assert all(row[3].startswith('Basin')for row in hall['lights'])
    tally=Counter(a[0] for a in hall['actors'])
    shafts=[a for a in hall['actors'] if a[0].startswith('FH_BasilicaShaft') or
            a[0] in ('FH_BasilicaKnot','FH_BasilicaSpolium')]
    expected=np.array([SITE.pt((i-13.5)*STEP,(j-5.5)*STEP,0.) for i in range(28)for j in range(12)])
    assert len(shafts)==336 and tally['FH_BasilicaSail']==377
    assert tally['FH_BasilicaShaft0']+tally['FH_BasilicaShaft1']+tally['FH_BasilicaSpolium']==98
    assert tally['FH_BasilicaSpolium']==2 and tally['FH_BasilicaKnot']==1
    assert np.max(abs(np.array([a[1:4] for a in shafts])-expected))<.00001
    assert np.linalg.norm(expected.mean(0)[:2]-CENTRE)<.0001
    moving=[a for a in hall['actors']if not a[-2]]
    assert sorted(r[-1]for r in moving)==['BasinLeafN','BasinLeafS','BasinWheelN','BasinWheelS']
    assert all(hall['meshes'][a[0]]['collision']==a[-1].startswith('BasinLeaf') for a in moving)
    for key in hall['meshes']:
        assert (DEST/(key+'.regia')).is_file(),key
    return dict(columns=len(shafts),bays=tally['FH_BasilicaSail'],placements=len(hall['actors']),
                pieces=len(hall['meshes']),localLights=len(hall['lights']))


def route(street,hall):
    paths=[]
    for name in ('CisternWalk','CisternDusk'):
        stops=json.loads((sw.TESTS/(name+'.json')).read_text('utf8'))['stops']
        assert stops[0][7] and not any(v[7] for v in stops[1:])
        assert all(bool(v[8])==name.endswith('Dusk') for v in stops)
        paths.append(sample([tuple(s[1:4]) for s in stops[1:-1]],.075))
    path=np.vstack(paths)
    angles=np.arange(28)*np.pi/14.
    rays=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    road=Probe(False,manifest=street,folder=DEST)
    upper,_=road.cast(path+[0.,0.,.71],[0,0,1.])
    lower,_=road.cast(path+[0.,0.,.71],[0,0,-1.])
    assert upper.min()>4. and lower.min()>2.,'Street geometry crosses the walk'
    clearance=[]
    carvingSight=[]
    for visual in (False,True):
        trace=Probe(visual,manifest=hall,folder=DEST)
        for h in (.48,1.01,1.72):
            d,k=trace.cast((path+[0.,0.,h])[:,None,:],rays[None,:,:])
            i,j=np.unravel_index(d.argmin(),d.shape)
            assert d.min()>.66,(path[i],trace.names[k[i,j]],h,d.min())
            clearance.append(round(float(d.min()),3))
        up,_=trace.cast(path+[0.,0.,.25],[0.,0.,1.])
        assert up.min()>4. and up.max()<16.,(up.min(),up.max())
        if not visual:
            d,k=trace.cast(path+[0.,0.,.61],[0.,0.,-1.])
            err=abs(.61-d)
            assert err.max()<.191,(err.max(),path[err.argmax()])
        else:
            # The last deck must leave both carved faces visible from the
            # examine point. Test a grid of sight lines at standing eye level.
            eye=np.array(SITE.pt(GALLERY[0],GALLERY[1],GALLERY[2]+1.65))
            for i,(x,y,z) in enumerate(HEADS):
                targets=np.array([SITE.pt(x+dx,y+.63,z+dz) for dx in np.linspace(-.39,.39,11)
                                  for dz in np.linspace(.72,1.42,11)])
                d,k=trace.cast(eye,targets-eye)
                visible=int(np.count_nonzero((trace.names[k]==f'FH_BasilicaGorgon{i}')&(d<=1.)))
                assert visible>=110,('Hidden carving',i,visible)
                carvingSight.append(visible)
            # Probe either side of the 3 mm joint running along the centre
            # of the boardwalk. A vertical ray through a seam sees water.
            offsets=np.asarray([[.037,.047],[-.042,.038],[.023,-.046],[-.037,-.022]])
            origins=(path+[0.,0.,.61])[:,None,:]+np.column_stack([offsets,np.zeros(len(offsets))])
            d,k=trace.cast(origins,[0.,0.,-1.])
            err=abs(.61-d).min(1)
            assert err.max()<.191,(err.max(),path[err.argmax()])
    return dict(samples=len(path),clearance=clearance,carvingRaysOf121=carvingSight,roof=float(up.min()))


def check():
    register()
    scene=(DEST/'world.json').read_bytes()
    street=json.loads(scene)
    raw=(DEST/(LEVEL+'.json')).read_bytes()
    room=json.loads(raw)
    assert hashlib.sha256(raw).hexdigest()==street['interiors'][LEVEL]
    result=dict(street=hashlib.sha256(scene).hexdigest(),interior=street['interiors'][LEVEL],
                site=geometry(street,room),route=route(street,room))
    assert scene==(DEST/'world.json').read_bytes()
    sw.emit(DEST.parent/'BasilicaCheck.json',result)
    print(result)

if __name__=='__main__':
    check()
