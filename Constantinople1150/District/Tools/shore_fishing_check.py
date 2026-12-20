"""Offline checks for the First Hill fishing overlay. Never imports Unreal."""
import ast
from pathlib import Path

TOOLS=Path(__file__).resolve().parent


def importer_paths():
    """Run the actual editor lookup expressions for both maps, without UE."""
    path=TOOLS/'install.py'
    tree=ast.parse(path.read_bytes(),filename=str(path))
    calls={n.func.attr:n for n in ast.walk(tree)
           if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
           and n.func.attr in ('import_resident','cast_residents')}
    def resolve(method,index,**bindings):
        expr=ast.Expression(calls[method].args[index])
        return Path(eval(compile(expr,str(path),'eval'),{'__builtins__':{'str':str}},bindings))
    base=Path('Art/Scene')
    overlay=Path('Checks/Campaign/Scene')
    for layout in (base,overlay):
        for prefix in ('','FH_'):
            root=layout if prefix else base
            names=dict(data=base,layout=layout,key=prefix+'Fisher',motions=prefix+'Crew.regiaanim')
            assert resolve('import_resident',1,**names)==root/(prefix+'Fisher.person')
            assert resolve('cast_residents',1,**names)==root/names['motions']
            assert resolve('cast_residents',2,**names)==layout/'Visits.regiapath'


def grip(name,s,pose):
    # Centres and outer radii in metres at the physical contact point.
    g=1 if s=='_l' else -1
    if name.endswith('Carrier'):
        return pose('Creel',[g*.233,0.,.254]),.014
    if name.endswith('Sorter'):
        return pose('Bonito',[g*.09,0.,0.]),.025
    if name.endswith('Driver'):
        return pose('LeadGrip',[0.,0.,0.]),.011
    if name.endswith('Mender') and g<0:
        return pose('Shuttle',[-.06,0.,0.]),.014
    return pose('LeftLine' if g>0 else 'RightLine',[g*.279,.504,1.243]),.012


def contact(record,clips):
    """Test the exported animation data against the exported hand and foot skin."""
    import numpy as np
    import squarecheck as sq
    name=record['key']
    bones,parents,ref,v=sq.model_data(record)
    assert np.max(np.abs(ref[bones.index('fold_7')+1:]))<.00001,name
    xyz=v['corner']['xyz']
    worst=lift=0.
    belt=np.inf
    for n in (0,2) if name.endswith(('Carrier','Driver')) else (0,):
        r,p=sq.pose(clips[n],parents)
        def pose(joint,offset):
            i=bones.index(joint)
            return p[:,i]+r[:,i]@np.array(offset)
        if name.endswith('Carrier'):
            i,j=(bones.index(k) for k in ('BasketLoad','Creel'))
            assert np.array_equal(r[:,i],r[:,j]) and np.array_equal(p[:,i],p[:,j])
            assert (v['bones'][:,0]==i).sum()>800
        if name.endswith('Carrier'):
            i=bones.index('Creel')
            body=[j for j,b in enumerate(bones) if b.startswith(('pelvis','thigh','spine','fold'))]
            shirt=v[(xyz[:,1]>.035)&(xyz[:,2]>.56)&(xyz[:,2]<1.45)&np.isin(v['bones'][:,0],body)]
            for step in range(0,len(p),16):
                span=slice(step,step+16)
                skin=sq.skin(shirt,ref,r[span],p[span])
                # Express the garment in the moving basket's coordinates.
                q=np.einsum('nji,nkj->nki',r[span,i],skin-p[span,i,None,:])
                height=q[:,:,2]
                radius=np.interp(height,[0,.024,.152,.198,.211],[.15,.164,.205,.219,.219])
                gap=np.linalg.norm(q[:,:,:2],axis=-1)-radius
                belt=min(belt,float(gap[(height>=0.)&(height<=.211)].min()))
            assert belt>0,(name,belt)
        if name.endswith('Driver'):
            tail=np.array([.293,.045,1.021])
            assert np.max(np.abs(pose('LeadGrip',[0.,-.06,0.])-tail))<.00001
            lead=v[v['bones'][:,0]==bones.index('LeadGrip')]
            tip=lead[lead['corner']['xyz'][:,1]<-.05999]
            assert len(tip)>=7
            points=sq.skin(tip,ref,r,p)
            assert np.max(np.abs(points.mean(axis=1)-tail))<.00001
        feet=[]
        for s in ('_l','_r'):
            joints=[bones.index(k+s) for k in ('foot','ball')]
            soles=v[(xyz[:,2]<.012)&np.isin(v['bones'][:,0],joints)]
            feet.append(sq.skin(soles,ref,r,p)[:,:,2].min(axis=1))
            if s=='_r' and name.endswith('Driver'):continue
            hand=bones.index('hand'+s)
            skin=sq.skin(v[np.isin(v['bones'][:,0],range(hand,hand+16))],ref,r,p)
            target,radius=grip(name,s,pose)
            d=np.linalg.norm(skin-target[:,None,:],axis=2).min(axis=1)
            worst=max(worst,float(d.max()-radius))
        lift=max(lift,float(np.abs(np.min(feet,axis=0)).max()))
    assert worst<.004 and lift<.003,(name,worst,lift)
    report=dict(soleMm=round(1000*lift,2),gapMm=round(1000*worst,2))
    if np.isfinite(belt):report['beltMm']=round(1000*belt,2)
    return report


