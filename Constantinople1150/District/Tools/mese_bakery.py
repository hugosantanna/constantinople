"""Oven and fire of the Bakery on the Mese, Constantinople about 1150.

Bakery-local variants of the shared helpers in bakehouse.py. The Vines Lane
bakery keeps bakehouse.bread_oven and splitwood exactly as they were.
Shop-local metres, +Y towards the Mese, floor top z = 0. The oven frame has
its origin on the hearth at bread.OVEN.

No excavated twelfth-century bakery oven is known from the city. The form
follows the Roman tradition Byzantium inherited (Mau, Pompeii, ch. XLVII;
grade C): a low brick dome behind a front smoke chamber, a door for the
mouth, the embers raked aside on an ash bed and the bread on the cleared
floor. Smoke leaves by a front hood and a flue ending in a roof vent, since
chimney stacks with pots are not attested before the thirteenth century
(Yehuda 2020; grade C/D). Faggots, kindling and straw follow the Book of the
Eparch 18.3 and firewood the Pantokrator typikon of 1136 (grade A).

Frozen interface kept here: the outer mouth (+-.807, springing .321, rise
.449, about y -.09), the hearth top at OVEN z, the apron top at -.004, both
collision boxes, the hearth delivery point (-.037, -.581) and the ember
regions shared with breeze.furnace (back y -1.529..-1.19, side x .71..1.244).

Round 2: the soot fan, the hearth and sill stains and the hood soot are all
vertex colour, and the renderer's local exposure flattens mid-tones, so they
are drawn strong; the hood is a straight-sided, chamfered canopy of
limewashed plaster. Round 3: the two oven lights (no shadows) hang deep under
the dome, the fire light over the hot core and the mouth light at half its
lumens, so the floor in front of the inner mouth is no longer burnt out by
day; crisp sill stains; lighter hood limewash; seasoned log ends.
"""
from mason import *
from finishes import clone,noise,norm,writeimage
from bread import OVEN,LOT
from street import streetFrame
from shapely.geometry import Polygon,box as cell

# Inner (dome) mouth: half width, springing and crown above the hearth. The
# peel crosses it at most .31 m above the hearth with a loaf on the blade.
MOUTH=(.50,.22,.42)
# Front wall of the dome: smoke-chamber face and dome-side face (oven y).
WALL=(-.32,-.44)
# Superellipse plan of the dome: half widths, centre y, exponent; springing
# and crown heights above the hearth.
DOME=(1.30,.70,-.95,6.,.20,.56)
SHOP=10.883


def _s(t):
    t=min(1.,max(0.,t))
    return t*t*(3.-2.*t)
def raw(r,g,b,a=1.):
    return tuple(max(0,min(255,int(255.*v+.5))) for v in (r,g,b,a))
def rgba(r,g,b,a=1.):
    """Vertex colour from the factor the shader should see. The engine keeps
    vertex colour sRGB-encoded, so a stored value v acts like v**(1/2.2)."""
    return raw(*(max(0.,min(1.,v))**2.2 for v in (r,g,b)),a)
def mixc(p,q,t):
    return tuple(a+(b-a)*t for a,b in zip(p,q))


# ---------------------------------------------------------------- finishes
def _hearth_maps():
    """Fired clay floor tile, neutral so vertex colour carries clay and ash."""
    if (TEXTURES/'MeseHearthTile_M.png').exists():return
    n=512;rng=np.random.default_rng(seedfor('MeseHearthTile'))
    mott=.55*noise(n,4,rng)+.36*noise(n,9,rng)+.21*noise(n,23,rng)
    grit=rng.standard_normal((n,n)).astype('f')
    pits=np.clip(-(.7*noise(n,64,rng)+.45*grit)-1.25,0.,1.)
    crack=np.clip(1.-np.abs(noise(n,6,rng)+.3*noise(n,17,rng))*9.,0.,1.)**3*np.clip(noise(n,3,rng)+.2,0.,1.)
    v=170.+14.*mott+5.*grit-62.*pits-38.*crack
    writeimage(TEXTURES/'MeseHearthTile_C.png',np.dstack([v*1.02,v*.97,v*.9]))
    height=.5*mott+.14*grit-1.3*pits-.8*crack
    writeimage(TEXTURES/'MeseHearthTile_N.png',norm(height,.55))
    rough=np.clip(.86+.05*mott+.04*grit+.08*pits,0.,1.)
    writeimage(TEXTURES/'MeseHearthTile_M.png',np.dstack([np.clip(.93+.05*height,0.,1.),rough,0.*rough])*255.)
def _ember_maps():
    """Charcoal: black crust split by thin glowing cracks that run orange,
    with only small hot spots between them. Dark crust does not glow.
    (Round 2: new maps under a new name; the round-1 maps were too pale.)"""
    if (TEXTURES/'MeseEmberB_M.png').exists():return
    from scipy.spatial import cKDTree
    n=512;rng=np.random.default_rng(seedfor('MeseEmberB'))
    pts=rng.random((70,2))
    tiled=np.concatenate([pts+(i,j) for i in (-1,0,1) for j in (-1,0,1)])
    y,x=np.mgrid[0:n,0:n].astype('f')/n
    d,_=cKDTree(tiled).query(np.column_stack([x.ravel(),y.ravel()]),k=2)
    edge=(d[:,1]-d[:,0]).reshape(n,n)
    wobble=.005*noise(n,24,rng)
    crack=np.exp(-((edge+wobble)/.0075)**2)
    # Fine fissures across the crust, and a few small hot spots.
    fissure=np.clip(1.-np.abs(noise(n,19,rng)+.35*noise(n,41,rng))*14.,0.,1.)**2*.55
    spot=np.clip(noise(n,7,rng)*.9+noise(n,17,rng)*.4-.72,0.,1.)*1.6
    hot=np.clip(crack*1.1+fissure+spot,0.,1.)
    grain=rng.standard_normal((n,n)).astype('f')
    crust=np.dstack([21.+4.*grain,17.+3.*grain,16.+3.*grain])
    glow=np.dstack([255.+0.*hot,104.+70.*hot**2,22.+36.*hot**3])
    writeimage(TEXTURES/'MeseEmberB_C.png',crust+(glow-crust)*hot[:,:,None])
    height=.9*noise(n,31,rng)+.5*noise(n,9,rng)+.18*grain-1.8*crack-.6*fissure
    writeimage(TEXTURES/'MeseEmberB_N.png',norm(height,.9))
    writeimage(TEXTURES/'MeseEmberB_M.png',np.dstack([.93-.2*crack,.95-.2*hot,0.*hot])*255.)
def _endgrain_maps():
    """Four sawn end faces in a 2x2 atlas: rings, pith, checks and bark.
    Round 3 (new name MeseEndGrainC): seasoned, weathered grey-brown ends
    with stronger rings and only one to three fine, shallow checks; the
    round-2 checks read as drawn black lines at frame distance."""
    if (TEXTURES/'MeseEndGrainC_M.png').exists():return
    n=1024;h=n//2
    rng=np.random.default_rng(seedfor('MeseEndGrainB'))
    col=np.zeros((n,n,3),'f');height=np.zeros((n,n),'f')
    y,x=np.mgrid[0:h,0:h].astype('f')/h-.5
    for q in range(4):
        cx,cy=rng.uniform(-.07,.07,2)
        r=np.hypot(x-cx,y-cy)
        a=np.arctan2(y-cy,x-cx)
        spacing=rng.uniform(.02,.036)
        warp=.009*np.sin(3*a+rng.uniform(0,6))+.006*noise(h,9,rng)+.003*noise(h,31,rng)
        ring=.5+.5*np.cos(tau*(r+warp)/spacing)
        late=ring**4
        # Slow changes in growth: bands of wider, paler early wood.
        band=.5+.5*np.sin(tau*r/rng.uniform(.09,.14)+rng.uniform(0,6))
        tone=np.dstack([180.-50.*late-15.*band,149.-46.*late-12.*band,112.-37.*late-8.*band])
        # Weathered grey towards the rim, and a little everywhere.
        grey=(.16+.2*np.clip(r/.45,0,1))[:,:,None]
        lum=(tone@np.array([.3,.55,.15],'f'))[:,:,None]
        tone=tone*(1.-grey)+lum*np.array([.98,.97,.95],'f')*grey
        tone*=(1.-.14*np.clip(r/.45,0,1))[:,:,None]
        checks=np.zeros_like(r)
        for k in range(rng.integers(1,4)):
            t=rng.uniform(-pi,pi)
            gap=np.abs(np.angle(np.exp(1j*(a-t))))*r
            inner=rng.uniform(.12,.25);outer=rng.uniform(.3,.42)
            checks+=np.exp(-(gap/.0016)**2)*((r>inner)&(r<outer))*np.clip((r-inner)/.06,0,1)
        bark=np.clip((r-.43)/.03,0.,1.)
        pith=np.exp(-(r/.012)**2)
        tone=tone*(1.-.22*np.clip(checks,0,1))[:,:,None]
        tone=tone*(1.-bark)[:,:,None]+np.array([66.,55.,47.])*bark[:,:,None]
        tone=tone*(1.-.3*pith)[:,:,None]
        i,j=divmod(q,2)
        col[i*h:(i+1)*h,j*h:(j+1)*h]=tone+rng.standard_normal((h,h,1))*5.
        height[i*h:(i+1)*h,j*h:(j+1)*h]=.45*late-.5*np.clip(checks,0,1)+.4*bark
    writeimage(TEXTURES/'MeseEndGrainC_C.png',col)
    writeimage(TEXTURES/'MeseEndGrainC_N.png',norm(height,.5))
    writeimage(TEXTURES/'MeseEndGrainC_M.png',np.dstack([.96+.03*height,.9+.05*height,0.*height])*255.)
