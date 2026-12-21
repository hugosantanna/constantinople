"""Secured approach to the lower palace, First Hill only.

The wall and lodges sit on the edges of the new terraces. The historical
boundary and the way in via the Kathisma cannot be reconstructed to this
precision. See Docs/EastEnclosure.md. All coordinates are game metres.
"""
from math import pi, sin, cos, ceil

from east_fabric import travel
from house import hipped_roof
from palace_mason import pair, floor, rail, lantern
from palatine_dress import dress, frieze

BOND='PalatineBond'
ASHLAR='PalatineBlock'
WHITE='PalatineVein'
OAK='PalaceOak'
GREEN='Verde'
IRON='DullIron'
HIT='Collision'
Y=525.38
RAMPART=-3.15
STAIR=-8.25
FIRST=-9.4
SECOND=-13.5
SIDES=(-1.,1.)
FOOT=522.65
GATES=(8.,90.)
# Flanking lodges project 1.42 m into the gardens. The upper landing of
# each stair turns beside the parapet. Keep all of these coordinates shared
# with the inspection paths.
ASCENTS=(((26.06,FOOT,STAIR),(40.75,FOOT,RAMPART)),
         ((82.821,FOOT,STAIR),(68.131,FOOT,RAMPART)))


def course(p,x,y,z,w,d,tint):
    p.box(WHITE,x,y,z,w,d,.154,.008,c=tint,chip=.53)
    p.box('ArchBrick',x,y,z-.246,w-.026,d-.058,.231,c=.816)


def crenel(p,q,a,b,y,outward=True):
    """The solid behind the merlons ends below the visitor's eye."""
    w=b-a
    x=(a+b)*.5
    if w<.2:return
    h=.796 if outward else .875
    p.box(BOND,x,y,-.028,w,.408,h+.018,c=.884)
    q.box(HIT,x,y,-.017,w,.417,h+.114)
    p.box(ASHLAR,x,y,h-.019,w,.443,.139,.009,c=.91)
    if not outward:return
    n=max(1,round(w/2.27))
    for j in range(n):
        u=a+(j+.5)*w/n
        width=min(1.21,w/n*.611)
        p.box(BOND,u,y,h+.108,width,.398,.852,c=.791+(j%5)*.035)
        p.box(WHITE,u,y,h+.904,width+.062,.438,.126,.013,c=.83,chip=.614)
        q.box(HIT,u,y,h,width,.409,1.016)


def curtain(p,q,a,b,datum):
    """Two outward masonry faces. The walking surface remains continuous."""
    width=b-a
    x=(a+b)*.5
    top=RAMPART
    foot=datum-.727
    p.box(BOND,x,Y,foot,width,2.169,top-foot-.213,c=.897)
    p.slab('TidePaleFlags',x,Y,top,width,2.478,.247,c=.901)
    q.slab(HIT,x,Y,top,width,2.436,top-foot)
    step=max(1,round(width/7.1))
    for s in SIDES:
        y=Y+s*1.102
        t=p.sub(x,y,datum,0. if s>0 else 180.)
        height=top-datum
        dress(t,0,0,-.19,width-.034,1.643,4,.931,.086,tint=.875)
        course(t,0,.011,1.61,width,.197,.837)
        course(t,0,.029,height-.548,width,.222,.868)
        for i in range(step):
            u=(i+.5)*width/step-width*.5
            if s<0 and 19.<x-u<86.2:
                # No projected piers behind the two stairs.
                continue
            t.box(ASHLAR,u,.013,-.393,1.34,.486,height+.042,c=.767)
            for v in (.131,1.71,height-.783):
                t.box(WHITE,u,.075,v,1.463,.512,.192,.016,c=.756)
            t.box(BOND,u,.159,1.953,.831,.283,height-2.84,c=.821)
        if s>0:
            crenel(p.sub(z=top),q.sub(z=top),a,b,Y+1.027,False)


