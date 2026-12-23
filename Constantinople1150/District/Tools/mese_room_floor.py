"""The floor of the Bakery on the Mese, used for a generation (final round).

mese_shell.floor lays the same stone flags and the same square clay pavers as
before, with the same random draws, at the same heights. What is new is how
they look: the whole floor is one painted plan, so that nothing repeats and
everything can stand in its place.

- The joints are pale lime mortar with crushed brick in it, as in brick walls
  (audit 1, S7; no source for a floor: D). They are of uneven width, here flush
  and smeared over the edge, there worn out and full of dirt. They were 12 mm
  deep dark grooves between bevelled edges, all alike, which read as modern
  quarry tile.
- The edges are painted, not modelled: uneven outlines, chips, broken corners
  filled with mortar, cracks, bricks laid in two halves. The rows wander by
  about a centimetre.
- Feet have rubbed ways through the room (WAYS): from the arch to the counter
  and to the oven, behind the counter, along the oven, round to the kneading
  table. There the stone is cleaner, paler and smoother. Where nobody walks
  (NOOKS: under the tables, along the walls, at the oven's foot) dirt stays.
- Before the oven lie ash, swept into streaks, and the scorch marks of fallen
  embers; grease before the counter; the meal of package 3a lies as it lay
  (mese_bread.MealFloor.cover, the same strokes and footprints).

Form. The tops of all units keep their height and tilt (z -0.007 to 0.0007, as
before) and are flat to the edge. The mortar runs flush from edge to edge; how
deep it lies is in the relief picture. That matters: wearing.fit_floor bakes
the shade of the surroundings into every vertex, and mortar in real grooves
came out at .28 of its colour, which is why the old joints were nearly black.
The collision floor is another piece and is not touched. Colours are linear light.

Random numbers. mese_shell.floor makes every draw it made before. Everything
drawn here comes from generators of its own (SEED).
"""
from mason import *
from mese_bakery import rgba,quad
import cv2

X0,X1=-5.06,5.06
Y0,Y1=-8.2725,0.           # the plan: 10.12 m along the street, 8.27 m deep
SIZE=4096                  # 2.5 mm along x and 2.0 mm along y to a point
MAP='Panel_MeseRoomFloorC' # Panel_: clamped and always resident (surface_policy); a changed painting needs a new letter
SEED='MeseRoomFloor'
FINISH='MeseRoomFloor'
UNDER=.00025               # the mortar's edge lies this much under the stone's
TEX=TEXTURES
def _save(path,image):
    from finishes import writeimage
    writeimage(path,image)


# ------------------------------------------------------------ where feet go
# Middle line, half width and strength of each way.
WAYS=((((.12,.45),(-.45,-.75),(-1.25,-1.65),(-2.05,-2.35),(-2.60,-2.86)),.42,1.),        # the arch to the counter
      (((-3.25,-2.93),(-2.64,-2.92),(-1.75,-2.90)),.30,.85),                              # customers stand along it
      (((.12,.45),(.22,-1.5),(.50,-3.1),(.86,-4.2),(.80,-5.2)),.38,.95),                  # straight in, past the block to the oven
      (((-3.5,-4.30),(-2.64,-4.24),(-1.45,-4.35),(-.55,-4.95),(.15,-5.35)),.33,.85),      # behind the counter, to the oven
      (((-.62,-4.75),(-.52,-3.75),(-.75,-2.7),(-1.5,-2.1)),.30,.55),                      # round the counter's end
      (((-.55,-5.38),(.70,-5.38),(1.9,-5.32),(2.85,-5.30)),.34,1.),                       # along the oven to the loading board
      (((1.75,-5.2),(2.10,-4.3),(2.32,-3.1),(2.62,-1.98),(3.55,-1.86),(4.12,-2.45),(3.98,-3.2),(3.84,-3.72)),.30,.85),  # round the kneading table
      (((-1.5,-5.0),(-2.6,-5.9),(-3.55,-6.2)),.32,.5),                                    # to the shelves and the water
      (((2.55,-5.45),(2.95,-6.05),(3.75,-6.35)),.28,.55))                                 # to the sacks and the proving rack
# Where nobody walks: x0, x1, y0, y1, how far the dirt creeps out, strength.
NOOKS=((-4.22,-1.05,-3.87,-3.30,.10,.95),(-4.95,-4.30,-7.80,-4.62,.12,1.),(4.28,4.95,-7.98,-4.45,.12,1.),
       (3.26,4.11,-5.97,-4.85,.10,.9),(-3.88,-1.06,-8.27,-7.46,.14,1.),(-3.80,-2.76,-7.36,-6.90,.10,.8),
       (4.38,5.02,-4.36,-2.06,.12,.95),(-5.02,-3.38,-1.28,-.52,.12,.9),(-5.02,-4.48,-2.62,-1.28,.12,.9),
       (2.26,3.98,-.62,-.08,.10,.75),(3.80,5.02,-1.95,-.60,.12,.85),(2.42,3.95,-8.27,-7.15,.14,.9),
       (-1.70,-1.12,-.60,.05,.07,.6),(1.36,1.94,-.60,.05,.07,.6))
