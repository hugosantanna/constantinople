"""Corrections to the oven and the interior of the Bakery on the Mese,
Constantinople about 1150 (package C): brick arches, smoke breast, inner oven
mouth, iron oven door, the covered brick under the windows and split firewood.

Shop-local metres, +Y towards the Mese, floor top z = 0 (the shop frame of
bakehouse.py); the oven frame of mese_bakery.py has its origin on the hearth.

Evidence (three audits of 21 and 22 December 2026).
- Brick and joint: churches of about 1080 to 1200 in the city have bricks of 4
  to 5 cm, with 8 to 12 cm of mortar between two visible ones (Pantokrator 4
  and 10.5 to 12 cm; Aran 1979; grade B), because every second brick was set
  back and hidden in the mortar. Arches of the eleventh and twelfth centuries
  used the same thin bricks and joints wider than the bricks (Nea Moni on
  Chios: bricks 3.5 to 5.5 cm, joints about 7 cm; Chortiatis: 3 and about 7
  cm; Vocotopoulos 1979; grade B). The arches here take the plain bond of the
  oven's own wall, brick and joint about 4.4 and 4.3 cm.
- Brick only: single stones among the bricks of an arch mark the capital's
  buildings of about 1260 to 1350 (Ousterhout, Kariye Camii, 1987, p. 128); the
  twelfth-century arches described there are all of brick (grade B). Only the
  springers of the street arches are stone. No source was found for a smooth
  stone moulding round an arch.
- Smoke breast: in a bakery at Pompeii a chimney stood over the front of the
  oven, its pipe cased in masonry; in a house there the walls over the oven's
  front draw together, probably towards a built flue (Monteix and others, 2015
  and 2014; grade C). Chimneys were known in the city: a law
  book of about 870 to 907 (Procheiros Nomos, repeated by Harmenopoulos) names
  the chimney of a bath-house, and Eustathios (twelfth century) compares the
  head of a chimney to a pierced cap (grade B for the thing). No form of a
  bakery's chimney is known; shape, size and render are a choice (D). A canopy
  on a lintel and corbels is how a Frankish fireplace is described (Yehuda
  2020), so that form is gone.
- Inner mouth: a Byzantine bread oven at Kherson had its mouth strengthened with
  small stone posts (Golofast and Ryzhov 2003; grade B); the brick ring over
  the posts is a choice (D).
- Oven door: a bakery oven of Pompeii was found closed with an iron door
  (Fiorelli 1875; Della Corte 1965; grade C). Plates, rivets and grips are a
  choice (D).
- Firewood was cut with the axe and split (inference; D for the forms).

Random numbers. The old voussoirs, jamb blocks, cornice and billets still run
in their places, into mese_shell.sink frames that share the piece's generator
and drop the geometry, so every later draw is unchanged. Everything here draws
from mese_shell.own frames. No collision is added or changed.
"""
from mason import *
from finishes import clone,writeimage
from bread import OVEN,LOT
from street import streetFrame
from shapely.geometry import Polygon,Point,box as cell
from shapely.ops import unary_union
from mese_bakery import rgba,raw,quad,mixc,_s,plume,smoke_film,Lean,MOUTH,WALL
from mese_shell import own,_field
import mese_soot

TEX=TEXTURES
_save=writeimage
BRICK_T=.044           # thickness of a brick, as in the oven wall's bond
COURSE=4.52/52         # that bond's course: one brick and one bed
RECESS=.008            # the joints lie this far behind the bricks (joins cuts at 4 mm)
STREET_RECESS=.0055    # less in the street arches: joints of the time were filled nearly flush (Kariye, p. 16)
STREET_JOINT=.044      # the joint the street arches aim at, at mid height


# ------------------------------------------------------------ finishes
def _masonry_maps(brick,mortar):
    """Fired brick alone and lime mortar alone, for bricks and joints that are
    modelled one by one. Both come from the recipe of the oven wall's own bond
    (masonry_craft, 'Oven'), at twice its resolution, so an arch and the wall
    round it are of one clay and one mortar."""
    paths=[TEX/(k+s) for k in (brick,mortar) for s in ('_C.png','_N.png','_M.png')]
    if all(p.exists() for p in paths):return
    import masonry_craft as craft
    from house_craft import fade,mix,rgb,shade as tint,finish as pack
    from regional_plaster import _field as lattice
    n,m=1024,1.13
    bond=craft.BONDS['Oven'];k=m/bond.metres
    def fields(key):
        rng=np.random.default_rng(seedfor(key));_,_,g0=lattice(rng,n)
        g=lambda a,b=None:g0(max(2,round(a*k)),None if b is None else max(2,round(b*k)))
        grit=g(648);sand=rng.standard_normal((n,n),dtype='f')
        void=fade((.49*grit-.94*sand+.27*g(179)-1.8)*2.9)
        return g0,g,grit,sand,void
    one=np.ones((n,n),'f')
    # Brick. Its firing drifts across the tile, so bricks cut from different
    # places come out orange, red or purple.
    g0,g,grit,sand,void=fields(brick)
    fire=np.clip(.95*g0(5)+.45*g0(9),-2.,2.);face=np.clip(g0(7),-2.,2.)
    colour,depth=craft._brick(bond,0.*one,one,one,fire,0.*one,face,g,sand,grit,void)
    scorched=fade((g(13,26)+.32*grit+fire*.37-.83)*1.72)
    colour=mix(colour,tint(rgb((91,67,60)),8.*grit+4.*sand),.74*scorched)
    smear=fade((g(61,97)+.5*g(210)+.2*grit-1.35)*1.6)              # lime left by the trowel
    colour=mix(colour,tint(rgb((196,180,160)),7.*grit+5.*sand),.62*smear)
    depth=depth+.0005*smear-.0006*scorched
    rough=.79+.021*grit+.036*void+.018*sand+.05*smear
    for s,im in zip(('_C.png','_N.png','_M.png'),pack(colour,depth,rough,29.*void+3.,(m,m))):_save(TEX/(brick+s),im)
    clay=colour
    g0,g,grit,sand,void=fields(mortar)
    colour,depth,_=craft._mortar(bond,g,sand,grit,clay,void,-one)
    damp=.5*g0(5)+.35*g0(13)
    colour=tint(colour,4.5*damp)
    rough=.88+.021*grit+.036*void+.018*sand
    for s,im in zip(('_C.png','_N.png','_M.png'),pack(colour,depth,rough,29.*void+4.,(m,m))):_save(TEX/(mortar+s),im)
def _iron_maps(key):
    """Bloomery iron beaten out by hand: overlapping hammer dents, flaking black
    scale and brown rust. Scale and rust are oxides, so most of the surface
    answers light like stone and only a little of it like metal; the first maps
    (MeseOvenIronA) were so dark and metallic that the plate read as leather in
    its dark corner."""
    if (TEX/(key+'_M.png')).exists():return
    from scipy.spatial import cKDTree
    n=1024;rng=np.random.default_rng(seedfor(key))
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    pts=rng.random((330,2));tiled=np.concatenate([pts+(i,j) for i in (-1,0,1) for j in (-1,0,1)])
    d,_=cKDTree(tiled).query(np.column_stack([x.ravel(),y.ravel()]),k=2)
    dent=(d[:,0]**2).reshape(n,n)*330.;edge=np.clip(1.-(d[:,1]-d[:,0]).reshape(n,n)*70.,0.,1.)
    broad=_field(n,rng,90);cloud=_field(n,rng,26);fine=_field(n,rng,4.);grain=_field(n,rng,.8)
    rust=np.clip(.45+.2*cloud+.24*broad+.13*fine,0.,1.)
    scale=np.clip((.8*_field(n,rng,12)+.35*fine-.75)*1.6,0.,1.)*(1.-.5*rust)
    pits=np.clip(_field(n,rng,1.8)-2.1,0.,None)
    dark,brown=np.array([97.,94.,92.]),np.array([128.,91.,66.])
    base=dark+(brown-dark)*rust[...,None]
    base=base*(1.-.34*scale)[...,None]+(4.*grain+6.*fine-30.*pits+14.*edge)[...,None]
    height=1.5*dent+.5*edge+.22*fine*rust+.16*grain*rust+.8*scale-1.2*pits
    _save(TEX/(key+'_C.png'),base)
    from finishes import norm
    _save(TEX/(key+'_N.png'),norm(height,1.1))
    _save(TEX/(key+'_M.png'),np.dstack([np.clip(.97-.12*edge-.2*pits,0,1),np.clip(.47+.33*rust+.03*grain,0,1),np.clip(.34*(1.-1.25*rust),0,1)])*255.)
def materials():
    """Register the package's finishes before any geometry uses them. The names
    are new; no existing recipe or texture is redefined."""
    if 'MeseArchBrick' in surfaces:return
    _masonry_maps('MeseArchBrickA','MeseArchMortarA')
    for name in ('Brick','Mortar'):
        finish('MeseArch'+name,0xffffff,1.,1.,(1.13,1.13),colorMap='MeseArch%sA_C'%name,
               normalMap='MeseArch%sA_N'%name,armMap='MeseArch%sA_M'%name,weathered=True)
    # The street front is built with a browner lime and a paler brick (OldBrick).
    clone('MeseStreetBrick','MeseArchBrick',[1.02,.98,.9])
    clone('MeseStreetMortar','MeseArchMortar',[1.12,.98,.85])
    # The oven's front, its arch and the coat on the breast after years of smoke.
    mese_soot.materials()
    import mese_oven_foot;mese_oven_foot.materials()      # its foot after years of ash, hands and brooms
    import mese_oven_gear;mese_oven_gear.materials()
    _iron_maps('MeseOvenIronB')
    finish('MeseOvenIron',[1.,1.,1.],1.,1.,(.6,.6),colorMap='MeseOvenIronB_C',normalMap='MeseOvenIronB_N',armMap='MeseOvenIronB_M')
    # Split wood: the project's rough_wood scan, warmer and paler than the
    # weathered boards it is used for elsewhere.
    clone('MeseCleftWood','Wood',[1.62,1.28,.92],rough=1.05)


