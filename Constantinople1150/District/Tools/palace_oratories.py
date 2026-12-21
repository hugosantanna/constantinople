"""Two oratories, a reliquary passage and the small baptismal chamber.

Artistic dress for a reconstructed circuit. Gaps are deliberate only in the
roof of the second oratory. The timber fall never blocks the walking lane.
"""
from math import sin,cos,tau,pi
import stonework as sw
from palace_daphne import LEVEL, breach, scatter
from palace_mason import shaft, lantern, foliage, pair, floor, wall, rail
from palace_stoa import band


def lamp_tree(p,q,x,y,n,glow):
    t=p.sub(x,y)
    t.drum('Porphyry',0,0,.0,.373,.134,10,top=.271,b=.017)
    t.lathe('Bronze',0,0,.131,[(0,.217),(.062,.232),(.128,.169),(.154,.095),
              (.287,.07),(.868,.034),(.938,.148),(1.007,.119),(1.16,.39),(1.23,.421)],18)
    t.drum('DullGold',0,0,1.359,.448,.031,n=24)
    t.drum('ClayLoam',0,0,1.39,.398,.023,n=18)
    for i in range(n):
        a=t.sub(a=360*i/n)
        r=a.rng.uniform(.12,.33)
        h=a.rng.uniform(.088,.421)
        a.drum('Ivory',0,r,1.389,.021,h,9,c=.895)
        a.rod('Cedar',(0,r,1.37+h),(0,r,1.412+h),.008,n=5)
        if glow and i%3==0:
            a.lathe('OilInAmber',0,r,1.403+h,[(0,.011),(.036,.019),(.106,.0)],8)
    if glow:sw.lamp(t.pt(0,0,1.7),'Oil',87,356,2040)
    q.drum('Collision',x,y,-.028,.418,1.415,11)


def worn_panel(p,x,y,z,w,h,yaw=0,missing=0):
    f=p.sub(x,y,z,yaw)
    f.box('Verde',0,0,.0,w+.13,.089,h+.116,.024,c=.773)
    f.box('PalaceDiaper',0,.044,.082,w,.064,h-.047,.012,c=.799)
    for side in (-1,1):
        f.box('Giallo',side*(w*.5-.018),.091,.075,.071,.084,h-.029,.012)
    for u in [.095,h]:
        f.box('Giallo',0,.094,u,w,.075,.073,.012)
    f.arch('Porphyry',0,0,h+.065,w*.505,.167,.154,18,rise=w*.299)
    f.arch('DullGold',0,.081,h+.077,w*.528,.117,.039,20,rise=w*.323)
    if missing:
        f.box('RegiaPatch',0,.107,h*.133,w*.8,.08,h*.761,.01,c=.79)
        for xx,zz in [(-.23,.276),(.161,.43),(.19,.601),(.042,.76),(-.131,.639)]:
            f.box('DaphnePlaster',xx*w,.154,zz*h,.184,.026,.142,.011,c=.64)
    else:
        f.rod('Giallo',(0,.093,h*.574),(0,.143,h*.574),w*.357,n=23)
        f.rod('Verde',(0,.119,h*.574),(0,.177,h*.574),w*.319,n=23)
        for a,b,z in [(.079,h*.355,h*.382),(w*.424,.087,h*.568)]:
            f.box('GoldVault',0,.191,z,a,.037,b,.009,c=.915)
        for i in range(12):
            a=i*tau/12
            f.round('DullGold',w*.269*cos(a),.199,h*.556+w*.269*sin(a),.033,.061,n=7)


def font(p,q):
    t=p.sub(-20.,335.)
    t.drum('Verde',0,0,.0,1.146,.085,n=8,a=22.5,b=.009)
    t.drum('Proconnesian',0,0,.08,1.058,.198,n=8,a=22.5,b=.026)
    t.lathe('Porphyry',0,0,.277,[(0,.973),(.084,.976),(.124,.796),(.194,.735),(.407,.713),
              (.512,.947),(.581,.973),(.63,1.06),(.686,1.038),(.686,.893),(.636,.875),
              (.432,.671),(.326,.4),(.321,.071)],8,a=22.5,smooth=False)
    t.drum('GroveRainPool',0,0,.61,.632,.043,n=16)
    t.ring('DullGold',0,0,.702,.731,.022,n=8,a=22.5)
    for i in range(8):
        a=t.sub(a=i*45)
        a.box('Ivory',0,.673,.463,.056,.077,.236,.009,c=.791)
        a.box('Ivory',0,.686,.582,.188,.078,.047,.009,c=.799)
    q.drum('Collision',-20,335,-.044,1.075,1.04,n=8,a=22.5)
    for x in (-23.249,-16.764):
        for y in (331.771,338.204):
            shaft(p,q,x,y,0.,3.422,.184,'Verde')
    lamp_tree(p,q,-17.903,337.668,11,True)
    lantern(p,-20,335.,5.83,.793,1.074,'Hood',116)


