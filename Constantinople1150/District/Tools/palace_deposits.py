"""Wear, finds and workstations below Daphne, all imagined.

Distinct close-reading objects give a reason to leave the shortest line
between the two stairs. None is a combat item or a story collectible.
"""
from math import sin,cos
from palace_mason import pair
from palace_daphne import scatter
from palace_vaults import LEVEL


def bindings(p,q):
    # Torn straps curl visibly above the hex tiles. Damp has stained the
    # plaster below the hanging hides and the buckle has turned green.
    for i in range(27):
        x,y=p.rng.uniform(-26.9,-22.35),p.rng.uniform(349.7,355.6)
        t=p.sub(x,y,.017,p.rng.uniform(0,360))
        w=p.rng.uniform(.03,.081)
        for j in range(5):
            a=(.151*j,.047*sin(j+1.1*i),.029+.016*cos(1.4*j))
            b=(.151*(j+1),.047*sin(j+1+1.1*i),.029+.016*cos(1.4*(j+1)))
            t.beam('LeatherUmber' if i%2 else 'LeatherRed',a,b,w,.019,c=.763,end=.711)
        if not i%4:t.ring('Bronze',0,0,.032,.062,.01,n=9)
    for j in range(6):
        f=p.sub(-24.09+.548*j,357.41)
        f.box('Wood',0,0,1.98,.572,.281,.159,.017,c=.669)
        f.rod('Iron',(0,-.106,1.974),(0,-.125,1.715),.024)
        h=f.rng.uniform(.559,1.367)
        f.box('LeatherRed' if j%2 else 'LeatherUmber',0,-.127,1.769-h,.353,.056,h,.023,c=.624)
        f.box('Wood',0,.195,.0,.125,.16,2.16,.009,c=.696)
    q.box('Collision',-22.727,357.415,-.08,3.39,.506,2.201)
    for x,y in [(-35.5,356.797),(-32.735,343.187),(-22.865,343.563)]:
        scatter(p,q,x,y,.827,12,.472)


def drain(p,q,x,y,yaw):
    t,b=p.sub(x,y,0,yaw),q.sub(x,y,0,yaw)
    t.box('Black',0,.04,.011,2.961,.084,1.965,c=.35)
    t.box('HearthDark',0,.124,.009,2.657,.089,1.952,c=.46)
    t.spandrel('OldBrick',0,.216,.842,1.333,.16,2.228,rise=1.198)
    t.voussoirs('ArchBrick',0,.215,.838,1.271,.343,.217,19,'PaleBrick',4,rise=1.128)
    for s in (-1,1):
        t.box('Blocks',1.439*s,.211,.0,.337,.347,1.015,.023,c=.8)
    for i in range(-5,6):
        t.rod('Iron',(.238*i,.233,.044),(.238*i,.235,1.978-.039*i*i),.035,n=7)
    t.box('OldBrick',0,.591,-.061,3.56,1.064,.351,.026,c=.623)
    t.drum('Blackware',0,.827,.187,.502,.109,18)
    t.slab('GroveRainPool',0,.642,.311,2.679,.918,.037,c=.829)
    for side in (-1,1):
        t.slab('Blocks',1.603*side,.757,.438,.34,1.198,.221,.033,c=.784)
    b.box('Collision',0,.684,-.071,3.691,1.164,.527)
    for i in range(5):
        t.ring('Water',0,.611,.324,.062+i*.046,.008,n=22)


def winch(p,q):
    f=p.sub(-42.47,351.215,0,90)
    # Locked capstan over a plugged well. Several ripped vanes remain.
    f.drum('Blocks',0,0,-.086,1.301,.264,18,b=.027)
    f.drum('Limestone',0,0,.128,1.194,.411,16,b=.048,c=.713)
    f.drum('Iron',0,0,.489,1.117,.069,n=22)
    f.drum('Cedar',0,0,.543,.619,.761,n=15,top=.438)
    for j in range(9):
        f.ring('Rope',0,0,.587+j*.052,.619-.011*j,.031,20)
    f.drum('PalaceOak',0,0,1.261,.587,.271,14,b=.023)
    for a in (0,90,180,270):
        t=f.sub(a=a)
        t.box('DullIron',0,.531,1.282,.187,.177,.221,.015)
        t.box('PalaceOak',0,.981,1.314,.129,1.256,.136,.011,c=.784,grain=2)
    f.drum('Giallo',0,0,1.511,.36,.057,n=12)
    q.drum('Collision',-42.47,351.215,-.051,1.455,1.627,n=14)
    drain(p,q,-44.572,343.009,0)


def coffer(p,q):
    f=p.sub(-59.347,364.873,0,192.)
    f.box('Cedar',0,0,.017,1.535,.906,.821,.038,c=.725)
    f.box('PalaceOak',0,0,.811,1.619,.984,.183,.038,c=.827)
    for x in (-.679,-.479,.479,.679):
        f.box('Iron',x,0,.023,.098,.953,.814,.013)
        f.box('UmberBronze',x,0,.819,.123,1.008,.191,.011)
        for j in range(5):
            f.round('DullGold',x,.486,.099+.193*j,.029,n=7)
    f.box('Bronze',0,.495,.563,.192,.056,.317,.011)
    f.rod('Black',(.0,.507,.697),(.0,.534,.697),.034,n=7)
    f.box('Black',0,.525,.617,.039,.023,.083)
    for i in range(7):
        f.ring('UmberBronze',.141*i-.369,.23,1.017,.104,.021,n=12)
    q.box('Collision',-59.347,364.873,-.051,1.832,1.31,1.104)
    # The other recess has a broken breastwork and an empty rack of missiles.
    t=p.sub(-42.349,359.446,0,90)
    for x in (-1.073,1.073):
        t.box('PalaceOak',x,0,.003,.176,.3,2.091,.018,c=.729)
    for z in (.716,1.851):
        t.box('Cedar',0,0,z,2.371,.149,.246,.014,c=.738)
    for i in (-2,-1,1,2):
        x=.363*i
        t.rod('Ash',(x,.151,.002),(x,.248,2.148),.044,n=8)
        t.rod('DullIron',(x,.248,2.128),(x,.264,2.548),.099,n=4,end=.077)
    q.box('Collision',-42.524,359.446,-.071,.559,2.512,2.303)
    scatter(p,q,-42.561,362.869,.855,18,.351,'OldBrick')


def build(world):
    import palace_workshop, palace_guardians
    import stonework as sw
    # Mineral tips use the assay-room vertex tints and their own polished surface.
    sw.finish('DaphneCrystal',(1.,.971,.94),.18)
    world['materials']['DaphneCrystal']=sw.surfaces['DaphneCrystal']
    with pair('VaultFinds',LEVEL) as (p,q):
        bindings(p,q)
        drain(p,q,-78.992,342.271,-90)
        drain(p,q,-68.55,314.015,0)
        winch(p,q)
        coffer(p,q)
        for x,y,r in [(-72,315.423,.94),(-66,322.706,.874),(-72.984,349.509,.791),
                      (-77.775,337.214,.82),(-15.161,329.131,1.),(-8.621,335.612,1.37)]:
            scatter(p,q,x,y,r,28,.611)
    with pair('DaphneWorkshop',LEVEL) as (p,q):palace_workshop.dress(p,q)
    with pair('DaphneGuardians',LEVEL) as (p,q):palace_guardians.dress(p,q)
    return dict(hearth=[-56,334.1],veins=[-54.97,313.69],dial=[-35,312.14],
                coffin=[-64.78,344.84],winch=[-42.47,351.215],strongbox=[-59.347,364.873])
