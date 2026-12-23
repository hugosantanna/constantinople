"""The last blotched stone of the Bakery on the Mese, Constantinople about 1150
(final round): the undersides of the three street arches, the window sills and
the threshold still wore the spotted Limestone and Mortar pictures of the first
version of the game.

- Arches: since the corrections they are of thin bricks (mese_masonry.street_arch:
  Kariye p. 128, all of brick: B), so their underside shows the same bricks: each
  brick of either face runs on into the wall for its whole length of a foot, with
  the wide mortar joints between them; the two rows meet in the middle.
- Sills: plain worn limestone, the stone of the outer piers.
- Threshold: slabs of the same quarry, trodden and dirty, under the same meal in
  the same place (mese_front.meal).

Shop-local metres, +Y towards the Mese, floor top z = 0. Drawn on the Bakehouse
piece from mese_shell.own frames. The old calls keep their random draws. No
collision. Finishes are new; none is registered again.
"""
from mason import *
from finishes import clone
from mese_bakery import quad,rgba,_s
from mese_bread import cloud
from mese_shell import own,sink

SLAB='MeseSlabStone'       # stone of the threshold slabs; mese_front paints the meal on it
HIDDEN=.02                 # the old mortar ring and the spandrel stand this far behind the brick now


def materials():
    """New names on pictures the shop already has."""
    if SLAB in surfaces:return
    clone('MeseSillStone','MesePierStone',[.74,.66,.545],rough=1.02)
    clone(SLAB,'MesePierStone',[.66,.60,.505],rough=1.)


# ------------------------------------------------- undersides of the arches
def facing(a,u,r,rise,i):
    """The bricks street_arch really set in its two faces, as (side, finish,
    inner edge, tone): it runs once more, into a sink, with an ear at the helper
    that draws one unit. No soot in the tones: soffit() lays its own."""
    import mese_masonry as mm,mese_shell as ms
    got=[];real,soot=mm.unit_block,ms.front_soot
    def ear(f,mat,P,y,depth,colour,rng,side=1.,*q,**k):
        got.append((side,mat,[tuple(p) for p in P],colour));return real(f,mat,P,y,depth,colour,rng,side,*q,**k)
    mm.unit_block=ear;ms.front_soot=lambda x,z:0.
    try:mm.street_arch(sink(a),u,r,rise,i)
    finally:mm.unit_block,ms.front_soot=real,soot
    out=[]
    for side,mat,P,colour in got:
        inner=[p for p in P if hypot((p[0]-u)/r,(p[1]-2.28)/rise)<1.05]
        if len(inner)<2:continue
        A,B=max(((p,q) for p in inner for q in inner),key=lambda e:hypot(e[0][0]-e[1][0],e[0][1]-e[1][1]))
        if atan2((A[1]-2.28)/rise,(A[0]-u)/r)>atan2((B[1]-2.28)/rise,(B[0]-u)/r):A,B=B,A
        m=(.5*(A[0]+B[0]),.5*(A[1]+B[1]));c=colour(m[0],0.,m[1])[1]/255.
        out.append((side,mat,A,B,c))
    return out
def columns(units,u,r,rise):
    """Where the mortar sheet has its points along the arch, as angles: at both
    edges and in the middle of every joint, clear of the units of either face;
    and how dirty it is there (the edges more)."""
    at=lambda p:(atan2((p[1]-2.28)/rise,(p[0]-u)/r)+.5*pi)%tau-.5*pi      # the left springer ends just below the level of the centre
    rows=[sorted(tuple(sorted((at(A),at(B)))) for s,m,A,B,c in units if s==side) for side in (1.,-1.)];e=.0015/r
    if len(rows[0])!=len(rows[1]) or not rows[0]:return [pi*k/60 for k in range(61)],[1.]*61
    T=[0.];E=[1.]
    for k in range(len(rows[0])+1):
        lo=max(q[k-1][1] for q in rows)+e if k else 0.;hi=min(q[k][0] for q in rows)-e if k<len(rows[0]) else pi
        for t,g in (((lo,.76),(.5*(lo+hi),1.),(hi,.76)) if hi-lo>4*e else ((.5*(lo+hi),.85),)):
            if t>T[-1]+.25*e:T.append(min(t,pi));E.append(g)
    return (T,E) if T[-1]>pi-1e-6 else (T+[pi],E+[1.])
