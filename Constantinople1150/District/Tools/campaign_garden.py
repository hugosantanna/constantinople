"""Open the Mangana garden into the streets of First Hill.

The tree stands, public basin and paths are inventions. Psellos describes
landscaping and water, but does not give a plan for this fictional cemetery.
"""
from random import Random
import numpy as np
import shapely as shp
from shapely.geometry import box,Point,LineString

import stonework as sw
from campaign_connections import pair
from campaign_lanes import garden_lanes,GARDEN,WALK
from district_land import ground_z
from grove_site import BOUNDS
from grove_trees import TREES,UNDERGROWTH,RADII

SPRING=(201.,-64.)

def canopy():
    """Soft green ground on the map only where stands cross the old seam."""
    return [(156,-193),(163,-219),(192,-234),(210,-240),(246,-227),(268,-237),
            (294,-201),(282,-172),(299,-134),(288,-79),(274,-56),(244,-68),
            (213,-58),(199,-52),(159,-69),(140,-109),(154,-146),(147,-177)]

def water_court(p,q):
    """An octagonal phiale, green bronze spill lips and curved resting seats."""
    x,y=SPRING
    z=float(ground_z(x,y))+.045
    a,b=p.sub(x,y,z,19.),q.sub(x,y,z,19.)
    a.drum('Bedrock',0.,0.,-1.14,3.64,1.12,16,c=.774)
    a.drum('GroveWetFlags',0.,0.,-.18,3.552,.18,16,c=.836,b=.018)
    b.drum('Collision',0.,0.,-.95,3.59,.945,16)
    for i in range(16):
        f=a.sub(a=22.5*i)
        f.box('Limestone',0.,2.69,.004,.085,1.48,.012,c=.83)
        f.box('GroveVerdigris',0.,3.307,.017,.171,.171,.019,c=.949)
    # Mortared rim with a recessed water surface and a shallow upper bowl.
    a.lathe('Limestone',0,0,0,[(-.055,1.971),(.111,1.971),(.166,1.868),
            (.387,1.796),(.482,1.863),(.524,1.85),(.524,1.61),(.482,1.565),
            (.118,1.548)],8,.893,caps=False,smooth=False)
    a.drum('Water',0,0,.352,1.572,.055,8)
    b.drum('Collision',0,0,-.07,1.893,.594,8)
    for i in range(8):
        f=a.sub(a=i*45.)
        f.box('GreenSmalt',1.74,0.,.249,.146,.103,.092,.011,c=.854)
        f.box('GroveVerdigris',1.764,0.,.5,.189,.095,.036,.005,c=.97)
    a.lathe('GrovePaleStone',0.,0.,0.,[(.30,.36),(.476,.354),(.523,.269),
            (.953,.171),(1.059,.234),(1.12,.342),(1.31,.774),(1.439,.818),
            (1.487,.74),(1.471,.699),(1.262,.274)],24,.9,caps=False)
    a.ring('GroveVerdigris',0.,0.,1.36,.791,.038,32)
    a.drum('Water',0.,0.,1.371,.662,.039,28)
    b.drum('Collision',0.,0.,.45,.767,1.02,12)
    for i in range(4):
        f=a.sub(a=22.5+90*i)
        f.rod('GroveVerdigris',(.479,0,1.397),(.891,0,1.338),.069,c=.94,n=11)
        prev=(.89,0,1.34)
        for j in range(1,10):
            t=j/9.
            pos=(.89+.376*t,0.,1.34-.948*t*t)
            f.rod('Water',prev,pos,.032-.016*t,n=6)
            prev=pos
        for rad in (.108,.201):
            f.ring('Water',1.266,0,.408,rad,.005,19,4)
    for a0 in (190.,223.,256.,289.):
        # Leave the public street and the stairward path open.
        s,t=a.sub(a=a0),b.sub(a=a0)
        s.slab('GrovePaleStone',0.,2.86,.477,1.544,.593,.147,.021,c=.793)
        for dx in (-.517,.517):
            s.box('Rubble',dx,2.86,-.065,.195,.491,.419,.014,c=.701)
        t.box('Collision',0,2.86,-.05,1.54,.598,.53)

