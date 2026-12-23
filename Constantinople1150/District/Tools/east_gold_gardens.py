"""The two courts, south loggia terrace and stairs in district metres."""
from math import atan2, degrees, hypot, ceil, sin, cos, pi
import stonework as sw
from mason import Frame
from palace_mason import pair, flight
from east_gold_art import (
    SIDES, BOND, BLOCK, VEIN, VINE, GOLD, DARK, RED, GREEN, WHITE,
    SILVER, OAK, HIT, fascia, tile, octafoil, pendant, handrail)
from east_gold_state import settle
from east_gold_hall import EAST
from east_gold_chapel import PIN as CHAPEL

UP=-9.4
MID=-11.45
LOW=-13.5
SOUTH=-12.5
BOTTOM=-26.21
STONE='BoukoleonQuay'
PLINTH='BoukoleonPlinth'
SAND='RegiaPaving'


def foundation(p,q,x0,x1,y0,y1,z,finish=SAND):
    """Cut-and-fill enough to bury the bases at the east escarpment."""
    w,d=x1-x0,y1-y0
    x,y=(x0+x1)*.5,(y0+y1)*.5
    p.box(BOND,x,y,BOTTOM,w-.12,d-.12,z-BOTTOM-.322,c=.811)
    p.slab(BLOCK,x,y,z-.118,w-.044,d-.044,.218,c=.916)
    p.slab(finish,x,y,z,w,d,.121,c=.922)
    q.slab(HIT,x,y,z,w,d,z-BOTTOM)


def segment(p,q,x0,y0,x1,y1,z,outer=False,under=False):
    """Each protected edge has its own solid, scaled gameplay rail."""
    d=hypot(x1-x0,y1-y0)
    ang=degrees(atan2(y1-y0,x1-x0))
    x,y=(x0+x1)/2,(y0+y1)/2
    a=p.sub(x,y,z,ang)
    b=q.sub(x,y,z,ang)
    if not under:handrail(a,b,0,0,.003,d,1.044)
    if not outer:return
    # Interior is +Y. A line of battered piers and a bonded breastwork meet
    # the retaining masonry below the walking level, all inside the envelope.
    n=max(1,round(d/5.809))
    for j in range(n):
        s=(j+.5)*d/n-d*.5
        t=a.sub(s,.064)
        t.box(BLOCK,0,0,-9.118,.634,.68,8.916,c=.89)
        t.box(PLINTH,0,-.002,-10.692,.772,.699,3.141,c=.791)
        t.box(VEIN,0,-.006,-.564,.932,.723,.288,.011)
        if under:continue
        t.box(BOND,0,-.035,.067,.671,.516,1.079)
        t.box(VEIN,0,-.024,1.052,.733,.597,.163,.017)
        if j%2:
            t.drum(GREEN,0,-.024,1.205,.208,.084,10)
            t.round(VEIN,0,-.024,1.271,.158,.271,10)


def perimeter(p,q):
    # The seaward parapet stays open to the view. Preserve the supports
    # under the new guarded gates and walls in east_enclosure.
    for x0,x1,z in ((-21.62,4.78,UP),(11.22,36.86,UP),(37.22,52.78,MID),
                    (53.18,86.78,LOW),(93.22,118.62,LOW)):
        segment(p,q,x0,525.369,x1,525.369,z,True,under=True)
    for x0,x1,z in ((-21.62,4.78,SOUTH),(11.22,46.82,SOUTH),
                    (50.183,86.78,LOW),(93.22,118.62,LOW)):
        segment(p,q,x1,602.639,x0,602.639,z,True)
    for y0,y1,z in ((525.34,593.882,UP),(594.144,602.66,SOUTH)):
        segment(p,q,-21.621,y1,-21.621,y0,z,True,under=True)
    for y0,y1 in ((525.34,567.779),(574.221,602.666)):
        segment(p,q,118.631,y0,118.631,y1,LOW,True,under=True)
    for x0,x1,z in ((-21.713,2.98,UP),(13.021,36.811,UP),(37.14,52.853,MID)):
        segment(p,q,x1,593.76,x0,593.76,z)
    # The middle level is wider on either side of each staircase. The
    # lower flight meets a second railing at the top of the flanking drop.
    for y0,y1 in ((525.377,538.86),(547.14,573.86),(582.14,593.87)):
        segment(p,q,36.801,y0,36.801,y1,UP)
        segment(p,q,52.806,y0,52.806,y1,MID)
    for y in (543.,578.):
        for s in SIDES:
            segment(p,q,47.19,y+s*4.177,52.712,y+s*4.177,MID)
    for x in (2.824,13.176):
        segment(p,q,x,582.192,x,593.718,UP)


