"""An exploration route through the Mangana grove houses and burial ground.

Save all parts around the same surveyed pivot to preserve the position of
the stair. No journal data, plot events or objectives live in this file.
"""
from math import cos, sin, pi
from random import Random
from collections import Counter

import numpy as np
import shapely as shp

from mason import Frame, Piece
from stonework import lamp, place, OUT, emit, inspection, stop
from grove_site import X, Y, Z, LOCAL, BOUNDS, SHOULDER
from grove_paths import walks, route_paths, street
from grove_houses import HOMES, WOOD
import grove_trees as trees


def at(x,y,z=0.):
    return x+X,y+Y,z+Z


def lamp_post():
    """Timber crook with a sheltered ceramic oil vessel and a pierced cap."""
    p=Frame(Piece('GroveBeacon',df=False))
    p.box('Rubble',0,0,-.04,.44,.44,.48,.041,.78)
    p.box(WOOD,0,0,.388,.175,.19,2.771,.008,.733,grain=3)
    p.box(WOOD,0,.388,2.871,.119,1.211,.177,.009,.771,grain=2)
    p.beam(WOOD,(0,.058,2.28),(0,.57,2.9),.085,c=.875)
    for z in (.45,1.031,2.126,2.705):
        p.box('Iron',0.,0.,z,.19,.207,.071,c=.71)
    q=p.sub(y=.867)
    q.rod('Iron',(0,0,2.485),(0,0,2.876),.016,c=.61)
    q.lathe('UmberBronze',0.,0.,0.,[(2.325,.269),(2.391,.19),(2.497,.047),(2.544,.028)],10,.723)
    q.lathe('Ware_Clay',0.,0.,0.,[(1.867,.046),(1.974,.193),(2.01,.155)],10,.75)
    for i in range(6):
        a=i*pi/3
        q.rod('Iron',(.182*cos(a),.182*sin(a),1.962),(.201*cos(a),.201*sin(a),2.35),.013,n=5)
    p.mesh.save(False)
    q=Frame(Piece('GroveLantern',cast=False,df=False,nanite=False),0.,.867,0.)
    q.lathe('Flame',0.,0.,0.,[(2.016,.041),(2.089,.056),(2.168,.022),(2.217,.004)],9)
    q.mesh.save(False)


def burial(p,b,k):
    # Low flat marker stones, worn crosses and a few broken covers. Keep
    # the same submerged foot on both halves of each opened stone casing.
    m=('Bedrock','Blocks','Limestone','Rubble')[k%4]
    h=.226+.117*(k%3)
    p.box('Rubble',0,0,-.098,1.14,2.244,h+.098,.024,.72)
    b.box('Collision',0,0,-.09,1.14,2.244,h+.197)
    if k%3==1:
        p.box('Char',0,0,h,.92,1.998,.047,c=.43)
        for side in (-1,1):
            s=p.sub(x=.062*side,y=.61*side,z=h,a=side*(6.+k%4))
            s.box(m,0.,0.,0.,1.177,1.041,.115,.021,.73)
    else:
        p.box(m,0.,0.,h,1.167,2.307,.118,.031,.813)
        for x in (-.438,.438):
            p.box('Bedrock',x,0,h+.11,.036,1.91,.023,c=.577)
        p.box(m,0,0,h+.118,.102,1.12,.027,.007,.788)
        p.box(m,0,-.211,h+.147,.591,.103,.024,.006,.818)
    if k%4==1:
        return
    ht=.702+.152*(k%3)
    q=p.sub(y=1.107,z=h+.11)
    q.box(m,0,0,0.,.546,.157,ht,.029,.76)
    q.arch(m,0.,0.,ht-.02,.015,.144,.25,n=13,rise=.028,c=.77)
    q.box('Bedrock',0,-.085,ht-.422,.073,.034,.46,.008,.57)
    q.box('Bedrock',0,-.088,ht-.271,.354,.039,.068,.006,.56)
    b.box('Collision',0.,1.113,h+.104,.546,.163,ht+.157)


