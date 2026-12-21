"""Packing shelves, shaded rest spots and real-grade planting near the lanes."""
from math import atan2, cos, degrees, hypot, sin

from district_land import ground_z
from east_fabric import deck
from east_magnaura_craft import bench, portal, roof, window
from east_slopes_craft import counter, frame, loft, trough
from east_slopes_roads import A, B, C, MARKET
from east_slopes_service import glow_post
from palace_mason import pair, lantern


def mat_store(p,q):
    """The store opposite the long shed receives garden matting."""
    z=-25.214
    deck(p,q,288.653,293.94,318.78,328.573,z,m='PaleFlags',
         w=None,faces='NES')
    f=p.sub(289.271,323.669,z,90.)
    b=q.sub(289.271,323.669,z,90.)
    w,d,h=8.337,3.942,3.481
    portal(f,b,w,h,2.319,2.387,.412,'BuffWash',.754)
    f.box('OldBrick',0.,-d+.153,-.021,w,.326,h+.048,c=.847,offset=True)
    b.box('Collision',0.,-d+.153,-.016,w,.333,h+.056)
    for side in (-1,1):
        window(f.sub(side*4.,-d*.5,0.,90.),b.sub(side*4.,-d*.5,0.,90.),
               d,h,.891,1.376,1.472,.374,'PalatineBond')
        f.box('Wood',side*3.74,.122,.013,.144,.276,h-.01,.013,grain=3)
        f.box('PalatineBlock',side*2.688,.159,-.04,2.811,.216,.413,.017,c=.782)
        f.instance('FH_Garden_grape' if side<0 else 'FH_Garden_ivy',side*2.763,.282,
                   .015,0.,k=.96,limit=51.)
        t=counter(f,b,side*2.526,-2.996,2.363,0.,None,.765)
        for j in range(5):
            for i in range(2-j%2):
                u=-.923+j*.453
                t.rod('Ware_Straw',(u,-.336,.228+i*.399),(u,.351,.228+i*.399),.211,n=11)
                t.rod('Rope',(u,.069,.228+i*.399),(u,.125,.228+i*.399),.223,n=10)
        f.instance('ReedBasket',side*2.768,-1.142,.006,29.*side,k=1.285,limit=37.)
    loft(f,b,w,d,h,'ShellWash')
    roof(f,b,0,-d*.5,w,d,h+2.789,'UmberTiles',.468,.368)
    lantern(f,0.,-1.889,h-.259,.522,.803,'Hood',137,424)
    f.instance('OpenCrate',-3.708,.229,.005,-3.27,k=1.224,limit=43.)


def arbor(p,q):
    """A narrow vine garden between the packing store and the studio street."""
    z=-25.599
    deck(p,q,289.79,295.437,334.128,346.778,z,m='Setts',w=None,faces='NES')
    t,b=p.sub(z=z),q.sub(z=z)
    for y,k in ((336.532,'lean'),(344.285,'broad')):
        trough(t,b,292.551,y,3.639,2.383,k,scale=.793)
    bench(t,b,294.198,340.241,90.,3.424)
    for i in (-1,1):
        t.instance('FH_Garden_rose',291.119,340.333+i*1.246,.004,82.*i,k=1.173,limit=35.)
    glow_post(t,b,294.586,337.916,0.,90.)


def south_shed(p,q):
    z=-25.938
    deck(p,q,287.9,295.01,367.526,384.8,z,m='Setts',w=None,faces='NES')
    t,b=p.sub(291.463,376.129,z,90.),q.sub(291.463,376.129,z,90.)
    frame(t,b,0,0.,14.396,4.355,3.677,'WeatheredTiles')
    t.box('OldBrick',0,-2.129,-.005,14.446,.315,3.639,c=.857,offset=True)
    b.box('Collision',0,-2.129,.007,14.443,.342,3.637)
    for j in (-1,0,1):
        x=j*4.556
        t.box('Cedar',x,-1.945,.002,.212,.276,3.582,.016,grain=3)
        if not j:
            t.instance('FH_Garden_ivy',x,-1.743,.012,0.,k=1.162,limit=46.)
            bench(t,b,x,-.763,w=3.376)
        else:
            f=counter(t,b,x,-1.009,3.39)
            for i in range(4):
                u=-1.243+.786*i
                f.instance('ReedGreen' if j<0 else 'ReedFruit',u,-.046*(-1)**i,
                           .004,62.*i,k=1.254,limit=32.)
                f.instance('Bowl',u+.157,.341,.004,51.*i,k=.977,limit=24.)
    for x in (-6.515,6.512):
        t.instance('FH_Garden_rose',x,2.677,.004,x*38.,k=1.21,limit=38.)


