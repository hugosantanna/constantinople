"""Validate the baked neighbourhood rosters, waypoints and entry widths, read only.

Run python Tools/laneaudit.py after the complete bake. The grid represents
reachable centres at street level. This checks waypoints and the segments
between them including the closing leg, not frame-by-frame steering or poses.
"""
from collections import Counter
from pathlib import Path
import json
import struct

import cv2
import numpy as np
from scipy.spatial import cKDTree

ROOT=Path(__file__).resolve().parents[1]
SCENE=ROOT/'Art'/'Scene'
CHECKS=ROOT/'Checks'
DUTIES=('vegetables','poultry','weaving','pottery','provisions','errands','housework','shipping','cloth_trade')

def decode(data):
    """Decode the actual packed file consumed by APassers and retain path indices."""
    from io import BytesIO
    f=BytesIO(data)
    def read(fmt):
        return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))
    tok,n=read('ii')
    assert tok in (115079,115080,115081) and 0<n<=4096
    crowd=[]
    for j in range(n):
        model,talk,day,count,yaw,pace,rest,stride,scale,pause,bound=read('4i7f')
        assert 0<count<=8096 and pace>0 and scale>0
        a=np.frombuffer(f.read(count*20),dtype='<f4').reshape(count,5).astype(float)
        a[:,[0,1,2,4]]*=.01
        assert np.all(np.isfinite(a)) and np.all(a[:,3:]>=0)
        crowd.append(dict(model=model,exp=talk,day=day,N=count,heading=yaw,pace=pace,scale=scale,pause=pause,bound=bound*.01,route=a))
    k,=read('i')
    for j in range(k):
        idx,seed,duty,nmarks,nbytes=read('5i')
        assert 0<=idx<n and 'marks' not in crowd[idx] and 0<=duty<len(DUTIES)
        name=f.read(nbytes).decode('utf8')
        marks={}
        for i in range(nmarks):
            ix,task,heading=read('2if')
            assert ix not in marks and 1<=task<=6 and np.isfinite(heading)
            marks[ix]=(task,heading)
        crowd[idx].update(seed=seed,duty=duty,name=name,marks=marks)
    if tok>=115080:
        grids=read('i')[0] if tok==115081 else 1
        assert 1<=grids<=64
        residents={i for i,q in enumerate(crowd) if 'marks' in q}
        for k in range(grids):
            datum=read('f')[0]*.01 if tok==115081 else 0.
            nx,ny,x,y,u=read('2i3f')
            assert nx>0 and ny>0 and nx*ny<4_000_000 and 4.<u<20. and np.isfinite([datum,x,y]).all()
            grid=np.frombuffer(f.read(nx*ny),'u1').reshape(ny,nx)
            matched=set()
            for index in residents:
                route=crowd[index]['route']
                i,j=np.rint((route[:,:2]*100.-[x,y])/u).astype(int).T
                if not np.all((i>=32)&(j>=32)&(i<nx-32)&(j<ny-32)):continue
                if not np.all(grid[j,i]):continue
                if np.max(abs((grid[j,i].astype(float)-152)*.005+datum-route[:,2]))<.21:
                    matched.add(index)
            assert matched,('No routes on survey',k)
            residents-=matched
            print('Local ground',nx,ny,round(u,2),'cm at',round(datum,3),'m for',len(matched),'residents')
        assert not residents,('Uncovered routes',sorted(residents))
    assert not f.read(1)
    return crowd

def dense(a,spacing=.025):
    b=np.roll(a,-1,axis=0)
    n=np.maximum(1,np.ceil(np.linalg.norm(b[:,:2]-a[:,:2],axis=1)/spacing).astype(int))
    k=np.repeat(np.arange(len(n)),n)
    t=(np.arange(len(k))-np.repeat(np.cumsum(n)-n,n))/n[k]
    return a[k]+(b-a)[k]*t[:,None]

def entry(row,actor):
    """Localise the packed route and check front wall crossings and static posts."""
    x,y,z,angle=row['origin']
    theta=np.deg2rad(angle)
    c,s=np.cos(theta),np.sin(theta)
    a=(actor['route'][:,:2]-[x,y])@np.array([[c,-s],[s,c]])
    h=row['household']
    d=h['at']['door'][0]
    prev=np.roll(a,1,axis=0)
    edge=a-prev
    crossed=prev[:,1]*a[:,1]<0.
    pos=prev[crossed,0]-prev[crossed,1]*edge[crossed,0]/edge[crossed,1]
    offset=np.abs(pos[np.abs(pos)<row['width']*.5] - d)
    panels=[p for face,level,sub in row['openings'] if (face,level)==(0,0) for p in sub if p[-1] and abs(p[0]+p[2]*.5-d)<.01]
    assert len(panels)==1 and len(offset)>=2 and len(offset)%2==0,row['name']
    spare=panels[0][2]*.5-offset.max()
    assert spare>.31,(row['name'],'off-axis crossing',spare)
    aisle=[h['at']['middle'][1],h['at']['door'][1]]
    homes=[]
    for ix,(kind,_) in actor['marks'].items():
        if kind not in (1,2):continue
        cx,cy=a[ix]
        assert abs(cx)<row['width']*.5 and -row['depth']<cy<0.,(row['name'],ix)
        gap=np.hypot(cx-d,cy-np.clip(cy,*aisle))
        assert gap>.59,(row['name'],'obstructed aisle',ix,gap)
        if kind==1:homes.append(a[ix])
    assert len(homes)>=1 and np.ptp(homes,axis=0).max()<1.e-4
    return len(offset),spare

