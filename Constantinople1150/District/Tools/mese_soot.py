"""Smoke and age on the oven of the Bakery on the Mese, Constantinople about 1150.

The contributor's decision of 22 December 2026: the chimney over the oven is dark and
must not look new. This module gives the oven's front (the face over the arch,
the smoke breast above it, the blocks beside the arch) and the coat of render at
the breast's neck finishes of their own; mese_masonry.py uses them.

What makes masonry over a fire look old, and what is drawn here (observation of
old ovens and hearths in general, no source for this building: grade D):
- soot lies thickest over the mouth and under the boards, fans out and thins
  upwards and to the sides, and never ends in a line;
- it sits deeper in the joints than on the bricks, so the joints are darker than
  the bricks and no longer read as pale lines;
- each brick has taken the heat and the smoke differently: grey, purple-brown,
  dull red, near the fire more than far from it;
- damp carries it down in brown runs, from the ledges and the edge of the coat;
- where it is thickest it is a little greasy, elsewhere dead matt.

The front has a map of its own, because vertex colour (one value every 4 to 7
cm) cannot tell a joint from a brick. It lies on the front as the oven wall's
bond does (planar, 4.52 m to a repeat, wider than the front), and is laid out by
the same recipe and the same numbers, so every brick stands where it stood and
the courses run on into the walls beside it. Each point of the front has its own
place in the map, so soot, runs and single bricks can be placed.

Nothing here draws from the generator of a piece.
"""
from mason import *
from finishes import clone,writeimage
from bread import OVEN,LOT
from street import streetFrame

TEX=TEXTURES
_save=writeimage
TILE=4.52              # metres to a repeat of the oven wall's bond
PIGMENT=.5             # the maps are twice as light as the wall: 8 bits are few in the dark
WALL=.548              # vertex value of the oven's face, as before
STRENGTH='A'           # A: as built. B: heavier (an option for the contributor)
HEAVY=0. if STRENGTH=='A' else 1.