def sooty(c,s,warm=.012):
    """mese_bakery.sooty, but exactly grey once it is nearly black: vertex
    colour is stored in 8-bit linear steps, and channels that round apart show
    as red and green streaks (mese_shell, round 2)."""
    v=c*max(0.,1.-.95*s)**2.2
    if v<.045:
        k=max(0,int(255.*v+.5));return (k,k,k,255)
    return raw(v*(1.+warm*s),v,v*(1.-warm*s))


FLANK=.3               # what a brick's side keeps of its face's tone inside a joint
def shaded(c,k):
    """A vertex colour taken down to the share k; near black exactly grey."""
    v=[int(q*k**2.2+.5) for q in c[:3]]
    if max(v)<12:v=[int(sum(v)/3.+.5)]*3
    return (*v,c[3])


# ------------------------------------------------------------ one brick
def quad3(f,mat,tri,c,want,uv,normal=None):
    nrm=cross(minus(tri[1],tri[0]),minus(tri[2],tri[0]))
    if dot(nrm,want)<0:tri=tri[::-1];c=c[::-1];uv=uv[::-1]
    f.face(mat,tri,c=c,uv=uv,normal=normal)
def _inset(P,b):
    """A convex outline (counter-clockwise) moved inwards by b."""
    n=len(P);L=[]
    for i in range(n):
        (x0,z0),(x1,z1)=P[i],P[(i+1)%n];l=max(1e-9,hypot(x1-x0,z1-z0))
        nx,nz=-(z1-z0)/l,(x1-x0)/l
        L.append((nx,nz,nx*x0+nz*z0+b))
    out=[]
    for i in range(n):
        p,q=L[i-1],L[i];d=p[0]*q[1]-p[1]*q[0]
        out.append((P[i][0]+q[0]*b,P[i][1]+q[1]*b) if abs(d)<1e-3 else ((p[2]*q[1]-q[2]*p[1])/d,(p[0]*q[2]-q[0]*p[2])/d))
    return out
def _split(P,step):
    """Points added along the edges of an outline, so vertex colour can vary."""
    out=[]
    for (x0,z0),(x1,z1) in zip(P,P[1:]+P[:1]):
        k=max(1,int(ceil(hypot(x1-x0,z1-z0)/step)))
        out+=[(x0+(x1-x0)*i/k,z0+(z1-z0)*i/k) for i in range(k)]
    return out
def unit_block(f,mat,P,y,depth,colour,rng,side=1.,axis=(1.,0.),b=.004,step=.075,keep=None,joint=None,bent=False):
    """One brick or stone seen end on: the convex outline P (x, z) with its face
    at y looking along side*Y, chamfered by b, its sides running back by depth.
    axis is the direction of the long edge, along which the texture runs.
    keep(n) drops the sides whose outward normal (x, z) it refuses; joint(n)
    tells which sides lie in a joint (by default the long ones). bent gives
    those the normal of the face, so that no light from behind reaches them."""
    if signedsweep(P)<0:P=P[::-1]
    Q=_split(P,step);R=_inset(Q,b)
    mx,my=matfactors(mat);ou,ov=rng.random(),rng.random()
    cx=sum(p[0] for p in Q)/len(Q);cz=sum(p[1] for p in Q)/len(Q)
    ex,ez=axis
    def uv(x,z):return (((x-cx)*ex+(z-cz)*ez)/mx+ou,(-(x-cx)*ez+(z-cz)*ex)/my+ov)
    c=lambda x,yy,z:colour(x,yy,z)
    n=len(Q);y1=y-side*b;y2=y-side*depth;flat=[(0.,side,0.)]*4
    for i in range(n):
        j=(i+1)%n
        tri=[(cx,y,cz),(R[i][0],y,R[i][1]),(R[j][0],y,R[j][1])]
        quad3(f,mat,tri,[c(*p) for p in tri],(0.,side,0.),[uv(p[0],p[2]) for p in tri])
        dx,dz=Q[j][0]-Q[i][0],Q[j][1]-Q[i][1];l=hypot(dx,dz)
        if l<1e-6:continue
        nx,nz=dz/l,-dx/l
        long_=abs(dx*ex+dz*ez)>.7*l;hidden=long_ if joint is None else joint((nx,nz))
        # The long sides stand a few millimetres clear of the mortar, dirty and
        # in the joint's own shade, and so do the arrises towards them. The
        # oven's two lamps cast no shadows, and clean ones would glow like a
        # wire round every brick.
        pts=[(R[i][0],y,R[i][1]),(R[j][0],y,R[j][1]),(Q[j][0],y1,Q[j][1]),(Q[i][0],y1,Q[i][1])]
        tone=[c(*p) for p in pts]
        if hidden:tone=[shaded(q,k) for q,k in zip(tone,(.6,.6,FLANK,FLANK))]
        quad(f,mat,pts,tone,(nx,side,nz),[uv(p[0],p[2]) for p in pts],flat if hidden and bent else None)
        if keep is not None and not keep((nx,nz)):continue
        pts=[(Q[i][0],y1,Q[i][1]),(Q[j][0],y1,Q[j][1]),(Q[j][0],y2,Q[j][1]),(Q[i][0],y2,Q[i][1])]
        def side_uv(p):
            s,t=uv(p[0],p[2]);w=(p[1]-y1)
            return (s,t+w/my) if long_ else (s+w/mx,t)
        tone=[c(*p) for p in pts]
        if hidden:tone=[shaded(q,FLANK) for q in tone]
        quad(f,mat,pts,tone,(nx,0.,nz),[side_uv(p) for p in pts],flat if hidden and bent else None)


def ragged(P,rng,amp=.22,levels=3):
    """A closed outline broken up the way old plaster breaks: every edge gets
    a midpoint pushed out or in by up to amp of its length, `levels` times."""
    for _ in range(levels):
        Q=[]
        for (x0,z0),(x1,z1) in zip(P,P[1:]+P[:1]):
            k=rng.uniform(-amp,amp);t=rng.uniform(.38,.62)
            Q+=[(x0,z0),(x0+(x1-x0)*t-(z1-z0)*k,z0+(z1-z0)*t+(x1-x0)*k)]
        P=Q;amp*=.8
    return Polygon(P).buffer(0)
def rough_stone(f,mat,P,y,colour,rng,depth=.07,b=.012,amp=.005,step=.032,lit=None):
    """A stone dressed with the point only: outline P (x, z), its face at y
    towards +Y uneven by amp, its arrises worn, its sides running back. lit(n)
    tells which sides the fire can reach; the others are dark and, as in
    unit_block, carry the normal of the face."""
    from mese_bakery import _triangles
    if signedsweep(P)<0:P=P[::-1]
    Q=_split(P,.03);n=len(Q);w0,w1=rng.uniform(0.,tau),rng.uniform(0.,tau)
    cx=sum(q[0] for q in Q)/n;cz=sum(q[1] for q in Q)/n
    chips=[(rng.randrange(n),rng.uniform(.006,.013)) for _ in range(4)]
    def worn(i):
        """The outline pulled in a little, unevenly, and more at a chip."""
        x,z=Q[i];e=.0016*(1.+sin(1.3*i+w0))+.001*(1.+sin(2.9*i+w1))+sum(d*max(0.,1.-min(abs(i-k),n-abs(i-k))/1.6) for k,d in chips)
        l=max(1e-6,hypot(cx-x,cz-z));return (x+(cx-x)/l*e,z if z<.01 else z+(cz-z)/l*e)
    Q=[worn(i) for i in range(n)]
    R=_inset(Q,b);rim=Polygon(R).exterior
    mx,my=matfactors(mat);ou,ov=rng.random(),rng.random()
    ph=[rng.uniform(0.,tau) for _ in range(6)]
    def h(x,z):
        w=min(1.,rim.distance(Point(x,z))/.03)
        return amp*_s(w)*(.5*sin(38.*x+ph[0]+1.8*sin(27.*z+ph[1]))+.5*sin(45.*z+ph[2]+1.5*sin(31.*x+ph[3]))+.35*sin(131.*x+97.*z+ph[4])*sin(113.*z-59.*x+ph[5])-.35)
    def nrm(x,z):
        e=.004;return unit((-(h(x+e,z)-h(x-e,z))/(2*e),1.,-(h(x,z+e)-h(x,z-e))/(2*e)))
    for tri in _triangles(R,step,(),True):
        pts=[(x,y+h(x,z),z) for x,z in tri];c=[colour(*q) for q in pts];ns=[nrm(x,z) for x,z in tri];uv=[(x/mx+ou,-z/my+ov) for x,z in tri]
        g=cross(minus(pts[1],pts[0]),minus(pts[2],pts[0]))
        if g[1]<0:pts,c,ns,uv=pts[::-1],c[::-1],ns[::-1],uv[::-1]
        f.face(mat,pts,c=c,uv=uv,normal=ns)
    for i in range(n):
        j=(i+1)%n;dx,dz=Q[j][0]-Q[i][0],Q[j][1]-Q[i][1];l=max(1e-9,hypot(dx,dz));nx,nz=dz/l,-dx/l
        dark=lit is not None and not lit((nx,nz));flat=[(0.,1.,0.)]*4 if dark else None
        pts=[(R[i][0],y,R[i][1]),(R[j][0],y,R[j][1]),(Q[j][0],y-b,Q[j][1]),(Q[i][0],y-b,Q[i][1])]
        quad(f,mat,pts,[shaded(colour(*q),k) for q,k in zip(pts,(.6,.6,.3,.3) if dark else (.45,.45,.3,.3))],(nx,1.,nz),[(q[0]/mx+ou,-q[2]/my+ov) for q in pts],flat)
        pts=[(Q[i][0],y-b,Q[i][1]),(Q[j][0],y-b,Q[j][1]),(Q[j][0],y-depth,Q[j][1]),(Q[i][0],y-depth,Q[i][1])]
        quad(f,mat,pts,[shaded(colour(*q),.4 if dark else 1.) for q in pts],(nx,0.,nz),[((q[0]*nz-q[2]*nx)/mx+ou,q[1]/my+ov) for q in pts],flat)


