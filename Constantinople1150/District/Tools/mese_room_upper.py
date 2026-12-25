"""Under the ceiling of the Bakery on the Mese (final round): the corbels
below the braces, the strip of wall above the wall beam, the wall beam.

corbel: one stone with a rounded underside instead of two stacked boxes. Its
top is where the top of the upper box was (z 2.432, 18 cm out from the wall,
26 cm wide), so the foot of the brace rests as before.
strip: the wall between the wall beam (top z 3.452) and the boarding was bare
old plaster, the brightest thing under the ceiling; it looked like daylight
between the joists. It gets the finish of the wall below (the old plaster, or
the lime wash: mese_room_plaster.WALLS) and a lot of soot, because smoke gathers
there.
beam: the wall beam comes from bakehouse.bake_shell in one pale tone. A skin
6 mm in front of it carries the smoke of the ceiling, thickest beside the
chimney. No box, no collision and no draw of another generator changes.
"""
from mason import *
from finishes import clone
from mese_bakery import rgba,quad,mixc,_s
TOP,LOW,OUT,HALF=2.432,2.163,.195,.13      # corbel: top, foot, how far out, half width
CORBEL='MeseRoomCorbel';PIG=.40
def materials():
    """The corbels' limestone with four tenths of its pigment: vertex colour
    has 8 bits, and soot would use only the last of them."""
    clone(CORBEL,'MesePierStone',[PIG*v for v in (.97,.92,.82)],rough=1.08)