def clearance(trace,positions,margin):
    import numpy as np
    down,_=trace.cast(positions+[0,0,.68],[0,0,-1])
    error=np.abs(.68-down)
    assert error.max()<.015,(positions[error.argmax()],float(error.max()))
    angles=np.arange(36)*np.pi/18.
    rays=np.c_[np.sin(angles),np.cos(angles),angles*0.]
    clearance=[]
    for h in (.64,1.47):
        d,k=trace.cast((positions+[0,0,h])[:,None,:],rays[None,:,:])
        i,j=np.unravel_index(d.argmin(),d.shape)
        assert d.min()>margin,(trace.names[k[i,j]],positions[i],h,float(d.min()))
        clearance.append(round(float(d.min()),4))
    return dict(samples=len(positions),groundErrorMm=round(1000*float(error.max()),2),
                minimumClearanceM=min(clearance))


def collision(scene,folder,workers):
    import numpy as np
    from laneaudit import dense
    from sight import Probe
    from shore_fishing_hut import WALK,TURN
    from district_land import ground_z
    from campaign_life import sample
    water=Probe(False,bounds=[[428,-451,-35],[470,-400,-29]],manifest=scene,folder=folder)
    crew=np.vstack([dense(r['route'][:,:3],.06) for r in workers])
    report={'crew':clearance(water,crew,.52)}
    shore=Probe(False,bounds=[[443,231,-35],[474,267,-28]],manifest=scene,folder=folder)
    for key,line,margin in [('walk',WALK,.52),('turn',[TURN,(449.6,249.5),(449.6,245.)],1.5)]:
        xy=sample(line,.06)
        report[key]=clearance(shore,np.c_[xy,ground_z(*xy.T)],margin)
    return report


def campaign(folder):
    """Read-only verification of the assembled binary files in the overlay."""
    import json
    from hashlib import sha256
    from unittest.mock import patch
    import laneaudit
    import squarecheck as sq
    from shore_fishing import MODELS
    from shore_fishing_hut import CENTRE,DOOR
    from math import dist
    scene=json.loads((folder/'world.json').read_bytes())
    data=scene['fishing']
    people=scene['people']
    ids=data['models']
    assert all(k in ids for k in MODELS[:4])
    assert all(people[index]['key']==k for k,index in ids.items())
    raw=(folder/'Visits.regiapath').read_bytes()
    assert sha256(raw).hexdigest()==data['visitsSha256']
    assert sha256((folder/scene['motions']).read_bytes()).hexdigest()==data['motionSha256']
    scenic=scene['scenicPopulation']
    assert sha256((folder/scenic['file']).read_bytes()).hexdigest()==scenic['sha256']
    crowd=laneaudit.decode(raw)
    assert len(crowd)==scene['population']
    assert all(0<=v['model']<len(people) for v in crowd)
    homes=sorted(v['model'] for v in crowd if 'marks' in v)
    assert homes==list(range(data['firstHousehold'],len(people)))
    workers=[v for v in crowd if people[v['model']]['key'] in MODELS[:4]]
    assert len(workers)==4 and all(v['day']&1 for v in workers)
    assert sorted(v['N'] for v in workers)==[1,1,1,14]
    assert set(ids.values())<=set(v['model'] for v in crowd)
    assert dist(data['household']['door'],DOOR)<.001
    assert sum(row[0].startswith('FH_House') and dist(row[1:3],CENTRE)<.001 for row in scene['actors'])==1
    # Use the existing independent four-level mesh reader and complete
    # 115078 decoder. Limit detailed pose checks to just these models.
    with patch.multiple(sq,SCENE=folder,SEATED=(),PLAYERS=tuple(ids)):
        clips=sq.motion(scene)
        checks={k:contact(people[i],clips[k]) for k,i in ids.items()}
    print(json.dumps(dict(models=checks,homes=len(homes),clearance=collision(scene,folder,workers)),indent=2))


if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--campaign',action='store_true',help='Check packed models, poses and the ground after a bake')
    args.add_argument('--folder',type=Path,default=TOOLS.parent/'Checks'/'Campaign'/'Scene')
    options=args.parse_args()
    importer_paths()
    print('Both maps resolve resident meshes, motions and routes correctly.')
    if options.campaign:
        campaign(options.folder)
