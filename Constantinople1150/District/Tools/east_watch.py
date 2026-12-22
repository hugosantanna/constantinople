"""Household footpaths, a small practice court and the watch on the eastern cliff.

These are artistic additions to the neighbourhood. Keep the original
streets, house passages and all entrances to the Nea and Pharos clear.
"""
from math import atan2, ceil, cos, degrees, hypot, pi, sin
from random import Random

from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union

import stonework as sw
from district_land import ground_z
from east_fabric import deck, travel, exedra, cornice, coping, bed
from first_hill_garden import pot, overgrown, vine
from palace_mason import pair, rail, shaft, lantern
from palatine_dress import frieze, dress
from east_orchards import stripes
from house import hipped_roof

UP=-15.
POST=-21.46
WASH=-24.219
# These endpoints are the west ends of the old minor lanes.
ENDS=((239.981,499.943),(220.612,538.006),(203.22,572.207),(171.508,605.573))
CROSS=(((223.,492.),ENDS[0]),((205.,531.35),ENDS[1]),((186.,563.),ENDS[2]),
       ((163.,601.818),ENDS[3]))
LANE=((223.,492.),(227.8,494.218),(224.281,501.307),(218.37,504.672),
      (209.684,517.4),(205.,531.35),(204.183,543.52),(197.371,552.749),
      (188.83,564.512),(179.731,574.137),(169.416,584.57),(163.,595.6),
      (163.,601.818),(163.,615.58))
APPROACHES=(2.706,3.576,2.403,2.826)
WIDTH=4.27


def surface(x,y):
    return float(ground_z(x,y))+.042


def tread(x,y):
    return x,y,surface(x,y)+.025


def lane(line):
    path=[]
    for (a,b),(x,y) in zip(line,line[1:]):
        n=ceil(hypot(x-a,y-b)/2.23)
        for j in range(n):
            u,v=a+(x-a)*j/n,b+(y-b)*j/n
            path.append((u,v,surface(u,v)))
    return [*path,(*line[-1],surface(*line[-1]))]


def draped():
    # Clipped to the existing halves of the terrain mesh, including its east
    # diagonals. Do not tilt flat street panels on the sloping house fronts.
    from east_households_lanes import drape,Lanes
    import east_households_plan as hp
    homes=Lanes(*hp.survey())
    strips=[LineString(CROSS[i]).buffer(w/2,quad_segs=5) for i,w in enumerate(APPROACHES)]
    shape=unary_union([*strips,LineString(LANE).buffer(WIDTH*.5,quad_segs=5),
                       LineString(((163.,615.58),(158.,615.58))).buffer(2.32,quad_segs=5)])
    shape=shape.union(LineString(((214.6,507.),(218.37,504.672))).buffer(1.986,quad_segs=6))
    shape=shape.difference(box(185.,505.,214.6,509.1))
    shape=shape.difference(box(150.,482.,223.,494.52)).difference(box(141.,613.35,162.,617.78))
    shape=shape.difference(box(146.,560.54,186.,565.43))
    assert shape.distance(unary_union(homes.plots))>.219,'Lower street enters a private lot'
    sketch=shape.difference(homes.walkable)
    edge=sketch.intersection(sketch.boundary.buffer(.126,quad_segs=3))
    mesh=sw.Piece('FH_WatchRoad','Solid',cast=False,df=False)
    drape(mesh,'WardEastPaving',sketch.difference(edge),.837)
    drape(mesh,'Setts',edge,.793)
    mesh.save()
    return shape


def blade(t,y,angle=0.):
    """A blunt wooden drill sword on a peg, 91 cm from pommel to point."""
    f=t.sub(y=y,a=angle)
    f.box('Cedar',0.,0.,.51,.058,.031,.648,.008,c=.956,grain=3)
    f.box('PalaceOak',0.,0.,1.143,.213,.053,.038,.006,c=.639)
    f.drum('Cedar',0.,0.,1.179,.022,.189,n=9,c=.66)
    for j in range(8):
        f.drum('Flax',0.,0.,1.189+j*.021,.023,.009,n=8,c=.672)
    f.round('Cedar',0.,0.,1.382,.043,.052,n=10,c=.796)


