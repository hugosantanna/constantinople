"""Original service level for Daphne. Gameplay fiction, in campaign metres.

The random exercise used donjon's d20 generator with seed 1150. Only the
ideas inform these rooms. The two stair cuts, reservoir, ring route and
individual bays were redrawn to work with the existing palace in section.
The bake has no remote dependency or imported dungeon data.
"""
from dataclasses import dataclass
from palace_ground import WELLS
from palace_mason import pair, floor, wall, lantern
from palace_stoa import band

LEVEL=-9.4
PORT=2.32


@dataclass(frozen=True)
class Room:
    name:str
    west:float
    east:float
    north:float
    south:float
    paving:str='PaleFlags'

    def side(self,s):
        if s=='N':return self.north
        if s=='S':return self.south
        if s=='E':return self.east
        if s=='W':return self.west
        raise ValueError(s)


# Interior wall faces. Do not swap street and vault coordinates.
ROOMS={
    1:Room('Reservoir',-46,-21,320,339),
    2:Room('Dial',-41,-29,308,317,'DaphnePaving'),
    3:Room('Watchers',-68,-55,343,356,'MarbleCut'),
    4:Room('Fracture',-17,-6,327,337),
    5:Room('Winch',-49,-40,343,354),
    6:Room('Rack',-49,-41,357,364),
    7:Room('Coffer',-61,-52,359,366),
    8:Room('Veins',-61,-48,311.5,325.6,'DaphneHex'),
    9:Room('Hearth',-65,-55,329,340),
    10:Room('Settling',-73,-64,314,324),
    11:Room('Outfall',-79,-71,336,351),
    12:Room('Leathers',-37,-20.4,342,358,'DaphneHex')
}

# Each connection links the east or south face of one room to the
# corresponding west or north face of its neighbour. Only these are bored.
LINKS=((8,1,'E',323.),(2,1,'S',-35.),(1,12,'S',-28.),(1,4,'E',332.),
       (5,12,'E',346.),(5,6,'S',-45.),(7,6,'E',362.),(3,7,'S',-57.5),
       (3,5,'E',348.),(9,3,'S',-60.),(8,9,'S',-58.8),(10,8,'E',318.),
       (11,3,'E',347.),(11,9,'E',338.))
# Opening coordinates and the lower and upper terminals of both stair flights.
EXITS=((12,'E',352.9),(8,'S',-52.),(4,'E',332.),(2,'E',314.))


def openings(num,side):
    result=[at for n,s,at in EXITS if num==n and side==s]
    for a,b,s,at in LINKS:
        if a==num and side==s or b==num and side=={'S':'N','E':'W'}[s]:
            result.append(at)
    return sorted(result)


def side_wall(p,q,num,s):
    room=ROOMS[num]
    a,b=(room.west,room.east) if s in 'NS' else (room.north,room.south)
    center=room.side(s)+(.23 if s in 'ES' else -.23)
    pose=(0,center,0,0) if s in 'NS' else (center,0,0,90)
    f,t=p.sub(*pose),q.sub(*pose)
    sign=1 if s in 'NE' else -1
    m='OldBrick' if num in (1,5,6,8,12) else 'Blocks'
    u=a-.32
    for c in openings(num,s)+[b+.32+PORT*.5]:
        left=c-PORT*.5
        assert left>u+.027,(room,s,c,u)
        d=left-u
        mid=(left+u)*.5
        f.box(m,mid,0,-.472,d,.46,4.913,c=f.rng.uniform(.702,.926),offset=True)
        t.box('Collision',mid,0,-.501,d,.46,4.949)
        if not (num==3 and s in 'NW'):
            for z,h,finish in [(-.04,.419,'Rubble'),(.352,.166,'Limestone'),(2.481,.178,'PaleBrick')]:
                f.box(finish,mid,sign*.233,z,d-.003,.136,h,.009,c=.723)
            if num in (2,3,5,8,12) and d>.5:
                band(f,u,left,.235*sign,1.624,.46,m='DaphneSpiral',facing=sign)
        if left>b:break
        f.spandrel('ArchBrick',c,0,2.705,PORT*.5,.461,4.435,rise=.63)
        f.voussoirs('PaleBrick',c,0,2.706,PORT*.5,.618,.236,17,'RedBrick',3,rise=.636)
        f.arch('Giallo' if num in (1,2) else 'Limestone',c,0,2.699,1.151,.664,.061,n=17,rise=.631)
        for edge in (-1,1):
            x=c+edge*1.316
            f.box('PaleBrick',x,.0,-.083,.256,.612,2.801,.013,c=.763)
            for z in (.034,2.525):
                f.box('Limestone',x,.0,z,.308,.696,.172,.014,c=.839)
        t.box('Collision',c,0,2.733,PORT+.03,.496,1.704)
        u=c+PORT*.5


