"""Clip the large shared batches. Everything is in original level metres."""
import math
import struct

import numpy as np
import stonework as sw
from campaign_area import RIM
from quay_plan import GRADES,street_floor

GROUND = {'Slopes','Peninsula','Sykai','QuarterLanes','QuarterSteps'}
SOLID = {'Landmark_Hippodrome','Landmark_Sphendone','Landmark_Carceres',
         'Landmark_Spina','Landmark_Eirene','ShoreStructures'}
WATER = {'Propontis','GoldenHorn','SouthSea'}
# The dense coastal water ends here. Extend the surface to the atmospheric
# horizon from these same edges in first_hill_horizon.py.
SEA_RIM = ((-2600,-2600),(4100,-2600),(4100,3900),(-2600,3900))
OPENINGS = {'StreetEnd', 'StreetEndCollision', 'Landing', 'LandingCollision',
            'SeaGrade07', 'SeaGrade07Collision','LowerWharf','LowerWharfCollision'}
OPENINGS.update(name+suffix for name in GRADES for suffix in ('','Collision'))
# Preserve the full-city precinct. Only the First Hill cut has the side
# passage leading from the active court to the Tribunal.
SERVICE = {'PalaceEnclosure', 'PalaceEnclosureCollision'}
OPENINGS.update(SERVICE)
BATCHES = GROUND | WATER | OPENINGS | {'PebbleBed','TideStones'}