TABLE=((3.186,-3.515),(1.17,.42),78.)     # the kneading table: middle, half sizes, turn
BLOCK=(.228,-4.296,.31)                   # the chopping block
OVEN=(-1.03,2.43,-5.873)                  # its foot: x from, x to, front
def _s(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def _to(X,Y,path):
    """Distance to a line of points."""
    best=np.full(X.shape,9.,'f4')
    for (ax,ay),(bx,by) in zip(path,path[1:]):
        dx,dy=bx-ax,by-ay;t=np.clip(((X-ax)*dx+(Y-ay)*dy)/(dx*dx+dy*dy),0.,1.)
        best=np.minimum(best,np.hypot(X-ax-t*dx,Y-ay-t*dy))
    return best
def _off(X,Y,x0,x1,y0,y1):
    """Distance outside a rectangle, 0 inside."""
    return np.hypot(np.maximum(0.,np.maximum(x0-X,X-x1)),np.maximum(0.,np.maximum(y0-Y,Y-y1)))
def ways(X,Y,edge=0.):
    """0..1: how much feet have rubbed. edge: metres by which the border of a
    way is pushed out or in (noise)."""
    k=np.zeros(X.shape,'f4')
    for path,half,strong in WAYS:
        k=1.-(1.-k)*(1.-strong*_s(1.35-(_to(X,Y,path)+edge)/half*.78))
    return k
def nooks(X,Y,edge=0.):
    """0..1: how much dirt has settled where nobody walks or sweeps well."""
    k=np.zeros(X.shape,'f4')
    for x0,x1,y0,y1,out,strong in NOOKS:
        k=np.maximum(k,strong*_s(1.-(_off(X,Y,x0,x1,y0,y1)+.6*edge)/(2.2*out)))
    (cx,cy),(hx,hy),turn=TABLE;c,s=cos(radians(turn)),sin(radians(turn))
    u,v=(X-cx)*c+(Y-cy)*s,-(X-cx)*s+(Y-cy)*c
    k=np.maximum(k,.85*_s(1.-(_off(u,v,-hx,hx,-hy,hy)+.6*edge)/.24))
    k=np.maximum(k,.8*_s(1.-(np.abs(np.hypot(X-BLOCK[0],Y-BLOCK[1])-BLOCK[2])+.5*edge)/.10))
    k=np.maximum(k,.9*_s(1.-(_off(X,Y,OVEN[0],OVEN[1],-9.,OVEN[2])+.6*edge)/.30))
    wall=np.minimum(5.015-np.abs(X),Y+8.2125)
    return np.maximum(k,_s(1.-(wall+.8*edge)/.46))


# ------------------------------------------------------------ the units
class Unit:
    """One flag or paver: its middle, half sizes and small turn, the height
    of its top and what it is made of."""
    __slots__=('kind','cx','cy','hx','hy','turn','zf','base','crack','key')
class Plan:
    """Collects the units that mese_shell.floor lays, then paints and builds."""
    def __init__(self):
        self.units=[];self.more=random.Random(seedfor(SEED+'units'))
    def wander(self,x,y):
        """The rows were laid by eye along a cord: they drift."""
        dx=.010*sin(1.9*y+.55*x+.4)+.006*sin(5.3*y-1.7*x+2.1)
        dy=.011*sin(1.7*x-.6*y+1.3)+.007*sin(4.3*x+1.9*y+.2)
        k=min(1.,max(0.,(-y-.05)/.7));q=min(1.,max(0.,(4.95-abs(x))/.5))
        return dx*q,dy*k
    def lay(self,kind,x0,x1,y0,y1,zf,base,crack):
        m=self.more;u=Unit()
        u.kind=kind;u.cx,u.cy=.5*(x0+x1),.5*(y0+y1);u.hx,u.hy=.5*(x1-x0),.5*(y1-y0)
        dx,dy=self.wander(u.cx,u.cy)
        front=y1>-.02
        u.turn=0. if front else radians(max(-1.6,min(1.6,m.gauss(0.,.65))) if kind=='paver' else max(-.5,min(.5,m.gauss(0.,.2))))
        u.cx+=dx+(0. if front else m.uniform(-.0028,.0028));u.cy+=0. if front else dy+m.uniform(-.0028,.0028)
        u.zf=zf;u.base=base;u.crack=crack;u.key=m.randrange(1<<30)
        self.units.append(u)
    def bond(self):
        """The square bricks in rows with staggered joints, as a mason lays
        them, instead of the grid of a modern tiler; sizes differ a little,
        here and there a half brick closes a row. Each brick takes height,
        tilt and clay from the old paver at its place."""
        old=[u for u in self.units if u.kind=='paver'];self.units=[u for u in self.units if u.kind!='paver']
        if not old:return
        m=random.Random(seedfor(SEED+'bond'));spots=np.array([(u.cx,u.cy) for u in old])
        px=(X1-X0)/28.;rows=14;top=max(u.cy+u.hy for u in old)+.010
        deep=[m.uniform(.965,1.035) for _ in range(rows)];k=(top-Y0)/sum(deep);y1=top
        for r in range(rows):
            y0=y1-deep[r]*k;x=X0-px*((.5 if r%2 else 1.)+m.gauss(0.,.07))
            while x<X1-.05:
                w=px*(m.uniform(.955,1.045) if m.random()>.05 else m.uniform(.48,.55));a,b=max(X0,x),min(X1,x+w);x+=w
                if b-a<.05 or (a>-1. and b<2.40 and y1<-6.25):continue
                cx,cy=.5*(a+b),.5*(y0+y1);u=old[int(np.argmin(np.hypot(spots[:,0]-cx,spots[:,1]-cy)))]
                g=[m.uniform(.0075,.0125) for _ in range(4)]
                crack=('x' if b-a>y1-y0 else 'y',m.uniform(.3,.7),0.,0.) if m.random()<.06 else None
                self.lay('paver',a+g[0],b-g[1],y0+g[2],y1-g[3],u.zf,u.base,crack)
            y1=y0
    def finish(self,f):
        self.bond()
        if not all((TEX/(MAP+k)).exists() for k in ('_C.png','_N.png','_M.png')):paint(self.units)
        build(f,self.units)
def uv(x,y):return ((x-X0)/(X1-X0),(y-Y0)/(Y1-Y0))
def build(f,units):
    """The tops as they were, flat to the edge, and the mortar between them,
    flush with both edges; the normals straight up, so that the painting alone
    draws edges and relief."""
    from shapely.geometry import Polygon,box as cell
    from shapely.ops import unary_union
    from mese_shell import _pieces
    white=(255,255,255,255);up=(0.,0.,1.);FINE=2.9;TOP=.0007
    def face(P):
        area=.5*sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(P,P[1:]+P[:1]))
        if abs(area)<3e-5*max(hypot(p[0]-q[0],p[1]-q[1]) for p,q in zip(P,P[1:]+P[:1])):return      # finer than the game's coordinates
        if area<0.:P=P[::-1]
        f.face(FINISH,P,c=white,uv=[uv(p[0],p[1]) for p in P],normal=up,detail=[(p[0]*FINE,p[1]*FINE) for p in P])
    tops=[];R=np.array([(u.cx,u.cy,u.hx,u.hy,cos(u.turn),sin(u.turn)) for u in units])
    for u in units:
        c,s=cos(u.turn),sin(u.turn);step=.18 if u.kind=='paver' else .16
        at=lambda a,b:(u.cx+a*c-b*s,u.cy+a*s+b*c)
        nx=max(1,int(ceil(2.*u.hx/step)));ny=max(1,int(ceil(2.*u.hy/step)))
        G=[[at(-u.hx+2.*u.hx*i/nx,-u.hy+2.*u.hy*j/ny) for j in range(ny+1)] for i in range(nx+1)]
        T=lambda p:(p[0],p[1],min(TOP,u.zf(*p)))
        for i in range(nx):
            for j in range(ny):face([T(G[i][j]),T(G[i+1][j]),T(G[i+1][j+1]),T(G[i][j+1])])
        # The mortar reaches a hair's breadth under each edge, so that no crack can open.
        e=.0007;tops.append(Polygon([at(e-u.hx,e-u.hy),at(u.hx-e,e-u.hy),at(u.hx-e,u.hy-e),at(e-u.hx,u.hy-e)]))
    def level(x,y):
        """The height of the nearest stone's edge."""
        a=(x-R[:,0])*R[:,4]+(y-R[:,1])*R[:,5];b=-(x-R[:,0])*R[:,5]+(y-R[:,1])*R[:,4]
        k=int(np.argmin(np.hypot(np.maximum(0.,np.abs(a)-R[:,2]),np.maximum(0.,np.abs(b)-R[:,3]))));u=units[k]
        a_,b_=max(-u.hx,min(u.hx,float(a[k]))),max(-u.hy,min(u.hy,float(b[k])))      # its zf holds only on the stone itself
        return min(TOP,u.zf(u.cx+a_*R[k,4]-b_*R[k,5],u.cy+a_*R[k,5]+b_*R[k,4]))-UNDER
    joints=cell(X0,Y0,X1,-.0135).difference(unary_union(tops))
    joints=joints.difference(cell(-1.0,-9.,2.40,-6.25))                 # hidden under the oven
    for part in getattr(joints,'geoms',[joints]):
        x0,y0,x1,y1=part.bounds;nx=max(1,int(ceil((x1-x0)/.5)));ny=max(1,int(ceil((y1-y0)/.5)))
        for i in range(nx):
            for j in range(ny):
                bit=part.intersection(cell(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*(j+1)/ny))
                for g in getattr(bit,'geoms',[bit]):
                    if g.geom_type!='Polygon' or g.area<1e-8:continue
                    for q in _pieces(g,.17):face([(*p,level(*p)) for p in q])