def run():
    w=json.loads((SCENE/'world.json').read_text('utf8'))
    plan=json.loads((CHECKS/'RoutinePlan.json').read_text('utf8'))
    homes={p['household']['key']:p for p in w['parcels'] if p.get('household')}
    members={r['id']:r for p in homes.values() for r in p['household']['members']}
    crowd=decode((SCENE/'Visits.regiapath').read_bytes())
    residents=[(i,r) for i,r in enumerate(crowd) if 'marks' in r]
    assert len(crowd)==w['population'] and len(members)==len(residents)==len(plan)>0
    assert set(members)=={q['id'] for q in plan} and set(homes)=={q['house'] for q in plan}
    fields=('plan','trade','front','means','roof','fittings','rhythm')
    print(len(homes),'houses,',len(members),'residents in',len(crowd),'placements')
    print('Distinct choices',', '.join(f"{field} {len({p['household'][field] for p in homes.values()})}" for field in fields))
    assert len({tuple(p['household'][k] for k in fields) for p in homes.values()})==len(homes)
    with np.load(CHECKS/'MapAll.npz') as f:
        step=float(f['unit'])
        zero=np.array([f['x'],f['y']])
        z=f['z']
        field=cv2.distanceTransform(f['reach'].astype('u1'),cv2.DIST_L2,5)*step
    fixed={i:q['route'][0,:2] for i,q in enumerate(crowd) if q['N']==1 and q['exp']!=2}
    posts=cKDTree(list(fixed.values()))
    start=np.array([q['route'][0,:2] for _,q in residents])
    assert cKDTree(start).query(start,k=2)[0][:,1].min()>1.22
    rigs=set()
    crossings=0
    total=ledge=0.
    clear=distance=width=np.inf
    conflicts=[]
    for (index,q),r in zip(residents,plan):
        who=members[r['id']]
        label=(index,r['id'],r['name'])
        assert q['seed']==r['seed']==who['seed'] and q['name']==r['name']==who['name'],label
        assert q['model'] not in rigs and q['day']==0 and q['N']==r['count'],label
        assert len(w['people'][q['model']]['lods'])==4,label
        rigs.add(q['model'])
        assert DUTIES[q['duty']]==who['role']==r['role'] and who['rhythm']==r['rhythm'],label
        assert r['peer'] in homes and r['peer']!=r['house'],label
        a=q['route']
        assert set(q['marks'])==set(np.flatnonzero(a[:,3]>0))==set(map(int,r['schedule'])),label
        tasks=Counter(t for t,_ in q['marks'].values())
        assert tasks[2] and tasks[4] and tasks[1]*2==sum(tasks.values()),label
        for k,v in r['schedule'].items():
            assert np.allclose(q['marks'][int(k)],v),label
        # The nearest home in either direction bounds the return from every
        # intermediate sample at dusk, including the last to first interval.
        delta=np.linalg.norm(np.roll(a,-1,axis=0)[:,:2]-a[:,:2],axis=1)
        assert np.all((delta>1.e-4)&(delta<.827)),label
        total+=delta.sum()
        n,spare=entry(homes[r['house']],q)
        crossings+=n
        width=min(width,spare)
        path=dense(a)
        i,j=np.rint((path[:,:2]-zero)/step).astype(int).T
        assert np.all((i>=0)&(j>=0)&(i<field.shape[1])&(j<field.shape[0])),label
        clear=min(clear,float(field[j,i].min()))
        ledge=max(ledge,float(np.abs(np.diff(z[j,i],append=z[j[0],i[0]])).max()))
        d,owner=posts.query(path[:,:2])
        distance=min(distance,d.min())
        if d.min()<.54:conflicts.append((label,list(fixed)[owner[d.argmin()]],round(float(d.min()),3)))
    print(f'{crossings} threshold crossings, {total:.1f} m of closed routes. Smallest door half-width after offset {width:.3f} m.')
    print(f'Smallest extra free grid margin {clear:.3f} m, largest step {ledge:.3f} m, nearest fixed actor {distance:.3f} m.')
    assert clear>=.115 and ledge<.205,(clear,ledge)
    assert not conflicts,('Fixed pedestrian blocking a route',conflicts)
if __name__=='__main__':run()
