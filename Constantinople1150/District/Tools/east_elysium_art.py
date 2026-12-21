"""Art-only planting for the terraces. All silhouettes survive a fine card fading."""

from math import cos, sin, tau
from mason import Frame, blend, circle, plus
from east_grove_botany import _grade, _spray
from first_hill_garden_art import lobed_leaf
import stonework as sw


def model(label, index, make):
    name='FH_Elysium'+label+str(index)
    if name not in sw.mesh_records:
        f=Frame(sw.Piece(name,df=False,nanite=False))
        make(f,index)
        f.mesh.save(False)
    return name


def _blade(p, root, tip, a, width, bend, tone):
    """Fold the leaf up along the midrib. The tip hangs beyond the shoulder."""
    u,v=-sin(a)*width,cos(a)*width
    middle=plus(blend(root,tip,.55),(0.,0.,bend))
    c=_grade(tone,.54,0)
    e=_grade(tone,1.07,14)
    t=_grade(tone,1.23,24)
    for side in (-1,1):
        edge=plus(middle,(side*u,side*v,-.37*width))
        b=_grade(tone,.88+side*.106,12)
        p.face('ManganaVine',[root,middle,edge][::side],[c,e,b][::side])
        p.face('ManganaVine',[middle,tip,edge][::side],[e,t,b][::side])


def _flowers(p,base,a,h,colour):
    """A spray of small, cupped flowers. Sink the stems in the parent rosette."""
    root=circle(base[0],base[1],.138,a,h*.79)
    for j in range(3):
        r=a+j*2.39
        x,y,z=circle(*root[:2],.067,r,h*(.88+.091*j))
        b=(x,y,z)
        edge=plus(blend(base,b,.481),(.012*sin(r),-.012*cos(r),.012))
        p.face('ManganaVine',[base,edge,b],(144,151,115,0))
        # The centre is lower and warmer than the petals. Turn the cups unequally.
        size=p.rng.uniform(.018,.035)
        ring=[circle(x,y,size*(1. if k%2 else .631),k*tau/10,
                     z+size*(.45+.312*sin(k*tau/10+r)+.166*(k%2))) for k in range(10)]
        for s,t in zip(ring,ring[1:]+ring[:1]):
            p.face('Linen',[b,s,t],[(211,109,28,255),(*colour,255),(*colour,255)])


# Each has one large family of colours, with a small change near one edge.
# The first two rosettes in the centre hold their mass under the taller fronds.
SEA_GREEN=(114,155,190)
PEAR=(166,178,101)
MOSS=(108,131,112)
WILLOW=(154,181,166)
LEMON=(198,181,76)
TEA=(112,149,90)
MEADOWS=(
    (SEA_GREEN,WILLOW,(248,230,189)),
    (MOSS,PEAR,None),
    (TEA,LEMON,(242,164,48)),
    (WILLOW,SEA_GREEN,(167,127,198)),
    (PEAR,TEA,None),
    (TEA,SEA_GREEN,(234,199,163)),
)


def herbs(p,index):
    """A clump has a one metre nominal radius. No regular rows of identical flowers."""
    rng=p.rng
    major,minor,petals=MEADOWS[index]
    for j in range(9):
        az=j*2.39996+rng.uniform(-.24,.24)
        x,y,z=circle(0.,0.,.57*(j/8)**.57,az,-.057)
        h=rng.uniform(.249,.515)*(1.19-.036*j)
        base=(x,y,z)
        tone=minor if j in (0,1,4,6) else major
        for i in range(7):
            a=az+i*2.39996
            r=rng.uniform(.224,.433)
            tip=circle(x,y,r,a,h*rng.uniform(.187,.675))
            _blade(p,base,tip,a,r*rng.uniform(.23,.39),h*.316,tone)
        for i in range(5):
            a=az+i*2.4
            slot=(0,1,0,1,3)[(i+index)%5]
            r=rng.uniform(.134,.337)
            end=circle(x,y,r,a,h*rng.uniform(.687,1.267))
            col=(215,233,183) if j%3 else (202,219,237)
            _spray(p,'GroveHerbage',base,end,a+1.57,rng.uniform(.32,.574),slot,col,16)
        if petals and j in (1,3,6):
            _flowers(p,base,az,h+.078,petals)
    # Flatten a few outer rosettes across the soil, most heavily towards one
    # shoulder. Tangles of these low leaves break the seam between drifts.
    for j in range(13):
        az=tau*(j+.49*index)/13.
        mid=az+rng.uniform(-.176,.176)
        base=circle(0.,0.,rng.uniform(.394,.668),az,-.042)
        for side in (-1.,1.):
            a=mid+side*.13
            tip=circle(0.,0.,rng.uniform(.836,.984),a,rng.uniform(.064,.162))
            tone=minor if (j+index)%4==0 else major
            _blade(p,base,tip,a,rng.uniform(.105,.198),rng.uniform(.078,.149),tone)