def planes(rim=RIM):
    for a,b in zip(rim, rim[1:]+rim[:1]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=math.hypot(dx,dy)
        yield -dy/length,dx/length,(a[0]*dy-a[1]*dx)/length

def load(file):
    with file.open('rb') as stream:
        token,n,m,slots=struct.unpack('<4i',stream.read(16))
        if token!=115023:
            raise ValueError(file)
        v=np.fromfile(stream,sw.VERTEX,n)
        f=np.fromfile(stream,'<i4',m*4).reshape(-1,4)
        assert not stream.read(1) and f.shape==(m,4) and f[:,3].max()<slots
        return v,f

def cut(v,f,rim=RIM,boundaries=None):
    """Sutherland–Hodgman, interpolating all vertex streams on crossing edges.

    Each half plane clips all crossing triangles in two vectorised batches.
    Connectivity and winding of interior faces are preserved.
    """
    for nx,ny,nz,c in (boundaries if boundaries is not None else [(x,y,0.,k) for x,y,k in planes(rim)]):
        if not len(f):
            return v[:0],f
        d=v['pos'][:,0].astype('d')*nx+v['pos'][:,1].astype('d')*ny+c
        if nz:
            d+=v['pos'][:,2].astype('d')*nz
        d[np.abs(d)<.00004]=0.
        mask=(d>=0)[f[:,:3]]
        total=mask.sum(axis=1)
        kept=[f[total==3]]
        verts=[v]
        offset=len(v)
        for n in (1,2):
            rows=np.where(total==n)[0]
            if not len(rows):
                continue
            # Cyclic order a,b,c with a the lone vertex on its side.
            m=mask[rows]
            start=(m if n==1 else ~m).argmax(axis=1)
            a,b,g=f[rows[:,None],(start[:,None]+np.arange(3))%3].T
            left=np.r_[a,a]
            right=np.r_[b,g]
            t=(d[left]/(d[left]-d[right]))[:,None]
            w=np.empty(len(t),dtype=sw.VERTEX)
            for key in sw.VERTEX.names:
                blend=(1.-t)*v[key][left]+t*v[key][right]
                if key=='rgba':
                    blend=np.rint(blend).clip(0,255)
                elif key=='normal':
                    length=np.linalg.norm(blend,axis=1,keepdims=True)
                    blend=np.where(length<1e-7,v[key][left],blend/np.maximum(length,1e-7))
                w[key]=blend
            verts.append(w)
            ab,ag=np.arange(offset,offset+len(w),dtype='<i4').reshape(2,-1)
            offset+=len(w)
            slot=f[rows,3]
            if n==1:
                kept.append(np.column_stack((a,ab,ag,slot)))
            else:
                kept.append(np.column_stack((ab,b,g,slot)))
                kept.append(np.column_stack((ab,g,ag,slot)))
        f=np.concatenate(kept)
        if len(verts)>1:
            v=np.concatenate(verts)
        # Compact before the next plane, especially on the peninsula.
        flags=np.zeros(len(v),bool)
        flags[f[:,:3]]=True
        f[:,:3]=(np.cumsum(flags,dtype='<i4')-1)[f[:,:3]]
        v=v[flags]
    return v,f

MARKET_X, MARKET_Y = -101.16, 31.392

QUAY_EXIT = -8.65
GARDEN_EXIT = 224.
EAST_EXIT = -222.+8.5*156./27.

def open_bay(v,f,name):
    from mason import Frame
    from shore_plan import shore,HIGH,YAW
    from lanes import streetFrame
    if name in SERVICE:
        # South of the last office, between its back wall and the return.
        # The visible reveal and sleeve are part of the new passage.
        return opening(v,f,Frame(None,20.492,241.54,-.343,90.),1.41,.92,.92,.50,3.257)
    if name.startswith(GRADES):
        return street_floor(v,f,name)
    if name.startswith('SeaGrade07'):
        from monastery_site import quay_bay
        return opening(v,f,quay_bay(),2.87,.56,.52,.82,3.02)
    if name.startswith('LowerWharf'):
        from shore_journey import Z,BAY
        base=Frame(None,*shore(*BAY),Z,YAW+90.)
        return opening(v,f,base,1.718,.636,.636,.007,1.945)
    if name.startswith('StreetEnd'):
        base=streetFrame(None).sub(MARKET_X,MARKET_Y)
        return opening(v,f,base,1.57,1.02,.91,.28,3.04)
    if name.startswith('Landing'):
        # Clear the end parapet without slicing the yard's paving.
        base=Frame(None,*shore(-30.7,QUAY_EXIT),HIGH,YAW+90.)
        return opening(v,f,base,2.54,.76,.76,.003,2.48)
    raise ValueError(name)

def opening(v,f,base,half,near,far,bottom,top):
    """Subtract the same oriented volume from a visible wall and its proxy."""
    axes=[(base.c,base.s,0.,half,half),(-base.s,base.c,0.,near,far),(0.,0.,1.,bottom,top)]
    planes3=[]
    for x,y,z,low,high in axes:
        offset=x*base.x+y*base.y+z*base.z
        planes3.extend([(x,y,z,low-offset),(-x,-y,-z,high+offset)])
    # Only split triangles which might actually enter this doorway.
    test=np.ones(len(f),bool)
    for x,y,z,c in planes3:
        d=v['pos']@np.array([x,y,z])+c
        test&=(d[f[:,:3]].max(axis=1)>0)
    assert test.any()
    keep=[f[~test]]
    vertices=[v]
    size=len(v)
    p,q=v,f[test]
    for boundary in planes3:
        if not len(q):
            break
        a,b=cut(p,q,boundaries=[tuple(-t for t in boundary)])
        if len(b):
            b[:,:3]+=size
            keep.append(b)
            vertices.append(a)
            size+=len(a)
        p,q=cut(p,q,boundaries=[boundary])
    return np.concatenate(vertices),np.concatenate(keep)

def rebuild(source,name,rec):
    """Give changed meshes unique Unreal names, including collision changes."""
    v,f=load(source/(name+'.regia'))
    if name in BATCHES:
        # Water is a backdrop. Keep a low-cost horizon beyond the dry rim.
        if name in WATER:
            v,f=cut(v,f,SEA_RIM)
        else:
            v,f=cut(v,f)
    if name in ('Peninsula','Slopes'):
        from marmara_site import cutback
        cutback(v)
    if name in ('Slopes','QuarterLanes'):
        from monastery_site import excavate
        v,f=excavate(v,f,opening)
    if name=='Peninsula':
        from palace_ground import excavate as palace_wells
        v,f=palace_wells(v,f,opening)
    if name=='Slopes':
        from stable_sites import terrace
        v,f=terrace(v,f)
    if name in OPENINGS:
        v,f=open_bay(v,f,name)
    if not len(f):
        return None
    solid=rec['collision'] or name in GROUND or name in SOLID
    part=sw.Piece('FH_'+name,'Proxy' if rec['proxy'] else 'Solid' if solid else 'Art',
                  cast=rec['cast'],df=rec['df'],nanite=rec['nanite'])
    slots,indices=np.unique(f[:,3],return_inverse=True)
    from hill_finish import hillside
    for slot in slots:
        part.slot(hillside(name,rec['materials'][int(slot)]))
    f[:,3]=indices.ravel()
    part.batches=[(v,f)]
    part.vertices=len(v)
    return part.save(auto=False)
