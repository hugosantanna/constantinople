"""Geographic, scene and optical tests for the two Galata landmarks."""
import json
import sys
import math
import numpy as np
import sight
from stonework import ROOT,DATA,OUT,TESTS,local
from galata_site import FORT,HILL,BEARING,HILL_LEVEL,SEA,station,on_hill,cameras
from shore_plan import shore,BERTH,WHARF
from headland_plan import END,LEVEL

def locate():
    from pyproj import Transformer
    repro=Transformer.from_crs(4326,'+proj=aeqd +lat_0=41.008333 +lon_0=28.98 +ellps=WGS84 +units=m',always_xy=True)
    rows=json.loads((ROOT.parent/'City/Research/sites-wikidata.json').read_text('utf8'))['results']['bindings']
    def project(lon,lat):
        e,n=repro.transform(lon,lat)
        return local(e,-n)
    # Centroid, then approximate midpoint of the seaward wall. Keep
    # construction tolerances separate from the uncertainty in history.
    assert math.dist(project(28.9742134,41.0256342),HILL)<.09
    mosque=project(28.9766414,41.0223561)
    assert math.dist(mosque,station(0.,14.05,0.)[:2])<.09
    assert abs(BEARING+33.5+52.)<.1
    # Independent point-of-interest records should still land INSIDE
    # the appropriate footprint. They are not surveyed building centres.
    from stonework import rot
    for key,expected in [('Q91274',HILL),('Q12885210',FORT)]:
        row=next(r for r in rows if r['item']['value'].endswith('/'+key))
        pos=project(*map(float,row['coord']['value'][6:-1].split()))
        u,v=rot(*np.subtract(pos,expected),-BEARING)
        print(key,'relative to model centre (%.1f, %.1f) m'%(u,v))
        if key=='Q91274':assert math.hypot(u,v)<8.225
        else:assert abs(u)<20. and abs(v)<25.
    print('Geographic separation %.2f m'%math.dist(HILL,FORT))

def check_gate(world):
    from galata_barrier import (FEED,LOW,HIGH,FAR,NEAR,PAIRS,PITCH,WIDTH,
                                COUNT,BAY,across,START,HEAD,path,AXIS)
    from galata_ground import terrain
    rows=world['actors']
    def group(name):return [r for r in rows if r[0]==name]
    assert len(group('KastellionPair'))==PAIRS
    assert len(group('KastellionBay'))==len(group('KastellionRaft'))==COUNT
    assert group('KastellionDrum')[0][-1]=='ChainDrum'
    assert group('KastellionChain')[0][-1]=='ChainStage'
    for k in ('KastellionPair','KastellionBay','KastellionRaft','KastellionHead','Kentenarion'):
        assert not world['meshes'][k]['collision'],k
    # Trace the chain by distance through the roller and over the guide.
    # The two perpendicular eyes in every pair move together. Check the
    # gap between pairs at every frame in a full 30 Hz take.
    span,last=[],None
    clearance=math.inf
    h=terrain()
    for q in np.linspace(0.,1.,193):
        length,at=path(q)
        if last is not None:assert length<=last
        last=length
        s=np.array([at(i*PITCH*2) for i in range(PAIRS+1)])
        axis=np.diff(s,axis=0)
        unit_axis=axis/np.linalg.norm(axis,axis=1)[:,None]
        mid=(s[:-1]+s[1:])*.5
        eye=unit_axis*PITCH*.5
        gaps=np.linalg.norm((mid+eye)[:-1]-(mid-eye)[1:],axis=1)
        assert gaps.max()<.415 and gaps.min()>.33,(q,gaps.min(),gaps.max())
        u,v,z=mid.T
        clearance=min(clearance,np.min(z+SEA-h(*station(u+FEED,v,0.)[:2]))-.091)
        span.append((length,min(z)))
    assert clearance>.48,clearance
    assert span[0][1]<-6.1 and span[-1][1]>.79
    assert 2.936<span[0][0]-span[-1][0]<2.98
    print('193 chain poses. Lowest pair %.2f to %.2f m, minimum bed clearance %.2f m, take-up %.3f m'%
          (span[0][1],span[-1][1],clearance,span[0][0]-span[-1][0]))
    # Leave the whole raised reach between the explanatory note and
    # controls, including both attachments in the broadside view.
    _,eye,aim,fov=cameras()[4]
    forward=norm(np.subtract(aim,eye))
    right=norm(np.cross([0,0,1],forward))
    up=np.cross(forward,right)
    for t in np.linspace(0.,1.,31):
        v=np.subtract(across(WIDTH*t,0.,NEAR+(FAR-NEAR)*t-4*HIGH*t*(1-t)),eye)
        a=(v@forward)*math.tan(math.radians(fov*.5))
        assert a>0 and abs(v@right/a)<.88 and abs(v@up/a*16./9.)<.32

