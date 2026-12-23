"""Inside surfaces of the Bakery on the Mese, Constantinople about 1150.

Package 2a: walls, floor, piers and stone, ceiling, and two fixes. Shop-local
metres, +Y towards the Mese, floor top z = 0 (the shop frame of bakehouse.py).

Evidence. Tile, brick and stone floors are attested in Byzantine shops, and
one Sardis shop was "partly paved with stone slabs and terracotta tiles"
(Sardis Expedition, Byzantine shops; grade C), so the public front keeps
stone flags and the work zone behind the girder line gets square fired-clay
pavers of Byzantine brick size, whitened by ash at the oven. The walls were
lime-washed here (plastered walls at Tuzla and Kherson: grade B; the wash and
its stains D) with the red-ochre dado kept. Since 23 December 2026 the left, the
back and the right wall wear the grey, stained plaster of the game's first
version again, at the contributor's wish: a look of this game, no finding (D). The
wash stays in the code, one word away (mese_room_plaster.WALLS). The costly
cinnabar fillet becomes dark red ochre (no evidence for cinnabar in a shop; A5.7
of the phase 1 history report). Soot gathers over the oven, under the ceiling
and at the front openings where smoke leaves (grade D); on the plaster of the
walls only a thin veil of it, beside the chimney. The inner
piers are reused Proconnesian marble blocks, the city's common spolia; the
outer piers, corbels and oven base are a porous cream limestone of the kind
quarried west of the city (grade C/D).

Random numbers. bake_shell's own calls (flags, joists, girders, braces and
avenue.pier) still run in their places, routed through sink() into a frame
that shares the Bakehouse generator but discards the geometry, so every
draw they made is still made in the same order. New geometry is generated
through own(), whose generator is random.Random(seedfor(key)), so chip and
offset draws never touch the piece's sequence. No collision changes: the
shared pier helper still writes its collision boxes to the real frame.

Skins stand 6 mm proud of the faces they recolour, beyond the 4 mm depth
that joins.scan treats as coplanar, and use the same material and planar
mapping as the face behind wherever the two must meet.

Round 2 (after review). The old faces under the skins have vertices only at
their corners, so the baked occlusion (wearing.fit_floor) darkens them far
more than these finely cut skins; the review renders also use auto exposure.
So the stains are drawn much heavier: a black plume either side of the hood,
a smoke band under the ceiling, soot on the inside of the shop front, black
timber over the hood (in a dead-matt soot finish) against lighter, warmer
clean timber, a grease band clear of the dado, a darker trodden way across
the flags and grey-white ash on the pavers. The ceiling skin now sits under
the deck (it was 14 cm low and cut the joists to a third of their depth).
Pier blocks keep straight arrises with flat faces, chipped by notches, in a
finely banded Proconnesian marble.

Round 3 (after review). The skins on the inside of the shop front close
their seams (front()): the joists are cut out at their own section, the
lintel's underside has a skin, and the lintel skin reaches the ceiling skin;
the lintel is very dark sooted stone, no longer a flat black. The soot over
the lamps is darker and wider; the upper piers and imposts and the corbels
carry a light smoke film.
"""
from mason import *
from finishes import clone,noise,norm,writeimage
from bread import LOT,WIDTH,DEPTH
from street import streetFrame
from shapely.geometry import box as cell,Polygon
from mese_bakery import rgba,raw,quad,hexa,mixc,_s
import avenue
import mese_room_marble

W,D=WIDTH,DEPTH
WALL_X=W*.5-.4265      # inner faces of the side walls, shop x +-5.015
WALL_Y=-D+.4265        # inner face of the back wall, shop y -8.2125
FRONT=-.515            # back faces of the front piers
SPLIT=-3.16            # stone flags in front of the girder line, pavers behind
SKIN=.006
SOOTED_WALL=.3         # pigment of MeseSootLimewash against MeseLimewash
FLUE=(.699,-6.427)
LAMPS=((-2.54,-3.62),(2.773,-3.133),(-.71,-4.7))
# The front: pier centres, and each arch as (centre x, radius, crown z of
# the intrados), as bake_shell builds them.
PIERS=(-W*.5+.283,-1.409,1.653,W*.5-.283)
ARCHES=tuple((.5*(p+q),.5*(q-p)-.177,2.279+(.792 if j==1 else .661))
             for j,(p,q) in enumerate(zip(PIERS,PIERS[1:])))
# Window openings: left wall (centre y, width, head), back wall (centre x, ...).
LEFT_WINDOWS=((-5.1105,1.947,2.576),(-2.3135,1.243,2.63))
BACK_WINDOWS=((3.698,1.793,2.54),(-3.441,2.013,2.672))
LEFT_SILLS,BACK_SILLS=(1.183,1.607),(1.183,1.29)


# ------------------------------------------------------------ generators
class _Sink:
    """Swallows geometry but shares a piece's random generator, so a call
    routed here draws exactly the numbers it always drew."""
    def __init__(self,mesh):self.rng=mesh.rng;self.name=mesh.name
    def face(self,*a,**k):pass
    def raw(self,*a,**k):pass
    def flush(self):pass
def sink(f):
    return f.sub(mesh=_Sink(f.mesh))
class _Own:
    """A piece's geometry with a random generator of its own."""
    def __init__(self,mesh,key):self._mesh=mesh;self.rng=random.Random(seedfor(key))
    def __getattr__(self,k):return getattr(self._mesh,k)
def own(f,key):
    return f.sub(mesh=_Own(f.mesh,key))


# ------------------------------------------------------------ textures
def _field(n,rng,sx,sy=None,angle=0.):
    """Tileable noise of unit variance: white noise blurred by a gaussian of
    sx pixels along `angle` (radians) and sy across it."""
    sy=sx if sy is None else sy
    w=rng.standard_normal((n,n))
    fy=np.fft.fftfreq(n)[:,None];fx=np.fft.fftfreq(n)[None,:]
    c,s=cos(angle),sin(angle)
    u=fx*c+fy*s;v=-fx*s+fy*c
    out=np.real(np.fft.ifft2(np.fft.fft2(w)*np.exp(-2.*pi*pi*((u*sx)**2+(v*sy)**2))))
    return (out/max(1e-9,out.std())).astype('f')
def _write(key,colour,height,strength,ao,rough):
    writeimage(TEXTURES/(key+'_C.png'),np.clip(colour,0,255))
    writeimage(TEXTURES/(key+'_N.png'),norm(height,strength))
    writeimage(TEXTURES/(key+'_M.png'),np.dstack([np.clip(ao,0,1),np.clip(rough,0,1),0.*rough])*255.)
def _limewash_maps(key):
    """Lime wash on plaster, near neutral so vertex colour carries its tint
    and the stains: crossing brush strokes, a soft trowelled undulation,
    sand grain, a few pits and rare hairline cracks."""
    if (TEXTURES/(key+'_M.png')).exists():return
    n=1024;rng=np.random.default_rng(seedfor(key))
    broad=_field(n,rng,150);cloud=_field(n,rng,45)
    s1=_field(n,rng,90,6.,.55);s2=_field(n,rng,90,6.,-.75)
    grain=_field(n,rng,.8)
    pits=np.clip(_field(n,rng,2.2)-2.8,0,None)
    thin=np.clip(_field(n,rng,22)-1.7,0,None)
    crack=np.exp(-(_field(n,rng,14)/.04)**2)*(_field(n,rng,60)>1.6)
    v=212.+4.*broad+3.*cloud+.9*(s1+s2)+1.6*grain-14.*pits-7.*thin-10.*crack
    height=.8*broad+.3*cloud+.06*(s1+s2)+.08*grain-1.1*pits-.4*crack
    _write(key,np.dstack([v,v*.996,v*.986]),height,.22,.97+.02*height-.25*pits,.92+.03*grain+.03*thin)