def build_terraces():
    with pair('GoldCurtainTerraces') as (p,q):
        foundation(p,q,-22,37,525,582,UP)
        foundation(p,q,-22,3,582,594,UP)
        foundation(p,q,13,37,582,594,UP)
        foundation(p,q,-22,47,594,603,SOUTH,STONE)
        foundation(p,q,50,53,594,603,LOW,STONE)
        foundation(p,q,53,119,525,603,LOW,'PaleFlags')
        for y0,y1 in ((525,539),(547,574),(582,594)):
            foundation(p,q,37,53,y0,y1,MID,STONE)
        for y in (543.,578.):
            foundation(p,q,43,47,y-4,y+4,MID,BLOCK)
            flight(p,q,43,y,MID,90,8.,6.,2.05,13,VEIN,BOTTOM,True)
            flight(p,q,53,y,LOW,90,8.,6.,2.05,13,VEIN,BOTTOM,True)
        flight(p,q,8,594,SOUTH,180,10,12.,3.10,20,BLOCK,BOTTOM,True)
        # The short last flight parallel to the south edge is inset. The
        # utility adds posts inside its width, so cap the 0.21 m margins.
        flight(p,q,50,598.50,LOW,90,8.56,3.,1.,6,VEIN,BOTTOM,True)
        for y in (594.11,602.89):
            foundation(p,q,47,50,y-.11,y+.11,SOUTH,VEIN)
        perimeter(p,q)


def band(p,x0,y0,x1,y1,z,w,mat=VEIN,edge=GREEN,t=.008):
    """Bounded processional walk with narrow edge inlays."""
    length=hypot(x0-x1,y0-y1)
    a=degrees(atan2(y1-y0,x1-x0))
    f=p.sub((x0+x1)*.5,(y0+y1)*.5,z,a)
    f.box(mat,0,0,-.025,length,w,t+.025,c=.881)
    for s in SIDES:
        f.box(edge,0,s*(w/2-.225),-.026,length,.219,t+.029,c=.89)
        f.box(WHITE,0,s*(w/2-.396),-.026,length,.082,t+.03)


def walkways(p):
    for x0,y0,x1,y1,w in ((8,525,8,529.32,5.37),(-18.47,529.1,33.48,529.1,4.916),
                           (-18.47,529.,-18.47,570.,4.48),(32.19,529.1,32.19,578.6,4.322),
                           (-18.4,549.39,-12.,549.94,3.93),
                           (-18.8,570.,-12.83,570.,4.75),
                           (-12.84,570.,-3.028,578.63,4.722),
                           (-3.138,578.55,36.98,578.55,4.41),
                           (8.,578.42,8.,581.99,6.6),(26.,543.,36.99,543.,5.766)):
        band(p,x0,y0,x1,y1,UP,w,BLOCK,RED,.007 if x0==x1 else (.014 if y0==y1 else .029))
    for x0,y0,x1,y1,w in ((53.01,543,108.67,543,5.45),
                            (90.,525.,90.,543.,5.39),
                            (60.,543.,60.,578.,5.361),
                            (53.01,578.,60.,578.,5.45),
                            (60.,578.,66.83,586.338,4.731),
                            (66.83,586.338,66.83,598.52,4.331),
                            (108.,543.,108.,598.46,4.874),
                            (108.,571.,119.,571.,5.388),
                            (50.01,598.52,110.157,598.52,5.31),
                            (90.,598.52,90.,603.,5.388)):
        band(p,x0,y0,x1,y1,LOW,w,STONE,GREEN,.008 if x0==x1 else (.014 if y0==y1 else .029))
    band(p,8.,594.04,8.,603.,SOUTH,5.574,t=.009)
    band(p,8.,598.54,46.987,598.54,SOUTH,5.412,t=.017)
    for y in (543.,578.):
        band(p,43.003,y,46.998,y,MID,5.419,VEIN,RED)
    # The carpets turn with the two buildings at their thresholds.
    f=p.sub(8.,554.,UP,EAST+90)
    band(f,0,17.862,0,27.361,0.,4.12,VEIN,GREEN,.021)
    t=p.sub(90.,571.,LOW,EAST+90)
    band(t,0,10.356,0,27.994,0.,4.237,VEIN,GREEN,.021)
    for x,y,z in ((8.,598.458,SOUTH),(32.188,543.,UP),(60.,543.,LOW),
                  (90.,543.,LOW),(108.,571.,LOW),(90.,598.52,LOW)):
        f=p.sub(x,y,z)
        octafoil(f,1.644,.022,(RED,VEIN,GREEN,WHITE),12)


