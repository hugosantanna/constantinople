"""Mangana's inhabited approach. The lane is an invented, continuous walk.

The end of the seaward incline is skewed in plan. Its crossfall changes
with global X, so all four corners of the cut need individual heights.
"""
from math import atan2, degrees, dist
from itertools import pairwise

import monastery_fronts as homes
from monastery_craft import BRICK, WALL, STONE, TIMBER, PAVING, arch_bay, solid, pendant
from monastery_site import finish, pair, at, local, point, quay_bay
from monastery_terraces import GATE, low_wall

BAKERY=(-111.,106.,-90.)
# Each row runs north from the bakery. The gardener and widow live next door.
PLOTS=((-111.,94.,-90.,0),(-111.,81.,-90.,1),(-110.,69.5,-90.,3),
       (-93.1,105.8,90.,4),(-93.7,93.7,90.,2),(-92.8,81.9,90.,5),
       (-92.9,70.5,90.,0),(-123.,104.,-90.,5),(-123.,91.5,-90.,4))
LANE=(('Street',-102.,103.66),('Gardener',-102.,94.),('Widow',-102.,81.),
      ('Bend',-102.,72.),('Alley',-96.,62.4),('Outlook',-89.,59.76),
      ('Parapet',-65.,59.76),('Haunted',-42.,59.76),
      ('CourtTurn',-34.,59.76),('Gate',*GATE))
APRON=[(-127.4,114.),(-127.4,85.4),(-115.72,85.4),(-115.72,63.5),
       (-101.8,63.5),(-96.,57.96),(-30.89,57.96),(-30.89,61.56),
       (-87.87,61.56),(-87.87,114.)]


def sections():
    from shore_plan import ROAD
    a,b=ROAD[7:9]
    incline=(b[2]-a[2])/(b[0]-a[0])
    bay=quay_bay()
    def edge(u,v):
        return local(*bay.pt(u,v,incline*(bay.c*u-bay.s*v)))
    return [tuple(edge(u,v) for u in (-2.87,2.87)) for v in (.56,-.56)]+[
        ((-132.74,136.87,-1.58),(-127.42,138.65,-1.93)),
        ((-126.48,125.58,-.65),(-121.33,128.78,-.65)),
        ((-116.45,113.96,.003),(-109.8,113.96,.003))]


def causeway():
    # Fitted back into the open rail at road grade, with parapets stopping
    # before the inner market square. Use the same diagonal for art and body.
    p,q=pair('Causeway')
    spans=sections()
    for i,((a,b),(c,d)) in enumerate(pairwise(spans)):
        left=tuple((u+v)*.5 for u,v in zip(a,b))
        right=tuple((u+v)*.5 for u,v in zip(c,d))
        for tri in ((a,c,left),(left,c,right),(left,right,b),(b,right,d)):
            q.face('Collision',tri)
            p.face('Setts',[(x,y,z-(.004 if i==0 else .009)) for x,y,z in tri],.84)
        for side,(u,v) in enumerate(((a,c),(b,d))):
            def g(row,height):
                return row[0],row[1],row[2]+height
            wall=[g(u,-8.),g(v,-8.),v,u]
            if side:
                wall.reverse()
            p.face('TideRubble',wall,.82)
            q.face('Collision',wall)
            q.face('Collision',wall[::-1])
            if i==0:
                continue
            p.beam('TideLimestone',g(u,-.174),g(v,-.174),.53,.327,c=.76)
            p.beam(WALL,g(u,.41),g(v,.41),.465,.89,c=.85)
            p.beam('Blocks',g(u,.89),g(v,.89),.53,.122,c=.9)
            q.beam('Collision',g(u,.433),g(v,.433),.46,1.02)
            for end in (u,v) if i==3 else (u,):
                x,y,z=end
                p.box(BRICK,x,y,z-.37,.57,.57,1.38,.012,c=.77)
                p.slab(STONE,x,y,z+1.157,.653,.651,.143,.018)
    finish(p,q)
    return [tuple((a+b)*.5 for a,b in zip(u,v)) for u,v in spans]