def rack(t,b):
    """A covered rack of limewood practice arms with bossed wicker shields."""
    for i in (-1,1):
        t.box('PalaceOak',i*2.739,0.,.0,.172,.167,2.751,.011,grain=3)
        t.box('PalatineBlock',i*2.739,0.,-.013,.422,.447,.377,.024,c=.853)
        for j in (-1,1):
            t.beam('Cedar',(i*2.739,0.,1.726),(i*2.739,j*.929,2.633),.078,.108)
    hipped_roof(t,5.781,1.614,2.649,.292,.466,tiles='UmberTiles',proxy=b)
    for h in (.504,1.098,2.417):
        t.box('Cedar',0.,0.,h,5.503,.179,.109,.011,grain=1,c=.68)
    for i in range(3):
        x=-1.873+i*1.834
        f=t.sub(x,0.,1.342)
        for material,r,j,c in (('Cedar',.586,.152,.79),('Bronze',.573,.18,.768),
                               ('Mulberry' if i!=1 else 'Ivy',.539,.193,.662),
                               ('Giallo',.382,.199,.842),('Cedar',.347,.203,.847)):
            f.rod(material,(0.,j-.052,0.),(0.,j,0.),r,n=24,c=c)
        for j in range(8):
            a=pi*j/4
            f.beam('Flax',(.2*cos(a),.21,.2*sin(a)),(.474*cos(a),.21,.474*sin(a)),.044,.023)
            f.round('Bronze',.494*cos(a),.21,.494*sin(a),.026,n=8)
        f.round('Bronze',0.,.164,0.,.202,.213,n=16)
    for i in range(11):
        u=(i-5)*.461
        blade(t.sub(u,-.119),0.,180.)
        for s in (-1,1):
            t.rod('Cedar',(u+s*.069,0.,1.122),(u+s*.069,-.194,1.132),.018,n=7)
    b.box('Collision',0.,0.,0.,5.963,.832,2.687)


def court(p,q):
    """Off duty behind a guard lodge. The through path skirts the parade."""
    deck(p,q,127.,161.,546.,589.,UP,-28.36,'TidePaleFlags',n=((157.,5.636),),
         e=((563.,5.),),w=((571.,6.),),s=((136.,5.546),))
    travel(p,q,(119.,571.,-13.5),(127.,571.,UP),5.734,base=-24.)
    travel(p,q,(161.,563.,UP),tread(186.,563.),4.721,base=-29.3)
    travel(p,q,(199.,492.,UP),tread(223.,492.),4.87,base=-29.37)
    t=p.sub(z=UP)
    b=q.sub(z=UP)
    exedra(t,b,157.,550.,0.,4.941,0.,2.242,3.11)
    exedra(t,b,130.414,571.,0.,5.773,90.,2.577,3.492)
    stripes(t,157.,554.098,15.828,w=3.027)
    stripes(t,141.883,571.,29.503,w=3.322,a=90.)
    for side in (-1,1):
        x=140.41+side*10.551
        bed(t,b,x,557.56,0.,2.228,15.774,27+side,'high',front=True)
        coping(t,b,x-side*2.512,558.11,0.,6.361,.583,90.)
        for k in (-1,1):
            pot(t,x-side*2.51,558.11+3.597*k,0.,'herbs',yaw=x*k,scale=1.219)
    # Raked surface and two faded distance circles, centred on the drill.
    t.slab('Dust',140.41,558.12,.011,13.274,14.214,.067,c=.877)
    for r in (1.941,4.667):
        for j in range(60):
            ang0=j*pi/30
            a=ang0+.007
            u=ang0+pi/30-.005
            t.face('Limestone',[(140.41+d*cos(angle),558.12+d*sin(angle),.016)
                          for d,angle in ((r,a),(r+.071,a),(r+.071,u),(r,u))],
                   t.rng.uniform(.62,.958))
    rack(t.sub(140.41,548.127),b.sub(140.41,548.127))
    for side in (-1,1):
        pot(t,140.41+side*3.391,548.21,.0,'iris',yaw=side*66.,scale=1.127)
    for k in range(2):
        bed(t,b,130.41+11.862*k,581.065,0.,3.449,11.56,19+k,'olive',front=True)
    for i in range(2):
        cornice(p,161.,553.048+i*24.574,UP,14.101 if i==0 else 22.578,-90.,12.746,i)
    cornice(p,149.82,589.,UP,22.191,0.,12.517,2)
    # Short arcade looking down on the people travelling to the well.
    for i in range(3):
        u=146.562+i*5.853
        for y in (576.419,586.159):
            shaft(t,b,u,y,0.,3.261,.202,'PalatineBlock')
            if i<2:
                t.arch('PaleBrick',u+2.9265,y,3.246,2.831,.492,.262,n=19,rise=1.592)
                t.voussoirs('PalatineVein',u+2.9265,y+.222,3.246,
                            2.829,.169,.241,19,'Giallo',4,rise=1.589)
                t.box('PalaceOak',u+2.9265,y,5.025,5.853,.372,.194,.016,c=.76,grain=1)
        t.box('Cedar',u,581.289,5.073,.247,10.094,.233,.015,grain=2)
    hipped_roof(t.sub(152.414,581.289),12.346,10.363,5.275,.536,.419,proxy=b.sub(152.414,581.289))
    lantern(t,152.414,581.289,5.218,1.263,.878,power=194,reach=816)
    for k in (-1,1):
        coping(t,b,152.399+k*4.767,581.33,0.,4.601,.604,90.)
        pot(t,152.398+k*4.767,584.234,0.,'rose',k*65.,1.22)