def wings(p,q):
    for a,b,z in ((-21.77,2.182,FIRST),(13.818,21.991,FIRST),(21.991,37.,FIRST),
                  (37.,53.,-11.45),(53.,84.182,SECOND),(95.818,118.774,SECOND)):
        curtain(p,q,a,b,z)
    t=p.sub(z=RAMPART)
    g=q.sub(z=RAMPART)
    for a,b in ((-21.77,2.182),(13.818,40.747),(44.148,64.733),
                (68.136,84.182),(95.818,118.774)):
        crenel(t,g,a,b,Y-1.027)
    for edge in (-21.552,118.552):
        rail(t,g,edge,Y-1.031,edge,Y+1.032,0.,1.146)
    for j,(start,end) in enumerate(ASCENTS):
        travel(p,q,start,end,2.452,WHITE,STAIR-.57)
        x=end[0]
        s=1 if not j else -1
        outer=x+s*3.4
        a,b=sorted((x,outer))
        floor(p,q,a,b,FOOT-1.232,Y-1.154,RAMPART,'TidePaleFlags',STAIR-.637)
        # The rail faces are flush with the top of the last stair.
        rail(t,g,a,FOOT-1.213,b,FOOT-1.213,0.,1.062)
        rail(t,g,outer,FOOT-1.213,outer,Y-1.015,0.,1.061)
        for i in range(2):
            p.box(ASHLAR,(a+b)*.5,FOOT-1.223,STAIR+1.61*i,3.401,.144,.143,.009,c=.791)
        # Narrow red and white lines let the two entry steps read from above.
        p.slab('RedMarble',x+s*1.668,FOOT,RAMPART+.006,.143,2.16,.017,c=.865)
        p.slab(WHITE,x+s*1.668,FOOT+1.723,RAMPART+.006,.143,1.271,.017,c=.81)


def gate_leaf(p,side,h):
    """An iron-bound double leaf folded against the tunnel jamb."""
    f=p.sub(2.71*side,.15,0.,side*90.)
    for j in range(10):
        f.box(OAK,(j-4.5)*.263,0.,.059,.258,.14,h-.075,.007,
              c=.716+.026*(j%5),grain=3,offset=True)
    for j in (-1.,1.):
        f.box(IRON,j*1.264,.074,.077,.074,.063,h-.099,.009,c=.721)
    for z in (.114,.903,h*.52,h-.839,h-.174):
        f.box(IRON,0,.087,z,2.647,.08,.119,.006,c=.841)
        for i in range(-4,5):
            x=i*.266
            f.rod('Bronze',(x,.124,z+.058),(x,.154,z+.058),.024,n=7)
    for i in range(3):
        f.drum(IRON,-side*1.318,.049,.194+i*(h-.531)*.5,.078,.262,n=10)
    f.box('Bronze',side*.982,.151,1.139,.193,.083,.263,.014,c=.799)
    for j in range(14):
        def point(k):
            return (side*.982+.112*cos(pi*k/7.),.208,1.162+.117*sin(pi*k/7.))
        f.rod('Bronze',point(j),point(j+1),.019,n=7)