def materials():
    """Register every new finish before any geometry uses it. All names are
    new; no existing recipe or texture file is redefined."""
    if 'MeseOvenBrick' in surfaces:return
    import masonry_craft,district_surfaces
    # The oven bond First Hill already uses for this oven (52 courses in
    # 4.52 m, scorched inclusions) under a district name of its own.
    district_surfaces.material(masonry_craft,'Oven','MeseOvenBrick',2048,weathered=True)
    clone('MeseOvenPale','MeseOvenBrick',[1.086,1.151,1.186])
    clone('MeseOvenSoot','MeseOvenBrick',[.16,.135,.12],rough=.94)
    # Single voussoir bricks carry no coursed wall texture.
    clone('MeseArchPale','ArchBrick',[1.16,1.14,1.12])
    _hearth_maps()
    # Fired clay under a film of ash: darker than round 1 (1.22), so the
    # clay, ash and scorch carried by vertex colour stay readable.
    finish('MeseHearthTile',[1.04,1.0,.96],1.,0.,(.61,.61),colorMap='MeseHearthTile_C',
           normalMap='MeseHearthTile_N',armMap='MeseHearthTile_M')
    _ember_maps()
    finish('MeseEmber',0xffffff,1.,0.,(.16,.16),colorMap='MeseEmberB_C',normalMap='MeseEmberB_N',
           armMap='MeseEmberB_M',glow=[2.4,2.4,2.4],litWeave=True)
    clone('MeseAshBed','Ash',[.86,.86,.87],rough=1.05)
    # Limewash over plaster, tinted like the room's own walls (ShopPlaster)
    # and a little fresher, its render texture at 2.4 m instead of 5.8 m.
    clone('MeseHoodLime','ShopPlaster',[.95,.85,.68],rough=1.07,weathered=True,metres=[2.4,2.4])
    # Real bark: the CC0 Poly Haven pine_tree_01 scan already in the project.
    finish('MeseLogBark',[.92,.86,.8],1.,0.,(.79,.9),colorMap='Bark_C',normalMap='Bark_N',armMap='Bark_M')
    _endgrain_maps()
    finish('MeseEndGrain',0xffffff,1.,0.,(1.,1.),colorMap='MeseEndGrainC_C',
           normalMap='MeseEndGrainC_N',armMap='MeseEndGrainC_M')
    clone('MeseTwig','Wood',[1.08,.94,.8],rough=.96)
    clone('MeseStraw','Wood',[2.25,1.86,1.02],rough=.82)
    # A soft translucent envelope around each opaque flame core. Bakery only;
    # the shared Tongue recipe is unchanged and still draws the cores.
    finish('MeseFlameHalo',0x341706,.832,fire=2,both=True,thin=True,opacity=.32)


# ------------------------------------------------------- shared fields
def rho(x,y):
    A,B,yc,P,s,H=DOME
    return (abs(x/A)**P+abs((y-yc)/B)**P)**(1./P)
def vault(x,y):
    """Height of the inner dome surface above the hearth (oven frame)."""
    A,B,yc,P,s,H=DOME
    r=rho(x,y)
    if y>WALL[1] or r>=1.:return s
    return s+(H-s)*sqrt(max(0.,1.-r*r))
def bed(x,y):
    """Raked ash and ember bed above the hearth (oven frame). It stays inside
    the ember regions that breeze.furnace also uses."""
    back=_s((-1.17-y)/.24)*(.046+.03*_s((x+.25)/1.2))*_s((1.2-abs(x))/.12)
    side=_s((x-.68)/.3)*_s((-.62-y)/.16)*.058*_s((1.25-x)/.05)
    h=max(back,side)
    if h<=0.:return 0.
    return h*(1.+.13*sin(13.*x+5.*y)*cos(11.*y-3.*x))
def heat(x,y):
    """0 cold ash to 1 white-hot. The core is in the back right corner."""
    core=exp(-(((x-.78)/.55)**2+((y+1.28)/.32)**2))
    side=exp(-(((x-1.02)/.22)**2+((y+.98)/.3)**2))
    left=_s((x+.9)/1.3)
    return min(1.,.18+.72*max(core,.85*side)+.18*left*(.5+.5*sin(7.*x+9.*y)))
def plume(x,z):
    """Soot density on the oven front (oven frame x, height z): the smoke
    rolls out under the crown of the outer arch (z .77) and fans out as it
    climbs the face to the cornice and the hood. Round 2: wider and darker,
    so the fan reads past the voussoirs and the light from the mouth."""
    if z<.42:return 0.
    rise=max(0.,z-.55)
    width=.5+.7*rise
    core=exp(-(abs(x)/width)**2.)
    streak=.9+.07*sin(23.*x+2.7*sin(4.1*z))+.05*sin(57.*x-1.3*z)
    fade=_s((z-.42)/.3)*(1.-.3*_s((z-1.7)/1.1))
    return max(0.,min(1.,core*streak*fade))
def smoke_film(z):
    """A light general smoke film over the upper oven face."""
    return .1*_s((z-.45)/.35)
def sooty(c,s,warm=.012):
    """Darken a project-style vertex value c (as used by box(c=...)) by soot
    density s; s = 0 returns c itself, so a sooted face meets its neighbours."""
    v=c*max(0.,1.-.95*s)**2.2
    return raw(v*(1.+warm*s),v,v*(1.-warm*s))


# ------------------------------------------------------- geometry helpers
def _triangles(outline,step,holes=(),aligned=False):
    """2D triangles covering a polygon, cut on a square grid of `step`.
    aligned: cut on the global grid (multiples of step), so polygons that
    share an edge get the same vertices along it (round 3, sill stains)."""
    poly=Polygon(outline,[list(h) for h in holes]).buffer(0)
    u0,v0,u1,v1=poly.bounds
    if aligned:
        u0,v0=floor(u0/step)*step,floor(v0/step)*step
        nu=max(1,int(ceil((u1-u0)/step-1e-9)));nv=max(1,int(ceil((v1-v0)/step-1e-9)))
        u1,v1=u0+nu*step,v0+nv*step
    else:
        nu=max(1,int(ceil((u1-u0)/step)));nv=max(1,int(ceil((v1-v0)/step)))
    for i in range(nu):
        for j in range(nv):
            box_=cell(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv,u0+(u1-u0)*(i+1)/nu,v0+(v1-v0)*(j+1)/nv)
            piece=poly.intersection(box_)
            if piece.is_empty:continue
            for g in getattr(piece,'geoms',[piece]):
                if g.geom_type!='Polygon' or g.area<1e-9:continue
                ring=[(float(a),float(b)) for a,b in list(g.exterior.coords)[:-1]]
                if len(ring)<3:continue
                for tri in triangulate(tuple(ring)):
                    yield [ring[k] for k in tri]
def sheet_lean(f,mat,outline,place_,want,colour,uv=None,step=.05):
    """As sheet, through an arbitrary placement (u, v) -> 3D point."""
    for q in _triangles(outline,step):
        pts=[place_(*k) for k in q]
        nrm=cross(minus(pts[1],pts[0]),minus(pts[2],pts[0]))
        if dot(nrm,want)<0:q=q[::-1];pts=pts[::-1]
        f.face(mat,pts,c=[colour(*k) for k in q],uv=None if uv is None else [uv(*k) for k in q])
def sheet(f,mat,outline,colour,step=.05,plane='y',at=0.,facing=1.,uv=None,holes=(),aligned=False):
    """Fill a planar polygon with small triangles so vertex colour can carry
    soot. plane 'y': points (u, at, v), normal (0, facing, 0); plane 'z':
    points (u, v, at), normal (0, 0, facing). uv None keeps planar mapping."""
    want=(0.,facing,0.) if plane=='y' else (0.,0.,facing)
    def lift(u,v):return (u,at,v) if plane=='y' else (u,v,at)
    for q in _triangles(outline,step,holes,aligned):
        pts=[lift(*k) for k in q]
        nrm=cross(minus(pts[1],pts[0]),minus(pts[2],pts[0]))
        if dot(nrm,want)<0:q=q[::-1];pts=pts[::-1]
        f.face(mat,pts,c=[colour(*k) for k in q],uv=None if uv is None else [uv(*k) for k in q])
def quad(f,mat,pts,c,want,uv=None,normal=None):
    """Emit a quad facing `want`; reverses the corner order if needed."""
    nrm=cross(minus(pts[1],pts[0]),minus(pts[2],pts[0]))
    if dot(nrm,want)<0:
        pts=pts[::-1]
        if isinstance(c,list):c=c[::-1]
        if uv:uv=uv[::-1]
        if normal:normal=normal[::-1]
    f.face(mat,pts,c=c,uv=uv,normal=normal)
def hexa(f,mat,P,c):
    """Six faces of a hexahedron. P: 8 corners, bottom 0-3 then top 4-7, both
    counter-clockwise seen from above."""
    centre=tuple(sum(p[i] for p in P)/8. for i in range(3))
    for ids in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        pts=[P[i] for i in ids]
        mid=tuple(sum(p[i] for p in pts)/4. for i in range(3))
        quad(f,mat,pts,c,minus(mid,centre))