def turn(p,q):
    # Joined stairheads allow either palace route to reach the lower doors.
    deck(p,q,133.22,145.,611.5,622.,POST,-29.75,'PaleFlags',
         n=((136.,5.55),),e=((615.58,4.526),),w=((615.58,5.521),))
    travel(p,q,(136.,589.,UP),(136.,611.5,POST),5.323,base=-28.533)
    travel(p,q,(119.,615.58,-13.5),(133.22,615.58,POST),5.382,base=-29.311)
    travel(p,q,(145.,615.58,POST),tread(162.,615.58),4.215,base=-31.233)
    exedra(p,q,141.736,615.58,POST,4.44,90.,1.997,2.997)
    coping(p,q,137.91,620.876,POST,5.868,.617)
    for i in (-1,1):
        pot(p,137.91+i*3.446,620.876,POST,'iris',29.*i,1.105)
    cornice(p,139.091,622.,POST,11.578,0.,7.369,1)


def spring(p,q):
    """An everyday water trough tucked against the arcaded retaining wall."""
    deck(p,q,199.236,208.,500.,517.,WASH,-27.11,'PalatineBlock',
         w=None,e=((507.,4.),),rail_height=.748)
    travel(p,q,(208.,507.,WASH),tread(214.6,507.),3.879,base=-27.1)
    t=p.sub(200.,508.5,WASH,-90.)
    b=q.sub(200.,508.5,WASH,-90.)
    for s in (-1,1):
        u=s*4.36
        z=.0
        # Leave the middle free so a laden visitor can turn beside the water.
        t.box('PalatineVein',u,.934,z,4.992,1.827,.794,.047,c=.857,chip=.779)
        t.box('BoukoleonPlinth',u,.937,.756,4.727,1.611,.11,.013,c=.769)
        t.box('Water',u,.972,.866,4.516,1.334,.014,c=.763)
        b.box('Collision',u,.931,-.084,5.084,1.953,1.102)
        for k in (-1,1):
            t.slab('Cipollino',u,.937+k*.819,1.019,5.122,.322,.314,.041,c=.847)
            t.slab('PalatineVein',u+k*2.439,.937,1.034,.259,1.389,.3,.029,c=.885)
        t.box('PalatineBond',u,-.405,-.022,4.892,.636,3.591,.011,c=.819)
        t.voussoirs('PalatineVein',u,-.024,1.485,1.561,.317,.356,21,
                    'Giallo',5,rise=1.381)
        t.rod('Verde',(u,-.179,1.676),(u,.136,1.676),.426,n=12)
        t.rod('Bronze',(u,.081,1.693),(u,.463,1.559),.107,n=12)
        for k in range(8):
            a=k*.076
            f=lambda v:(u,.454+v,1.554-.317*v-1.31*v*v)
            t.rod('Water',f(a),f(a+.076),.031+.012*a,n=7)
        t.box('PalatineVein',u,-.274,3.492,5.341,.927,.183,.019)
        frieze(t,u,.214,3.419,5.192,.252)
        for k in (-1,1):
            shaft(t,b,u+k*2.446,2.627,.0,3.511,.172,'Cipollino')
            pot(t,u+k*2.366,3.277,.0,'herbs',u*29.,.786)
        t.box('Cedar',u,2.617,3.488,5.288,.21,.23,.023,grain=1)
        hipped_roof(t.sub(u,1.276),5.139,2.718,3.671,.41,.471,
                    tiles='UmberTiles',proxy=b.sub(u,1.276))
        lantern(t,u,2.661,3.568,.421,.627,power=103,reach=559)
        for j in range(3):
            t.instance(('Pitcher','Jug','Hydria')[j],u+(j-1)*.623,5.968,.0,
                       s*23.*j,.99,limit=71.)
        b.box('Collision',u,5.97,-.071,1.88,.787,1.015)
    pot(t,-.796,.437,0.,'iris',38.,1.382)
    coping(t,b,.758,.369,.0,1.978,.583)
    overgrown(t,0.,-.581,7.21,scale=1.974,variant=1)