def stands(world,homes,areas,street,body):
    from campaign_blocks import clearances
    rng=Random(115038)
    # Avoid the original houses, registered features, player and NPC paths.
    bed=box(*BOUNDS)
    buffer=shp.union_all([clearances(world,garden=True).difference(bed.buffer(1.85)),
                    box(96.,-215.,166.,-192.),box(212.,-305.,240.,-220.),
                    box(92.,-120.,140.,102.),box(282.,-177.,315.,-169.),
                    Point(*SPRING).buffer(4.26),LineString(WALK).buffer(1.96),
                    LineString(GARDEN).buffer(1.72),*areas.values(),*street.occupied,
                    *[h.envelope for h in homes]])
    old=[Point(x,y) for k,x,y,*_ in world['actors']
         if 105<x<325 and -269<y<-29 and k in (*TREES,'FigBark','OrchardBark','GroveBeacon')]
    buffer=shp.union_all([buffer,*[t.buffer(2.47)for t in old]])
    # Discontinuous stands run onto the shoulders, across the old straight
    # edge of the forest floor. The gaps frame roofs rather than hide them.
    sites=[(174.,-229.,21.,9.),(196.,-237.,20.,15.),(254.,-230.,20.,11.),
           (289.,-205.,15.,26.),(292.,-151.,10.,17.),(288.,-116.,16.,21.),
           (289.,-86.,20.,19.),(269.,-63.,19.,10.),(195.,-59.,19.,9.),
           (159.,-72.,16.,18.),(153.,-110.,14.,25.),(158.,-142.,13.,13.),
           (158.,-178.,21.,16.)]
    inner=bed.buffer(-3.72)
    generate=[]
    for cx,cy,w,d in sites:
        for _ in range(296):
            u,v=rng.uniform(-1.,1.),rng.uniform(-1.,1.)
            if u*u+v*v<1.:
                generate.append((cx+u*w,cy+v*d))
    xy=np.asarray(generate)
    points=shp.points(xy)
    shp.prepare(inner)
    mask=~shp.contains(inner,points)
    xy=xy[mask]
    small=buffer.buffer(.55)
    large=buffer.buffer(2.14)
    shp.prepare(small)
    shp.prepare(large)
    xy=xy[~shp.contains_xy(small,*xy.T)]
    heavy=~shp.contains_xy(large,*xy.T)
    z=ground_z(*xy.T)
    slope=np.maximum.reduce([abs(ground_z(*(xy+delta).T)-z)
                              for delta in ((.4,0),(-.4,0),(0,.4),(0,-.4))])
    trees=[]
    foliage=0
    for i,(xx,yy) in enumerate(xy):
        x,y=float(xx),float(yy)
        if heavy[i] and slope[i]<.279 and all((x-u)**2+(y-v)**2>gap**2 for u,v,gap in trees):
            fruit=y< -219. or y> -64.
            kind=rng.choice(('Fig','Orchard',TREES[1]) if fruit else
                            ('Fig',*TREES[:3],*TREES[:3],*TREES[3:]))
            scale=rng.uniform(.67,1.03)
            yaw=rng.uniform(-180.,180.)
            pos=(x,y,float(z[i]-slope[i]-.038))
            for piece in ([kind] if kind in TREES else [kind+'Bark',kind+'Leaves']):
                sw.place(piece,pos,yaw,scale,limit=269.)
            radius=RADII.get(kind,.233)*scale
            body.drum('Collision',*pos,radius,3.29*scale,n=8)
            trees.append((x,y,rng.uniform(3.65,6.17)))
        elif slope[i]<.159 and rng.random()<.59:
            # Grass at the foot, low bramble and fern in shade.
            kind=rng.choice((*UNDERGROWTH,*UNDERGROWTH[1:3]))
            scale=rng.uniform(.73,1.31)
            sw.place(kind,(x,y,float(z[i]-.023-slope[i]*.42)),rng.uniform(-180.,180.),scale,limit=66.)
            foliage+=1
    return len(trees),foliage

def build(world,homes,areas,street):
    p,q=pair('GardenSpring')
    water_court(p,q)
    count,grass=stands(world,homes,areas,street,q)
    p.mesh.save()
    q.mesh.save()
    summary=dict(spring=SPRING,trees=count,shrubs=grass,
                 paths=[round(LineString(way).length,2)for width,way in garden_lanes()])
    sw.emit(sw.OUT/'Campaign'/'Garden.json',summary)
    print('Mangana garden',summary)