def terrace(p,q):
    p.floorpoly('TideRubble',APRON,-.265,9.8,.83)
    p.floorpoly('Setts',APRON,-.021,.256,.786)
    q.floorpoly('Collision',APRON,0.,10.)
    # Flagstone borders at the battered edges of the carriageway.
    for s in (-1,1):
        for i in range(28):
            x,y=-102.+s*2.01,70.7+1.514*i
            p.slab('Blocks',x,y,-.008,.43,1.5,.102,.009,c=p.rng.uniform(.68,.87))
            p.slab('OldBrick',x+s*.367,y,-.013,.264,1.508,.115,c=.74)
        for i in range(44):
            x,y=-88.45+1.316*i,59.76+s*1.103
            p.slab('TideLimestone',x,y,-.009,1.305,.244,.127,.006,c=p.rng.uniform(.69,.88))
    # The long outside of the arcade is visible from the sea road.
    for j in range(9):
        x=-84.91+j*5.99
        g=p.sub(x,61.55)
        g.arch(BRICK,0,.029,-3.34,2.35,.238,.474,n=24,rise=2.117,c=.84)
        g.voussoirs('TideRubble',0,.13,-3.34,2.339,.16,.291,n=21,rise=2.085,
                    accent='TideLimestone',every=5,c=.88)
        for s in (-1,1):
            g.box(BRICK,s*2.589,.041,-8.,.493,.263,4.685,c=.789)
            g.slab('TideLimestone',s*2.588,.06,-3.257,.69,.376,.187,.012)
        g.slab('TideLimestone',0,.02,-.282,5.975,.28,.219,.013,c=.89)
    low_wall(p,q,-88.,-30.92,61.302,h=.94)
    low_wall(p.sub(-31.19,0,0,90),q.sub(-31.19,0,0,90),57.98,61.3,0.)
    low_wall(p.sub(-88.17,0,0,90),q.sub(-88.17,0,0,90),61.31,113.9,0.)
    # Keep the approach at grade with the open stable court.
    low_wall(p,q,-109.79,-108.28,113.68)
    low_wall(p,q,-94.11,-87.94,113.68)
    low_wall(p,q,-127.36,-116.47,113.68)
    # Between the linen house and the cooper a second lane now meets
    # the hill. Keep both ends of the parapet and protect the descent.
    from fig_plan import LAND,FOOT,DROP,SIDE
    from monastery_craft import stairs
    for start,end in ((86.,SIDE-1.64),(SIDE+1.64,113.62)):
        low_wall(p.sub(-127.,0.,0.,90.),q.sub(-127.,0.,0.,90.),start,end,0.)
    stairs(p.sub(FOOT,SIDE,-DROP,-90.),q.sub(FOOT,SIDE,-DROP,-90.),
           3.08,DROP,LAND-FOOT,7,'TideLimestone')
    for sign in (-1,1):
        y=SIDE+sign*1.532
        profile=[(FOOT,-DROP-.343),(LAND,-DROP-.343),(LAND,.665),(FOOT,.665-DROP)]
        p.profile('TideRubble',profile,y,.261,.816)
        q.profile('Collision',profile,y,.262)
        p.beam('TideLimestone',(FOOT,y,.657-DROP),(LAND,y,.657),.361,.117,.878)
    low_wall(p,q,-127.33,-115.4,85.74)
    low_wall(p,q,-115.64,-101.85,63.86)
    # Protect the lip of the short outer bend without blocking the alley.
    for a,b in [((-101.85,63.86),(-95.89,58.34)),((-95.89,58.34),(-89.8,58.34))]:
        angle=degrees(atan2(b[1]-a[1],b[0]-a[0]))
        low_wall(p.sub(*a,0.,angle),q.sub(*a,0.,angle),0.,dist(a,b),0.)


def porters_arch(p,q):
    g=p.sub(*GATE)
    b=q.sub(*GATE)
    for s in (-1,1):
        x=2.67*s
        solid(g,b,WALL,x,-.354,-.19,.872,1.38,5.32,.019,c=.9)
        for i in range(5):
            g.box(BRICK,x,-.352,.57+.486*i,.897,1.419,.14,.009,c=.82)
        g.slab(STONE,x,-.354,2.831,1.063,1.57,.172,.012)
        g.slab(STONE,x,-.354,.391,1.09,1.596,.425,.011)
    arch_bay(g.sub(y=-.354),b.sub(y=-.354),4.468,1.38,2.83,5.13,1.778,m=WALL,trim=BRICK)
    for j,m in enumerate(('Blocks',BRICK,'TideLimestone')):
        g.slab(m,0,-.354,5.226+j*.103,6.43+j*.15,1.62+j*.173,.114,.008)
    for i in range(7):
        g.beam(TIMBER,(-3.15+i*1.05,-1.61,5.23),(-3.15+i*1.05,.88,5.23),.101,.162)
    pendant(g,0,-.347,3.14,4.627,1.22,179,594)


def build():
    p,q=pair('Lane')
    terrace(p,q)
    porters_arch(p,q)
    types=homes.register()
    for x,y,yaw,k in PLOTS:
        f=p.sub(x,y,0.,yaw)
        entry=types[k]
        for key in ('shell','body','details'):
            at(f,entry[key],limit=homes.DETAIL_LIMIT if key=='details' else 0.)
        at(f,entry['door'],*homes.HINGE,static=False,style='AbbeyLatch')
    finish(p,q)
    approach=causeway()
    return dict(landing=[point(*row) for row in approach],
                plots=[dict(plan=[point(*p.sub(x,y,0.,yaw).pt(u,v,0.)) for u,v in
                                  ((-4.5,-3.5),(4.5,-3.5),(4.5,3.5),(-4.5,3.5))],
                            front=homes.FRONTS[k].name) for x,y,yaw,k in PLOTS])
