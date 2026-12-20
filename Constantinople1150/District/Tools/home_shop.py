"""Fittings at the Vines Lane bakery. Keep the counter and dough at rig height."""
from math import cos, sin

import stonework as sw
from bakehouse import bread_oven, cloth_edge, shallow
from bread import BOARD, COUNTER, OVEN, PAIR
from house import canopy, drape
from mangana_home import BED, CHEST, DOOR, UP
from scholars import chest

SELLER=(.187,.08)
KNEADER=(-1.56,.08)
HEARTH=(-3.016,.497,0.,-90.,.793)
NECK=.63
FLUE_TOP=HEARTH[4]*(OVEN[2]+8.625+NECK)


def residents(p,street):
    jobs=[]
    for key,(x,y),yaw,phase in [
            ('BreadSeller',SELLER,0.,0.),('BreadBuyer',(SELLER[0],SELLER[1]+PAIR),180.,0.),
            ('Kneader',KNEADER,0.,.05)]:
        at=p.pt(x,y,-.004)
        heading=p.a+90.+yaw
        model=street.models[key]
        # The exchange uses a common phase and scale so both hands meet.
        street.visits.add(model,[at],heading,2,False,1.,phase,0.,1.,clearance=0.)
        jobs.append(dict(key=key,at=at,heading=heading,phase=phase,model=model))
    return jobs


def table(p,q,x,y,z,w,d):
    f=p.sub(x,y,z)
    q.box('Collision',x,y,-.02,w,d,z+.02)
    f.slab('PeelWood',0.,0.,0.,w,d,.079,.009,c=.84,grain=1,offset=True)
    for s in (-1,1):
        f.box('Cedar',0,s*(d*.5-.085),-.198,w-.076,.058,.143,.007,c=.74,grain=1)
        for a in (-1,1):
            u,v=s*(w*.5-.098),a*(d*.5-.084)
            f.box('Wood',u,v,-z,.114,.112,z-.06,.006,c=.78,grain=3)
            f.drum('Iron',u,v,-z,.093,.058,n=8,c=.684)
            f.rod('Bronze',(u,v,-.139),(u,v+.09*a,-.139),.011)
    return f


