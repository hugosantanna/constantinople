"""Inspection stops and read-only checks for the baked East gardens."""
from math import atan2, degrees, dist
import json
from pathlib import Path

import numpy as np
import stonework as sw

from east_households_plan import LINKS, VISITS


def review(lanes,summary):
    """Fail close to authoring if one dwelling lost its working threshold."""
    types = summary['types']
    devices = summary['devices']
    if not (types['room']==devices['StreetLatch'] and
            types['counter']==devices['QuayBlind']==devices['QuayBar'] and
            devices['HillShutterL']==devices['HillShutterR'] and
            sum(types.values())==106 and len(lanes.entries)==104):
        raise ValueError('Recheck East gardens doors, covers or plots')
    stops = []
    for name,x,y,tx,ty,pitch,lens in (
        ('HerbSteps',326.6,297.3,332.84,294.3,2.,76.),
        ('Measures',365.8,334.4,364.2,328.32,1.,73.),
        ('Cuttings',299.35,343.56,301.2,338.3,3.,77.),
        ('Pots',350.57,340.98,356.04,342.3,4.,76.),
        ('Studio',328.76,391.24,320.4,387.8,4.,77.),
        ('Loaves',316.63,430.43,320.66,431.7,1.,78.),
        ('HerbWell',340.5,441.84,341.39,435.27,1.,76.),
        ('Pears',274.46,496.5,275.72,490.82,-7.,81.),
        ('Portico',301.79,509.11,313.2,512.3,3.,76.),
        ('Nursery',247.58,528.28,254.,534.,4.,77.),
        ('Jug',224.72,565.19,229.2,563.34,-6.,73.),
        ('FigCourt',218.21,595.01,216.,599.99,0.,76.),
        ('Drying',240.54,607.69,242.,613.56,1.,75.),
        ('NurseryWell',193.74,635.69,194.,640.4,-5.,78.),
    ):
        angle = degrees(atan2(ty-y,tx-x))
        stops.append(sw.stop(name,*lanes.station(x,y),pitch,angle,2.,True,False)+[lens])
    sw.inspection('EastHomes',stops)
    clock = []
    for i in (0,4,5,8,12):
        key,x,y,z,pitch,yaw,*_,lens = stops[i]
        for label,dark in (('Open',False),('Evening',True),('Return',False)):
            clock.append(sw.stop(key+label,x,y,z,pitch,yaw,5.4,True,dark)+[lens])
    sw.inspection('EastHours',clock)
    doors=[]
    for a in lanes.homes:
        if a.opening == 'room':
            doors.append(sw.stop('Entry'+str(a.u),*a.at(.16,1.367,-.011),
                                 0.,a.yaw-90.,1.85)+[78.])
    sw.inspection('EastDoors',doors)
    interiors,detail=[],[]
    for a in lanes.homes:
        if a.opening!='room':
            continue
        i=a.u
        interiors.append(sw.stop('Bench'+str(i),*a.at(-.172,-1.118),-5.,
                                 a.yaw-86.,3.12)+[87.])
        # Look past a worker's shoulder. Preserve the matching doorway
        # view above to see the differences in silhouette at street scale.
        side=1 if i in (1,11,30,45,52,70,87) else -1
        x=side*1.796
        yaw=degrees(atan2(.802-3.364,-x))
        detail.append(sw.stop('Trade'+str(i),*a.at(x,-a.depth+3.364),
                              -7.,a.yaw+yaw,3.38)+[63.])
    assert len(detail)==types['room']
    sw.inspection('EastRooms',interiors)
    sw.inspection('EastBenches',detail)