def _bunch(p,green):
    """Half-hidden, tapering grapes. A small five-sided berry catches the low sun."""
    p.rod('Stem',(0.,0.,0.),(.012,.012,-.129),.006,n=4)
    m='VineGreen' if green else 'ManganaSkin'
    for j,n in enumerate((5,6,4,3,1)):
        for i in range(n):
            a=tau*(i+.39*j)/n
            r=p.rng.uniform(.016,.024)
            x,y,z=circle(.0019*j,.003*j,(n-1)*.0082,a,-.081-.031*j+p.rng.uniform(-.006,.006))
            ring=[circle(x,y,r,a+k*tau/5,z) for k in range(5)]
            c=p.rng.uniform(.63,.994)
            for s,t in zip(ring,ring[1:]+ring[:1]):
                p.face(m,[(x,y,z+r*1.21),s,t],c)
                p.face(m,[(x,y,z-r*1.22),t,s],c*.792)


def _fan(p,origin,a,r,lift,tone):
    """Five-lobed overhead leaf. Dappled light comes through the notches."""
    def u(s,t,h):
        return plus(origin,(r*(s*cos(a)-t*sin(a)),r*(s*sin(a)+t*cos(a)),
                            lift*s+r*h))
    centre=u(.449,0.,.112)
    c=_grade(tone,.695,9)
    for side in (-1.,1.):
        prev=origin
        base=_grade(tone,.524,0)
        for j,(s,t) in enumerate(((.029,.354),(.192,.289),(.368,.529),(.44,.347),
                                  (.79,.357),(.679,.172),(1.,.0))):
            v=u(s,t*side,-.121*t-.089*(j%2))
            shade=_grade(tone,.91+.126*s+.073*side,j+13)
            p.face('ManganaVine',[centre,prev,v],[c,base,shade])
            prev=v
            base=shade


def _pendant(p,root,h,fruit=False,green=False):
    """Limp side shoots and the small hooked tip that curls back towards the beam."""
    rng=p.rng
    prev=root
    k=rng.choice((-1,1))
    n=max(3,round(h/.154))
    for i in range(1,n+1):
        t=i/n
        v=plus(root,(.068*sin(3.93*t),k*(.173*t+.097*sin(t*7.24)),-t*h))
        p.rod('Stem',prev,v,.011*(1.23-.7*t),.684,n=4,end=.792)
        for s in (0,1):
            j=1.-t*.47
            f=p.sub(*blend(prev,v,.39+s*.44),a=rng.uniform(-47.,47.)+s*158.,
                    k=rng.uniform(1.408,2.13)*j)
            lobed_leaf(f,False)
        if fruit and i==n-1:
            _bunch(p.sub(*v,k=1.34),green)
        prev=v
    for i in range(4):
        v=plus(prev,(.014,k*.039*cos(.902*i),-.039*sin(.762+.916*i)))
        p.rod('Stem',prev,v,.0048,.869,n=3,end=.644)
        prev=v


def shade(p,index):
    """One half of a 5.34 x 5.58 m bay. The origin is on top of the battens."""
    rng=p.rng
    colours=(MOSS,PEAR,WILLOW,TEA)
    # Entrained canes put the densest part of each arch near one shoulder.
    # Slits above the lamps between the two halves let in light.
    for i in range(4):
        x=.37+.803*i
        seed=rng.random()*tau
        count=17
        prev=(x,-2.81,.041)
        for j in range(1,count+1):
            y=5.58*(j/count-.5)
            u=x+.22*sin(seed+j*.58)+.085*cos(seed+j*1.631)
            v=(u,y,.054+.081*sin(seed+j*.731))
            p.rod('Stem',prev,v,.021,.927,n=4,end=.902)
            if i>0 or j%4!=index:
                az=j*1.335+seed
                for n in range(3 if i else 2):
                    q=blend(prev,v,.22+.286*n)
                    a=az+n*2.4
                    r=rng.uniform(.249,.424)
                    _fan(p,q,a,r,rng.uniform(-.118,.248),colours[(i+j+n)%4])
                if i and j%2:
                    tip=circle(u,y,rng.uniform(.41,.627),az,.261)
                    _spray(p,'GroveHerbage',v,tip,az+1.57,.642,1,(223,234,187),13)
                if (i+j+index)%3==0:
                    lobed_leaf(p.sub(*v,a=rng.uniform(-93.,81.),k=rng.uniform(1.59,2.399)),False)
            if (i,j) in ((1,4+index*2),(2,12+index),(3,2),(3,9+index),(3,15)):
                # All inner pendants end >=2.64 m above the lowest gallery.
                h=rng.uniform(.313,.574) if i<3 else rng.uniform(.549,1.441)
                _pendant(p,v,h,i<3 or j==15,(i+index)%2==0)
            prev=v


