"""Damaged gallery east of the Augusteus. Daphne study D–01 in game metres.

The stone and bronze mechanism, service stair and packing case are inventions.
The visitor enters through the small gate at the east. Historically uncertain
room identifications and the full condition proposal are in Docs/UpperPalace.md.
"""
from math import sin,cos,pi

import stonework as sw
from mason import Frame
from palace_mason import pair, wall, floor, frame, shaft, flight, rail, foliage, lantern
from palace_stoa import band

LEVEL=-.76
PLATE=(-37.45,341.,LEVEL)
GRILLE=(-24.,347.,LEVEL)
RAISED=4.806


def breach(p,q,x,y,length,depth,h,gaps,a=0,m='DaphnePlaster',base=-.52):
    """Runs of a wall with clear square lights and integral loaded lintels.
    Coordinates of openings are relative to the centre along local X.
    """
    f,b=p.sub(x,y,0,a),q.sub(x,y,0,a)
    start=-length/2
    for u,w,height in sorted(gaps)+[(length/2,0.,0.)]:
        edge=u-w*.5
        assert edge>=start-.001 and height<h
        if edge>start+.002:
            centre=(start+edge)*.5
            wall(f,b,centre,0,edge-start,depth,h,m=m,base=base)
        if w:
            f.box(m,u,0,height,w+.034,depth-.002,h-height,c=.855)
            b.box('Collision',u,0,height,w+.021,depth,h-height)
            # The inner marble faces stand 10 mm proud of the masonry.
            # Keep the wall cuts, collisions and grille guides at full size.
            reveal=.010
            frame(f,u,0,.0,w-2*reveal,height-reveal,thick=depth+.151)
            if h>height+1.608:
                r=w*.52+.115
                f.arch('ArchBrick',u,0,height+.24,r,depth+.08,.251,rise=.98)
                f.voussoirs('PaleBrick',u,0,height+.247,r,depth+.132,.196,13,'Giallo',3,rise=.97)
                f.arch('Porphyry',u,0,height+.239,r-.071,depth+.179,.087,rise=.897)
        start=u+w*.5


def wheels(f,r,depth=.044):
    """Six pierced bronze leaves in the plane of the paving."""
    f.ring('DullGold',0,0,0,r,.018,n=36)
    f.ring('Giallo',0,0,0,r*.747,.014,n=28)
    f.drum('DullGold',0,0,-depth,.142,depth+.006,16)
    for i in range(6):
        t=f.sub(a=i*60)
        for side in (-1,1):
            a=.104*side
            t.rod('Gilt',(0,.077,-.009),(a,r*.429,.0),.022,n=6)
            t.rod('Gilt',(a,r*.429,.0),(0,r*.701,-.004),.022,n=6)
            t.drum('RedMarble',0,r*.9,-.018,.054,.031,n=7)


def moving():
    p=Frame(sw.Piece('FH_DaphneGrille'))
    for i in range(-5,6):
        y=i*.195
        p.box('Bronze',0,y,.014,.078,.051,2.853,.009,c=.86)
        for z in (.36,1.066,2.007,2.491):
            p.rod('DullGold',(-.097,y,z),(.097,y,z),.052,n=8)
    for z,h in ((.044,.16),(.36,.067),(1.066,.078),(2.007,.068),(2.491,.079),(2.762,.196)):
        p.box('UmberBronze',0,0,z-h*.5,.126,2.126,h,.011,c=.88)
    for side in (-1,1):
        p.box('Bronze',0,side*1.047,0,.176,.132,2.871,.017)
        p.rod('DullGold',(side*.052,0,1.53),(side*.089,0,1.53),.39,n=32)
        p.rod('Verde',(side*.084,0,1.53),(side*.109,0,1.53),.356,n=32)
        for i in range(6):
            a,b=i*pi/3,(i+1)*pi/3
            p.rod('Gilt',(.115*side,.309*cos(a),1.53+.309*sin(a)),
                         (.115*side,.309*cos(b),1.53+.309*sin(b)),.023,n=7)
            p.rod('DullGold',(.115*side,0,1.53),(.115*side,.31*cos(a),1.53+.31*sin(a)),.022,n=6)
    p.mesh.save(False)
    sw.place('FH_DaphneGrille',GRILLE,static=False,style='DaphneGrille')
    s=Frame(sw.Piece('FH_DaphneSeal'))
    s.drum('Bronze',0,0,-.11,.766,.146,36,b=.017)
    s.drum('Verde',0,0,.03,.704,.013,36)
    wheels(s.sub(z=.049),.674)
    s.mesh.save(False)
    sw.place('FH_DaphneSeal',PLATE,static=False,style='DaphneSeal')