def _wave(*q):return sum(sin(k*v+p) for v,k,p in q)/len(q)
def corbel(f,s,y,rng):
    """s: which side wall; y: middle of the brace."""
    from mese_shell import WALL_X,wall_soot
    ph=rng.uniform(0.,6.);n=18;arc=[]
    arc+=[(OUT-.013,TOP),(OUT-.004,TOP-.004),(OUT,TOP-.013),(OUT-.001,TOP-.036),(OUT-.003,TOP-.060)]
    a,b=OUT-.003-.012,TOP-.060-LOW
    for i in range(1,n+1):
        t=.5*pi*i/n;arc.append((.012+a*cos(t)**.92,TOP-.060-b*sin(t)**1.06))
    # hand-dressed: small hollows, none on the top
    prof=[(d+(.0016*_wave((z,61.,ph),(z,127.,2.*ph)) if k>2 else 0.),z) for k,(d,z) in enumerate(arc)]
    def inward(k):
        p,q=prof[max(0,k-1)],prof[min(len(prof)-1,k+1)];l=hypot(q[0]-p[0],q[1]-p[1]) or 1.;return ((q[1]-p[1])/l,-(q[0]-p[0])/l)
    chip={k:rng.uniform(.006,.015) for k in rng.sample(range(2,len(prof)-4),3)};other={k:rng.uniform(.006,.015) for k in rng.sample(range(2,len(prof)-4),3)}
    c=[[.012+.003*_wave((k,1.3,ph+q))+cut.get(k,0.) for k in range(len(prof))] for q,cut in ((0.,chip),(2.,other))]
    P=lambda d,v,z:(s*(WALL_X-d),y+v,z)
    def tone(d,v,z,rub=0.):
        up=_s((z-LOW)/(TOP-LOW));n_=_wave((d,37.,ph),(v,29.,1.+ph),(z,41.,2.))
        soot=min(.97,.70+.20*up+.11*n_+.2*wall_soot(s*WALL_X,y+v,z)-.17*rub)
        return rgba(*(k/PIG for k in mixc((.66,.575,.46),(.085,.072,.060),soot)))        # brown soot; no channel gets near the last steps
    nm=lambda k:(-s*(-inward(k)[0]),0.,-inward(k)[1])
    half=lambda q,k:HALF*(1.-.05*_s((TOP-prof[k][1])/.27))-c[q][k]
    along=[0.]
    for p,q in zip(prof,prof[1:]):along.append(along[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    m=6
    for k in range(len(prof)-1):
        for i in range(m):
            r=[(-half(0,j)+(half(0,j)+half(1,j))*h/m,j) for h,j in ((i,k),(i+1,k),(i+1,k+1),(i,k+1))]
            pts=[P(prof[j][0],v,prof[j][1]) for v,j in r];w=tuple(p+q for p,q in zip(nm(k),nm(k+1)))
            quad(f,CORBEL,pts,[tone(prof[j][0],v,prof[j][1],.8*_s((abs(v)-.092)/.03)*(.5+.5*_wave((prof[j][1],70.,ph),(v,40.,1.)))) for v,j in r],w,[(y+v,along[j]) for v,j in r],[unit(nm(j)) for v,j in r])
        for q,e in ((0,-1.),(1,1.)):
            # the worn arris, then the flat side back into the wall
            A=[(prof[j][0],e*half(q,j),prof[j][1]) for j in (k,k+1)]
            B=[(prof[j][0]+c[q][j]*inward(j)[0],e*(half(q,j)+c[q][j]),prof[j][1]+c[q][j]*inward(j)[1]) for j in (k,k+1)]
            if k==0:B[0]=(B[0][0],B[0][1],TOP-.004)
            E=[A[0],B[0],B[1],A[1]];mid=nm(k)
            quad(f,CORBEL,[P(*p) for p in E],[tone(*p,rub=.35) for p in E],(mid[0],e,mid[2]),[(y+p[1],along[k]+(0. if p in (A[0],B[0]) else along[k+1]-along[k])) for p in E])
            W=[(-.015,B[1][1],B[1][2]),(-.015,B[0][1],B[0][2])];G=[B[0],B[1],*W]
            quad(f,CORBEL,[P(*p) for p in G],[tone(*p) for p in G],(0.,e,0.),[(p[0],-p[2]) for p in G])
    R=[(-.015,-half(0,0)),(prof[0][0],-half(0,0)),(prof[0][0],half(1,0)),(-.015,half(1,0))]
    quad(f,CORBEL,[P(d,v,TOP) for d,v in R],[tone(d,v,TOP) for d,v in R],(0.,0.,1.),[(y+v,d) for d,v in R])
    for q,e in ((0,-1.),(1,1.)):
        j=0;v0=e*half(q,0);B=(prof[0][0]+c[q][0]*inward(0)[0],e*(half(q,0)+c[q][0]),TOP-.004)
        G=[(prof[0][0],v0,TOP),(-.015,v0,TOP),(-.015,B[1],B[2]),B]
        quad(f,CORBEL,[P(*p) for p in G],[tone(*p,rub=.25) for p in G],(0.,e,1.),[(y+p[1],p[0]) for p in G])
def strip(a):
    """Wall finish and soot from the wall beam up to the boarding, all round."""
    import mese_room_plaster as wear
    if wear.WALLS!='wash':return wear.strip(a)
    from shapely.geometry import box as cell
    from mese_shell import WALL_X,WALL_Y,FRONT,DECK,SKIN,SOOTED_WALL,SOOT,LIME,wall_soot,ceiling_soot,sooty,_pieces,_any,_wob
    from mese_soot import beside
    lo,hi=3.440,DECK-SKIN;limit=rgba(*(SOOTED_WALL,)*3)[0]
    def wash(x,y,z,pigment=1.):
        s=_any(wall_soot(x,y,z),.46+.10*_wob(2.*x,2.*y,z)+.45*ceiling_soot(x,y),beside(x,z) if y<-8. else 0.)
        c=mixc(tuple(v*(1.+.06*_wob(1.3*x,1.3*y,1.6*z)) for v in LIME),SOOT,min(.97,s+.12*_s((z-3.47)/.06)))
        return sooty(c,pigment)
    def lay(poly,place,want):
        for q in _pieces(poly,.12):
            P=[place(*p) for p in q];k=SOOTED_WALL if all(max(wash(*p)[:3])<=limit for p in P) else 1.
            quad(a,'MeseSootLimewash' if k<1. else 'MeseLimewash',P,[wash(*p,k) for p in P],want)
    lay(cell(-WALL_X,lo,WALL_X,hi),lambda u,v:(u,WALL_Y+SKIN,v),(0.,1.,0.))
    for s in (-1,1):lay(cell(WALL_Y,lo,FRONT,hi),lambda u,v,x=s*(WALL_X-SKIN):(x,u,v),(-s,0.,0.))
def beam(a):
    """The smoke of the ceiling on the three wall beams (inner face .102 m off
    the wall, z 3.176 to 3.452), a skin over their face and underside."""
    from mese_shell import WALL_X,WALL_Y,SKIN,SOOTED,TIMBER_SOOT,ceiling_soot,sooty,lin
    z0,z1,b,off=3.176-SKIN,3.452,.019,.102+SKIN;mx,my=matfactors('Wood');base=.94*lin(.673)
    def tone(x,y,z):return sooty(mixc((base,base*.95,base*.88),TIMBER_SOOT,min(1.,ceiling_soot(x,y)*(1.-.12*(z<3.2)))))
    sec=[(-.004,z0),(off-b,z0),(off,z0+b),(off,z1)]          # out from the wall, height
    for t0,t1,place,want in ((-WALL_X,WALL_X,lambda t,d,z:(t,WALL_Y+d,z),(0.,1.,-.4)),(WALL_Y,-.52,lambda t,d,z:(-WALL_X+d,t,z),(1.,0.,-.4)),(WALL_Y,-.52,lambda t,d,z:(WALL_X-d,t,z),(-1.,0.,-.4))):
        n=int(ceil((t1-t0)/.30));T=[t0+(t1-t0)*i/n for i in range(n+1)]
        for (d0,h0),(d1,h1) in zip(sec,sec[1:]):
            flat=abs(h1-h0)<.001;w=(0.,0.,-1.) if flat else want if abs(h1-h0)<.03 else (want[0],want[1],0.)
            for p,q in zip(T,T[1:]):
                P=[place(p,d0,h0),place(p,d1,h1),place(q,d1,h1),place(q,d0,h0)];x,y,_=place(.5*(p+q),off,h1)
                uvs=[((d if flat else z)/mx+.37,t/my+.11) for t,d,z in ((p,d0,h0),(p,d1,h1),(q,d1,h1),(q,d0,h0))]
                quad(a,'MeseSootWood' if ceiling_soot(x,y)>=SOOTED else 'Wood',P,[tone(*v) for v in P],w,uvs)
