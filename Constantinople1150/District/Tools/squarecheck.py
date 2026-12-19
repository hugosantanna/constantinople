"""Read-only checks for the people, benches and tag circuit in the baked district.

Run python -B Tools/squarecheck.py after assembly. Optionally pass
--review after running CatchAndRun in the engine with -CheckCrowd.
"""
import argparse
from hashlib import sha256
import json
import struct

import cv2
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

from laneaudit import CHECKS,ROOT,SCENE,decode,dense

SEATED=('CourtyardElder','CourtyardGuest','LintelReader','LintelDyeworker')
PLAYERS=('GameRed','GameBlue','GameYellow')
VERTEX=np.dtype([('xyz','<3f'),('attributes','32u1')])
PERSON=np.dtype([('corner',VERTEX),('bones','8u1'),('weights','8u1')])

def motion(world):
    """Read the runtime tracks, including the different slot counts."""
    clips={}
    with (SCENE/world['motions']).open('rb') as f:
        token,count,first=struct.unpack('<3i',f.read(12))
        assert token==115078 and len(world['people'])==count and 0<first<=count
        for index,model in enumerate(world['people']):
            name=model['key']
            nb,stride=struct.unpack('<if',f.read(8))
            assert nb==model['bones'] and stride>0.
            seq=[]
            for i in range(5 if index>=first else 6 if name=='Wayfarer' else 3):
                n,seconds=struct.unpack('<if',f.read(8))
                assert 2<=n<=1024 and seconds>0.
                if name in SEATED+PLAYERS:
                    a=np.fromfile(f,'<f4',n*nb*7).reshape(n,nb,7)
                    assert np.isfinite(a).all() and np.abs(np.linalg.norm(a[:,:,:4],axis=-1)-1).max()<1.e-4
                    seq.append(a)
                else:f.seek(n*nb*28,1)
            if seq:
                assert len(seq)==3
                clips[name]=seq
        assert not f.read(1)
    assert set(clips)==set(SEATED+PLAYERS)
    return clips

def model_data(record):
    """Check all four LODs. Use the closest one for the skinning tests."""
    name=record['key']
    with (SCENE/(name+'.person')).open('rb') as f:
        token,nb,nm,levels=struct.unpack('<4i',f.read(16))
        assert token==115071 and nb==record['bones'] and levels==4 and nm==len(record['materials'])
        names=[]
        parents=[]
        ref=np.zeros((nb,3))
        for k in range(nb):
            key,parent,*p=struct.unpack('<32si3f',f.read(48))
            assert parent<k and (parent>=0 if k else parent==-1)
            names.append(key.rstrip(b'\0').decode('ascii'))
            parents.append(parent)
            ref[k]=np.array(p)*.01+(ref[parent] if k else 0.)
        for i in range(levels):
            nv,nf=struct.unpack('<2i',f.read(8))
            assert [nv,nf]==record['lods'][i] and 0<nf<(record['lods'][i-1][1] if i else 200000)
            v=np.fromfile(f,PERSON,nv)
            a=np.fromfile(f,'<i4',nf*4).reshape(nf,4)
            assert v['bones'].max()<nb and np.all(v['weights'].sum(1)==255)
            assert np.isfinite(v['corner']['xyz']).all()
            assert a.min()>=0 and a[:,:3].max()<nv and a[:,3].max()<nm
            if i==0:verts=v
        assert not f.read(1)
        f.seek(0)
        assert sha256(f.read()+json.dumps(record['materials']).encode()).hexdigest()==record['hash']
    return names,parents,ref,verts

def pose(clip,parents):
    """Compose local joints exactly once per key, in metres."""
    steps,bones=clip.shape[:2]
    r=Rotation.from_quat(clip[:,:,:4].reshape(-1,4)).as_matrix().reshape(steps,bones,3,3)
    p=clip[:,:,4:].astype(float)*.01
    for i,base in enumerate(parents):
        if base<0:continue
        p[:,i]=p[:,base]+np.einsum('tij,tj->ti',r[:,base],p[:,i])
        r[:,i]=r[:,base]@r[:,i]
    return r,p

def skin(v,ref,r,p):
    """Linear blend skin a subset of the vertices by their packed weights."""
    xyz=v['corner']['xyz']
    out=np.zeros((len(p),len(v),3))
    for bones,weights in zip(v['bones'].T,v['weights'].T):
        keep=weights>0
        if not keep.any():continue
        b=bones[keep]
        q=np.einsum('tnij,nj->tni',r[:,b],xyz[keep]-ref[b])
        out[:,keep]+=(q+p[:,b])*(weights[keep]/255.)[None,:,None]
    return out