def throat(p,q,x,z):
    t=p.sub(x,Y,z)
    g=q.sub(x,Y,z)
    r=2.85
    span=RAMPART-z
    spring=3.657 if z==FIRST else 5.392
    depth=4.806
    rise=1.796 if z==FIRST else 2.39
    for s in SIDES:
        u=s*(r+5.818)*.5
        t.box(BOND,u,0.,-.728,5.818-r,depth,span+.526,c=.819)
        g.box(HIT,u,0.,-.728,5.818-r,depth,span+.728)
        g.box(HIT,s*2.738,.148,-.028,.263,2.826,spring+.091)
        gate_leaf(t,s,spring-.052)
    t.spandrel(BOND,0,0,spring,r,depth,span-.224,n=29,rise=rise,c=.739)
    g.box(HIT,0,0,spring,2*r,depth,span-spring)
    t.slab('TidePaleFlags',0,0,span,11.636,depth+.311,.246,c=.853)
    # On the stair side the first lintel is deliberately high enough for
    # visitors on the sloped approach. No ornament interrupts that slope.
    for s in SIDES:
        f=t.sub(0.,s*depth*.5,a=0. if s>0 else 180.)
        for side in SIDES:
            u=side*4.335
            dress(f,u,.002,-.12,2.925,spring+.1,ceil(spring/.451),.863,.097,tint=.911)
            f.box(WHITE,side*3.037,.057,-.31,.355,.366,spring+.33,.013,c=.942)
            f.box('Porphyry',side*3.046,.255,.031,.109,.059,spring-.063,.007,c=.82)
            f.box(WHITE,side*3.126,.134,spring-.142,.853,.541,.213,.021,c=.91)
            for v in (.22,.47):
                f.box(ASHLAR,side*3.211,.133,v,.786,.452,.235,.022,c=.77)
            # Slots are deeply set in the marble surround of a blind panel.
            f.box(ASHLAR,side*4.626,.071,spring+.14,1.176,.367,1.628,.026,c=.819)
            f.box('Black',side*4.626,.261,spring+.443,.133,.035,.931,c=.38)
        f.voussoirs('ArchBrick',0,.091,spring,r,.197,.388,n=29,accent=WHITE,every=3,rise=rise)
        f.arch(WHITE,0,.081,spring,r+.381,.227,.128,n=35,rise=rise+.386)
        frieze(f,0,.133,span-.65,11.581,.342,.968)
    lantern(t,0,0,spring+rise-.064,1.46,1.24,power=173,reach=692)


def lodge(p,q,x):
    """Open end arches on the walk. Two timber roofs break the skyline."""
    t=p.sub(x,Y,RAMPART)
    g=q.sub(x,Y,RAMPART)
    crown=x==GATES[0]
    h=4.036 if crown else 3.376
    # A watch window on either side faces the incoming streets and gardens.
    for s in SIDES:
        side=s*2.214
        t.box(BOND,0,side,0.,11.636,.36,.814,c=.81)
        g.box(HIT,0,side,0.,11.636,.36,.953)
        t.box(WHITE,0,side,.791,11.689,.49,.129,.012,c=.888)
        for i in (-2,-1,0,1,2):
            u=i*2.31
            t.spandrel(BOND,u,side,2.579,.897,.362,h,n=15,rise=.671,c=.936)
            t.voussoirs(WHITE,u,side+s*.204,2.579,.901,.121,.176,17,
                        accent='ArchBrick',every=2,rise=.671)
        t.box(BOND,0,side,h-.133,11.636,.441,.213,c=.89)
        g.box(HIT,0,side,2.579,11.636,.389,h-2.579)
        for j in range(6):
            u=2.31*(j-2.5)
            w=.522 if j in (1,2,3,4) else .456
            if j in (0,5):u=.964*u
            t.box(ASHLAR,u,side,.836,w,.481,h-.845,c=.846)
            t.box(WHITE,u,side,2.398,w+.139,.59,.192,.012,c=.89)
            t.box(GREEN,u,side,1.136,w+.027,.512,.081,.009,c=.775)
            g.box(HIT,u,side,.785,w,.504,h-.791)
        for a in SIDES:
            # Keep a place for the night watch just inside the windows.
            t.box(OAK,a*3.104,1.704*s,.438,2.526,.387,.092,.014,grain=1,c=.731)
            for edge in (-.932,.932):
                t.box(OAK,a*3.104+edge,1.704*s,.004,.149,.321,.447,.012,c=.842,grain=3)
            g.box(HIT,a*3.104,1.704*s,.001,2.53,.395,.499)
        if crown:frieze(t.sub(0.,side,a=180. if s<0 else 0.),0,.255,h-.397,11.682,.299,.866)
        t.box(OAK,0,side,h-.016,12.165,.574,.223,.017,c=.768,grain=1)
    for u in (-5.546,-2.772,0.,2.772,5.546):
        t.box(OAK,u,0,h-.297,.21,5.711,.239,.013,c=.751,grain=2)
        for s in SIDES:
            t.beam(OAK,(u,1.912*s,h-1.014),(u,1.048*s,h-.128),.137,c=.78)
    for u in (-4.184,4.184):lantern(t,u,0,h-.109,.843,.827,power=156,reach=622)
    hipped_roof(t,11.739,4.831,h+.142,over=.569,pitch=.499 if crown else .454,
                end=.486,tiles='Tiles',detail=1,proxy=g)