def garden(paths):
    rng=Random(74979)
    shell=Frame(Piece('GroveGardens',df=False))
    solid=Frame(Piece('GroveClose','Proxy'))
    homes=[shp.Polygon(q.outline()) for q in HOMES]
    road=shp.LineString(paths[-1])
    lines=shp.MultiLineString(paths[:-1])
    other=[*homes,shp.box(-5.,-1.,5.,11.)]
    for i,path in enumerate(paths):
        line=shp.LineString(path)
        for j,prop in enumerate(homes):
            if i!=j and line.distance(prop)<1.34:
                raise ValueError(('Obstructed lane',i,j,line.distance(prop)))
    lamp_post()
    for i,(y,side) in enumerate(((-91,1),(-76,-1),(-63,1),(-52,-1),
                                  (-38,1),(-24,-1),(-11,1),(-6,-1))):
        x,_=street(y,side*(3.59+.24*(i%2)))
        yaw=90.*side
        f=Frame(None,x,y,0.,yaw)
        # Keep the posts off the main road and off every house track.
        for dy in (0.,1.,-1.,2.,-2.,3.,-3.):
            q=shp.Point(x,y+dy)
            if (q.distance(road)>3.07 and q.distance(lines)>1.256 and
                    min(q.distance(h) for h in homes)>1.24):
                f.y+=dy
                break
        else:
            raise ValueError('No room for lamp '+str(i))
        other.append(q.buffer(.397))
        place('GroveBeacon',at(f.x,f.y),yaw,limit=212.)
        place('GroveLantern',at(f.x,f.y),yaw,limit=155.,style='Wick')
        lamp(at(*f.pt(0.,.867,2.106)),'GrovePost',132 if i%3 else 169,677,2680)
        solid.box('Collision',f.x,f.y,-.065,.29,.29,3.171)
    # A pair of interrupted stone walls and low courses follows the old
    # burial ground. There is a break for both outer loops.
    for side in (-1.,1.):
        for j in range(7):
            x=side*(9.5+j*1.67); y=2.29+.144*j
            if j==3:
                continue
            hh=(.81,1.12,.511,.092,.457,.712,1.017)[j]
            shell.box('Rubble',x,y,-.08,1.65,.551,.08+hh,.031,.732)
            shell.box('Bedrock',x,y,hh,1.656,.627,.138,.019,.713)
            solid.box('Collision',x,y,-.08,1.65,.583,.21+hh)
            other.append(shp.box(x-.84,y-.331,x+.84,y+.331))
    tombs=[]
    for s in (-1.,1.):
        for i in range(63):
            x,y=s*rng.uniform(1.68,32.),rng.uniform(6.51,31.17)
            a=rng.uniform(-8.,12.)+13*s
            f=shell.sub(x,y,a=a)
            bounds=shp.Polygon([f.pt(u,v,0.)[:2] for u,v in
                                ((-.706,-1.299),(.706,-1.299),(.706,1.299),(-.706,1.299))])
            if bounds.distance(lines)<1.62 or min(bounds.distance(t) for t in other)<.897:
                continue
            other.append(bounds)
            burial(f,solid.sub(x,y,a=a),len(tombs))
            tombs.append((x,y,a))
    # Keep capitals and overhead foliage off the silhouette of the entrance.
    occupied=shp.union_all(other)
    slots=[]
    view=shp.box(-5.27,-13.,5.27,11.35)
    def grove(x,y,k,scale):
        obj=trees.TREES[k]
        size=trees.EXTENTS[obj]*scale
        pos=shp.Point(x,y)
        if (pos.distance(view)<size*.62 or pos.distance(occupied)<(.94 if k<3 else 1.21)*scale or
                pos.distance(lines)<2.11 or pos.distance(road)<3.766):
            return
        if any(pos.distance(house)<size*.685 for house in homes):
            return
        if any((x-u)**2+(y-v)**2<((size+w)*.787+.56)**2 for u,v,w in slots):
            return
        if not (LOCAL[0]+size<x<LOCAL[2]-size and LOCAL[1]+size<y<LOCAL[3]-size):
            return
        slots.append((x,y,size))
        yaw=rng.uniform(-180.,180.)
        place(obj,at(x,y,-.04),yaw,scale,limit=474.)
        radius=trees.RADII[obj]*scale
        solid.drum('Collision',x,y,-.071,radius,3.55*scale,n=8)
    for i,(x,y) in enumerate(((6.1,-1.5),(-6.7,-.94),(5.94,11.4),(-5.9,11.75),
                               (2.38,14.57),(-3.,14.5),(-8.,-8.),(9.,-7.52))):
        grove(x,y,i%3,.97+.027*i)
    for y in (-94,-79,-69,-58,-50,-37,-30,-23,-17,-10):
        for sign in (-1,1):
            x,_=street(y,sign*5.22)
            grove(x,y,rng.choice((0,1,2,3,4)),rng.uniform(.747,1.018))
    for _ in range(1745):
        if len(slots)>=251:
            break
        grove(rng.uniform(-57.,57.),rng.uniform(-96.,51.),
              rng.choice((0,0,1,1,2,2,2,3,4)),rng.uniform(.692,1.253))
    # Understorey clusters, not a billboard carpet. Share four plants with
    # individual cull radii kept shorter than the roof and tree distances.
    from grove_households import door_course
    errands=shp.MultiLineString([[h.local(u,v) for u,v in door_course(i)]
                                 for i,h in enumerate(HOMES)])
    spread=Counter()
    trunks=shp.STRtree([shp.Point(x,y) for x,y,_ in slots])
    for i in range(965):
        if i%2:
            y=rng.uniform(-96.,-.21)
            x,_=street(y,rng.choice((-1.,1.))*rng.uniform(3.3,10.5))
        else:
            x,y=rng.uniform(-53.,53.),rng.uniform(-94.,49.)
        for j in range(rng.randint(1,4)):
            u=x+rng.gauss(0,.872)
            v=y+rng.gauss(0,.871)
            q=shp.Point(u,v)
            if not (-57.7<u<57.7 and -97.<v<50.5):
                continue
            k=rng.choice((0,1,1,2,2,2,3))
            model=trees.UNDERGROWTH[k]
            scale=rng.uniform(.546,1.215)
            extent=trees.EXTENTS[model]*scale
            if (q.distance(occupied)<extent*.44 or q.distance(lines)<.84+extent*.72
                    or q.distance(road)<2.387+extent*.627
                    or trunks.query(q,predicate='dwithin',distance=.31).size):
                continue
            # Consume the angle before pruning. Clearing one porch should
            # leave every unaffected plant in the same place and orientation.
            yaw=rng.uniform(0.,360.)
            if q.distance(errands)<extent+.425:
                continue
            place(model,at(u,v,-.017),yaw,scale,limit=61. if k<2 else 44.)
            spread[model]+=1
    for f in (shell,solid):
        f.mesh.save(at=at(0.,0.))
    return dict(trees=len(slots),plants=dict(spread),graves=tombs)