class Lean:
    """A local frame tilted about its x axis, for objects resting against a
    wall. pt(u, v, w): u along x, v across, w up the tilted face."""
    def __init__(self,origin,yaw,tilt):
        self.o=origin;a=radians(yaw);t=radians(tilt)
        self.ex=(cos(a),sin(a),0.)
        up=(-sin(a)*sin(t),cos(a)*sin(t),cos(t))
        self.ez=up
        self.ey=cross(up,self.ex)
    def pt(self,u,v,w):
        return tuple(self.o[i]+u*self.ex[i]+v*self.ey[i]+w*self.ez[i] for i in range(3))
def segment(n,w,spring,crown):
    """Segmental arch of half width w from the springing to the crown."""
    rise=crown-spring
    R=(w*w+rise*rise)/(2.*rise);zc=crown-R
    a0=pi-acos(w/R);a1=acos(w/R)
    return [(R*cos(a0+(a1-a0)*i/n),zc+R*sin(a0+(a1-a0)*i/n)) for i in range(n+1)]


# ----------------------------------------------------------------- the oven
def oven(a,b):
    """The Mese oven. Replaces bread_oven(a, b) for this bakery only. The base
    and log store repeat bread_oven's calls in order, so the stacked billets
    keep their places; everything after them is new."""
    x0,y0,h=OVEN
    f=a.sub(x0,y0);g=b.sub(x0,y0)
    W=3.376;r=.807
    p=f.sub(0,-.758)
    g.box('Collision',0,-.768,-.04,W,1.999,2.566)
    g.box('Collision',0,.326,-.053,W+.068,.416,.963)
    p.box('Rubble',0,0,-.146,W+.099,1.949,.268,.024,c=.642,chip=1.04)
    p.box('MeseOvenSoot',0,-.422,.073,W-.067,1.047,.718,.019,c=.317)
    for s in [-1,1]:
        p.box('MeseOvenBrick',s*1.208,0,.047,.96,1.91,.766,c=.632)
        # Package 2a: the base's own stone (was the flecked Limestone).
        p.box('MeseOvenStone',s*1.23,.891,.113,.881,.247,.656,.029,c=.743,chip=1.272)
    f.spandrel('Rubble',0,-.207,.371,.772,.821,.811,24,.611,rise=.254)
    # Fix: the arch over the log store no longer runs out through the base.
    # Its face sits 6 mm behind the stone jambs, which hide the springers.
    f.voussoirs('MeseArchPale',0,.13775,.367,.759,.2145,.139,19,'ArchBrick',5,.766,.256)
    for j in range(4):
        for k in range(7-j):
            u=(k-(6-j)*.5)*.165
            billet(f,u,-.244+f.rng.uniform(-.087,.091),.176+.111*j,.681,f.rng.uniform(.067,.089),f.rng.uniform(83,96))
    p.slab('MeseOvenStone',0,.109,h-.078,W+.108,2.369,.101,.014,c=(96,86,72))
    sill(f.sub(z=h))
    f.slab('MeseOvenSoot',0,-.921,h-.026,3.267,1.687,.102,.008,c=.3)
    m=f.sub(z=h)
    hearth(m)
    # Smoke chamber under the frozen outer arch. Sides, soffit and voussoirs
    # are blackened, most strongly under the crown where the smoke leaves.
    for s in (-1,1):
        m.box('MeseOvenBrick',1.489*s,-.887,-.038,.393,1.767,.616,.016,c=.524,chip=1.079)
        m.box('MeseOvenSoot',1.234*s,-.132,-.008,.866,.424,.576,.012,c=.12,chip=1.154)
        m.box('Mortar',s*(r+.086),.081,-.007,.201,.248,.364,.004,c=.12)
        for j in range(4):
            m.box('ArchBrick',s*(r+.106),.163,j*.083,.199,.217,.079,.006,c=.704-.051*j,chip=1.082)
        for j in range(3):
            m.box('Limestone' if j==1 else 'MeseOvenPale',s*1.366,.046,.201*j,.657,.172,.194,.019,c=.646,chip=1.137)
    m.arch('Mortar',0,-.089,.321,r,.446,.278,.012,31,rise=.449)
    front=[(.843*cos(i*pi/32),.324+.476*sin(i*pi/32)) for i in range(33)]+[(-.843,1.294),(.843,1.294)]
    m.profile('MeseOvenBrick',front,-.121,.43,.548,ends=False)
    loop=front if signedsweep(front)>0 else front[::-1]
    for t in triangulate(tuple(tuple(q) for q in loop)):
        m.face('MeseOvenBrick',[(loop[i][0],-.336,loop[i][1]) for i in t],.548)
    # The face above the arch, carried out to meet the side faces in one
    # plane (y .094) so the bond runs on without a step; sooted in a fan.
    edge=.8525
    face=[(edge,.324)]+front[:33]+[(-edge,.324),(-edge,1.294),(edge,1.294)]
    sheet(m,'MeseOvenBrick',face,lambda x,z:sooty(.548,max(smoke_film(z),plume(x,z))),.045,'y',.094)
    voussoir_ring(m,r)
    for k in range(5):
        a0=k*36.;mid=radians(a0+18.)
        x,z=(r+.23)*cos(mid),.329+.7*sin(mid)
        m.arch('Mortar',0,.127,.329,r+.209,.183,.043,.733*(1.-.92*plume(x,z))**2.2,6,a0,36.,rise=.66)
    for s in [-1,1]:
        # Side blocks beside the arch: the front face is re-laid with soot,
        # flush with the face above the arch.
        m.box('MeseOvenBrick',s*1.261,-.206,.506,.851,.6,.791,.017,c=.536,omit=(7,))
        x0_,x1_=sorted((s*edge,s*(1.261+.4255-.017)))
        sheet(m,'MeseOvenBrick',[(x0_,.523),(x1_,.523),(x1_,1.28),(x0_,1.28)],
              lambda x,z:sooty(.548,max(smoke_film(z),plume(x,z))),.05,'y',.094)
        m.box('Rubble',s*1.506,-.886,.489,.359,1.724,.818,c=.517)
        m.box('Bedrock',s*1.347,.038,.57,.688,.309,.119,.013,c=.711)
    m.box('MeseOvenBrick',0,-.883,1.162,3.369,1.749,.186,.027,c=.661)
    m.box('Bedrock',0,-.833,1.288,3.581,2.067,.142,.021,c=.713,chip=1.316)
    m.box('Limestone',0,-.831,1.417,3.438,1.97,.064,.009,c=.724)
    # Soot over the cornice: a skin 6 mm proud, same stone and planar UVs.
    sheet(m,'Bedrock',[(-1.2,1.302),(1.2,1.302),(1.2,1.416),(-1.2,1.416)],
          lambda x,z:sooty(.713,plume(x,z)*_s((1.2-abs(x))/.4)),.06,'y',.2065)
    sheet(m,'Limestone',[(-1.15,1.423),(1.15,1.423),(1.15,1.475),(-1.15,1.475)],
          lambda x,z:sooty(.724,plume(x,z)*_s((1.15-abs(x))/.4)),.06,'y',.1605)
    # The dome and its front wall with the bread mouth.
    e=m.sub(mesh=Piece('MeseOvenHeart',df=False,cast=False))
    dome(m)
    m.box('MeseOvenBrick',0,-1.709,-.069,3.061,.117,1.356,c=.5)
    ash_bed(m)
    embers(e)
    for j in range(4):
        x=-.681-.296*(j%2);y=-.95+.37*(j//2)+.048*cos(j)
        m.instance('BreadBatch'+str(3-j%2),x,y,.001,23*j,.933,24.)
    # bread_oven's two lights with their radius and colour temperature. They
    # cast no shadows, so they are kept away from the smoke-chamber floor.
    # Round 3: the fire light hangs low over the hot core of the embers at
    # the back right; the mouth light, at half its lumens, hangs under the
    # dome behind the inner-mouth wall and lights the loaves' side. The
    # floor in front of the inner mouth is now lit through the mouth only.
    lamp(m.pt(.82,-1.22,.32),'Oil',37,217,1820)
    lamp(m.pt(-.15,-1.05,.42),'Oil',6.3,322,2110)
    # Hooks on the cornice front, as before.
    for s in [-1,1]:
        for j in range(2):
            u=s*(1.317+.203*j)
            m.rod('Iron',(u,.086,1.379),(u,.331,1.379),.019,n=9)
            m.rod('Iron',(u,.331,1.379),(u,.319,1.441),.016,n=9)
    hood(m)
    # The flue carries on, hidden, through the solid upper storey to the
    # roof vent (shop z 3.67 to 7.79), ready for the loft of package 2.
    m.box('MeseOvenBrick',0,-.05,2.74,.62,.42,4.12,c=.45)
    vent(m)
    e.mesh.save()
    a.mesh.flush()


def billet(f,x,y,z,length,r,theta=0.):
    """Split log in the store: real bark and sawn end grain. Draws exactly
    the five random numbers of bakehouse.splitwood, in the same order."""
    p=f.sub(x,y,z,theta)
    c=p.rng.uniform(.591,.891)
    n=11
    p.rod('MeseLogBark',(-length*.5,.0,0.),(length*.5,.0,0.),r,c,n=n,end=.908)
    key=int(abs(x*1000+y*731+z*977))
    q=key%4;turn=(key%360)*pi/180.
    for s in (-1,1):
        rc=r*(.886 if s<0 else .799)
        u0=(length*.5+.003)*s
        p.rod('MeseLogBark',(length*.491*s,.0,0.),(u0,.0,0.),rc,c*.8,n=n)
        ring=[]
        for i in range(n):
            t=tau*i/n
            ring.append(((u0+.0006*s,rc*cos(t),rc*sin(t)),(.25+.5*(q%2)+.215*cos(t+turn),.25+.5*(q//2)+.215*sin(t+turn))))
        pts=[k[0] for k in ring];uv=[k[1] for k in ring]
        # Weathered sawn ends: tan, never the white of a fresh cut.
        t=.5+.16*(c-.591)/.3
        quad_poly(p,'MeseEndGrain',pts,uv,(s,0.,0.),rgba(t,t*.96,t*.9))
        # Round 3: one fine, short seasoning check per end instead of two
        # thick black rods from the pith; both random numbers are still
        # drawn, so the generator keeps its sequence.
        for j in range(2):
            a=p.rng.uniform(-pi,pi)
            if j:continue
            p.rod('MeseLogBark',((length*.5+.004)*s,.22*r*sin(a),.22*r*cos(a)),((length*.5+.004)*s,.62*r*sin(a),.62*r*cos(a)),r*.011,.45,5)
def quad_poly(f,mat,pts,uv,want,c):
    """Convex polygon as a fan, oriented towards `want`."""
    centre=tuple(sum(p[i] for p in pts)/len(pts) for i in range(3))
    cuv=tuple(sum(t[i] for t in uv)/len(uv) for i in range(2))
    for i in range(len(pts)):
        j=(i+1)%len(pts)
        tri=[centre,pts[i],pts[j]];tuv=[cuv,uv[i],uv[j]]
        nrm=cross(minus(tri[1],tri[0]),minus(tri[2],tri[0]))
        if dot(nrm,want)<0:tri=tri[::-1];tuv=tuv[::-1]
        f.face(mat,tri,c=c,uv=tuv)


def sill(f):
    """The apron as three sills of reused grey marble instead of six loose
    slabs: top at -.004 (frozen), worn by the peel, scorched black where the
    hot ash is raked out over the lip, ash fanning out from the mouth and
    flour spilt along the front edge. Round 2: greyer stone, three blocks
    with joints, stone grain at about 0.75 m, stronger stains.
    Round 3: the stains were noise sampled on 5 cm vertex cells and read as
    smears. The scorched lip, with five tongues where hot ash was dragged
    over it, and three flour spills are now polygons with ragged outlines,
    cut out of the stone top on one shared grid, so their edges stay crisp;
    only the ash fan stays a soft gradient."""
    from shapely.geometry import Point
    from shapely.ops import unary_union
    def parts(g):
        for k in getattr(g,'geoms',[g]):
            if k.geom_type=='Polygon' and k.area>1e-7:yield k
            elif hasattr(k,'geoms'):yield from parts(k)
    rng=random.Random(seedfor('MeseOvenSill'))
    top=-.004;depth=.081;y0,y1=-.094,.528
    T=.75
    spots=random.Random(seedfor('MeseOvenSillSpots'))
    def edge(x):
        e=.055+.026*sin(8.3*x+.7)+.014*sin(19.*x+1.9)+.008*sin(37.*x+.4)
        return y0-.05+(e-y0+.05)*_s((.97-abs(x))/.22)
    lip=Polygon([(-.98,y0-.05)]+[(x,edge(x)) for x in (-.97+.01*i for i in range(195))]+[(.98,y0-.05)]).buffer(0)
    burns=[]
    for k in range(5):
        bx,br=spots.uniform(-.75,.75),spots.uniform(.02,.04)
        by,ph=edge(bx)+br*spots.uniform(.1,.6),spots.uniform(0,tau)
        def r_(a):return br*(1.+.15*sin(3.*a+ph)+.08*sin(5.*a+2.*ph)+.04*sin(11.*a+ph))
        burns.append(Polygon([(bx+r_(a)*cos(a),by+r_(a)*sin(a)) for a in (tau*i/40 for i in range(40))]).buffer(0))
    burn=unary_union(burns).difference(lip)
    def front(x,a,b):
        u=min(1.,max(0.,(x-a)/(b-a)))
        y=.405+.03*sin(7.9*x+1.1)+.016*sin(17.*x+.3)+.007*sin(41.*x)
        return y1+.05-(y1+.05-y)*sin(pi*u)**.35
    flour=unary_union([Polygon([(x,front(x,a,b)) for x in (a+(b-a)*i/int((b-a)/.01) for i in range(int((b-a)/.01)+1))]).buffer(0)
                       for a,b in ((-.62,-.2),(.02,.58),(.8,1.22))]).difference(lip).difference(burn)
    def ashfan(x,y):
        lobe=.04*sin(6.1*x+2.)+.022*sin(13.*x+1.)
        reach=.27-.15*(x/.95)**2+lobe
        return (.6+.22*sin(4.3*x+5.1*y)*cos(3.7*y-2.9*x))*_s((reach-y)/.06)*_s((.93-abs(x))/.15)
    for x0,x1 in ((-1.74,-.93),(-.924,.64),(.646,1.74)):
        ox,oy=rng.random(),rng.random();tone=rng.uniform(.9,1.06)
        def stone(x,y,tone=tone):
            track=.12*exp(-((x+.02)/.22)**2)*_s((y+.05)/.2)
            v=.5*tone*(1.-track)
            return mixc((v,v*.99,v*.965),(.35,.34,.32),min(1.,ashfan(x,y)))
        def base(x,y):return rgba(*stone(x,y))
        def scorch(x,y):
            # Black at the mouth, browner where it thins out.
            return rgba(*mixc((.045,.04,.036),(.13,.1,.08),min(1.,max(0.,.6*_s((y-y0)/.12)+.1*sin(23.*x)))))
        def burnt(x,y):return scorch(x,y)
        def floury(x,y,stone=stone):return rgba(*mixc(stone(x,y),(.93,.9,.84),.85))
        def colour(x,y):
            p_=Point(x,y)
            for region,fn in ((lip,scorch),(burn,burnt),(flour,floury)):
                if region.contains(p_):return fn(x,y)
            return base(x,y)
        def uv(x,y):return (x/T+ox,y/T+oy)
        b=.008
        inner=cell(x0+b,y0+b,x1-b,y1-b)
        rest=inner.difference(lip).difference(burn).difference(flour)
        for region,fn,step in ((inner.intersection(lip),scorch,.03),(inner.intersection(burn),burnt,.03),
                               (inner.intersection(flour),floury,.03),(rest,base,.03)):
            for g in parts(region):
                sheet(f,'Proconnesian',list(g.exterior.coords)[:-1],fn,step,'z',top,1.,uv,
                      [list(h.coords)[:-1] for h in g.interiors],True)
        rim=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        inner=[(x0+b,y0+b),(x1-b,y0+b),(x1-b,y1-b),(x0+b,y1-b)]
        # Edges: darker and warmer than the top, so the cool marble and the
        # daylight do not turn them into a pale blue strip.
        def darker(q):return (int(q[0]*.42),int(q[1]*.38),int(q[2]*.31),255)
        for i in range(4):
            j=(i+1)%4
            o0,o1=rim[i],rim[j];i0,i1=inner[i],inner[j]
            mid=((o0[0]+o1[0])*.5,(o0[1]+o1[1])*.5)
            want=(mid[0]-(x0+x1)*.5,mid[1]-(y0+y1)*.5,.6)
            pts=[(i0[0],i0[1],top),(i1[0],i1[1],top),(o1[0],o1[1],top-b),(o0[0],o0[1],top-b)]
            quad(f,'Proconnesian',pts,[colour(*i0),colour(*i1),darker(colour(*o1)),darker(colour(*o0))],want,
                 [uv(*i0),uv(*i1),uv(*o1),uv(*o0)])
            # The edges take the colour of the top they bound, darker.
            side=[(o0[0],o0[1],top-b),(o1[0],o1[1],top-b),(o1[0],o1[1],top-depth),(o0[0],o0[1],top-depth)]
            quad(f,'Proconnesian',side,[darker(colour(*o0)),darker(colour(*o1)),darker(colour(*o1)),darker(colour(*o0))],(want[0],want[1],0.),
                 [(o0[0]/T+o0[1]/T+ox,top/T),(o1[0]/T+o1[1]/T+ox,top/T),(o1[0]/T+o1[1]/T+ox,(top-depth)/T),(o0[0]/T+o0[1]/T+ox,(top-depth)/T)])


def hearth(m):
    """Thirty-five floor tiles at the frozen hearth level, ash-whitened, the
    swept centre showing more clay, scorch under the old fire."""
    rng=random.Random(seedfor('MeseOvenHearth'))
    # Round 2: darker fired clay, a stronger ash film where the embers were
    # raked, brown-black scorch along the fire's edge, a sooted front row in
    # the smoke chamber and flour dust where the loaves sit.
    clay=(.6,.35,.24);ashc=(.6,.585,.555);soot=(.1,.085,.075);meal=(.8,.76,.68)
    loaves=[(-.681-.296*(j%2),-.95+.37*(j//2)+.048*cos(j)) for j in range(4)]
    for j in range(5):
        for i in range(7):
            x=.373*(i-3);y=-.268-.325*j
            w,d,t=.369,.321,.033
            tint=rng.uniform(.88,1.06);ox,oy=rng.random(),rng.random()
            def colour(u,v,tint=tint):
                mott=sin(17.*u+11.*v)*cos(9.*v-4.*u)
                raked=max(_s((-1.08-v)/.22),_s((u-.5)/.25)*_s((-.52-v)/.2))
                swept=exp(-((u+.25)/.6)**2)*_s((v+1.12)/.25)*_s((-.45-v)/.12)
                film=min(1.,max(0.,.32+.62*raked-.26*swept+.14*mott))
                col=mixc(tuple(k*tint for k in clay),ashc,film)
                # Scorch: a ragged band at the edge of the ash, darkest by
                # the hot back right corner.
                edge=exp(-((raked-.45)/.2)**2)*(.55+.45*_s((u+.1)/.6))
                scorch=min(.85,.75*edge*(.75+.25*mott)+.5*_s((v+.36)/.08))
                col=mixc(col,soot,scorch)
                dust=max(exp(-((u-a_)**2+(v-b_)**2)/.018) for a_,b_ in loaves)
                return rgba(*mixc(col,meal,.55*dust*(1.-scorch)))
            def uv(u,v,ox=ox,oy=oy):return (u/.61+ox,v/.61+oy)
            b=.005
            x0,x1,y0,y1=x-w/2,x+w/2,y-d/2,y+d/2
            sheet(m,'MeseHearthTile',[(x0+b,y0+b),(x1-b,y0+b),(x1-b,y1-b),(x0+b,y1-b)],colour,.1,'z',0.,1.,uv)
            rim=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
            inner=[(x0+b,y0+b),(x1-b,y0+b),(x1-b,y1-b),(x0+b,y1-b)]
            for k in range(4):
                l=(k+1)%4
                o0,o1=rim[k],rim[l];i0,i1=inner[k],inner[l]
                want=((o0[0]+o1[0])*.5-x,(o0[1]+o1[1])*.5-y,.5)
                quad(m,'MeseHearthTile',[(i0[0],i0[1],0.),(i1[0],i1[1],0.),(o1[0],o1[1],-b),(o0[0],o0[1],-b)],
                     [colour(*i0),colour(*i1),colour(*o1),colour(*o0)],want,
                     [uv(*i0),uv(*i1),uv(*o1),uv(*o0)])
                quad(m,'MeseHearthTile',[(o0[0],o0[1],-b),(o1[0],o1[1],-b),(o1[0],o1[1],-t),(o0[0],o0[1],-t)],
                     rgba(.42,.3,.24),(want[0],want[1],0.))


def voussoir_ring(m,r):
    """The frozen outer arch, voussoir by voussoir (as mason.voussoirs), its
    crown blackened by the smoke that leaves under it."""
    n=27
    for i in range(n):
        piece='Bedrock' if (i-n//2)%7==0 else 'ArchBrick'
        thick=.206*(1.14 if i==n//2 else 1.)
        mid=radians((i+.5)*180/n)
        x,z=(r+.1)*cos(mid),.326+.55*sin(mid)
        d=.284+m.rng.uniform(-.01,.01)
        c=.692*m.rng.uniform(.79,1.08)*(1.-.95*plume(x,z))**2.2
        gap=.008
        m.arch(piece,0,.138,.326,r,d,thick,c,3,i*180/n+gap*90/(pi*r),180/n-gap*180/(pi*r),.448)


def dome(m):
    """Low brick dome over the baking floor, seen from inside, and the front
    wall that carries the bread mouth. Brick courses run horizontally."""
    A,B,yc,P,s,H=DOME
    yf,yb=WALL[1],WALL[0]
    mw,ms,mc=MOUTH
    def direction(t):
        c,sn=cos(t),sin(t)
        return (copysign(abs(c)**(2./P),c),copysign(abs(sn)**(2./P),sn))
    # Angles run from the front round to the front, so the texture seam lies
    # above the mouth where no camera can see it.
    edge=asin(((yf-yc)/B)**(P/2.))
    thetas=sorted(set([pi/2+tau*i/128 for i in range(129)]+[pi-edge,tau+edge]))
    ts=[sin(.5*pi*k/18) for k in range(19)]
    def soot(x,y,z):
        burn=exp(-(((x-.75)/.6)**2+((y+1.3)/.35)**2))*_s((.42-z)/.3)
        side=exp(-(((x-1.1)/.25)**2+((y+.95)/.35)**2))*_s((.36-z)/.25)
        clean=max(burn,.8*side)
        v=.2+.5*clean
        return rgba(v*1.05,v*.94,v*.88)
    def norm3(v):
        l=sqrt(sum(k*k for k in v))
        return tuple(k/l for k in v)
    rows=[]
    for t in thetas:
        ex,ey=direction(t)
        rm=min(1.,(yf-yc)/(B*ey)) if ey>1e-9 else 1.
        col=[]
        for k in ts:
            rr=k*rm
            x=A*ex*rr;y=yc+B*ey*rr
            z=s+(H-s)*sqrt(max(0.,1.-rr*rr))
            col.append((x,y,z))
        rows.append((col,rm,t))
    def uv(q,t):return ((t-pi/2)*.94*sqrt(max(0.,1.-((q[2]-s)/(H-s))**2) if q[2]>s else 1.)/4.52,-q[2]/4.52)
    for i in range(len(rows)-1):
        (c0,r0,t0),(c1,r1,t1)=rows[i],rows[i+1]
        for k in range(len(ts)-1):
            pts=[c0[k],c1[k],c1[k+1],c0[k+1]]
            ns=[]
            for x,y,z in pts:
                if rho(x,y)<.999:
                    r=max(1e-4,rho(x,y));kk=min(.9995,r)
                    dzdr=-(H-s)*kk/sqrt(1.-kk*kk)
                    dx=copysign(abs(x/A)**(P-1.)/A,x)*r**(1.-P)
                    dy=copysign(abs((y-yc)/B)**(P-1.)/B,y-yc)*r**(1.-P)
                    ns.append(norm3((dzdr*dx,dzdr*dy,-1.)))
                else:
                    ns.append(norm3((-x/A,-(y-yc)/B,-.05)))
            want=tuple(sum(q[j] for q in ns) for j in range(3))
            quad(m,'MeseOvenSoot',pts,[soot(*q) for q in pts],want,
                 [uv(q,t) for q,t in zip(pts,(t0,t1,t1,t0))],ns)
        # The low wall under the springing, wherever the plan edge is not the
        # front wall.
        if r0>=.9999 and r1>=.9999:
            a0=c0[-1];a1=c1[-1]
            pts=[(a0[0],a0[1],0.),(a1[0],a1[1],0.),(a1[0],a1[1],s),(a0[0],a0[1],s)]
            want=(-(a0[0]+a1[0])/A,-((a0[1]+a1[1])*.5-yc)/B,0.)
            quad(m,'MeseOvenSoot',pts,[soot(*q) for q in pts],want,
                 [uv(q,t) for q,t in zip(pts,(t0,t1,t1,t0))])
    # Dome-side face of the front wall: the plane section of the dome, with
    # the mouth cut from its foot.
    xe=A*(1.-((yf-yc)/B)**P)**(1./P)
    top=[(x,vault(x,yf-1e-6)) for x in np.linspace(xe,-xe,61)]
    arch=segment(16,mw,ms,mc)
    mouth=[(-mw,0.),(-mw,ms)]+arch[1:-1]+[(mw,ms),(mw,0.)]
    inner=[(xe,0.)]+top+[(-xe,0.)]+mouth
    def wall(x,z):
        lick=exp(-((x/.62)**2))*_s((z-.2)/.25)
        return rgba(*(.16+.18*(1.-lick),)*3)
    sheet(m,'MeseOvenSoot',inner,wall,.06,'y',yf,-1.)
    # Smoke-chamber face, seen from the room through the outer arch: black
    # above the mouth where the smoke leaves, browner low down at the sides.
    face=[(.86,0.),(.86,1.25),(-.86,1.25),(-.86,0.)]+mouth
    def chamber(x,z):
        blk=exp(-(x/.6)**2)*_s((z-mc+.14)/.2)
        rim=exp(-((abs(x)-mw)/.07)**2)*_s((ms+.06-z)/.2)
        v=.62*(1.-.9*blk)*(1.-.4*rim)
        return rgba(v*1.04,v*.95,v*.88)
    sheet(m,'MeseOvenSoot',face,chamber,.05,'y',yb,1.)
    # The mouth through the wall.
    for i in range(len(mouth)-1):
        (u0,v0),(u1,v1)=mouth[i],mouth[i+1]
        mid=((u0+u1)*.5,(v0+v1)*.5)
        want=(-mid[0],0.,(ms-.3)-mid[1]) if mid[1]>ms+1e-4 else (-mid[0],0.,0.)
        pts=[(u0,yb,v0),(u1,yb,v1),(u1,yf,v1),(u0,yf,v0)]
        quad(m,'MeseOvenSoot',pts,[rgba(.3,.26,.23)]*4,want)


def ash_bed(m):
    """Grey-white ash raked to the back and the right-hand side."""
    step=.035
    xs=np.arange(-1.26,1.3001,step);ys=np.arange(-1.66,-.6,step)
    H=np.array([[bed(x,y) for x in xs] for y in ys])
    for j in range(len(ys)-1):
        for i in range(len(xs)-1):
            hs=[H[j,i],H[j,i+1],H[j+1,i+1],H[j+1,i]]
            if max(hs)<.002:continue
            corners=[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])]
            if min(rho(x,y) for x,y in corners)>1.:continue
            pts=[(x,y,.0045+hh) for (x,y),hh in zip(corners,hs)]
            col=[]
            for (x,y),hh in zip(corners,hs):
                v=.64+.07*sin(23.*x+17.*y)*cos(19.*y-7.*x)-.34*heat(x,y)*_s(hh/.03)
                col.append(rgba(v,v*.98,v*.95))
            quad(m,'MeseAshBed',pts,col,(0.,0.,1.),[(x/2.54,y/2.54) for x,y in corners])


def chunk(e,x,y,z,r,colour,rng,flat=.62):
    """One irregular ember: a jittered octahedral sphere, flattened."""
    verts=[(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    faces=[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)]
    for _ in range(1):
        cache={};new=[]
        def mid(i,j):
            key=(min(i,j),max(i,j))
            if key not in cache:
                v=unit(tuple((verts[i][k]+verts[j][k])*.5 for k in range(3)))
                verts.append(v);cache[key]=len(verts)-1
            return cache[key]
        for a_,b_,c_ in faces:
            ab,bc,ca=mid(a_,b_),mid(b_,c_),mid(c_,a_)
            new+=[(a_,ab,ca),(ab,b_,bc),(ca,bc,c_),(ab,bc,ca)]
        faces=new
    scale=[r*rng.uniform(.72,1.25) for _ in verts]
    turn=rng.uniform(0,tau)
    P=[]
    for (vx,vy,vz),k in zip(verts,scale):
        u,v=rot(vx,vy,degrees(turn))
        P.append((x+u*k,y+v*k,z+vz*k*flat))
    for a_,b_,c_ in faces:
        tri=[P[a_],P[b_],P[c_]]
        nrm=cross(minus(tri[1],tri[0]),minus(tri[2],tri[0]))
        outward=minus(tuple(sum(q[i] for q in tri)/3 for i in range(3)),(x,y,z))
        if dot(nrm,outward)<0:tri=tri[::-1]
        cols=[colour(q[2]-z) for q in tri]
        e.face('MeseEmber',tri,c=cols)
def ember_colour(hot,rng):
    """Glow factor of an ember (black, dull red, orange, yellow-orange)."""
    hot=max(0.,min(1.,hot+rng.uniform(-.18,.14)))
    # Round 2: more coals have gone black on top.
    if hot<.22:return (.05,.045,.04)
    if hot<.45:
        t=(hot-.12)/.33;return mixc((.3,.055,.022),(.78,.2,.05),t)
    t=(hot-.45)/.55;return mixc((.78,.2,.05),(1.,.6,.24),t)
def embers(e):
    """A raked heap of coals on the ash: hot in the back right corner and
    along the right side, dull towards the loaves. Kept to the shared ember
    regions (back y -1.529..-1.19, side x .71..1.244)."""
    rng=random.Random(seedfor('MeseOvenEmbers'))
    placed=0
    while placed<420:
        if rng.random()<.6:
            x=rng.uniform(-1.12,1.15);y=rng.uniform(-1.51,-1.21)
            if x<-.3 and rng.random()<.5:continue
        else:
            x=rng.uniform(.73,1.22);y=rng.uniform(-1.27,-.68)
        if rho(x,y)>.93:continue
        hot=heat(x,y)
        z=.004+bed(x,y)+rng.uniform(0.,.022)*_s(hot/.5)
        base=ember_colour(hot,rng)
        # A few larger glowing coals at the hot core.
        r=rng.uniform(.02,.05)*(1.4 if hot>.72 else 1.)
        def colour(dz,base=base,r=r):
            k=.55+.45*_s(.5-dz/(r*.62))
            return rgba(*(c*k for c in base))
        chunk(e,x,y,z,r,colour,rng,.55)
        placed+=1
    # Half-burnt billets pushed into the corner, their ends still alight.
    for j,(x,y,t,l) in enumerate([(.86,-1.33,8.,.52),(1.02,-1.06,81.,.46),(.48,-1.4,-5.,.41),(.96,-.82,96.,.33)]):
        z=bed(x,y)+.035
        f=e.sub(x,y,z,t)
        n=9;R=.034+.008*(j%2)
        for i in range(n):
            a0=tau*i/n;a1=tau*(i+1)/n
            for kk in range(4):
                u0=-l/2+l*kk/4;u1=-l/2+l*(kk+1)/4
                pts=[(u0,R*cos(a0),R*sin(a0)),(u0,R*cos(a1),R*sin(a1)),(u1,R*cos(a1)*.93,R*sin(a1)*.93),(u1,R*cos(a0)*.93,R*sin(a0)*.93)]
                def glowing(u,z_):
                    hot=_s((abs(u)-l*.32)/(l*.18))*.8+.1*_s(-z_/R)
                    return rgba(*ember_colour(.25+hot,random.Random(int(u*1e4)+j)))
                cols=[glowing(p_[0],p_[2]) for p_ in pts]
                quad(f,'MeseEmber',pts,cols,(0.,cos((a0+a1)/2),sin((a0+a1)/2)),[(p_[0]/.16,(a0+a1)/2) for p_ in pts])
            for s_ in (-1,1):
                u=l/2*s_
                ring=[(u,R*cos(tau*q/n)*(.93 if s_>0 else 1.),R*sin(tau*q/n)*(.93 if s_>0 else 1.)) for q in range(n)]
                quad_poly(f,'MeseEmber',ring,[(.5+.4*cos(tau*q/n),.5+.4*sin(tau*q/n)) for q in range(n)],(s_,0.,0.),rgba(1.,.62,.3))


def tongue(p,i,x,y,tall,w,turn):
    """One small soft flame for breeze.furnace, from that function's own five
    random numbers. Only the back right of the back strip and the inner part
    of the side strip burn, so the bread keeps away from the fire; every
    tongue stays inside the ember regions and under the dome."""
    right=i<24
    if right and y>-.7:return
    if not right and x<-.2:return
    base=bed(x,y)+.012
    height=tall*.6
    room=vault(x,y)-.1-base
    height=min(height,room)
    if height<.035:return
    # Slim licking tongues, two to four times as tall as they are wide.
    w=.42*w+.008
    rng=random.Random(9113+i)
    rows=[(0,.3),(.08,.86),(.2,1.),(.36,.86),(.52,.64),(.68,.42),(.82,.24),(.93,.1),(1.,.01)]
    def shell(mat,scale,lift,hot):
        last=None;n=10
        for t,radius in rows:
            row=[]
            for j in range(n):
                a=j/n*tau
                rr=w*radius*scale
                u=x+rr*cos(a)+t*.03*cos(4*t+turn)
                v=y+.72*rr*sin(a)-.035*t+.02*t*sin(7*t+turn)
                z=base+t*height*lift
                row.append(((u,v,z),shade(hot(t),.0021,min(1.,t*.55))))
            if last:
                for j in range(n):
                    pos,col=zip(last[j-1],last[j],row[j],row[j-1])
                    p.face(mat,pos,c=list(col))
            last=row
    # Vertex values are stored so the fire shader sees value**(1/2.2). Kept
    # low (root about .36) so the shader's orange does not burn out to white
    # under the night exposure; the tip is deep red.
    tone=rng.uniform(.88,1.)
    shell('Tongue',.62,1.,lambda t:(.36*tone*(1.-t*.65)**1.2)**2.2)
    # The halo is translucent: keep its tip glowing red, never dark.
    shell('MeseFlameHalo',1.,1.12,lambda t:(.26*(1.-.4*t))**2.2)


# -------------------------------------------------------------- smoke hood
def hood(m):
    """Front smoke hood and flue (oven frame). Round 2: a plain, straight-
    sided canopy of limewashed plaster on the stone lintel and corbels: a
    low lip, then four flat, steep slopes narrowing to a thick square flue
    that rises into the ceiling. Soot gathers along the lip, where the
    smoke spills when the draught is slow, and climbs the front in streaks;
    inside it is black. Nothing in it comes below 2.41 m (shop)."""
    zb,zf,zt,ztop=1.481,1.541,2.15,2.8
    # Lip on the lintel; a steep canopy; a thick square flue that clears
    # the girder (oven y .241 up from 2.166) and rises into the ceiling.
    B=(-1.12,1.12,.03,.52)
    T=(-.46,.46,-.24,.2)
    t=.06
    def inset(r,d):return (r[0]+d,r[1]-d,r[2]+d,r[3]-d)
    def lime(x,y,z,n):
        # Round 3: fresher limewash; the soot keeps to the lip, a narrower
        # plume up the front and the streaks in it (was a broad grey fan).
        front=max(0.,n[1])
        mott=sin(9.*x+13.*z)*cos(11.*y-7.*z)+.5*sin(29.*x-17.*z+y)
        lip=_s((zf+.09-z)/.11)
        streak=.5+.5*sin(19.*x+1.7*sin(5.*z))*cos(7.*x-2.*z)
        rise=exp(-(abs(x)/(.24+.32*max(0.,z-zb)))**2)*(1.-.8*_s((z-zf)/.75))
        s=max(.025+.02*mott,.95*lip*(.5+.5*front),front*(.2+.6*streak*streak)*rise)
        return sooty(.95+.03*mott,min(1.,s))
    def black(x,y,z,n):return rgba(.06,.052,.047)
    def octo(r,d):
        """The rectangle r with its corners cut back by d: hand-plastered
        hips, not the sharp folds of sheet metal."""
        x0,x1,y0,y1=r
        return [(x1-d,y1),(x0+d,y1),(x0,y1-d),(x0,y0+d),(x0+d,y0),(x1-d,y0),(x1,y0+d),(x1,y1-d)]
    def ring(lo,zl,hi,zh,colour,out):
        """Flat facets between the outline lo at zl and hi at zh."""
        P=[(x,y,zl) for x,y in lo];Q=[(x,y,zh) for x,y in hi]
        cx=sum(x for x,y in lo+hi)/(2*len(lo));cy=sum(y for x,y in lo+hi)/(2*len(lo))
        for k in range(len(P)):
            l=(k+1)%len(P)
            a_,b_,c_,d_=P[k],P[l],Q[l],Q[k]
            mid=tuple(sum(q[i] for q in (a_,b_,c_,d_))/4. for i in range(3))
            want=(out*(mid[0]-cx),out*(mid[1]-cy),0.)
            facet(m,'MeseHoodLime' if out>0 else 'MeseOvenSoot',[a_,b_,c_,d_],colour,want)
    Bo,To=octo(B,.09),octo(T,.06)
    # Outer skin: lip, canopy, flue.
    ring(Bo,zb,Bo,zf,lime,1.)
    ring(Bo,zf,To,zt,lime,1.)
    ring(To,zt,To,ztop,lime,1.)
    # Inside: black, closed at the foot of the flue.
    Bi,Ti=octo(inset(B,t),.06),octo(inset(T,t*.7),.04)
    ring(Bi,zb,Bi,zf,black,-1.)
    ring(Bi,zf,Ti,zt,black,-1.)
    quad_poly(m,'MeseOvenSoot',[(x,y,zt) for x,y in Ti],[(x,y) for x,y in Ti],(0.,0.,-1.),rgba(.05,.045,.04))
    # The lip: the underside of the plaster between the skins, sooted.
    for k in range(8):
        l=(k+1)%8
        quad(m,'MeseHoodLime',[(Bo[k][0],Bo[k][1],zb),(Bo[l][0],Bo[l][1],zb),(Bi[l][0],Bi[l][1],zb),(Bi[k][0],Bi[k][1],zb)],
             sooty(.93,.95),(0.,0.,-1.))
    # Stone lintel on two corbels carries the front of the hood.
    m.box('Bedrock',0,.5,1.355,2.34,.12,.126,.012,c=.69)
    sheet(m,'Bedrock',[(-1.157,1.367),(1.157,1.367),(1.157,1.469),(-1.157,1.469)],
          lambda x,z:sooty(.69,min(1.,.35+plume(x,z+.15))*_s((1.15-abs(x))/.5)),.06,'y',.566)
    for s in (-1,1):
        # Stepped corbels set into the oven face (front at y .094).
        q=m.sub(s*1.09,.32,1.24)
        q.box('Bedrock',0,0,0,.15,.48,.115,.01,c=.7)
        q.box('Bedrock',0,-.06,-.07,.15,.36,.07,.008,c=.68)
def facet(m,mat,P,colour,want,step=.08):
    """A flat quad P (corners in order: two at the foot, then the two above),
    split into cells about `step` wide so vertex colour can carry soot; a
    flat normal facing `want`; UVs laid flat on it at the material's scale."""
    a_,b_,c_,d_=P
    n=unit(cross(minus(b_,a_),minus(d_,a_)))
    if dot(n,want)<0:n=tuple(-k for k in n)
    e1=unit(minus(b_,a_));e2=unit(cross(n,e1))
    tile=matfactors(mat)[0]
    def uv(p):
        q=minus(p,a_);return (dot(q,e1)/tile,dot(q,e2)/tile)
    def at(s,t_):
        lo=tuple(a_[i]+(b_[i]-a_[i])*s for i in range(3));hi=tuple(d_[i]+(c_[i]-d_[i])*s for i in range(3))
        return tuple(lo[i]+(hi[i]-lo[i])*t_ for i in range(3))
    nu=max(1,int(ceil(max(dist(a_,b_),dist(d_,c_))/step)));nv=max(1,int(ceil(max(dist(a_,d_),dist(b_,c_))/step)))
    for i in range(nu):
        for j in range(nv):
            pts=[at(i/nu,j/nv),at((i+1)/nu,j/nv),at((i+1)/nu,(j+1)/nv),at(i/nu,(j+1)/nv)]
            quad(m,mat,pts,[colour(*p,n) for p in pts],n,[uv(p) for p in pts],[n]*4)


def vent(m):
    """The flue ends in a short brick vent on the back slope of the roof,
    capped by a stone slab on four piers. No chimney pot."""
    # Roof plane from dwellings.roof for this lot (hip, pitch .3045).
    cy,cz,y,hh=-4.3585,7.371,4.6875,1.4273
    def roof_z(shop_y):return cz+hh*(y+(shop_y-cy))/y
    x0,y0,h=OVEN
    yc=-.05;wx,wy=.31,.21
    low=roof_z(y0+yc-wy)-.32-h
    top=8.80-h
    q=m.sub(0,yc,0)
    def brick(x,yy,z):
        s=_s((z-(top-.35))/.35)*.85+.5*exp(-((x)/.18)**2)*_s((z-(top-.6))/.6)*(1. if yy<0 else .4)
        return sooty(.74,min(1.,s))
    for k,(p0,p1,want) in enumerate([((-wx,wy),(wx,wy),(0,1,0)),((wx,wy),(wx,-wy),(1,0,0)),
                                     ((wx,-wy),(-wx,-wy),(0,-1,0)),((-wx,-wy),(-wx,wy),(-1,0,0))]):
        for i in range(4):
            for j in range(8):
                def P(ii,jj):
                    t=mixc(p0,p1,ii/4)
                    return (t[0],t[1],low+(top-low)*jj/8)
                pts=[P(i,j),P(i+1,j),P(i+1,j+1),P(i,j+1)]
                quad(q,'OldBrick',pts,[brick(*k_) for k_ in pts],want)
    q.box('MeseOvenSoot',0,0,top-.02,2*wx-.1,2*wy-.1,.021,c=.12)
    for sx,sy in product((-1,1),repeat=2):
        q.box('OldBrick',sx*(wx-.055),sy*(wy-.055),top,.11,.11,.15,.004,c=.4)
    q.box('Bedrock',0,0,top+.15,2*wx+.12,2*wy+.12,.06,.012,c=.62)
    sheet(q,'Bedrock',[(-wx-.06+.012,-wy-.06+.012),(wx+.06-.012,-wy-.06+.012),(wx+.06-.012,wy+.06-.012),(-wx-.06+.012,wy+.06-.012)],
          lambda u,v:sooty(.62,.55+.3*exp(-((u)/.2)**2)),.08,'z',top+.15-.0055,-1.)
    for s in (-1,1):
        q.rod('RoofClay',(-wx-.09,s*.07,top+.225),(wx+.09,s*.07,top+.225),.045,c=.66,n=9)


# ------------------------------------------------------ tools and fuel
def gear(a,b):
    """Oven tools at rest and the day's fuel (BakeryTables piece, shop frame).
    No new collision: everything stands inside the oven ledge and water
    stand collision, or leans slim against the oven, clear of the oven
    hand's strip, the peel's sweep, the chopping block and the counter."""
    rng=random.Random(seedfor('MeseOvenGear'))
    door(a,rng)
    swab(a,rng)
    rake(a,(-1.32,-6.31,0.),(-1.0,-6.3,1.86))
    # Under the ledge overhang (base front at y -6.15, ledge edge -5.879).
    ash_bin(a.sub(-.5,-5.995,0.),rng)
    kindling(a.sub(1.79,-5.97,0.),rng)
    straw(a,(2.2,-6.0,.0),0.,rng,.36)
    # The day's faggots under the water stand.
    for x0,x1,z in ((-3.25,-2.33,0.),(-2.26,-1.31,0.),(-2.86,-1.86,.22)):
        faggot(a,(x0,-7.64,z),(x1,-7.62,z),rng)
    straw(a,(-2.36,-7.62,.44),.0,rng,.42)
    a.mesh.flush()


def door(a,rng):
    """Oven door, iron-bound planks with a grip, leaning on the oven's left
    side. Sized to close the bread mouth from the smoke chamber."""
    L=Lean((-1.115,-6.96,0.),90.,-14.)
    hw,spring,crown,t=.53,.27,.46,.045
    arch=segment(10,hw,spring,crown)
    outline=[(-hw,0.),(hw,0.)]+arch[::-1]
    face=[(u,w) for u,w in outline]
    def charred(u,w):
        edge=min(w,hw-abs(u),.08)
        s=_s((.09-edge)/.09)
        v=.68-.5*s
        return rgba(v*1.02,v*.94,v*.86)
    # Front face (towards the room, vertical boards) and the charred back.
    for side,sgn in ((t*.5,1.),(-t*.5,-1.)):
        want=tuple(sgn*v for v in L.ey)
        def place_(u,w,side=side):return L.pt(u,side,w)
        sheet_lean(a,'Wood',face,place_,want,charred if sgn>0 else (lambda u,w:rgba(.12,.1,.09)),
                   lambda u,w:(u/.48+.31,w/1.81))
    for k in range(len(face)):
        l=(k+1)%len(face)
        (u0,w0),(u1,w1)=face[k],face[l]
        pts=[L.pt(u0,-t*.5,w0),L.pt(u1,-t*.5,w1),L.pt(u1,t*.5,w1),L.pt(u0,t*.5,w0)]
        mid=L.pt((u0+u1)*.5,0.,(w0+w1)*.5);cen=L.pt(0.,0.,.2)
        quad(a,'Wood',pts,rgba(.3,.24,.2),minus(mid,cen))
    for w in (.1,.33):
        span=hw-.03 if w<spring else .4
        P=[L.pt(u,v,ww) for u,v,ww in ((-span,t*.5,w-.02),(span,t*.5,w-.02),(span,t*.5+.006,w-.02),(-span,t*.5+.006,w-.02),
                                       (-span,t*.5,w+.02),(span,t*.5,w+.02),(span,t*.5+.006,w+.02),(-span,t*.5+.006,w+.02))]
        hexa(a,'Iron',[P[0],P[1],P[2],P[3],P[4],P[5],P[6],P[7]],.62)
    for k in range(9):
        t0=pi*k/9;t1=pi*(k+1)/9
        p0=L.pt(.09*cos(t0),t*.5+.045*sin(t0),.22);p1=L.pt(.09*cos(t1),t*.5+.045*sin(t1),.22)
        a.rod('Iron',p0,p1,.008,c=.55,n=6)
    for s in (-1,1):
        a.rod('Iron',L.pt(s*.09,t*.5,.22),L.pt(s*.09,t*.5+.01,.22),.012,c=.5,n=6)


def swab(a,rng):
    """Water pail and wet swab by the left of the mouth. The pail stands
    left of the ledge; the pole rests on the corner of the oven front."""
    f=a.sub(-1.31,-5.95,0.)
    f.lathe('Cedar',0,0,0,[(0,.118),(.02,.121),(.26,.134),(.272,.134),(.272,.124),(.035,.108)],18,c=.7)
    for z in (.05,.2):f.ring('Iron',0,0,z,.128+.05*z,.006,18,5,c=.5)
    f.drum('Liquid',0,0,.205,.115,.012,18,c=.62)
    bottom=(-1.30,-5.975,.3);top=(-1.0,-6.335,2.02)
    a.rod('PeelWood',bottom,top,.017,c=.7,n=10)
    d=unit(minus(top,bottom))
    hub=plus(bottom,times(d,.04))
    for k in range(14):
        ang=tau*k/14+rng.uniform(-.2,.2)
        end=(hub[0]+.075*cos(ang),hub[1]+.065*sin(ang),.13+rng.uniform(-.03,.04))
        g=rng.uniform(.36,.48)
        a.rod('Flax',hub,end,.011,c=rgba(g,g*.96,g*.9),n=5)


def rake(a,blade,top):
    """Iron ash rake: a flat blade on a rod, socketed into a wooden pole."""
    d=unit(minus(top,blade))
    neck=plus(blade,times(d,.55))
    a.rod('Iron',plus(blade,times(d,.04)),neck,.009,c=.5,n=7)
    a.rod('Wood',neck,top,.016,c=.62,n=9)
    a.rod('Iron',neck,plus(neck,times(d,.07)),.019,c=.45,n=9)
    # The blade stands on the floor, across the line of the oven's side.
    P=[(blade[0]+v,blade[1]+u,blade[2]+w+.004) for w in (0.,.085) for u,v in ((-.15,-.007),(.15,-.007),(.15,.007),(-.15,.007))]
    hexa(a,'Iron',P,.5)


def ash_bin(f,rng):
    """Clay basin of raked-out ash under the left of the ledge."""
    f.lathe('RustClay',0,0,0,[(0,.11),(.012,.124),(.14,.15),(.165,.153),(.168,.146),(.152,.137),(.02,.105)],20,c=.72)
    # Grey ash, darker than flour.
    f.lathe('MeseAshBed',0,0,0,[(.12,.139),(.135,.11),(.152,.06),(.157,.001)],18,c=.5,caps=False)
    for k in range(9):
        t=rng.uniform(0,tau);r=rng.uniform(0,.09)
        f.round('Coal',r*cos(t),r*sin(t),.148-.012*r/.09,rng.uniform(.008,.017),.012,6,c=rng.uniform(.3,.5))
    f.rod('Iron',(-.05,.02,.16),(.16,.12,.42),.008,c=.5,n=6)
    f.box('Iron',-.07,.01,.145,.09,.08,.006,.002,c=.5)


def kindling(f,rng):
    """Basket of kindling and chips under the right of the ledge."""
    # Package 3b: this shop's basket, drawn as far as the sticks in it, which
    # stood through the old one's foot.
    f.instance('MeseBasket0',0,0,.002,23.,.70,56.)
    for k in range(26):
        t=rng.uniform(0,tau);r=.78*rng.uniform(0,.13)
        x,y=r*cos(t),r*sin(t)
        lean=rng.uniform(0,tau);tilt=rng.uniform(.15,.5)
        length=rng.uniform(.18,.33)
        top=(x+length*sin(tilt)*cos(lean),y+length*sin(tilt)*sin(lean),.04+length*cos(tilt))
        top=(max(-.17,min(.17,top[0])),max(-.17,min(.17,top[1])),top[2])
        f.rod('Pine' if k%3 else 'MeseTwig',(x,y,.04),top,rng.uniform(.006,.014),c=rng.uniform(.55,.85),n=5)


def straw(a,centre,yaw,rng,length):
    """A tied bundle of straw for lighting the fire."""
    f=a.sub(*centre,yaw)
    for k in range(70):
        t=rng.uniform(0,tau);r=sqrt(rng.random())*.055
        y,z=r*cos(t),.058+r*sin(t)
        flare=rng.uniform(.02,.06)
        u0=-length*.5+rng.uniform(-.03,.03);u1=length*.5+rng.uniform(-.03,.03)
        mid=(0.,y*.55,.058+(z-.058)*.55)
        f.rod('MeseStraw',(u0,y*(1.+flare*6),z+flare*.2),mid,.0028,c=rng.uniform(.75,1.),n=4)
        f.rod('MeseStraw',mid,(u1,y*(1.+flare*6),z+flare*.2),.0028,c=rng.uniform(.75,1.),n=4)
    for s in (-.06,.06):
        for k in range(10):
            a0=tau*k/10;a1=tau*(k+1)/10
            f.rod('Rope',(s,.036*cos(a0),.058+.036*sin(a0)),(s,.036*cos(a1),.058+.036*sin(a1)),.004,c=.6,n=4)


def faggot(a,p0,p1,rng):
    """A bundle of brushwood or vine prunings tied with two withies."""
    d=minus(p1,p0);L=hypot(*d)
    yaw=degrees(atan2(d[1],d[0]))
    f=a.sub(p0[0],p0[1],p0[2],yaw)
    R=.105
    for k in range(56):
        t=rng.uniform(0,tau);r=sqrt(rng.random())
        ca,sa=cos(t),sin(t)
        def at(u,spread):
            return (u,ca*r*R*spread+rng.uniform(-.008,.008),R+sa*r*R*spread+rng.uniform(-.008,.008))
        u0=rng.uniform(-.05,.14);u1=L-rng.uniform(-.04,.16)
        # Tight at the two withies, splayed at the cut and the tips.
        knots=[at(u0,1.3),at(L*.27,.95),at(L*.5,1.04),at(L*.73,.95),at(u1,1.32)]
        rad=rng.uniform(.004,.012)
        col=rng.uniform(.55,.88)
        for q0,q1 in zip(knots,knots[1:]):
            f.rod('MeseTwig',q0,q1,rad,c=col,n=5)
            rad*=.9
        if k%5==0:
            b_=knots[3]
            tip=(b_[0]+rng.uniform(.12,.25),b_[1]*1.5+rng.uniform(-.05,.05),b_[2]+rng.uniform(0.,.06))
            f.rod('MeseTwig',b_,tip,rad*.5,c=col,n=4)
    for u in (L*.27,L*.73):
        for k in range(14):
            a0=tau*k/14;a1=tau*(k+1)/14
            f.rod('MeseTwig',(u,(R+.006)*cos(a0),R+(R+.006)*sin(a0)),(u+.004,(R+.006)*cos(a1),R+(R+.006)*sin(a1)),.007,c=.45,n=4)


# --------------------------------------------------------- review views
def views():
    """MeseOven: new review stops for the details the existing routes miss.
    The existing routes are not edited."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        d=hypot(v-y,u-x)
        pitch=degrees(atan2(hgt-1.695-z,d))
        angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseOven',[
        gaze('Mouth',1.05,-4.45,.66,-6.78,1.02,58),
        gaze('Hood',.05,-2.15,.7,-6.3,2.55,74),
        gaze('Gear',-1.95,-4.85,-1.1,-6.65,.55,72),
        gaze('Store',-1.45,-5.15,-2.3,-7.65,.25,72),
        gaze('MouthNight',1.05,-4.45,.66,-6.78,1.02,58,True),
        gaze('HoodNight',.05,-2.15,.7,-6.3,2.0,74,True)])
