"""A continuous, climbable seaward defence at the sides of the landing.

Local units are metres in the Boukoleon frame. The two arms of the curtain
and their working yards are proposed for the game. See EastShore.md.
"""
from math import atan2, cos, sin, degrees, hypot, radians, ceil

from east_fabric import travel
import marmara_site as site
from palace_mason import floor, rail, lantern
from palatine_dress import dress
from house import hipped_roof


YARD=3.40
WALK=9.77
FOOT=-5.22
BOND='PalatineBond'
STONE='PalatineBlock'
CAP='PalatineVein'
DRY='TideSetts'
WET='BoukoleonPlinth'
OAK='PalaceOak'
HIT='Collision'
ARMS=(site.WEST,site.EAST)
# Which reach, foot of stair X and direction on that reach. Keep the
# merchant way beside the flights clear to a handcart's width.
STEPS={(0,0):(39.263,-1.),(1,0):(9.737,1.),(1,2):(48.11,-1.)}
DEPTH=-3.843
WIDTH=2.638
RUN=17.13
TURN=3.85


class Reach:
    def __init__(self,arm,index):
        self.key=arm,index
        self.a,self.b=ARMS[arm][index:index+2]
        dx,dy=self.b[0]-self.a[0],self.b[1]-self.a[1]
        self.angle=degrees(atan2(dy,dx))
        self.size=hypot(dx,dy)
        self.c,self.s=dx/self.size,dy/self.size

    def at(self,x,y=0.,z=WALK):
        u,v=self.a
        return site.world(u+self.c*x-self.s*y,v+self.s*x+self.c*y,z)

    def stair(self):
        x,s=STEPS[self.key]
        return (x,DEPTH,YARD),(x+s*RUN,DEPTH,WALK),s

    def inspection(self):
        a,b,s=self.stair()
        stops=[self.at(a[0]-s*1.68,DEPTH,YARD)]
        stops.extend(self.at(*pt) for pt in travel(None,None,a,b,WIDTH,CAP,.26))
        x=b[0]+s*TURN*.5
        return [*stops,self.at(x,DEPTH),self.at(x)]


def raised(p,q,low,high,axis,teeth=True):
    """Solid parapets with worn marble covers and alternating high merlons."""
    width=high-low
    if width<.19:return
    centre=(low+high)/2.
    p.box(BOND,centre,axis,WALK-.091,width,.434,.937,c=.811)
    p.box(STONE,centre,axis,WALK+.833,width,.477,.142,.009,c=.852)
    q.box(HIT,centre,axis,WALK-.124,width,.448,1.085)
    n=max(1,round(width/2.163))
    if not teeth:return
    for i in range(n):
        x=low+(i+.5)*width/n
        w=min(1.162,width*.558/n)
        p.box(BOND,x,axis,WALK+.963,w,.394,.981,c=p.rng.uniform(.734,.887))
        p.box(CAP,x,axis,WALK+1.922,w+.064,.471,.145,.017,c=.84,chip=.731)
        q.box(HIT,x,axis,WALK+.946,w,.408,1.108)