def cover(p,q,num,room):
    # Shallow segmental vaults bear on successive bands of the wall.
    x,y=(room.west+room.east)/2,(room.north+room.south)/2
    w,l=room.east-room.west,room.south-room.north
    f,t=p.sub(x,y),q.sub(x,y)
    if w>l:
        f,t=f.sub(a=90),t.sub(a=90)
        w,l=l,w
    f.slab('Rubble',0,0,4.411,w+.358,l+.356,.319,c=.682)
    t.slab('Collision',0,0,4.427,w+.36,l+.38,.446)
    f.arch('OldBrick' if num%2 else 'PaleBrick',0,0,2.996,w*.5+.021,l+.066,.257,
           .713,n=23,rise=1.126)
    span=max(2,round(l/4))
    for i in range(1,span):
        y=-l*.5+i*l/span
        f.voussoirs('ArchBrick',0,y,2.979,w*.5-.152,.413,.213,23,'PaleBrick',4,rise=.965,c=.84)
        for sign in (-1,1):
            f.box('Blocks',sign*(w*.5-.091),y,2.731,.293,.481,.291,.021,c=.776)
    # Solid backing on the outer shoulders prevents leaks through the vault.
    for s in (-1,1):
        f.box('Rubble',s*w*.43,0,3.976,.14*w,l,.184,c=.711)


def barrel(p,q,width,length,height=2.711,depth=.329):
    for side in (-1,1):
        x=(width*.5+depth*.5)*side
        p.box('Rubble',x,0,-.365,depth,length,height+.435,c=.72)
        q.box('Collision',x,0,-.432,depth,length,height+.562)
        p.box('OldBrick',x-side*.051,0,.392,depth-.016,length-.018,.134,c=.817)
    p.arch('OldBrick',0,0,height,width*.5,length,.331,n=18,rise=.656)
    p.box('Rubble',0,0,height+.716,width+depth*2,length,.423,c=.63)
    q.box('Collision',0,0,height+.006,width+.114,length,1.13)
    for y in (-length*.349,length*.349):
        p.arch('PaleBrick',0,y,height,width*.5-.027,.163,.161,n=16,rise=.621)


def passage(p,q,a,b,s,at):
    start=ROOMS[a].side(s)
    end=ROOMS[b].side('W' if s=='E' else 'N')
    u=(start+end)/2
    length=end-start
    assert length>1.
    pose=(u,at,0,-90) if s=='E' else (at,u,0,0)
    f,t=p.sub(*pose),q.sub(*pose)
    floor(f,t,-1.16,1.16,-length*.5,length*.5,material='PaleFlags')
    barrel(f,t,PORT,length-.695)
    if a in (11,7,10,5,3) or b==9 or (a,b)==(1,12):
        # Short pools pick out bends and thresholds without washing the
        # whole corridor in light. The roof limits the pendant height.
        lantern(f,0,.0,3.318,.265,.657,'Flask',67,reach=518)
    if a in (3,5,9):
        # A running spiral scratched into the passage reappears at the dial.
        g=f.sub(-1.151,0,0,90.)
        band(g,-length*.5+.382,length*.5-.382,-.001,1.338,.46,'DaphneSpiral',-1)


def stair_run(t,b,start,z,run,rise,steps):
    """Match each tread centre to the ramp, including the two level ends."""
    width=3.052
    depth,dy=run/steps,rise/steps
    assert .08<=dy<=.195 and depth>=.259
    # Both end half-treads continue onto level paving. The full risers lie
    # half a pitch in from each threshold, avoiding a lip at the door.
    for i in range(steps+1):
        lo=start+max(0.,(i-.5)*depth)
        hi=start+min(run,(i+.5)*depth)
        mid,h=(lo+hi)*.5,z+i*dy
        t.slab('Blocks',0,mid,h,width,hi-lo,.133,.009,c=t.rng.uniform(.80,.993),chip=.86)
        t.box('Limestone',0,mid,-.43,width-.032,hi-lo,h+.307,c=.794)
        if i:
            t.box('Giallo',0,lo-.002,h-.041,width-.048,.03,.021,.006,c=.85)
    b.sub(0,start,0,90.).profile('Collision',[(0,-.43),(run,-.43),(run,z+rise),(0,z)],0,width)
    for edge in (-width*.5,width*.5):
        t.beam('Limestone',(edge,start,z+dy*.54),(edge,start+run,z+rise+dy*.54),.18,.138,c=.848)


