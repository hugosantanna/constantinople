"""Read the actual Galata bank at one metre intervals from the saddle.
All measurements in game distance, with chart elevations relative to sea.
Reports openings through selected existing terrain and near-bank meshes.
Requires a complete city bake and the sight.py dependencies in Checks/libraries.
The proposed road is sampled on its centre line at a fixed eye height.
The accompanying QuarterArt.json contains diagnostic viewpoints only.
"""
import argparse
import csv
import json
from math import sin,cos,radians
from pathlib import Path

import numpy as np
from galata_site import bank,rot,SEA,BANK,FORT
from sight import read_mesh,rtcore_scene,TriangleMesh
import stonework as sw


ROAD=Path(__file__).resolve().parents[1]/'Woodland'/'RidgeRoad.csv'
EYE=2.30
VISITOR_EYE=1.699
SAMPLES=(180,185,192,193,346,385,386,389,447,527,602,676)


def route(source):
    s,u,v,h,*_=np.loadtxt(source,delimiter=',',skiprows=1).T
    if not (s[0]==0 and np.all(np.diff(s)>0) and np.isfinite([s,u,v,h]).all()):
        raise ValueError('Expected a finite route increasing from station zero')
    meters=np.arange(0,int(s[-1])+1)
    u,v,h=[np.interp(meters,s,a) for a in (u,v,h)]
    eyes=np.array([bank(x,y,z+EYE) for x,y,z in zip(u,v,h)])
    delta=np.gradient(eyes[:,:2],axis=0)
    yaw=np.degrees(np.arctan2(delta[:,1],delta[:,0]))
    return meters,eyes,yaw


def assemble():
    scene=rtcore_scene.EmbreeScene()
    data=json.loads((sw.ROOT/'Art/Scene/world.json').read_bytes())
    mesh={}
    use=[]
    index=[]
    for row in data['actors']:
        k,x,y,z,yaw,sx,sy,sz=row[:8]
        if not k.startswith(('DistantTree','Sykai','Kastellion','Prospect')):continue
        if data['meshes'][k]['proxy']:continue
        if k!='Sykai':
            u,v=rot(x-FORT[0],y-FORT[1],-BANK)
            if u< -610 or u>425 or v< -730 or v>115:continue
        if k not in mesh:
            vert,tris=read_mesh(k,sw.ROOT/'Art/Scene')
            mesh[k]=(vert['pos'].copy(),tris[:,:3].copy())
        xyz,faces=mesh[k]
        a=radians(yaw)
        mat=np.array([[sx*cos(a),sx*sin(a),0],[-sy*sin(a),sy*cos(a),0],[0,0,sz]],np.float32)
        pos=xyz@mat+np.array([x,y,z],np.float32)
        # The existing Sykai mesh spans both shores. Limit its faces
        # to the near side of these probes. Terrain holes elsewhere do
        # not count as evidence for a view through a distant building.
        if k=='Sykai':
            faces=faces[(pos[faces,1].min(axis=1)< -955)&(pos[faces,0].min(axis=1)< -725)]
        use.append(TriangleMesh(scene,pos,faces))
        index.append(row)
    if not index:
        raise ValueError('Missing Galata geometry. Check the full city bake.')
    return scene,use,index


def hits(scene,eyes,aim):
    vec=aim-eyes[:,None]
    limit=np.linalg.norm(vec,axis=2)
    p=np.ascontiguousarray(np.broadcast_to(eyes[:,None],vec.shape).reshape(-1,3),'f')
    dirs=np.ascontiguousarray((vec/limit[:,:,None]).reshape(-1,3),'f')
    res=scene.run(p,dirs,output=True)
    h=res['geomID'].reshape(limit.shape)
    d=res['tfar'].reshape(limit.shape)
    return np.where((d<=limit)&(h>=0),h,-1)


def cameras(eyes,yaw):
    stops=[]
    def add(name,s,angle,field=72.,pitch=-4.,late=False):
        x,y,z=eyes[s]
        pose=[round(float(n),5) for n in (x,y,z-VISITOR_EYE,pitch,angle)]
        stops.append([name,*pose,3.2,True,late,field,late])
    for s in SAMPLES:
        add(f'Road{s}',s,yaw[s])
    # The tighter frames compare distant detail and lighting from one
    # position at both scales. The ride keeps its normal field of view.
    add('ChurchDay',389,48.5,37.,-1.3)
    add('ChurchNight',389,48.5,37.,-1.3,True)
    add('RoadNight',389,yaw[389],late=True)
    return dict(stops=stops)


