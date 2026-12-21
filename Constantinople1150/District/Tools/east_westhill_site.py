"""Three workshop terraces on the open slope beside the Hippodrome.

First Hill district metres. The same landings set every stair and walk.
Every path between landings is supported by a continuous solid ramp.
"""
from math import atan2, ceil, cos, degrees, hypot
import numpy as np

import district_land as land
from palace_mason import pair

UPPER = -.50
PRESS = -5.82
BREAD = -7.43
COOPER = -9.31
CLOTH = -11.10

# (left, right, north, south, finished floor, open lengths along each edge).
# An omitted edge is flush with the hillside or a building and needs no guard.
YARDS = [
    (-114., -92., 484., 556., UPPER,
     dict(s=[(-98.52,-94.68)], e=[(539.08,542.92)], n=[(-114.,-96.61)])),
    (-76., -58., 522., 550., PRESS,
     dict(s=[], w=[(539.08,542.92)], e=[(539.08,542.92)], n=[(-76.,-62.)])),
    (-53., -36., 522., 550., BREAD,
     dict(s=[(-44.92,-41.08)], w=[(539.08,542.92)], e=[], n=[(-53.,-38.)])),
    (-100., -83., 600., 625., COOPER,
     dict(n=[(-100.,-94.68)], w=[(600.,604.)], s=[], e=[(615.08,618.92)])),
    (-77., -48., 600., 625., CLOTH,
     dict(n=[(-77.,-58.)], w=[(615.08,618.92)], s=[(-75.42,-71.58)],
          e=[(615.,619.)])),
    (-48., -42., 615., 619., CLOTH, dict(n=[(-45.92,-42.)], e=[], s=[])),
]

# Main flight, crosscut, private descent and return from the vineyard.
STAIRS = dict(
    gate=[(-98.5,481.,-.795),(-98.5,484.,UPPER)],
    long=[(-96.6,y,z) for y,z in (
        (556.,UPPER),(565.,UPPER),(571.,-1.67),(573.,-1.67),
        (580.,-4.23),(582.,-4.23),(591.,-7.51),(593.,-7.51),(600.,COOPER))],
    press=[(-92.,541.,UPPER),(-84.8,541.,-3.16),(-83.2,541.,-3.16),(-76.,541.,PRESS)],
    bread=[(-58.,541.,PRESS),(-53.,541.,BREAD)],
    vineyard=[(-43.,550.,BREAD),(-43.,561.,-10.402)],
    returnSteps=[(-44.,603.,-13.243),(-44.,609.,-12.035),
                 (-44.,610.6,-12.035),(-44.,615.,CLOTH)],
    rope=[(-83.,617.,COOPER),(-77.,617.,CLOTH)],
    towardsSea=[(-73.5,625.,CLOTH),(-73.5,637.,-14.41)],
)
TRAILS = dict(
    grove=[(-89.482,449.445),(-92.9,450.71),(-97.,453.),(-101.4,462.),
           (-101.,471.),(-98.5,478.),(-98.5,481.)],
    vines=[(-43.,561.),(-43.,562.1),(-40.,572.),(-40.,581.),(-44.,592.),(-44.,603.)],
    road=[(-73.5,637.),(-73.5,639.),(-79.,652.),(-81.5,666.),(-79.,679.),(-78.,692.15)],
)


def trace(key):
    """Keep the inherited relief right up to each solid nosing."""
    points = TRAILS[key]
    xy = []
    for a,b in zip(points,points[1:]):
        length = hypot(a[0]-b[0],a[1]-b[1])
        xy.extend(np.linspace(a,b,ceil(length/.61),endpoint=False))
    xy = np.array(xy+[points[-1]])
    return np.column_stack((xy,land.ground_z(*xy.T)))


def trail_line(key):
    xyz = trace(key)
    if key=='road':
        # Street 638 already supplies its own supporting pavement.
        xyz[-4:,2] += .046
    return [tuple(row) for row in np.vstack((xyz[0:-1:4],xyz[-1]))]