def check(world):
    locate()
    check_gate(world)
    rows=world['actors']
    def actor(name):
        found=[r for r in rows if r[0]==name]
        assert len(found)==1,(name,len(found))
        return found[0]
    for name,at in [('GalataTower',(*HILL,SEA+HILL_LEVEL)),('KastellionFoot',(*FORT,SEA)),('Kastellion',(*FORT,SEA))]:
        r=actor(name)
        assert math.dist(at,r[1:4])<.013 and abs(r[4]-BEARING)<.01
        assert r[5:8]==[1.,1.,1.] and not r[8]
    assert actor('GalataTower')[-1]=='LaterGalata'
    assert abs(world['meshes']['GalataTower']['bbox'][1][2]-66.9)<.1
    for k in ('GalataTower','Kastellion','KastellionFoot','KastellionChain','GoldenHorn','Sykai'):
        assert not world['meshes'][k]['collision'],k
    assert 'Marmara' in world['meshes']['GoldenHorn']['materials']
    assert world['meshes']['GoldenHorn']['bbox'][1][0]==287.
    image=sight.Probe(bounds=((-2100,-2030,-49),(-574,-408,160)),manifest=world)
    targets=[on_hill(0,0,25.),on_hill(0,0,58.),station(-9.55,17.,17.7),station(-9.55,25.,3.83)]
    expected=[(0,1,2),(0,1,2,3),(3,),(0,1),()]
    labels=['GalataTower','GalataTower','Kastellion','KastellionFoot']
    for j,(name,eye,aim,fov) in enumerate(cameras()):
        forward=norm(np.subtract(aim,eye))
        right=norm(np.cross([0,0,1],forward))
        up=np.cross(forward,right)
        for i in expected[j]:
            vec=norm(np.subtract(targets[i],eye))
            depth,which=image.cast(eye,vec)
            hit=image.names[which]
            dx=vec@right/(vec@forward*math.tan(math.radians(fov*.5)))
            dy=vec@up/(vec@forward*math.tan(math.radians(fov*.5)))*16./9.
            print(name,labels[i],hit,'%.1f m, frame %.2f %.2f'%(depth,dx,dy))
            assert hit==labels[i] and vec@forward>0. and abs(dx)<.95 and abs(dy)<.935,(name,i)
    # Vertical rays check the actual mesh sampled under the centre of
    # the later tower. The fort's stone foot must span the waterline.
    land=sight.Probe(filter=lambda k,m:k=='Sykai',manifest=world)
    depth,_=land.cast((*HILL,120.),(0.,0.,-1.))
    assert abs(120.-depth-(SEA+HILL_LEVEL))<.053
    lo,hi=world['meshes']['KastellionFoot']['bbox']
    assert lo[2]<-.9 and hi[2]>4.5 and abs(hi[0]-lo[0]-40.)<.51 and abs(hi[1]-lo[1]-50.)<.51

def norm(v):return v/np.linalg.norm(v)

def shore_views(world):
    # Limit memory to geometry between the near viewpoints and Galata.
    # Occlusion in an ordinary walking view is a finding, not cause to
    # move either landmark or alter the coastline to expose it.
    observations=[('Lookout',(*END,LEVEL+1.699)),('Pier',(*shore(*BERTH),WHARF+1.699))]
    for name in ('ManganaWalk','Boarding'):
        points=json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
        for label,x,y,z,*rest in points:
            if label in ('Cargo','Landing','Mainmast','Hold','GateRoad','SeaLane','Pier','Deck'):
                observations.append((label,(x,y,z+1.699)))
    p=sight.Probe(bounds=((-1500.,-1450.,-37.),(526.,-230.,91.)),manifest=world)
    road=json.loads((TESTS/'GalataRoad.json').read_text('utf8'))['stops'][0]
    road_eye=(*road[1:3],road[3]+1.699)
    observations.append(('GalataRoad',road_eye))
    for name,eye in observations:
        out=[]
        for target in (on_hill(0,0,57.),on_hill(0,0,33.),station(-9.55,17.,17.3)):
            d,i=p.cast(eye,norm(np.subtract(target,eye)))
            out.append('%s %.1f m'%(p.names[i],d))
        print(name,'   '.join(out))
        if name=='GalataRoad':
            assert out[0].startswith('GalataTower '),out

if __name__=='__main__':
    if '--study' in sys.argv:sight.DATA=OUT/'GalataBlock'/'Scene'
    world=json.loads((sight.DATA/'world.json').read_text('utf8'))
    check(world)
    if '--shore' in sys.argv:shore_views(world)
    print('Galata placement, camera and terrain checks passed.')