def run(path,out,views):
    station,eyes,yaw=route(path)
    views.write_text(json.dumps(cameras(eyes,yaw),indent=1)+'\n',encoding='utf8')
    scene,keep,labels=assemble()
    print(len(labels),'near-side surfaces',len(eyes),'saddle samples')
    # Sample the dome from below the cross to its spring, left to right.
    frame=np.array([[-.70,.714,0]])
    cap=np.vstack([np.array([0.,0.,z+SEA])+frame*np.linspace(-w,w,11)[:,None]
                    for z,w in ((90,4),(88,8),(85,12),(81,15))])
    profile=hits(scene,eyes,cap[None])
    lamp=hits(scene,eyes,np.array([[[-699.2591,-673.5217,8.94+SEA]]]))
    look=np.degrees(np.arctan2(-eyes[:,1],-eyes[:,0]))
    # Rays in a 66-degree window locked to the church. A count here tests
    # space between foreground silhouettes, never inferred distant scenery.
    aa=np.radians(look[:,None]+np.linspace(-33.,33.,133)[None,:])
    unit=np.stack([np.cos(aa),np.sin(aa),np.zeros_like(aa)],axis=2)
    tips=eyes[:,None]+unit*880
    tips[:,:,2]=(eyes[:,2:3]*.92+SEA*.08)
    sky=hits(scene,eyes,tips)
    tips[:,:,2]=SEA+2
    water=hits(scene,eyes,tips)
    def label(h):
        if h==-1:return ''
        k,x,y=labels[h][:3]
        return f'{k} {x:.3f} {y:.3f}'
    with out.open('w',encoding='utf8',newline='') as f:
        write=csv.writer(f)
        write.writerow('s x y h yaw bearing offset dome gap water lamp capBlocker'.split())
        for i,x in enumerate(eyes):
            ids=profile[i][profile[i]>=0]
            lead=np.bincount(ids).argmax() if len(ids) else -1
            write.writerow([station[i],*[round(float(q),5)for q in
                [*x[:2],x[2]-SEA,yaw[i],look[i],(look[i]-yaw[i]+180)%360-180,
                 (profile[i]<0).mean(),(sky[i]<0).mean(),(water[i]<0).mean()]],
                 int(lamp[i,0]<0),label(lead)])


def verify(folder):
    """Check the existing road and the first opening at full city scale."""
    with (folder/'RiderSight.csv').open(encoding='utf8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    assert [int(row['s']) for row in rows]==list(range(700))
    for row in rows:
        assert all(0<=float(row[k])<=1 for k in ('dome','gap','water','lamp'))
        assert all(np.isfinite(float(row[k])) for k in ('x','y','h','yaw','bearing','offset'))
    assert float(rows[180]['dome'])<.05 and 0<float(rows[185]['dome'])<1.
    assert float(rows[192]['dome'])>.95
    for s in (193,346,385,386,389,602):
        r=rows[s]
        assert float(r['dome'])>.95 and int(r['lamp'])==1,s
        assert float(r['water'])>.50 and abs(float(r['offset']))<19.,s
    assert abs(float(rows[386]['offset']))<2.
    assert abs(float(rows[447]['offset']))>36.
    assert float(rows[527]['dome'])<.05
    data=json.loads((folder/'QuarterArt.json').read_bytes())['stops']
    assert len({c[0] for c in data})==len(data)==len(SAMPLES)+3
    for i,cam in enumerate(data):
        s=SAMPLES[i] if i<len(SAMPLES) else 389
        name,x,y,z,pitch,a,hold,teleport,evening,fov,late=cam
        r=rows[s]
        ref=[float(r[k]) for k in ('x','y','h')]
        assert np.allclose([x,y,z+VISITOR_EYE-SEA],ref,atol=.00002,rtol=0.),name
        assert name.isalnum() and hold>0 and teleport and late==evening
        assert late==name.endswith('Night')
        if name.startswith('Road'):
            assert pitch==-4. and fov==72. and abs(a-float(r['yaw']))<.00002
        else:
            assert (pitch,a,fov)==(-1.3,48.5,37.)
    print('Checked the first opening, two returns to the view and',len(data),'camera stops.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('output',type=Path,help='A new directory for derived diagnostics')
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=False)
    run(ROAD,a.output/'RiderSight.csv',a.output/'QuarterArt.json')
    verify(a.output)