def _paver_maps(key):
    """Fired clay floor brick, neutral so vertex colour carries clay, ash and
    wear: firing clouds, sand, dark grog and white lime specks, pits."""
    if (TEXTURES/(key+'_M.png')).exists():return
    n=1024;rng=np.random.default_rng(seedfor(key))
    fire=_field(n,rng,80);mott=_field(n,rng,22)
    grain=_field(n,rng,.7);sand=_field(n,rng,1.6)
    grog=np.clip(_field(n,rng,1.7)-2.3,0,None)
    lime=np.clip(_field(n,rng,2.1)-2.6,0,None)
    pits=np.clip(-_field(n,rng,2.8)-2.3,0,None)
    crack=np.exp(-(_field(n,rng,18)/.045)**2)*(_field(n,rng,70)>1.2)
    v=184.+8.*fire+5.*mott+4.*grain+3.*sand-30.*grog+34.*lime-42.*pits-22.*crack
    height=.4*fire+.3*mott+.22*grain+.3*sand-1.4*pits-.8*crack+.2*lime
    _write(key,np.dstack([v,v*.985,v*.965]),height,.5,.95+.03*height-.3*pits,.88+.04*grain+.06*pits-.02*mott)
def _flag_maps(key):
    """Dense, fine limestone worn by feet: soft clouds, faint veins, pores."""
    if (TEXTURES/(key+'_M.png')).exists():return
    n=1024;rng=np.random.default_rng(seedfor(key))
    cloud=_field(n,rng,70);fine=_field(n,rng,7);grain=_field(n,rng,.8)
    vein=np.exp(-(_field(n,rng,40,10,.35)/.08)**2)*np.clip(.5+.6*_field(n,rng,90),0,1)
    pores=np.clip(_field(n,rng,1.1)-2.7,0,None)
    v=192.+12.*cloud+5.*fine+3.*grain-18.*vein-30.*pores
    height=.4*cloud+.2*fine+.12*grain-1.*pores-.15*vein
    _write(key,np.dstack([v,v*.99,v*.975]),height,.4,.97+.02*height-.2*pores,.68+.05*fine+.06*pores)
def _stone_maps(key):
    """Porous cream limestone: horizontal bedding, ooid grain, many small
    pores, a few vugs and pale shell fragments."""
    if (TEXTURES/(key+'_M.png')).exists():return
    n=1024;rng=np.random.default_rng(seedfor(key))
    cloud=_field(n,rng,60);bed=_field(n,rng,220,5.,0.)
    grain=_field(n,rng,.9);oo=_field(n,rng,1.9)
    pores=np.clip(_field(n,rng,1.4)-2.1,0,None)
    vugs=np.clip(_field(n,rng,4.5)-2.9,0,None)
    shell=np.clip(_field(n,rng,3.,1.,.9)-2.6,0,None)
    v=200.+6.*cloud+5.*bed+3.*oo+2.*grain-30.*pores-48.*vugs+20.*shell
    height=.3*cloud+.25*oo+.15*grain-1.*pores-1.6*vugs+.25*shell+.1*bed
    _write(key,np.dstack([v,v*.975,v*.935]),height,.5,.96+.02*height-.3*vugs-.1*pores,.9+.04*grain)
def _marble_maps(key):
    """Proconnesian marble (round 2): white to pale grey with fine, crisp,
    parallel grey-blue bands along the image rows (horizontal on a pier
    face, so they run on round the corners), a few broader soft grey zones,
    each band fading in and out along its length; honed, not polished."""
    if (TEXTURES/(key+'_M.png')).exists():return
    n=1024;rng=np.random.default_rng(seedfor(key))
    rows=np.arange(n,dtype='f')[:,None]/n
    t=rows+.010*_field(n,rng,140)+.003*_field(n,rng,30)
    def band(c,w):
        d=((t-c+.5)%1.)-.5
        return np.exp(-(d/w)**2)
    lines=sum(rng.uniform(.4,1.)*band(rng.random(),rng.uniform(.0012,.0035)) for k in range(16))
    soft=sum(rng.uniform(.12,.3)*band(rng.random(),rng.uniform(.015,.045)) for k in range(4))
    fade=np.clip(.62+.38*_field(n,rng,90),0.,1.)
    b=np.clip(lines*fade+soft,0.,1.15)
    cloud=_field(n,rng,110);grain=_field(n,rng,.9)
    v=224.+4.*cloud+1.5*grain
    colour=np.dstack([v-74.*b,v*.997-69.*b,v*.99-60.*b])
    height=.05*grain-.12*b+.1*cloud
    _write(key,colour,height,.25,np.ones((n,n),'f'),.56+.04*cloud+.03*grain)
def materials():
    """Register every new finish before any geometry uses it. All names are
    new; no existing recipe or texture file is redefined."""
    if 'MeseLimewash' in surfaces:return
    _limewash_maps('MeseLimewashB')
    finish('MeseLimewash',[.93,.87,.75],1.,0.,(2.,2.),colorMap='MeseLimewashB_C',
           normalMap='MeseLimewashB_N',armMap='MeseLimewashB_M')
    # The back wall where the smoke of the oven hangs: the same wash with three
    # tenths of its pigment. Vertex colour has 8 bits, and soot used only the
    # last three of its steps: beside a dark chimney that wall looked clean.
    clone('MeseSootLimewash','MeseLimewash',[SOOTED_WALL*v for v in (.93,.87,.75)])
    _paver_maps('MesePaverA')
    finish('MesePaver',[.85,.83,.8],1.,0.,(.9,.9),colorMap='MesePaverA_C',
           normalMap='MesePaverA_N',armMap='MesePaverA_M')
    _flag_maps('MeseFlagB')
    finish('MeseFlagstone',[.68,.59,.47],1.,0.,(1.4,1.4),colorMap='MeseFlagB_C',
           normalMap='MeseFlagB_N',armMap='MeseFlagB_M')
    _stone_maps('MeseLimestoneA')
    finish('MesePierStone',[.97,.92,.82],1.,0.,(1.,1.),colorMap='MeseLimestoneA_C',
           normalMap='MeseLimestoneA_N',armMap='MeseLimestoneA_M')
    # The oven base: the same porous stone, heat-browned (used in mese_bakery).
    clone('MeseOvenStone','MesePierStone',[.78,.68,.56],rough=1.05)
    # Reused Proconnesian marble for the inner piers and imposts, honed and
    # matt with use (round 2: own maps with fine, crisp grey banding; was a
    # clone of the city's Proconnesian at 1.3 m, whose broad, soft veins
    # read as cloth folds on the shafts).
    import mese_room_marble
    mese_room_marble.materials()       # final round: the inner piers' own aged marble
    _marble_maps('MeseMarbleA')
    finish('MesePierMarble',[.84,.84,.83],1.3,0.,(.9,.9),colorMap='MeseMarbleA_C',
           normalMap='MeseMarbleA_N',armMap='MeseMarbleA_M',fine=True)
    clone('MeseFloorJoint','Mortar',[.75,.7,.64],rough=1.1)
    import mese_room_floor
    mese_room_floor.materials()        # final round: the whole floor in one painted plan
    finish('MeseCharcoal',0x1c1815,.84)
    # Round 2. Soot-crusted timber: the same woods and tints, but dead matt,
    # used where the smoke has blackened them (ceiling()).
    for name,base in (('MeseSootWood','Wood'),('MeseSootCedar','Cedar'),('MeseSootBoard','FloorBoard')):
        clone(name,base,list(surfaces[base]['color']),rough=1.7)
    import mese_room_upper
    mese_room_upper.materials()        # final round: the corbels' sooty stone
    import mese_room_plaster
    if mese_room_plaster.WALLS!='wash':mese_room_plaster.materials()
    # Flags on the customers' path, honed by feet: a little less rough.
    clone('MeseFlagWorn','MeseFlagstone',[.68,.59,.47],rough=.82)


# ------------------------------------------------------------ fields
def _g(d,r):return exp(-(d/r)**2)
def _up(t,a,b):return _s((t-a)/(b-a))
def _wob(x,y,z=0.):
    """Deterministic low-frequency unevenness, about -1..1."""
    return (.5*sin(1.7*x+2.3*y+.9*z+.4)*cos(1.1*y-1.9*x+1.3*z)+.3*sin(4.3*x-3.1*y+2.9*z)
            +.2*sin(7.9*y+5.3*x-6.1*z))
def _any(*v):
    r=1.
    for s in v:r*=1.-max(0.,min(1.,s))
    return 1.-r