# ------------------------------------------------------------ arches
class Ring:
    """The outline of mason.arch: a half ellipse round (x, z) with half width r
    and rise at the intrados, and the extrados `thick` further out on both axes.
    Bricks are set out along its middle line by length, square to it, so all
    of them are equally thick and the joints widen outwards, as in a real arch
    of thin bricks. (mason.voussoirs spaces them by angle: on a flat arch they
    grow from 5 cm at the springing to 12 cm at the crown.)"""
    def __init__(self,x,z,r,rise,thick,t0=0.,t1=pi):
        self.x,self.z,self.r,self.rise,self.thick=x,z,r,rise,thick
        self.a,self.b=r+.5*thick,rise+.5*thick
        self.ts=np.linspace(t0,t1,1601);P=np.stack([self.a*np.cos(self.ts),self.b*np.sin(self.ts)],1)
        self.s=np.r_[0.,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];self.length=float(self.s[-1])
    def t(self,s):return float(np.interp(s,self.s,self.ts))
    def pt(self,t,d):return self.x+(self.r+d)*cos(t),self.z+(self.rise+d)*sin(t)
    def unit(self,s,w,lean=0.,d0=0.,d1=0.):
        """Outline of a unit w wide at length s along the middle line, and its
        long direction; lean in radians; d0, d1 move its inner and outer end."""
        t=self.t(s);px,pz=self.a*cos(t),self.b*sin(t)
        a=atan2(sin(t)/self.b,cos(t)/self.a)+lean;nx,nz=cos(a),sin(a)
        def meet(e,d):
            x,z=px-nz*e,pz+nx*e;A,B=self.r+d,self.rise+d
            qa=(nx/A)**2+(nz/B)**2;qb=2.*(x*nx/A**2+z*nz/B**2);qc=(x/A)**2+(z/B)**2-1.
            q=(-qb+sqrt(max(0.,qb*qb-4.*qa*qc)))/(2.*qa)
            return self.x+x+q*nx,self.z+z+q*nz
        T=self.thick
        return [meet(-.5*w,d0),meet(.5*w,d0),meet(.5*w,T+d1),meet(-.5*w,T+d1)],(nx,nz)
def pattern(ring,stones,bricks,stone_w,joint=.043):
    """Widths along the ring: `stones` stone units (0 for none, 2 for the
    springers, more for stones between them too) between equal groups of
    bricks. Returns [(kind, centre, width)] and the joint that results."""
    groups=stones-1 if stones>1 else 1
    if stones:
        kinds=[]
        for g in range(groups):kinds+=['stone']+['brick']*bricks
        kinds+=['stone']
    else:kinds=['brick']*bricks
    W=[stone_w if k=='stone' else BRICK_T for k in kinds]
    j=(ring.length-sum(W))/len(W)
    out=[];s=.5*j
    for k,w in zip(kinds,W):out.append((k,s+.5*w,w));s+=w+j
    return out,j
def lay_ring(f,ring,units,y,depth,mats,colour,rng,side=1.,clip=None,keep=None,ragged=1.,wild=.05,bent=False,shift=.0025):
    """Set the units of a ring with their faces at y. mats maps 'brick' and
    'stone' to finishes; colour(kind, tone) gives a function of the point."""
    for kind,s,w in units:
        tone=rng.uniform(.84,1.1)
        w=w*rng.uniform(1.-wild,1.+wild);s+=ragged*rng.uniform(-.0025,.0025)
        P,axis=ring.unit(s,w,ragged*rng.uniform(-.02,.02),ragged*rng.uniform(0.,.004),ragged*rng.uniform(-.004,.004))
        # A knocked corner here and there.
        if rng.random()<.22*ragged:
            i=rng.randrange(4);e=rng.uniform(.006,.013)
            a_,b_,c_=P[i-1],P[i],P[(i+1)%4]
            la,lc=hypot(a_[0]-b_[0],a_[1]-b_[1]),hypot(c_[0]-b_[0],c_[1]-b_[1])
            P=P[:i]+[tuple(b_[q]+(a_[q]-b_[q])*e/la for q in (0,1)),tuple(b_[q]+(c_[q]-b_[q])*e/lc for q in (0,1))]+P[i+1:]
        if clip is not None:
            g=Polygon(P).intersection(clip)
            if g.is_empty or g.geom_type!='Polygon' or g.area<3e-4:continue
            P=[(float(a),float(b)) for a,b in list(g.exterior.coords)[:-1]]
            # Points that nearly coincide after the cut upset the inset.
            P=[p for i,p in enumerate(P) if hypot(p[0]-P[i-1][0],p[1]-P[i-1][1])>.004]
            if len(P)<3:continue
        # Only the inner end, the soffit of the arch, is a face of its own; the
        # long sides lie in joints and the back under mortar, moulding or soot.
        unit_block(f,mats[kind],P,y+side*rng.uniform(-shift,shift),depth,colour(kind,tone),rng,side,axis,.006 if kind=='stone' else .004,keep=keep,
                   joint=lambda q,a=axis:q[0]*a[0]+q[1]*a[1]>-.7,bent=bent)
def joint_ring(f,mat,ring,y,colour,side=1.,under=None,over=None,clip=None,t0=None,t1=None,step=.045,d0=.005,d1=-.0085,bent=False):
    """The mortar of a ring: a face at y between the curves d0 outside the
    intrados and d1 outside the extrados, and strips running back to y = under
    on the soffit and y = over on the back of the ring."""
    t0=ring.ts[0] if t0 is None else t0;t1=ring.ts[-1] if t1 is None else t1
    n=max(4,int(ceil(ring.length/step)));m=max(2,int(ceil(ring.thick/(1.35*step))))
    ts=[ring.t(ring.length*i/n) for i in range(n+1)];ds=[d0+(ring.thick+d1-d0)*k/m for k in range(m+1)]
    mx,my=matfactors(mat)
    def inside(P):return clip is None or clip.contains(Point(sum(p[0] for p in P)/len(P),sum(p[2] for p in P)/len(P)))
    for i in range(n):
        for k in range(m):
            q=(ring.pt(ts[i],ds[k]),ring.pt(ts[i+1],ds[k]),ring.pt(ts[i+1],ds[k+1]),ring.pt(ts[i],ds[k+1]))
            if clip is not None and not clip.contains(Polygon(q)):
                g=Polygon(q).intersection(clip)
                if g.geom_type!='Polygon' or g.area<1e-6:continue
                q=[(float(a),float(b)) for a,b in list(g.exterior.coords)[:-1]]
            for h in range(1,len(q)-1):
                pts=[(q[e][0],y,q[e][1]) for e in (0,h,h+1)]
                quad3(f,mat,pts,[colour(*p) for p in pts],(0.,side,0.),[(p[0]/mx,-p[2]/my) for p in pts])
        for back,d,sgn in ((under,ds[0],-1.),(over,ds[-1],1.)):
            if back is None:continue
            p,q=ring.pt(ts[i],d),ring.pt(ts[i+1],d);mid=((p[0]+q[0])*.5-ring.x,(p[1]+q[1])*.5-ring.z)
            r=max(1,int(ceil(abs(y-back)/.09)))
            for h in range(r):
                ya,yb=y+(back-y)*h/r,y+(back-y)*(h+1)/r
                pts=[(p[0],ya,p[1]),(q[0],ya,q[1]),(q[0],yb,q[1]),(p[0],yb,p[1])]
                if inside(pts):quad(f,mat,pts,[colour(*k_) for k_ in pts],(sgn*mid[0]/ring.a**2,0.,sgn*mid[1]/ring.b**2),
                                    [(ring.length*(i+e)/n/mx,v/my) for e,v in ((0,ya),(1,ya),(1,yb),(0,yb))],[(0.,side,0.)]*4 if bent and sgn>0 else None)


# ------------------------------------------------------------ 2: oven arch, jambs, log store
def arch_soot(x,y,z):
    """Smoke on the oven's outer arch: thickest at the crown, where it rolls
    out, thinner down to the springing (the same smoke as on the front)."""
    return mese_soot.on(x,z)