def counters(p,q):
    x,y=SELLER
    t=table(p,q,x,y+PAIR*.5,COUNTER,1.73,.588)
    for i in range(10):
        t.box('Wood',(i-4.5)*.151,.07,-.757,.148,.256,.583,.006,c=.72+.05*sin(i),grain=3)
    cloth_edge(t,.02,.291,.002,1.12,.524,.367,True)
    shallow(t,.366,-.14,.005,.187,.077)
    shallow(t,-.367,.151,.005,.19,.084)
    for i in (-1,1):
        t.instance('BreadBatch'+str(i+1),.679*i,.124*i,.006,73*i,.89,29.)
        t.instance('BreadBatch3',.654*i,-.126*i,.006,15*i,.84,29.)
    x,y=KNEADER
    t=table(p,q,x,y+.643,BOARD,1.66,.851)
    t.box('Cedar',0.,.4,-.042,1.669,.042,.098,.006,grain=1)
    for s in (-1,1):
        t.box('Wood',s*.817,0,-.04,.044,.814,.089,.006,grain=2)
        t.instance('Unbaked',-.569,.165*s,.004,77*s,.653,23.)
    for j in range(75):
        t.round('Milled',t.rng.uniform(-.51,.52),t.rng.uniform(-.346,.29),.001,
                t.rng.uniform(.002,.008),.005,n=6)
    t.instance('Pitcher',.604,.157,.001,68.,.942,29.)
    t.instance('Bowl',.616,-.167,.002,-17.,.73,23.)
    t.round('Milled',.616,-.167,.063,.099,.056,n=16)
    cloth_edge(t,.543,.423,.003,.323,.131,.288)
    for i in range(5):
        x,y=-4.032+.559*i,2.51-.113*(i%2)
        p.instance('FlourStore'+str(i%4),x,y,0.,21.*i,.926,38.)
        q.drum('Collision',x,y,0.,.259,.612,n=10)
    for j in range(3):
        t=p.sub(-.287,-1.069,.88+j*.368)
        t.slab('Cedar',0.,0.,0.,3.207,.37,.062,.007,c=.81,grain=1)
        for side in (-1,1):
            t.beam('Wood',(side*1.326,-.15,-.282),(side*1.326,.129,-.059),.059,.056,c=.82)
        for i in range(9):
            if j==0 and i<3:
                continue
            t.instance('BreadBatch'+str((i+j)%4),(i-4)*.346,.04*sin(i),.002,31*i,.91,26.)
    # The hearth uses the city's baked clay oven at shop scale. The flue
    # continues through the upstairs room and the tiled roof in one piece.
    hearth=HEARTH
    a=p.sub(*hearth).sub(-OVEN[0],-OVEN[1])
    b=q.sub(*hearth).sub(-OVEN[0],-OVEN[1])
    # Raise the pot vents above the uphill hip instead of burying the
    # back of the vents in the ridge tiles.
    bread_oven(a,b,neck=NECK)
    q.box('Collision',-3.588,.497,UP-.1,.668,.718,FLUE_TOP-UP+.082)
    q.slab('Collision',-3.588,.497,FLUE_TOP,1.07*hearth[4],1.119*hearth[4],.095)
    p.box('Cream',-3.588,.497,UP,.716,.777,3.114,.028,c=.9)
    for h in (.01,2.795):
        p.box('RedBrick',-3.588,.497,UP+h,.796,.877,.176,.021,c=.76)
    sw.lamp(p.pt(-1.97,.29,1.52),'Oil',45,318,2160)
    sw.lamp(p.pt(.69,1.42,2.317),'ShopDay',59,454,5620)


def loaf_sign(p):
    # A projecting sign visible from either direction down the lane.
    pole=p.sub(DOOR+.85,3.246,3.479)
    pole.beam('Wood',(0.,-.207,0.),(0.,1.543,0.),.114,.128,c=.89)
    pole.beam('Wood',(0.,0.,.53),(0.,.722,.032),.088,.096,c=.79)
    for t in (.636,1.14):
        pole.rod('Iron',(0,t,0),(0,t,-.304),.016)
    a=pole.sub(0,.888,-.547,90.)
    # Cut panel, bronze edge, raised loaf and paired ears of wheat.
    a.profile('Cedar',[(-.497,.308),(.497,.308),(.497,-.176),(.318,-.332),
                       (0.,-.418),(-.318,-.332),(-.497,-.176)],0.,.095,c=.97)
    for side in (0,180):
        f=a.sub(0.,.0,0.,side)
        pts=[(-.468,.282),(.468,.282),(.468,-.162),(.296,-.306),(0.,-.383),(-.296,-.306),(-.468,-.162)]
        for (x,z),(u,v) in zip(pts,pts[1:]+pts[:1]):
            f.beam('BronzeEdge',(x,.052,z),(u,.052,v),.018,.02)
        f.rod('BronzeEdge',(0,.051,-.047),(0,.092,-.047),.197,n=36)
        f.rod('Saffron',(0,.091,-.047),(0,.103,-.047),.169,n=36)
        for i in (-1,0,1):
            f.beam('Cedar',(-.058+.083*i,.105,-.151),(.028+.083*i,.105,.056),.018,.016)
        for s in (-1,1):
            f.rod('DullGold',(s*.201,.069,-.263),(s*.341,.069,.217),.012)
            for i in range(6):
                x,z=s*(.239+.014*i),-.128+.045*i
                for k in (-1,1):
                    f.rod('DullGold',(x,.068,z),(x+s*(.012+.059*k),.07,z+.066),.021,end=.24)