def hall_end(p,q):
    # 18 × 16 m hall. The west face of the east wall meets the agent's
    # separate floor. The blocked axial doorway survives as a deep recess.
    floor(p,q,-24.051,-24,333.,349.,material='DaphnePaving',base=-2.916)
    breach(p,q,-24.,341.,16.,.54,9.2,[(-4.,2.336,2.89),(1.,2.52,3.18),(6.,2.20,2.88)],
           90,m='OldBrick',base=-3.09)
    f,b=p.sub(-24,342,0,90),q.sub(-24,342,0,90)
    b.box('Collision',0,.066,-.11,2.519,.277,3.33)
    # One lost ashlar above the broad line of packing lets the player see
    # gold in the room beyond. The opening is much too small to climb.
    for j in range(10):
        n=3+j%2
        for i in range(n):
            if j==5 and i==1:continue
            x=(i-(n-1)*.5)*2.52/n
            m=f.rng.choice(['Blocks','MarbleCut','RedBrick','Rubble','PaleBrick'])
            f.box(m,x,.062+f.rng.uniform(-.031,.031),j*.318,2.52/n-.006,.337,.318,.011,
                  c=f.rng.uniform(.64,.964),chip=.97,offset=True)
    for z in (4.813,7.591):
        f.box('MarbleCut',-1.,0,z,15.988,.724,.231,.025,c=.887)
        f.box('Giallo',-1.,0,z+.217,15.985,.698,.094,.014,c=.831)
        band(f,-8.916,6.908,.283,z-.428,.4,facing=1)
    for s in (-1,1):
        f.box('UmberBronze',5.+s*1.102,0,.014,.097,.285,2.841,.012)
        f.box('DullGold',5.+s*1.104,.339,.076,.106,.112,2.748,.011)
    # Keep existing marble uncut around the pressure seal. Only the
    # gate has a moving body. This flush rim stays walkable either way.
    p.ring('Giallo',PLATE[0],PLATE[1],.013,.82,.031,n=48)
    p.ring('Verde',PLATE[0],PLATE[1],.011,.93,.024,n=48)
    for i in range(18):
        t=p.sub(*PLATE[:2],0,i*20)
        t.drum('DullGold',0,.883,.004,.032,.013,n=6)
    # Evidence of a counterweight channel, continuous along existing joints.
    for start,end in [((-37.45,341.99),(-37.45,343.54)),((-37.45,343.54),(-25.13,343.54)),
                      ((-25.13,343.54),(-25.13,347)),((-25.13,347),(-24.33,347))]:
        p.beam('UmberBronze',(*start,.008),(*end,.008),.052,.015)
    lantern(p,-25.075,347.,7.55,3.919,1.0,'Flask',197)
    p.box('PalaceOak',-24.62,347.,7.479,1.161,.149,.16,.018)


def scatter(p,q,x,y,r,n,sz,stone='Limestone',z=0):
    for i in range(n):
        a=p.rng.uniform(0,pi*2)
        d=p.rng.uniform(.08,r)
        k=sz*(1-d/r*.48)*p.rng.uniform(.25,1.)
        u,v=x+d*cos(a),y+d*sin(a)
        t=p.sub(u,v,z,p.rng.uniform(0,180))
        t.box(stone if i%3 else 'RedBrick',0,0,-k*.11,k,k*.721,k*.57,k*.094,c=p.rng.uniform(.54,.97),
              chip=.988,offset=True)
        if k>.35:q.drum('Collision',u,v,z-.04,k*.498,k*.557,n=7)


