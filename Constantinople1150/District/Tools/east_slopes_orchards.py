"""Shaded landings, wells and a basket room against the orchard wall."""
from math import cos, sin, tau

from east_fabric import deck
from east_magnaura_craft import bench, cistern, crossing, portal, roof, window
from east_magnaura_work import coffer
from east_slopes_craft import counter
from east_slopes_craft import frame, trough, vessel
from east_slopes_roads import A, C, MID, MARKET, PERGOLA
from palace_mason import pair, lantern


def pressroom(p,q):
    # Door faces the east court. The back wall receives the bundles of reeds.
    f,b=p.sub(227.987,394.355,0.,-90.),q.sub(227.987,394.355,0.,-90.)
    w,d,h=14.442,6.377,3.973
    for i in (-1,0,1):
        t,s=f.sub(i*w/3),b.sub(i*w/3)
        if i:
            window(t,s,w/3,h,1.167,1.416,1.835,.403,'OliveWash')
            t.box('Wood',1.871*i,0,-.018,.223,.631,h+.04,.013,grain=3)
        else:
            portal(t,s,w/3,h,2.481,2.714,.451,'OliveWash',.831)
    for i in (-1,1):
        t,s=f.sub(i*(w*.5-.195),-d*.5,0.,90.),b.sub(i*(w*.5-.195),-d*.5,0.,90.)
        window(t,s,d,h,1.266,1.526,1.414,.425,'PalatineBond')
        f.box('Cedar',i*(w*.5-.219),0.,.003,.201,.684,h-.044,.014,grain=3)
    for k in range(2):
        f.box('Wood',0.,-.26-k*5.95,3.667,w+.108,.216,.309,.015,grain=1)
    f.box('PalatineBond',0.,-d+.205,-.028,w,.419,h+.049,offset=True)
    b.box('Collision',0.,-d+.205,-.024,w,.437,h+.051)
    roof(f,b,0.,-d*.5,w,d,h,'StrawTiles',.373,.343)
    for x in (-4.61,0.,4.61):
        f.box('Cedar',x,-3.1,3.823,.141,6.57,.15,.011,grain=2)
        lantern(f,x,-3.129,3.799,.633,.832,'Hood',118,401)
    table=counter(f,b,3.757,-3.26,3.506,0.,'Flax')
    for i in range(5):
        table.rod('Ware_Straw',(-1.436,-.384+.162*i,.127),
                  (-.154,-.352+.17*i,.128),.112,n=9,end=.071)
    for i in range(2):
        table.instance('ReedBasket',.507+i*.727,-.017,.007,83.*i,k=1.31,limit=35.)
    # Cane stock and ties. Widths match the finished baskets on the racks.
    for i in range(3):
        x=-5.991+i*1.296
        f.slab('Cedar',x,-4.976,.172,1.245,1.464,.168,.016,grain=1)
        for j in range(11):
            a=tau*j/11
            u,v=.245*cos(a),.246*sin(a)
            f.rod('Ware_Straw',(x+u,-4.984+v,.146),(x+1.381*u,-5.136+1.257*v,
                  f.rng.uniform(1.744,2.472)),.046,n=6,end=.027)
        for z in (.449,1.114,1.538):
            f.ring('Rope',x,-4.98-z*.081,z,.247+z*.057,.026,n=10)
        b.box('Collision',x,-4.994,.026,1.254,1.421,2.149)
    for z in (.437,1.114,1.939):
        f.slab('Cedar',3.68,-5.487,z,5.714,.814,.061,.009,grain=1)
        for x in (1.727,2.689,3.681,4.674,5.64):
            f.instance('ReedBasket',x,-5.488,z+.005,x*79.,k=f.rng.uniform(1.21,1.56),limit=27.)
    for x in (.923,3.72,6.54):
        f.box('Wood',x,-5.197,.017,.102,.109,2.44,grain=3)
    b.box('Collision',3.661,-5.492,.014,5.841,.869,2.196)
    coffer(f,b,-5.391,-1.316)
    for i in (-1,1):
        f.instance('FH_Garden_grape',i*2.645,.254,.001,0.,k=1.103,limit=52.)
        f.instance('HerbPot1',i*3.667,.487,.003,63.*i,limit=46.)


