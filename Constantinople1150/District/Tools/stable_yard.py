"""A fictional stable on the bakery approach, in the Mangana terrace frame.

The open sheds face north. The approach from the quay arrives from the
west, so the rider sees the stable first and turns left towards home.
The earlier lane, door hinges and the slope below keep their own datums.
"""
from math import cos, sin, pi
from house import hipped_roof
from mason import Frame
from monastery_craft import (BRICK, STONE, TIMBER, WALL, arch_bay, pendant,
                             solid, tube)
from monastery_front_work import loop, hanging
from monastery_residence import eaves
from monastery_rooms import site, view
from monastery_site import at, pair, finish, frame, point
from monastery_terraces import low_wall
import stable_straw

SHED = Frame(None,-101.2,121.5,0.,180.)
FRONT = 3.24
EAVE = 3.87
POSTS = (-6.18,-2.06,2.06,6.18)
STALL = (0.,.37)
BLUE = 'OakBlue'
TAN = 'LeatherUmber'
WOOD = 'Cedar'
METAL = 'Iron'


def terrace(p,q):
    # The ground is about four metres lower here. Raise a short continuation
    # of the bakery court on arches. The lane below can still pass under it.
    solid(p,q,'TideRubble',0.,1.527,-.511,15.56,11.943,.465,.013,.847)
    solid(p,q,'TideFlags',0.,1.527,-.059,15.56,11.943,.044,.004,.784)
    for x in (-7.349,7.349):
        low_wall(p.sub(x,0.,0.,90.),q.sub(x,0.,0.,90.),-4.368,7.439,0.,h=.993)
    low_wall(p.sub(a=180.),q.sub(a=180.),-7.349,7.349,4.078,h=.999)
    for x in (-7.346,7.346):
        r,t=(a.sub(x,1.44,0.,-90. if x>0. else 90.) for a in (p,q))
        for pos in (-5.426,0.,5.426):
            solid(r,t,'TideRubble',pos,0.,-7.,.914,.857,6.576,.016,.859)
            r.box(BRICK,pos,.014,-1.94,1.046,.917,.219,.014,.728)
            r.slab(STONE,pos,0.,-1.647,1.12,1.01,.162,.018,c=.846)
        for pos in (-2.713,2.713):
            arch_bay(r.sub(pos),t.sub(pos),4.512,.847,-1.769,-.485,.918,
                     m='TideRubble',rim=.218,trim='TideLimestone')
    for x in (-2.425,2.425):
        solid(p,q,'TideRubble',x,-3.977,-7.,.926,.865,6.587,.018,.876)
    for x in (-4.884,0.,4.884):
        arch_bay(p.sub(x,-3.977,0.,180.),q.sub(x,-3.977,0.,180.),
                 3.974,.853,-1.874,-.469,1.035,m='TideRubble',rim=.191,trim=BRICK)
    for x in (-5.37,5.37):
        for y in (4.204,5.479,6.754):
            p.slab('TideLimestone',x,y,-.007,.371,1.25,.059,.011,c=.768)


