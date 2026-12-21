"""Read-only tests of Boukoleon navigation, the baked cast and optional runtime log.

Run python -B Tools/boukoleon_ships_check.py for the course checks. Add
--scene Checks/Campaign/Scene after the city bake, and --log PATH after a
-BoukoleonTest run in the First Hill map. No import or engine launch.
"""
import argparse
from itertools import combinations
import json
from pathlib import Path
import re
from unittest.mock import patch

import numpy as np
import shapely as shp

import boukoleon_ships_routes as routes
from marmara_site import ANGLE, world


def poses(v,hz=20):
    end=routes.COURSES.get(v.course,routes.PACKET)[-1][0]
    return np.array([routes.position(v,t) for t in np.arange(0.,end,1./hz)])


def outlines(v,track):
    x,y,yaw,_=track.T
    c=np.cos(np.radians(yaw))[:,None]
    s=np.sin(np.radians(yaw))[:,None]
    if v.course=='Packet':
        # Include the entire swing of the sweeps, even during the rest.
        a,b=v.length*.54,v.beam*.56
        u,w=np.array([[-a,-b],[-2.08,-3.75],[1.96,-3.75],[a,-b],
                      [a,b],[1.96,3.75],[-2.08,3.75],[-a,b]]).T
    else:
        u,w=(np.array([[-1,-1],[-1,1],[1,1],[1,-1]])*[v.length*.53,v.beam*.56]).T
    return shp.polygons(np.stack((x[:,None]+u*c-w*s,y[:,None]+u*s+w*c),axis=-1))


def passages():
    assert routes.HEADER.read_text(encoding='utf8')==routes.table(), 'Refresh the .inl with --write'
    for marks in routes.COURSES.values():
        assert marks[0][1:]==marks[-1][1:] and np.all(np.diff(np.array(marks)[:,0])>0.)
    # The breakwaters, quay and marble stair use the same harbour frame.
    hard=shp.union_all([shp.box(-150,-52,150,9.2),shp.box(-10,8,10,15.66),
                        shp.box(-86,8,-80,64),shp.box(80,8,86,64),
                        shp.box(-86,58,-16,65.45),shp.box(16,58,86,65.45)])
    circle=shp.Point(0.,36.).buffer(15.)
    assert hard.disjoint(circle)
    traffic={}
    bands={}
    for v in routes.VESSELS:
        track=poses(v)
        assert np.isfinite(track).all() and track[:,3].max()<5.
        if v.course in ('Merchant','Coaster'):
            # Compare full bands to guard every possible relative phase.
            bands[v.key]=track[:,1].min()-.56*v.length,track[:,1].max()+.56*v.length
            continue
        p=outlines(v,track)
        traffic[v.key]=p
        clearance=shp.distance(hard,p).min()
        assert clearance>.3,(v.key,clearance)
        if v.course=='Packet':
            stop=track[track[:,3]<1.e-5]
            assert len(stop)==341 and np.allclose(stop,[38.,13.6,0.,0.])
            assert track[:,1].max()+.56*v.length<144.
            print(v.key,'quay clearance',round(clearance,3),'m')
        else:
            assert shp.disjoint(p,circle).all()
    assert bands['Merchant'][0]>bands['Coaster'][1] and bands['Coaster'][0]>144.
    for (key,a),(other,b) in combinations(traffic.items(),2):
        clearance=shp.distance(a,b).min()
        assert clearance>2.3,(key,other,clearance)
        if {key,other}=={'Packet','Pilot'}:
            print('Passing clearance',round(clearance,3),'m')


def soundings(city,folder):
    import sight
    sea=('FH_SouthSea','FH_Propontis')
    keys=sea+('FH_Peninsula','FH_Slopes','FH_GoldenHorn')
    probe=sight.Probe(True,manifest=city,folder=folder,filter=lambda k,_:k in keys)
    total=0
    for v in routes.VESSELS:
        x,y,yaw,_=poses(v,10).T
        c,s=np.cos(np.radians(yaw)),np.sin(np.radians(yaw))
        rays=[]
        for u,w in ((0,0),(.535,0),(-.535,0),(0,.5),(0,-.5)):
            i,j,z=world(x+u*v.length*c-w*v.beam*s,y+u*v.length*s+w*v.beam*c,2.)
            rays.append(np.stack([i,j,np.full_like(i,z)],axis=-1))
        depth,target=probe.cast(np.stack(rays,1),(0.,0.,-1.))
        assert np.allclose(depth,2.,atol=.002) and np.isin(probe.names[target],sea).all(),v.key
        total+=depth.size
    print(total,'waterline checks')


