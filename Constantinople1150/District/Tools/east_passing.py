"""Check packed East Gardens passing distances without launching Unreal.

Usage: python -B east_passing.py path/to/Checks/Campaign/Scene
Supply the baked Scene folder. The matching EastHouseholds.json lives above it.
A failing pair always names the job and coordinates, even after NPC renumbering.
"""
from pathlib import Path
import json
import struct

import numpy as np
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points

CLOTH='cloth for the fig baskets'
SELLER='fibre from the end of the lane'
BASKETS='basket lane watch'
ROSES='roses for the procession'
LOFT='watch from the drying loft'
ORDER='seed order to the kitchen plot'
NURSERY='watering the nursery'
STORE='seed store watch'
READER='receive the wreath cart'
PAIRS=((CLOTH,SELLER),(CLOTH,BASKETS),(SELLER,BASKETS),
       (ROSES,LOFT),(LOFT,READER),(ORDER,NURSERY),(ORDER,STORE))


def visits(raw):
    header,total=struct.unpack_from('<2i',raw)
    if header!=115081 or total<1:
        raise ValueError('Unexpected visit stream')
    pos=8
    for visit in range(total):
        model,expression,flags,n=struct.unpack_from('<4i',raw,pos)
        if not 0<n<=8096:
            raise ValueError('Invalid waypoint count on visit '+str(visit))
        points=np.frombuffer(raw,'<f4',5*n,pos+44).reshape(-1,5)
        yield visit,model,points,flags
        pos+=44+20*n


def porters_bend(raw):
    """Keep the two errands out of the crossing on the way to the landing."""
    routes={}
    for i,_,points,flags in visits(raw):
        xy=points[:,:2].astype(float)*.01
        path=Point(xy[0]) if len(xy)==1 else LineString(np.vstack([xy,xy[:1]]))
        # Include the pivot offset and extra space around a seated neighbour.
        span=float(points[:,4].max())*.01+(.398 if flags&2 else 0.)
        routes[i]=path,span,xy,points[:,3]
    for job,corner in (('watch',(393.18818,-242.96024)),('errand',(394.81182,-245.03976))):
        # Resolve original bends, even if an earlier household changes the cast.
        i,=[j for j,(_,_,u,_) in routes.items() if np.min(np.linalg.norm(u-corner,axis=1))<.002]
        path,span,xy,holds=routes[i]
        n=len(xy)
        if (path.length<40. or n%2 or np.count_nonzero(holds)!=2 or
                holds[0]<=0. or holds[n//2]<=0. or not np.array_equal(xy[1:n//2],xy[-1:n//2:-1])):
            raise ValueError('Porters route lost a stop or its return '+job)
        remaining,other=min((path.distance(q)-span-r,j) for j,(q,r,_,_) in routes.items() if j!=i)
        print(f'Porters {job} {i}  {path.length*.5:.3f} m each way  '
              f'{remaining:.3f} m after margins against {other}')
        if remaining<.54:
            raise ValueError(f'Porters {job} runs into {other}')


def visitor_spaces(raw,folder):
    """Clear the herb fork, bema stop, and still cameras of moving jobs."""
    # Use the baked waypoints, including the last leg back home. Keep the
    # whole path when a visit spans floors for a conservative lower bound.
    jobs=[]
    for i,_,p,flags in visits(raw):
        xyz=p[:,:3].astype(float)*.01
        line=Point(xyz[0,:2]) if len(p)==1 else LineString(np.vstack([xyz,xyz[:1]])[:,:2])
        margin=float(p[:,4].max())*.01+(.398 if flags&2 else 0.)
        jobs.append((i,line,margin,xyz[:,2].min(),xyz[:,2].max()))
    for route,keys in [('EastHerbRow',[0]),('EastUpperLane',[0]),('NeaBema',[-1]),
            ('EastViews',['Sluice']),('EastCourtViews',['GuardRoom']),
            ('EastHouseViews',['StaffRoad','Stores','EasternWay','Ridgeway','Bread','FlowerSellers']),
            ('EastHarbourViews',['Quay']),
            ('WestHillViews',['HillWheelwright','HillFruit','HillGarden','WestwoodGrapes'])]:
        rows=json.loads((folder/(route+'.json')).read_bytes())['stops']
        for key in keys:
            if isinstance(key,int):
                row=rows[key]
            else:
                row,=[s for s in rows if s[0]==key]
            name,x,y,z=row[:4]
            eye=Point(x,y)
            free,other=min((line.distance(eye)-span,j) for j,line,span,lo,hi in jobs
                           if lo-2.1<=z<=hi+2.1)
            print(f'{route} {name}  {free:.3f} m after margin against {other}')
            if free<.68:
                raise ValueError(f'Visitor too close to visit {other} at {route} {name}')


def check(raw,people):
    # Bind the report to the serialized values. Never assume the task order
    # or the offsets from a previous release still apply.
    jobs={name for pair in PAIRS for name in pair}
    source={}
    for person in people:
        task=person['task']
        if task in jobs:
            xyz=np.array(person['points'],dtype=float)[:,:3]
            key=(person['model'],len(xyz),np.asarray(xyz[0]*100.,dtype='<f4').tobytes())
            if key in source:
                raise ValueError('Duplicate origin for '+task)
            source[key]=(task,xyz,person['clearance'])
    found={}
    for visit,model,points,flags in visits(raw):
        row=source.get((model,len(points),points[0,:3].tobytes()))
        if row is None:
            continue
        task,xyz,margin=row
        if flags & 2:
            raise ValueError('Expected a standing or walking visit for '+task)
        if task in found or not np.allclose(points[:,:3],xyz*100.,rtol=0.,atol=.0095):
            raise ValueError('Visit geometry mismatch for '+task)
        if not np.allclose(points[:,4],margin*100.,rtol=0.,atol=.0002):
            raise ValueError('Visit sidestep mismatch for '+task)
        # Include the implicit final segment native motion uses to close a loop.
        xy=points[:,:2].astype(float)*.01
        path=Point(xy[0]) if len(xy)==1 else LineString(np.vstack([xy,xy[:1]]))
        found[task]=(visit,path,float(np.max(points[:,4]))*.01)
    if set(found)!=jobs:
        raise ValueError('Missing packed visit(s) '+str(sorted(jobs-set(found))))
    failed=[]
    for a,b in PAIRS:
        i,one,da=found[a]
        j,two,db=found[b]
        gap=one.distance(two)
        residual=gap-da-db
        print(f'{i} / {j}   center {gap:.3f} m   less both margins {residual:.3f} m')
        # A static lower bound for center separation over every relative phase.
        # Keep the native .54 m spacing even if both exhaust their sidesteps.
        if residual<.54:
            p,q=nearest_points(one,two)
            failed.append(f'{i} {a} at ({p.x:.3f},{p.y:.3f}) / '
                          f'{j} {b} at ({q.x:.3f},{q.y:.3f})')
    if failed:
        raise ValueError('East passing regression\n'+'\n'.join(failed))


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene',type=Path)
    scene=parser.parse_args().scene
    rows=json.loads((scene.parent/'EastHouseholds.json').read_bytes())['people']
    stream=(scene/'Visits.regiapath').read_bytes()
    check(stream,rows)
    porters_bend(stream)
    visitor_spaces(stream,scene.parents[2]/'Saved/DistrictReview')