def curtain(p,q,L):
    """Faces stop short of the returns under the buttresses at the bends."""
    n=L.size
    p.box(BOND,n/2.,0.,FOOT,n,4.048,WALK-FOOT-.206,c=.824)
    q.box(HIT,n/2.,0.,FOOT,n,4.056,WALK-FOOT-.038)
    p.slab(DRY,n*.5,0.,WALK-.034,n,4.173,.216,c=.856)
    # Overlap the corners below tower decks. The visible flags rest flush
    # between towers, with a different bond from the main quay.
    p.slab('TidePaleFlags',n/2.,0.,WALK,n-8.5,4.212,.053,c=.829)
    q.slab(HIT,n/2.,0.,WALK,n-8.5,4.072,.158)
    p.box(WET,n*.5,2.014,-2.34,n-8.543,.253,4.48,c=.798)
    for s in (1.,-1.):
        for y,z,w,h,m in ((.064,2.06,.279,.242,STONE),(.038,4.711,.206,.168,'ArchBrick'),
                          (.042,4.93,.228,.115,CAP),(.047,8.976,.269,.25,STONE)):
            p.box(m,n/2.,s*(2.011+y),z,n-8.74,w,h,c=.877)
        for j in range(1,round((n-9.)/4.23)):
            x=4.5+j*(n-9.)/round((n-9.)/4.23)
            p.box('ArchBrick',x,s*2.027,7.146,.638,.083,.147,c=.827)
            p.box('DullIron',x,s*2.048,6.73,.177,.062,.414,c=.392)
            p.box(STONE,x,s*2.054,6.606,.424,.185,.135,c=.779)
    # Inner edge is a lane above the old beach, level even where the
    # underlying terrain falls away at the foot of the wall.
    # The fibre carrier's street turns twice across the apron at the
    # western end of the rope yard. Split the kerb into two smaller rises.
    if L.key==(1,1):
        edge=12.685
        floor(p,q,-.34,edge,-11.73,-8.266,YARD-.052,'TideSetts',-1.681)
        floor(p,q,-.34,edge,-8.266,-1.993,YARD,'TideSetts',-1.681)
        floor(p,q,edge,n+.34,-11.73,-1.993,YARD,'TideSetts',-1.681)
        ribbons=((.745,edge,YARD-.052),(edge,n-.745,YARD))
    else:
        floor(p,q,-.34,n+.34,-11.73,-1.993,YARD,'TideSetts',-1.681)
        ribbons=((.745,n-.745,YARD),)
    for left,right,level in ribbons:
        for i in range(2):
            p.slab('TidePaleFlags',(left+right)*.5,-9.665+i*.276,level+.007,
                   right-left,.152,.04,c=.777 if i else .866)
    raised(p,q,4.45,n-4.45,1.838)
    if L.key in STEPS:
        a,b,sign=L.stair()
        travel(p,q,a,b,WIDTH,CAP,.26)
        # Land at the far side of the last riser, then turn through an
        # opening in the inner parapet, rather than across a stair tread.
        left,right=sorted((b[0],b[0]+sign*TURN))
        raised(p,q,4.45,left,-1.838,False)
        raised(p,q,right,n-4.45,-1.838,False)
        floor(p,q,left,right,DEPTH-.5*WIDTH,-1.91,WALK,DRY,.337)
        t=b[0]+sign*TURN
        rail(p,q,left,DEPTH-.5*WIDTH,right,DEPTH-.5*WIDTH,WALK,.97)
        rail(p,q,t,DEPTH-.5*WIDTH,t,-1.968,WALK,.97)
        p.slab('RedMarble',b[0]+sign*TURN*.5,DEPTH+.282,WALK+.005,.161,2.584,.024,c=.843)
    else:
        raised(p,q,4.45,n-4.45,-1.838,False)
    # Low stonework in the spray. Use irregular rock groups and the
    # actual sea surface so light and foam remain consistent at the join.
    x=4.62
    while x<n-4.62:
        w=p.rng.uniform(.814,1.837)
        a=p.sub(x,2.65+p.rng.uniform(.15,.98),-1.305,p.rng.uniform(-31.,31.))
        a.box('TideBedrock' if p.rng.random()<.66 else 'TideRubble',0,0,0,w,1.2,
              p.rng.uniform(1.11,1.93),.206,c=p.rng.uniform(.655,.867),chip=1.,offset=True)
        x+=w*p.rng.uniform(.713,1.49)