def green(p,q,line):
    """Soft ground below the watch. Keep real lanes visible from the houses."""
    from stable_sites import planting
    rng=Random(882670)
    from east_households_lanes import Lanes
    import east_households_plan as hp
    homes=Lanes(*hp.survey())
    verge=LineString((ENDS[1],(222.01,532.87),(224.7,527.11),(226.,522.),
                      (227.1,519.09),(229.91,517.81),(231.49,518.38)))
    no=unary_union([line,homes.walkable,*homes.plots,verge.buffer(1.576)]).buffer(1.012)
    tracts=[(201.,222.,475.,487.),(214.,228.,514.,544.),(200.9,203.3,518.,539.),
            (164.,196.,547.31,559.457),(164.,183.,566.71,592.522),
            (143.423,160.,590.418,611.245),(166.,178.,584.,608.)]
    placed=[]
    for k,(x0,x1,y0,y1) in enumerate(tracts):
        for j in range(round((x1-x0)*(y1-y0)*.165)):
            x=rng.uniform(x0,x1)
            y=rng.uniform(y0,y1)
            if no.contains(Point(x,y)):continue
            z=planting(x,y,surface(x,y)-.042)
            s=rng.uniform(.688,1.171)
            a=rng.uniform(0.,360.)
            f=p.sub(x,y,z-.099,a,s)
            if j%2==1 and all(hypot(x-u,y-v)>4.262 for u,v in placed):
                name=rng.choice(('Fig','GroveCypressLean','GroveCypressFork','Shade','Shade'))
                if name in ('Fig','Shade'):
                    f.instance(name+'Bark',limit=179.)
                    f.instance(name+'Leaves',limit=179.)
                else:f.instance(name,limit=212.)
                q.drum('Collision',x,y,z-.123,s*.267,3.67*s,n=10)
                placed.append((x,y))
            else:
                f.instance('GroveFern' if j%2 else 'GroveGrass',k=1.49,limit=69.)
                f.instance('FH_GeorgeFlower'+str(k%3),.267,.192,.03,k=1.14,limit=51.)
    for i in range(4):
        overgrown(p,199.169,503.676+i*10.453,-15.081,-90.,1.627,i%3)
    for i in range(3):
        overgrown(p,171.892+i*9.616,546.067,-15.067,.0,1.281,i%3)
    return len(placed)


def build(world):
    shape=draped()
    with pair('ShieldYard') as (p,q):court(p,q)
    with pair('TurnToSea') as (p,q):turn(p,q)
    with pair('CarriersWell') as (p,q):
        spring(p,q)
        count=green(p,q,shape)
    return dict(drill=(140.41,558.12,UP),water=(203.297,507.,WASH),
                planted=count,lanes=round(shape.area,2))


def walks():
    ways=dict(
        Shields=[(119.,571.,-13.5),(127.,571.,UP),(140.,571.,UP),(157.,571.,UP),
                 (157.,563.,UP),(157.,546.,UP)],
        Weapons=[(140.,571.,UP),(140.,565.68,UP),(140.,563.721,UP),(135.668,561.181,UP),
                 (135.668,552.183,UP),(140.41,550.087,UP)],
        GardenWatch=[(136.,571.,UP),(136.,589.,UP),(136.,611.5,POST),
                     (136.,615.58,POST),(133.22,615.58,POST),(119.,615.58,-13.5)],
        ShieldStair=[(157.,563.,UP),(161.,563.,UP),*lane(CROSS[2])],
        ChurchStair=[(199.,492.,UP),*lane(CROSS[0])],
        WaterSellers=[(204.415,507.,WASH),(208.,507.,WASH),*lane(((214.6,507.),(218.37,504.672)))],
        SeaWatch=[(136.,615.58,POST),(145.,615.58,POST),
                    *lane(((162.,615.58),(163.,615.58),*CROSS[3]))],
        LowerWatch=lane(LANE), LampsLane=lane(CROSS[1]))
    return ways