def paths(p):
    """Compacted grit in the cart rut. Edge gravel disappears into the turf."""
    for key in TRAILS:
        points = trace(key)[:,:2]
        axis = np.gradient(points,axis=0)
        axis /= np.hypot(*axis.T)[:,None]
        normal = axis[:,::-1]*(-1.,1.)
        stripe = np.array([-2.06,-1.56,-1.33,-.85,.85,1.33,1.56,2.06])
        taper = .976+np.sin(np.arange(len(points))*.23)[:,None,None]*.044
        xy = points[:,None,:]+normal[:,None,:]*stripe[None,:,None]*taper
        z = land.ground_z(*xy.transpose(2,0,1))
        z += np.array([-.048,.016,.029,.034,.034,.029,.016,-.048])
        if key=='road':
            z[-7:] -= np.linspace(0.,.083,7)[:,None]
        if key=='grove':
            z[:4] -= np.linspace(.037,0.,4)[:,None]
        pts = np.dstack((xy,z))
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            for j in range(len(stripe)-1):
                mat = 'GroveCartGrit' if 1<j<5 else 'GroveLeafVerge'
                shade = (.68,.85,.976,.868,.959,.832,.725)[j]
                p.face(mat,[a[j],b[j],b[j+1],a[j+1]],shade+.028*cos(i*.31))


def coping(p,q,a,b,z):
    """Low reclaimed coping broken by wider packing stones at the joints."""
    x,y = a
    length = hypot(b[0]-x,b[1]-y)
    ang = degrees(atan2(b[1]-y,b[0]-x))
    f,t = p.sub(x,y,z,ang),q.sub(x,y,z,ang)
    f.box('Rubble',length/2,0,-.04,length,.39,.648,c=.858)
    f.box('PaleBrick',length/2,0,.117,length,.412,.119,c=.842)
    t.box('Collision',length/2,0,-.04,length,.461,.789)
    n = max(1,round(length/2.28))
    step = length/n
    for i in range(n):
        f.box('Limestone',(i+.5)*step,0,.608,step-.014,.465,.138,c=f.rng.uniform(.701,.977))
        if i%2==1:
            f.box('Blocks',i*step,0,.31,.215,.448,.538,c=.841)


def edge(p,q,left,right,top,bottom,z,guards):
    """Deliveries enter at real breaks in each revetment."""
    for side,gaps in guards.items():
        ends = [left,right] if side in 'ns' else [top,bottom]
        points = [ends[0],*(v for gap in gaps for v in gap),ends[1]]
        assert sorted(points)==points
        for a,b in zip(points[::2],points[1::2]):
            if b-a<.2:
                continue
            if side in 'ns':
                y = top+.245 if side=='n' else bottom-.245
                coping(p,q,(a,y),(b,y),z)
            else:
                x = left+.245 if side=='w' else right-.245
                coping(p,q,(x,a),(x,b),z)


def terrace(p,q,left,right,north,south,z,guards):
    x,y = (left+right)/2,(north+south)/2
    w,d = right-left,south-north
    grade = land.ground_z(*np.meshgrid(np.linspace(left,right,5),np.linspace(north,south,8)))
    base = float(grade.min())-.39
    assert z>grade.max()+.063
    q.slab('Collision',x,y,z,w,d,z-base)
    p.slab('Rubble',x,y,z-.175,w-.014,d-.014,z-base-.175,c=.803)
    p.slab('Setts',x,y,z,w,d,.18,c=.841)
    p.slab('OldBrick',x,y,z-.245,w+.04,d+.04,.217,c=.812)
    p.slab('Blocks',x,y,z-.457,w+.112,d+.112,.194,c=.909)
    for j,(side,u,v,width,angle) in enumerate((
             ('n',x,north,w,180.),('s',x,south,w,0.),
             ('w',left,y,d,90.),('e',right,y,d,-90.))):
        if side not in guards:
            continue
        f = p.sub(u,v,z,angle)
        n = max(1,round(width/3.93))
        for i in range(n):
            a = (i+.5)*width/n-width/2
            h = z-float(land.ground_z(*f.pt(a,0,0)[:2]))
            c = a+width/n/2
            if h<1.24 or any(l-.7<(v-a if side=='e' else v+a if side=='w'
                                   else u+a if side=='s' else u-a)<r+.7 for l,r in guards[side]):
                continue
            if i<n-1:
                f.box('Blocks',c,.031,base-z,.37,.177,z-base-.627,c=.717)
            f.box('OldBrick',a,.007,-1.14,width/n-.093,.041,.174,c=.864)
            f.box('Blackware',a,.028,-.929,.262,.052,.204,c=.513)
            f.box('Limestone',a,.073,-.992,.43,.302,.085,c=.73)
    edge(p,q,left,right,north,south,z,guards)