def _seg(px,py,a,b):
    ax,ay=a;bx,by=b
    dx,dy=bx-ax,by-ay
    t=max(0.,min(1.,((px-ax)*dx+(py-ay)*dy)/max(1e-9,dx*dx+dy*dy)))
    return hypot(px-ax-t*dx,py-ay-t*dy)
def lin(c):
    """Shader factor of a project-style vertex value c (box(c=...))."""
    return c**(1./2.2)
def sooty(c,pigment=1.):
    """Vertex colour of a soot-darkened factor c, made exactly grey as it
    nears black. Vertex colour is stored as 8-bit linear values, so a dark
    warm colour rounds channel by channel to codes such as (1, 0, 0) or
    (1, 1, 0) and renders as red and green streaks; soot is neutral anyway,
    and equal channels round alike."""
    lum=.3*c[0]+.59*c[1]+.11*c[2]
    return rgba(*(v/pigment for v in mixc(c,(lum,lum,lum),1.-_up(lum,.16,.3))))
HOOD_X=.72             # centre of the smoke hood; its lip front is at shop y -5.887
def ceiling_soot(x,y):
    """0..1. Round 2: the soot sits where the cameras see it. Smoke that
    spills from the hood lip rises straight onto the front face and the
    underside of the girder at y -6.032 and blackens the first bays in front
    of it; it spreads forward under the boards, thinning, and gathers again
    toward the front arches where it leaves. A black spot over each lamp.
    The flue itself stands behind that girder.
    Round 3: the spots over the lamps are darker and wider (.985 at the
    centre, .6 at 0.42 m, a grey halo to about 1.2 m; were .85 and .31).
    A flat black core was tried and left a black block on the girder at
    night, so the spot stays soft; under the lamp's own light it removes
    the bright patch rather than reading as a dark one."""
    flue=_g(hypot(x-FLUE[0],y-FLUE[1]),1.)
    lip=.95*_g(x-HOOD_X,1.6)*_g(y+5.5,.85)
    girder=.9*_g(y+6.032,.35)*_g(x-HOOD_X,2.4)    # the girder over the oven, all along it
    spread=.85*_g(x-HOOD_X,2.+.3*max(0.,y+5.9))*_up(-y,3.6,5.5)
    front=.8*_up(y,-3.4,-1.)*(.9+.1*_wob(x,y))
    back=.55*_up(-y,6.6,8.1)
    # Final round: behind the girder the smoke hangs on both sides of the chimney.
    beside=.92*_g(max(0.,abs(x-HOOD_X)-1.05),1.35)*_up(-y,6.0,6.7)
    lamps=max(_any(.97*_g(hypot(x-u,y-v),.42),.5*_g(hypot(x-u,y-v),.85)) for u,v in LAMPS)
    return _any(flue,lip,girder,spread,front,back,beside,lamps,.1+.04*_wob(x,y))
def wall_soot(x,y,z):
    """0..1. Round 2: much heavier and shaped. A plume on the back wall
    rising from both ends of the hood lip and over the canopy, black next
    to the hood, widening upward, broken into streaks; a smoke band under
    the ceiling on every wall, thicker toward the back and toward the front
    openings; the wet swab's smear."""
    backwall=_up(-y,7.9,8.15)
    streak=(.8+.1*sin(7.3*x+1.3*sin(3.*z)+.4)+.07*sin(17.9*x-1.1*z+2.)
            +.05*sin(31.*x+.8*sin(5.*z)))
    # Black out to 2 m from the hood's axis (the canopy hides the wall to
    # about 1.4 m from the front), then fading, wider higher up.
    beyond=max(0.,abs(x-HOOD_X)-2.)
    # Package C: .55 of it. The canopy used to hide the blackest part, which
    # showed as hard-edged black cells beside the narrower masonry breast.
    # After the ageing of the oven: .75, so that a dark chimney does not stand
    # on a clean wall.
    oven=.75*_g(beyond,.6+.8*max(0.,z-2.2))*_up(z,1.75,2.5)*backwall*min(1.,streak+.1)
    film=_any(.4*_up(z,2.45,3.15),.18*_up(z,1.,2.6))*(.9+.1*_wob(x,y,z))
    back=.45*_up(-y,5.6,8.1)*_up(z,1.9,3.1)
    front=.55*_up(y,-3.,-.7)*_up(z,1.85,3.1)
    swab=.65*_g(x+2.39,.45)*_up(z,1.,1.4)*(1.-_up(z,2.4,2.9))*backwall
    from mese_light import lamp_soot     # package 4
    return _any(film,oven,back,front,swab,lamp_soot(x,y,z))
def front_soot(x,z):
    """0..1 on the inside of the shop front: smoke leaves at the top of the
    three arches, so the spandrels darken over each crown and the lintel
    band above them is black."""
    over=max(_g(x-u,.8*r)*_up(z,c-.15,c+.35) for u,r,c in ARCHES)
    return _any(.95*over,.85*_up(z,2.75,3.3),.15)
def lintel_soot(x,z):
    """0..1 on the lintel band. Round 3 (after review): very dark sooted
    stone, darkest over the arch crowns where the smoke rolls out, a factor
    of about .09 to .17 on the clean stone, so the stone still reads; it
    was a flat black (factor .06) that read as a void."""
    over=max(_g(x-u,.9*r) for u,r,c in ARCHES)
    return min(.97,.875+.08*over+.02*_wob(x,-.5,z))
def wall_flour(x,y,z):
    # Package 3a: stronger (were .55, .4 and .3, which barely showed).
    knead=.8*_g(y+3.45,1.1)*_up(x,4.6,4.9)*(1.-_up(z,1.3,2.3))
    sacks=.6*_g(x-3.25,.75)*_up(-y,7.9,8.1)*(1.-_up(z,1.2,2.0))
    front=.45*_g(y+1.4,.55)*_up(x,4.6,4.9)*(1.-_up(z,1.15,1.85))
    return _any(knead,sacks,front)
def wall_grease(x,y,z):
    """0..1. Hands and shoulders at the left wall: by the counter's end and
    the buyer's side table under the front window. Round 2: from about
    1.05 to 1.45 m, clear of the red dado so it does not read as part of
    it, in smears rather than an even band."""
    zz=z-1.25-.05*sin(6.3*y+1.)-.025*sin(17.*y)
    smear=.75+.25*sin(9.1*y+1.)*sin(3.7*y-.4)
    return (_up(-x,4.85,4.98)*_g(zz,.17)*smear*_up(z,1.02,1.1)
            *_any(_g(y+3.7,1.),_g(y+1.1,.55)))
# Round 2: a warm limewash about a third darker than round 1, whose walls
# came out near-white (the old wall boxes, with vertices only at their
# corners, had baked much heavier occlusion than these finely cut skins,
# and the review renders use auto exposure), near the warmth of the old
# plaster, greying with height; near-black soot.
LIME=(.62,.565,.48)
FLOUR=(1.,.995,.975)
SOOT=(.06,.058,.056)
GREASE=(.34,.27,.17)
def wall_colour(x,y,z,smoke=0.,pigment=1.):
    n=_wob(1.3*x,1.3*y,1.6*z)
    c=tuple(v*(1.+.06*n) for v in LIME)
    c=mixc(c,FLOUR,wall_flour(x,y,z))
    c=mixc(c,GREASE,wall_grease(x,y,z))
    damp=.3*_up(-y,7.9,8.1)*_g(x+2.48,1.25)*(1.-_up(z,1.15,1.55))
    c=(c[0]*(1.-.2*damp),c[1]*(1.-.18*damp),c[2]*(1.-.15*damp))
    if smoke<=0.:return sooty(mixc(c,SOOT,min(1.,wall_soot(x,y,z))),pigment)
    # Where the smoke of the oven hangs it has laid a crust, blacker than a film.
    return sooty(tuple(v*(1.-.45*smoke) for v in mixc(c,SOOT,_any(wall_soot(x,y,z),smoke))),pigment)