def myrtle(p,x,y,index):
    """Two low cultivated forms, leaf tips flexing in the district wind."""
    name='FH_GoldMyrtle'+str(index)
    if name not in sw.mesh_records:
        f=Frame(sw.Piece(name,df=False,nanite=False))
        for j in range(19):
            d=j*2.399963
            l=.523*(1-(j/19)**2)**.5
            h=.317+.034*j+f.rng.uniform(-.061,.123)
            a=f.sub(a=degrees(d))
            a.rod('Stem',(0,0,-.024),(0,l,h),.014,c=.692,n=5,end=.31)
            for k in range(14):
                u=(k+5)/18
                r=a.sub(0,l*u,h*u,a=44+j*83+k*137.51)
                w=f.rng.uniform(.034,.078)
                reach=f.rng.uniform(.124,.244)
                rise=f.rng.uniform(-.017,.175)
                tint=(131,177,92) if index==0 else (146,168,73)
                shade=f.rng.uniform(.73,1.23)
                color=[tuple(min(255,int(ch*shade*scale)) for ch in tint)+(wind,)
                       for scale,wind in ((.44,0),(.92,18),(1.24,34),(.84,18))]
                r.face('ManganaVine',[(0,0,0),(w,.53*reach,.45*rise),(0,reach,rise),
                                      (-w,.55*reach,.39*rise)],color)
            if j%4==1:
                for k in range(5):
                    b=a.sub(0,l,h,a=k*72)
                    b.face('Linen',[(0,0,0),(.022,.044,.027),(.002,.076,.019),
                                     (-.021,.044,.028)],(223,211,163,24) if index==0 else (222,89,39,27))
                a.round('Giallo',0,l,h-.007,.015,.033,5)
        f.mesh.save(False)
    p.instance(name,x,y,.372,p.rng.random()*360.,p.rng.uniform(.799,1.178),limit=78)


def planters(p,q,x,y,z,w,d,trees=(),a=0):
    """Soil beds with clipped lower growth and irregular cypress crowns."""
    f=p.sub(x,y,z,a)
    b=q.sub(x,y,z,a)
    f.box(BLOCK,0,0,-.029,w,d,.356,.024,c=.873)
    f.box('ClayLoam',0,0,.306,w-.261,d-.261,.079,c=.806)
    b.box(HIT,0,0,-.064,w,d,.49)
    for s in SIDES:
        for h in (0,1):
            t,k=(w,d) if h==0 else (d,w)
            g=f.sub(a=h*90)
            g.box('Cipollino',0,s*(k/2-.088),.137,t-.008,.19,.119,.009)
            g.box(VEIN,0,s*(k/2-.093),.281,t-.024,.193,.154,.016,c=.898)
    for j,(dx,dy,v,r) in enumerate(trees):
        tree=('GroveCypressLean','GroveCypressHigh','GroveCypressFork')[v]
        f.instance(tree,dx,dy,.369,17.1+f.rng.random()*288.,r,limit=173.)
        b.drum(HIT,dx,dy,.34,.212*r,2.92*r,n=8)
    # Choose evergreen and herb modules from the existing city foliage library.
    nx=max(1,round((w-.74)/1.819))
    ny=max(1,round((d-.74)/1.794))
    for j in range(nx):
        for k in range(ny):
            u=((j+.5)/nx-.5)*(w-.196)
            v=((k+.5)/ny-.5)*(d-.213)
            myrtle(f,u,v,(j+k)%2)
            for s in SIDES:
                mat=f.rng.choice(('GroveFern','GroveRush','GroveGrass'))
                f.instance(mat,u+s*.528,v+f.rng.uniform(-.507,.507),.375,
                           f.rng.random()*360.,f.rng.uniform(.757,1.423),limit=56)


