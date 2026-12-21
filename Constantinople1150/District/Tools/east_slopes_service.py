"""Stair-side gardens and a service alley on the original hillside."""
from math import cos, pi, radians, sin

from district_land import ground_z
from east_fabric import deck
from east_magnaura_craft import bench, cistern, crossing, roof
from east_magnaura_work import coffer
from east_slopes_craft import counter, frame, trough, vessel
from east_slopes_roads import A, B, C, BASKETS, MARKET, THYME, LAUREL
from palace_mason import pair, lantern

SHED=-23.773
NURSERY=-24.518


def wall(t,x,y,w,h,turn):
    """Weathering and shallow blind arches on the downhill masonry."""
    f=t.sub(x,y,0.,turn)
    n=max(1,round(w/4.118))
    for j in range(n):
        a=f.sub(((j+.5)/n-.5)*w)
        d=w/n
        a.box('PaleBrick',-.442*d,.138,-h,.372,.419,h-.337,.014,offset=True,c=.692)
        a.box('PalatineBlock',-.441*d,.154,-.764,.564,.511,.373,.019,offset=True,c=.912)
        if h>3.24:
            a.arch('PalatineBlock',0.,.091,-2.111,d*.366,.349,.194,n=13,rise=1.07)
            a.arch('ArchBrick',0.,.086,-2.149,d*.377,.371,.111,n=11,rise=.962)
        if j%3!=0:
            a.instance('FH_Garden_Cascade'+str(j%3),0,.139,-.311,0.,k=.551+.076*(j%2),limit=64.)
    f.box('Limestone',0,.094,-.544,w,.237,.144,.014,c=.843,offset=True)


def glow_post(f,b,x,y,z=0.,a=0.):
    t=f.sub(x,y,z,a)
    t.box('PalatineBlock',0,0,-.067,.474,.458,.723,.018,c=.817,offset=True)
    t.box('Cedar',0,0,.632,.177,.169,2.286,.012,grain=3)
    t.box('Wood',0,.286,2.829,.144,.783,.129,.013,grain=2)
    t.beam('Wood',(0,.04,2.361),(0,.484,2.843),.088,.092)
    t.box('DullIron',0,0,2.474,.193,.193,.116)
    lantern(t,0,.539,2.829,.271,.731,'Hood',133,489)
    b.sub(x,y,z,a).box('Collision',0,0,.006,.384,.383,2.889)


def receiving(p,q):
    """Two flights with a common loading shed beneath the wax court."""
    deck(p,q,274.55,281.82,309.29,337.013,SHED,m='Setts',w=None,
         e=((318.8,3.782),(329.3,3.782)),faces='NES')
    for y,n,base in ((318.8,6,-24.812),(329.3,8,-25.074)):
        crossing(p,q,(281.82,y,SHED),(284.2,y,base),3.612,n,True)
    t,b=p.sub(z=SHED),q.sub(z=SHED)
    # A deep-roofed passage shelters the back of the houses.
    f,r=t.sub(277.898,323.469,0.,-90.),b.sub(277.898,323.469,0.,-90.)
    frame(f,r,0.,0.,24.767,4.426,3.462,'BurntTiles',bays=5)
    for i in (-1,0,1):
        x=i*7.811
        f.instance('OpenCrate',x,-1.167,.003,17.+i*9.,k=1.41,limit=36.)
        f.instance('Ware_Sack',x+.839,-1.227,.004,26.+i*27.,k=1.49,limit=41.)
        f.instance('Ware_Sack',x+1.453,-1.254,.003,44.+i*29.,k=1.133,limit=39.)
        r.box('Collision',x+.697,-1.239,.003,2.318,.641,.866)
        if i!=0:coffer(f,r,x-1.782,-1.218)
    for side in (-1,1):
        y=323.468+side*12.125
        t.instance('FH_Garden_rose',280.594,y,.004,y,k=1.116,limit=44.)
    t.instance('FH_Garden_ivy',274.736,321.369,0.,-90.,k=1.162,limit=64.)
    t.instance('FH_Garden_ivy',274.736,332.483,0.,-90.,k=1.011,limit=64.)
    # The upper gallery sits well above the lower court. Dress its return.
    high=p.sub(z=MARKET)
    wall(high,274.55,293.032,12.43,3.78,-90.)
    wall(high,274.55,306.852,4.373,3.747,-90.)
    wall(high,266.174,334.8,15.989,3.623,0.)
    for k in (-1,1):
        y=A+k*3.162
        glow_post(high,q.sub(z=MARKET),273.543,y,0.,90.)
    for y in (310.785,326.654):
        high.instance('FH_Garden_iris',273.392,y,.004,y,k=1.144,limit=49.)