def trellis(p,q):
    """A run of shade and slatted light. Keep the crossing open under it."""
    t,b=p.sub(241.1,C),q.sub(241.1,C)
    for side in (-1,1):
        x=side*2.832
        t.box('Cedar',x,0,3.328,.161,23.366,.172,.009,grain=2)
        for y in (-11.289,-6.781,-3.299,3.299,6.781,11.289):
            t.box('PalatineBlock',x,y,-.05,.391,.424,.424,.016,offset=True)
            t.box('Cedar',x,y,.361,.151,.163,3.057,.011,grain=3)
            t.box('DullIron',x,y,2.714,.178,.193,.099)
            b.box('Collision',x,y,.004,.323,.336,3.443)
            t.beam('PalaceOak',(x,y,2.461),(.671*x,y,3.292),.113,.096)
            t.instance('FH_Garden_ivy',x,y+.055,.007,0.,k=1.137,limit=51.)
            if side<0:
                t.box('PalaceOak',0.,y,3.291,6.353,.244,.214,.011,grain=1)
    for j in range(31):
        y=(j-15)*.763
        t.box('Wood',0.,y,3.493,6.636,.146,.136,.011,c=.768,grain=1)
    # Small planted intervals allow views across the retaining flights.
    for j in (-9.371,-5.318,5.274,9.367):
        t.instance('FH_Garden_rose',(-1 if j<0 else 1)*2.647,j,.008,69.,k=1.211,limit=41.)
        for side in (-1,1):
            t.instance('FH_GeorgeFlower'+str(round(abs(j))%3),side*2.679,j,3.558,
                       j*51.,k=1.534,limit=49.)
    for j in (-6.781,6.781):
        lantern(t,0.,j,3.303,.551,.875,'Flask',143,486)
    b.box('Collision',0.,0.,3.293,6.317,23.243,.371)


def basket_court(p,q):
    pressroom(p,q)
    trellis(p,q)
    for i,y in enumerate((385.132,404.16)):
        trough(p,q,224.378,y,4.717,2.61,'lean' if i else 'olive',scale=.863)
        trough(p,q,234.312,y,3.894,3.618,'olive' if i else 'tall',scale=.871+i*.361)
    cistern(p,q,232.191,400.304,1.457)
    bench(p,q,231.568,397.138,w=2.895)
    bench(p,q,232.542,390.981,w=3.414)
    for x in (224.826,228.571,232.722):
        p.instance('OpenCrate',x,408.956,.004,x*29.,k=1.119,limit=38.)
        p.instance('ReedBasket',x+.838,408.759,.005,x*37.,k=1.311,limit=38.)
    for x in (227.07,231.39):
        p.instance('FH_Garden_ivy',x,411.49,.008,180.,k=.921,limit=52.)
    for s in (-1,1):
        p.slab('PalatineBlock',232.668,C+s*1.648,.01,8.361,.19,.071,c=.747,offset=True)