def hall(p,r,q):
    terrace(p,q)
    # Separate the dry bedding from the open apron with a low stone curb.
    solid(p,q,'TideRubble',0.,0.,-.296,12.68,6.825,.277,.019)
    for i in range(3):
        at_x=(i-1)*4.12
        solid(p,q,stable_straw.STRAW,at_x,0.,-.025,4.118,6.657,.041,.008,.949)
    solid(p,q,'TideLimestone',0.,3.354,-.08,12.659,.267,.096,.012,.778)
    # Sides. Limewashed infill and thin blue-green rails over a stone plinth.
    for s in (-1,1):
        a,t=(k.sub(s*6.18,0.,0.,s*90.) for k in (p,q))
        solid(a,t,WALL,0.,0.,-.02,6.75,.356,1.281,.018,.773)
        solid(a,t,'TideLimestone',0.,0.,1.22,6.776,.397,.147,.017,.934)
        solid(a,t,'FG_Wash',0.,0.,1.345,6.65,.284,EAVE-1.345,.015,.754)
        for x in (-3.068,-1.087,1.087,3.068):
            a.box(TIMBER,x,0.,1.351,.193,.391,EAVE-1.51,.009,.734,grain=3)
        for z in (1.356,2.887):
            a.box(BLUE,0.,0.,z,6.494,.409,.193,.013,.918,grain=1)
    # Three high vents over the mangers, with rafters just below the tiles.
    wall=-3.223
    solid(p,q,WALL,0.,wall,.014,12.344,.367,2.084,.008,.77)
    solid(p,q,'TideLimestone',0.,wall,2.025,12.373,.416,.121,.011)
    for x in POSTS:
        half=.474 if abs(x)>4. else .948
        solid(p,q,'FG_Wash',x-(.237 if x>0. else -.237) if abs(x)>4. else x,
              wall,2.114,half,.354,1.626,.019,.742)
    for x in (-4.12,0.,4.12):
        solid(p,q,'FG_Wash',x,wall,3.179,3.175,.354,.673,.013,.868)
        for j in range(-6,7):
            p.box(TIMBER,x+j*.228,wall,2.125,.063,.089,1.132,.005,.708,grain=3)
        for z in (2.163,3.158):
            p.box(BLUE,x,wall,z-.058,3.211,.349,.116,.01,.825,grain=1)
    for x in POSTS:
        solid(p,q,'TideLimestone',x,FRONT,-.04,.442,.453,.453,.026,.871)
        solid(p,q,TIMBER,x,FRONT,.409,.25,.267,3.152,.013,.831,grain=3)
        p.box(BLUE,x,FRONT,3.23,.374,.397,.211,.009,.842,grain=1)
        for z in (.508,1.046,2.618,3.182):
            p.box(METAL,x,FRONT,z,.277,.288,.071,.009,.791)
        p.beam(WOOD,(x,FRONT,2.663),(x,FRONT-1.094,3.643),.149,.143,.764)
        for s in (-1,1):
            if abs(x+s)<6.2:
                p.beam(WOOD,(x,FRONT,2.651),(x+s*.926,FRONT,3.494),.154,.161,.762)
        r.rod(METAL,(x,3.364,1.083),(x,3.468,1.083),.032,n=9)
        loop(r,METAL,(x,3.458,.994),.082,.093,.013)
        p.box(TIMBER,x,0.,3.395,.215,6.864,.271,.016,.791,grain=2)
    p.box(TIMBER,0.,FRONT,3.325,12.966,.279,.257,.011,.717,grain=1)
    for x in (-2.06,2.06):
        # The stable boy can walk behind either partition. Leave enough
        # space at the front for approaching either side of a saddle.
        solid(p,q,TIMBER,x,.782,.006,.189,.193,1.447,.009,.776,grain=3)
        p.box(BLUE,x,.782,1.426,.228,.241,.101,.009,.931)
        for j in range(6):
            p.box(TIMBER,x,-1.188,.063+j*.211,.124,3.932,.199,.008,
                  .71+.065*(j%3),grain=2,offset=True)
        p.box(BLUE,x,-1.181,1.307,.174,3.915,.119,.013,.828,grain=2)
        q.box('Collision',x,-1.177,.014,.162,3.911,1.399)
    for x in (-4.12,4.12):
        pendant(p,x,1.929,2.387,3.662,.961,128,358)
    eaves(p,12.658,6.756,EAVE,19)
    hipped_roof(p,12.658,6.756,EAVE,.486,.389,tiles='MarlPans',detail=2,proxy=q)