def roses(p,q):
    # A walled group of propagation benches opens to the footpath.
    deck(p,q,268.691,277.62,373.66,388.48,NURSERY,m='Setts',
         e=((381.4,3.88),))
    crossing(p,q,(277.62,381.4,NURSERY),(280.395,381.4,-25.504),3.62,6,True)
    f,b=p.sub(z=NURSERY),q.sub(z=NURSERY)
    for i,y in enumerate((376.22,386.128)):
        trough(f,b,273.107,y,6.474,2.496,'broad' if i else None,scale=.794)
        for k in range(6):
            f.instance('FH_GeorgeFlower'+str((i+k)%3),270.628+k*.98,y+.56,
                       .359,k*77.,k=1.437,limit=39.)
    t=counter(f,b,270.488,381.217,4.667,-90.,'Flax')
    for j in range(5):
        t.instance('HerbPot'+str(j%3),j*.912-1.783,.032*(-1)**j,0.,j*83.,limit=31.)
    f.instance('OpenCrate',276.432,383.934,.008,-4.,limit=41.)
    f.instance('Hydria',275.635,383.671,.004,40.,k=1.314,limit=39.)
    for y in (379.174,383.338):
        f.instance('FH_Garden_rose',273.416,y,.003,33.,limit=41.)


def stocks(p,q):
    f,b=p.sub(z=BASKETS),q.sub(z=BASKETS)
    # Repacking under a common roof. A clear setback leaves room to turn.
    frame(f,b,274.043,362.691,8.104,8.282,3.939,'RussetTiles',bays=2)
    t=counter(f,b,274.337,360.257,4.137,0.,'WardEastCloth')
    for i,key in enumerate(('ReedFruit','ReedBasket','ReedGrapes','ReedGreen','ReedFruit')):
        t.instance(key,(-2+i)*.811,.003,.002,73.*i,k=1.279,limit=39.)
    for i in range(4):
        f.instance('OpenCrate',272.017+1.232*i,365.543,.003,8*i,k=1.371,limit=42.)
    b.box('Collision',273.852,365.543,.003,4.529,.786,.628)
    bench(f,b,278.206,362.88,90.,3.631)
    trough(f,b,264.428,345.953,2.569,4.451,'broad',scale=.867)
    trough(f,b,254.275,357.211,2.667,4.965,'lean',scale=.874)
    trough(f,b,263.799,368.776,4.531,2.863,'fig',scale=.892)
    bench(f,b,262.36,345.931,90.,3.011)
    bench(f,b,256.462,357.418,90.,3.422)
    f.instance('FH_Garden_iris',252.983,348.294,.003,10.,k=1.254,limit=49.)
    glow_post(f,b,265.93,354.142,0.,90.)
    wall(f,279.58,362.76,11.044,3.682,-90.)
    # The lower spring gives water carriers a second stopping point.
    f,b=p.sub(z=THYME),q.sub(z=THYME)
    cistern(f,b,262.221,386.946,1.356)
    trough(f,b,253.648,383.853,1.988,4.487,'lean',scale=.804)
    trough(f,b,263.166,401.799,1.991,5.774,'olive',scale=.926)
    bench(f,b,262.149,390.266,w=2.863)
    trough(f,b,253.591,399.82,1.638,3.943,None)
    glow_post(f,b,263.963,397.425,0.,90.)
    for x,y in ((263.963,388.922),(261.704,388.731)):
        f.instance('Hydria',x,y,.003,67.,k=1.274,limit=39.)
    f,b=p.sub(z=LAUREL),q.sub(z=LAUREL)
    trough(f,b,253.061,431.493,1.174,3.184,None)
    bench(f,b,257.385,431.306,90.,3.974)
    glow_post(f,b,257.492,439.972,0.,90.)


def build():
    with pair('SlopeService') as (p,q):
        receiving(p,q)
        roses(p,q)
        stocks(p,q)