def street_front(p,q):
    # Use the architectural red weave. MadderWool carries the character
    # shader and cannot be assigned to the static fittings mesh.
    canopy(p,-1.475,3.29,2.861,4.508,1.221,'Mulberry','Flax',.427)
    t=table(p.sub(z=-.119),q.sub(z=-.119),-1.442,3.699,1.012,3.586,.621)
    cloth_edge(t,-.157,.312,.001,2.377,.588,.463)
    for i in range(7):
        for j in (-1,1):
            t.instance('BreadBatch'+str((i+j)%4),.311*(i-3)-.182,j*.139,.008,
                       37*i+j*5,.93,34.)
        if i in (0,3,4):
            t.instance('BreadBatch0',.311*(i-3)-.182,.004,.088,71.*i,.91,34.)
    t.instance('ReedGrapes',-1.526,0.,.001,27.,.839,34.)
    t.instance('HerbPot0',1.37,0.,.003,45.,.954,34.)
    loaf_sign(p)
    p.instance('LampDish',1.129,3.5,1.717,0.,.855,33.)
    p.slab('Wood',1.129,3.385,1.718,.332,.541,.077,.008,grain=2)
    sw.lamp(p.pt(1.14,3.712,2.006),'Oil',47,316,2200)


def runner(p):
    # Woven diamonds and a double key border lead from the landing to the bed.
    p.slab('Indigo',0,0,.013,4.697,1.599,.014,c=.842)
    p.slab('Mulberry',0,0,.016,4.432,1.337,.006,c=.84)
    for s in (-1,1):
        for y in (.599,.73):
            p.slab('Flax',0,s*y,.018,4.556,.022,.004,c=.899)
        for j in range(66):
            y=.0232*(j-32.5)
            p.rod('MilkCloth',(s*2.323,y,.01),(s*(2.411+.022*cos(j*13)),y,.006),.0054,n=5)
    for j in range(7):
        x=(j-3)*.62
        for i,(m,r) in enumerate((('Flax',.304),('Indigo',.254),('DullGold',.139),('Mulberry',.088))):
            z=.018+.0014*i
            p.face(m,[(x-r,0,z),(x,-r*1.62,z),(x+r,0,z),(x,r*1.62,z)],c=.797)


def loft(p,q):
    x,y=BED[:2]
    p.instance('PlankBed',x,y,0.,0.,1.,66.)
    q.box('Collision',x,y,0.,1.242,2.148,.489)
    q.box('Collision',x,y+1.02,0.,1.246,.109,.863)
    drape(p,3.409,2.823,2.641,1.436,1.279,'Indigo')
    chest(p,q,*CHEST[:2],180.)
    runner(p.sub(-.372,.32))
    t=table(p,q,-1.581,2.36,.843,1.8,.741)
    cloth_edge(t.sub(a=180),.099,.376,.004,.934,.619,.339)
    t.instance('Pitcher',.503,.097,.003,-67.,1.,33.)
    t.instance('Bowl',.163,-.089,.005,22.,.783,36.)
    t.instance('BreadBatch3',-.201,-.074,.009,19.,.97,27.)
    t.instance('LampDish',-.49,.101,.003,13.,1.,35.)
    p.instance('Ware_Stool',-1.683,1.603,.003,23.,1.,26.)
    q.drum('Collision',-1.683,1.603,0.,.214,.417,n=9)
    p.instance('HerbPot0',-2.742,2.999,.833,-5.,.728,39.)
    sw.lamp(t.pt(-.484,.069,.347),'Oil',62,407,2090)
    f=table(p,q,2.364,1.952,.685,.606,.587)
    f.instance('LampDish',0,0,.001,34.,.907,37.)
    sw.lamp(f.pt(-.012,0,.337),'Oil',48,332,2110)
    sw.lamp(p.pt(.573,.692,2.383),'ShopDay',58,445,5830)


def fit(p,q,street):
    counters(p,q)
    street_front(p,q)
    loft(p.sub(z=UP),q.sub(z=UP))
    return residents(p,street)