def gate(p,q):
    floor(p,q,0,6,339,345,material='DaphnePaving',base=-3.942)
    for x in (0,6):
        breach(p,q,x,342,6,.521,6.369,[(0,2.553,3.072)],90,base=-3.79)
    for s in (-1,1):
        wall(p,q,3,342+3*s,5.64,.528,6.38,m='DaphnePlaster',base=-3.61)
        for x in (.791,5.225):
            shaft(p,q,x,342+2.112*s,.0,3.591,.291,'Verde')
        p.box('DullGold',3,342+2.583*s,1.373,3.378,.169,.059,.012)
        band(p,1.39,4.61,342+2.704*s,1.813,.418,facing=-s)
    # Shallow vault axis along X, standing roof above.
    t=p.sub(3,342,0,90)
    t.arch('ArchBrick',0,0,3.554,2.734,5.78,.321,n=22,rise=1.956)
    for y in (-2.21,0,2.21):
        t.voussoirs('PaleBrick',0,y,3.568,2.608,.409,.213,21,'Giallo',4,rise=1.831)
    p.box('Blocks',3,342,5.78,6.26,6.246,.524,c=.897)
    p.box('UmberTiles',3,342,6.298,6.926,6.935,.148,.017,c=.84)
    q.box('Collision',3,342,5.184,6.399,6.399,1.26)
    lantern(p,3.,342,5.39,1.45,1.02,'Hood',229)
    # Burnished disc framed by a darker lintel, visible from the garden stair.
    p.rod('Verde',(6.27,342,4.207),(6.391,342,4.207),.42,n=20)
    for i in range(12):
        a=2*pi*i/12
        p.rod('DullGold',(6.4,342,4.207),(6.4,342+.341*cos(a),4.207+.341*sin(a)),.019,n=5)


def case(p,q,world):
    from wares import Shop
    f=p.sub(-16.131,339.962)
    f.box('Blocks',0,0,0,2.336,.899,.268,.017,c=.86)
    for s in (-1,1):
        f.box('OldBrick',s*.75,0,.249,.517,.811,.53,.011,c=.77)
    f.slab('Verde',0,0,.844,2.241,.948,.18,.027,c=.93)
    q.box('Collision',-16.131,339.962,-.048,2.267,.957,.892)
    # The long tip is visible beyond the cover. Point north to the two oratories.
    for s in (-1,1):
        for j in range(4):
            t=f.sub(0,.234-.099*j,0,32*s)
            t.box('Giallo',s*.098,-.02,.842,.19,.057,.008,.003)
    f.box('DullGold',0,0,.842,.044,.659,.008,.003)
    f.drum('Gilt',0,-.298,.842,.076,.008,6)
    f.instance('Jug',.818,.024,.848,23,k=.83,limit=51.)
    a=Shop(world['wares'],'DaphneBench',(-16.131,339.962,LEVEL),0)
    a.add('Case','Box_Wooden',0.,0.,.850)
    lantern(p,-16.103,340.91,4.274,.789,1.,'Flask',128)


def return_path(p,q):
    # Open slot for the actual undercroft flight assumed by palace_ground.
    for rect in [(-24,0,345,351.3),(-24,-20.4,351.3,354.5),(-4,0,351.3,354.5),(-24,0,354.5,355)]:
        floor(p,q,*rect,material='DaphnePaving',base=-3.191)
    wall(p,q,-24,352.,6.069,.571,3.651,m='OldBrick',a=90,base=-3.04)
    wall(p,q,-12,355.,24.45,.536,2.943,m='DaphnePlaster',base=-3.17)
    wall(p,q,0,350.,10.,.53,4.228,m='OldBrick',a=90,base=-3.327)
    # Stair, east to west. The ruin works at current walking speeds with
    # all gaps bridged. There is no jump puzzle or one-way drop.
    flight(p,q,-4.,349.91,0.,90.,1.906,10.8,RAISED,27,base=-.233,rails=True)
    for rect in [(-23.67,-14.8,348.94,350.91),(-20.8,-15.9,345.,348.94)]:
        a,b,c,d=rect
        p.slab('DaphnePaving',(a+b)/2,(c+d)/2,RAISED,b-a,d-c,.374)
        q.slab('Collision',(a+b)/2,(c+d)/2,RAISED,b-a,d-c,.39)
    for x in (-22.1,-18.48,-15.412):
        shaft(p,q,x,349.949,.0,RAISED-.34,.304,'Proconnesian')
    for a,b,c,d in [(-23.463,350.74,-14.926,350.74),(-23.46,350.685,-23.46,349.188),
                    (-23.464,349.116,-20.646,349.116),(-20.643,349.063,-20.643,344.949),
                    (-16.083,349.08,-16.083,344.99),(-16.071,349.086,-14.829,349.086)]:
        rail(p,q,a,b,c,d,z=RAISED,h=1.017,base=-.175)
    for x in (-22.248,-21.261):
        foliage(p,x,353.473,.002,5,1.21,.496)
    scatter(p,q,-22.385,352.011,.797,15,.565)
    lantern(p,-18.501,347.219,4.42,.771,1.21,'Flask',152)


