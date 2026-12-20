"""Authored local performances. Role bits occupy the upper route byte.

Positions in the public square use the street survey. The second floor of a
scaffold or the crypt cannot use a single-height map. Those positions are
taken directly from the same datums as their supporting art.
"""
from math import atan2, degrees, dist
import struct
import numpy as np

from grove_site import X, Y, Z
from stonework import emit, OUT, inspection, stop

HOME, STREET, VAULT, DRILL, HOIST, ELDER, TUTOR, LISTENER, WORK = range(1,10)
DRIVER, VIGIL, FRUIT, CATCH, WINE, NET = range(10,16)


def role(c,kind):
    flags=struct.unpack_from('<i',c.visits[-1],8)[0]
    assert 0<=flags<256
    struct.pack_into('<i',c.visits[-1],8,flags|(kind<<8))


def authored(c,label,model,route,yaw=None,kind=0,day=False,pace=1.,phase=0.,delay=0.,
             scale=1.,speaking=False):
    assert len(route)>0 and (len(route)>1 or yaw is not None)
    assert np.isfinite([*route[0][:3],pace,phase,scale,delay]).all()
    c.add(model,route,yaw,speaking,day,pace,phase,(.13+phase*.83)%1.,scale,delay,.34)
    role(c,kind)
    z=[p[2] for p in route]
    c.records.append(dict(label=label,model=model,xy=[list(p[:2]) for p in route],
                   minFree=None,space=.34,ground=[min(z),max(z)],day=day,
                   count=len(route),speed=pace,warning='',role=kind,source='authored'))


def sidepath(path, offset):
    """Keep the centre of the footpath open even around bends."""
    xy=np.asarray(path,dtype=float)
    span=np.diff(xy,axis=0)
    normals=span[:,::-1]*(-1.,1.)/np.linalg.norm(span,axis=1)[:,None]
    before=np.vstack((normals[0],normals))
    after=np.vstack((normals,normals[-1]))
    corner=before+after
    return xy+corner*(offset/(corner*before).sum(axis=1))[:,None]


