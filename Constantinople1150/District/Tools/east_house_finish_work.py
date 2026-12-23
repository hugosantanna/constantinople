"""Bind the East household recipes to the room kit and its garden trades.

The 30 trading households are grouped by patch. Their wall coordinates are
already in district metres. Map each span back to its own sill, even when
several workshops share a render batch. Leave collision and movable leaves
entirely outside the material pass.
"""
from collections import Counter
import json
from math import cos, radians, sin
import re

import numpy as np

from east_house_finish import BASE, BEAM, PAINT, WALL
from mesh_record import matches_piece
import stonework as sw


LOCAL = re.compile(r'FH_East(?:House\d+|Returns\d+|Edges\d+|'
                   r'Court(?:Studio|Portico|Nursery|Water|Drying))(?:Trim)?')
# House prototypes and the grouped, locally authored pieces have independent
# material slots. Both slots point to the very same imported texture assets.
SLOTS = {'Gardens':'FH_EastLime', 'GardenBase':'FH_EastBase',
         'GardenTimber':'FH_EastPaint'}
WASHES = {'ShellWash':(1.,.98,.94), 'EarthGreen':(.615,.84,.708),
          'WardEastPlaster':(1.,.763,.725), 'AshWash':(.707,.818,.964)}
# Selected lower fronts only. The numbers are addresses in EastHouseholds.
FRUIT = {1,11,29,36,42,61,64,72,87}


def owners(p, faces, rooms):
    """Find the one house containing each wall triangle in the trade batch."""
    centres=p.p[p.f[faces,:3],:2].mean(axis=1)
    found=np.full(len(faces),-1,dtype='i')
    for i,row in enumerate(rooms):
        a=radians(row['yaw'])
        along=np.array([cos(a),sin(a)])
        out=np.array([-sin(a),cos(a)])
        lot=np.asarray(row['lot'])
        w,d=np.linalg.norm(np.diff(lot[:3],axis=0),axis=1)
        delta=centres-row['at'][:2]
        u,v=delta@along,delta@out
        hit=(abs(u)<.5*w+.28)&(v<1.18)&(v>-d-.45)
        if (found[hit]>=0).any():
            raise ValueError('Ambiguous workshop wall in '+p.name)
        found[hit]=i
    if (found<0).any():
        raise ValueError('Unclaimed workshop wall in '+p.name)
    for i in np.unique(found):
        yield rooms[i],faces[found==i]


def lime(p,rooms):
    """A continuous wash over each wall and its window surrounds."""
    faces=np.flatnonzero(np.isin(p.keys,tuple(WASHES)))
    decorated=set()
    for row,subset in owners(p,faces,rooms):
        ids=np.unique(p.f[subset,:3])
        a=radians(row['yaw'])
        cs,sn=cos(a),sin(a)
        x,y,z=(p.p[ids]-row['at']).T
        u,v=x*cs+y*sn,y*cs-x*sn
        nx,ny,nz=p.v['normal'][ids].T
        along=nx*cs+ny*sn
        out=ny*cs-nx*sn
        # No repeated border on the gable, the inner face of the room,
        # window reveals or tall side walls. Decoration follows the sill.
        front=(out>.98)&(v>-.027)&(v<.14)
        phase=(row['seed']%197)/197.
        top=3.32*row['levels']+.45
        tx=np.where(abs(out)>abs(along),u,v)/WALL[0]+phase
        ty=.187+.688*(top-z)/top
        # Project every corner of the gable together. Switching the scale
        # at just the apex would stretch or invert the wash across the face.
        f=p.f[subset,:3]
        heights=p.p[f,2]-row['at'][2]
        gable=np.isin(ids,np.unique(f[heights.max(1)>top]))
        if gable.any():
            span=max(WALL[1],np.ptp(z[gable])/.572)
            ty[gable]=.782-(z[gable]-z[gable].min())/span
        horizontal=abs(nz)>.16
        tx[horizontal]=u[horizontal]/WALL[0]+phase
        ty[horizontal]=.476+v[horizontal]/53.
        if row['address'] in FRUIT:
            # Each complete face needs one projection, even where one corner
            # rests exactly on the first floor beam.
            lower=np.isin(ids,np.unique(f[heights.min(1)<3.27]))
            use=lower&front&~horizontal&~gable
            if use.any():
                ty[use]=(3.265-z[use])/WALL[1]
                decorated.add(row['address'])
        p.uv[ids]=np.stack((tx,ty),axis=1)
    for key,tint in WASHES.items():
        subset=np.flatnonzero(p.keys==key)
        if len(subset):
            ids=np.unique(p.f[subset,:3])
            p.colour[ids]=np.minimum(p.colour[ids]*tint+.5,255.)
    p.keys[faces]=SLOTS['Gardens']
    return decorated