def watchhouse(p,q):
    t=p.sub(0.,1.064,WALK)
    b=q.sub(0.,1.064,WALK)
    h=3.724
    for s in (-1.,1.):
        y=s*3.156
        t.box(BOND,0.,y,0.,9.147,.542,1.041,c=.764)
        t.box(CAP,0.,y,1.012,9.216,.665,.153,.012,c=.802)
        b.box(HIT,0.,y,0.,9.152,.563,1.162)
        for i in range(4):
            x=(i-1.5)*2.149
            t.spandrel(BOND,x,y,2.644,.826,.52,h,n=13,rise=.755,c=.867)
            t.voussoirs(STONE,x,y+s*.246,2.644,.832,.158,.144,15,
                        accent='ArchBrick',every=2,rise=.755)
        for j in range(5):
            x=(j-2)*2.149
            t.box(STONE,x,y,1.121,.524,.593,h-1.119,c=.892)
            t.box(CAP,x,y,2.449,.628,.699,.166,.011,c=.827)
            b.box(HIT,x,y,1.087,.532,.605,h-1.03)
        t.box(OAK,0,y,h-.067,9.42,.753,.206,.013,c=.781)
        b.box(HIT,0.,y,2.608,9.154,.604,h-2.482)
        # Short cross walls at right angles to the parapet close the
        # corners of the room but let the patrol pass along the wall.
        for side in (-1.,1.):
            x=4.317*side
            z=2.657
            inner=s*1.434-1.064
            t.box(BOND,x,(y+inner)*.5,0.,.501,abs(y-inner),h,c=.816)
            b.box(HIT,x,(y+inner)*.5,0.,.516,abs(y-inner)+.015,h+.028)
            if s==1:
                t.box(STONE,x,-1.064,z,.646,3.782,.511,c=.857)
                t.box(BOND,x,-1.064,z+.46,.536,3.738,h-z-.376,c=.832)
                b.box(HIT,x,-1.064,z,.54,3.802,h-z+.057)
    for u in (-4.26,-2.132,0,2.132,4.26):
        t.box(OAK,u,0.,3.419,.206,6.975,.244,.011,c=.774,grain=2)
        for s in (-1.,1.):
            t.beam(OAK,(u,3.092*s,2.608),(u,2.136*s,3.473),.158,c=.822)
    t.box(OAK,0.,2.487,.387,3.55,.476,.114,.019,c=.858)
    for u in (-1.352,1.352):
        t.box(OAK,u,2.487,0.,.218,.462,.441,c=.759)
    b.box(HIT,0.,2.487,0.,3.56,.48,.522)
    lantern(t,0.,1.544,3.397,.647,.887,power=154,reach=746)
    hipped_roof(t,9.2,6.877,h+.105,over=.463,pitch=.555,end=.57,
                tiles='Tiles',detail=1,proxy=b)


def strongpoint(p,q,closing=0,shelter=False):
    """Projecting rectangular watch tower. Towers turn at changes of line."""
    p.box(BOND,0.,1.055,FOOT,9.132,6.901,WALK-FOOT-.149,c=.811)
    q.box(HIT,0.,1.054,FOOT,9.147,6.914,WALK-FOOT)
    p.slab(DRY,0.,1.06,WALK,9.273,6.986,.21,c=.884)
    p.box(WET,0.,4.491,-2.416,9.204,.313,4.451,c=.731)
    for s in (-1.,1.):
        t=p.sub(y=4.51 if s>0 else -2.396,a=0. if s>0 else 180.)
        for z in (2.01,4.983,8.8):
            t.box(STONE,0,.043,z,9.421,.397,.292,.012,c=.87)
            t.box('ArchBrick',0,.027,z-.247,9.182,.176,.239,c=.755)
        if s>0: dress(t,0.,0.,2.304,9.122,2.412,6,.91,.103,tint=.864)
        for x in (-4.185,4.185):
            for j in range(10):
                t.box(STONE,x,.053,5.224+j*.335,.643+.134*(j%2),.283,.325,.013,
                      c=.665+.051*(j%4),chip=.73)
        for j in (-1,0,1):
            x=j*2.67
            t.box('DullIron',x,.003,5.82,.266,.054,1.547,c=.279)
            for side in (-1.,1.):
                t.box(STONE,x+side*.214,.031,5.713,.161,.105,1.721,.008,c=.861)
            for z in (5.627,7.407):
                t.box(CAP,x,.049,z,.769,.181,.152,.012,c=.804)
        for j in range(8):
            t.box(STONE,(j-3.5)*1.122,.117,8.529,.334,.436,.358,.034,c=.782)
    # Take the lane round each foundation, including the triangular joins
    # of the angled paving. The low band hides a cut in the original cliff.
    p.drum(DRY,0.,-6.792,.431,5.182,YARD-.491,n=24,c=.808)
    q.drum(HIT,0.,-6.792,.439,5.15,YARD-.499,n=24)
    for s in (-1.,1.):
        u=4.525*s
        p.box(WET,u,3.13,-1.32,.231,2.962,3.42,c=.83)
        for z in (2.,4.987,8.809):
            p.box(STONE,u,1.05,z,.329,7.154,.26,c=.782)
    if shelter:
        watchhouse(p,q)
    else:
        raised(p,q,-4.61,4.61,4.251)
        raised(p,q,-4.61,4.61,-2.133,False)
        for s in (-1.,1.):
            t,g=p.sub(4.369*s,a=90.),q.sub(4.369*s,a=90.)
            raised(t,g,-2.113 if s==closing else 1.747,4.221,0.)
    # A hooded lantern against the landward face.
    p.box(OAK,0,-2.894,6.183,.184,1.269,.152,.011,c=.794,grain=2)
    p.beam(OAK,(0,-2.49,5.51),(0,-3.082,6.201),.114,c=.735)
    lantern(p,0.,-3.408,6.168,.699,.887,power=141,reach=705)