def soffit(a,u,r,rise,i):
    """The underside of street arch i between the backs of its two facings."""
    import mese_masonry as mm,mese_shell as ms
    f=own(a,'MeseSoffit%d'%i);rng=f.rng;ring=mm.Ring(u,2.28,r,rise,.30);y0,y1=.0985,-.5095
    smoke=lambda x,y,z:.80*ms.front_soot(x,z)*_s((.10-y)/.62)              # as on the two faces, growing inwards
    paint=lambda c,x,y,z:mm.sooty(min(1.,c*(.90+.20*cloud(1.7*x+3.,y+1.3*z,.11,3))),smoke(x,y,z))
    # Mortar: one curved sheet behind the bricks, 5 mm where it leaves the facings
    # (as deep as theirs), 8.5 mm further in. It starts 3 mm under them. All its
    # points lie in the joints, three across each: the bake shades every point by
    # what lies close before it (wearing.fit_floor), and points behind a brick
    # would have thrown a regular pattern of dark clouds on the joints beside it.
    # The dirt is painted instead: along the bricks and in broad, uneven patches.
    grime=lambda x,y,z:.78*(.62+.46*cloud(1.3*x+7.,.9*y+1.2*z,.19,4)+.16*(cloud(2.1*x,y+2.*z,.05,5)-.5))
    units=facing(a,u,r,rise,i);T,E=columns(units,u,r,rise);n=len(T)-1;mx,my=matfactors('MeseStreetMortar')
    Y=[y0+.003,y0-.004,y0-.035,y0-.13,-.206,y1+.13,y1+.035,y1+.004,y1-.003];m=len(Y)-1;deep=lambda y:.005+.0036*_s((min(y0-y,y-y1)-.004)/.031)
    N=[unit((-cos(t)/r,0.,-sin(t)/rise)) for t in T];S=[float(np.interp(t,ring.ts,ring.s)) for t in T]
    for k in range(n):
        for h in range(m):
            at=((k,h),(k+1,h),(k+1,h+1),(k,h+1));Q=[ring.pt(T[p],deep(Y[q])) for p,q in at];pts=[(v[0],Y[q],v[1]) for v,(p,q) in zip(Q,at)]
            quad(f,'MeseStreetMortar',pts,[paint(E[q[0]]*grime(*p),*p) for q,p in zip(at,pts)],N[k],[(S[p]/mx,Y[q]/my) for p,q in at],[N[p] for p,q in at])
    # Bricks and springers. Each runs on from its facing brick; its far end sinks
    # or stands out by a few millimetres, its long arrises are worn.
    for side,mat,A,B,c in units:
        far=-.200+rng.uniform(-.016,.010) if side>0 else -.214+rng.uniform(-.010,.016);near=y0+.0012 if side>0 else y1-.0012
        tx,tz=B[0]-A[0],B[1]-A[1];l=hypot(tx,tz);tx,tz=tx/l,tz/l;ox,oz=tz,-tx                # along the arch, and out of the opening
        if ox*(A[0]-u)/r**2+oz*(A[1]-2.28)/rise**2<0:ox,oz=-ox,-oz
        brick='Brick' in mat;w=.0028 if brick else .006;e=.0105;tilt=rng.uniform(-.0035,.0018) if brick else 0.
        mu,mv=matfactors(mat);ou,ov=rng.random(),rng.random();steps=3 if brick else 4
        def P(q,y,out):
            """q: way across the unit from A, out: how far behind its face."""
            k=out+tilt*_s((near-y)/(near-far));return (A[0]+tx*q+ox*k,y,A[1]+tz*q+oz*k)
        ys=[near+(far-near)*k/steps for k in range(steps+1)];side_=tuple(-v for v in (ox,0.,oz))
        for ya,yb in zip(ys,ys[1:]):
            for qa,qb,oa,ob,k,want in ((w,l-w,0.,0.,1.,side_),(0.,w,e,0.,.42,(-tx-ox,0.,-tz-oz)),(l-w,l,0.,e,.42,(tx-ox,0.,tz-oz))):
                pts=[P(qa,ya,oa),P(qb,ya,ob),P(qb,yb,ob),P(qa,yb,oa)];col=[paint(c,*p) for p in pts]
                if k<1.:col=[mm.shaded(v,k if o>0. else .8) for v,o in zip(col,(oa,ob,ob,oa))]
                quad(f,mat,pts,col,want,[(y/mu+ou,q/mv+ov) for q,y in ((qa,ya),(qb,ya),(qb,yb),(qa,yb))])
        pts=[P(w,far,0.),P(l-w,far,0.),P(l,far,e),P(0.,far,e)]
        quad(f,mat,pts,[mm.shaded(paint(c,*p),.5) for p in pts],(0.,-side,0.),[(p[1]/mu+ou,q/mv+ov) for p,q in zip(pts,(w,l-w,l,0.))])


def shell(a,b):
    """mese_shell.shell with its arches HIDDEN wider while it runs: the sooted skin
    it lays on the room's side of the spandrels (mese_shell.front) ended at the
    old opening, and its edge crossed the new underside as a thin dark line. Now
    it ends behind the bricks, as the spandrel does."""
    import mese_shell as ms
    kept=ms.ARCHES;ms.ARCHES=tuple((u,r+HIDDEN,crown+HIDDEN) for u,r,crown in kept)
    try:ms.shell(a,b)
    finally:ms.ARCHES=kept


