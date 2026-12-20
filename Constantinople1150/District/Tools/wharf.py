"""Marine carpentry in the local shoreline frame. All dimensions in metres."""

from courts import *
from shore_plan import GATE,YAW,WHARF,MOLE
from mangana import COPING,SOUTH,NORTH
from tidewear import exposed_pair
from hawser import cable,hemp

# Position along the curtain, half-width, outer edge.
SPURS = ((-20.3,1.94,43.3),(0.,3.18,51.),(20.4,2.07,44.12))
HEAD = 12.56
BOARD = 1.057
# Record just the timbers intersecting the water for the material's
# non-repeating contact field. Their positions come from the actual mesh.
PILES=[]
POSTS=[]


def cord(f,a,b,r=.027,sag=.134,n=13,tone=.742):
    points=[a]
    for i in range(n):
        t=(i+1)/n
        x,y,z=blend(a,b,t)
        points.append((x,y,z-4.*t*(1.-t)*sag))
    cable(f,points,r,tone,10 if r>.03 else 7)


def coil(p,x,y,z,r=.28,turns=4,yaw=0.):
    f=p.sub(x,y,z,yaw)
    # A slightly loose spiral with the working end spilling out.
    def pos(t):
        radius=r*(.397+.603*t)
        return (radius*1.23*cos(t*tau*turns),radius*sin(t*tau*turns),
                .019+.004*cos(t*3.431))
    n=turns*21
    points=[pos(k/n) for k in range(n+1)]
    points.extend([(1.27*r,.12,.017),(r,.289,.019),(r*.59,.386,.014)])
    cable(f,points,.018,.737,7)


def pile(p,x,y,h,base=-4.741,r=.161):
    f=p.sub(x,y)
    f.drum('OldDoor',0,0,base,r*1.13,h-base,11,c=.642,top=r,b=.014,smooth=False)
    if base<=-1.356:
        PILES.append((*p.pt(x,y,0)[:2],r))
        POSTS.append(p.pt(x,y,h-.139))
        f.drum('OldDoor',0,0,-1.456,r*1.078,.546,11,c=.372,top=r*1.052,smooth=False)
    f.drum('Wood',0,0,h-.014,r*.922,.022,11,c=.726,b=.006)
    wraps=[]
    for k in range(49):
        a=tau*k/16.
        wraps.append(((r+.014)*cos(a),(r+.014)*sin(a),h-.212+.041*k/16.))
    cable(f,wraps,.021,.64,7)


def rail(p,q,a,b,deep=True,spacing=2.524,height=.987,caps=(True,True)):
    x,y=a
    dx,dy=b[0]-x,b[1]-y
    f,g=inset(p,q,x,y,0,degrees(atan2(dy,dx)))
    w=hypot(dx,dy)
    n=max(1,round(w/spacing))
    # Low enough for clear views. The continuous collision volume
    # represents the rope between posts instead of a fine mesh collider.
    g.box('Collision',w*.5,0,-.168,w+.228,.279,height+.19)
    last=None
    for j in range(n+1):
        u=w*j/n
        h=height+f.rng.uniform(-.042,.052)
        if (j or caps[0]) and (j<n or caps[1]):
            pile(f,u,0,h,-4.82 if deep else -.274,.144 if deep else .129)
        if not deep:
            f.slab('Bedrock',u,0,.179,.484,.472,.338,.022,c=.72,chip=1.06)
        now=(u,0,h-.139)
        if last:
            cord(f,last,now,.031,f.rng.uniform(.127,.19))
        last=now


def deck(p,q,left,right,start,end,along=False):
    if along:
        f,g=inset(p,q,right,start,0,90)
        w,d=end-start,right-left
    else:
        f,g=inset(p,q,left,start)
        w,d=right-left,end-start
    g.slab('Collision',w*.5,d*.5,-.009,w,d,.462)
    # Longitudinal stringers on through-piles. Cross-brace below the
    # walking level to keep supports visible down to the water.
    bands=max(2,round(w/1.533))
    bays=max(2,round(d/2.698))
    for i in range(bands+1):
        x=.259+i*(w-.518)/bands
        f.box('OldDoor',x,d*.5,-.472,.246,d,.312,.015,c=.71,grain=2,offset=True)
        for j in range(bays+1):
            y=.366+j*(d-.732)/bays
            PILES.append((*f.pt(x,y,0)[:2],.186))
            f.drum('OldDoor',x,y,-4.56,.207,4.166,10,c=.52,top=.181,smooth=False)
            if i==0:
                f.box('Cedar',w*.5,y,-.612,w+.1,.242,.239,.014,c=.685,grain=1)
            if j and i in (0,bands):
                f.beam('Cedar',(x,y,-1.752),(x,y-(d-.732)/bays,-.472),.154,.183,c=.596)
    # Nail heads, eased plank edges, a darker backing between the boards.
    count=round(d/.311)
    f.slab('OldDoor',w*.5,d*.5,-.073,w-.08,d,.111,c=.425)
    for i in range(count):
        y=(i+.5)*d/count
        x=f.rng.uniform(-.012,.012)
        h=f.rng.uniform(-.018,.007)
        f.slab('Cedar' if i%6 else 'Wood',x+w*.5,y,h,
               w+f.rng.uniform(-.015,.027),d/count-.011,.171,.008,
               c=f.rng.uniform(.56,.839),grain=1,offset=True,chip=1.217)
        for r in range(2):
            for t in (-1,1):
                f.drum('Iron',.272+r*(w-.544),y+t*.081,h-.007,.018,.012,7,c=.547)
        # A few trenails and patches under the outer rail. The walk and
        # the front of the gangplank remain clear.
        if i%11==3:
            u=.397 if i%2 else w-.397
            f.slab('Wood',u,y,h+.006,.427,.156,.014,.004,c=.538,grain=1,offset=True)
            for k in (-1,1):f.drum('Iron',u+k*.163,y,h+.004,.014,.006,8,c=.407)
    p.mesh.flush()


def wharf():
    hemp()
    PILES.clear()
    POSTS.clear()
    p,q=exposed_pair('TimberPier',*GATE,WHARF,YAW)
    last=SOUTH
    for i,(u,r,v) in enumerate(SPURS):
        rail(p,q,(last,COPING-.211),(u-r+.022,COPING-.211),False)
        last=u+r-.022
        deck(p,q,u-r,u+r,COPING,v)
        for side in (-1,1):
            at=u+side*(r-.137)
            rail(p,q,(at,COPING+.097),(at,v-.187))
        if i!=1:
            rail(p,q,(u-r+.137,v-.187),(u+r-.137,v-.187),caps=(False,False))
            coil(p,u+.741,v-1.259,.007,.297,5,53)
            pile(p,u+r+.346,v+.546,1.394)
            pile(p,u-r-.346,v+.546,1.237)
    rail(p,q,(last,COPING-.211),(NORTH,COPING-.211),False)
    start=SPURS[1][2]
    deck(p,q,-HEAD,0,start,MOLE,True)
    deck(p,q,0,HEAD,start,MOLE,True)
    for s in (-1,1):
        u=s*(HEAD-.155)
        rail(p,q,(u,start+.167),(u,MOLE-.162))
        rail(p,q,(s*3.18,start+.167),(u,start+.167),caps=(True,False))
        rail(p,q,(s*BOARD,MOLE-.162),(u,MOLE-.162),caps=(True,False))
        coil(p,s*7.931,MOLE-1.096,.007,.41,6,31*s)
        for j in range(2):
            coil(p,s*2.297,33.911+9.197*j,.012,.283,4,128+51*j)
    paired(p,q)