def oven_arch(m,r):
    """The frozen outer arch (half width r, springing .326, rise .448) in thin
    bricks, the crown blackened, on jambs of thin bricks. The clear opening is
    the old one: no brick comes inside its intrados."""
    f=own(m,'MeseOvenArch');rng=f.rng
    ring=Ring(0.,.326,r,.448,.206)
    face=.28;units,joint=pattern(ring,0,27,0.)
    def colour(kind,tone):
        c,ks,kh=mese_soot.brick(tone)        # each brick took smoke and heat its own way
        return lambda x,y,z:mese_soot.fired(c,ks*arch_soot(x,y,z),kh*mese_soot.scorch(x,z))
    lay_ring(f,ring,units,face,.15,dict(brick='MeseArchBrickOld'),colour,rng,bent=True)
    bed=lambda x,y,z:mese_soot.fired(.5,.08+arch_soot(x,y,z))
    joint_ring(f,'MeseArchMortarOld',ring,face-RECESS,bed,under=.128,over=.2,bent=True)
    # Jambs: four thin bricks a side on beds of mortar, in the place of the four
    # old blocks; their inner ends stand where the old reveal stood.
    for sd in (-1,1):
        x0,x1=r-.012,r+.2055
        for k in range(4):
            z0=.014+.0845*k+rng.uniform(-.0015,.0015);h=BRICK_T*rng.uniform(.95,1.05)
            a,b=x0+rng.uniform(0.,.004),x1+rng.uniform(-.006,.003)
            P=[(sd*a,z0),(sd*b,z0+rng.uniform(-.001,.001)),(sd*b,z0+h),(sd*a,z0+h+rng.uniform(-.001,.001))]
            c,ks,kh=mese_soot.brick(rng.uniform(.84,1.1));c*=1.-.06*k
            # The reveal is as deep as the old one and blacker towards the back.
            reveal=lambda x,y,z,c=c,ks=ks,kh=kh:mese_soot.fired(c,min(.93,max(ks*arch_soot(x,y,z),.12+.78*_s((.262-y)/.12)*_s((.86-abs(x))/.02))),kh*mese_soot.scorch(x,z))
            unit_block(f,'MeseArchBrickOld',P,.2715+rng.uniform(-.003,.003),.36,reveal,rng,axis=(1.,0.),step=.07)
        bed=lambda x,y,z:mese_soot.fired(.5,min(.93,max(.08+arch_soot(x,y,z),.12+.78*_s((.262-y)/.12)*_s((.86-abs(x))/.02))))
        a,b=sorted((sd*(x0+.007),sd*(x1-.006)))
        _panel(f,'MeseArchMortarOld',(a,b),(0.,.352),.2635,bed)
        # Its returns into the opening and back to the oven's face outside.
        _reveal(f,'MeseArchMortarOld',sd*(x0+.007),(.07,.2635),(0.,.352),bed,-sd)
        _reveal(f,'MeseArchMortarOld',sd*(x1-.009),(.09,.2635),(0.,.352),lambda x,y,z:mese_soot.fired(.5,.5),sd)
def band(m,r):
    """In place of the smooth grey moulding round the oven arch: one course of
    bricks laid flat on the back of the ring, on a bed of mortar, its
    feet on a brick let into the wall on each side. Front and depth are the
    moulding's (y .2185, back to the wall). Further rings of brick round an
    arch are attested; for a flat course no source was found (D)."""
    f=own(m,'MeseOvenBand');rng=f.rng
    bed,front=.03,.2185
    ring=Ring(0.,.326,r+.206+bed,.448+.206+bed,BRICK_T);n=14
    w=(ring.length-n*.0415)/n;j=(ring.length-n*w)/n
    for i in range(n):
        k=rng.uniform(.93,1.05);P,axis=ring.unit((i+.5)*(w+j)+rng.uniform(-.004,.004),w*k,rng.uniform(-.012,.012),rng.uniform(0.,.003),rng.uniform(.003,.008))     # clear of the mortar ring behind
        c,ks,kh=mese_soot.brick(rng.uniform(.84,1.1))
        cx,cz=sum(p[0] for p in P)/4.,sum(p[1] for p in P)/4.
        # Its back, out of the wall, is seen from the side and lies in soot and dust.
        unit_block(f,'MeseArchBrickOld',P,front+rng.uniform(-.003,.003),.14,lambda x,y,z,c=c,ks=ks,kh=kh:mese_soot.fired(c,ks*arch_soot(x,y,z),kh*mese_soot.scorch(x,z)),rng,
                   axis=(-axis[1],axis[0]),joint=lambda q,cx=cx,cz=cz:q[0]*cx/ring.a**2+q[1]*(cz-ring.z)/ring.b**2<.55*hypot(cx/ring.a**2,(cz-ring.z)/ring.b**2),bent=True)
    under=Ring(0.,.326,r+.2045,.448+.2045,bed+BRICK_T)
    joint_ring(f,'MeseArchMortarOld',under,front-RECESS,lambda x,y,z:mese_soot.fired(.5,.08+arch_soot(x,y,z)),over=.09,bent=True)
    for sd in (-1,1):
        P=[(sd*(r+.208),.281),(sd*(r+.31),.281),(sd*(r+.31),.325),(sd*(r+.208),.325)]
        unit_block(f,'MeseArchBrickOld',P,front+.004,.14,lambda x,y,z,c=.45*rng.uniform(.9,1.05):mese_soot.fired(c,arch_soot(x,y,z)),rng,axis=(1.,0.),joint=lambda q:False)
def _panel(f,mat,xs,zs,y,colour,side=1.,step=.05):
    mx,my=matfactors(mat);nu=max(1,int(ceil((xs[1]-xs[0])/step)));nv=max(1,int(ceil((zs[1]-zs[0])/step)))
    for i in range(nu):
        for j in range(nv):
            a,b=(xs[0]+(xs[1]-xs[0])*(i+e)/nu for e in (0,1));c,d=(zs[0]+(zs[1]-zs[0])*(j+e)/nv for e in (0,1))
            pts=[(a,y,c),(b,y,c),(b,y,d),(a,y,d)]
            quad(f,mat,pts,[colour(*p) for p in pts],(0.,side,0.),[(p[0]/mx,-p[2]/my) for p in pts])
def _reveal(f,mat,x,ys,zs,colour,sgn,step=.05):
    mx,my=matfactors(mat);nu=max(1,int(ceil((ys[1]-ys[0])/step)));nv=max(1,int(ceil((zs[1]-zs[0])/step)))
    for i in range(nu):
        for j in range(nv):
            a,b=(ys[0]+(ys[1]-ys[0])*(i+e)/nu for e in (0,1));c,d=(zs[0]+(zs[1]-zs[0])*(j+e)/nv for e in (0,1))
            pts=[(x,a,c),(x,b,c),(x,b,d),(x,a,d)]
            quad(f,mat,pts,[colour(*p) for p in pts],(sgn,0.,0.),[(p[1]/mx,-p[2]/my) for p in pts])
def store_arch(f):
    """The segmental arch over the log store (floor frame of the oven): thin
    bricks between the stone jambs, on a slim brick reveal down to the plinth.
    The old springers hung in the air in front of the recess's side walls."""
    import mese_oven_foot as foot        # as old as the oven's own arch above
    f=own(f,'MeseStoreArch');rng=f.rng
    ring=Ring(0.,.367,.759,.256,.139)
    face=.245
    units,j=pattern(ring,0,22,0.)
    colour,bed=foot.arch,foot.arch_bed
    seen=cell(-.795,.3,.795,.9)          # beyond this the stone jambs cover it
    lay_ring(f,ring,units,face,.05,dict(brick='MeseArchBrickOld'),colour,rng,clip=seen,bent=True)
    joint_ring(f,'MeseArchMortarOld',ring,face-RECESS,bed,under=.2,clip=cell(-.82,.3,.82,.9),bent=True)
    for sd in (-1,1):
        for k in range(3):
            z0=.135+.085*k;P=[(sd*(.732+rng.uniform(0.,.004)),z0),(sd*.795,z0),(sd*.795,z0+BRICK_T),(sd*(.732+rng.uniform(0.,.004)),z0+BRICK_T)]
            unit_block(f,'MeseArchBrickOld',P,face+rng.uniform(-.003,.002),.05,colour('brick',rng.uniform(.84,1.1)),rng,joint=lambda q:True,bent=True)
        a,b=sorted((sd*.739,sd*.795))
        _panel(f,'MeseArchMortarOld',(a,b),(.118,.375),face-RECESS,bed)
        _reveal(f,'MeseArchMortarOld',sd*.739,(.19,face-RECESS),(.118,.375),bed,-sd)


# ------------------------------------------------------------ 2: street arches
PIERS=(-1.409,1.653)   # centres of the inner piers (bake_shell)
def street_arch(a,u,r,rise,i):
    """One arch of the shop front (bay centre u, half width r), as thin bricks
    between two stone springers, on both faces of the wall. Rings that meet
    over a pier are cut on its centre line."""
    from mese_shell import front_soot
    f=own(a,'MeseStreetArch%d'%i);rng=f.rng
    ring=Ring(u,2.28,r,rise,.30)          # covers the old mortar ring behind it
    count=min(range(12,70),key=lambda n:abs(pattern(ring,2,n,.13)[1]-STREET_JOINT))
    units,joint=pattern(ring,2,count,.13)
    clip=cell(PIERS[i-2] if i>1 else -9.,2.,PIERS[i-1] if i<3 else 9.,4.)
    for face,side in ((.148,1.),(-.559,-1.)):
        soot=(lambda x,y,z:0.) if side>0 else (lambda x,y,z:.8*front_soot(x,z))
        def colour(kind,tone,soot=soot):
            c=.8*tone
            return lambda x,y,z:sooty(min(1.,c),soot(x,y,z))
        lay_ring(f,ring,units,face,.05,dict(brick='MeseStreetBrick',stone='MesePierStone'),colour,rng,side,clip,shift=.001)
        joint_ring(f,'MeseStreetMortar',ring,face-side*STREET_RECESS,lambda x,y,z,soot=soot:sooty(.78,soot(x,y,z)),side,
                   under=face-side*.05,over=.1175 if side>0 else -.5095,clip=clip,step=.085)     # back to the old mortar ring
    if i<3:                              # the two stones that meet over an inner pier left an open slot
        from mese_oven_gear import springer_joint
        springer_joint(a,PIERS[i-1],lambda side,x,y,z:sooty(.66,0. if side>0 else .8*front_soot(x,z)))