# ------------------------------------------------------------ mesh helpers
def _pieces(poly,step):
    """Grid cells of a planar shapely polygon: whole cells as quads, cut
    cells as triangles (2D points)."""
    if poly.is_empty:return
    u0,v0,u1,v1=poly.bounds
    nu=max(1,int(ceil((u1-u0)/step)));nv=max(1,int(ceil((v1-v0)/step)))
    for i in range(nu):
        for j in range(nv):
            a0,b0=u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv
            a1,b1=u0+(u1-u0)*(i+1)/nu,v0+(v1-v0)*(j+1)/nv
            c=cell(a0,b0,a1,b1)
            piece=poly.intersection(c)
            if piece.is_empty:continue
            if abs(piece.area-c.area)<1e-10:
                yield [(a0,b0),(a1,b0),(a1,b1),(a0,b1)];continue
            for g in getattr(piece,'geoms',[piece]):
                if g.geom_type!='Polygon' or g.area<1e-9:continue
                ring=[(float(p),float(q)) for p,q in list(g.exterior.coords)[:-1]]
                if len(ring)<3:continue
                for tri in triangulate(tuple(ring)):yield [ring[k] for k in tri]
def skin(f,mat,poly,colour,step,place,want,uv=None):
    """Cover a polygon (2D u, v) with small faces: place(u, v) gives the frame
    point, colour(u, v) the vertex colour; uv None keeps planar mapping."""
    for q in _pieces(poly,step):
        quad(f,mat,[place(*k) for k in q],[colour(*k) for k in q],want,None if uv is None else [uv(*k) for k in q])
def block(f,mat,x,y,z0,z1,hw,hd,bev,colour,rng,levels=(),uvrot=0.,wear=.6,chips=None,patch=None,wrap=None):
    """A dressed block in frame f, centred (x, y), from z0 to z1, half sizes
    hw, hd. Each vertical arris has its own chamfer of about bev, straight
    from foot to top, so the faces stay flat with hard edges (round 2: the
    width no longer changes at every level, which twisted the faces into
    soft folds). Chips are short notches where an arris is cut deeper, with
    near-flat ends; more of them low down. The top has a small bevel; no
    bottom. levels: heights where the sides are cut so the vertex colour
    colour(px, py, pz) (frame coordinates) can vary. patch: (z from, z to, call),
    two of the levels between which the street face (+y) is left out and laid
    by call(f, mat, x0, x1, y, z from, z to, colour, uv) (package 3b, the cross).
    wrap(x, y, z): the place in a picture unrolled round the block, instead of
    the repeating map; such a block also has its chips rounded out (final round)."""
    tb=min(bev*.6,.3*(z1-z0))
    cham=[bev*rng.uniform(1.-.5*wear,1.+.8*wear) for k in range(4)]
    cuts=[]
    top_=z1-tb
    count=int((z1-z0)*3.5+rng.random()) if chips is None else chips
    for i in range(count):
        length=rng.uniform(.03,.1)
        if top_-z0<length+.03:break
        za=z0+.012+(top_-z0-length-.024)*rng.random()**1.7
        # Corners 0 and 1 face the street (+y), where carts and loads strike.
        cuts.append((rng.choices((0,1,2,3),(3,3,2,2))[0],za,za+length,
                     rng.uniform(.5,1.)*min(.034,.35*min(hw,hd))))
    def chamfer(k,z):
        c=cham[k]
        for kk,za,zb,e in cuts:
            if kk==k and za-1e-6<=z<=zb+1e-6:c+=e if wrap is None else .55*e*max(0.,sin(pi*((z-za)/(zb-za))**1.4))**.8
        return c
    edges=[]
    for k,za,zb,e in cuts:edges+=[za-.005,za,zb,zb+.005] if wrap is None else [za+(zb-za)*q for q in (0.,.12,.3,.5,.7,.88,1.)]
    zs=sorted(set([z0,top_]+[t for t in list(levels)+edges if z0<t<top_]))
    mx,my=matfactors(mat)
    ou,ov=rng.random()*7.,rng.random()*7.
    ca,sa=cos(uvrot),sin(uvrot)
    def uv(s,t):
        a_,b_=s/mx,t/my
        return (ou+a_*ca-b_*sa,ov+a_*sa+b_*ca)
    corners=((1,1),(-1,1),(-1,-1),(1,-1))
    def ring(cham,z,inset=0.):
        pts=[]
        for k,(sx,sy) in enumerate(corners):
            c=min(cham[k],.45*min(hw,hd))
            w_,d_=hw-inset,hd-inset
            if sx*sy>0:pts+=[(x+sx*w_,y+sy*(d_-c),z),(x+sx*(w_-c),y+sy*d_,z)]
            else:pts+=[(x+sx*(w_-c),y+sy*d_,z),(x+sx*w_,y+sy*(d_-c),z)]
        return pts
    rings=[ring([chamfer(k,z) for k in range(4)],z) for z in zs]
    for i in range(len(zs)-1):
        P,Q=rings[i],rings[i+1]
        for j in range(8):
            k=(j+1)%8
            if patch and j==1 and zs[i]>patch[0]-1e-6 and zs[i+1]<patch[1]+1e-6:
                if abs(zs[i]-patch[0])<1e-6:patch[2](f,mat,Q[2][0],Q[1][0],y+hd,patch[0],patch[1],colour,uv if wrap is None else lambda s,t:wrap(s,y+hd,-t))
                continue
            pts=[P[j],P[k],Q[k],Q[j]]
            nx,ny=(P[j][0]+P[k][0])*.5-x,(P[j][1]+P[k][1])*.5-y
            s_=[(p[1] if abs(nx)>abs(ny) else p[0]) for p in pts]
            quad(f,mat,pts,[colour(*p) for p in pts],(nx,ny,0.),[uv(s_[m],-pts[m][2]) for m in range(4)] if wrap is None else mese_room_marble.seam([wrap(*p) for p in pts]))
    # Bevelled top.
    if wrap is not None:uv=lambda s,t:(.44+.4*(s-x),.80+.4*(t-y))        # a dusty part of the picture
    top=rings[-1]
    inner=[(p[0]-copysign(tb,p[0]-x),p[1]-copysign(tb,p[1]-y),z1) for p in top]
    for j in range(8):
        k=(j+1)%8
        pts=[top[j],top[k],inner[k],inner[j]]
        nx,ny=(top[j][0]+top[k][0])*.5-x,(top[j][1]+top[k][1])*.5-y
        quad(f,mat,pts,[colour(*p) for p in pts],(nx,ny,1.),[uv(p[0],p[1]) for p in pts])
    quad(f,mat,inner,[colour(*p) for p in inner],(0.,0.,1.),[uv(p[0],p[1]) for p in inner])
def timber(f,mat,along,t0,t1,q0,hw,z0,z1,colour,rng,step=.35,bev=.012,top=None,sooted=None):
    """A sawn timber along x (along 'x') or y, from t0 to t1, centred q0
    across, half width hw, underside z0. Its sides rise to z1 (joists, whose
    tops are hidden in the boarding) or, with top, it is closed by chamfered
    top edges and a top face (girders). Cut every `step` so vertex colour
    colour(X, Y, Z) can carry soot; the grain runs along the timber.
    sooted: (material, test(X, Y)); a segment whose middle passes the test
    takes that material (round 2: soot-crusted timber is dead matt)."""
    mx,my=matfactors(mat)
    ou,ov=rng.random()*5.,rng.random()*5.
    n=max(1,int(ceil(abs(t1-t0)/step)))
    ts=[t0+(t1-t0)*i/n for i in range(n+1)]
    if top is None:
        sec=[(-hw,z1),(-hw,z0+bev),(-hw+bev,z0),(hw-bev,z0),(hw,z0+bev),(hw,z1)];closed=False
    else:
        sec=[(-hw,top-bev),(-hw,z0+bev),(-hw+bev,z0),(hw-bev,z0),(hw,z0+bev),(hw,top-bev),(hw-bev,top),(-hw+bev,top)];closed=True
    zc=.5*(z0+(top if top is not None else z1))
    def P(t,q,z):return (t,q0+q,z) if along=='x' else (q0+q,t,z)
    edges=len(sec) if closed else len(sec)-1
    for k in range(edges):
        (qa,za),(qb,zb)=sec[k],sec[(k+1)%len(sec)]
        mq,mz=.5*(qa+qb),.5*(za+zb)-zc
        want=(0.,mq,mz) if along=='x' else (mq,0.,mz)
        flat=abs(zb-za)<abs(qb-qa)
        for i in range(n):
            pts=[P(ts[i],qa,za),P(ts[i],qb,zb),P(ts[i+1],qb,zb),P(ts[i+1],qa,za)]
            uvs=[((q0+q if flat else z)/mx+ou,t/my+ov) for t,q,z in ((ts[i],qa,za),(ts[i],qb,zb),(ts[i+1],qb,zb),(ts[i+1],qa,za))]
            m=mat
            if sooted is not None:
                mid=P(.5*(ts[i]+ts[i+1]),0.,zc)
                if sooted[1](mid[0],mid[1]):m=sooted[0]
            quad(f,m,pts,[colour(*p) for p in pts],want,uvs)