def upper(p,q):
    # The south arcade bears the gallery, with a missing outer bay.
    for x in (-22,-19,-16,-13,-10,-7,-4):
        shaft(p,q,x,345.,0.,2.979,.266,'Proconnesian' if x%2 else 'Verde')
        if x==-4:continue
        p.spandrel('OldBrick',x+1.5,345.,2.974,1.505,.581,4.454,rise=1.213)
        p.voussoirs('PaleBrick',x+1.5,345,2.972,1.436,.699,.244,15,'RedBrick',2,rise=1.122)
    # Short, full landing to a narrow surviving strip, overlooking the lower gate.
    for a,b,c,d in [(-23.757,-15.,339.209,345.),(-15.,-3.719,342.908,345.)]:
        p.slab('DaphnePaving',(a+b)/2,(c+d)/2,RAISED,b-a,d-c,.381)
        q.slab('Collision',(a+b)/2,(c+d)/2,RAISED,b-a,d-c,.414)
    p.box('PalaceOak',-13.6,344.905,4.131,20.101,.407,.407,.015,grain=1)
    for a,b,c,d in [(-15.18,339.548,-15.18,343.022),(-15.187,343.05,-3.872,343.05),
                    (-3.882,343.027,-3.882,344.848),(-3.928,344.849,-16.12,344.849),
                    (-20.592,344.822,-23.716,344.822)]:
        rail(p,q,a,b,c,d,z=RAISED,h=.938,base=-.18)
    for x in (-21.,-18.31,-16.4):
        p.box('PalaceOak',x,342.,4.187,.302,6.53,.29,.02,c=.709,grain=2)
    for x in (-12.511,-9.41,-6.186):
        p.box('Cedar',x,343.97,4.216,.236,2.507,.242,.015,c=.754,grain=2)
        foliage(p,x,344.781,RAISED+.78,4,.622,.29)
    scatter(p,q,-22.017,340.323,1.026,16,.578,z=RAISED)
    p.drum('Verde',-20.05,341.483,RAISED,.796,.432,n=12,b=.053)
    p.drum('PalaceBraid',-20.05,341.483,RAISED+.401,.817,.17,n=16)
    p.drum('Porphyry',-20.05,341.483,RAISED+.553,.773,.154,n=16)
    q.drum('Collision',-20.05,341.483,RAISED,.814,.71,n=12)
    wheels(p.sub(-20.05,341.483,RAISED+.712),.64)


def build(world):
    import palace_daphne_wear
    with pair('DaphneThreshold',LEVEL) as (p,q):
        hall_end(p,q)
        gate(p,q)
        floor(p,q,-24,0,339,345,material='DaphnePaving',base=-3.472)
        for y in (340.997,343.003):
            p.box('Porphyry',-12.,y,-.031,23.813,.094,.044)
        scatter(p,q,-21.877,340.412,.979,21,.497)
        scatter(p,q,-5.914,344.574,.71,13,.32)
        case(p,q,world)
    with pair('DaphneAscent',LEVEL) as (p,q):
        return_path(p,q)
        upper(p,q)
    moving()
    palace_daphne_wear.build(world)
    return dict(level=LEVEL,plate=PLATE,grille=GRILLE,loft=RAISED+LEVEL,case='DaphneBench_Case')