# ------------------------------------------------------------ 3: the inner mouth
def mouth(m):
    """A surround for the bread mouth on the smoke chamber's face: two squat
    stone posts with sloping heads and a ring of thin bricks between them. It
    stands 6 cm in front of the wall; the clear opening (MOUTH) is unchanged."""
    f=own(m,'MeseMouth');rng=f.rng
    mw,ms,mc=MOUTH;wall=WALL[0]
    R=(mw*mw+(mc-ms)**2)/(2.*(mc-ms));zc=mc-R;a=acos(mw/R)
    ring=Ring(0.,zc,R,R,.15,a,pi-a)
    face=wall+.06
    def soot(x,y,z):
        # Burnt clean along the rim, where the flame licks out; black above.
        d=(hypot(x,z-zc)-R) if z>ms else abs(x)-mw
        rim=exp(-(max(0.,d)/.035)**2)
        low=_s((.16-z)/.14)
        return min(.92,.9-.42*rim*(1.-.45*_s((z-.33)/.09))-.2*low)
    units,j=pattern(ring,0,14,0.)
    lay_ring(f,ring,units,face,.07,dict(brick='MeseArchBrick'),lambda kind,tone:(lambda x,y,z,c=.62*tone:sooty(c,soot(x,y,z))),rng,bent=True)
    joint_ring(f,'MeseArchMortar',ring,face-RECESS,lambda x,y,z:sooty(.5,min(.93,soot(x,y,z)+.05)),under=wall-.002,over=wall-.002,bent=True)
    for sd in (-1,1):
        # Each post is a stub of reused stone, dressed only with the point; the
        # inner arris lines up with the clear opening, the outer one wanders.
        h=ms+.158*sin(a);w=.158*cos(a)
        P=[(mw+.001,0.),(mw+.222+rng.uniform(-.012,.012),0.),(mw+.214+rng.uniform(-.016,.012),.33*h),(mw+.196+rng.uniform(-.018,.018),.68*h),
           (mw+.186+rng.uniform(-.016,.012),h-.035),(mw+.158+rng.uniform(-.008,.008),h+rng.uniform(.0,.012)),(mw+w,h),(mw+.001,ms)]
        c=.6*rng.uniform(.95,1.05);tone=[rng.uniform(0.,tau) for _ in range(2)]
        patch=lambda x,z,tone=tone:1.+.13*sin(41.*x+tone[0]+2.*sin(29.*z))*sin(33.*z+tone[1])
        rough_stone(f,'MeseOvenStone',[(sd*x,z) for x,z in P],face+.012,lambda x,y,z,c=c,patch=patch:sooty(c*patch(x,z),soot(x,y,z)),rng,.08,amp=.011,lit=lambda q,sd=sd:-sd*q[0]>.9)


# ------------------------------------------------------------ 1: the smoke breast
# The breast rises out of the oven's own face through its capping slabs, upright
# for 40 cm, then draws in to the flue (the contributor's choice of two forms). Heights
# are above the hearth, half widths to the left and right of the oven's axis.
FOOT,FACE=1.294,.094
WIDTHS=((1.29,1.02,1.0),(1.72,1.,.985),(1.86,.93,.9),(2.05,.79,.755),(2.24,.625,.59),(2.39,.53,.445),(2.8,.5,.435))
def _width(z):
    return tuple(float(np.interp(z,[p[0] for p in WIDTHS],[p[k] for p in WIDTHS])) for k in (1,2))
# How the smoke lies on the breast: mese_soot.smoke, one field for the whole front.
def _around(xl,xr,yf,yb,rad,nf,ns):
    """Plan outline of the breast: (x, y, outward normal), from the back left
    corner round the front to the back right corner; the back closes it."""
    P=[]
    for k in range(ns):P.append((-xl,yb+(yf-rad-yb)*k/ns,-1.,0.))
    for k in range(4):
        t=pi-pi/2*k/3;P.append((-xl+rad+rad*cos(t),yf-rad+rad*sin(t),cos(t),sin(t)))
    for k in range(1,nf):P.append((-xl+rad+(xl+xr-2*rad)*k/nf,yf,0.,1.))
    for k in range(4):
        t=pi/2-pi/2*k/3;P.append((xr-rad+rad*cos(t),yf-rad+rad*sin(t),cos(t),sin(t)))
    for k in range(1,ns+1):P.append((xr,yf-rad+(yb-yf+rad)*k/ns,1.,0.))
    return P
def _shape(z,o,nf,ns,dl=0.,dr=0.,df=0.):
    """Outline of the breast at height z, o outside the brick. At its foot it
    is true to the oven's face and the slabs beside it; higher up its corners
    are rounded and its faces are out of true by about a centimetre, as in
    work that was built by eye and has moved with the heat."""
    xl,xr=_width(z);free=_s((z-FOOT-.14)/.3)
    yb=-.45+.17*_s((z-1.7)/.8)
    P=_around(xl+dl+o,xr+dr+o,FACE+df+o,yb-o,.022+.056*free+o,nf,ns);out=[]
    for x,y,nx,ny in P:
        b=free*(.009*sin(2.1*x+3.1*z+.8)+.006*sin(5.3*x-4.1*z+2.)+.007*sin(4.7*y+2.9*z))
        out.append((x+nx*b,y+ny*b,nx,ny))
    return out
def breast(m):
    """The masonry over the smoke chamber, carried up from the oven's own face
    to the boards. Its courses lie on the bed lines of the wall below, each a
    little shorter than the one under it where the sides draw in, the mortar
    sloped between them. Round the neck a coat of clay and lime still holds;
    lower down it has fallen away from the brick. The capping slabs of the oven
    stop against it on both sides. It is closed: the flue inside is hidden."""
    f=own(m,'MeseBreast');rng=f.rng
    z0w=m.pt(0.,0.,0.)[2]          # beds lie at whole courses above the world's zero
    first=int(ceil((FOOT+z0w)/COURSE-.5))
    rows=[(FOOT,0.,0.,0.)]
    k=first
    while (k+.5)*COURSE-z0w<2.8:
        zc=(k+.5)*COURSE-z0w
        dl,dr,df=rng.uniform(-.006,.005),rng.uniform(-.006,.005),rng.uniform(-.003,.002)
        if zc<1.5:dl=dr=df=0.
        for dz in (-.5*BRICK_T,.5*BRICK_T):
            if zc+dz>FOOT+.0005:rows.append((zc+dz,dl+.5*(_width(zc)[0]-_width(zc+dz)[0]),dr+.5*(_width(zc)[1]-_width(zc+dz)[1]),df))
        k+=1
    nf,ns=28,6
    R=[(z,_shape(z,0.,nf,ns,dl,dr,df)) for z,dl,dr,df in rows]
    # The smoke lies in the front's own map (mese_soot). Seen from the front it
    # continues the map of the face below; round the corners it is unrolled.
    tone=mese_soot.fired(mese_soot.WALL,0.);wx=lambda x:m.pt(x,FACE,0.)[0]/mese_soot.TILE
    def unrolled(P):
        n=len(P);X=[p[0] for p in P];a,b=ns+4,n-ns-4
        for i in range(a-1,-1,-1):X[i]=X[i+1]-hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1])
        for i in range(b,n):X[i]=X[i-1]+hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1])
        return [wx(x) for x in X]
    R=[(z,A,unrolled(A),-(z0w+z)/mese_soot.TILE) for z,A in R]
    for (za,A,ua,va),(zb,B,ub,vb) in zip(R,R[1:]):
        for i in range(len(A)-1):
            p,q,r_,s_=A[i],A[i+1],B[i+1],B[i]
            pts=[(p[0],p[1],za),(q[0],q[1],za),(r_[0],r_[1],zb),(s_[0],s_[1],zb)]
            quad(f,'MeseOvenFront',pts,tone,(p[2]+q[2],p[3]+q[3],.2),[(ua[i],va),(ua[i+1],va),(ub[i+1],vb),(ub[i],vb)])
        p,q,r_,s_=A[-1],A[0],B[0],B[-1]
        quad(f,'MeseOvenFront',[(p[0],p[1],za),(q[0],q[1],za),(r_[0],r_[1],zb),(s_[0],s_[1],zb)],tone,(0.,-1.,0.))
    _render(f,rng,nf,ns)
    _capping(f,rng)