def ceiling(p,q,x,clr):
    # Brick barrel with multiple transverse ribs over a square side room.
    t=p.sub(x,335.)
    t.arch(clr,0,0,3.432,3.743,7.69,.326,n=30,rise=2.341)
    for y in (-3.207,0,3.207):
        t.voussoirs('OldBrick',0,y,3.418,3.551,.344,.291,21,'PaleBrick',3,rise=2.172)
    t.profile('ArchBrick',[(-4,5.86),(0,6.714),(4,5.86),(4,5.67),(0,6.118),(-4,5.67)],0,8.122)
    t.profile('UmberTiles',[(-4.18,5.961),(0,6.841),(4.18,5.961),(4.18,5.84),(0,6.681),
                            (-4.18,5.84)],0,8.514)
    q.box('Collision',x,335,5.681,7.932,7.99,.772)
    # Close the underside of both pitches over the two sides of the vault.
    for side in (-1,1):
        u=t.sub(a=0 if side<0 else 180)
        u.profile('OldBrick',[(-3.989,3.48),(-3.782,3.48),(-3.602,4.58),(-2.932,5.238),
                               (-1.9,5.781),(0,6.037),(0,6.423),(-3.989,5.753)],0,7.687)


def votive(p,q):
    for s in (-1,1):
        wall(p,q,-8+8*s,335.,7.716,.48,6.14,m='DaphnePlaster',a=90,base=-2.763)
    breach(p,q,-8,335,7.718,.477,6.11,[(0,2.211,2.789)],a=90,base=-2.734)
    breach(p,q,-12,331,24,.504,5.924,[(-8.,2.263,2.697),(1.,2.279,2.675)],base=-2.716)
    for x in (-4,-12,-20):
        floor(p,q,x-4,x+4,331,339,material='DaphnePaving',base=-2.719)
        p.drum('Verde',x,335,.006,2.357,.016,n=36)
        p.drum('MarbleCut',x,335,.016,2.184,.013,n=32)
        p.ring('Porphyry',x,335,.032,1.971,.019,n=36)
        p.drum('Porphyry',x,335,.026,1.137,.016,n=28)
        p.drum('Verde',x,335,.036,.95,.013,n=24)
        for j in range(12):
            a=p.sub(x,335,.019,j*30)
            a.drum('RedMarble' if j%2 else 'Giallo',0,1.514,.008,.315,.018,n=4,a=45)
    # Three different states of preservation.
    ceiling(p,q,-4,'PaleBrick')
    ceiling(p,q,-20,'RedBrick')
    worn_panel(p,-4,331.268,.51,2.112,2.452)
    for s in (-1,1):
        worn_panel(p,-4+s*2.467,331.272,.727,1.041,1.761)
        lamp_tree(p,q,-4+s*1.64,332.485,9,s<0)
    p.slab('MarbleCut',-4,331.981,1.191,2.087,.882,.168,.023,c=.825)
    for x in (-4.813,-3.187):
        p.drum('Verde',x,331.966,.018,.181,1.05,14,b=.03)
    q.box('Collision',-4,331.98,-.042,2.048,.9,1.275)
    p.instance('Pitcher',-4.427,331.98,1.19,133,k=.781,limit=38.)
    lantern(p,-4,335.,5.632,1.531,1.032,'Hood',137)
    # Deliberate local roof loss. The walls keep a ragged parapet, a
    # broken timber end and one scattering of voussoirs below.
    for x in (-14.845,-9.13):
        p.box('Cedar',x,335,4.439,.379,8.216,.403,.022,c=.644,grain=2)
        for j in range(16):
            y=331.5+j*.478
            w=p.rng.uniform(1.311,2.435)
            p.box('PalaceOak',x,y,4.838,w,.452,.108,.014,c=p.rng.uniform(.71,.97),grain=1)
            if j%3:p.box('WeatheredTiles',x,y,4.924,w-.23,.455,.147,.013,c=.77)
        q.box('Collision',x,335,4.421,1.637,8.0,.618)
    for j in (0,1,2):
        p.beam('PalaceOak',(-15.731+j*.191,336.246,4.51),
               (-13.736,337.326+j*.318,.142),.241,.267,c=.726,end=.713)
    q.box('Collision',-14.786,337.478,.011,2.184,1.629,2.811)
    scatter(p,q,-14.063,337.727,1.,28,.816)
    scatter(p,q,-9.372,337.625,.668,13,.365)
    for x in (-14.6,-13.92,-9.341):
        foliage(p,x,337.789,.042,6,1.452,.872)
    worn_panel(p,-12,338.697,.722,1.867,2.641,180,1)
    sw.lamp((-12.,334.741,LEVEL+3.821),'ShopDay',181,586,5870)
    lamp_tree(p,q,-12.754,332.,4,False)
    font(p,q)


