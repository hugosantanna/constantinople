"""Partial lane walls and pocket gardens on the back and flank of a lot."""
from collections import defaultdict
from math import sin,cos

import shapely as sh
from shapely.geometry import Polygon,Point,LineString

from east_households_courts import POSTS, TREES
from east_households_plan import datum, SITES
from east_households_gardens import grade
from east_households_rooms import kit,save
from mason import Frame
from quarters_yards import crown, leaf, pannier, jar


def outline(f,u,v):
    return Polygon([f.pt(x*u,y*v,0.)[:2] for x,y in
                    ((-1,-1),(1,-1),(1,1),(-1,1))])


def pockets(world,lots,lanes):
    # Restrict each little return to a neighbouring lot in the study.
    # Avoid the through routes, inherited equipment and every house.
    area = sh.union_all(lanes.plots).convex_hull
    protected = [*lanes.plots,lanes.old,lanes.added,lanes.walk]
    for r in world['actors']:
        if r[0].startswith(('YardSet','AmbienceEast')):
            name,x,y,z,yaw,sx,sy,*_ = r
            if 138.<x<401. and 265.<y<662.:
                (u,v,_),(a,b,_)=world['meshes'][name]['bbox']
                protected.append(outline(Frame(None,x,y,z,yaw),max(a,-u)*sx,max(b,-v)*sy))
    protected += [Point(x,y).buffer(.58) for x,y,_ in POSTS+TREES]
    protected += [Point(x,y).buffer(r) for (x,y,_),r in
                  zip(SITES.values(),(4.42,8.22,11.95,5.31,5.49),strict=True)]
    protected += [LineString([a.at()[:2],a.at(y=3.4)[:2]]).buffer(1.56) for a in lanes.homes[:96]]
    tree = sh.STRtree(protected)
    taken=[]
    blocks=defaultdict(list)
    for i,v in enumerate(lots[:96]):
        if i in (77,78):
            continue
        x,y,z,yaw,*_=v['pose']
        g=Frame(None,x,y,z,yaw)
        a=lanes.homes[i]
        side=1 if v['seed']%2 else -1
        options=[g.sub(u,-a.depth*.5-2.37,a=180.)
                 for u in (.0,side*1.914,-side*2.096)]
        for sign in (side,-side):
            options.append(g.sub(sign*(a.width*.5+2.554),0.,a=-90.*sign))
        for f in options:
            pad=outline(f,2.141,1.051)
            x0,y0,*_=pad.bounds
            if not area.contains(pad) or x0<=(232. if y0<535. else 201. if y0<573. else 141.):
                continue
            if len(tree.query(pad.buffer(.632,quad_segs=2),predicate='intersects')):
                continue
            if any(pad.distance(t)<1.171 for t in taken):
                continue
            taken.append(pad)
            x,y=f.x,f.y
            blocks[int((y-246.)//94.)].append((i,x,y,datum(x,y),f.a,v['seed']%6))
            break
    return blocks


def return_wall(p,q,b,k):
    # The rail stands in the earth. Dark joints, occasional cut blocks and
    # individually pitched caps avoid a single unbroken limestone strip.
    fence=k in (2,5)
    h=.472 if fence else .69+.093*(k%4)
    p.box('Rubble',0.,0.,-.791,3.772,.352,h+.769,c=.763)
    for j in range(6):
        x=.623*(j-2.5)
        p.box('PaleBrick' if j==k else 'Blocks',x,0.,h-.031,.609,.421,.115,.009,
              c=.747+.043*cos(j))
    b.box('Collision',0.,0.,-.76,3.741,.401,h+.834)
    if fence:
        for j in range(3):
            x=1.744*(j-1)
            p.box('Cedar',x,0.,h+.039,.136,.148,1.419,.008,c=.798,grain=3)
            b.box('Collision',x,0.,h,.142,.158,1.458)
        for j in range(3):
            p.box('WardEastTimber',0.,.036,h+.472+.404*j,3.782,.103,.081,c=.761,grain=1)
        b.box('Collision',0.,0.,h+.407,3.742,.127,.916)
        for j in range(11):
            x=.32*(j-5)
            q.beam('Cedar',(x-.291,.101,h+.392),(x+.29,.101,h+1.308),.033,.03,c=.752)
            q.beam('WardEastTimber',(x+.293,.136,h+.394),(x-.276,.136,h+1.317),.031,.028,c=.72)
        for j in range(29):
            leaf(q,-1.625+.116*j,.139,h+.418+.629*sin(j*.544)**2,.222,.39,j*2.39)
    if k in (0,3,5):
        x=-.661 if k==3 else .761
        z=grade(p,x,-.686)
        crown(p.sub(x,-.686,z),5.881 if k==3 else 4.034,.729 if k==3 else 1.239,k==3)
        b.drum('Collision',x,-.686,z-.137,.126,2.742,n=7)
    if k in (1,4):
        for j in (-1,1):
            x=.956*j
            z=grade(p,x,.584)
            if k==1:
                pannier(q.sub(x,.562,z+.04,k=1.213),j>0)
                b.drum('Collision',x,.562,z-.087,.342,.468,n=7)
            else:
                jar(q.sub(x,.562,z+.061,24.*j))
                b.drum('Collision',x,.562,z-.087,.23,.897,n=7)
    else:
        for j in range(14):
            x=.23*(j-6.5)
            leaf(q,x,.319,grade(q,x,.319),.218,.404+.114*cos(j),j*2.394,
                 'Garden_shrub_sorrel_01')


def build(world,lots,lanes):
    blocks=pockets(world,lots,lanes)
    for n,rows in blocks.items():
        parts=kit('FH_EastReturns'+str(n))
        for _,x,y,z,a,k in rows:
            return_wall(*(f.sub(x,y,z,a) for f in parts),k)
        save(*parts)
    return [r for rows in blocks.values() for r in rows]