def _render(f,rng,nf,ns):
    """What is left of the coat of clay and lime that once covered the breast:
    a collar round the neck with a broken lower edge and a few islands below
    it, 1 to 2 cm proud of the bricks, crazed by the heat and smoked."""
    from mese_shell import _pieces
    ref=_shape(2.1,.012,nf,ns);S=[0.]
    for p,q in zip(ref,ref[1:]):S.append(S[-1]+hypot(q[0]-p[0],q[1]-p[1]))
    L=S[-1];ph=[rng.uniform(0.,tau) for _ in range(3)]
    def at(s,z,lift=0.):
        """The point s metres along the outline at height z, and its normal."""
        slope=max(0.,(_width(z-.03)[0]-_width(z+.03)[0])/.06)
        o=.0085+.0225*slope+.003*sin(9.*s+4.*z+ph[0])+.002*sin(23.*s-13.*z)+lift
        P=_shape(z,o,nf,ns);s=min(L-1e-9,max(0.,s))
        i=max(0,min(len(S)-2,int(np.searchsorted(S,s,side='right'))-1));t=(s-S[i])/(S[i+1]-S[i])
        p,q=P[i],P[i+1];return tuple(p[k]+(q[k]-p[k])*t for k in (0,1))+(z,),tuple(p[k]+(q[k]-p[k])*t for k in (2,3))
    # The coat holds longest where the wall stays coolest: down both corners,
    # farther on the left. Over the arch, where the smoke rolls up, it has
    # come away as far as the neck. (Heights in a table, front corners at
    # about .22 and .78 of the way round.)
    T=((0.,1.64),(.12,1.6),(.2,1.5),(.27,1.55),(.33,1.72),(.38,1.7),(.44,1.93),(.5,2.06),(.56,2.09),(.61,1.98),(.66,2.),(.71,1.83),(.77,1.7),(.84,1.74),(.92,1.68),(1.,1.72))
    line=[(L*u,z+rng.uniform(-.03,.03)) for u,z in T]
    for k in range(4):
        out=[line[0]]
        for (x0,z0),(x1,z1) in zip(line,line[1:]):
            # Plaster breaks in short straight runs: some edges stay whole.
            d=rng.choice((0.,1.,-1.,.6,-.6))*(.24,.26,.24,.2)[k]*hypot(x1-x0,z1-z0);t=rng.uniform(.3,.7)
            out+=[(x0+(x1-x0)*t,z0+(z1-z0)*t+d),(x1,z1)]
        line=out
    coats=[Polygon(line+[(L,2.8),(0.,2.8)]).buffer(0)]
    # Three pieces that still cling below the edge, close to it.
    for u,z0,a_,b_ in ((.405,1.6,.075,.045),(.655,1.8,.09,.05),(.735,1.6,.05,.04)):
        coats.append(ragged([(u*L+a_*cos(t)*rng.uniform(.55,1.3),z0+b_*sin(t)*rng.uniform(.55,1.3)) for t in (tau*(k+rng.uniform(-.3,.3))/6 for k in range(6))],rng,.3,2))
    whole=unary_union(coats);tile=matfactors('MeseFlueCoat')[0]
    rims=[g.exterior for g in getattr(whole,'geoms',[whole])]
    def col(s,z):
        p,_=at(s,z);d=min(r.distance(Point(s,z)) for r in rims) if z<2.7 else 1.
        k=.86+.14*_s(d/.08)+.1*sin(7.*s+5.*z+ph[1])*sin(6.*z-4.*s)
        # Under the boards, where two slivers of it show over the girder, it is
        # as black as the timber beside it.
        # Smoked from below: darkest along the broken edge and over the arch.
        s_=max(mese_soot.coat(p[0],p[2],d),.97*_s((z-2.34)/.2))
        return mese_soot.fired(.62*k,s_)
    for q in _pieces(whole,.062):
        if abs(signedsweep(q))<4e-6:continue
        pts=[at(*k) for k in q];want=(sum(n[0] for _,n in pts),sum(n[1] for _,n in pts),.2);c=[col(*k) for k in q]
        for i in range(1,len(q)-1):quad3(f,'MeseFlueCoat',[pts[k][0] for k in (0,i,i+1)],[c[k] for k in (0,i,i+1)],want,[(q[k][0]/tile,-q[k][1]/tile) for k in (0,i,i+1)])
    # Its broken edge, back to the brick.
    for r in rims:
        ring=[(float(x),float(z)) for x,z in list(r.coords)[:-1]];ccw=1. if signedsweep(ring)>0 else -1.
        for (s0,z0),(s1,z1) in zip(ring,ring[1:]+ring[:1]):
            if min(z0,z1)>2.7 or max(s0,s1)<1e-3 or min(s0,s1)>L-1e-3:continue
            A,na=at(s0,z0);B,nb=at(s1,z1);t=.034
            C=(B[0]-nb[0]*t,B[1]-nb[1]*t,B[2]);D=(A[0]-na[0]*t,A[1]-na[1]*t,A[2])
            os_,oz=ccw*(z1-z0),-ccw*(s1-s0)       # outward in the skin, then in space
            uv=[(s0/tile,0.),(s1/tile,0.),(s1/tile,t/tile),(s0/tile,t/tile)]
            for i,j,k in ((0,1,2),(0,2,3)):
                e=(A,B,C,D);quad3(f,'MeseFlueCoat',[e[i],e[j],e[k]],[mese_soot.fired(.055,.5)]*3,(na[1]*os_,-na[0]*os_,oz),[uv[i],uv[j],uv[k]])
def slab(f,mat,x0,x1,y0,y1,z0,z1,b,colour,rng,step=.09):
    """A stone slab lying along x, its front at y1: front, top, underside and
    both ends, with worn arrises about b wide that vary along it, cut across
    every `step` so that vertex colour can carry soot. No back. The underside
    and the ends carry a normal that looks into the room: the oven's lamps
    cast no shadows and would light them from below, through the masonry."""
    n=max(2,int(ceil((x1-x0-2.*b)/step)));S=[];mx,my=matfactors(mat)
    def ring(x,o):
        p,q=b*rng.uniform(.6,1.7),b*rng.uniform(.6,1.7)
        return [(x,y1-o,z0+o+p),(x,y1-o,z1-o-q),(x,y1-o-q,z1-o),(x,y0,z1-o),(x,y0,z0+o),(x,y1-o-p,z0+o)]
    S.append(ring(x0,b))
    for i in range(n+1):S.append(ring(x0+b+(x1-x0-2.*b)*i/n,0.))
    S.append(ring(x1,b))
    want=((0.,1.,0.),(0.,1.,1.),(0.,0.,1.),None,(0.,0.,-1.),(0.,1.,-1.))
    for i,(P,Q) in enumerate(zip(S,S[1:])):
        e=-1. if i==0 else 1. if i==len(S)-2 else 0.
        for k,w in enumerate(want):
            if w is None:continue
            pts=[P[k],P[(k+1)%6],Q[(k+1)%6],Q[k]];tone=[colour(*p) for p in pts]
            if k<4 and not e:quad(f,mat,pts,tone,(e*.7,w[1],w[2]));continue
            quad(f,mat,pts,tone,(e*.7,w[1],w[2]),[(p[0]/mx,(p[1] if w[2] else -p[2])/my) for p in pts],[unit((.3*e,1.,0.))]*4)
    for P,e in ((S[0],-1.),(S[-1],1.)):
        # The end, cut near the front so that its soot can fade inwards.
        for pts in ([P[0],P[1],P[2],(P[2][0],P[2][1],P[5][2]),P[5]],[P[2],P[3],P[4],(P[2][0],P[2][1],P[5][2])]):
            for k in range(1,len(pts)-1):quad3(f,mat,[pts[0],pts[k],pts[k+1]],[colour(*q) for q in (pts[0],pts[k],pts[k+1])],(e,0.,0.),[(q[1]/mx,-q[2]/my) for q in (pts[0],pts[k],pts[k+1])],[unit((.3*e,1.,0.))]*3)
def _capping(f,rng):
    """The oven's two capping slabs, as before in section, stone and tint, in two
    halves that stop against the breast. The smoke that rolls up the face
    blackens them beside the breast, their undersides and the ends that look
    at it most."""
    xl,xr=_width(1.4)
    for mat,x1,y0,y1,z0,z1,b,c in (('MeseSootStone',1.7905,-1.866,.2005,1.288,1.43,.013,.3),('MeseSootStone',1.719,-1.816,.154,1.417,1.481,.007,.34)):
        def colour(x,y,z,c=c,z0=z0):
            s=mese_soot.slab(x,z)*(1.-.1*_s((abs(x)-1.45)/.3))
            under=.85*_s((z0+.03-z)/.02)*(.5+.5*_s((1.8-abs(x))/.6))
            end=.7*_s(((xr if x>0 else xl)+.004-abs(x))/.004)
            return mese_soot.fired(c*(1.-.2*mese_soot.HEAVY),min(.93,1.-(1.-s)*(1.-under)*(1.-end)))
        slab(f,mat,-x1,-xl+.004,y0,y1,z0,z1,b,colour,rng);slab(f,mat,xr-.004,x1,y0,y1,z0,z1,b,colour,rng)
    # The top of the oven behind the breast, never seen from the floor.
    f.box('Limestone',.5*(xr-xl),-1.13,1.348,xl+xr-.02,1.37,.13,.0,c=.6)