# ------------------------------------------------------------ the painting
PX,PY=(X1-X0)/SIZE,(Y1-Y0)/SIZE
def _lin(c):
    c=np.asarray(c,'f4')/255.
    return np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92).astype('f4')
def _enc(c):return np.where(c>.0031308,1.055*np.maximum(c,1e-9)**(1/2.4)-.055,12.92*c)
class Noise:
    """Unit-variance noise over a window of the plan, its grain in metres."""
    def __init__(self,key,shape):self.rng=np.random.default_rng(seedfor(SEED+key));self.shape=shape
    def __call__(self,size,across=None):
        H,W=self.shape;sx,sy=size/PX,(across or size)/PY
        kx,ky=max(1,int(sx/2.5)),max(1,int(sy/2.5));h,w=H//ky+8,W//kx+8
        g=self.rng.standard_normal((h,w),dtype='f4')
        g=cv2.GaussianBlur(g,(0,0),sigmaX=sx/kx,sigmaY=sy/ky,borderType=cv2.BORDER_REFLECT)
        g=g/max(1e-6,float(g.std()))
        if kx>1 or ky>1:g=cv2.resize(g,((w)*kx,(h)*ky),interpolation=cv2.INTER_CUBIC)
        return g[:H,:W]
def strokes(x,y,key,where,n):
    """-1..1: what a broom leaves, arcs of an arm's length in fine lines.
    where: (x, y, spread x, spread y, direction of the stroke in degrees)."""
    F=np.zeros((len(y),len(x)),'f4');rnd=random.Random(seedfor(SEED+key))
    for _ in range(n):
        cx,cy,sx,sy,turn=where[rnd.randrange(len(where))];px_,py_=rnd.gauss(cx,sx),rnd.gauss(cy,sy)
        R=rnd.uniform(.55,.95);t=radians(turn+rnd.gauss(0.,16.));side=rnd.choice((-1.,1.))
        ox,oy=px_-side*R*sin(t),py_+side*R*cos(t)                        # the arm's pivot
        half,wide=rnd.uniform(.28,.55),rnd.uniform(.07,.13);m=R*half+wide+.05
        i0,i1=np.searchsorted(x,(px_-m,px_+m));k0,k1=np.searchsorted(y,(py_-m,py_+m))
        if i1-i0<4 or k1-k0<4:continue
        w=np.s_[k0:k1,i0:i1];u,v=np.meshgrid(x[i0:i1]-ox,y[k0:k1]-oy);r=np.hypot(u,v);a=np.arctan2(v,u)-atan2(py_-oy,px_-ox);a=(a+pi)%(2.*pi)-pi
        q=(r-R)/wide;comb=np.interp(q,np.linspace(-1.,1.,15),[rnd.gauss(0.,1.) for _ in range(15)])+.35*np.interp(q,np.linspace(-1.,1.,61),[rnd.gauss(0.,1.) for _ in range(61)])
        F[w]+=(rnd.uniform(.35,.8)*comb*_s(1.6-1.6*np.abs(q))*_s(2.-2.*np.abs(a)/half)).astype('f4')
    return (np.clip(F,-2.,2.)*.6).astype('f2')