def climb(p,index):
    """Cane around a timber upright with the original iron bands kept visible."""
    prev=(.185,0.,-.012)
    for j in range(1,23):
        t=j/22.
        a=3.94*tau*t+.34*sin(t*19.14)
        v=circle(0.,0.,.192,a,2.925*t)
        # Add a knot at the corners of the helix so the cane holds to the wood.
        p.rod('Stem',prev,v,.024-.011*t,.851,n=5,end=.89)
        if j%4!=index:
            lobed_leaf(p.sub(*v,a=a*360./tau-95.,k=p.rng.uniform(1.144,1.739)),False)
            _fan(p,v,a,r=.244,lift=.173*sin(2.241*j),tone=PEAR if j%2 else TEA)
        if j in (6+index,17):
            _pendant(p,v,.301,j==17,index==0)
        prev=v


def ivy(p,index):
    """Fitted to the outside face of the terrace, below the cap course."""
    rng=p.rng
    # The mother stem is tucked under the lip, then arcs over a band of brick.
    start=(0.,-.389,.072)
    for s in (-1,1):
        prev=start
        for j in range(6):
            root=(s*(j+.59)*.436,-.047,.046-.11*j+rng.uniform(-.071,.074))
            p.rod('Stem',prev,root,.036-.003*j,.819,n=5,end=.87)
            prev=root
            top=root
            phase=rng.random()*tau
            count=round(2.+(14.-j*1.83)*rng.uniform(.58,1.19))
            for i in range(count):
                k=i/count
                v=(root[0]+.179*sin(i*.633+phase),.053+sin(phase+i*.598)*.063,
                   root[2]-(i+1)*.238)
                # A two-sided, pinched stalk is enough to hold the small leaves.
                p.face('ManganaVine',[top,plus(top,(.018,0.,.011)),v],(91,112,70,0))
                for side in (-1,1):
                    r=rng.uniform(.231,.482)*(1.141-.44*k)
                    a=side*.311+phase
                    end=plus(v,(side*.75*r,.073,-.721*r))
                    tone=(85,123,129) if (j+i+index)%4 else (155,158,87)
                    _blade(p,v,end,a,r*.391,.052,tone)
                if i%2==0:
                    _spray(p,'GroveHerbage',top,plus(v,(.018,.068,-.168)),.49*sin(i),
                           .609,1,(203,226,184),14)
                if i%4==2:lobed_leaf(p.sub(*v,a=rng.uniform(-59.,58.),k=1.311),True)
                top=v


def fruit(p,index):
    """Openwork core inside the pomegranate, retained after small fruit disappear."""
    trunk=[(0.,0.,-.062),(.057,.003,.362),(-.034,.07,.78),(.015,.061,1.179)]
    for u,v in zip(trunk,trunk[1:]):
        p.rod('Bark',u,v,.086,.781,n=5,end=.983)
    for i in range(9):
        a=i*2.4+index*.72
        start=trunk[1+i%3]
        h=(2.097+.219*i)*(.901 if index else 1.)
        r=1.141*(1.+index*.063)*(1.-.41*(i/9)**3)
        elbow=circle(0.,0.,.359,a+.36,start[2]+.417)
        shoulder=circle(0.,0.,r*.621,a-.071,h*.715)
        hub=circle(0.,0.,r,a,h)
        for u,v in zip((start,elbow,shoulder),(elbow,shoulder,hub)):
            p.rod('Bark',u,v,.032,.721,n=4,end=.882)
        # A winding backbone of folded foliage occupies the same radial forks.
        for j in range(10):
            b=2.4*j+a
            base=hub if j%3 else shoulder
            q=circle(*base[:2],p.rng.uniform(.241,.452),b,base[2]+p.rng.uniform(.164,.584))
            _spray(p,'GroveSpray',base,q,b+1.57,.802,j%4,(206,224,168))
            _blade(p,base,q,b,.18,.031,SEA_GREEN if index else TEA)


def festoon(p,index):
    """A cane trained back across the front of the beam, clear of the lantern."""
    prev=(.617,0.,-.224)
    for j in range(1,15):
        t=j/14.
        x=.617+t*2.037
        h=-.193-.047*cos(t*9.17)-(.437 if index else .526)*sin(t*tau*.5)
        v=(x,.167*sin(t*3.14159)+.076*sin(j*.942),h)
        p.rod('Stem',prev,v,.015,.827,n=4,end=.917)
        for k in range(2):
            q=blend(prev,v,.236+.521*k)
            lobed_leaf(p.sub(*q,a=p.rng.uniform(-72.,72.)+k*156.,k=p.rng.uniform(1.124,1.728)),False)
        if j in (3,10+index):
            _bunch(p.sub(*v,k=1.382),j==3 and not index)
        if j==12:
            _pendant(p,v,.309,False)
        prev=v