# ------------------------------------------------------------ 4: the oven door
def door(a):
    """The oven door: three plates of hammered iron, overlapped and riveted, with
    two grips, leaning on the oven's left side where the plank door stood and
    to the same outline (it closes the bread mouth from the smoke chamber)."""
    f=own(a,'MeseOvenDoor');rng=f.rng
    L=Lean((-1.115,-6.96,0.),90.,-14.)
    hw,spring,crown=.53,.27,.46;t=.005
    R=(hw*hw+(crown-spring)**2)/(2.*(crown-spring));zc=crown-R
    top=lambda u:zc+sqrt(max(0.,R*R-u*u))
    whole=Polygon([(-hw,0.),(hw,0.)]+[(R*cos(q),zc+R*sin(q)) for q in np.linspace(acos(hw/R),pi-acos(hw/R),41)]).buffer(0)
    ph=[rng.uniform(0,tau) for _ in range(4)]
    def warp(u,w):
        # Beaten by hand and warped by the heat.
        return .007*sin(3.3*u+ph[0])*sin(4.1*w+ph[1])+.0035*sin(9.*u+ph[2])*sin(8.*w+ph[3])
    def tone(u,w):
        edge=min(w+.02,hw-abs(u),top(u)-w)
        soot=.42*_s((.06-edge)/.06)+.08+.07*sin(11.*u+5.*w)
        heat=exp(-((u/.27)**2+((w-.2)/.13)**2))
        c=mixc((.95,.92,.89),(1.,.8,.64),.7*heat)
        return rgba(*(k*(1.-.9*min(1.,soot)) for k in c))
    lap=.036;plates=((-hw,-.168+.5*lap,0.),(.168-.5*lap,hw,0.),(-.168-.5*lap,.168+.5*lap,t+.001))
    # The plate is much thinner than the planks were: push it against the brick
    # of the oven's side, so that its highest points really lean on it.
    reach=max(L.pt(u,v0-.5*t+warp(u,w),w)[0] for u0,u1,v0 in plates for u in np.linspace(u0,u1,25) for w in np.linspace(.6*top(u),top(u),9))
    L.o=(L.o[0]+OVEN[0]-1.688+.0008-reach,*L.o[1:])
    for k,(u0,u1,v0) in enumerate(plates):
        g=whole.intersection(cell(u0+rng.uniform(-.002,.002) if u0>-hw else u0,-1.,u1,2.))
        ou=rng.random()
        for side,dv in ((1.,v0+.5*t),(-1.,v0-.5*t)):
            want=tuple(side*q for q in L.ey)
            for tri in _tris(g,.05):
                pts=[L.pt(u,dv+warp(u,w),w) for u,w in tri]
                quad3(f,'MeseOvenIron',pts,[tone(*q) if side>0 else rgba(.25,.23,.21) for q in tri],want,[(u/.6+ou,w/.6) for u,w in tri])
        ring=[(float(p),float(q)) for p,q in list(g.exterior.coords)[:-1]];ring=_split(ring,.05)
        cu,cw=g.centroid.x,g.centroid.y
        for p,q in zip(ring,ring[1:]+ring[:1]):
            pts=[L.pt(p[0],v0+.5*t+warp(*p),p[1]),L.pt(q[0],v0+.5*t+warp(*q),q[1]),L.pt(q[0],v0-.5*t+warp(*q),q[1]),L.pt(p[0],v0-.5*t+warp(*p),p[1])]
            du,dw=q[1]-p[1],-(q[0]-p[0])
            if du*((p[0]+q[0])*.5-cu)+dw*((p[1]+q[1])*.5-cw)<0:du,dw=-du,-dw
            quad(f,'MeseOvenIron',pts,rgba(.5,.44,.4),tuple(du*L.ex[i]+dw*L.ez[i] for i in range(3)),[(p[0]/.6,p[1]/.6),(q[0]/.6,q[1]/.6),(q[0]/.6,q[1]/.6+.01),(p[0]/.6,p[1]/.6+.01)])
    # Rivets down both laps, two to a grip.
    def rivet(u,w,v,r=.0105):
        c=L.pt(u,v+warp(u,w),w);tip=L.pt(u,v+warp(u,w)+.0065,w)
        f.rod('MeseOvenIron',c,tip,r,c=rgba(1.,.96,.92),n=8,end=.55)
    for sd in (-1,1):
        for k in range(6):
            w=.035+.078*k
            if w<top(sd*.168)-.02:rivet(sd*.168+rng.uniform(-.003,.003),w+rng.uniform(-.004,.004),1.5*t+.001)
        # A bowed grip of bar iron, its ends beaten flat and riveted.
        u=sd*.3;w0=.215;v=.5*t
        bar(f,'MeseOvenIron',[L.pt(u-.075*cos(q),v+warp(u,w0)+.002+.056*sin(q)**.8,w0+.006*sin(2.*q)) for q in (pi*k/12 for k in range(13))],.0088,rgba(.98,.93,.88))
        for e in (-1,1):
            f.rod('MeseOvenIron',L.pt(u+e*.09,v+warp(u,w0),w0),L.pt(u+e*.09,v+warp(u,w0)+.005,w0),.021,c=rgba(.8,.74,.68),n=10)
            rivet(u+e*.094,w0,v+.005,.008)
def bar(f,mat,P,r,c,n=8):
    """A round bar bent along the points P, one skin with smooth normals."""
    mx,my=matfactors(mat);N=len(P)
    T=[unit(minus(P[min(N-1,i+1)],P[max(0,i-1)])) for i in range(N)]
    ref=(0.,0.,1.) if abs(T[0][2])<.9 else (1.,0.,0.);side=unit(cross(T[0],ref));rings=[]
    for i in range(N):
        side=unit(minus(side,times(T[i],dot(side,T[i]))));up=cross(T[i],side)
        rings.append([(tuple(P[i][k]+r*(cos(a)*side[k]+sin(a)*up[k]) for k in range(3)),tuple(cos(a)*side[k]+sin(a)*up[k] for k in range(3))) for a in (tau*j/n for j in range(n))])
    d=0.
    for i in range(N-1):
        l=dist(P[i],P[i+1])
        for j in range(n):
            k=(j+1)%n;q=[rings[i][j],rings[i][k],rings[i+1][k],rings[i+1][j]]
            quad(f,mat,[v for v,_ in q],c,tuple(q[0][1][e]+q[1][1][e] for e in range(3)),[(tau*r*(j+a)/n/mx,(d+b)/my) for a,b in ((0,0.),(1,0.),(1,l),(0,l))],[m for _,m in q])
        d+=l
def _tris(poly,step):
    """Triangles of a planar polygon cut on a square grid."""
    from mese_shell import _pieces
    for g in getattr(poly,'geoms',[poly]):
        if g.geom_type!='Polygon':continue
        for q in _pieces(g,step):
            for i in range(1,len(q)-1):yield [q[0],q[i],q[i+1]]


# ------------------------------------------------------------ 5: covered brick under the windows
def chips(c,w,z0,z1,key):
    """Places below a window where the wash or plaster has come off the brick: along the
    lower edge, at the ends of the sill where water runs, and one flake. Only
    the tall panel under the front window has any: the others show 5 to 15 cm."""
    rng=random.Random(seedfor('MeseChips'+key));out=[]
    H=z1-z0
    if H<.25:return out
    def blob(x,z,r,squash=.7):
        return ragged([(x+r*q*cos(t),z+r*q*squash*sin(t)) for t,q in ((tau*i/8,rng.uniform(.75,1.2)) for i in range(8))],rng,.2,3)
    a=c-w*.5+rng.uniform(.16,.3)
    out.append(unary_union([blob(a,z1-.02,.1),blob(a+.09,z1-.07,.07),blob(a-.02,z1-.12,.05)]))
    b=c+w*.5-rng.uniform(.18,.34)
    out.append(unary_union([blob(b,z0+.05,.12,.6),blob(b-.14,z0+.03,.08,.6),blob(b+.06,z0+.13,.06)]))
    out.append(blob(c+rng.uniform(-.2,.1),z0+.55*H,.035))
    return [g.intersection(cell(c-w*.5+.015,z0-.02,c+w*.5-.015,z1+.03)) for g in out]
def chip_edges(f,polys,place,inward,mat='MeseLimewash',c=None):
    """The thickness of the wash round each chip: a strip from the skin back to
    the brick. place(u, v) as for the skin; inward points into the wall."""
    for g in polys:
        for p in getattr(g,'geoms',[g]):
            if p.is_empty or p.geom_type!='Polygon':continue
            ring=[(float(a),float(b)) for a,b in list(p.exterior.coords)[:-1]];cu,cv=p.centroid.x,p.centroid.y
            for a,b in zip(ring,ring[1:]+ring[:1]):
                A,B=place(*a),place(*b);C,D=plus(B,inward),plus(A,inward)
                mid=place((a[0]+b[0])*.5,(a[1]+b[1])*.5);want=minus(place(cu,cv),mid)
                quad(f,mat,[A,B,C,D],c or rgba(.5,.45,.38),want)


def under_sill(c,u,v,windows,sills):
    """The wall's vertex colour c, darkened below a window by the water that
    runs off the ends of its sill and by the dirt at the foot of the wash."""
    for (x,w,head),sill in zip(windows,sills):
        if abs(u-x)>w*.5+.12 or v>sill-.1:continue
        run=max(exp(-((u-x-e*(w*.5-.05))/.07)**2)*(.75+.25*sin(41.*u+3.*v)) for e in (-1,1))*_s((sill-.1-v)/.05)
        film=.16+.1*sin(5.1*u+3.*v)*sin(7.*v-2.*u)
        k=1.-min(.6,.34*run+film)
        c=tuple(int(q*k**2.2+.5) for q in c[:3])+(c[3],)
    return c


# ------------------------------------------------------------ 6: split firewood
def _billet(kind,r,seed=0):
    """Cross-section of a piece of firewood, counter-clockwise round its centre
    of area: [(u, v, bark)], bark telling whether the edge that starts there is
    bark or a split face; and the place of the pith seen from that centre.
    Kinds: round, half, third, quarter."""
    rng=random.Random(seedfor('MeseBillet%s%d'%(kind,seed)))
    span=dict(round=360.,half=180.,third=118.,quarter=88.)[kind]
    n=dict(round=11,half=7,third=5,quarter=4)[kind]
    P=[]
    for i in range(n if kind=='round' else n+1):
        t=radians(span*i/n);q=r*(1.+rng.uniform(-.045,.045))
        P.append((q*cos(t),q*sin(t),kind=='round' or i<n))
    if kind=='half':
        P[-1]=(*P[-1][:2],False);P.append((-.1*r,rng.uniform(-.05,.06)*r,False))
    elif kind!='round':
        a=radians(span*.5);P[-1]=(*P[-1][:2],False)
        P.append((.06*r*cos(a)+rng.uniform(-.04,.04)*r,.06*r*sin(a)+rng.uniform(-.04,.04)*r,False))
    g=Polygon([p[:2] for p in P]);cu,cv=g.centroid.x,g.centroid.y
    return [(u-cu,v-cv,b) for u,v,b in P],(-cu,-cv)