def staircase(p,q,x,y,yaw,top,count):
    """Two sections and a landing below a retained stone throat.
    Orient local +Y uphill. No teleport, false floor or story volume.
    """
    t,b=p.sub(x,y,0,yaw),q.sub(x,y,0,yaw)
    length,run,rest,rise=16.4,7.53,1.34,top-LEVEL
    assert abs(2*run+rest-length)<1.e-6
    for j in range(2):
        stair_run(t,b,j*(run+rest),j*rise/2,run,rise*.5,count//2)
    floor(t,b,-1.575,1.575,run,run+rest,z=rise*.5,material='RegiaPaving')
    for s in (-1,1):
        wall(t,b,1.728*s,8.188,16.404,.425,rise+1.041,a=90.,base=-.56)
        for j in range(2):
            u,v=j*(run+rest),j*rise/2
            t.rod('Bronze',(s*1.422,u+.081,v+1.077),(s*1.422,u+run,v+rise*.5+1.053),.042,n=9)
            for i in range(5):
                t.rod('Bronze',(s*1.527,u+run*i/4,v+rise*i/8+.937),
                      (s*1.422,u+run*i/4,v+rise*i/8+1.055),.029,n=7)
        for u in (1.81,5.151,8.121,12.56,15.944):
            t.box('PaleBrick',1.728*s,u,rise+.142,.505,.311,1.077,.022,c=.729)
            t.slab('MarbleCut',1.728*s,u,rise+1.28,.577,.491,.102,.012)
    # The roof steps up below the last eight metres of open air.
    for i in range(6):
        start,end=i*1.334,(i+1)*1.334
        z=2.61+min(rise*.5,end/run*rise*.5)
        t.arch('ArchBrick',0,(start+end)*.5,z,1.53,end-start+.025,.271,n=18,rise=.64)
        t.box('Blocks',0,(start+end)*.5,z+.666,3.217,1.358,1.021,c=.653)
        b.box('Collision',0,(start+end)*.5,z+.069,3.068,1.358,1.578)
        if i in (1,4):
            lantern(t,0,start+.794,z+.59,.247,.81,'Flask',132,reach=430)
    # Close the high step behind the descending arch and rest a small
    # lantern between its pale keystones. The first tread is visible.
    t.box('OldBrick',0,4.054,rise-.317,3.174,7.956,1.131,.015,c=.745)
    t.slab('PaleBrick',0,4.054,rise+.929,3.205,8.03,.139,.017)
    b.box('Collision',0,4.054,rise-.317,3.174,7.956,1.246)
    t.voussoirs('PaleBrick',0,8.041,rise*.5+2.604,1.487,.343,.28,17,'ArchBrick',2,rise=.612)
    t.spandrel('OldBrick',0,8.015,rise*.5+2.608,1.537,.24,rise+.81,rise=.631)
    # A little shrine-like mouth at the top, its spandrel marks both exits.
    for s in (-1,1):
        t.box('OldBrick',1.767*s,16.066,rise-.2,.568,.662,3.29,.026,c=.79)
        t.box('Verde',1.769*s,16.066,rise+2.806,.658,.792,.272,.026)
        b.box('Collision',1.761*s,16.066,rise-.2,.605,.692,3.282)
    t.voussoirs('RedBrick',0,16.066,rise+3.078,1.536,.636,.337,19,'PaleBrick',3,rise=1.059)
    t.arch('Giallo',0,16.066,rise+3.078,1.449,.674,.118,n=24,rise=.994)
    b.box('Collision',0,16.066,rise+3.,3.31,.687,1.431)
    lantern(t,0,16.068,rise+4.068,.328,1.037,'Hood',214)
    for v in (9.4,13.8):
        h=(v-run-rest)/run*rise*.5+rise*.5+2.074
        t.rod('DullGold',(1.605,v,h),(.971,v,h),.036)
        lantern(t,1.146,v,h,.328,.871,'Flask',92,reach=402)


def light(p,num,room):
    marks={2:[(-35,312.77)],3:[(-64.685,345.822),(-58.216,351.)],
           4:[(-13.3,332.)],5:[(-44.87,349.174)],6:[(-45,361.616)],7:[(-57.09,362.415)],
           8:[(-54.74,314.198),(-53.92,322.6)],9:[(-57.911,333.545),(-62.28,337.06)],
           10:[(-68.88,317.223)],11:[(-75,346.75),(-75.12,338.32)],12:[(-24.785,352.51),(-32.982,346.397)]}
    for x,y in marks[num]:
        w,l=room.east-room.west,room.south-room.north
        c,d=(room.west+room.east)/2,(room.south+room.north)/2
        offset=((x-c)/w if w<=l else (y-d)/l)*2
        z=2.992+1.13*max(.0,1.-offset*offset)**.5
        lantern(p,x,y,z+.066,.458,.946,'Hood',174 if num in (12,3,8,9,5) else 133)


def build(world):
    from palace_reservoir import build as reservoir
    # The reservoir has its own pool, groin vaults, column pads and walking proxy.
    water=reservoir(world)
    for label,numbers in (('LowerStores',(1,2,4,5,12)),('LowerSmithy',(3,6,7,8,9,10,11))):
        with pair(label,LEVEL) as (p,q):
            for num in numbers:
                room=ROOMS[num]
                for s in 'NESW':side_wall(p,q,num,s)
                if num==1:continue
                floor(p,q,room.west,room.east,room.north,room.south,material=room.paving)
                cover(p,q,num,room)
                light(p,num,room)
    with pair('DaphnePassages',LEVEL) as (p,q):
        for link in LINKS:passage(p,q,*link)
        entrance,exit_=WELLS
        staircase(p,q,entrance[0],352.9,-90,-.76,48)
        staircase(p,q,-52,exit_[1],0,.20,52)
    return dict(level=LEVEL,stairs=WELLS,water=water,bays=[r.name for r in ROOMS.values()],links=LINKS)
