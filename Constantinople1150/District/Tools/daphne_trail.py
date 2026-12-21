"""Check DaphneTrail's actual native lines against the palace and optional baked Scene."""
import argparse
from itertools import combinations
import json
import math
from pathlib import Path
import re

import numpy as np

import palace_routes as routes
import palace_vaults as vaults


DISTRICT=Path(__file__).resolve().parents[1]


def native():
    source=(DISTRICT/'Source/Regia/DaphneTrail.cpp').read_text('utf8')
    enum=source.split('enum ENode : int32',1)[1].split('};',1)[0]
    names=re.findall(r'\w+',enum)
    assert names[-1]=='Count' and names[:6]==['Stair','Workshop','Winch','Watchers','Rack','Coffer']
    block=source.split('const FVector At[]={',1)[1].split('};',1)[0]
    xyz=[np.fromstring(line,sep=',')*.01 for line in re.findall(r'\{([^{}]+)\}',block)]
    points=dict(zip(names[:-1],xyz,strict=True))
    block=source.split('FPassage Links[]={',1)[1].split('};',1)[0]
    edges=re.findall(r'\{(\w+),\s*(\w+)\}',block)
    assert len(edges)==len(points)==len(set(edges))
    return points,edges


def check(points,edges):
    fixture=json.loads((DISTRICT.parent/'Docs/Daphne1150.json').read_bytes())
    coords=fixture['coordinates']
    assert coords['serviceFloor']==vaults.LEVEL and coords['serviceDoorWidth']==vaults.PORT
    assert [(r['from'],r['to'],r['exit'],r['along']) for r in fixture['passages']]==list(vaults.LINKS)
    for r in fixture['rooms']:
        room=vaults.ROOMS[r['id']]
        assert r['bounds']==[room.west,room.north,room.east,room.south]
    # The entry and both landings must stay on the authored ramps.
    saved=routes.expand(routes.DESCENT)+routes.expand(routes.GALLERY)+routes.expand(routes.STORES)
    for key in ('Hall','Corner','Gallery','Stair','Crown','RestEast','RestWest','Foot',
                'LeatherTurn','Workshop','HighEast','HighWest','Balcony','HighStep','LowStep'):
        assert min(math.dist(points[key],p) for p in saved)<.001,key
    for key,item in [('Winch','winch'),('Coffer','strongbox'),('Watchers','coffin')]:
        gap=math.dist(points[key][:2],fixture['sceneryXY'][item])
        assert 1.7<gap<2.6,(key,gap)

    # Check both jambs of each passage, and leave space for the capsule.
    for a,b,side,along in vaults.LINKS:
        if {a,b}<={3,5,6,7,12}:
            i=0 if side=='E' else 1
            for end in (vaults.ROOMS[a].side(side),vaults.ROOMS[b].side('W' if i==0 else 'N')):
                def crosses(x,y):
                    if (x[i]-end)*(y[i]-end)>=0:return False
                    p=x+(y-x)*((end-x[i])/(y[i]-x[i]))
                    return abs(p[1-i]-along)<vaults.PORT*.5-.34 and abs(p[2]-vaults.LEVEL)<.001
                assert sum(crosses(points[u],points[v]) for u,v in edges)==1,(a,b,end)

    grades=[]
    turns=[]
    neighbours={k:[] for k in points}
    for a,b in edges:
        dx,dy,dz=points[b]-points[a]
        grades.append(math.degrees(math.atan2(abs(dz),math.hypot(dx,dy))))
        heading=math.degrees(math.atan2(dy,dx))
        neighbours[a].append(heading)
        neighbours[b].append(heading+180.)
    for angles in neighbours.values():
        assert angles
        turns.extend(abs((a-b)%360.-180.) for a,b in combinations(angles,2))
    assert max(grades)<31. and max(turns)<90.001
    print(f'{len(edges)} legs, steepest grade {max(grades):.2f}°, sharpest turn {max(turns):.2f}°')


def clearance(points,edges,folder):
    import palace_check
    import sight
    scene=json.loads((folder/'world.json').read_bytes())
    bounds=([-69.,340.,-11.],[12.,367.,7.])
    for visual in (False,True):
        # The First Hill palace, fixtures and both flights belong to the
        # campaign overlay. Do not require a second copy of the base city.
        probe=sight.Probe(visual,bounds=bounds,manifest=scene,folder=folder,
                          filter=lambda name,_:name.startswith('FH_'))
        checks=[]
        for a,b in edges:
            path=[points[a],points[b]]
            checks.append(palace_check.walk(probe,a+'-'+b,path,visual))
        print('Visual' if visual else 'Collision',sum(c['floorSamples'] for c in checks),'samples,',
              min(c['minSide'] for c in checks),'m to the side,',
              min(c['headroom'] for c in checks if c['headroom'] is not None),'m overhead')
        del probe


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scene',type=Path,help='also check the baked Checks/Campaign/Scene directory')
    args=parser.parse_args()
    positions,links=native()
    check(positions,links)
    if args.scene:
        clearance(positions,links,args.scene)
