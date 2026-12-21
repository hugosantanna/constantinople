"""Drape the lane and verge on the exact first-hill terrain triangles."""
from math import atan2,ceil,cos,degrees,hypot,radians,sin
from random import Random

import shapely as shp

from district_land import eastern_grid
from fig_plan import HOUSES,CROSS,UPHILL,EAST,SPURS,TREES,VINES,WELL,ground
from mason import triangulate
import stonework as sw


def paths():
    strands=[(2.41,CROSS),(2.48,UPHILL),(1.98,EAST)]
    strands.extend((1.64,s) for s in SPURS)
    lane=[shp.LineString(s).buffer(w*.5,quad_segs=5) for w,s in strands]
    # The shop forecourts are worn earth, all the way to the stairs.
    for h in HOUSES:
        f=h.frame()
        apron=shp.LineString([f.pt(sign*(h.width*.5-.981),1.036,0.)[:2] for sign in (-1,1)])
        lane.append(apron.buffer(1.208,quad_segs=5))
    lane.extend([shp.Point(*WELL).buffer(3.317,quad_segs=9),
                 shp.Point(*VINES).buffer(3.305,quad_segs=8)])
    return shp.union_all(lane).buffer(.47,quad_segs=3).buffer(-.47,quad_segs=3).simplify(.057)


def drape(p,shape,m,bias,shade):
    # Intersect the path network and each of the two *actual* triangles
    # of every touched grid cell. Junctions share edges. No flat decals
    # above an incline and no extra proxy to snag a walker or the camera.
    x,y,_=eastern_grid()
    left,bottom,right,top=shape.bounds
    for a,c in zip(x,x[1:]):
        if c<=left or a>=right:continue
        for b,d in zip(y,y[1:]):
            if d<=bottom or b>=top:continue
            for pts in (((a,b),(c,b),(a,d)),((c,b),(c,d),(a,d))):
                part=shp.Polygon(pts).intersection(shape)
                for ring in shp.get_parts(part):
                    if ring.area<.0001:continue
                    assert not ring.interiors
                    xy=tuple(ring.exterior.coords)[:-1]
                    xyz=[(u,v,ground(u,v)+bias) for u,v in xy]
                    for i,j,k in triangulate(xy):
                        p.face(m,[xyz[i],xyz[j],xyz[k]],shade)


def kerb(p,q,b,line,h):
    for (x0,y0),(x1,y1) in zip(line,line[1:]):
        dx,dy=x1-x0,y1-y0
        d=hypot(dx,dy)
        rot=degrees(atan2(dy,dx))
        a=p.sub(x0,y0,0.,rot)
        t=b.sub(x0,y0,0.,rot)
        n=ceil(d/1.1)
        for j in range(n):
            x=d*j/n
            l=d*(j+1)/n
            v=ground(*a.pt(x,0.,0.)[:2])+h
            w=ground(*a.pt(l,0.,0.)[:2])+h
            edge=[(x,v-h-.263),(l,w-h-.263),(l,w),(x,v)]
            a.profile('Rubble',edge,0.,.257,c=.712+.14*a.rng.random())
            t.profile('Collision',edge,0.,.259)
            a.beam('Blocks',(x+.006,0.,v),(l-.006,0.,w),.337,.089,c=.696+.14*a.rng.random())
        for i in (0.,d):
            u,v=a.pt(i,0.,0.)[:2]
            q.box('Rubble',u,v,ground(u,v)-.126,.351,.337,h+.231,.017,c=.817)


def orchard(p,q,b):
    rng=Random(1150271)
    network=paths()
    # Keep the shoulder at its original grade, with the same grit and UV
    # phase as the walk. The site-scale sediment follows both faces and
    # the adjoining soil instead of outlining the paths in flat red clay.
    drape(p,network.buffer(.16,quad_segs=3).difference(network),'GroveCartGrit',.014,.815)
    drape(p,network,'GroveCartGrit',.014,.815)
    guards=shp.union_all([network,*(shp.Polygon(h.plan()) for h in HOUSES)])
    for x,y,key,k in TREES:
        yaw=rng.uniform(-180.,180.)
        z=min(ground(x+.484*k,y),ground(x,y))-.093*k
        if key in ('Orchard','Fig'):
            for part in ('Bark','Leaves'):
                sw.place(key+part,(x,y,z),yaw,k,limit=188.)
        else:
            sw.place(key,(x,y,z),yaw,k,limit=266.)
        # Non-solid leaves, solid trunks. Narrow proxy follows the stem.
        b.drum('Collision',x,y,z,.155*k,1.92*k,n=9)
        for j in range(7):
            r=rng.uniform(.39,1.81)
            a=radians(yaw+j*137.)
            u,v=x+r*cos(a),y+r*sin(a)
            if guards.distance(shp.Point(u,v))<.367:continue
            scale=rng.uniform(.642,1.01)
            weed=rng.choice(('GroveGrass','GroveGrass','GroveFern','GroveRush'))
            sw.place(weed,(u,v,ground(u+.28*scale,v)-.027),yaw+j*51.,scale,limit=63.)
        for i in range(3):
            # Rough stones set round the uphill roots.
            g=q.sub(x,y,z+.032,a=12.+i*47.)
            g.round('Rubble',-.385,.172,.035,.241,.296,n=7,c=.713+.076*i)
    # Low retaining walls never close the garden or the two entries.
    for run,h in (
            (((269.91,-391.29),(269.56,-386.82),(274.18,-385.68)),.679),
            (((272.92,-381.73),(269.11,-376.88),(265.5,-373.93)),.55),
            (((262.32,-370.56),(257.21,-364.53),(251.31,-363.12)),.78),
            (((249.58,-371.94),(249.79,-366.32)),.545),
            (((212.14,-360.71),(222.65,-357.39),(234.08,-354.88)),.678),
            (((211.27,-383.82),(216.17,-384.97)),.86)):
        kerb(p,q,b,run,h)


def beds(p,q,b):
    # Narrow kitchen plots along the contour. Each tray is level.
    for j,(x,y,l) in enumerate((
            (247.35,-372.16,3.83),(245.84,-372.23,3.77),
            (239.18,-376.73,1.94),(237.68,-376.81,2.17),
            (263.62,-383.35,2.32),(260.04,-386.44,2.33),
            (219.74,-368.11,3.12),(221.04,-368.11,3.36))):
        z=max(ground(x-.59,y+t*l*.5) for t in (-1.,0.,1.))+.114
        f=p.sub(x,y,z)
        b.box('Collision',x,y,z-.597,1.182,l,.617)
        f.slab('ClayLoam',0.,0.,0.,1.084,l-.063,.412,c=.638)
        for s in (-1,1):
            f.box('Rubble',.544*s,0.,-.495,.104,l,.542,.007,.751)
            f.box('Cedar',0.,s*(l*.5-.048),-.449,1.016,.101,.501,.008,.747,grain=1)
        count=round(l/.367)
        for i in range(count):
            for v in (-1.,1.):
                u=v*(.217+.035*p.rng.random())
                at=(l-.226)*((i+.5)/count-.5)
                f.instance('Herb'+str((i+j)%4),u,at,-.008,i*57.+v*78.,
                           k=p.rng.uniform(.965,1.541),limit=45.)