# Tones, as light that comes back.
SCORCH=_lin((70,47,33));MORTAR=_lin((203,186,162));MORTAR_DIRT=_lin((84,72,58));BRICKDUST=_lin((160,96,70));LIMEBIT=_lin((214,206,190))
DIRT=_lin((78,68,56));CLAYDIRT=_lin((83,67,54));DUST=_lin((140,126,106));SOOT=_lin((34,30,27));ASHES=_lin((190,182,168));GREASE=_lin((62,48,33))
SKIN=np.array([1.,1.01,1.01],'f4');BODY=np.array([1.06,.99,.92],'f4')
PAVER=np.array([.403,.382,.351],'f4')      # the old finish times its picture: times the clay's tint this is the brick
FLAG=np.array([.362,.309,.236],'f4')
def meal():
    """The meal of package 3a over the whole plan: how much of the floor it
    hides, and its lumps. The same strokes, footprints and grains."""
    from mese_bread import MealFloor,FLOOR_PLATES,FLOOR_SIZE
    from mese_front import sole
    O=np.zeros((SIZE,SIZE),'f4');L=np.zeros((SIZE,SIZE),'f4');M=MealFloor()
    for (a0,a1),(b0,b1),(v0,v1),name in FLOOR_PLATES:
        W,H=FLOOR_SIZE[name];h=int(round(v1*H))-int(round(v0*H))
        gx=a0+(np.arange(W)+.5)/W*(a1-a0);gy=b0+(np.arange(h)+.5)/h*(b1-b0)
        o,l=M.cover(*np.meshgrid(gx,gy),name+str(int(v0*2)),sole)
        i0,i1,j0,j1=(int(round(v)) for v in ((a0-X0)/PX,(a1-X0)/PX,(b0-Y0)/PY,(b1-Y0)/PY))
        size=(i1-i0,j1-j0);o,l=(cv2.resize(v.astype('f4'),size,interpolation=cv2.INTER_AREA) for v in (o,l))
        ci,cj=max(0,-i0),max(0,-j0);di,dj=max(0,i1-SIZE),max(0,j1-SIZE)                     # what sticks out of the plan
        o,l=(v[cj:v.shape[0]-dj,ci:v.shape[1]-di] for v in (o,l));i0+=ci;j0+=cj;i1-=di;j1-=dj
        x=X0+(np.arange(i0,i1)+.5)*PX;y=Y0+(np.arange(j0,j1)+.5)*PY
        w=np.ones(o.shape,'f4')
        if name=='A':w*=1.-_s((1.75-x)/.5)*(y[:,None]>-1.56)      # the two plates overlap behind the arch
        elif b1>-1.:w*=1.-_s((x-1.25)/.5)
        O[j0:j1,i0:i1]+=o*w;L[j0:j1,i0:i1]+=l*w
    return np.clip(O,0.,.86).astype('f2'),L.astype('f2')
def paint(units):
    """The two parts of the floor one after the other, then both together.
    Large fields are kept in half precision and worked on in strips: the whole
    needs less than a gigabyte."""
    split=int(round((-3.166-Y0)/PY));C=np.zeros((SIZE,SIZE,3),'u1');N=np.zeros_like(C);M=np.zeros_like(C)
    O,L=meal()
    for kind,j0,j1 in (('paver',0,split),('flag',split,SIZE)):
        c,n,m=_part(kind,j0,j1,[u for u in units if u.kind==kind],O[j0:j1],L[j0:j1])
        C[j0:j1],N[j0:j1],M[j0:j1]=c,n,m
    _save(TEX/(MAP+'_C.png'),C);_save(TEX/(MAP+'_N.png'),N);_save(TEX/(MAP+'_M.png'),M)