# ------------------------------------------------------------ 2.4 piers
def _grime(z):
    # Round 2: a clearly dark zone at the foot (splashes, brooms, feet,
    # street mud), fading by about 0.7 m.
    z=max(0.,z)
    return min(1.,1.05*exp(-z/.45)+.25*exp(-z/1.2))
DIRT=(.17,.145,.12)
def pier(a,b,x,z,h,w,i,scale):
    """Replaces bakehouse's avenue.pier call for this shop. The shared helper
    still runs, into a sink, with the real collision frame: its collision
    boxes and its random draws are exactly as before. The art is new: edge
    piers of coursed porous limestone, inner piers each one reused marble
    block (Proconnesian), worn and chipped arrises, dirt rising from the
    floor and hand polish on the street-side corners at shoulder height."""
    avenue.pier(sink(a),b,x,z,h,w,i,scale,'DoorStone')
    from mese_wares import cross_patch
    f=own(a,'MeseShellPier%d'%int(round(x*1000)))
    rng=f.rng
    p=f.sub(x,-.197,z)
    def tint(base,hw,hd,tone=1.):
        def c(px,py,pz):
            # The grime's upper edge wanders (splashes, not a painted band).
            edge=.06*sin(11.*px+7.*py+1.3)+.035*sin(29.*px-23.*py)
            v=mixc(tuple(t*tone for t in base),DIRT,.9*_grime(pz-edge))
            # Round 3: a light film of the smoke that leaves through the
            # arches, on the upper shaft and the impost, less on the street
            # side; it ties the stone to the sooted lintel over it.
            v=mixc(v,SOOT,.3*_up(pz,1.45,2.35)*(1.-.55*_up(py,-.15,.2)))
            if py>hd-.06 and abs(abs(px)-hw)<.07:
                k=_up(pz,.95,1.15)*(1.-_up(pz,1.65,1.85))
                v=(v[0]*(1.-.14*k),v[1]*(1.-.16*k),v[2]*(1.-.19*k))
            return rgba(*v)
        return c
    # Round 2: the marble a worn grey-white, no longer near-white.
    STONE=(.9,.86,.78);MARBLE=(.8,.79,.77)
    low=(0.,.08,.18,.3,.45,.62,.82)
    # Final round: the marble is painted (mese_room_marble); its wear stands in the picture.
    marble=mese_room_marble.name(x);clean=lambda *k:lambda px,py,pz:(255,255,255,255);wrap=lambda hw,hd:mese_room_marble.wrap(0,0,hw,hd)
    # Final round: under the aged marble the dark block of the inner pillars looked
    # like a wooden box. Half of its dirt is gone.
    foot=tint(STONE,(w+.088)*.5,.362,.84);clear=rgba(*(.84*t for t in STONE))
    if not scale:foot=lambda px,py,pz,c=foot:tuple(round(.5*(v+t)) for v,t in zip(c(px,py,pz),clear))
    block(p,'MesePierStone',0,0,-.161,.267,(w+.088)*.5,.362,.032,foot,rng,low)
    if scale:block(p,'MesePierStone',0,0,.232,.342,(w+.149)*.5,.3715,.02,tint(STONE,(w+.149)*.5,.3715),rng,low)
    else:block(p,marble,0,0,.232,.342,(w+.149)*.5,.3715,.02,clean(),rng,low,wrap=wrap((w+.149)*.5,.3715))
    if scale:
        # Five courses of unequal height (was five equal blocks); a mortar
        # core shows in the joints.
        weights=[rng.uniform(.72,1.3) for k in range(5)]
        H=h-.49;zk=.331
        p.box('MeseFloorJoint',0,0,.331,w-.026,.61,H,c=.55)
        for k,wt in enumerate(weights):
            hk=H*wt/sum(weights)
            block(p,'MesePierStone',0,0,zk,zk+hk-.008,w*.5,.318,.024,
                  tint(STONE,w*.5,.318,rng.uniform(.9,1.03)),rng,low+(1.,1.2,1.45,1.65,1.85))
            zk+=hk
    else:
        # Bands near-horizontal (round 2; were near-vertical and broad).
        block(p,marble,0,0,.33,h-.151,w*.5,.3145,.03,clean(rng.uniform(.95,1.02)),
              rng,low+(1.0,1.2,1.45,1.65,1.85),radians(rng.uniform(-5.,5.)),
              patch=(1.2,1.65,cross_patch) if x>0. else None,wrap=wrap(w*.5,.3145))     # package 3b: row 3.13
    if scale:block(p,'MesePierStone',0,0,h-.185,h-.061,(w+.073)*.5,.369,.016,tint(STONE,(w+.073)*.5,.369),rng)
    else:block(p,marble,0,0,h-.185,h-.061,(w+.073)*.5,.369,.016,clean(),rng,wrap=wrap((w+.073)*.5,.369))
    block(p,marble,0,0,h-.086,h+.027,(w+.183)*.5,.4065,.018,clean(),rng,wrap=wrap((w+.183)*.5,.4065))


# ------------------------------------------------------------ 2.3 floor
PATHS=(((.12,.2),(-1.2,-1.5),(-2.05,-2.25),(-2.64,-2.95)),   # customers: arch to the counter
       ((.12,.2),(.25,-1.6),(.35,-3.16)),                     # straight in
       ((-1.,-3.95),(-.1,-4.95),(1.8,-5.3),(3.3,-5.4)),       # counter end, oven, loading board
       ((-2.64,-4.17),(-2.64,-4.2)),                          # the seller's place
       ((3.8,-3.65),(3.82,-3.66)))                            # the kneader's place
def _near(x,y,paths):
    best=9.
    for path in paths:
        for p0,p1 in zip(path,path[1:]):best=min(best,_seg(x,y,p0,p1))
    return best
def wear(x,y):
    return _g(_near(x,y,PATHS),.42)
def trodden(x,y):
    """0..1, round 2: the customers' way from the central arch to the
    counter (and straight in), about 1.1 m wide, plus street dirt carried in
    over the threshold, strongest at the central arch."""
    path=_g(_near(x,y,PATHS[:2]),.46)*(.92+.08*sin(5.3*x+3.1*y))
    door=.45*_up(y,-1.6,-.25)*_g(x-.12,1.3)
    return _any(path,door)
def wall_dirt(x,y):
    d=min(WALL_X-abs(x),y-WALL_Y)
    return _g(max(0.,d),.32)
def ash(x,y):
    """0..1, round 2: the fan starts at the oven front (the ledge at y
    -5.873 hides the floor behind it) and reaches about 1.4 m forward over
    the oven hand's strip, raked and trodden into streaks; around the ash
    bin; tracked along the oven hand's path; a little at the block."""
    rake=.78+.22*sin(7.3*x+2.1)*sin(5.9*y-1.3)
    fan=_up(-y,4.35,5.45)*_g(x-HOOD_X,1.25+.25*max(0.,-5.4-y))*rake
    bin_=.85*_g(hypot(x+.5,y+5.95),.55)
    tracked=.45*_g(y+5.2,.35)*_up(x,-.7,.0)*(1.-_up(x,2.7,3.5))*(.75+.25*sin(13.*x))
    block_=.35*_g(hypot(x-.23,y+4.3),.62)
    return _any(fan,bin_,tracked,block_)