# ----------------------------------------------------------- window sills
class _Bedded:
    """Turns the picture of a slab, so that the stone's beds run along it."""
    def __init__(self,mesh):self._mesh=mesh;self.rng=mesh.rng
    def __getattr__(self,k):return getattr(self._mesh,k)
    def raw(self,mat,P,N,uv,*a,**k):self._mesh.raw(mat,P,N,np.asarray(uv)[:,::-1],*a,**k)
    def face(self,mat,pts,uv=None,*a,**k):self._mesh.face(mat,pts,None if uv is None else [(v,u) for u,v in uv],*a,**k)
def sills(a):
    """The four sills, in the old ones' place and size (bake_shell draws those
    into a sink): one worn slab each, its arrises rubbed and knocked, darker
    where hands and pots have rested on the room's side, dusty by the lattice,
    streaked by rain outside."""
    from mese_front import WINDOWS
    from mese_wares import plank
    materials()
    for (x,y,z,turn),wins in WINDOWS:
        for u,d,sill,head in wins:
            f=own(a,'MeseSill%d'%round(100*u));f=f.sub(mesh=_Bedded(f.mesh)).sub(x,y,z,turn);rng=f.rng;salt=rng.uniform(0.,9.);w=.5*(d+.321)
            def tint(p,q,salt=salt,u=u,d=d):
                """Factors over the top: p along the wall, q across it (the room at q < 0)."""
                k=.90+.15*(cloud(p+salt,q,.13,1)-.5)+.09*(cloud(p+salt,q,.035,2)-.5)
                hand=exp(-((q+.5245)/.05)**2)*(.35+.65*_s((.5*d+.10-abs(p-u))/.2))*(.55+.9*cloud(p+salt,.4,.10,4))
                dust=exp(-((q+.26)/.07)**2)*_s((.5*d-abs(p-u))/.05)*(.4+.6*cloud(p+salt,q,.05,6))
                rain=_s((q-.0)/.09)*(.5+.5*cloud(p+salt,.7,.045,5))
                k*=1.-.26*hand-.20*rain;return (k*(1.+.05*dust),k*(.985-.02*hand+.05*dust),k*(.955-.05*hand+.08*dust))
            plank(f,'MeseSillStone',u-w,u+w,-.5245,.0985,sill+.018,.164,tint,rng,b=.013,step=.055,dents=9,under=.74)
    a.mesh.flush()


# -------------------------------------------------------------- threshold
def slab_wear(X,Y):
    """What years of feet and dirt do to the threshold's stone, as a factor on
    its colour in linear light, over a grid of shop points (the same shape with a
    last axis of 3): clean and rubbed where people step over it, most in the
    middle bay; grey dirt along the street's edge, by the piers and in patches."""
    from mese_front import PIERS,_noise,_sm
    px,py=X[0,1]-X[0,0],Y[1,0]-Y[0,0];rng=np.random.default_rng(seedfor('MeseSlabWear'))
    noise=lambda sx,sy:_noise(X.shape,rng,sx/px,sy/py)
    broad,mid,fine=noise(.16,.07),noise(.045,.03),noise(.010,.010)
    walk=np.exp(-((X-.12)/.85)**2)+.55*np.exp(-((X-2.2)/.5)**2)+.35*np.exp(-((X+2.9)/.9)**2)
    dirt=.30+.16*broad+.11*mid+.05*fine-.22*np.clip(walk,0,1)*np.exp(-((Y-.12)/.12)**2)
    dirt+=.42*_sm((Y-.235+.02*mid)/.08)
    for cx,hw in PIERS:
        d=np.maximum(np.maximum(cx-hw-X,X-cx-hw),0.);dirt+=.30*np.exp(-(d/.06)**2)
    dirt=np.clip(dirt,0.,1.)[...,None]
    return (1.+.05*mid[...,None])*(1.-dirt*np.array([.60,.61,.63]))
def groove(X,Y):
    """The groove along the threshold in which boards stood to shut the bays at
    night, with a wider seat at each pier, over shop points: (how deep, 0..1; how
    much darker its foot and corners are, 0..1). Feet have rubbed its edges down
    in the middle bay."""
    from mese_front import PIERS,_noise
    px,py=X[0,1]-X[0,0],Y[1,0]-Y[0,0];rng=np.random.default_rng(seedfor('MeseSlabGroove'))
    noise=lambda sx,sy:_noise(X.shape,rng,sx/px,sy/py)
    wander=.0016*noise(.22,9.)+.0007*noise(.014,.02);half=.0175+.0009*noise(.10,9.)
    rub=np.exp(-((X-.12)/.70)**4);chip=np.clip(noise(.016,.012)-1.5,0.,1.)*.006
    inside=half+chip-np.abs(Y-.080-wander)                                          # metres from its edge, inwards
    for cx,hw in PIERS:
        d=np.abs(X-cx)-hw;inside=np.maximum(inside,np.minimum(.078-d,.0290-np.abs(Y-.080)))
    g=np.clip(inside/(.0016+.0060*rub)+.5,0.,1.)
    corner=np.exp(-(np.maximum(inside,0.)/.0050)**2)*g
    return g*(1.-.35*rub),np.clip(g*(.52+.08*noise(.03,.012))+.40*corner*(1.-.5*rub),0.,.93)