# Low field walls keep the original fall of the hillside. Each short coping
# lies on the same pitch as the run of masonry below it.
def field_wall(p,q,xy):
    for (x,y),(u,v) in zip(xy,xy[1:]):
        z=float(ground_z(x,y))
        dz=float(ground_z(u,v))-z
        run=hypot(u-x,v-y)
        yaw=degrees(atan2(v-y,u-x))
        f,b=p.sub(x,y,z,yaw),q.sub(x,y,z,yaw)
        shape=[(0.,-.242),(run,dz-.242),(run,dz+.712),(0.,.712)]
        f.profile('OldBrick',shape,0,.362,c=.826)
        b.profile('Collision',shape,0,.398)
        n=max(1,round(run/1.816))
        for i in range(n):
            f.beam('Limestone',(run*i/n,0.,.711+dz*i/n),
                   (run*(i+1)/n-.011,0.,.711+dz*(i+1)/n),.407,.123,c=.822)
        f.box('PalatineBlock',0,0,-.088,.463,.481,.922,.021,c=.796,offset=True)


# Positions are tucked inside the hillside. Tree roots and foliage land on
# the authored relief even where the paving turns to meet old roads.
SPOTS=(
    (277.658,292.96,3,.927),(282.443,296.926,4,.927),(289.28,295.45,0,.701),
    (278.21,307.036,1,.741),(284.275,307.908,4,.747),
    (290.845,310.888,1,.742),(290.498,316.235,4,.684),
    (288.994,333.41,0,.551),(280.013,341.47,3,.73),(275.613,344.907,1,.823),
    (270.416,344.64,4,.698),(271.964,355.469,1,.617),
    (281.623,357.284,4,.756),(282.521,364.148,0,.896),
    (291.637,361.85,3,.816),(295.078,364.896,1,.751),
    (291.012,390.852,3,.847),(286.21,388.697,0,.781),
    (278.018,390.703,1,.749),(270.27,389.587,4,.714),
    (270.769,400.122,0,.914),(278.751,400.683,1,.838),
    (276.05,405.324,4,.816),(271.713,412.396,4,.987),
    (267.884,420.611,0,.774),(263.817,426.854,4,.883),
    (263.49,436.322,1,.801),(260.132,441.267,4,.674),
    (248.463,456.759,4,.868),(252.332,461.337,1,.793),
    (237.572,454.316,0,.828),(226.915,455.22,3,.993),
    (220.092,455.262,4,.878),(233.48,461.883,3,.866),
    (241.146,463.994,4,.74),(218.108,394.431,0,.741),
    (218.274,405.577,1,.886),(218.087,384.986,1,.732),
    (248.232,345.331,4,.845),(247.364,355.271,1,.756),
    (248.061,372.337,3,.823),(248.115,387.729,0,.726),
    (248.011,402.613,4,.847),(248.045,411.922,0,.814),
    (248.037,421.661,4,.897),(248.636,445.043,1,.751),
    (247.415,289.297,0,.536),(246.092,312.133,0,.648),
    (239.287,310.222,1,.577),(248.217,324.817,4,.745),
)


def park(p,q):
    for i,(x,y,s,k) in enumerate(SPOTS):
        z=float(ground_z(x,y))
        p.instance('DistantTree'+str(s),x,y,z-.019,47.037*i,k=k,limit=211.)
        q.drum('Collision',x,y,z-.09,.236*k,3.3*k,n=8)
        for j in range(3):
            a=p.rng.uniform(0.,6.28)
            u=x+.659*cos(a)
            v=y+.659*sin(a)
            key=('GroveFern','GroveGrass','FH_GeorgeFlower1')[(i+j)%3]
            p.instance(key,u,v,float(ground_z(u,v))-.019,p.rng.uniform(0.,360.),
                       k=p.rng.uniform(.851,1.335),limit=42.)
    for line in (
            ((284.291,292.128),(285.36,296.926),(289.753,298.746)),
            ((282.163,334.946),(282.54,341.754),(279.33,343.018)),
            ((289.226,361.651),(289.539,365.071),(295.473,365.799)),
            ((285.889,386.932),(286.729,391.133),(291.644,393.711)),
            ((268.03,402.511),(274.794,403.852),(278.166,405.64)),
            ((272.547,409.712),(270.397,414.997),(267.487,418.914)),
            ((261.267,429.317),(265.962,431.977),(264.147,436.533)),
            ((235.932,458.691),(242.011,459.538),(249.896,454.629))):
        field_wall(p,q,line)
    for x,y,a in ((284.493,313.111,90.),(290.652,350.068,180.),
                  (284.342,377.731,90.),(275.117,393.342,0.)):
        z=float(ground_z(x,y))
        glow_post(p,q,x,y,z,a)


def build():
    with pair('SlopeMats') as (p,q):
        mat_store(p,q)
        arbor(p,q)
        south_shed(p,q)
    with pair('SlopeMargins') as (p,q):
        park(p,q)