def _outline(u,x,y,nz,pick,rubbed,pad):
    """Signed distance into the unit (metres, below 0 in the joint) with an
    uneven edge, chips and broken corners; and a second one from its cracks."""
    c,s=cos(u.turn),sin(u.turn);a=(x-u.cx)*c+(y-u.cy)*s;b=-(x-u.cx)*s+(y-u.cy)*c
    big,small,fine=nz
    flag=u.kind=='flag'
    a_,b_=a+.0017*big+.0008*small,b+.0017*np.roll(big,37,1)-.0008*np.roll(small,23,0)
    r=pick.uniform(.004,.013) if not flag else pick.uniform(.006,.018)
    inset=.0012
    qx,qy=np.abs(a_)-(u.hx-r-inset),np.abs(b_)-(u.hy-r-inset)
    d=r-np.hypot(np.maximum(qx,0.),np.maximum(qy,0.))-np.minimum(np.maximum(qx,qy),0.)
    # Chips: bites out of the edge, more where feet and tools go.
    per=4.*(u.hx+u.hy);count=int(per*(3.2 if not flag else 2.2)*(.65+.8*rubbed)+pick.random())
    for _ in range(count):
        side=pick.randrange(4);t=pick.uniform(-1.,1.);deep=min(.022,.0028+pick.expovariate(1./.0042));long_=pick.uniform(.006,.021)+1.3*deep
        ca,cb=((t*u.hx,-u.hy),(t*u.hx,u.hy),(-u.hx,t*u.hy),(u.hx,t*u.hy))[side]
        along,into=(a-ca,b-cb) if side<2 else (b-cb,a-ca)
        q=1.-np.hypot(along/long_+.25*small,into/deep)*(1.+.16*fine)
        d=np.minimum(d,np.where(q>0.,-deep*q*.8+(.0015-deep*.0),9.))
    for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
        if pick.random()>(.085 if not flag else .10)*(.7+.7*rubbed):continue
        size=min(.075,.013+pick.expovariate(1./.020));lean=pick.uniform(.65,1.5)
        cut=((u.hx-sx*a)*lean+(u.hy-sy*b)/lean)/hypot(lean,1./lean)-size*.8+(.0030+.10*size)*big+(.0014+.05*size)*small
        d=np.minimum(d,cut)
    crack=np.full(a.shape,9.,'f4');half=None
    if u.crack is not None:
        axis,t,_,_=u.crack
        q,w=(a,b) if axis=='x' else (b,a);h=u.hx if axis=='x' else u.hy
        line=q-(2.*t-1.)*h-w*pick.uniform(-.28,.28)
        if pick.random()<.45:half=np.abs(line+.0016*big+.0007*small)-pick.uniform(.0035,.0065)      # two halves with mortar between
        else:crack=np.abs(line+.006*big+.0022*small)
    if half is not None:d=np.minimum(d,half)
    # Some have a crack that starts at a corner and gives out.
    if pick.random()<(.13 if not flag else .17):
        sx,sy=pick.choice((-1,1)),pick.choice((-1,1));turn=pick.uniform(.35,1.2)
        q=(u.hx-sx*a)*sin(turn)-(u.hy-sy*b)*cos(turn)+.007*big+.0022*small
        run=(u.hx-sx*a)*cos(turn)+(u.hy-sy*b)*sin(turn)
        crack=np.minimum(crack,np.abs(q)+np.maximum(0.,run-pick.uniform(.10,.30))*.09)
    return d.astype('f4'),crack.astype('f4'),a,b