def smudge(x,y):
    """Sooty smudges where charcoal is trodden in, near the fuel store and
    the chopping block."""
    k=.5+.5*sin(9.1*x+4.3*y)*sin(5.7*y-7.3*x+1.1)
    return (.3*_g(hypot(x-.7,y+6.),.95)+.22*_g(hypot(x-.23,y+4.3),.7))*k
CLAY=((.88,.57,.41),(.9,.67,.51),(.89,.62,.5),(.8,.52,.38))
# Round 2: a few later replacements in other clays (paler, darker).
PATCH=((.93,.74,.58),(.66,.44,.33),(.85,.66,.52))
ASH=(.93,.92,.9)
TROD=(.32,.27,.22)
def tile(f,mat,x0,x1,y0,y1,bev,drop,step,zf,cf,uvf,bevs=None):
    """A flag or paver with worn, chamfered edges: a cut top (heights zf,
    colours cf, UVs uvf, all of shop x, y) and four sloping edge strips that
    share the top's border vertices. bevs: edge widths on the x0, x1, y0
    and y1 sides instead of bev on every side."""
    bl,br,bb,bt=bevs or (bev,)*4
    ix0,ix1,iy0,iy1=x0+bl,x1-br,y0+bb,y1-bt
    nu=max(1,int(ceil((ix1-ix0)/step)));nv=max(1,int(ceil((iy1-iy0)/step)))
    xs=[ix0+(ix1-ix0)*i/nu for i in range(nu+1)]
    ys=[iy0+(iy1-iy0)*j/nv for j in range(nv+1)]
    def T(x,y):return (x,y,zf(x,y))
    def L(x,y,bx,by):return (x,y,zf(bx,by)-drop)
    def emit(pts,src,want):
        quad(f,mat,pts,[cf(*s) for s in src],want,[uvf(*s) for s in src])
    for i in range(nu):
        for j in range(nv):
            src=[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])]
            emit([T(*s) for s in src],src,(0.,0.,1.))
    up=.5
    for i in range(nu):
        for yy,oy,s in ((iy0,y0,-1),(iy1,y1,1)):
            src=[(xs[i],yy),(xs[i+1],yy),(xs[i+1],oy),(xs[i],oy)]
            pts=[T(xs[i],yy),T(xs[i+1],yy),L(xs[i+1],oy,xs[i+1],yy),L(xs[i],oy,xs[i],yy)]
            emit(pts,src,(0.,s*up,1.))
    for j in range(nv):
        for xx,ox,s in ((ix0,x0,-1),(ix1,x1,1)):
            src=[(xx,ys[j]),(xx,ys[j+1]),(ox,ys[j+1]),(ox,ys[j])]
            pts=[T(xx,ys[j]),T(xx,ys[j+1]),L(ox,ys[j+1],xx,ys[j+1]),L(ox,ys[j],xx,ys[j])]
            emit(pts,src,(s*up,0.,1.))
    for cx,cy,ox,oy in ((ix0,iy0,x0,y0),(ix1,iy0,x1,y0),(ix1,iy1,x1,y1),(ix0,iy1,x0,y1)):
        src=[(cx,cy),(ox,cy),(ox,oy),(cx,oy)]
        pts=[T(cx,cy),L(ox,cy,cx,cy),L(ox,oy,cx,cy),L(cx,oy,cx,cy)]
        emit(pts,src,(copysign(up,ox-cx),copysign(up,oy-cy),1.))
def floor(f):
    """Stone flags of unequal size in the public front, square fired-clay
    pavers (Byzantine brick size, about 0.35 m) behind the girder line;
    ash fanned from the oven, trodden charcoal, worn paths. Tops stay
    between z -0.007 and 0 (the collision floor stays at 0)."""
    # Package 3a: stones on which meal lies take the same stone with the meal
    # painted on it (mese_bread.MealFloor); all others are laid as before.
    # No draw, place or shape changes.
    # Final round: every stone keeps its place, height and tone, but they are
    # handed to one plan of the whole floor (mese_room_floor), which paints
    # joints, wear, dirt, ash and the same meal, and lays them flat-edged.
    from mese_room_floor import Plan
    plan=Plan()
    rng=f.rng
    # Round 2: new variation (wider, uneven joints, size and tone, a few
    # replaced or cracked units) draws from a second generator, so the
    # round-1 layout and the crumbs (grit, drawn from rng last) stay put.
    more=random.Random(seedfor('MeseShellFloor2'))
    def cracked(x0,x1,y0,y1):
        """None, or how a unit is cracked: across its longer side."""
        if more.random()>.06:return None
        return ('x' if x1-x0>y1-y0 else 'y',more.uniform(.3,.7),.0028,more.uniform(.0004,.0011))
    # Flags: five courses of unequal depth, flags of unequal length.
    depths=[rng.uniform(.52,.78) for k in range(5)]
    scale=(-.004-SPLIT)/sum(depths)
    ytop=-.004
    for dep in depths:
        ybot=ytop-dep*scale
        cuts=[-5.06];x=-5.06+rng.uniform(.3,1.1)
        while x<5.06-.25:
            cuts.append(x);x+=rng.uniform(.5,1.15)
        cuts.append(5.06)
        for x0,x1 in zip(cuts,cuts[1:]):
            g=rng.uniform(.005,.009)
            z0=-rng.uniform(0.,.0022);tx,ty=rng.uniform(-.002,.002),rng.uniform(-.002,.002)
            cx,cy=.5*(x0+x1),.5*(ybot+ytop)
            tone=rng.uniform(.74,1.);hue=rng.uniform(-1.,1.)
            # Round 2: warmer and more varied (cream to grey, never blue).
            tone*=more.uniform(.88,1.05);hue=hue+more.uniform(-.2,.8)
            base=(tone*(1.02+.05*hue),.985*tone,tone*(.93-.06*hue))
            rot=rng.randrange(4);ou,ov=rng.random()*4.,rng.random()*4.
            # The flags on the customers' way are honed by feet: darker,
            # a little less rough, with rounded arrises.
            tp=sum(trodden(x0+(x1-x0)*a,ybot+(ytop-ybot)*b) for a,b in ((.5,.5),(.25,.3),(.75,.7),(.3,.75),(.7,.25)))/5.
            def zf(x_,y_,z0=z0,tx=tx,ty=ty,cx=cx,cy=cy):
                # Over the threshold's back edge the flags stay 4.5 mm or
                # more above its top (-0.007), as before.
                return max(-.0065 if y_<-.15 else -.0025,z0+tx*(x_-cx)+ty*(y_-cy)-.0026*wear(x_,y_)-.003*trodden(x_,y_))
            def cf(x_,y_,base=base):
                c=tuple(v*(1.-.1*wear(x_,y_))*(1.-.2*wall_dirt(x_,y_)) for v in base)
                return rgba(*mixc(c,TROD,.78*trodden(x_,y_)))
            def uvf(x_,y_,rot=rot,ou=ou,ov=ov):
                u,v=((x_,y_),(-y_,x_),(-x_,-y_),(y_,-x_))[rot]
                return (u/1.4+ou,v/1.4+ov)
            plan.lay('flag',x0+g,x1-g,ybot+g,ytop-g,zf,base,cracked(x0,x1,ybot,ytop))
        ytop=ybot
    # Pavers: 28 across, 14 rows from the girder line to the back wall.
    n_x,n_y=28,14
    px=(2*5.06)/n_x;py=(SPLIT-(WALL_Y-.06))/n_y
    for r in range(n_y):
        for c in range(n_x):
            x0=-5.06+c*px;x1=x0+px;y1=SPLIT-r*py;y0=y1-py
            j=[rng.uniform(-.003,.003) for k in range(4)]
            if -1.02<x0 and x1<2.42 and y1<-6.2:continue   # under the oven base
            # Hand-made pavers: joints of 15 to 24 mm, unequal sizes.
            g=.0075+more.uniform(0.,.0045)
            j=[v+more.uniform(-.005,.005) for v in j]
            z0=-rng.uniform(.0005,.0035);tx,ty=rng.uniform(-.004,.004),rng.uniform(-.004,.004)
            cx,cy=.5*(x0+x1),.5*(y0+y1)
            clay=rng.choices(CLAY,(5,3,2,1))[0];tone=rng.uniform(.93,1.03)
            if more.random()<.05:clay=more.choice(PATCH)
            tone*=more.uniform(.9,1.07)
            base=tuple(v*tone for v in clay)
            ou,ov=rng.random()*4.,rng.random()*4.;rot=rng.randrange(4)
            def zf(x_,y_,z0=z0,tx=tx,ty=ty,cx=cx,cy=cy):
                return max(-.0068,z0+tx*(x_-cx)+ty*(y_-cy)-.0025*wear(x_,y_))
            def cf(x_,y_,base=base):
                a_=ash(x_,y_)
                c=mixc(base,ASH,.95*a_)
                k=1.-.13*wear(x_,y_)*(1.-a_)-.2*wall_dirt(x_,y_)
                damp=.2*_g(x_+2.48,1.3)*_g(y_+7.35,.45)
                c=(c[0]*(k-damp),c[1]*(k-.9*damp),c[2]*(k-.7*damp))
                return rgba(*mixc(c,(.22,.2,.18),smudge(x_,y_)*(1.-.75*a_)))
            def uvf(x_,y_,rot=rot,ou=ou,ov=ov):
                u,v=((x_,y_),(-y_,x_),(-x_,-y_),(y_,-x_))[rot]
                return (u/.9+ou,v/.9+ov)
            plan.lay('paver',x0+g+j[0],x1-g+j[1],y0+g+j[2],y1-g+j[3],zf,base,cracked(x0,x1,y0,y1))
    plan.finish(f)
    grit(f,rng)