def routes():
    # Standard navigated walk exercises transitions into the real step proxy.
    points=[]
    ys=(-92.,-79.,-69.,-58.,-48.,-39.,-29.,-20.,-12.,-5.,-.760)
    for i,y in enumerate(ys):
        x,_=street(y)
        dx=street(min(0.,y+8.))[0]-x
        head=90.-np.degrees(np.arctan2(dx,8.))
        points.append(stop('Lane%02d'%i,*at(x,y),1 if y<-8 else -5,float(head),
                           .504 if i else 2.21,not i))
    inspection('GroveWalk',points)
    def photo(label,x,y,height,pitch,yaw,lens=76,night=False,wait=1.72):
        return stop(label,*at(x,y,height-1.699),pitch,yaw,wait,True,night)+[lens]
    from grove_access import approach_views
    inspection('GroveFlight',[
        photo('District',-12.,-121.,37.,-17,84,68),
        photo('Lane',*street(-71.),2.65,-1,87),
        photo('Homes',*street(-40.),2.42,3,21),
        photo('Entrance',0.,-11.,1.71,6,90,67),
        photo('Cemetery',7.,9.,2.52,-4,19),
        photo('Dusk',*street(-21.),2.57,0,94,68,True,9.81),
        photo('Threshold',0.,-10.11,1.66,7,90,67,True),
        photo('StreetByNight',*street(-59.),2.11,1,81,73,True),
        photo('Aisle',-.76,20.,-4.88,-2,15,74,True),
        photo('Lanterns',7.,-.31,6.1,-9,-107,76,True),
        *approach_views(True),
        photo('Morning',*street(-87.),2.1,3,108,81,False,5.71),
        *approach_views(False)])
    pose=(street(-39.)[0],-39.,1.76,1.,-19.,72.)
    outside=(.14,-9.61,1.763,5.5,90.,71.)
    inspection('GroveHours',[photo(tag,*camera,night=dark,wait=delay)
        for tag,camera,dark,delay in (
            ('Open',pose,False,1.5),('GoingHome',pose,True,1.12),
            ('LastSteps',pose,True,2.03),('Shut',pose,True,4.06),
            ('Stairs',outside,True,2.45),('Breakout',outside,True,3.26),
            ('InTheLane',outside,True,4.01),
            ('Patrol',(*street(-60.),1.77,1.,82.,72.),True,6.82),
            ('Clear',outside,False,.94),('Return',pose,False,4.24),
            ('OpenAgain',pose,False,3.27))])


def build():
    import grove_houses, grove_floor, grove_crypt
    import landmark_sites
    if landmark_sites.conflicts(shp.box(*BOUNDS).exterior.coords,SHOULDER):
        raise ValueError('Mangana grove overlaps a site reservation')
    if not all(abs(street(t)[0]-grove_floor.centre(t))<1.e-6 for t in range(-98,1)):
        raise ValueError('Street and grove axes disagree')
    grove_floor.build(walks())
    grove_houses.build()
    grove_crypt.build(X,Y,Z)
    trees.build()
    import grove_households
    grove_households.build(HOMES,(X,Y,Z))
    report=garden(route_paths())
    import grove_access
    grove_access.build()
    import grove_banks
    grove_banks.build()
    routes()
    report.update(origin=(X,Y,Z),footprint=BOUNDS,stairs=grove_crypt.OPENING,
                  access=walks(),homes=[[q.x,q.y,q.yaw,q.kind] for q in HOMES])
    emit(OUT/'Grove.json',report)
    print('Mangana grove',len(HOMES),'houses',report['trees'],'trees',
          sum(report['plants'].values()),'plants',len(report['graves']),'stones')