def grove(c,models):
    from streetscape import INDEX
    from grove_paths import street,branches,walks
    from grove_houses import HOMES
    from grove_households import door_course
    from grove_crypt import floor,LOOPS
    from grove_dead import DESIGNS
    neighbours=('Potter','Tavern','Cloth','Clerk','Ceramist','Spice','Guest','Widow',
                'Reader','Visitor','Pilgrim','Spinner','Gardener','Buyer','Cook','Dyer')
    def ground(x,y):
        return X+x,Y+y,Z-.004
    def place(x,y):
        return X+x,Y+y,Z+floor(y)-.004
    for j,(q,name) in enumerate(zip(HOMES,neighbours,strict=True)):
        # The first wait marks the last outdoor station, as on the
        # spectral routes. Only the rest of the course enters the house.
        points=[(*ground(*q.local(u,v)),1. if k==0 else 0.)
                for k,(u,v) in enumerate(door_course(j))]
        authored(c,'Grove home %02d'%j,INDEX[name],points,q.yaw-90.,HOME,
                 phase=(.307*j)%1.,delay=((j*11)%16)*.055,scale=.958+.017*(j%5))
    # An outward passage followed by a short patrol, entirely on one path.
    # The first wait field holds the index at which the patrol starts.
    recorded=[]
    def haunting(points,delay,turn=0,inside=False):
        j=len(recorded)
        name=DESIGNS[(j*3+j//5)%4]
        assert 0<=turn<len(points)-1
        course=[(*p,turn if i==0 else 0.) for i,p in enumerate(points)]
        assert min(dist(a,b) for a,b in zip(points,points[1:]))>.001
        authored(c,'Vault %02d'%j if inside else 'Lane %02d'%j,
                 models[name],course,None,VAULT if inside else STREET,
                 phase=(.227*j+.073)%1.,delay=delay,pace=.85+.057*(j%5))
        recorded.append(dict(model=name,arrival=delay,turn=turn,inside=inside,path=points))
    # At night the first figures climb the same two flights as the player.
    # The long close on each side opens into a different burial aisle.
    turns=list(branches())
    for side,b in ((-1.,0),(1.,3)):
        for k in range(3):
            x=side*.67
            top=2.1+2.26*k+.29*(side>0)
            flight=[place(x,y) for y in np.linspace(top,-3.08,1+round((top+3.08)/.146))]
            tail=[ground(side*1.34,-4.94)]
            if k==0:
                tail.extend(ground(*p) for p in sidepath(turns[b][1:],-.89*side))
            elif k==1:
                # Pass the junction once, then reverse inside the side lane.
                # A turn directly at the fork blocks the player's return.
                branch=np.array(turns[b+1][:-1],dtype=float)
                branch[0]+=.15*(branch[1]-branch[0])
                tail.extend(ground(*p) for p in branch)
            else:
                tail.extend(ground(*street(y,side*.88)) for y in range(-6,-29,-2))
            haunting(flight+tail,6.24+.48*(side>0)+.53*k,len(flight)+1)
    # The spread follows the lanes. Covered by a short, spatially staggered
    # material transition, stragglers occupy individual intervals in the ward.
    for j in range(5):
        start=-29-j*13
        for s in (-1.,1.):
            path=[ground(*street(y,s*(.88+.12*(j%2))))
                  for y in range(start,start-12,-1)]
            if s<0:
                path.reverse()
            haunting(path,9.9+j*2.84+.71*(s>0))
    for i in (2,5):
        haunting([ground(*p) for p in turns[i]],10.68+.41*i)
    back=walks()[-1]
    for i,segment in enumerate((back[1:4],back[4:8])):
        haunting([ground(*p) for p in sidepath(segment,(-.92,.91)[i])],19.14-i*3.06)
    for j,aisle in enumerate(LOOPS):
        for k,(lo,hi) in enumerate(((1,2),(2,3),(3,4))):
            a,b=np.asarray(aisle[lo]),np.asarray(aisle[hi])
            # Keep the central line of travel open. Opposite offsets at the
            # two bays leave an uninterrupted view on the way down the stairs.
            offset=np.array([(-.96,.96,0.)[k],.96 if k==2 else 0.,0.])*(1-2*j)
            haunting([tuple(np.array([X,Y,Z-.004])+offset+a+(b-a)*t) for t in (.16,.84)],
                     .26+.59*k+.2*j,inside=True)
    emit(OUT/'GrovePeople.json',dict(doorways=len(HOMES),night=recorded))
    print('Mangana',len(HOMES),'residents',sum(not p['inside'] for p in recorded),
          'outside and',sum(p['inside'] for p in recorded),'below grade at night')


def trades(c,models):
    import mangana_repairs as tower,blachernai_works as wall,paving_crew as street
    import italian_quays as pier
    from masons_work import DESIGNS
    for i,(label,job,x,y,z,a) in enumerate((*tower.WORKERS,*tower.GROUND,
                    *tower.WITNESSES,*wall.WORKERS,*street.WORKERS,*pier.WORKERS)):
        key={'merchant':'SilkPetitioner','bale':'BalePorter'}.get(job,DESIGNS.get(job))
        lift=job=='lift' and label in ('Taking up slack','Windlass')
        authored(c,label,models[key],[(x,y,z)],a,HOIST if lift else WORK,
                 day=True,phase=0. if lift else (.367*i)%1.,speaking=job=='merchant')
    for ward,lane in pier.LOOPS.items():
        authored(c,ward+'Load',models['BalePorter'],lane,day=True,pace=.896)


def civic(c,models):
    from streetscape import INDEX
    from civic_drill import NAMES, MARKS
    def at(label,name,x,y,yaw,tag=0,day=True):
        c.fixed(label,models[name] if name in models else INDEX[name],x,y,yaw,
                day=day,scale=1.,pace=1.)
        if tag:
            role(c,tag)
    at('Elder','DebateElder',-45.36,106.36,15.,ELDER)
    at('Tutor','DebateTutor',-42.61,106.52,164.,TUTOR)
    audience=(('Pilgrim',-47.83,107.88),('Reader',-47.19,109.01),
              ('Potter',-46.02,109.66),('Widow',-44.71,109.58),
              ('Guest',-42.46,109.41),('Spinner',-41.21,108.66),
              ('Clerk',-40.51,107.54),('Ceramist',-43.17,110.47),
              ('Steward',-45.86,110.86),('Attendant',-40.42,109.93))
    for i,(name,x,y) in enumerate(audience):
        at('Gathering %02d'%i,name,x,y,degrees(atan2(106.44-y,-44.-x)),LISTENER)
    for name,(x,y,a) in zip(NAMES,MARKS,strict=True):
        at('Practice '+name,name,x,y,a,DRILL)
    for name,x,y,yaw,day in (
            ('WatchCaptain',50.83,167.24,42.,True),
            ('PalaceGuard',47.61,171.25,-15.,False),
            ('GardenGuard',56.48,171.97,-145.,False),
            ('CourierClerk',46.31,166.12,19.,True),
            ('SealKeeper',47.92,166.37,169.,True)):
        at('Yard '+name,name,x,y,yaw,day=day)
    def shot(label,x,y,z,a,pitch=-3.,fov=65.,wait=2.1):
        return stop(label,x,y,z-1.699,pitch,a,wait,True)+[fov]
    inspection('CityLife',[
        shot('Augustaion',-48.04,113.86,2.84,-59.,-11.),
        shot('Debate',-44.01,103.11,1.34,90.,-1.,73.,3.91),
        shot('Listeners',-44.06,106.69,1.371,91.,-4.,90.),
        shot('Drill',53.24,165.17,1.35,90.,-6.,56.,2.93),
        shot('Watch',49.57,171.34,1.36,-18.,-2.,74.)])
    inspection('CivicFaces',[
        shot('Tutor',-43.65,106.9,1.302,-20.,0.,41.,2.86),
        shot('Elder',-44.3,106.72,1.269,-162.,-1.,43.,3.82),
        shot('Captain',51.65,167.94,1.314,-140.,1.,46.),
        shot('Guard',48.76,170.91,1.334,164.,1.,47.)])


def approaches(c, models):
    """Keep the road busy outside the two entrances, even through curfew."""
    from grove_access import deck, N, terraces, UPPER
    from shore_plan import ROAD
    from streetscape import INDEX

    def beat(label, model, points, pace, first, last, day=False):
        # A single chord on the return would cut across the winding lane.
        path = list(points)
        path[0] = (*path[0], first)
        path[-1] = (*path[-1], last)
        c.pathway(label, model, path+path[-2:0:-1], day=day, pace=pace,
                  scale=1., clearance=.34)

    # The torch travels with the clerk. The guards' hands carry spears.
    def dyers(x):
        a,b = ROAD[5:7]
        t = min(1., (x-a[0])/(b[0]-a[0]))
        return x, a[1]+(b[1]-a[1])*t-3.32
    beat('Watch dyers bend', INDEX['Clerk'], map(dyers,(235.,250.,261.)), 1.11, 2.7, 4.3)

    def margin(begin, end, offset):
        step = 1 if begin < end else -1
        for i in range(begin, end+step, step):
            x,y,_ = deck(i/N)
            yield x+offset,y
    beat('Outer arch rounds',models['PalaceGuard'],margin(7,32,-1.04),.957,4.11,2.36)
    beat('Inner arch rounds',models['GardenGuard'],margin(70,43,-.97),.913,3.67,5.18)
    beat('Water for the dyers',models['WaterCarrier'],margin(9,58,1.07),.861,7.11,4.63,day=True)

    # Only the broad level rests have room to stand. Leave all 90 treads
    # and the full turn into the lane unobstructed.
    for i,(a,b,_) in enumerate(terraces()):
        if i==4:
            beat('Market stair watch',models['WatchCaptain'],
                 [(a+.78,UPPER-1.12),(b-.76,UPPER-1.061)],.82,6.31,10.42)
        if i==2:
            c.fixed('Resting bale carrier',models['BalePorter'],(a+b)*.5,UPPER+1.12,
                    -137.,day=True,scale=1.,pace=1.)


def populate(c,models):
    civic(c,models)
    trades(c,models)
    grove(c,models)
    approaches(c,models)
    assert len(c.records)==len(c.visits)