def manger(p,r,q,x):
    # Open face of tilted bars in front of the hay. The lower ledge
    # collects short ears where the animal can nose them out.
    p,r,q=(k.sub(x,-2.829,.017) for k in (p,r,q))
    for i in (-1,1):
        p.box(WOOD,i*1.098,.316,0.,.138,.538,1.413,.015,.78,grain=3)
        p.beam(WOOD,(i*1.086,.21,.689),(i*1.086,.827,1.666),.132,.135,.845)
        p.rod(METAL,(i*1.089,.564,.845),(i*1.089,.627,.845),.026,n=8)
    for h,y in ((.328,.624),(.654,.617),(1.573,.805)):
        p.box(WOOD,0.,y,h,2.41,.129,.127,.011,.834,grain=1)
    p.box(TIMBER,0.,.452,.292,2.315,.557,.097,.008,.82,grain=1)
    for j in range(-7,8):
        p.beam(WOOD,(.136*j,.595,.665),(.136*j,.781,1.635),.049,.059,.832+.068*cos(j*4))
    q.box('Collision',0.,.354,.0,2.381,.893,1.665)
    for j in range(8):
        x=.243*(j-3.5)
        r.round('Grain',x,.227,1.139,.277,.518+.123*cos(j*7.3),n=10,c=.658+.103*sin(j*7.))
    for j in range(165):
        a=r.rng.uniform(-.937,.937)
        y=r.rng.uniform(.232,.482)
        h=r.rng.uniform(1.38,1.883)
        k=r.rng.uniform(-.154,.154)
        c=r.rng.uniform(.691,1.176)
        r.rod('Grain',(a,y,.613),(a+k,y+.197,h),.012,n=4,c=c,end=.14)
        if j%3==0:
            r.rod('Grain',(a+k,y+.18,h-.042),(a+k+.12,y+.451,h-.083),
                  .011,n=4,c=c,end=.16)
    for j in range(48):
        x=r.rng.uniform(-1.003,1.)
        y=r.rng.uniform(.315,.564)
        r.rod('StrawTips',(x,y,.395),(x+.094,y-.031,.411),.007,n=4)


def water(p,r,q):
    a,b,t=(k.sub(5.61,4.71,.0,90.) for k in (p,r,q))
    a.slab('TideRubble',0.,0.,.321,1.87,.65,.396,.031)
    a.slab(STONE,0.,0.,.409,2.059,.793,.114,.028)
    for s in (-1,1):
        a.box('TideLimestone',0.,s*.348,.375,2.072,.107,.312,.019,.756)
        a.box('TideLimestone',s*.976,0.,.383,.113,.599,.315,.021,.834)
    a.slab('Water',0.,0.,.592,1.848,.601,.041,.008)
    for i in range(3):
        b.ring('Water',-.648,-.027,.591,.074+i*.073,.004,n=26,sides=5)
    t.box('Collision',0.,0.,-.073,2.086,.801,.762)
    at(b,'Ware_Bucket',-1.406,-.038,-.011,14.,.966,limit=48.)
    t.drum('Collision',-1.406,-.038,-.028,.192,.441,n=12)
    b.rod(WOOD,(-.327,.406,.696),(.431,-.471,.708),.028,n=10)


def kit(p,r,q):
    # A wall trestle at one end holds spare tack. Rings in the straps
    # and a stitched, indigo-edged pad are visible from the entry.
    f,g,d=(a.sub(-5.748,.203,.019,-90.) for a in (p,r,q))
    f.box(WOOD,0.,-.137,1.894,3.36,.114,.19,.011,.797,grain=1)
    for i in (-1,0,1):
        x=i*.793
        f.rod('Pine',(x,-.149,1.994),(x,.223,2.031),.029,n=9)
        f.round('Bronze',x,.221,2.035,.034,n=9)
        g.box(TIMBER,x,-.06,1.943,.114,.128,.099,.013,.807)
        if i:
            for j in range(2):
                a=g.sub(x,.059+j*.056)
                loop(a,TAN,(0.,0.,1.529+.076*j),.174,.531-.073*j,.023,24,7)
                loop(a,'Bronze',(0.,0.,.999+.149*j),.056,.061,.012)
                a.box(TAN,-.151,.0,1.191,.058,.069,.138,.006,.775,grain=3)
                a.round('Bronze',-.152,.036,1.284,.014,n=8)
        else:
            loop(g,METAL,(x,.152,1.876),.118,.173,.02,21,6)
            hanging(g.sub(x,.149,1.761),.381,.799,'FG_Serge','Flax',4.)
    f.box(TIMBER,0.,.397,.966,2.586,.138,.111,.009,.803,grain=1)
    for x in (-1.084,1.084):
        f.box(WOOD,x,.396,0.,.101,.155,.986,.007,.733,grain=3)
        f.box('Iron',x,.397,.751,.12,.177,.038,.006)
    hanging(g.sub(.386,.486,1.091),.823,.649,'WardManganaCloth','Flax',2.,.221)
    hanging(g.sub(-.602,.483,1.093),.527,.791,'Flax','FG_Serge',.6,.233)
    d.box('Collision',0.,.219,.0,2.569,.557,1.094)
    a,b,t=(k.sub(5.416,-.32,.019,90.) for k in (p,r,q))
    for i,x in enumerate((-1.648,-.824,0.,.738,1.491)):
        at(b,'Ware_Sack' if i%2 else 'Ware_Barrel',x,0.,0.,38.*i,.81,limit=55.)
        t.drum('Collision',x,0.,0.,.311,.662,n=13)
    at(g,'Ware_Broom',-1.443,.127,.001,8.,limit=33.)
    at(b,'ReedGrain',-.798,.637,.0,-11.,limit=38.)
    at(b,'Ware_Basket_Shallow',.233,.669,.0,-19.,limit=33.)
    t.box('Collision',-.351,.618,.0,1.784,.68,.497)