def flank(p,q,x,start,end,z,direction):
    # The enclosure turns with the terraces, leaving the gate in the east
    # wall and the southern views to the harbour open.
    s=direction
    length=end-start
    centre=(end+start)*.5
    h=3.771
    p.box(BOND,x,centre,z-.24,1.053,length,h+.214,c=.913)
    q.box(HIT,x,centre,z-.248,1.064,length,h+.41)
    for v in (.338,1.503,h-.337):
        p.box(ASHLAR,x,centre,z+v,1.181,length,.161,c=.803)
    p.box(WHITE,x,centre,z+h-.037,1.252,length,.198,.012,c=.818)
    n=max(1,round(length/5.723))
    for j in range(n):
        y=start+(j+.5)*length/n
        t=p.sub(x+s*.49,y,z,-90.*s)
        t.box(ASHLAR,0,.01,-.011,.827,.351,h+.24,c=.75)
        t.box(WHITE,0,.011,h-.151,.938,.476,.292,.019,c=.917)
        for u in (-length/n*.261,length/n*.261):
            t.box(BOND,u,-.341,h+.149,1.283,.517,.913,c=.884)
            t.box(ASHLAR,u,-.341,h+.979,1.326,.581,.182,.017,c=.924)
            t.box('ArchBrick',u,-.339,h-.361,1.52,.591,.168,c=.718)


def walks():
    a,b=(travel(None,None,*s,width=2.452,base=STAIR-.57) for s in ASCENTS)
    west=(42.363,Y,RAMPART)
    east=(66.435,Y,RAMPART)
    return dict(GuardRound=[(24.722,517.,STAIR),(24.722,FOOT,STAIR),*a,
                            (west[0],FOOT,RAMPART),west,east,(east[0],FOOT,RAMPART),
                            *reversed(b),(83.529,FOOT,STAIR),(83.529,514.44,STAIR)],
                WestOutlook=[west,(15.,Y,RAMPART),(8.,Y,RAMPART),(-18.,Y,RAMPART)],
                EastOutlook=[east,(83.,Y,RAMPART),(90.,Y,RAMPART),(115.,Y,RAMPART)],
                PalaceWatch=[(8.,517.,FIRST),(8.,Y,FIRST),(8.,528.449,FIRST)])


CAMERAS={
    'GuardGate':((6.972,515.967,FIRST+1.679),(8.,Y,FIRST+3.26),83),
    'LowerWall':((95.72,474.096,16.3),(47.7,526.143,-4.8),82),
    'GuardRoom':((12.383,Y-1.249,RAMPART+1.676),(3.,Y+.288,RAMPART+1.795),81),
    'FromTheWall':((66.341,Y+.233,RAMPART+1.682),(13.,552.,-1.701),78),
    'DownTheStair':((66.551,FOOT,RAMPART+1.666),(83.419,FOOT,STAIR+1.12),79),
    'GardenPostern':((90.,538.,SECOND+1.683),(90.,Y,SECOND+5.146),77),
}


def build(world):
    with pair('LowerWall') as (p,q):
        wings(p,q)
        for x,z in zip(GATES,(FIRST,SECOND)):
            throat(p,q,x,z)
        flank(p,q,-21.62,526.426,593.882,FIRST,-1.)
        flank(p,q,-21.62,593.882,602.636,-12.5,-1.)
        flank(p,q,118.63,526.428,567.779,SECOND,1.)
        flank(p,q,118.63,574.221,602.634,SECOND,1.)
    with pair('LowerWatch') as (p,q):
        for x in GATES:lodge(p,q,x)
    return dict(frontage=140.544,public=[8.,Y,FIRST],garden=[90.,Y,SECOND],
                walk=RAMPART,guardRooms=2)