def base(p):
    """Only the broad stone faces. Keep isolated brick piers and sills."""
    faces=np.flatnonzero(np.isin(p.keys,('Battered','PaleBrick','Rubble','Blocks')))
    span=np.ptp(p.p[p.f[faces,:3]],axis=1)
    use=faces[(span[:,:2].max(axis=1)>1.12)&(span[:,2]>.308)]
    if len(use):
        ids=np.unique(p.f[use,:3])
        p.scale(ids,BASE,(p.salt,.18+p.salt*.31))
        p.keys[use]=SLOTS['GardenBase']


def fresh_trim(path,key,meta):
    """Rebind one paint slot in the manifest and leave the trim file intact."""
    data=path.read_bytes()
    info=dict(meta)
    sig=info.pop('hash')
    if not matches_piece(key,info,data,sig):
        raise ValueError('Stale East trim '+key)
    info['materials']=[SLOTS['GardenTimber'] if k=='WardEastTimber' else k
                       for k in info['materials']]
    info['hash']=sw.digest(json.dumps(info,sort_keys=True).encode()+data)
    return info


def workshops(world,scene,painter,recipes,prefix):
    """Paint only the named, static local batches from east_households."""
    report=json.loads((scene.parent/'EastHouseholds.json').read_bytes())
    rooms=[r for r in report['plots'] if r['opening'] in ('room','counter')]
    if tuple(world['materials']['WardEastTimber']['metres'])!=BEAM:
        raise ValueError('Review the timber grain alignment')
    material=world['materials']
    for key,slot in SLOTS.items():
        if slot in material:
            raise ValueError('Reserved East slot already registered '+slot)
        material[slot]=dict(recipes[prefix+key])
    changed={}
    fruit=set()
    uses=Counter()
    for key,meta in world['meshes'].items():
        if not LOCAL.fullmatch(key):
            continue
        if meta['collision'] or meta['proxy']:
            raise ValueError('Unexpected collision on East art '+key)
        if key.endswith('Trim'):
            if 'WardEastTimber' not in meta['materials']:
                continue
            export=fresh_trim(scene/(key+'.regia'),key,meta)
        else:
            p=painter(scene,key,meta,'Gardens',material)
            if key.startswith('FH_EastHouse'):
                fruit.update(lime(p,rooms))
            base(p)
            timber=p.keys=='WardEastTimber'
            if timber.any():
                ids=np.unique(p.f[timber,:3])
                tint=PAINT[(p.seed//17)%len(PAINT)]
                p.colour[ids]=np.minimum(p.colour[ids]*tint+.5,255.)
                p.keys[timber]=SLOTS['GardenTimber']
            if not np.isin(p.keys,tuple(SLOTS.values())).any():
                continue
            export=p.write(scene,key)
        changed[key]=export
        uses.update(k for k in export['materials'] if k in SLOTS.values())
    if fruit!=FRUIT:
        raise ValueError('Recheck painted garden fronts '+str(FRUIT^fruit))
    world['meshes'].update(changed)
    sw.emit(scene.parent/'EastHouseFinish.json',
            dict(working=len(rooms),paintedFronts=sorted(fruit),uses=uses,
                 models=list(changed),textures={v:prefix+k for k,v in SLOTS.items()}))