def badge(p):
    # Hand-cut and painted long-eared head over the open bay.
    p=p.sub(0.,3.414,3.134)
    p.box(BLUE,0.,0.,-.283,1.831,.097,.611,.017,.891,grain=1)
    for z in (-.263,.285):
        p.box(WOOD,0.,.047,z,1.885,.029,.04,.006,.862,grain=1)
    for x in (-.885,.885):
        p.box(WOOD,x,.046,-.264,.041,.029,.571,.006,.767)
        for z in (-.182,.206):
            p.round('Bronze',x,.067,z,.017,n=7)
    # Profile faces the bakery side of the bend.
    outline=[(-.276,-.213),(-.191,-.042),(-.147,.077),(-.227,.229),
             (-.147,.195),(-.052,.103),(-.026,.233),(.021,.213),(.036,.085),
             (.177,.032),(.352,-.093),(.326,-.168),(.222,-.176),
             (.067,-.112),(.038,-.213)]
    p.profile('TideLimestone',outline,.067,.031,.837)
    p.round(METAL,.067,.089,.011,.021,n=10)
    p.round(TAN,.293,.094,-.117,.018,n=8)
    p.rod(TAN,(.152,.091,-.134),(.247,.091,-.017),.013,n=7)
    for s in (-1,1):
        for i in range(3):
            x=s*(.472+.114*i)
            for t in (-1,1):
                p.rod('Bronze',(x+.081*t,.073,.029),(x,.073,.084*t+.032),.016,n=6)


def build(world):
    stable_straw.register(world)
    a,b=pair('Stable')
    detail=frame('Tack',df=False)
    p,r,q=site(SHED,a,detail,b)
    hall(p,r,q)
    for x in (-4.12,.0,4.12):
        manger(p,r,q,x)
    water(p,r,q)
    kit(p,r,q)
    badge(p)
    finish(a,b)
    finish(detail,limit=57.)
    return dict(plan=[point(*SHED.pt(x,y,.0))for x,y in
                      ((-6.34,-3.418),(6.34,-3.418),(6.34,3.39),(-6.34,3.39))],
                stall=point(*SHED.pt(*STALL,.016)))


VIEWS = (
    view('Arrival',SHED,11.961,9.549,-141.,3.,83.),
    view('Shed',SHED,.147,10.718,-91.,4.,77.),
    view('Manger',SHED,.663,-.078,-108.,-13.,75.),
    view('Tie',SHED,1.106,4.627,-53.,-9.,61.,-.263),
    view('Bridles',SHED,-3.06,.641,-180.,-1.,73.),
    view('Apron',SHED,3.691,6.714,-47.,-19.,78.,-.234),
    view('Door',SHED,.6,5.489,38.,3.,82.),
    view('Stores',SHED,3.016,-.476,15.,-19.,81.),
    view('Under',SHED,-2.147,-11.283,99.,-2.,75.,-2.61),
    view('Mark',SHED,-.358,6.103,-81.,22.,61.),
    view('Lane',SHED,5.597,8.041,14.,-28.,82.,12.886),
)
WALK = [(-102.,103.66,0.),(-102.,112.071,0.)]+[
    SHED.pt(x,y,0.) for x,y in ((.0,6.),(.0,4.),(.0,1.82),(-1.157,1.198),
    (-1.08,-1.25),(-1.09,2.48),(-3.272,2.498),(-3.345,-.131),
    (-3.368,2.35),(-3.674,4.898),(-.477,5.079),(3.783,5.011),
    (3.468,2.031),(3.469,-.946),(3.548,1.593),(2.988,5.229),(.71,6.472))]