def phiale(f,b,k=1.,standalone=True):
    """A stepped phiale with bronze spouts over a veined open bowl."""
    a=f.sub(k=k)
    g=b.sub(k=k)
    a.lathe(PLINTH,0,0,0,[(0,1.21),(.136,1.206),(.177,1.136),
            (.228,.967),(.247,.754),(.313,.638)],16,c=.846)
    a.lathe(GREEN,0,0,.285,[(0,.392),(.088,.408),(.187,.288),
             (.508,.261),(.627,.369),(.71,.581)],14)
    a.lathe(VEIN,0,0,.931,[(0,.448),(.148,.922),(.284,1.013),
            (.344,1.01),(.401,.942),(.299,.897),(.088,.348)],26)
    a.ring(GOLD,0,0,1.216,1.011,.022,24,5)
    a.drum('Water',0,0,1.218,.91,.067,n=24)
    a.lathe('Bronze',0,0,1.266,[(0,.207),(.127,.141),(.436,.094),
              (.497,.192),(.549,.209),(.631,.127),(.674,.058)],12)
    for j in range(4):
        r=a.sub(a=j*90)
        r.rod('Bronze',(0,.074,1.841),(0,.293,1.726),.053,n=7)
        r.rod('Water',(0,.292,1.724),(0,.321,1.283),.016,n=6,end=.684)
        r.ring('GroveRainPool',0,.321,1.285,.139,.008,12,4)
    if standalone:g.drum(HIT,0,0,.004,1.18,1.313,n=12)


def reservoir(p,q,x,y,z,w,d,ang):
    f=p.sub(x,y,z,ang)
    b=q.sub(x,y,z,ang)
    f.box(PLINTH,0,0,-.041,w,d,.579,.036,c=.84)
    f.box('Water',0,0,.512,w-.327,d-.317,.034)
    b.box(HIT,0,0,-.031,w,d,.689)
    for s in SIDES:
        for h in (0,1):
            l,k=(w,d) if h==0 else (d,w)
            g=f.sub(a=h*90)
            g.box(BLOCK,0,s*(k/2-.116),.481,l,.274,.174,.017)
            g.box(GREEN,0,s*(k/2-.092),.227,l-.009,.246,.143,.013)
            g.box(WHITE,0,s*(k/2-.106),.617,l-.054,.341,.091,.014)
        for j in range(4):
            a=f.sub(s*(.687+.163*j),0,.548)
            a.ring('GroveRainPool',0,0,0,.071+.101*j,.009,14,4)
    phiale(f.sub(z=.312),b.sub(z=.312),1.099,False)
    for s in SIDES:
        for j in range(3):
            f.instance('GroveRush',s*(w*.5-.613),j*.511-.498,
                       .439,f.rng.random()*360.,.735,limit=69)


def columns(f,b,length,d,n,top,stone,roof):
    """Open pair of parallel porticoes under a shallow tiled ridge."""
    lane=length/n
    for s in SIDES:
        for j in range(n+1):
            u=lane*j-length*.5
            t=f.sub(u,s*d*.5)
            t.box(WHITE,0,0,.011,.596,.613,.214,.021,c=.86)
            t.lathe(stone,0,0,.193,[(0,.278),(.123,.277),(.239,.218),
                    (top-.693,.158),(top-.552,.192),(top-.502,.177),
                    (top-.313,.294)],12)
            t.box(VEIN,0,0,top-.143,.652,.633,.166,.018,c=.922)
            t.drum('Giallo',0,0,top-.479,.211,.065,n=12)
            b.box(HIT,u,s*d*.5,.009,.481,.481,top)
        for j in range(n):
            u=lane*(j+.5)-length*.5
            f.spandrel(VEIN,u,s*d*.5,top,lane*.5,.443,top+1.34,12,rise=1.047)
            f.voussoirs(BLOCK,u,s*d*.5,top,lane*.5-.033,.508,.149,9,
                        'Giallo',rise=1.012)
        b.box(HIT,0,s*d*.5,top,length+.51,.446,1.393)
        f.box(WHITE,0,s*d*.5,top+1.284,length+.652,.614,.169,.018)
        t=f.sub(a=90)
        profile=[(s*(d/2+.711),top+1.315),(0,top+2.132),
                    (0,top+2.284),(s*(d/2+.711),top+1.517)]
        t.profile(roof,profile,0,length+.842,.934)
        b.sub(a=90).profile(HIT,profile,0,length+.842)
        for j in range(n*4+1):
            x=(j/(n*4)-.5)*length
            f.beam(roof,(x,0,top+2.288),(x,s*(d/2+.709),top+1.529),.058,.065)
        for v in SIDES:
            f.beam(OAK,(v*(length/2+.349),0,top+2.086),
                   (v*(length/2+.349),s*(d/2+.642),top+1.306),.193,.216,c=.86)
    for j in range(n+1):
        u=(j/n-.5)*length
        f.box(OAK,u,0,top+1.318,.189,d+.873,.247,.023,c=.818)
    f.box(OAK,0,0,top+1.995,length+.951,.189,.253,c=.838)
    for j in range(n):
        if j%2==0:pendant(f,lane*(j+.5)-length*.5,0,top-.016,.181,2.117,68)