def laid(f,mat,x0,x1,y0,y1,bev,drop,step,zf,cf,uvf,crack=None):
    """tile(), or a cracked unit: two parts with a hairline gap across one
    axis, sharp-edged along the crack, one part settled a little lower."""
    if crack is None:
        tile(f,mat,x0,x1,y0,y1,bev,drop,step,zf,cf,uvf);return
    axis,t,gap,dz=crack
    low=lambda x_,y_:zf(x_,y_)-dz
    if axis=='x':
        s=x0+(x1-x0)*t
        tile(f,mat,x0,s-.5*gap,y0,y1,bev,drop,step,zf,cf,uvf,(bev,.0015,bev,bev))
        tile(f,mat,s+.5*gap,x1,y0,y1,bev,drop,step,low,cf,uvf,(.0015,bev,bev,bev))
    else:
        s=y0+(y1-y0)*t
        tile(f,mat,x0,x1,y0,s-.5*gap,bev,drop,step,zf,cf,uvf,(bev,bev,bev,.0015))
        tile(f,mat,x0,x1,s+.5*gap,y1,bev,drop,step,low,cf,uvf,(bev,bev,.0015,bev))
def grit(f,rng):
    """Charcoal crumbs trodden out from the fuel store, the ash bin and the
    chopping block (in place of the old ink-like SootTrack decals)."""
    spots=[((.7,-5.98),(1.15,.22),70),((-.5,-5.86),(.32,.18),22),((.23,-4.3),(.62,.62),30),((1.6,-5.4),(.9,.25),18)]
    for (cx,cy),(rx,ry),count in spots:
        for k in range(count):
            for _ in range(8):
                x=cx+rng.gauss(0.,rx*.55);y=cy+rng.gauss(0.,ry*.55)
                if hypot(x-.228,y+4.296)>.33 and y<-4.05 and y>-6.0:break
            else:continue
            s=rng.uniform(.004,.013)*(1.6 if rng.random()<.12 else 1.)
            a=rng.uniform(0.,pi);l,w,h=s*rng.uniform(1.,2.2),s,s*rng.uniform(.35,.8)
            ca,sa=cos(a),sin(a)
            P=[]
            for z in (0.,h):
                for u,v in ((-l,-w),(l,-w),(l,w),(-l,w)):
                    u*=.5*rng.uniform(.6,1.2);v*=.5*rng.uniform(.6,1.2)
                    P.append((x+u*ca-v*sa,y+u*sa+v*ca,z-.003+(rng.uniform(0.,.4)*h if z else 0.)))
            hexa(f,'MeseCharcoal',P,rgba(*(rng.uniform(.5,.85),)*3))


# ------------------------------------------------------------ 2.2 walls
def _niche_wall(lo,hi):
    """Package 4: the right wall's skin with the lamp niche left open."""
    import mese_light
    return cell(WALL_Y,lo,FRONT,hi).difference(Polygon(mese_light.opening()))
def walls(a):
    """The three inner walls. With the lime wash: skins over the wall faces, from
    the top of the red-ochre dado (z .933) to the rail (3.176), with the window openings
    left open. Vertex colour carries flour, grease, damp and soot."""
    import mese_room_plaster as wear
    if wear.WALLS!='wash':return wear.walls(a)      # the old plaster, at the contributor's wish
    from mese_masonry import chips,chip_edges,under_sill
    import mese_room_wall
    lo,hi=.933,3.176
    def opened(poly,windows,sills,place,inward):
        # Package C: the wash runs on over the brick below each window, up
        # into the sill (its underside is 14.6 cm under the opening), but for
        # a few places where it has come off.
        for (c,w,head),sill in zip(windows,sills):
            gone=chips(c,w,lo+.056,sill-.146,'%.3f'%c)
            for g in [cell(c-w*.5,sill-.1,c+w*.5,head)]+gone:poly=poly.difference(g)
            chip_edges(a,gone,place,inward)
        return poly
    place=lambda u,v:(u,WALL_Y+SKIN,v)
    poly=opened(cell(-WALL_X,lo,WALL_X,hi),BACK_WINDOWS,BACK_SILLS,place,(0.,-.007,0.))
    from mese_soot import beside
    def wash(u,v,pigment=1.):
        return under_sill(wall_colour(u,WALL_Y,v,beside(u,v),pigment),u,v,BACK_WINDOWS,BACK_SILLS)
    # A small face that is dark at every corner is laid in the darker finish, its
    # vertex colour raised by as much: the two meet without a seam.
    limit=rgba(*(SOOTED_WALL,)*3)[0]
    for q in _pieces(poly,.12):
        k=SOOTED_WALL if all(max(wash(*p)[:3])<=limit for p in q) else 1.
        quad(a,'MeseSootLimewash' if k<1. else 'MeseLimewash',[place(*p) for p in q],[wash(*p,k) for p in q],(0.,1.,0.))
    for s in (-1,1):
        x=s*(WALL_X-SKIN);place=lambda u,v,x=x:(x,u,v)
        poly=cell(WALL_Y,lo,FRONT,hi) if s<0 else _niche_wall(lo,hi);colour=lambda u,v,x=x:mese_room_wall.used(wall_colour(x,u,v),u,v)      # final round
        if s<0:
            poly=opened(poly,LEFT_WINDOWS,LEFT_SILLS,place,(-.007,0.,0.))
            colour=lambda u,v,x=x:under_sill(wall_colour(x,u,v),u,v,LEFT_WINDOWS,LEFT_SILLS)
        skin(a,'MeseLimewash',poly,colour,.12 if s<0 else .07,place,(-s,0.,0.))
def upper(a):
    """Final round: the strip of old plaster between the wall beam and the
    boarding, which shone between the joists like daylight, in the same wash
    and soot as the wall below."""
    from mese_room_upper import strip
    strip(a)