STRIP=256
def _part(kind,j0,j1,units,O,L):
    flag=kind=='flag';H,W=j1-j0,SIZE;nz=Noise(kind,(H,W));full=lambda q:q.astype('f4');half_=lambda *v:nz(*v).astype('f2')
    x=(X0+(np.arange(W)+.5)*PX).astype('f4');y=(Y0+(np.arange(j0,j1)+.5)*PY).astype('f4')
    n60,n14,n5=half_(.060),half_(.014),half_(.0045);broad=half_(.34);mid=half_(.11);patch=half_(.045);speck=half_(.0024);bed=half_(.10,.026) if flag else None
    def ground(w):
        """Place, slow noise, and how much feet have rubbed and dirt has settled in the window w."""
        X,Y=np.meshgrid(x[w[1]],y[w[0]]);b_,m_,p_=(full(q[w]) for q in (broad,mid,patch))
        way=ways(X,Y,.10*b_+.045*m_+.02*p_);nook=nooks(X,Y,.10*b_+.05*m_+.02*p_)
        return X,Y,b_,m_,p_,way*(1.-.75*nook),nook
    strips=[np.s_[k:min(H,k+STRIP),0:W] for k in range(0,H,STRIP)]
    C=np.empty((H,W,3),'f2');Z,R,A,S=(np.empty((H,W),'f2') for _ in range(4))
    # ---- mortar
    for w in strips:
        _,_,b_,m_,p_,way,nook=ground(w);a14,a5,sp=(full(q[w]) for q in (n14,n5,speck))
        fill=np.clip(.64+.34*m_+.26*p_-.30*way*(1.-.5*np.clip(b_,-1,1))-.10*nook,0.,1.)                # 1 flush, 0 worn out
        g=np.clip(.22+.13*b_+.15*m_+.14*p_+.09*a14+.34*nook+.06*way+.75*np.clip(.45-fill,0,1),0.,.97)[...,None]
        c=MORTAR*(1.-g)+MORTAR_DIRT*g
        k=np.clip(sp-1.55,0.,1.)[...,None];c+=(BRICKDUST-c)*k*.8
        k=np.clip(-a5-1.75,0.,1.)[...,None];c+=(LIMEBIT-c)*k*.55*(1.-g)
        C[w]=c*(1.+.05*sp+.05*a5)[...,None]
        Z[w]=-.0019+.0013*(fill-1.)*1.6+.00035*a14+.00022*a5                                          # height in metres
        R[w]=.97;A[w]=np.clip(.90-.16*(1.-fill),0.,1.);S[w]=-.02
    # ---- the units, each in its window
    pick=random.Random(seedfor(SEED+kind+'pick'))
    for u in units:
        pick.seed(u.key)
        ex=u.hx+.02;ey=u.hy+.02
        i0,i1=max(0,int((u.cx-ex-X0)/PX)),min(W,int((u.cx+ex-X0)/PX)+1);k0,k1=max(0,int((u.cy-ey-Y0)/PY)-j0),min(H,int((u.cy+ey-Y0)/PY)+1-j0)
        if i1<=i0 or k1<=k0:continue
        w=np.s_[k0:k1,i0:i1];h_,w_=k1-k0,i1-i0
        xx,yy,broad_,mid_,patch_,way,dirt=ground(w);mine=float(way.mean())
        smear=np.clip(.9*mid_+.7*patch_-.75,0.,1.)*(1.-.6*way)                                       # mortar left on the edges
        # each unit reads the noise elsewhere, so that neighbours differ
        oy,ox=pick.randrange(max(1,H-h_)),pick.randrange(max(1,W-w_));o=np.s_[oy:oy+h_,ox:ox+w_]
        a60,a14,a5,sp,ap,am=(full(q[o]) for q in (n60,n14,n5,speck,patch,mid))
        d,crack,a,b=_outline(u,xx,yy,(a60,a14,a5),pick,mine,.02)
        own=pick.uniform(-.24,.24)                                                                   # hard-fired bricks wear less
        rub=np.clip(way*(1.+own),0.,1.)
        base=np.array(u.base,'f4')*(FLAG if flag else PAVER)
        lum=float(base@np.array([.2126,.7152,.0722],'f4'))
        tone=pick.gauss(1.,.085 if not flag else .075);sat=pick.uniform(.84,1.13) if not flag else pick.uniform(.88,1.15)
        base=np.maximum(.02,lum+(base-lum)*sat)*tone
        if flag:                                                                                     # one quarry: cream to grey, never blue
            warm=max(-1.2,min(1.2,pick.gauss(0.,.55)));base=(base*.4+.6*FLAG*.86*tone*np.array([1.03,1.,.95],'f4'))*np.array([1.+.03*warm,1.,1.-.045*warm],'f4');base[2]=min(base[2],.76*base[0])
        cloud=(.060*a60 if not flag else .035*a60)+.040*a14+.032*a5+.034*sp
        col=base*(1.+cloud*(1.-.35*rub))[...,None]
        if not flag:
            # The fired skin is paler and browner than the red body under it, which shows where feet have worn it through.
            bare=_s((1.25*rub+.30*ap+.22*a60-.42)/.55)[...,None];col=col*(SKIN*(1.-bare)+BODY*bare)
            pale=np.clip(.6*a5+.8*sp-2.15,0.,1.)[...,None];col=col+(LIMEBIT-col)*pale*.42              # lime and grog in the clay
            pits=np.clip(-a5-1.85,0.,1.)*.8+np.clip(-a14-2.2,0.,1.)*.5
        else:
            pits=(np.clip(-a5-1.8,0.,1.)*.8+np.clip(-a14-2.3,0.,1.)*.6)*np.clip(pick.uniform(.15,.8)+.65*a60,0.,1.3)      # in nests, not strewn evenly
            lie=full(bed[o] if pick.random()<.7 else bed[pick.randrange(H-w_):,pick.randrange(W-h_):][:w_,:h_].T)
            col=col*(1.+(.024*lie+.012*lie*np.abs(lie))*pick.uniform(.4,1.2))[...,None]                # its layers
            t=pick.uniform(-.5,.5)+(pi/2 if pick.random()<.3 else 0.);q=-a*sin(t)+b*cos(t)+.012*a60+.0022*a14-pick.uniform(-.6,.6)*u.hy;vein=(pick.random()<.4)*np.exp(-(q/pick.uniform(.0015,.005))**2)*np.clip(.45+.5*ap,0.,1.);col=col*(1.+pick.choice((-.16,-.12,.10))*vein)[...,None]
        pits=np.clip(pits,0.,1.)*(1.-.35*rub)
        # Rubbed: cleaner, a little paler. Unrubbed: a film of old dirt, thicker in hollows and by the edges.
        inner=np.clip(d/.045,0.,1.)
        blot=.10*broad_+.13*am+.12*ap+.06*a14 if not flag else .045*broad_+.05*am+.075*ap+.06*a14
        film=np.clip((.37 if not flag else .43)+blot+.20*(1.-inner)**1.5+.50*dirt-(.42 if not flag else .50)*rub,0.,.92)
        film=np.clip(film+.5*pits,0.,.95)[...,None]
        col=col*((1.20 if not flag else .95)+(.13 if not flag else .27)*rub)[...,None]
        dirtc=CLAYDIRT if not flag else DIRT*1.12
        col=col*(1.-.80*film)+(dirtc*(1.-.45*dirt)[...,None]+DUST*.10)*.80*film
        # Arrises: rubbed pale in the ways, grimy elsewhere.
        edge=np.exp(-np.maximum(d,0.)/.0042);col=col*(1.+edge*(.20*rub-.22*(1.-rub)))[...,None]
        under=full(C[w]);q=(smear*np.exp(-np.maximum(d,0.)/.011)*.75)[...,None];col=col+(under*1.02-col)*q
        line=np.exp(-(crack/.0014)**2)+.35*np.exp(-(crack/.005)**2)*np.clip(a14,0,1);col=col*(1.-.72*np.clip(line,0,1))[...,None]
        # Form: a worn rounded edge, a shallow dish, small unevenness.
        rad=.0040+.0045*rub+.0015*own;q=np.clip(1.-np.maximum(d,0.)/rad,0.,1.)
        z=-.0021*q*q-.0009*rub*np.clip(1.-(np.maximum(np.abs(a)/u.hx,np.abs(b)/u.hy))**2,0,1)
        z=z+(.00042*a60+.00016*a14+.00006*a5)*(1.-.45*rub)-.0011*pits-.0013*np.clip(line,0,1)
        if flag:                                                                                     # marks of the point, rubbed off where people walk
            t=pick.uniform(0.,pi);phase=(a*cos(t)+b*sin(t))/.0105+.35*a14
            z=z+.00016*np.sin(2*pi*phase)*np.clip(.4+.8*ap,0,1)*(1.-rub)**2
        else:z=z+pick.uniform(-.0007,.0007)*(a/u.hx)+pick.uniform(-.0007,.0007)*(b/u.hy)
        cover=np.clip(d/.0026+.5,0.,1.);c_=cover[...,None]
        rough=(.93 if not flag else .84)-(.25 if not flag else .24)*rub+.05*ap*rub+.08*film[...,0]*(1.-rub)
        C[w]=under*(1.-c_)+col*c_;Z[w]=full(Z[w])*(1.-cover)+z*cover;R[w]=full(R[w])*(1.-cover)+rough*cover
        A[w]=full(A[w])*(1.-cover)+(.985-.10*edge-.25*pits-.3*np.clip(line,0,1))*cover;S[w]=np.maximum(full(S[w]),d)
    # ---- what lies on it, in the order in which it came
    seam=lambda w:np.clip(.5-full(S[w])/.0026,0.,1.)                                                 # 1 in the joints
    def spot(cx,cy,r,ry=None,turn=0.,rag=.35):
        """0..1 over a ragged spot; the window it touches."""
        ry=ry or r;m=3.2*max(r,ry);i0,i1=int((cx-m-X0)/PX),int((cx+m-X0)/PX);k0,k1=int((cy-m-Y0)/PY)-j0,int((cy+m-Y0)/PY)-j0
        i0,i1,k0,k1=max(0,i0),min(W,i1),max(0,k0),min(H,k1)
        if i1<=i0 or k1<=k0:return None,None
        w=np.s_[k0:k1,i0:i1];c,s=cos(turn),sin(turn);X,Y=np.meshgrid(x[i0:i1]-cx,y[k0:k1]-cy);u=X*c+Y*s;v=-X*s+Y*c
        return w,_s(1.25-np.hypot(u/r,v/ry)*np.maximum(.5,1.+rag*.6*full(n14[w])+rag*.5*full(patch[w])))
    def stain(w,o,colour,rough=None):
        o=np.clip(o,0.,1.)[...,None];C[w]=full(C[w])*(1.-o)+np.asarray(colour,'f4')*o
        if rough is not None:R[w]=full(R[w])*(1.-o[...,0])+rough*o[...,0]
    if flag:
        for w in strips:                                                                             # street dirt that feet carry in, beside the rubbed way
            X,Y,_,m_,p_,way,_=ground(w)
            door=_s((Y+1.7)/1.6)*np.exp(-((X-.1)/1.55)**2)*np.clip(.55+.35*m_+.25*p_,0.,1.2)*(1.-.62*way)
            stain(w,.42*door+.25*door*seam(w),_lin((96,82,64)))
    else:
        from mese_shell import ash,smudge
        q=8;sx,sy=np.meshgrid(x[::q],y[::q])
        big=lambda f:cv2.resize(np.vectorize(f,otypes=['f4'])(sx,sy),(W,H),interpolation=cv2.INTER_LINEAR).astype('f2')
        soot,ashes=big(smudge),big(ash)
        broom=strokes(x,y,'ash',((.2,-5.35,.7,.25,8.),(1.6,-5.35,.7,.25,-6.),(.7,-4.95,.8,.25,2.),(-.5,-5.2,.4,.3,20.)),70)
        for w in strips:
            X,Y,_,m_,p_,way,_=ground(w);a14,sp,so=full(n14[w]),full(speck[w]),full(soot[w]);j=seam(w)
            stain(w,np.clip(1.15*so*(.75+.5*p_+.25*a14),0.,.75)*(1.+.3*j),SOOT*1.5)
            damp=np.exp(-((X+2.48)/.85)**2-((Y+7.25)/.36)**2)*np.clip(.8+.3*m_,0,1);C[w]=full(C[w])*(1.-.34*damp)[...,None];R[w]=full(R[w])-.22*damp
            # Ash: swept along the oven in arcs, thick in the joints by its foot.
            a_=full(ashes[w])*_s((Y+6.6)/.3);sw=full(broom[w])
            foot=np.exp(-np.maximum(0.,Y-OVEN[2])/.16)*((X>OVEN[0]-.25)&(X<OVEN[1]+.25))
            drift=foot*np.clip(a_*2.,0,1)*np.clip(.50+.30*m_+.22*p_+.13*a14+.10*sp,0.,1.2)
            veil=a_*np.clip(.36+.24*sw+.14*m_+.11*p_+.06*a14+.09*sp,0.,1.)*(1.-.30*way)
            stain(w,np.clip(.26*a_*(.5+.4*p_-.3*sw),0.,.34),SOOT*2.2)                                  # coal dust under and in it
            o=np.clip((.74*veil+.50*drift+.34*a_*j*np.clip(.55+.4*p_,0,1))*(1.+.16*sp+.08*full(n5[w])),0.,.70);stain(w,o,ASHES,.98);Z[w]=full(Z[w])*(1.-.30*o)
        # Where embers fell or a brand was laid down: brown stains of ragged outline, a few charred within.
        rnd=random.Random(seedfor(SEED+'scorch'))
        for i in range(11):
            brand=i in (3,8);cx=rnd.gauss(.72,.55);cy=OVEN[2]+.10+abs(rnd.gauss(0.,.27));r=min(.055,.014+rnd.expovariate(1./.015));dark=rnd.random()<.45 or brand
            w,o=spot(cx,cy,1.8*(rnd.uniform(.07,.12) if brand else r),1.8*(.014 if brand else r*rnd.uniform(.5,.95)),rnd.uniform(-.5,.5) if brand else rnd.uniform(0,3.),1.05)
            if w is None:continue
            a14,a5,sp=full(n14[w]),full(n5[w]),full(speck[w]);o=o*np.clip(.80+.22*a14+.16*a5+.12*sp,0.,1.15);stain(w,(.62 if dark else .40)*o,SCORCH)
            if dark:stain(w,.62*_s((o-.50)/.50)*np.clip(.62+.35*a5+.30*a14+.2*sp,0,1),_lin((36,30,26)),.92)
    # Grease and drips: before the counter, by the kneading table, on the way.
    rnd=random.Random(seedfor(SEED+kind+'drips'))
    places=((-2.5,-2.75,.75,.22,9),(.2,-1.6,.8,.8,6),(2.5,-2.3,.4,.5,4)) if flag else ((-2.3,-4.35,.8,.2,8),(.9,-4.9,.9,.35,9),(2.35,-4.0,.25,.6,7),(3.95,-3.3,.12,.6,5),(-2.3,-6.4,.7,.5,5))
    for cx,cy,rx,ry,n in places:
        for _ in range(n):
            r=.008+rnd.expovariate(1./.017);r=min(r,.075);w,o=spot(rnd.gauss(cx,rx),rnd.gauss(cy,ry),r,r*rnd.uniform(.55,1.),rnd.uniform(0,3.),.45)
            if w is not None:stain(w,(.20+.22*rnd.random())*o,GREASE,.66)
    # ---- meal
    from mese_bread import MEAL
    for w in strips:
        o=np.clip(full(O[w])*(1.+.18*seam(w)),0.,.86);tone=1.+.02*full(patch[w])+.03*full(speck[w])
        C[w]=full(C[w])*(1.-o[...,None])+_lin(MEAL)*(o*tone)[...,None];R[w]=full(R[w])*(1.-o)+.97*o;A[w]=full(A[w])*(1.-o)+.98*o;Z[w]=full(Z[w])*(1.-.80*o)+full(L[w])*.00016
    # ---- out
    c8,n8,m8=(np.empty((H,W,3),'u1') for _ in range(3))
    for w in strips:
        k0,k1=w[0].start,w[0].stop;lo,hi=max(0,k0-1),min(H,k1+1);z=full(Z[lo:hi])
        gx=np.gradient(z,PX,axis=1)[k0-lo:k1-lo];gy=np.gradient(z,PY,axis=0)[k0-lo:k1-lo];lim=1.1
        m=np.hypot(gx,gy);k=lim/np.maximum(lim,m);gx=gx*k;gy=gy*k;nn=1./np.sqrt(1.+gx*gx+gy*gy)
        n8[w]=np.clip(np.dstack([-gx*nn,-gy*nn,nn])*127.5+128.,0,255).astype('u1');c8[w]=np.clip(_enc(np.clip(full(C[w]),0.,1.))*255.+.5,0,255).astype('u1')
        r=full(R[w]);m8[w]=(np.clip(np.dstack([full(A[w]),r,0.*r]),0.,1.)*255.+.5).astype('u1')
    return c8,n8,m8
def materials():
    # The factor: in the game the pavers before the oven came out redder than the old ones.
    finish(FINISH,[.96,.995,1.015],1.,0.,(X1-X0,Y1-Y0),colorMap=MAP+'_C',normalMap=MAP+'_N',armMap=MAP+'_M',fine=True)