def animation(record,clips):
    name=record['key']
    names,parents,ref,v=model_data(record)
    sitting=name in SEATED
    r,p=pose(clips[0 if sitting else 2],parents)
    xyz=v['corner']['xyz']
    feet=[]
    for side in ('_l','_r'):
        foot=names.index('foot'+side)
        soles=v[(xyz[:,2]<.012)&np.isin(v['bones'][:,0],[foot,names.index('ball'+side)])]
        feet.append(skin(soles,ref,r,p)[:,:,2].min(axis=1))
    feet=np.array(feet)
    head=p[:,names.index('head')]
    if sitting:
        # The seated pose needs two planted shoes for the entire loop.
        assert np.abs(feet).max()<.002 and np.ptp(feet,axis=1).max()<.001,name
        assert head[:,2].max()<1.27 and np.ptp(head[:,2])>.002,name
        assert np.ptp(p[:,names.index('pelvis')],axis=0).max()<.001,name
        hands=p[:,[names.index('hand_l'),names.index('hand_r')]]
        assert np.ptp(hands[:,:,2],axis=0).max()>.05,name
        if name!='CourtyardGuest':assert np.ptp(hands,axis=0).max(1).min()<.001,name
        q=skin(v[v['bones'][:,0]==names.index('pelvis')],ref,r[:1],p[:1])[0]
        fabric=q[(abs(q[:,0])<.165)&(q[:,1]>-.147)&(q[:,1]<.185)]
        contact=fabric[:,2].min()-.431
        assert -.001<contact<.005,name
        print(f'{name} shoe {feet.max()*1000:.2f} mm, cloth above seat {contact*1000:.2f} mm')
    else:
        # The tag gait uses the Talk lower bones independently of the
        # reaching arm. Pose() relies on these contiguous groups.
        head_id=names.index('head')
        legs=[b+s for s in ('_l','_r') for b in ('thigh','calf','foot','ball')]
        assert names[1]=='pelvis' and names[head_id+1:head_id+9]==legs
        assert names[-8:]==['fold_'+str(i) for i in range(8)]
        assert len(clips[1])>=36
        height=xyz[:,2].max()
        assert 1.14<height<1.4,name
        assert np.all((feet.min(1)>-.006)&(feet.min(1)<.006)&(feet.max(1)>.065)),name
        assert np.max(abs(feet[0]-np.roll(feet[1],len(feet[1])//2)))<.016,name
        # The native player blends the reaching arm over a moving pelvis.
        # Check the authored fingertip excursion in the gesture alone.
        _,reach=pose(clips[1],parents)
        for side in ('_l','_r'):
            k=names.index('foot'+side)
            fraction=np.ptp(reach[:,k,1])/np.ptp(p[:,k,1])
            assert .47<fraction<.61,(name,'short stride',fraction)
        hand=reach[:,[names.index('middle_03_l'),names.index('middle_03_r')],1]
        assert hand.max()>.435 and hand.max()-hand[0].max()>.18,name
        print(f'{name} height {height:.3f} m, shoe travel {np.ptp(feet):.3f} m, reach {hand.max():.3f} m')

def benches(world,seats):
    # The two meshes are exported in the global frame. Inspect their upper
    # triangles directly under both hips of each seated actor.
    for key in ('LaneBench','LaneBenchCollision'):
        proxy=key.endswith('Collision')
        assert world['meshes'][key]['proxy']==proxy and world['meshes'][key]['collision']==proxy
        assert [a[1:8] for a in world['actors'] if a[0]==key]==[[0,0,0,0,1,1,1]]
        with (SCENE/(key+'.regia')).open('rb') as f:
            magic,nv,nf,nm=struct.unpack('<4i',f.read(16))
            assert magic==115023
            v=np.fromfile(f,VERTEX,nv)['xyz'].astype(float)
            faces=np.fromfile(f,'<i4',nf*4).reshape(nf,4)[:,:3]
        for q in seats:
            center=q['route'][0,:3]
            yaw=np.deg2rad(q['heading'])
            u=np.array([np.cos(yaw),np.sin(yaw)])
            top=(v[faces]-center)
            top=top[np.all(abs(top[:,:,2]-.431)<.002,axis=1),:,:2]
            edge=np.roll(top,-1,axis=1)-top
            for side in (-1.,1.):
                delta=top+.05*u+.105*side*np.array([-u[1],u[0]])
                cross=edge[:,:,0]*delta[:,:,1]-edge[:,:,1]*delta[:,:,0]
                inside=(cross.min(1)>=-1.e-7)|(cross.max(1)<=1.e-7)
                assert np.any(inside&(abs(cross.sum(1))>1.e-6)),(key,center)

def placements(world,crowd):
    idx=next(i for i,q in enumerate(crowd) if world['people'][q['model']]['key']==SEATED[0])
    seats=crowd[idx:idx+4]
    kids=crowd[idx+4:idx+7]
    pairs=crowd[idx+7:idx+15]
    assert len(pairs)==8
    assert tuple(world['people'][q['model']]['key'] for q in seats+kids)==SEATED+PLAYERS
    assert all((q['day']&3)==3 and q['N']==1 and q['exp']==0 for q in seats)
    assert all((q['day']&3)==1 and q['N']==1 for q in pairs)
    assert all((q['day']&3)==1 and q['N']>2 and q['exp']==3+i for i,q in enumerate(kids))
    assert all(q['scale']==1. and 'marks' not in q for q in seats+kids+pairs)
    ids=[q['day']>>2 for q in seats+pairs]
    assert ids==list(range(1,13)) and all(q['day']>>2==0 for q in kids)
    benches(world,seats)
    for j in range(0,len(pairs),2):
        a,b=pairs[j:j+2]
        assert {a['exp'],b['exp']}=={0,1}
        offset=b['route'][0,:2]-a['route'][0,:2]
        distance=np.linalg.norm(offset)
        assert .88<distance<1.61
        for who,sign in ((a,1),(b,-1)):
            angle=np.deg2rad(who['heading'])
            assert sign*offset.dot([np.cos(angle),np.sin(angle)])>.78*distance
    ring=kids[0]['route']
    for k in kids[1:]:
        distance=np.linalg.norm(ring[:,:2]-k['route'][0,:2],axis=1)
        assert distance.argmin()!=0 and np.allclose(np.roll(ring,-distance.argmin(),axis=0),k['route'])
    assert np.min(np.linalg.norm(ring[0,:2]-ring[1:,:2],axis=1))>.12
    sample=dense(ring)
    fixed=[q['route'][0,:2] for q in crowd if q['N']==1]
    near=cKDTree(fixed).query(sample[:,:2])[0].min()
    with np.load(CHECKS/'MapAll.npz') as f:
        u=float(f['unit'])
        zero=np.array([f['x'],f['y']])
        field=cv2.distanceTransform(f['reach'].astype('u1'),cv2.DIST_L2,5)*u
    i,j=np.rint((sample[:,:2]-zero)/u).astype(int).T
    assert np.all((i>=0)&(j>=0)&(i<field.shape[1])&(j<field.shape[0]))
    free=field[j,i].min()
    assert near>1.2 and free>.79 and np.abs(np.diff(sample[:,2])).max()<.012
    # Decorative pots have no collision representation in the grid.
    pots=[]
    for key,x,y,z,angle,sx,sy,sz,*_ in world['actors']:
        if key.startswith('HerbPot') and abs(z-sample[0,2])<1.:
            extent=np.abs(world['meshes'][key]['bbox'])[:,:2].max()
            pots.append(np.linalg.norm(sample[:,:2]-[x,y],axis=1).min()-extent*max(sx,sy))
    nearest=min(pots,default=np.inf)
    assert nearest>1.,('Restricts 70 cm sidestep',nearest)
    print(f'4 seated, 8 standing and 3 playing. Circuit margins {near:.2f} m to fixed actor, {free:.2f} m to grid edge, {nearest:.2f} m to pot.')

def review():
    """A day, a stationary visitor on the track, dusk and daylight again."""
    import re
    result=(ROOT/'Saved'/'DistrictReview'/'CatchAndRun'/'result.txt').read_text('utf8')
    metrics=dict(line.split('=',1) for line in result.splitlines() if '=' in line)
    assert metrics['passed']=='1' and metrics['stops']=='5'
    assert int(metrics['contactFrames'])==0 and int(metrics['runnerFootfalls'])>0
    entries=[]
    stops=[]
    for line in (CHECKS/'CatchAndRun.log').read_text('utf8',errors='replace').splitlines():
        tag=re.search(r'REGIA tag (\d+) to (\d+) at ([\d.]+)s ([\d.]+) cm',line)
        if tag:
            a,b,t,d=tag.groups()
            assert int(a)==len(entries)%3 and int(b)==(len(entries)+1)%3
            assert 47.9<=float(d)<=60.1
            entries.append(float(t))
        stop=re.search(r'REGIA leg \d+ (\w+) at ',line)
        if stop:stops.append((stop.group(1),len(entries)))
    assert tuple(k for k,n in stops)==('Warmup','Visitor','Bench','Evening','Back')
    counts=np.diff([0]+[n for k,n in stops])
    assert counts[0]>=1 and counts[1]>=2 and counts[3]==0 and counts[4]>=1,counts
    assert len(entries)==int(metrics['handovers'])
    print(f'{len(entries)} tags, {counts[1]} with visitor on the track, {counts[3]} during evening.')

def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--review',action='store_true',help='also check the CatchAndRun result and log')
    args=parser.parse_args()
    world=json.loads((SCENE/'world.json').read_text('utf8'))
    crowd=decode((SCENE/'Visits.regiapath').read_bytes())
    placements(world,crowd)
    clips=motion(world)
    for record in world['people']:
        if record['key'] in clips:animation(record,clips[record['key']])
    if args.review:review()

if __name__=='__main__':run()