def check_roster(world,raw,rows):
    """Bind each new person back to exactly one packed route, including watch."""
    import struct
    from collections import Counter
    token,total = struct.unpack_from('<2i',raw)
    if token!=115081 or total!=world['population']:
        raise ValueError('Unexpected First Hill visit stream')
    expected = {}
    for r in rows:
        xy = np.asarray(r['points'],dtype=float)[:,:3]
        key=(r['model'],len(xy),np.asarray(xy[0]*100.,dtype='<f4').tobytes())
        if key in expected:
            raise ValueError('Duplicate East work station '+r['task'])
        expected[key]=r
    seen=Counter()
    pos=8
    for i in range(total):
        model,expression,flags,n=struct.unpack_from('<4i',raw,pos)
        points=np.frombuffer(raw,'<f4',5*n,pos+44).reshape(-1,5)
        xyz=points[:,:3].astype(float)*.01
        pos+=44+n*20
        key=(model,n,points[0,:3].tobytes())
        if key not in expected:
            continue
        r=expected.pop(key)
        p=np.asarray(r['points'])
        if not np.allclose(xyz,p[:,:3],rtol=0.,atol=.000095):
            raise ValueError('East visit coordinates changed for '+r['task'])
        if not np.allclose(points[:,4],100.*r['clearance'],rtol=0.,atol=.0002):
            raise ValueError('East sidestep allowance changed for '+r['task'])
        if (r['torch']!=(i in world['watch']) or bool(flags&1)!=r['day']
                or flags>>8 not in (0,9) or (flags>>2)&63):
            raise ValueError('East visit shift changed for '+r['task'])
        if n>1:
            if np.count_nonzero(points[:,3])!=2 or p.shape[1]!=4 or not np.allclose(points[:,3],p[:,3]):
                raise ValueError('Missing errand stop '+r['task'])
            if not np.allclose(xyz[1:n//2],xyz[-1:n//2:-1]):
                raise ValueError('Errand no longer retraces its bends '+r['task'])
        if r['torch'] and (flags&3 or expression or n<2):
            raise ValueError('Invalid watch '+r['task'])
        seen['people']+=1
        seen['wardWatch']+=int(r['torch'])
    if expected:
        raise ValueError('Missing East visits '+str([r['task'] for r in expected.values()]))
    return dict(seen)


def check_passing(paths,people):
    """Check the studio and market approaches at every stage of each errand."""
    from shapely.geometry import LineString, Point

    # Passers::Guide steers inside 56 cm. Check both ends of each errand
    # because a long pause in the walkway can trap the visitor on either leg.
    for name in ('EastStudio','EastLoaves','EastWreaths','EastFruitWalk'):
        walk=LineString([p[:2] for p in paths[name]])
        for row in people:
            pts=row['points']
            turns=[p[:2] for p in pts[:len(pts)//2+1]]
            if any(walk.distance(Point(p))<.56 for p in (turns[0],turns[-1])):
                raise ValueError((name,'occupied stop',row['task']))
            if len(turns)==1:
                continue
            # The upright capsules together need 52.7 cm at a crossing.
            # Check the maximum separation a yielding resident can provide.
            gap=walk.distance(LineString(turns))
            if gap+row['clearance']<.53:
                raise ValueError((name,'no passing room',row['task'],gap))


def points_between(path):
    from itertools import pairwise
    from math import ceil
    path=np.asarray(path,dtype=float)[:,:3]
    if len(path)==1:
        return path
    steps=[np.linspace(a,b,max(1,ceil(dist(a,b)/.115)),endpoint=False)
           for a,b in pairwise(path)]
    return np.concatenate([*steps,path[-1:]])


def free(probe,tag,path,radius):
    pts=points_between(path)
    theta=np.arange(0.,2.*np.pi,np.pi/16.)
    directions=np.stack((np.cos(theta),np.sin(theta),np.zeros_like(theta)),axis=1)
    d,_=probe.cast(pts+[0.,0.,.584],[0.,0.,-1.])
    error=abs(d-.584)
    above,_=probe.cast(pts+[0.,0.,.456],[0.,0.,1.])
    heights=np.array([.34,.69,1.49])
    d,names=probe.cast(pts[:,None,None]+heights[:,None,None]*[0.,0.,1.],directions)
    if error.max()>.094:
        raise ValueError((tag,'ground',pts[error.argmax()],error.max()))
    if above.min()<1.47:
        raise ValueError((tag,'head',pts[above.argmin()],above.min()))
    if d.min()<radius:
        i,j,k=np.unravel_index(d.argmin(),d.shape)
        raise ValueError((tag,'side',pts[i],d.min(),probe.names[names[i,j,k]]))
    return len(pts),float(error.max()),float(above.min()),float(d.min())


def doors(probe,world,lanes):
    """Validate actual pivots, floor under the swing, and the room beyond."""
    pins=[row for row in world['actors'] if row[-1]=='StreetLatch']
    data=[]
    phi,r=np.meshgrid(np.radians(np.arange(0.,111.,2.)),np.linspace(.23,1.236,9))
    for a in lanes.homes:
        if a.opening!='room':
            continue
        pin=a.at(-.62,.076)
        leaves=[p for p in pins if dist(pin,p[1:4])<.001]
        if len(leaves)!=1 or leaves[0][-2] or abs(leaves[0][4]-a.yaw)>.001:
            raise ValueError('East leaf changed '+a.key)
        arc=np.array([a.at(-.62+radius*np.cos(phase),.076+radius*np.sin(phase))
                      for phase,radius in zip(phi.ravel(),r.ravel(),strict=True)])
        # Domestic leaves start 30 mm above the floor and are 2.23 m tall.
        floor,_=probe.cast(arc+[0.,0.,.122],[0.,0.,-1.])
        lintel,_=probe.cast(arc+[0.,0.,.12],[0.,0.,1.])
        if floor.min()<.098 or lintel.min()<2.143:
            raise ValueError((a.key,'swing',floor.min(),lintel.min()))
        # Include the ramp below the nosings and the street transition.
        bottom=min(-.032,lanes.height(*a.at(0.,2.38)[:2])-a.z-.009)
        path=[lanes.station(*a.at(.103,2.599)[:2]),a.at(.103,2.38,bottom),a.at(.103,1.46,-.011)]
        path.extend(a.at(.103,y,-.011 if y>0. else 0.) for y in np.linspace(1.411,-a.depth+2.839,37))
        data.append(free(probe,a.key,path,.43))
    return data


def check_trades(scene,world,lanes):
    """Rebuild the stock alone. Preserve the aisle and the loom operator."""
    from east_households_rooms import kit
    from east_crafts import dress, TOP
    from sight import read_mesh
    from hashlib import sha256
    sw.surfaces.update(world['materials'])
    seen=set()
    before=len(sw.chunks),len(sw.lights)
    for a in lanes.homes:
        if a.opening!='room':
            continue
        _,detail,_=kit('FH_TrialWork'+str(a.u))
        palette=dress(detail.sub(y=a.depth),a)
        detail.mesh.flush()
        (verts,faces),=detail.mesh.batches
        xyz=verts['pos']
        mark=sha256(xyz.tobytes()).digest()
        assert mark not in seen and np.isfinite(xyz).all(),a.service
        seen.add(mark)
        x,y,z=xyz.T
        assert y.min()>.20 and z.max()<2.77 and z.min()>=0.,a.service
        if a.work in ('wool','wind','linen'):
            assert palette and np.abs(x).max()<a.width/2-.4,a.service
            assert y.max()<1.40 and (np.abs(x[z<2.28])>1.24).all(),a.service
        else:
            assert z.min()>=TOP-.001 and np.abs(x).max()<1.38 and y.max()<1.186,a.service
    assert len(seen)==world['eastHouseholds']['types']['room']
    assert (len(sw.chunks),len(sw.lights))==before
    # Check the actual exported corners, including the deep cuts on loaves.
    checked=0
    for name,model in world['meshes'].items():
        if not (name.startswith('FH_EastHouse') and name.endswith('Trim')):
            continue
        v,f=read_mesh(name,scene)
        tri=v['pos'][f[:,:3]]
        normal=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
        assert ((normal*v['normal'][f[:,0]]).sum(axis=1)>=-6.e-7).all(),name
        checked+=len(tri)
    assert checked
    print('Trade displays',len(seen),'distinct shapes. Interior and shop trim',checked,'triangles')


def check(scene):
    """Use collision from the actual overlay, including adjacent teams' work."""
    from sight import Probe
    from east_households import walks
    from east_households_lanes import Lanes
    from east_households_plan import survey
    report=json.loads((scene.parent/'EastHouseholds.json').read_bytes())
    world=json.loads((scene/'world.json').read_bytes())
    lanes=Lanes(*survey())
    check_roster(world,(scene/'Visits.regiapath').read_bytes(),report['people'])
    if world['eastHouseholds']!=report['summary']:
        raise ValueError('The East report belongs to a different campaign')
    check_trades(scene,world,lanes)
    paths=walks()
    check_passing(paths,report['people'])
    probe=Probe(False,bounds=((145.,270.,-42.),(392.,659.,-12.)),manifest=world,folder=scene)
    reviews={'doors':doors(probe,world,lanes),'people':[],'crossings':[],'approaches':[]}
    for v in report['people']:
        route=v['points']
        if len(route)>1:
            route=route[:len(route)//2+1]
        reviews['people'].append(free(probe,v['task'],route,.41+v['clearance']))
    for name,path in paths.items():
        reviews['crossings'].append(free(probe,name,path,.43))
    for i,(_,coords) in enumerate(LINKS):
        pts=points_between([(*p,0.) for p in coords])
        path=[lanes.station(x,y) for x,y,_ in pts]
        reviews['crossings'].append(free(probe,'East link '+str(i),path,.43))
    for i,route in lanes.entries.items():
        a=lanes.homes[i]
        margin={'room':2.53,'private':1.146,'counter':1.27,'court':0.}[a.opening]
        pts=points_between([(*p,0.) for p in route.coords])
        path=[lanes.station(x,y) for x,y,_ in pts if dist((x,y),a.at()[:2])>=margin]
        if path:
            reviews['approaches'].append(free(probe,'Lot '+str(i),path,.43))
    # These two inherited doors face the unpaved common margin, beyond
    # this team's construction area. Exercise them without paving over it.
    common=[(220.612,538.006),(222.01,532.87),(224.7,527.11)]
    for i in (77,78):
        turn=[(226.0,522.),(227.1,519.09),(229.91,517.81)] if i==77 else []
        coords=[*common,*turn,lanes.homes[i].at(y=1.319)[:2]]
        pts=points_between([(*p,0.) for p in coords])
        path=[lanes.station(x,y) for x,y,_ in pts]
        reviews['approaches'].append(free(probe,'West door '+str(i),path,.43))
    if len(reviews['approaches'])!=len(lanes.homes):
        raise ValueError('An East gardens address has lost its approach')
    for name,data in reviews.items():
        n,e,h,s=np.array(data).T
        head='open' if h.min()>50. else '%.3f m'%h.min()
        print(name,len(data),'tests',int(n.sum()),'points. Floor %.3f m, head %s, side %.3f m'%
              (e.max(),head,s.min()))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,default=sw.OUT/'Campaign'/'Scene')
    check(parser.parse_args().scene)
