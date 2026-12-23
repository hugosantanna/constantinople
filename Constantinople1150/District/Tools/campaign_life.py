"""Street activity fitted to the six new work courts and the arena.

These are incidental fictional performances. They add no story states.
"""
from collections import Counter
from itertools import pairwise
from math import atan2, degrees, dist, ceil
from random import Random
import numpy as np
import shapely as shp
from shapely.geometry import LineString,Point,Polygon

from campaign_lanes import COURTS, PORT, DYES, CLOSE, paths, LANE
from campaign_connections import oil
from city_cast import DRILL,role
from district_land import ground_z
from ensemble import Roster
from mason import Frame
import stonework as sw

STALLS={
    PORT:('FH_Freight','AmbienceMarmara0','AmbienceHorn1','AmbienceHorn0','AmbienceMarmara1'),
    DYES:('FH_Baths','AmbienceMangana0','YardSetDrying','AmbienceMese0','AmbienceMangana1'),
    CLOSE:('FH_Chandler','AmbienceEast1','YardSetHerbs','AmbienceMangana1','YardSetTrellis')}
TRADES={PORT:('DockCooper','Seller','Potter','Clerk','BalePorter'),
        DYES:('Dyer','Spinner','Cloth','Gardener','Spice'),
        CLOSE:('Widow','Reader','Pilgrim','Ceramist','Cook')}


def sample(line,spacing=1.36):
    points=[]
    for a,b in pairwise(line):
        points.extend(np.linspace(a,b,ceil(dist(a,b)/spacing),endpoint=False))
    points.append(line[-1])
    return np.asarray(points,dtype=float)


def pedestrian(way):
    pts=sample(way)
    return [(float(x),float(y),float(z)) for (x,y),z in
            zip(pts,ground_z(*pts.T)+.016,strict=True)]