def models(city):
    for v in routes.VESSELS:
        x,y,yaw,speed=routes.position(v,0.)
        for suffix in (('','Foam') if speed else ('',)):
            tag='Boukoleon'+v.key+suffix
            (row,)=[a for a in city['actors'] if a[-1]==tag]
            assert row[0]=='FH_'+tag and np.allclose(row[1:5],(*world(x,y),ANGLE+yaw),rtol=0.,atol=1.e-5)
            assert row[9]==(v.course=='Fixed') and row[8]>350.
            mesh=city['meshes'][row[0]]
            assert not mesh['proxy'] and not mesh['collision'] and mesh['triangles']>0
            assert set(mesh['materials'])<=city['materials'].keys()
    body=city['meshes']['FH_BoukoleonLaunchBody']
    assert body['proxy'] and body['collision']


def grip(actor,record,clips):
    import squarecheck as sq
    from boukoleon_ships_crew import BANK,DECK,GRIP,LR,SETBACK,SHAFT,thole

    side=-1 if actor in ('FH_OarLarboard','FH_OarPortBow') else 1
    names,parents,ref,v=sq.model_data(record)
    oar=names.index('Oar')
    xyz=v['corner']['xyz']
    for i,clip in enumerate(clips[:2]):
        r,p=sq.pose(clip,parents)
        pin,rot=p[:,oar],r[:,oar]
        assert np.max(abs(pin-thole(side)))<1.e-5
        blade=pin+rot@np.array([SHAFT*side,0.,0.])+[BANK*side,-SETBACK,DECK]
        assert blade[:,2].max()>.19
        assert blade[:,2].min()>.19 if i else blade[:,2].min()<-.1
        for s,g in LR:
            index=names.index('hand'+s)
            hands=v[np.isin(v['bones'][:,0],range(index,index+16))]
            hand=sq.skin(hands,ref,r,p)
            # Skin in the oar frame, including the thumb and fingertips.
            local=np.einsum('tnj,tji->tni',hand-pin[:,None,:],rot)
            around=np.linalg.norm(local[:,:,1:],axis=-1)
            grip_x=-.728*side+.111*g
            clearance=np.where(abs(local[:,:,0]-grip_x)<.097,around,np.inf).min(axis=1)
            assert np.all(abs(clearance-GRIP)<.003),(actor,s,i,clearance)
            feet=[names.index(a+s) for a in ('foot','ball')]
            sole=v[(xyz[:,2]<.018)&np.isin(v['bones'][:,0],feet)]
            assert abs(sq.skin(sole,ref,r,p)[:,:,2].min(axis=1)).max()<.0002


def people(city,folder):
    import squarecheck as sq
    from boukoleon_ships_crew import CREW
    from laneaudit import decode

    names={row[0] for v in routes.VESSELS for row in v.crew}
    roster=[p['key'] for p in city['people']]
    assert all(roster.count(k)==1 for k in names)
    with patch.multiple(sq,SCENE=folder,SEATED=(),PLAYERS=tuple(sorted(names))):
        records={p['key']:p for p in city['people']}
        clips=sq.motion(city)
        for key in CREW:
            grip(key,records[key],clips[key])
    # Never add the seated rowers to the street population.
    visits=decode((folder/'Visits.regiapath').read_bytes())
    assert len(visits)==city['population']
    for row in visits:
        assert 0<=row['model']<len(roster) and roster[row['model']] not in CREW
    print('Crew tracks, thole pins, blade travel, hand grips, boots and street roster OK')


def runtime(log):
    samples=[]
    with log.open(encoding='utf8',errors='replace') as lines:
        for line in lines:
            if 'REGIA BoukoleonTest ' not in line:
                continue
            assert 'BoukoleonTest PASS ' in line,line
            q=dict(re.findall(r'(\w+)=([\d.]+)',line))
            i=int(q['sample'])
            assert int(q['ships'])==6 and int(q['crew'])==(0 if i==7 else 14)
            assert int(q['lit'])==(6 if i in (3,4,5) else 0)
            assert i==7 or (float(q['xyCm'])<.051 and int(q['wakes'])==(3 if i in (2,3) else 4))
            samples.append(i)
    assert samples==list(range(9)),samples
    print('Nine runtime samples OK')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scene',type=Path)
    p.add_argument('--log',type=Path)
    args=p.parse_args()
    passages()
    if args.scene:
        data=json.loads((args.scene/'world.json').read_bytes())
        models(data)
        soundings(data,args.scene)
        people(data,args.scene)
    if args.log:
        runtime(args.log)