def atrium(p,q):
    f=p.sub(*CHAPEL,a=EAST+90)
    b=q.sub(*CHAPEL,a=EAST+90)
    for s in SIDES:
        a=f.sub(s*5.592,16.258,a=90)
        c=b.sub(s*5.592,16.258,a=90)
        columns(a,c,10.62,3.018,3,2.882,'Cipollino','BurntTiles')
        settle(a,c,-1.949,.815*s,.031,2.448)
        settle(a,c,1.782,.815*s,.031,2.381)
        a.slab(VEIN,0,0,.017,11.136,3.692,.116,c=.951)
        f.box(GREEN,3.489*s,16.137,-.015,.09,11.261,.043)
        f.box('Giallo',3.336*s,16.137,-.012,.056,11.261,.037)
    phiale(f.sub(-2.86,16.379),b.sub(-2.86,16.379),.731)
    for s in SIDES:
        planters(f,b,2.866,16.347+s*2.663,.018,1.239,3.373)


def gardens(p,q):
    # Pockets of greenery, not a continuous belt around either monument.
    for x,y,z,w,d,trees in (
        (-12.66,537.83,UP,4.73,6.56,[(0,-1.44,0,.846),(.12,1.691,1,.735)]),
        (-4.42,534.43,UP,5.21,2.91,[]),
        (26.946,535.587,UP,3.69,5.327,[(.08,-.246,2,.72)]),
        (29.018,564.57,UP,2.847,8.616,[(0,2.,0,.827)]),
        (-8.109,586.345,UP,8.976,4.847,[(-2.183,-.227,1,.793),(2.031,.333,0,.747)]),
        (21.817,588.012,UP,6.955,4.702,[(-1.986,0,2,.749)]),
        (32.442,587.186,UP,4.509,6.871,[]),
        (45.112,531.966,MID,9.487,4.371,[(-2.297,0,1,.80),(2.42,.222,0,.842)]),
        (44.588,569.794,MID,9.267,3.485,[]),
        (43.963,586.776,MID,7.967,3.615,[(0,0,0,.884)]),
        (60.138,533.352,LOW,5.661,6.376,[(0,-1.46,2,.755)]),
        (73.433,530.04,LOW,13.87,3.486,[(-4.534,0,0,.83),(4.731,0,1,.72)]),
        (99.877,533.293,LOW,7.457,5.376,[(-.262,.07,0,.912)]),
        (111.897,534.166,LOW,4.848,8.953,[]),
        (69.27,566.38,LOW,5.844,4.54,[(0,0,2,.692)]),
        (87.612,551.511,LOW,6.932,4.517,[(2.005,.229,0,.863)]),
        (100.312,552.911,LOW,4.927,7.352,[(0,1.429,1,.828)]),
        (114.057,560.947,LOW,4.049,6.737,[]),
        (114.128,589.443,LOW,4.511,9.442,[(0,-2.43,2,.842),(0,2.49,0,.843)]),
        (84.217,590.662,LOW,7.852,4.639,[(1.829,.122,1,.733)]),
        (58.12,589.243,LOW,4.113,6.665,[(0,.488,0,.719)])):
        planters(p,q,x,y,z,w,d,trees)
    for x,y,z,w,d,a in ((44.97,558.779,MID,10.64,4.113,90),
                        (73.391,554.876,LOW,11.691,4.582,-22),
                        (98.218,588.09,LOW,10.094,4.32,0)):
        reservoir(p,q,x,y,z,w,d,a)
    for x,y,z,ang in ((-17.117,588.21,UP,90),(21.782,583.967,UP,0),
                      (19.91,526.295,UP,0),(48.341,560.31,MID,90),
                      (63.983,556.035,LOW,90),(98.44,537.782,LOW,0),
                      (104.98,574.387,LOW,90),(93.62,591.41,LOW,0)):
        settle(p,q,x,y,z+.014,2.61,ang)
    # A long gallery on the arrival axis, with places to wait out of the sun.
    s=p.sub(74.186,537.217,LOW)
    u=q.sub(74.186,537.217,LOW)
    columns(s,u,17.618,3.879,5,3.216,'Pavonazzetto','HallPans')
    for x in (-5.277,0,5.277):settle(s,u,x,-1.04,.019,2.484)


def build_gardens():
    build_terraces()
    with pair('PharosCourt') as (p,q):
        walkways(p)
        atrium(p,q)
    with pair('GoldCypress') as (p,q):
        gardens(p,q)