def front(a):
    """Round 2: soot on the inside of the shop front. Skins 6 mm proud of
    the spandrels' inner face (OldBrick, y -0.489, to the lintel band) and
    of the lintel band (Bedrock, y -0.514), in the same materials and
    planar mapping as the faces behind and at their base tone where clean;
    the arch openings and the joists are cut out.

    Round 3 (after review), the seams closed:
    - each joist is cut out of the skins at its own section (underside
      3.339, chamfered arrises); the cut began at 3.3 and left a pale tab of
      the old brick under every joist end;
    - the lintel band's inner face stands 2.5 cm in front of the spandrels
      and its underside (z 3.378) showed as a bright cream line: a sooted
      skin now lies 6 mm under it, from the lintel skin back behind the
      spandrel skin;
    - the lintel skin runs from that soffit skin up to the ceiling skin
      (3.541), closing the strip above the band (3.519 to the deck), where
      the timber over the lintel stands 3 cm back;
    - the lintel is very dark sooted stone (lintel_soot), not flat black."""
    spand=cell(-4.87,2.3,4.87,3.378)
    for u,r,c in ARCHES:
        arc=[(u+r*cos(pi*i/32),2.279+(c-2.279)*sin(pi*i/32)) for i in range(33)]
        spand=spand.difference(Polygon(arc+[(u-r,2.2),(u+r,2.2)]))
    low=3.378-SKIN
    lint=cell(-WALL_X,low,WALL_X,DECK-SKIN)
    soffit=cell(-WALL_X,-.514-SKIN,WALL_X,-.489)
    z0,bev=3.339,.012          # joist underside and arris chamfer, as in ceiling()
    for x in joists():
        sec=Polygon([(x-JOIST_HW,3.7),(x-JOIST_HW,z0+bev),(x-JOIST_HW+bev,z0),
                     (x+JOIST_HW-bev,z0),(x+JOIST_HW,z0+bev),(x+JOIST_HW,3.7)])
        spand=spand.difference(sec)
        lint=lint.difference(sec)
        soffit=soffit.difference(cell(x-JOIST_HW,-.6,x+JOIST_HW,-.4))
    # The faces behind have vertices only at their corners, so their baked
    # occlusion darkens them to about 0.5; the skin starts near that.
    brick,stone=.62*lin(.742),lin(.833)
    skin(a,'OldBrick',spand,lambda u,v:sooty(mixc((brick,)*3,SOOT,front_soot(u,v))),.12,
         lambda u,v:(u,-.489-SKIN,v),(0.,-1.,0.))
    skin(a,'Bedrock',lint,lambda u,v:sooty(mixc((stone,)*3,SOOT,lintel_soot(u,v))),.12,
         lambda u,v:(u,-.514-SKIN,v),(0.,-1.,0.))
    skin(a,'Bedrock',soffit,lambda u,v:sooty(mixc((stone,)*3,SOOT,lintel_soot(u,low))),.12,
         lambda u,v:(u,v,low),(0.,0.,-1.))


# ------------------------------------------------------------ 2.5 ceiling
TIMBER_SOOT=(.055,.05,.046)
DECK=3.547             # underside of the FloorBoard deck (box bottom in bake_shell)
SOOTED=.55             # soot level from which timber takes the matt soot finish
JOIST_HW=.081
def joists():
    return [W*((j+.5)/17-.5) for j in range(17)]
def ceiling(f):
    """Joists and girders rebuilt at bake_shell's sizes and places (joist
    j=2 keeps x -3.8411 and its underside at 3.339), cut so vertex colour
    carries soot: on the girder over the hood and the bays in front of it,
    above the three lamps, toward the back and toward the front arches;
    near-black and dead matt where it is thick. A sooted skin 6 mm under
    the boards, between the joists. Round 2: the skin was at z 3.407, 14 cm
    under the deck, so it cut every joist down to 6.8 cm of visible depth;
    it is now at 3.541 and the joist sides rise to the deck, as before."""
    rng=f.rng
    # The old joists and boarding had vertices only at their ends, inside
    # the walls, so their baked occlusion darkened them all along; these are
    # cut finely, so the age and smoke of the timber is given here instead.
    # Round 2: clean timber a warmer, lighter brown (age .9, was .64) so
    # the black soot reads against it, not as shadow.
    def wood(c,warm,age=.9):
        base=(age*lin(c),age*lin(c)*(1.-.06*warm),age*lin(c)*(1.-.14*warm))
        return lambda X,Y,Z:sooty(mixc(base,TIMBER_SOOT,min(1.,ceiling_soot(X,Y))))
    thick=lambda X,Y:ceiling_soot(X,Y)>=SOOTED
    for x in joists():
        timber(f,'Wood','y',WALL_Y-.09,-.1235,x,JOIST_HW,3.339,DECK,wood(.71,1.),rng,
               sooted=('MeseSootWood',thick))
    for y in (-3.162,-6.032):
        timber(f,'Cedar','x',-5.06,5.06,y,.134,3.099,3.4,wood(.624,.5),rng,.3,.019,3.372,
               sooted=('MeseSootCedar',thick))
    deck=.85*lin(.817)
    def board(u,v):return sooty(mixc((deck,deck,deck),TIMBER_SOOT,min(1.,.97*ceiling_soot(u,v))))
    poly=cell(-WALL_X,WALL_Y,WALL_X,-.489)
    for x in joists():poly=poly.difference(cell(x-JOIST_HW,WALL_Y-.1,x+JOIST_HW,0.))
    for q in _pieces(poly,.2):
        u=sum(p[0] for p in q)/len(q);v=sum(p[1] for p in q)/len(q)
        quad(f,'MeseSootBoard' if ceiling_soot(u,v)>=SOOTED else 'FloorBoard',
             [(p[0],p[1],DECK-SKIN) for p in q],[board(*p) for p in q],(0.,0.,-1.))


# ------------------------------------------------------------ 2.8 fixes
def fixes(f):
    """The threshold joints showed the pale bedding (bright slivers): a dark
    joint fill now lies 5 mm under the slab tops. The knee braces end on
    stone corbels; the brace at the back of the left wall, whose foot fell
    in the window opening there, is left out and its girder end rests in
    the wall above the window."""
    rng=f.rng
    # Final round: grey dirt and lime in the slabs' own limestone. In the brown
    # mortar the joints looked like strips of wood. The fill lies 9 mm under the
    # slabs and ends where their street edge begins to slope: higher and longer
    # it came out of that slope as a brown line.
    f.box('MesePierStone',0,.0845,-.03,W,.381,.0140,c=.50)
    # Final round: one rounded, sooty stone each instead of two stacked boxes
    # (mese_room_upper); its top carries the brace foot (lowest at z 2.432) as before.
    from mese_room_upper import corbel
    for s,y in ((1,-3.162),(1,-6.032),(-1,-3.162)):
        f.beam('Wood',(s*4.992,y,2.495),(s*4.157,y,3.185),.146,.163,.748)
        corbel(f,s,y,rng)


# ------------------------------------------------------------ assembly
def shell(a,b):
    """Package 2a geometry generated after bake_shell (Bakehouse piece)."""
    floor(own(a,'MeseShellFloor'))
    walls(a)
    upper(a)
    front(a)
    ceiling(own(a,'MeseShellCeiling'))
    from mese_room_upper import beam
    beam(a)                            # final round: smoke on the wall beams
    fixes(own(a,'MeseShellFixes'))
    from mese_room_wall import dado
    dado(a)                            # final round: the red dado without its rail
    a.mesh.flush()
def views():
    """MeseShell: review stops for the shell details. Existing routes are
    not edited."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        d=hypot(v-y,u-x)
        pitch=degrees(atan2(hgt-1.695-z,d))
        angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseShell',[
        gaze('Piers',.95,1.55,-1.0,-.25,.75,62),
        gaze('Threshold',.75,.95,1.45,.05,0.,50),
        gaze('Floor',-.2,-3.75,.9,-5.75,0.,70),
        gaze('Kneading',.9,-3.0,5.0,-3.6,1.8,72),
        gaze('Ceiling',.2,-3.4,.7,-6.4,3.35,78),
        gaze('Front',-.5,-2.6,.2,-.3,2.6,80),
        gaze('Corbel',2.1,-1.8,5.0,-3.16,2.4,60),
        gaze('Night',.1,-1.6,.6,-7.6,2.3,78,True),
        # Round 2: the grease band on the left wall and the customers' path.
        gaze('Grease',-3.6,-1.4,-5.0,-3.9,1.2,72),
        gaze('Path',.35,.7,-1.9,-2.5,0.,64),
        # Round 3: the inside of the shop front from standing height by the
        # counter (lintel, spandrels and joist ends).
        gaze('Out',-1.9,-2.9,-.6,-.45,3.0,74)])