def construction(p,q,arm):
    points=ARMS[arm]
    reaches=[Reach(arm,i) for i in range(len(points)-1)]
    for segment in reaches:
        u,v=segment.a
        curtain(p.sub(u,v,a=segment.angle),q.sub(u,v,a=segment.angle),segment)
    for i,(x,y) in enumerate(points):
        rays=[r.angle for r in reaches if (x,y) in (r.a,r.b)]
        angle=sum(rays)/len(rays)
        end=-1 if not i else 1 if i==len(points)-1 else 0
        strongpoint(p.sub(x,y,a=angle),q.sub(x,y,a=angle),end,arm==1 and i in (1,3))
    # Continue the floor of the quay at the two ends of the marble face.
    lo,hi=sorted((134.*(1 if arm else -1),155.*(1 if arm else -1)))
    floor(p,q,lo,hi,0.,1.028,YARD,'TidePaleFlags',.581)
    a,b=sorted((125.*(1 if arm else -1),134.*(1 if arm else -1)))
    floor(p,q,a,b,9.161,10.96,YARD,'TidePaleFlags',-.833)


def walks():
    west,east,down=(Reach(*key) for key in STEPS)
    high=[site.world(*pt,WALK) for pt in site.EAST]
    return {
        'WestCurtain':[site.world(-114.,4.34,YARD),site.world(-132.8,4.34,YARD),
                       *west.inspection(),west.at(2.471),west.at(45.67)],
        'EastCurtain':[site.world(114.,4.34,YARD),site.world(132.34,4.34,YARD),
                       *east.inspection(),high[1],high[2],*reversed(down.inspection())],
        'PharosSignal':[down.inspection()[-1],high[3],Reach(1,3).at(66.453)],
        'TowerPatrol':[east.inspection()[-1],east.at(2.37)],
    }


def programme(post,go):
    ward='Marmara wall'
    a=Reach(0,0)
    go(ward,'check the western coping','PalaceGuard',[a.at(x,.944) for x in (7.,22.,41.)],watch=True)
    a=Reach(1,0)
    go(ward,'walk the first battlement','GardenGuard',[a.at(x,.946) for x in (37.,49.,60.)],watch=True)
    a=Reach(1,1)
    go(ward,'bring light to the salt tower','Wayfarer',[a.at(x,.923) for x in (7.,38.,56.)],lamp=True)
    a=Reach(1,2)
    go(ward,'take the long watch','PalaceGuard',[a.at(x,.958) for x in (9.,22.,44.)],watch=True)
    a=Reach(1,3)
    post(ward,'watch for the provision boat','GardenGuard',*a.at(64.,.936),65.,watch=True)


def view(a,b,f):
    return site.world(*a),site.world(*b),f


CAMERAS={
    'WatchSteps':view((131.88,6.056,5.071),(142.554,9.42,7.366),73),
    'LookAlong':view((180.,11.834,11.451),(132.,13.219,10.604),84),
    'TowerBench':view((195.63,11.957,11.451),(191.43,15.819,11.731),89),
    'TowerWall':view((161.,58.,6.79),(203.25,13.74,5.32),66),
    'Revetment':view((-164.,40.631,4.639),(-128.,10.46,6.491),79),
    'LookWest':view((309.,70.,75.),(193.,19.,3.2),83),
    'RopeView':view((332.,12.041,4.987),(269.,11.146,5.414),72),
}


def build(world):
    for i,name in enumerate(('WestReturn','SeaCurtain')):
        with site.station(name) as (p,q):
            construction(p,q,i)
    return dict(crest=WALK,stations=ARMS,reach=sum(hypot(b[0]-a[0],b[1]-a[1])
                for arm in ARMS for a,b in zip(arm,arm[1:])),towers=sum(map(len,ARMS)))