def portico(p,q):
    floor(p,q,-24,-8,325,331,material='DaphnePaving',base=-2.710)
    wall(p,q,-24,328.,6.,.526,5.99,a=90,base=-2.631,m='DaphnePlaster')
    wall(p,q,-8,328.17,5.823,.514,4.25,a=90,base=-2.543,m='OldBrick')
    for x in (-23.487,-20.502,-17.498,-14.499,-11.493,-8.508):
        shaft(p,q,x,325.668,0.,2.978,.242,'Proconnesian')
        if x<-9:
            p.spandrel('ArchBrick',x+1.492,325.668,2.97,1.498,.589,4.29,rise=1.146)
            p.voussoirs('PaleBrick',x+1.492,325.668,2.976,1.394,.688,.197,15,'RedBrick',2,rise=1.075)
    rail(p,q,-24,325.53,-8,325.53,h=.982,base=-2.603)
    p.box('PalaceOak',-16,325.681,4.259,16.3,.64,.273,.016,c=.711)
    for j in range(26):
        x=-23.824+j*.629
        end=p.rng.uniform(328.466,331.12) if j in (5,6,7,8,9) else 331.271
        p.beam('Cedar',(x,325.,4.43),(x,end,4.43+.127*(end-325)),.174,.167,c=.708)
        p.beam('WeatheredTiles',(x,324.92,4.629),(x,end,4.629+.127*(end-325)),.632,.243,c=.816)
    q.box('Collision',-16,328.,4.35,16.16,6.38,.869)
    # Small casket, whole and spent tapers, clasp unfastened.
    p.box('Limestone',-15.199,330.19,-.023,2.476,.813,1.105,.017)
    p.slab('Proconnesian',-15.2,330.19,1.144,2.591,.919,.114,.018)
    t=p.sub(-15.21,330.19,1.144)
    t.box('PalaceOak',0,0,0,.987,.52,.484,.014,c=.878)
    for x in [-.429,-.282,.282,.429]:
        t.box('DullGold',x,0,.001,.057,.543,.51,.011)
    for z in (.021,.419):
        t.box('Bronze',0,0,z,1.033,.571,.046,.009)
    t.box('PalaceOak',0,.222,.43,.997,.109,.485,.011,c=.7)
    t.box('Giallo',0,-.296,.255,.136,.051,.171,.018)
    for i in range(13):
        t.drum('Ivory',t.rng.choice([-1,1])*t.rng.uniform(.558,1.119),t.rng.uniform(-.193,.175),
               0,.032,t.rng.uniform(.054,.244),9)
    q.box('Collision',-15.19,330.19,-.079,2.595,.912,1.35)
    lantern(p,-15.123,328.66,4.982,1.251,1.09,'Hood',147)
    lantern(p,-21.196,328.,4.877,1.177,1.06,'Flask',146)


def build(world):
    with pair('DaphneOratories',LEVEL) as (p,q):
        # Raised scarp behind the recovered upper walk.
        breach(p,q,-12.,339.,24.,.519,6.291,[(8.,2.514,2.879)],base=-2.722)
        wall(p,q,-24.,332.,2.103,.527,6.133,a=90,m='DaphnePlaster',base=-2.66)
        votive(p,q)
        portico(p,q)
    return dict(oratories=[[-4,335],[-12,335]],font=[-20,335],portico=[-16,328])