class Streets:
    def __init__(self,world,lots,areas):
        self.world=world
        self.lots=lots
        self.shell=Frame(sw.Piece('FH_CourtStones',df=False))
        self.solid=Frame(sw.Piece('FH_CourtBarriers','Proxy'))
        self.rng=Random(20662)
        self.models={row['key']:i for i,row in enumerate(world['people'])}
        self.visits=Roster()
        self.records=[]
        self.props=[]
        self.hinges=[]
        self.flames=[]
        self.occupied=[]
        self.busy=[]
        self.torches=[]
        self.areas=areas
        self.lines=[LineString(points) for rows in paths().values() for w,points in rows]
        self.roads=shp.union_all(self.lines)
        self.houses=shp.STRtree([h.envelope for h in lots])

    def add(self,key,kind,model,points,facing=None,sun=True,talk=False,
            clearance=.27,torch=False,practice=False):
        if torch:
            # The bakery appends a three-person work scene directly to the
            # roster. Equipment uses the runtime row, not the activity report.
            self.torches.append(len(self.visits.visits))
        a=self.rng
        mid=self.models[model] if isinstance(model,str) else model
        self.visits.add(mid,points,facing,talk,sun,a.uniform(.87,1.115),
                        a.random(),a.random(),1. if practice else a.uniform(.963,1.029),
                        .0 if practice else a.uniform(.0,3.7),clearance)
        if practice:
            role(self.visits,DRILL)
        self.records.append(dict(ward=key,task=kind,model=mid,points=points,day=sun,
                                 torch=torch,clearance=clearance))

    def prepare(self,name,f,ext):
        w,d=ext
        region=Polygon([f.pt(x*w*.5,y*d*.5,0.)[:2] for x,y in
                        ((-1,-1),(1,-1),(1,1),(-1,1))])
        if self.roads.distance(region)<2.35 or len(self.houses.query(region,predicate='intersects')):
            return None
        if any(region.distance(a)<.91 for a in self.occupied):
            return None
        vals=ground_z(*np.asarray(region.exterior.coords).T)
        if np.ptp(vals)>.59:
            return None
        h=float(max(vals))+.089
        f.z=h
        self.shell.sub(f.x,f.y,h,f.a).slab('Bedrock',0,0,0.,w,d,.78,.017,c=.775)
        self.occupied.append(region)
        return region

    def fit(self,key,court,index,name):
        x,y,width,depth=court
        for j in range(12):
            # Try successive corners with the public face looking inwards.
            side=(index+j)%4
            yaw=side*90.
            a=Frame(None,x,y,0.,yaw)
            w,d=(depth,width) if side%2 else (width,depth)
            u=(-1 if (j//4)%2 else 1)*(w*.5-3.66) if j<8 else 0.
            f=a.sub(u,-d*.5+2.14)
            region=self.prepare(name,f,(4.04,2.12))
            if region is None:
                continue
            self.props.append(dict(ward=key,model=name,at=[f.x,f.y,f.z,f.a]))
            sw.place(name,(f.x,f.y,f.z),f.a,limit=134.)
            seat=self.solid.sub(f.x,f.y,f.z,f.a)
            seat.slab('Collision',0.,0.,.01,4.04,2.12,.8)
            if name in ('YardSetDrying','YardSetTrellis','YardSetHerbs'):
                seat.box('Collision',0,0.,0.,3.65,.55,1.69)
            else:
                w=3.48 if name.startswith('FH_') else 2.36
                seat.box('Collision',0,0.,0.,w,1.14,1.19)
            if index>=4:
                return True
            for i in range(2 if index in (0,2) else 1):
                dx=-.47 if i==0 else .811
                xx,yy,_=f.pt(dx,1.77,0.)
                q=Point(xx,yy)
                if self.roads.distance(q)<1.92 or any(q.distance(r)<.62 for r in self.occupied):
                    continue
                self.busy.append(q)
                self.occupied.append(q.buffer(.67))
                model=TRADES[key][index] if i==0 else self.rng.randrange(66,len(self.models))
                self.add(key,'at stalls',model,[(xx,yy,float(ground_z(xx,yy))+.016)],
                         f.a+(-28. if i==0 and index in (0,2) else -133. if i else -95.),
                         sun=True,talk=index in (0,2))
            return True
        return False

    def squares(self):
        for key,courts in COURTS.items():
            for idx,c in enumerate(courts):
                for i,base in enumerate(STALLS[key]):
                    name=base if not idx or i==0 else STALLS[key][5-i]
                    if not self.fit(key,c,i,name) and i==0:
                        raise ValueError(f'No room for the {key} workshop at {c}')

    def lantern(self,x,y,angle):
        q=Point(x,y)
        if self.roads.distance(q)<1.97 or len(self.houses.query(q.buffer(.52),predicate='intersects')):
            return
        if any(q.distance(r)<.79 for r in self.occupied):
            return
        z=float(ground_z(x,y))+.027
        oil(x,y,z,angle,shadow=False)
        self.shell.sub(x,y,z).slab('Bedrock',0.,0.,.127,.472,.467,.435,.017,c=.74)
        self.solid.sub(x,y,z).box('Collision',0.,0.,-.15,.329,.336,3.183)
        self.occupied.append(q.buffer(.25))
        self.flames.append((x,y,z))

    def furnish(self):
        n=0
        for key,rows in paths().items():
            for i,(w,line) in enumerate(rows):
                lane=LineString(line)
                for s in np.arange(8.,lane.length-1.,21.4 if i<2 else 34.1):
                    pt=lane.interpolate(s)
                    near=lane.interpolate(s+.35)
                    a=degrees(atan2(near.y-pt.y,near.x-pt.x))
                    f=Frame(None,pt.x,pt.y,0.,a)
                    side=1 if n%2 else -1
                    self.lantern(*f.pt(0,side*(w/2+.774),0.)[:2],a+(180. if side>0 else 0.))
                    n+=1
        # Cluster tall dark trees along the cemetery lane. Leave both gates
        # and all views down the centre of the path unobstructed.
        for side in (-1.,1.):
            for j in range(9):
                y=-61.+j*3.61
                x=225.+side*(4.6+1.19*self.rng.random())+.6*np.sin(j)
                pt=Point(x,y)
                if pt.distance(self.roads)<2.01 or len(self.houses.query(pt.buffer(1.69),predicate='intersects')) or any(
                        pt.distance(r)<1.56 for r in self.occupied):
                    continue
                z=float(ground_z(x,y))
                sw.place('YardSetCypress',(x,y,z-.061),self.rng.uniform(-180,180),
                         self.rng.uniform(1.05,1.41),limit=444.)
                self.solid.drum('Collision',x,y,z-.14,.212,4.4,n=8)
                self.occupied.append(pt.buffer(.3))
        for h in self.lots:
            if h.ward!=CLOSE or not h.front:
                continue
            self.shutters(h)

    def shutters(self,h):
        from quarters_plan import DOORS
        # Outside the metal grills on the ground floor. Keep the hanging
        # leaves clear of each door and the counter on its other side.
        spare=[t for t in (-2.31,0.,2.31) if abs(t-DOORS[h.kind])>1.71]
        if not spare:
            return
        for u in spare:
            for s,hand in ((-1,'L'),(1,'R')):
                x,y,z=h.frame().pt(h.w*(u+s*.373),3.74*h.d,1.261)
                sw.place('FH_Shutter'+hand,(x,y,z),h.angle,(h.w*.633,1.,1.041),
                         limit=122.,static=False,style='HillShutter'+hand)
                self.hinges.append((x,y,z,s))

    def travel(self,key,line,model,guard=False,torch=False):
        pts=pedestrian(line)
        pts[0]=(*pts[0],self.rng.uniform(1.1,4.1))
        pts[-1]=(*pts[-1],self.rng.uniform(2.1,5.6))
        # Reverse the *actual* polyline. A chord on the return clips houses.
        self.add(key,'watch' if guard else 'errand',model,pts+pts[-2:0:-1],
                 sun=not guard,torch=torch,clearance=.276)

    def traffic(self):
        from city_cast import sidepath
        from shapely.ops import substring
        n=0
        for key,rows in paths().items():
            for i,(w,points) in enumerate(rows):
                for sign in (-1,1):
                    if sign<0 and i>2 and i%3:
                        continue
                    # Keep room for the visitor travelling down the middle.
                    path=LineString(sidepath(points,sign*min(1.19,w*.317)))
                    count=max(1,round(path.length/(31. if i<2 else 43.)))
                    for j in range(count):
                        a=path.length*j/count
                        b=path.length*(j+1)/count
                        if b-a<10.:
                            continue
                        sub=substring(path,a+2.84,b-2.84)
                        if sub.geom_type!='LineString' or sub.length<4. or any(
                            sub.distance(r)<.725 for r in self.occupied):
                            continue
                        if len(self.houses.query(sub.buffer(.88),predicate='intersects')):
                            continue
                        # The side lane meets the porters' crossing, then the quay.
                        # Turn short of the through traffic at both ends of the watch.
                        if key==PORT and points[-1]==(406.,-244.) and j==count-1:
                            sub=substring(sub,5.4,-1.2 if sign>0 else sub.length)
                        guard=(key!=CLOSE and n%6==1)
                        torch=guard and n%12==1
                        person='Clerk' if torch else 'GardenGuard' if guard else (
                            self.rng.choice(TRADES[key]) if n%3==1 else self.rng.randrange(66,len(self.models)))
                        pts=list(sub.coords)
                        if n%2:pts.reverse()
                        self.travel(key,pts,person,guard,torch)
                        n+=1

    def arena(self):
        # Two trainees share the measured drill from the palace yard.
        # The scene is outside both racing lines and off the main entry.
        from civic_drill import GAP,NAMES
        for i,key in enumerate(NAMES):
            self.add('Hippodrome','practice',key,[(-200.74+i*GAP,264.6,-.33)],
                     180.*i,practice=True)
        for j,(dx,dy) in enumerate(((-2.54,3.16),(-1.3,3.49),(.27,3.92),
                                    (1.57,3.68),(2.733,3.33),(-3.28,-1.62))):
            self.add('Hippodrome','watching',self.rng.randrange(66,len(self.models)),
                     [(-200.+dx,264.6+dy,-.33)],degrees(atan2(-dy,-dx)))
        for i,x in enumerate((-202.4,-157.6)):
            for j in range(6):
                y=289.+54.*j
                person='PalaceGuard' if j%3==0 else 'Clerk' if j==4 else self.rng.randrange(66,len(self.models))
                self.add('Hippodrome','rounds',person,[(x,y,-.33,4.),(x+.91,y+39.,-.33,3.4)],
                         sun=j%3!=0 and j!=4,torch=j==4,clearance=.65)
        for j,x in enumerate((-204.,-198.,-164.,-157.)):
            self.add('Hippodrome','bystander',self.rng.randrange(66,len(self.models)),
                     [(x,623.+j*2.54,-.33)],-71.-j*17.3)


def build(world,homes,areas):
    from campaign_crafts import make
    make()
    street=Streets(world,homes,areas)
    street.squares()
    street.furnish()
    from campaign_garden import build as garden
    garden(world,homes,areas,street)
    street.traffic()
    street.arena()
    import shore_fishing
    import monastery
    import mangana_home
    import shore_journey
    import monastery_supply
    shore_fishing.build(street)
    world['quayJourney']=shore_journey.build(street)
    world['monastery']=monastery.build(world,street)
    world['monastery']['service']=monastery_supply.build(street)
    mangana_home.build(mangana_home.site(),street)
    import quay_street
    world['harbourStreet']=quay_street.build(world,street)
    import fig_lane
    world['figCourt']=fig_lane.build(street)
    # Append before Activity.json and the fishing cast remap. Both the
    # inspection record and the packed roster then keep identical indices.
    import palace_life
    palace=palace_life.add(world,street.visits.visits,street.torches)
    street.records.extend(palace['residents'])
    # New workers follow the established household indices and precede
    # the single inspection export and final remap of the fishing cast.
    import boukoleon_supplies, east_water
    boukoleon_supplies.add(street)
    east_water.build(world,street)
    import east_gardens
    east_gardens.populate(world,street)
    street.shell.mesh.save()
    street.solid.mesh.save()
    counts=dict(day=len(street.records),night=sum(not r['day'] for r in street.records),
                wards=dict(Counter(r['ward'] for r in street.records)),shutters=len(street.hinges),
                oil=len(street.flames),stalls=len(street.props))
    sw.emit(sw.OUT/'Campaign'/'Activity.json',dict(summary=counts,stalls=street.props,
            lamps=street.flames,shutters=street.hinges,residents=street.records))
    print('Activity',counts)
    return street.visits.visits,street.torches