def pocket(p,q,y0,y1,south,low):
    """Orchard half-landing with a small court and a planted verge above it."""
    opening=((229.1,3.412),)
    deck(p,q,220.4,237.4,y0,y1,MID,m='PaleFlags',
         n=opening if south else (),s=() if south else opening)
    # A second retaining ledge touches neither orchard gate.
    left,right=(y0+.21,y1) if south else (y0,y1-.21)
    z=-15.173
    deck(p,q,216.34,220.4,left,right,z,m='ClayLoam',rail_height=.534)
    u,v=p.sub(z=z),q.sub(z=z)
    n=2 if right-left<11. else 3
    for i in range(n):
        y=left+(i+.5)*(right-left)/n
        trough(u,v,218.501,y,2.638,2.543,
               'fork' if i%2 else 'broad',scale=.617+.066*(i%2==0))
    t,b=p.sub(z=MID),q.sub(z=MID)
    y=(y0+y1)/2
    tree='lean' if low==south else 'broad'
    trough(t,b,222.912,y,3.244,4.79,tree,scale=.947)
    trough(t,b,234.971,y,2.947,4.366,'fig' if tree=='lean' else 'fork',scale=.956)
    if low and not south:
        frame(t,b,229.1,y-1.44,6.674,8.147,3.627,'RoseTiles',bays=1)
        bench(t,b,229.017,y-4.364,w=3.971)
        bench(t,b,226.873,y-.419,90.,w=3.247)
    elif south and not low:
        cistern(t,b,229.137,y+2.644,1.377)
        bench(t,b,225.541,y+1.796,90.,w=3.316)
        bench(t,b,232.794,y+1.796,90.,w=3.327)
    else:
        y2=y1-1.239 if south else y0+1.304
        bench(t,b,228.99,y2,w=3.715)
        for i in (-1,1):
            t.instance('FH_Garden_iris',229.11+i*2.483,y2,.003,13.*i,k=1.217,limit=43.)
    for x in (226.649,231.671):
        t.instance('HerbPot1',x, y0+1.339 if south else y1-1.339,.005,x*13.,limit=37.)


def rise(p,q):
    for y0,y1,south,low in ((350.236,359.53,False,False),(368.47,380.704,True,False),
                            (416.726,432.53,False,True),(441.47,450.824,True,True)):
        pocket(p,q,y0,y1,south,low)
    for y in (364.,437.):
        for s in (-1,1):
            # Plant the retaining shoulders rather than leaving slots under
            # the stairs. Match each slope at its own landing face.
            v=y+s*3.836
            for u0,u1,z0,z1 in ((220.4,227.4,-13.6,MID),(230.8,237.4,MID,MARKET)):
                crossing(p,q,(u0,v,z0-.237),(u1,v,z1-.237),1.271,mat='ClayLoam',heel=-30.)
                for j in range(5):
                    r=(j+.5)/5
                    p.instance('FH_GeorgeFlower'+str(j%3),u0+r*(u1-u0),v,
                               z0+r*(z1-z0)-.261,61.*j,k=.972,limit=43.)
            # A hand lamp set between the crosswalk and the stair fence.
            x=227.733 if s<0 else 230.449
            f=p.sub(x,y+s*3.713,MID)
            f.box('PalatineBlock',0,0,.001,.394,.391,.489,.017,offset=True)
            f.box('Cedar',0,0,.483,.149,.154,2.433,grain=3)
            f.box('Wood',0,-s*.31,2.739,.102,.819,.098,.012)
            lantern(f,0,-s*.616,2.744,.199,.816,'Hood',112,487)
            q.box('Collision',x,y+s*3.713,MID,.381,.391,2.891)


def seed_garden(p,q):
    trough(p,q,241.69,289.41,5.917,2.724,'olive',scale=1.246)
    for x in (238.735,244.981):
        trough(p,q,x,295.419,2.191,5.337,'fork' if x<240 else 'fig',scale=.873)
        bench(p,q,x,300.127,w=2.538)
    trough(p,q,240.141,306.093,4.438,2.029,'fig',scale=.854)
    p.instance('FH_Garden_rose',245.649,306.818,.003,16.,k=1.39,limit=44.)
    bench(p,q,243.636,306.512,w=2.014)


def build():
    with pair('SlopeOrchards') as (p,q):
        rise(p,q)
    with pair('SlopePergola',PERGOLA) as (p,q):
        basket_court(p,q)
    with pair('SlopeGrafts',-19.66) as (p,q):
        seed_garden(p,q)