def section(kind,r,seed=0):return _billet(kind,r,seed)[0]
def cleft(f,kind,r,length,seed,rng,c=1.,deep=0.):
    """One piece of firewood in frame f, lying along local y, its section in the
    x-z plane: bark on the round of the stem, grain on the split faces. The
    ends were cut with the axe from two sides, stroke by stroke, so each shows
    two or four slanting facets with the rings of the stem drawn out on them.
    deep darkens the piece away from its front end (+y), as in a full store."""
    S,(pu,pv)=_billet(kind,r,seed);n=len(S)
    # The pile was packed with 3 mm between the pieces; half of that is added
    # to each, so they touch. Behind their front third, where the pile was
    # packed, they thin out and wander a little.
    S=[(u*(1.+.0016/hypot(u,v)),v*(1.+.0016/hypot(u,v)),b) for u,v,b in S]
    bend=rng.uniform(-.006,.006);lift=rng.uniform(-.003,.003);taper=rng.uniform(.86,.97)
    levels=6;L2=length*.5
    ends=[]
    for e in (0,1):
        # Across the grain direction (dx, dz): a ridge at b1 and one more
        # stroke on either side; four slopes, steeper on one side.
        d=rng.uniform(0,tau) if kind=='round' else rng.uniform(-.6,.6)+rng.choice((0.,pi))
        b1=rng.uniform(-.35,.35)*r;b0,b2=b1-rng.uniform(.25,.5)*r,b1+rng.uniform(.3,.6)*r
        hi=rng.uniform(.5,.95);lo=rng.uniform(.08,.4)
        ends.append((cos(d),sin(d),(b0,b1,b2),(lo*rng.uniform(1.2,2.2),lo,hi*rng.uniform(.55,.8),hi)))
    def cut(e,u,v):
        """How far the axe has taken the end back at (u, v)."""
        dx,dz,(b0,b1,b2),(sa,sb,sc,sd)=ends[e];q=dx*u+dz*v
        if q>=b1:return sc*(min(q,b2)-b1)+sd*max(0.,q-b2)
        return sb*(b1-max(q,b0))+sa*max(0.,b0-q)
    # The outline with a point wherever a facet's edge meets it.
    marks={(i,0.) for i in range(n)}
    for dx,dz,B,_ in ends:
        for i in range(n):
            a,b=S[i],S[(i+1)%n];qa,qb=(dx*p[0]+dz*p[1] for p in (a,b))
            for t in ((k-qa)/(qb-qa) for k in B if (k-qa)*(k-qb)<0):
                if .02<t<.98:marks.add((i,t))
    pts=[]
    for i,t in sorted(marks):
        a,b=S[i],S[(i+1)%n];pts.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]))
    m=len(pts)
    def point(u,v,q):
        y0=-L2+cut(0,u,v);y1=L2-cut(1,u,v);y=y0+(y1-y0)*q;h=_s((.72-(y+L2)/length)/.72);g=1.+(taper-1.)*h
        return (u*g+bend*h,y,v*g+lift*h)
    girth=[0.]
    for i in range(m):girth.append(girth[-1]+hypot(pts[(i+1)%m][0]-pts[i][0],pts[(i+1)%m][1]-pts[i][1]))
    bu,wu=matfactors('MeseLogBark'),matfactors('MeseCleftWood');ou,ov=rng.random(),rng.random()
    for i in range(m):
        a,b=pts[i],pts[(i+1)%m];bark=a[2];mat='MeseLogBark' if bark else 'MeseCleftWood';mu=bu if bark else wu
        tone=c*(rng.uniform(.8,1.) if bark else .8+.12*sin(5.*i+ou*9.))
        for k in range(levels):
            P=[point(a[0],a[1],k/levels),point(b[0],b[1],k/levels),point(b[0],b[1],(k+1)/levels),point(a[0],a[1],(k+1)/levels)]
            # The lengths lie in the dark between their neighbours. Their normals
            # lean towards the room: the oven's lamps cast no shadows and would
            # set them alight from behind, down through the hearth.
            side_=[shade(.5*tone*(1.-deep*_s((L2-.03-p[1])/.2))) for p in P]
            nx,nz=b[1]-a[1],-(b[0]-a[0]);l=max(1e-9,hypot(nx,nz))
            quad(f,mat,P,side_,(nx,0.,nz),[((girth[i+e]+ou)/mu[0],(p[1]+ov)/mu[1]) for e,p in zip((0,1,1,0),P)],[unit((nx/l,1.,nz/l))]*4)
    # The ends. The ring picture is centred on the pith of the stem the piece
    # was split from (one of the four stems of the end-grain atlas).
    whole=Polygon([p[:2] for p in pts]);q4=seed%4
    for e in (0,1):
        dx,dz,(b0,b1,b2),_=ends[e]
        for lo_,hi_,t in ((-9.,b0,.6),(b0,b1,.78),(b1,b2,.94),(b2,9.,.8)):
            strip=Polygon([(dx*q-dz*w,dz*q+dx*w) for q,w in ((max(lo_,-1.),-1.),(min(hi_,1.),-1.),(min(hi_,1.),1.),(max(lo_,-1.),1.))])
            g=whole.intersection(strip);t*=c*rng.uniform(.93,1.05)
            for h in getattr(g,'geoms',[g]):
                if h.geom_type!='Polygon' or h.area<4e-6:continue
                ring=[(float(u),float(v)) for u,v in list(h.exterior.coords)[:-1]]
                for tri in triangulate(tuple(ring)):
                    T=[ring[k] for k in tri]
                    if abs(signedsweep(T))<2e-7:continue
                    P=[point(u,v,float(e)) for u,v in T]
                    uv=[(.25+.5*(q4%2)+.205*(u-pu)/r,.25+.5*(q4//2)+.205*(v-pv)/r) for u,v in T]
                    quad3(f,'MeseEndGrain',P,[rgba(t,.96*t,.88*t)]*3,(0.,1. if e else -1.,0.),uv)
from mese_woodpile import PILE
def firewood(f):
    """The store under the hearth: split and round pieces of mixed girth, laid
    in lengthwise and settled on one another (PILE was packed offline: kind,
    radius, x, z and turn of each piece's section at the front)."""
    f=own(f,'MeseFirewood');rng=f.rng
    for i,(kind,r,x,z,turn,seed) in enumerate(PILE):
        length=rng.uniform(.58,.7);front=.1+rng.uniform(-.06,.07)
        # The piece turns about its front end, where its place was packed.
        yaw=rng.uniform(-1.,1.);a=radians(yaw)
        p=f.sub(x+sin(a)*.5*length,front-.5*length*cos(a),z,yaw)
        cleft(Rolled(p,turn),kind,r,length,seed,rng,rng.uniform(.8,1.02),.88)
class Rolled:
    """Frame f turned about its own y axis by `turn` degrees."""
    def __init__(self,f,turn):self.f=f;self.c,self.s=cos(radians(turn)),sin(radians(turn))
    def p(self,q):return (q[0]*self.c-q[2]*self.s,q[1],q[0]*self.s+q[2]*self.c)
    def face(self,mat,pts,c=WHITE,uv=None,normal=None,detail=None):
        self.f.face(mat,[self.p(q) for q in pts],c,uv,None if normal is None else [self.p(q) for q in normal],detail)


# ------------------------------------------------------------ two older faults
def right_leaf(a):
    """The frame of the folded right shop leaf (hinge edge at the origin, the
    leaf along -x). It stood in the middle of the pier's depth, swung in by 83
    degrees, straight through the flour sack behind it. Now it turns on a round
    pivot post at the pier's back corner and lies flat along the side wall, in
    the 12 cm between sack and wall. Doors that turned on pivots: Koukoules, p.
    105 (audit 2, section 3; grade B); post and iron collar are a choice (D)."""
    p=a.sub(4.879,-.612,.068,90.)
    p.rod('Wood',(.012,0.,-.072),(.012,0.,2.12),.032,.6,n=12)
    # The post's head turns in an iron eye driven into the pier's back.
    f=own(a,'MeseShopLeaf');z=2.174
    bar(f,'Iron',[(4.879+.037*cos(t),-.6+.037*sin(t),z) for t in (tau*k/16 for k in range(17))],.0055,rgba(.5,.5,.5),6)
    bar(f,'Iron',[(4.879,-.565,z),(4.879,-.53,z)],.0075,rgba(.5,.5,.5),6)
    return p
def peel_hook(a,x):
    """The iron hook of the first spare peel: driven into the timber lintel of
    the back window, down and forward through the hole in the blade. (It used
    to end in the open window.) The second one is fast in the wall."""
    bar(own(a,'MesePeelHook'),'Iron',[(x,-8.236,2.716),(x,-8.03,2.556),(x,-7.925,2.462),(x,-7.895,2.434),(x,-7.865,2.42),(x,-7.80,2.418),(x,-7.782,2.424),(x,-7.772,2.442),(x,-7.768,2.462)],.0125,rgba(.5,.5,.5))


# ------------------------------------------------------------ review views
def views():
    """MeseMasonry: review stops for the corrections. No existing route is
    edited."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        # wait: seconds before the picture, chosen so that the oven hand has moved on
        d=hypot(v-y,u-x);pitch=degrees(atan2(hgt-1.695-z,d));angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseMasonry',[gaze(*s) for s in STOPS])
# The first stop of a route can render before its textures have loaded, so the
# least critical one comes first.
# Both street stops wait long, or the wall between the arches has no texture yet;
# Night waits until the oven hand stands at the trays, clear of the arch.
STOPS=(('Street',.1,2.3,.9,.1,2.8,66,False,-.059,9.),
       ('Springer',-.35,1.55,-1.41,.14,2.5,40,False,-.059,5.),
       ('Breast',2.2,-3.55,.75,-6.3,2.45,62),
       ('Mouth',1.05,-4.45,.7,-6.7,1.12,40),
       ('Wood',1.55,-4.55,.62,-6.25,.34,50,False,0.,6.),
       ('Door',-1.95,-4.95,-1.12,-6.9,.3,48),
       ('Night',1.05,-4.,.7,-6.4,2.,74,True,0.,6.))