# ------------------------------------------------------------ the smoke
# The tongues that climb out of the plume: place at the foot, strength, height
# at which each is lost (package C; they now lie inside a wider plume).
TONGUES=((-.36,.88,2.2),(.03,.97,2.55),(.41,.92,2.32))
def _st(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def smoke(x,z):
    """How thick the smoke lies on the oven's front, 0 to 1: x from the oven's
    axis, z above the hearth. For single points and for whole arrays."""
    w=x+.055*np.sin(2.9*z+1.3*x+.7)+.03*np.sin(6.7*z-3.1*x)
    rise=np.maximum(0.,z-.7)
    plume=.93*np.exp(-(np.abs(w)/(.62+.40*rise))**2.4)*(1.-.2*_st((z-1.5)/1.1))*_st((z-.38)/.36)
    up=_st((z-1.2)/.4)
    lick=np.max([a*np.exp(-((x-c-.05*np.sin(4.3*z+9.*c)+.06*c*(z-1.3))/(.115+.07*np.maximum(0.,z-1.3)+.02*np.sin(7.*z+5.*c)))**2)*(1.-_st((z-t+.5)/.5)) for c,a,t in TONGUES],axis=0)*up
    film=(.36+.24*_st((z-.3)/1.15)+.05*np.sin(3.1*x+2.*z)+.04*np.sin(7.7*x-5.3*z))*(1.-.28*_st((np.abs(x)-1.15)/.5))
    top=.85*_st((z-2.)/.42)
    return np.clip(1.-(1.-plume)*(1.-film)*(1.-top)*(1.-.55*lick)*(1.-.38*HEAVY),0.,1.)
def heat(x,z):
    """How far the fire has reached the brick: round the arch, most at its crown."""
    e=np.hypot(x/1.087,np.maximum(0.,z-.326)/.728)-1.
    return np.exp(-(np.maximum(0.,e)/.42)**2)*_st((z-.1)/.5)


# ------------------------------------------------------------ the front
def _lin(c):
    c=np.asarray(c,'f')/255.;return np.where(c>.04045,((np.maximum(c,.04)+.055)/1.055)**2.4,c/12.92)
def _enc(c):
    c=np.clip(c,0.,1.);return 255.*np.where(c>.0031308,1.055*np.maximum(c,1e-6)**(1./2.4)-.055,12.92*c)
def _lum(c):return (c@np.array([.2126,.7152,.0722],'f'))[...,None]
def _to(a,b,k):return a+(b-a)*(k if k.ndim==3 else k[...,None])
def _places(n):
    """The oven-frame x and height of every texel of a map on the front."""
    m=streetFrame(None).sub(*LOT).sub(OVEN[0],OVEN[1]).sub(z=OVEN[2])
    x0,_,z0=m.pt(0.,.094,0.);k=m.pt(1.,.094,0.)[0]-x0;p=TILE/abs(k)
    t=(np.arange(n,dtype='f8')+.5)/n
    x=((TILE*t-x0)/k+.5*p)%p-.5*p
    return np.broadcast_to(x.astype('f')[None,:],(n,n)),np.broadcast_to((TILE*(1.-t)-z0).astype('f')[:,None],(n,n))
def _bond(n):
    """The bond of the oven's walls, brick for brick: masonry_craft.make('Oven')
    up to the point where it joins brick and mortar."""
    import masonry_craft as craft
    from house_craft import fade,mix as blend_,rgb,shade as tint
    from regional_plaster import _field
    bond=craft.BONDS['Oven'];m=bond.metres
    rng=np.random.default_rng(seedfor('first-hill-masonry-Oven'));u,v,g=_field(rng,n)
    p=u*m+.0043*g(18,11)+.0014*g(92)+.00061*g(343)
    q=v*m+.0032*g(6,7)+.0024*g(19,46)+.00082*g(75,154)+.00051*g(431)
    dist,x,y,h,stone,fire,tilt,face=craft._courses('Oven',p,np.minimum(np.remainder(q,m),m-1.e-6),rng)
    grit=g(648);sand=rng.standard_normal((n,n),dtype='f')
    void=fade((.49*grit-.94*sand+.27*g(179)-1.8)*2.9)
    lost=fade((g(53,87)+.35*grit+.34*g(208)-1.19)*1.52)
    d=dist-(lost*.0065+.0024*g(112)+.0011*grit+.00055*sand)*.68
    brick,depth=craft._brick(bond,x,y,h,fire,tilt,face,g,sand,grit,void)
    mortar,md,undercut=craft._mortar(bond,g,sand,grit,brick,void,d)
    scorched=fade((g(13,26)+.32*grit+fire*.37-.83)*1.72)
    brick=blend_(brick,tint(rgb((91,67,60)),8.*grit+4.*sand),.74*scorched)
    depth-=.00082*scorched*(.84+void)
    return dict(brick=brick,mortar=mortar,depth=depth,md=md,mask=fade(.5+d/.0038),shoulder=fade(.35+d/.010),undercut=undercut,
                d=d,void=void,lost=lost,fire=fire,tilt=tilt,face=face,grit=grit,sand=sand,head=dist<(h-abs(y))-.0015)
# Brown runs: x, top, length, width, strength. From the edge of the coat, from
# the ends and undersides of the capping slabs, from the flat course's back.
RUNS=((-.93,1.52,.62,.016,.8),(-.80,1.56,.95,.022,.7),(-.66,1.66,.5,.012,.75),(-.52,1.72,.78,.02,.8),(-.27,1.9,.55,.014,.6),(.17,2.02,.7,.018,.6),
      (.33,1.95,.92,.024,.7),(.52,1.82,.6,.013,.75),(.69,1.72,.86,.021,.8),(.86,1.68,.7,.015,.7),(.95,1.7,.5,.012,.7),
      (-1.06,1.29,.6,.02,.85),(-1.21,1.29,.36,.013,.6),(-1.44,1.29,.5,.018,.65),(1.05,1.29,.66,.019,.85),(1.25,1.29,.42,.015,.65),(1.5,1.29,.5,.014,.6))
def _runs(x,z,wob,rag):
    r=0.
    for k,(a,t,l,w,s) in enumerate(RUNS):
        d=t-z+.03*np.sin(40.*x+k)
        c=a+.011*np.sin(9.*z+2.1*k)+.006*np.sin(23.*z+1.3*k)+.006*wob
        e=w*(.75+.35*np.sin(13.*z+k)+.25*rag)
        r=np.maximum(r,s*np.exp(-((x-c)/np.maximum(.004,e))**2)*_st(d/.05)*(1.-_st((d-.35*l)/(.65*l))))
    return r
def _front_maps(key):
    if (TEX/(key+'_M.png')).exists():return
    from house_craft import finish as pack
    from regional_plaster import _field
    from scipy.ndimage import gaussian_filter,gaussian_filter1d
    n=2048;b=_bond(n);x,z=_places(n)
    # Fields of its own for the smoke, so the bond's numbers stay as they are.
    rng=np.random.default_rng(seedfor('MeseOvenFrontA'));_,_,g=_field(rng,n)      # the same clouds for both strengths
    cloud=.6*g(11)+.45*g(27);patch=.7*g(43)+.5*g(96);streak=.6*g(52,5)+.45*g(121,8)+.3*g(260,13);speck=.6*g(300)+.5*b['grit']
    r1,r2,r3=(np.abs(k*b['fire']+q*b['tilt']+7.7*b['face'])%1. for k,q in ((917.3,331.7),(613.1,127.9),(271.9,843.3)))
    s=smoke(x+.05*g(9)+.02*g(31),z+.06*g(8)+.02*g(29))
    s=np.clip(s+.13*cloud*(1.-.45*s)+.085*streak*_st((z-.5)/.5),0.,1.)
    # Rubbed or flaked places, seldom and low down.
    bare=_st((.62*g(15)+.5*g(38)+.2*speck-1.15)*1.1)*(1.-_st((s-.75)/.2))
    s=s*(1.-.34*bare)
    run=_runs(x,z,g(19),g(140))*(.75+.25*np.clip(g(33),-1.,1.))
    blot=_st((.6*g(61)+.5*g(133)+.3*g(290)+.25)/1.4);rim=1.-_st(b['d']/.009)      # smoke within a brick, and along its worn edges
    hot=np.clip(heat(x,z)*(.3+.95*r2)+.4*_st((r3-.8)/.12),0.,1.)
    # Fired clay, years on: duller, no two bricks alike, scorched near the fire.
    brick=_lin(b['brick']);l=_lum(brick)
    brick=_to(brick,l*np.array([1.42,.92,.7],'f'),.5+0.*hot)*((.45+1.05*r1)*(1.-.3*blot))[...,None]
    brick=_to(brick,_lum(brick)*np.array([1.2,.94,.87],'f')*.74,.72*hot)
    # Lime mortar gone the brown of dust and smoke; its white grains are dulled.
    mortar=_lin(b['mortar']);l=_lum(mortar);mortar=_to(mortar,.35*l+.65*float(l.mean())+0.*mortar,.86+0.*hot)*np.array([.29,.247,.195],'f')
    # Smoke: a veil where it is thin, a black crust where it is thick; more of
    # it in the joints and in every pit, less on bricks that stand proud.
    tb=np.clip(s*(.87+.25*r2)-.05*b['face']+.05*patch+.03*speck+.25*b['void']+.1*rim,0.,1.)
    tj=np.clip(s*1.04+.13+.05*patch+.04*speck,0.,1.)
    def smoked(c,t,veil,most):
        c=_to(c,_lum(c)*np.array([1.2,.97,.76],'f'),.38*t)*(1.-(veil+.08*HEAVY)*t)[...,None]
        crust=np.array([.0125,.0098,.0076],'f')*(1.+.22*np.clip(speck,-1.5,1.5)+.12*patch)[...,None]
        return _to(c,crust,most*_st((t-.57)/.35))
    # The crust never hides a brick altogether: the courses stay readable.
    brick=smoked(brick,tb,.68,.6)
    # No brick stands out as if it had been set last year: by torchlight the few
    # palest ones glowed. Above what is usual under that much smoke they are held back.
    l=_lum(brick);usual=(.142*(1.-(.7+.08*HEAVY)*s)*(1.-.5*_st((s-.6)/.33)))[...,None]
    brick=brick*np.where(l>usual,usual*(1.+.35*np.tanh((l/usual-1.)/.7)),l)/np.maximum(l,1e-4)
    wall=_to(smoked(mortar,tj,.76,.92),brick,b['mask'])
    wall=wall*(1.-.62*run)[...,None]*_to(np.ones(3,'f'),np.array([1.05,.93,.74],'f'),run)
    # Relief: the beds keep theirs; the upright joints are filled nearly flush,
    # or daylight that grazes the wall draws a white tick at the end of every brick.
    body=b['shoulder']*(.0056+b['depth'])+(1.-b['shoulder'])*b['md']
    ends=np.clip(1.7*gaussian_filter(b['head'].astype('f'),(2.,5.),mode='wrap'),0.,1.)
    body=body+(gaussian_filter1d(body,4.,axis=1,mode='wrap')-body)*(.12+.8*ends)
    rough=.935+.02*b['grit']+.015*b['sand']+.03*b['void']-.2*_st((s-.86)/.12)*np.clip(.55+.5*patch,0.,1.)-.13*run
    cavity=8.*b['undercut']+b['void']*24.+b['lost']*4.+(1.-b['shoulder'])*8.
    im=pack(_enc(wall/PIGMENT),body,rough,cavity,(TILE,TILE))
    for q,a in zip(('_C.png','_N.png','_M.png'),im):_save(TEX/(key+q),a)


# ------------------------------------------------------------ the coat at the neck
COAT=3.                # metres to a repeat; the coat is 2.7 m round
def _coat_maps(key):
    """Clay and lime render after years over a flue: yellow-grey gone brown,
    a few long cracks that wander and fade, soot drawn along them, dull
    clouds and faint runs. The coat before it (a scan of crazed plaster) had
    cells of 5 cm all over and looked like scales by torchlight."""
    if (TEX/(key+'_M.png')).exists():return
    from house_craft import finish as pack
    from regional_plaster import _field
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter
    n=2048;rng=np.random.default_rng(seedfor(key));u,v,g=_field(rng,n)
    broad=g(5);cloud=.6*g(13)+.5*g(29);fine=g(90);grit=g(520);sand=rng.standard_normal((n,n),dtype='f');streak=.6*g(40,4)+.4*g(97,7)
    # Cracks run between large, uneven fields, wander, and give out here and there.
    pts=rng.random((44,2));pts=np.concatenate([pts+(i,j) for i in (-1,0,1) for j in (-1,0,1)]).astype('f4')
    bend=lambda *k:gaussian_filter(.018*g(k[0])+.008*g(k[1])+.0022*g(k[2]),5.,mode='wrap')      # the lattice moves in small steps
    a=np.column_stack([(u+bend(7,23,70)).ravel(),(v+bend(8,26,74)).ravel()])
    d,_=cKDTree(pts).query(a,k=2);big=(d[:,1]-d[:,0]).reshape(n,n).astype('f')*COAT*.5
    on=_st((g(6)+.35*g(16)+.45)/1.)
    line=np.exp(-(big/(.0013+.0007*np.clip(g(31),-1.,1.)))**2)*on
    halo=np.exp(-np.maximum(0.,big)/.022)*on*(.6+.4*np.clip(cloud,-1.,1.))
    pits=np.clip(g(210)-.5*sand-2.1,0.,1.)
    t=np.clip(.46+.13*broad+.13*cloud+.10*streak+.05*fine+.34*halo+.25*line,0.,1.)
    light,dark=_lin(np.array([143,128,107])),_lin(np.array([66,57,48]))
    wall=light+(dark-light)*t[...,None]
    wall=wall*(1.+.05*np.clip(grit,-2.,2.)+.04*np.clip(sand,-2.,2.))[...,None]*(1.-.72*line-.35*pits)[...,None]
    height=.0004*broad+.0005*cloud+.00042*fine+.0003*g(235)+.0002*grit+.00014*sand-.0013*line-.0012*pits
    rough=.93+.02*grit+.015*sand-.05*_st((t-.8)/.2)
    for q,a in zip(('_C.png','_N.png','_M.png'),pack(_enc(wall/PIGMENT),height,rough,26.*line+20.*pits,(COAT,COAT))):_save(TEX/(key+q),a)


# ------------------------------------------------------------ the arch
def _arch_maps(old,key,tone,keep):
    """Brick or mortar of the oven's arch, years on: the colour map of the fresh
    one, duller and darker, its pale lime smears taken down to the brick's own
    tone, clouded by smoke. Relief and gloss stay those of the fresh one."""
    if (TEX/(key+'_C.png')).exists():return
    from regional_plaster import _field
    from PIL import Image
    p=TEX/(old+'_C.png');c=_lin(np.asarray(Image.open(p if p.exists() else TEXTURES/p.name).convert('RGB'),'f'));n=c.shape[0]
    rng=np.random.default_rng(seedfor(key));_,_,g=_field(rng,n)
    if tone>.5:                          # lime left by the trowel: pale and grey on red clay
        hi,lo=c.max(2),c.min(2);c=c*(1.-.72*_st((.62-(hi-lo)/np.maximum(hi,1e-4))/.2)*_st((_lum(c)[...,0]-.12)/.08))[...,None]
    l=_lum(c);top=keep*float(np.median(l));c=c*(np.minimum(l,top)*.8+.2*top*np.tanh(l/top))/np.maximum(l,1e-4)
    c=_to(c,_lum(c)*np.array([1.5,.9,.63] if tone>.5 else [1.2,.97,.76],'f'),.45+0.*c[...,:1])
    cloud=.55*g(6)+.45*g(14)+.25*g(41)
    _save(TEX/(key+'_C.png'),_enc(tone*c*(1.-.42*_st((cloud+.5)/1.5))[...,None]/PIGMENT))
def brick(tone):
    """From the one number a brick has drawn (.84 to 1.1): its tone, its share of
    the smoke and its share of the heat. No further draw."""
    a,b,c=((k*tone)%1. for k in (97.31,41.77,173.19));return .6*(.6+.62*a),.86+.26*b,.25+.75*c
def fired(c,s,h=0.):
    """Vertex colour of a surface of tone c (as box(c=...)) under smoke s, scorched
    by the heat h: a little darker and much less red. Exactly grey when it is
    nearly black (mese_shell, round 2)."""
    f=max(0.,1.-.9*min(1.,s))*(1.-.2*h);v=[c*(f*q)**2.2 for q in (1.-.24*h,1.-.03*h,1.+.03*h)]
    if max(v)<.045:
        k=max(0,int(255.*sum(v)/3.+.5));return (k,k,k,255)
    return (*(min(255,int(255.*q+.5)) for q in v),255)
def on(x,z):return min(.93,float(smoke(x,z)))
def scorch(x,z):return float(heat(x,z))
def coat(x,z,d):
    """Smoke on the coat of render, d from its broken edge: it comes from below,
    so the edge has caught most of it."""
    return min(.93,.44+.09*HEAVY+.56*on(x,z)+.12*exp(-(d/.06)**2))
def slab(x,z):
    """Smoke on the capping slabs: the front's own, more beside the breast."""
    return min(.93,1.-(1.-on(x,z))*(1.-.4*exp(-max(0.,abs(x)-1.)/.18)))
def stone(c):
    """Tone of a stone block beside the arch, vertex by vertex: darker towards the
    arch and upwards, where the smoke comes from."""
    return lambda x,y,z:fired(c*(1.-.2*HEAVY),on(x,z)*(.8+.25*exp(-max(0.,abs(x)-1.03)/.25)))
def corner(c):
    """Tone of the brick at the oven's front corners: as smoked as the front where
    it turns the corner; half a metre back along the side its own tone c, only
    dulled by the years."""
    def tone(x,y,z):
        k=float(_st((y+.52)/.56));s=on(x,z);a,b=.8*c**(1./2.2),.3**(1./2.2)*(1.-.9*s)*(1.-.1*HEAVY)
        return fired((a+(b-a)*k)**2.2,0.)
    return tone
# The flanks. The draught from the street drives the smoke to the right (beside),
# and by day a lamp stands close to that side: it has caught more soot.
def flank(x,y,z):
    """Tone of the brick on the oven's two flanks, laid in the front's map as
    well, on its outer part (FLANK), where the smoke is a thin film: as dark as
    the front at the corner, paler towards the back wall."""
    return fired(((.5 if x>0. else .76)+.24*float(_st((.08-y)/1.2)))**2.2,0.)
FLANK=.77              # metres by which the map is moved along the courses there
def rubble(x,y,z):
    """Tone of the rubble behind it: the same film on a paler stone, thicker
    under the slab."""
    return fired(((.19 if x>0. else .34)+.1*float(_st((-.45-y)/1.3))-.06*float(_st((z-.7)/.6)))**2.2,0.)
def beside(x,z):
    """Smoke on the back wall right of the chimney, shop metres, 0 to 1 (the old
    plaster takes half of it: mese_room_plaster.smoke). What the draught from the street drives past the breast rises there,
    hangs under the ceiling and thins out towards the corner; its edge is cloudy.
    (The wall lies two metres behind the breast's front: from the room, the first
    metre beside the chimney is hidden behind it. On the left no lamp stands
    before the wall; it is dark as it is.)"""
    if x<OVEN[0]:return 0.
    puff=.1*sin(2.3*x+1.7*z+.4)+.07*sin(5.1*x-3.7*z+1.1)+.04*sin(11.*x+7.*z)+.025*sin(23.*x-9.*z+2.)
    return float(_st((z-1.55-.55*(x-1.9)+.05+puff)/.9))
class Smoked:
    """A piece that takes the colour of each vertex from its place. A box has one
    colour; drawn through this, the smoke can fall off across it. It shares the
    piece's generator, so every draw stays where it was."""
    def __init__(self,f,tone,along=0.):self._m,self._f,self._tone,self._along=f.mesh,f,tone,along
    def __getattr__(self,k):return getattr(self._m,k)
    def face(self,mat,pts,uv=None,n=None,color=None,detail=None,rev=False):
        f=self._f;c=[]
        for p in pts:
            dx,dy=p[0]-f.x,p[1]-f.y;c.append(self._tone((dx*f.c+dy*f.s)/f.k**2,(-dx*f.s+dy*f.c)/f.k**2,(p[2]-f.z)/f.k))
        T=self._m.T;k=len(T);self._m.face(mat,pts,uv,n,c,detail,rev)
        if self._along and len(T)>k:         # only faces whose map runs along the flank
            for i,p in enumerate(pts,k):
                if abs(T[i][0]*TILE-p[1])<1e-4:T[i]=(T[i][0]+self._along/TILE,T[i][1])
def smoked(f,tone,along=0.):
    """Frame f for a block whose vertices take their colour from tone(x, y, z)."""
    return f.sub(mesh=Smoked(f,tone,along))


def materials():
    """Register the finishes before any geometry uses them. The names are new;
    no existing recipe or texture is redefined. (After mese_masonry has made
    the maps of the fresh arch.)"""
    if 'MeseOvenFront' in surfaces:return
    front='MeseOvenFront'+STRENGTH;_front_maps(front);_coat_maps('MeseFlueCoatA')
    finish('MeseOvenFront',[PIGMENT]*3,1.,1.,(TILE,TILE),colorMap=front+'_C',normalMap=front+'_N',armMap=front+'_M',weathered=True)
    _arch_maps('MeseArchBrickA','MeseArchBrickOldA',.62,1.25);_arch_maps('MeseArchMortarA','MeseArchMortarOldA',.38,1.15)
    for name in ('Brick','Mortar'):
        finish('MeseArch%sOld'%name,[PIGMENT]*3,1.,1.,(1.13,1.13),colorMap='MeseArch%sOldA_C'%name,
               normalMap='MeseArch%sA_N'%name,armMap='MeseArch%sA_M'%name,weathered=True)
    # Stone in the smoke: slabs on the oven, courses beside the arch.
    clone('MeseSootStone','Limestone',[.3,.262,.212],rough=1.1)
    finish('MeseFlueCoat',[PIGMENT]*3,1.,1.,(COAT,COAT),colorMap='MeseFlueCoatA_C',normalMap='MeseFlueCoatA_N',armMap='MeseFlueCoatA_M',weathered=True)