def flight(p,q,a,b,rails):
    """Descending stone steps. The proxy follows the tread centre heights."""
    x,y,h = a
    u,v,z = b
    length = hypot(u-x,v-y)
    rise = h-z
    assert rise>=0.
    ang = degrees(atan2(x-u,v-y))
    f = p.sub(x,y,h,ang)
    # A profile is extruded along Y. Rotating it turns local X down the stair.
    t = q.sub(x,y,h,ang+90.)
    width = 3.84
    base = -rise-2.97
    t.profile('Collision',[(0,base),(length,base),(length,-rise),(0.,0.)],0,width)
    n = max(1,ceil(rise/.171))
    depth = length/n
    assert depth>.284
    for i in range(n):
        y1 = (i+.5)*depth
        top = -rise*(i+.5)/n
        f.box('Rubble',0,y1,base,width-.026,depth,top-base-.133,c=.748)
        f.slab('Limestone' if rise else 'Flags',0,y1,top,width,depth,.14,c=f.rng.uniform(.702,.923))
        if rise:
            f.slab('Blocks',0,y1+depth/2-.043,top+.003,width-.031,.103,.073,c=.91)
    if not rails:
        return
    intervals = ceil(length/2.21)
    for side in (-1,1):
        x = (width/2-.086)*side
        t.profile('Collision',[(0,-.14),(length,-rise-.14),
                                (length,.98-rise),(0,.98)],-x,.146)
        for level,m,w,d in ((.034,'Blocks',.215,.226),(.93,'Cedar',.108,.115)):
            f.beam(m,(x,0,level),(x,length,level-rise),w,d,c=.802)
        for j in range(intervals):
            y1 = .065+(length-.13)*j/intervals
            top = -rise*y1/length
            f.box('Wood',x,y1,top-.069,.142,.142,1.141,c=.739,grain=3)
            f.box('DullIron',x,y1,top+.794,.152,.152,.073,c=.887)
        if rise:
            f.box('Wood',x,length-.073,-rise-.069,.142,.142,1.141,c=.724,grain=3)


def channel(t,length,width):
    """Worn cart lane with a stone gutter and interrupted cross drains."""
    t.slab('Flags',length/2,0,.012,length,width,.049,c=.806)
    y = width/2+.147
    t.slab('GroveWetFlags',length/2,y,.019,length,.217,.057,c=.591)
    for i in (-1,1):
        t.slab('Blocks',length/2,y+i*.129,.027,length,.052,.068,c=.611)
    for j in range(1,ceil(length/6.31)):
        x = length*j/ceil(length/6.31)
        t.slab('Blackware',x,y,.023,.446,.22,.022,c=.557)
        for i in range(4):
            t.slab('Iron',x+(i-1.5)*.098,y,.031,.042,.249,.036,c=.724)
    # Repairs to the unchannelled edge run into the older field of setts.
    n = ceil(length/.971)
    for j in range(n):
        w = t.rng.uniform(.313,.937)
        if j%11 in (3,9):
            continue
        t.slab('Blocks' if j%5!=3 else 'HearthFlag',(j+.5)*length/n,
               -.48*width-.179,.019,length/n-.019,w,.039,c=t.rng.uniform(.56,.887))


def paving(p,shops):
    channel(p.sub(-98.486,484.,UPPER,90.),72.,3.17)
    channel(p.sub(-76.,541.,PRESS),18.,3.81)
    channel(p.sub(-53.,541.,BREAD),17.,3.81)
    channel(p.sub(-100.,617.,COOPER),17.,3.31)
    channel(p.sub(-77.,617.,CLOTH),35.,3.31)
    # Different lengths of reclaimed slab form an apron under each awning.
    for lot in shops:
        t = p.sub(*lot.at)
        n = ceil(lot.width/1.33)
        for j in range(n):
            width = lot.width/n
            depth = t.rng.uniform(2.877,3.329)
            x = (j-(n-1)/2)*width
            t.slab('HearthFlag',x,depth/2,.014,width-.016,depth,.047,c=t.rng.uniform(.73,.923))
            t.slab('Limestone',x,depth-.081,.021,width-.016,.176,.029,c=t.rng.uniform(.79,.891))


def pave(shops):
    with pair('WestHillTerraces') as (p,q):
        for yard in YARDS:
            terrace(p,q,*yard)
        paving(p,shops)
    with pair('WestHillWays') as (p,q):
        paths(p)
        for key,line in STAIRS.items():
            for a,b in zip(line,line[1:]):
                top,bottom = (b,a) if b[2]>a[2] else (a,b)
                flight(p,q,top,bottom,key!='gate')
