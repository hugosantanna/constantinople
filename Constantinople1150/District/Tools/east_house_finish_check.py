"""Check the East household materials and sample them from sill height."""
from collections import Counter
import json
from pathlib import Path

import numpy as np

from campaign_mesh import load
from east_house_finish import EXTRA
from east_house_finish_work import FRUIT, LOCAL, SLOTS
from house_surfaces import PREFIX
from mesh_record import matches_piece
import stonework as sw


def read(path):
    return json.loads(path.read_bytes())


def walls(plots):
    """Sample from outside all four sides. Report frontages separately."""
    starts=[]
    directions=[]
    tags=[]
    for plot in plots:
        if plot['opening']=='court':
            continue
        poly=np.asarray(plot['lot'])
        centre=poly.mean(0)
        for a,b in zip(poly,np.roll(poly,-1,axis=0)):
            out=.5*(a+b)-centre
            out/=np.linalg.norm(out)
            yaw=np.radians(plot['yaw'])
            front=out@np.array([-np.sin(yaw),np.cos(yaw)])>.99
            for point in np.linspace(a,b,19)[1:-1]:
                xy=point+1.90*out
                for z in (1.2,1.61,2.02):
                    starts.append((*xy,plot['at'][2]+z))
                    directions.append((-out[0],-out[1],0.))
                    tags.append((plot['address'],plot['opening'],front))
    return np.asarray(starts,'f'),np.asarray(directions,'f'),tags


def sample(scene,world,plots,names):
    """Count the first art surface, including occlusion by the local kit."""
    from sight import Probe
    probe=Probe(True,filter=lambda k,_:k in names,manifest=world,folder=scene)
    start,direction,tags=walls(plots)
    hit=probe.engine.run(start,direction,output=True)
    which=np.full(len(hit['geomID']),'outside',dtype=object)
    for index in np.unique(hit['geomID']):
        if index<0:
            continue
        key=probe.names[index]
        group=(index==hit['geomID'])&(hit['tfar']<=2.40)
        if not group.any():
            continue
        slots=np.asarray(world['meshes'][key]['materials'])
        _,faces=load(scene/(key+'.regia'))
        which[group]=slots[faces[hit['primID'][group],3]]
    return tags,which


def courts(plots,backs):
    """Verify both rear wall panels in each planted court."""
    n=0
    for plot in plots:
        if plot['opening']!='court':
            continue
        a=np.radians(plot['yaw'])
        x,y=(backs-np.asarray(plot['at'][:2])).T
        u=x*np.cos(a)+y*np.sin(a)
        v=y*np.cos(a)-x*np.sin(a)
        for side in (-1,1):
            wall=(abs(u-2.107*side)<1.15)&(abs(v+3.064)<.18)
            if wall.sum()<4:
                raise ValueError('Missing East garden wall '+str(plot['address']))
        n+=1
    if n!=10:
        raise ValueError('Review the planted courts')
    print('Garden courts with two painted stone returns',n)


def check(scene):
    world=read(scene/'world.json')
    homes=read(scene.parent/'EastHouseholds.json')
    finish=read(scene.parent/'EastHouseFinish.json')
    proto=read(scene.parent/'HouseSurfaces.json')
    study=read(scene.parent.parent/'Quarters.json')
    aliases={SLOTS[k]:PREFIX+k for k in EXTRA}
    if finish['textures']!=aliases or set(finish['paintedFronts'])!=FRUIT:
        raise ValueError('Review the East texture assignments')
    for target,source in aliases.items():
        if world['materials'][target]!=world['materials'][source]:
            raise ValueError('The East trade kit lost its shared maps '+target)
    slots=set(aliases)|set(aliases.values())
    inherited={k for k in proto['sources'] if k.endswith('_Gardens')}
    working=set(finish['models'])
    allowed=inherited|working
    lots={tuple(p['pose'][:2]) for p in study['lots']
          if p['zone']=='East gardens' and p['levels']}
    counts=Counter()
    for key,x,y,*rest in world['actors']:
        if key in inherited:
            if (x,y) not in lots:
                raise ValueError('Unrelated house received garden paint '+key)
            counts['joinery' if 'Joinery' in key else 'homes']+=1
        elif key in working:
            if not LOCAL.fullmatch(key) or not rest[-2] or rest[-1]:
                raise ValueError('Unexpected trade actor '+key)
    if counts!={'homes':66,'joinery':51} or finish['working']!=30:
        raise ValueError('East stock changed '+str(counts))
    backs=[]
    for key,meta in world['meshes'].items():
        refs=slots.intersection(meta['materials'])
        if refs and key not in allowed:
            raise ValueError('East finish on another model '+key)
        if key not in allowed:
            continue
        if (meta['collision'] or meta['proxy'] or
                refs.intersection(world.get('surfaceOverrides',{}).get(key,{}))):
            raise ValueError('Unexpected collision or material override '+key)
        if key in inherited:
            continue    # house_check compares these with the city masters
        path=scene/(key+'.regia')
        info=dict(meta)
        signature=info.pop('hash')
        if not refs or not matches_piece(key,info,path.read_bytes(),signature):
            raise ValueError('Check the East mesh signature '+key)
        v,f=load(path)
        keys=np.asarray(meta['materials'])[f[:,3]]
        if key.startswith('FH_EastEdges'):
            corners=f[keys==SLOTS['GardenBase'],:3]
            backs.append(v['pos'][corners,:2].mean(axis=1))
        # A switch of projection at the apex alone can pass the UV area
        # check while folding the wash vertically on a broad gable.
        plaster=f[keys==SLOTS['Gardens'],:3]
        if len(plaster):
            height=v['pos'][plaster,2]
            walls=(np.ptp(height,axis=1)>.52)&(abs(v['normal'][plaster,2]).max(1)<.02)
            tri=plaster[walls]
            z=height[walls]
            t=v['uv'][tri,1]
            i=np.arange(len(tri))
            drop=t[i,z.argmin(1)]-t[i,z.argmax(1)]
            if (drop<.049*np.ptp(z,axis=1)).any():
                raise ValueError('Stretched or inverted East wash '+key)
        mask=np.isin(keys,list(refs))
        uv=v['uv'][f[mask,:3]]
        a,b=uv[:,1]-uv[:,0],uv[:,2]-uv[:,0]
        if not (abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])>1e-10).all():
            raise ValueError('Collapsed garden texture '+key)
    courts(homes['plots'],np.concatenate(backs))
    # Include untreated static pieces such as goods and pottery. This test
    # isolates the local kit, with moving doors and pedestrians excluded.
    visible=inherited|{key for key in world['meshes'] if LOCAL.fullmatch(key)}
    tags,material=sample(scene,world,homes['plots'],visible)
    address,kind,front=(np.asarray(col) for col in zip(*tags))
    painted=np.isin(material,list(slots))
    if set(address[painted])!=set(address):
        raise ValueError('A dwelling has no visible East surface')
    for name in ('private','room','counter'):
        mask=kind==name
        n=int(painted[mask].sum())
        m=int(painted[mask&front].sum())
        print(name,'all faces',n,'/',int(mask.sum()),'front',m,'/',int((mask&front).sum()))
        if 2*n<=mask.sum():
            raise ValueError('Local surfaces obscured on '+name)
    print('Visible East materials',dict(Counter(material[painted])))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=sw.OUT/'Campaign'/'Scene')
    check(parser.parse_args().scene)
