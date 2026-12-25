"""Loft, windows and shop front of the Bakery on the Mese, Constantinople about 1150.

Package 2b: row 2.1 (the upper storey re-dressed as a loft), row 2.6 (wooden
lattices in the ground-floor windows) and row 2.7 (the shop front). Shop-local
metres, +Y towards the Mese, floor top z = 0 (the shop frame of bakehouse.py).

Evidence. The Book of the Eparch (18.3) wants bakeries in safe places "not
below dwellings" (grade A for the rule), so the storey over the oven is shown
as a store loft, not a home: the domestic shutters, curtains and bars are gone;
a loading door over the right bay and timber-framed ventilation slits take
their place (grade D for the loft and its form). The hoist over that door, with
its hanging sack, is our own invention and rests on no evidence: no Byzantine
example was found (grade E). The size and shape of the block, its string
courses and the hip roof are as before. The ground-floor windows get a wooden
lattice in place of the round iron bars (grade D) and, since the final round,
plank shutters (mese_shop_shutters; shutters and glass are better attested).
At the front, bread on a trestle board and in baskets, a flour-dusted threshold
with a groove for boards that close the shop at night, five such boards, and
faggots stacked by the pier (grade D). The same law names brushwood among the
stores of the city's residents, not of bakers; it is no evidence for faggots at a
baker's front. No sign or emblem: none of the period was found.

Random numbers. bake_shell still runs house.wood_window for the twelve old
windows, draws the window bars and the solid upper block, into mese_shell.sink
frames that share the Bakehouse generator and discard the geometry, so every
draw is made in the same order; the threshold slabs are drawn in place, only
their upper faces are kept back (SlabTops). Everything here is drawn through
mese_shell.own frames with their own random.Random(seedfor(key)) and appended
after the existing content of the Bakehouse and BakeryTables pieces. Collision:
one box, the bread table's (FRONT_BOX, final round).

The shop-front bread stands on the trestle board in the right bay (top z
FRONT_BOARD[4]), in the reed tray on it and in the reed basket on the
threshold. Package 3a restocked it with mese_bread's loaves, tied the
trestles together, moved the basket clear of the table's leg and softened
the change of density in the threshold meal.

Round 2 (after review).
- The loading door is a real opening: the solid block is now a shell with the
  same outer faces, and behind a reveal as deep as the wall lies a small store
  room of boards with filled sacks, dark towards the back.
- The hoist reads from the street: the door is .17 m lower, so the beam rests
  on its lintel and stands clear of the portico's rafters; a pulley block hangs
  under its end and a filled grain sack of undyed hemp hangs on the hook in
  front of the doorway.
- The vent frames are only a little wider than the slits (they read as "I").
- The meal on the threshold is painted into the stone: the slabs' own upper
  faces (no skin over them, so no edge can show) carry a texture in which a
  matt, cloudy film of meal lies on the same stone, in the same place and
  scale: patches in the lee of the floor flags, smeared about by feet.
- The bread tray is a shallow reed tray (the linen-lined one read as glazed).
"""
from mason import *
from finishes import writeimage
from bread import LOT,WIDTH,DEPTH
from street import streetFrame
from shapely.geometry import box as cell,Polygon
from mese_bakery import _s,faggot,quad,quad_poly,raw,rgba
from mese_shell import own,skin,timber

W,D=WIDTH,DEPTH
# The upper storey block (bake_shell): z 3.646 to 7.241, faces at y 0
# (street), y -D (back) and x -W/2 (left); the right side is the party wall.
BLOCK=(3.646,7.241,.845)       # bottom, top, plaster tint
# Each face as bake_shell sets it up: origin, turn, length. Local +y points
# out of the face, local x runs along it.
FACES={'front':(0.,0.,0.,W),'back':(0.,-D,180.,W),'left':(-W*.5,-D*.5,90.,D)}
COURSE_TOP=3.887       # top of the lower limestone string course
# The portico roof meets the street face: the underside of its wall plate is
# at z 6.196 (avenue.portico, east run: start+fall-.449, portico frame 0.049
# below the shop floor), the rafters higher still.
PORTICO_UNDERSIDE=6.196
# Loading door over the right bay: centre x, clear width, sill top, clear height.
DOOR=(3.406,1.06,3.95,1.35)
REVEAL=.42             # wall thickness seen in the doorway
# The loft room behind the door: x from, x to, back y, floor, underside of its
# boards, and the y of the joists that carry them.
ROOM=(2.3,4.62,-2.6,3.944,5.74,(-.8,-1.3,-1.8,-2.3))
# Hoist beam on the door's lintel: y inside, y outside, underside, height, half width.
HOIST=(-1.45,1.,5.475,.2,.088)
# Ventilation slits where the domestic windows were: (face, local x).
VENTS=[('front',u) for u in (-4.15,-2.45,-.6,.85,4.95)]+\
      [('back',u) for u in (-4.08,-1.36,1.36,4.08)]+\
      [('left',u) for u in (-2.88,0.,2.88)]
SLIT=(.2,4.62,.78)     # clear width, sill top, clear height
# Ground-floor windows as bake_shell builds them: wall frame, then
# (centre along the wall, width, sill, head) in that frame.
WINDOWS=(((-W*.5,-D*.5,0.,90.),((-.791,1.947,1.183,2.576),(2.006,1.243,1.607,2.63))),
         ((0.,-D,0.,180.),((-3.698,1.793,1.183,2.54),(3.441,2.013,1.29,2.672))))
# Front piers (centre x, half width of the foot block, mese_shell.pier).
PIERS=((-W*.5+.283,.333),(-1.409,.2425),(1.653,.2425),(W*.5-.283,.333))
# Shop front display in the right bay: board centre x, y, length, depth, top.
FRONT_BOARD=(3.10,-.36,1.70,.52,.78)
FRONT_BOX=(3.10,-.36,1.70,.52,.78)    # its collision box: x, y, width, depth, height (final round)
LEGS=1.06              # tone of its trestles: the top's wood (.68), a little darker
# Threshold (bake_shell: eight slabs, top z -.007, y -.113 to .315; the floor
# flags overlap them to about y -.01). Its texture holds two rows, the left and
# the right half of the threshold, each y Y0 to Y1. A plate of its own size is
# named Panel_* (surface_policy.addressing): clamped and always resident.
SLAB_TINT=.746
SLAB='MeseSlabStone'    # the slabs' stone, trodden limestone (final round: mese_shop_stone)
MEAL_MAP='Panel_MeseThresholdG'
MEAL_SEED='Panel_MeseThresholdC'    # the pattern chosen in package 2b
MEAL_Y=(-.106,.326)
MEAL_SIZE=(4096,1024)  # the whole image: along the half threshold, across both rows
SCANS=TEXTURES         # where the stone's own maps lie


def materials():
    """Register the package's finishes before any geometry uses them. The
    names are new; no existing recipe or texture is redefined."""
    if 'MeseThresholdStone' in surfaces:return
    import mese_shop_stone
    mese_shop_stone.materials()
    _threshold_maps(MEAL_MAP)
    finish('MeseThresholdStone',0xffffff,1.,1.,(1.,1.),colorMap=MEAL_MAP+'_C',
           normalMap=MEAL_MAP+'_N',armMap=MEAL_MAP+'_M')


# ------------------------------------------------------------ 2.1 the loft
def face(a,key):
    x,y,turn,length=FACES[key]
    return a.sub(x,y,0.,turn),length
def grey(v):return rgba(v,v,v)
def slit(t,u,rng):
    """A tall narrow ventilation slit with a timber lintel and jambs and a
    stone sill, each only a little wider than the opening. No shutter,
    curtain or bar. The dark is a thin panel whose back lies 1 cm inside the
    plaster face (clear of the 4 mm coplanar cut), 5 cm behind the frame."""
    w,z0,h=SLIT
    t.box('Dark',u,.005,z0,w,.03,h)
    t.box('Bedrock',u,.04,z0-.065,w+.13,.1,.065,.011,c=rng.uniform(.66,.74),chip=.6)
    t.box('Wood',u,.035,z0+h,w+.16,.09,.09,.009,c=rng.uniform(.55,.63),grain=1,offset=True)
    for s in (-1,1):
        t.box('Wood',u+s*(w*.5+.025),.03,z0,.05,.08,h,.006,c=rng.uniform(.52,.6),grain=3,offset=True)
def upper_block(f):
    """bake_shell's solid upper storey (its own box runs into the sink) as a
    shell with the same outer faces, material, tint and planar mapping, the
    street face left open at the loading door. Its corners stay where the old
    face had them, in the string course and the eaves; the new ones lie on
    the door's outline and are shared by the faces that meet there, so the
    baked occlusion (one value per corner) runs on without a step."""
    z0,z1,c=BLOCK
    x,w,sill,h=DOOR;head=sill+h
    f.box('ShopPlaster',0,-D*.5,z0,W,D,z1-z0,c=c,omit=(3,))
    def plaster(*pts):quad(f,'ShopPlaster',[(u,0.,v) for u,v in pts],shade(c),(0.,1.,0.))
    for far,near in ((-W*.5,x-w*.5),(W*.5,x+w*.5)):
        plaster((far,z0),(near,z0),(near,sill))
        plaster((far,z0),(near,sill),(near,head))
        plaster((far,z0),(near,head),(far,z1))
        plaster((far,z1),(near,head),(near,z1))
    for v0,v1 in ((z0,sill),(head,z1)):
        plaster((x-w*.5,v0),(x+w*.5,v0),(x+w*.5,v1),(x-w*.5,v1))
def loft_room(f,rng):
    """What the loading door opens on: a reveal of boards as deep as the
    wall, then a wider, higher store room. Skins facing into the room, cut
    small enough for the baked occlusion, their boards darkening away from
    the door; joists across the ceiling. Filled sacks stand on the floor
    (FlourStore1, the sack without a coloured repair)."""
    x,w,sill,h=DOOR
    xl,xr=x-w*.5,x+w*.5;head=sill+h
    x0,x1,yb,floor_,top,joists=ROOM
    away=lambda y:_s((-y-.1)/(-yb-.1))
    wood=lambda s,t:(s/.48,t/1.81)          # Wood and Cedar: grain along t
    plank=lambda s,t:(s/1.8,t/2.3)          # FloorBoard
    # Reveal: jambs (1 cm behind the posts of the frame), soffit.
    for s,xx in ((1,xl-.01),(-1,xr+.01)):
        skin(f,'Wood',cell(-REVEAL,sill-.01,0.,head+.02),lambda u,v:grey(.62-.3*away(3.*u)),.14,
             lambda u,v,xx=xx:(xx,u,v),(s,0.,0.),wood)
    skin(f,'Cedar',cell(xl-.02,-REVEAL,xr+.02,0.),lambda u,v:grey(.5-.25*away(3.*v)),.14,
         lambda u,v:(u,v,head+.006),(0.,0.,-1.),lambda u,v:wood(v,u))
    # The room: inside of the street wall, ends, back, boards above and below.
    inner=cell(x0,floor_,x1,top).difference(cell(xl-.01,sill-.01,xr+.01,head+.006))
    skin(f,'Wood',inner,lambda u,v:grey(.3),.6,lambda u,v:(u,-REVEAL,v),(0.,-1.,0.),wood)
    for s,xx in ((1,x0),(-1,x1)):
        skin(f,'Wood',cell(yb,floor_,-REVEAL,top),lambda u,v:grey(.5-.3*away(u)),.3,
             lambda u,v,xx=xx:(xx,u,v),(s,0.,0.),wood)
    skin(f,'Wood',cell(x0,floor_,x1,top),lambda u,v:grey(.3-.14*_s((v-floor_)/(top-floor_))),.3,
         lambda u,v:(u,yb,v),(0.,1.,0.),wood)
    skin(f,'FloorBoard',cell(x0,yb,x1,-REVEAL),lambda u,v:grey(.7-.4*away(v)),.3,
         lambda u,v:(u,v,floor_),(0.,0.,1.),plank)
    skin(f,'FloorBoard',cell(x0,yb,x1,-REVEAL),lambda u,v:grey(.52-.34*away(v)),.3,
         lambda u,v:(u,v,top),(0.,0.,-1.),plank)
    for y in joists:
        timber(f,'Wood','x',x0,x1,y,.06,top-.15,top,lambda X,Y,Z:grey(.5-.32*away(Y)),rng)
    # Sacks: one just inside the sill, the rest behind it.
    for u,y,k in ((xl+.3,-.34,.86),(x+.06,-.86,.97),(xl-.16,-1.08,1.),(xr+.12,-1.3,.95),(x-.12,-1.62,1.)):
        f.instance('FlourStore1',u,y,floor_ if y<-REVEAL else sill,rng.uniform(0.,360.),k,38.)
def leaf(f,w,h,thick,sgn,rng):
    """One plank leaf in frame f: hinge edge on the local z axis, the leaf
    runs to local x = sgn*w; local +y is its outer face when shut. Vertical
    boards, two ledges on the inner face, strap hinges on the outer face."""
    n=4
    for k in range(n):
        f.box('Wood',sgn*(k+.5)*w/n,0.,0.,w/n-.005,thick,h,.004,c=rng.uniform(.5,.66),grain=3,offset=True)
    for zb in (.17*h,.83*h):
        f.box('Cedar',sgn*w*.5,-thick*.5-.012,zb-.05,w-.07,.024,.1,.004,c=.52,grain=1)
        f.box('Iron',sgn*w*.4,thick*.5+.004,zb-.022,w*.74,.008,.044,.002,c=.55)
        f.rod('Iron',(0.,thick*.5+.008,zb-.03),(0.,thick*.5+.008,zb+.03),.014,c=.5,n=6)
def loading_door(a,rng):
    """Two-leaf loading door on the street face over the right bay, both
    leaves open outwards; a plank sill on the string course, running back
    through the wall."""
    x,w,z0,h=DOOR
    a.box('Pine',x,.5*(.155-REVEAL),COURSE_TOP-.002,w+.26,.155+REVEAL,z0-COURSE_TOP+.002,.01,c=.62,grain=1,offset=True)
    for s in (-1,1):
        a.box('Wood',x+s*(w*.5+.06),.07,z0,.12,.16,h,.01,c=.58,grain=3,offset=True)
    a.box('Cedar',x,.075,z0+h,w+.38,.17,HOIST[2]-z0-h,.012,c=.6,grain=1,offset=True)
    hinge=.13
    for s,angle in ((-1,148.),(1,157.)):
        # Left leaf hinged at the left jamb turns anticlockwise, right leaf
        # clockwise, both out over the portico.
        f=a.sub(x+s*w*.5,hinge,z0+.01,angle if s<0 else -angle)
        leaf(f,w*.5-.004,h-.02,.045,-s,rng)
def hoist(a,rng):
    """Hoist beam bedded on the door's lintel, clear of the portico roof. A
    pulley block hangs from an iron strap at its end; the rope runs over the
    sheave, its hauling end back into the doorway to a cleat on the jamb,
    its other end to a hook, on which a filled sack hangs by its tied neck."""
    x,w,sill,h=DOOR
    y0,y1,z0,hh,hw=HOIST
    assert z0+hh<PORTICO_UNDERSIDE-.4 and z0>=sill+h+.12
    timber(a,'Wood','y',y0,y1,x,hw,z0,z0+hh,lambda X,Y,Z:grey(.66),rng,.25,.012,top=z0+hh)
    # Sawn end, and an iron band round it.
    b=.012
    end=[(-hw,b),(-hw+b,0.),(hw-b,0.),(hw,b),(hw,hh-b),(hw-b,hh),(-hw+b,hh),(-hw,hh-b)]
    quad_poly(a,'MeseEndGrain',[(x+u,y1,z0+v) for u,v in end],
              [(.25+.42*u/(2*hw),.25+.42*(v-.5*hh)/hh) for u,v in end],(0.,1.,0.),grey(.62))
    a.box('Iron',x,y1-.07,z0-.005,2*hw+.01,.045,hh+.01,.003,c=.5)
    # The pulley block: two cheeks and a sheave on an iron pin.
    yb=y1-.16;axle=z0-.24;r=.075
    a.rod('Iron',(x,yb,z0+.01),(x,yb,axle+.12),.012,c=.45,n=6)
    a.box('Iron',x,yb,axle+.128,.1,.035,.012,.002,c=.45)
    # Rounded cheeks, joined above and below the sheave.
    side=a.sub(x,yb,axle,90.)
    egg=[(.1*cos(t)*(1.-.1*sin(t)),.135*sin(t)) for t in (tau*i/22 for i in range(22))]
    for s in (-1,1):side.profile('Wood',egg,s*.036,.024,c=.5)
    for zc in (.092,-.12):side.box('Wood',0.,0.,zc,.075,.05,.03,.006,c=.46)
    a.rod('Wood',(x-.023,yb,axle),(x+.023,yb,axle),r,c=.6,n=16)
    a.rod('Iron',(x-.056,yb,axle),(x+.056,yb,axle),.011,c=.45,n=6)
    R=.0135;rr=r+R;prev=None
    for k in range(13):
        t=pi*k/12
        p=(x,yb-rr*cos(t),axle+rr*sin(t))
        if prev:a.rod('Rope',prev,p,R,c=.72,n=7)
        prev=p
    cleat=(x+w*.5-.05,-.1,sill+.62)
    a.rod('Rope',(x,yb-rr,axle),cleat,R,c=.72,n=7)
    a.box('Wood',x+w*.5-.02,cleat[1],cleat[2]-.09,.05,.05,.18,.006,c=.5,grain=3)
    for k in range(3):
        a.rod('Rope',(cleat[0]+.004,cleat[1]-.036,cleat[2]-.03+.022*k),(cleat[0]+.004,cleat[1]+.036,cleat[2]-.012+.022*k),R,c=.7,n=6)
    yh=yb+rr;top=axle-.2
    a.rod('Rope',(x,yh,axle),(x,yh,top),R,c=.72,n=7)
    # Iron hook: a shank and a curled bill through the sack's rope.
    a.rod('Iron',(x,yh,top+.02),(x,yh,top-.06),.011,c=.45,n=6)
    prev=(x,yh,top-.06)
    for k in range(1,9):
        t=pi*k/8
        p=(x,yh+.04*(1.-cos(t)),top-.06-.045*sin(t))
        a.rod('Iron',prev,p,.0095,c=.45,n=6);prev=p
    hung_sack(a,x,yh+.035,top-.12,.69,.18,rng)
def hung_sack(f,x,y,z,height,radius,rng):
    """A filled grain sack of undyed hemp hanging from z by its tied neck: the
    cloth falls from the tie in deep pleats that open out over the belly, and
    ends in a sewn bottom seam with two blunt ears, the middle of the seam
    sagging under the load. One closed surface with smooth normals; its own
    tone, so it does not pass for one of the shop's white flour sacks."""
    from scipy.interpolate import PchipInterpolator
    n,m=96,60
    # share of the height below the top: half width along the seam, across it
    prof=[(0.,.33,.33),(.018,.4,.4),(.045,.3,.3),(.075,.155,.155),(.095,.125,.125),(.115,.15,.15),
          (.16,.33,.31),(.23,.55,.5),(.32,.74,.67),(.44,.88,.8),(.57,.96,.88),(.69,1.,.92),(.79,1.,.88),
          (.87,.985,.76),(.93,.95,.58),(.97,.91,.36),(.99,.87,.17),(1.,.84,0.)]
    shape=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,m))
    p1,p2,p3,p4=(rng.uniform(0.,tau) for _ in range(4))
    P=np.empty((m,n,3));valley=np.zeros((m,n))
    for k,(t,rx,ry) in enumerate(shape):
        pleat=.19*exp(-((t-.19)/.12)**2)+.06*exp(-((t-.42)/.17)**2)
        belly=_s((t-.3)/.25)*(1.-_s((t-.9)/.1))
        for j in range(n):
            q=tau*j/n
            # Nine or so uneven pleats: round ridges between narrow creases.
            ridge=abs(cos(4.5*q+.55*sin(2.*q+p1)+.6*t+p2))
            valley[k,j]=(1.-ridge)**1.6*min(1.,pleat/.075)
            d=1.+pleat*(ridge-.62)
            d+=belly*(.032*sin(3.*q+4.*t+p3)+.026*sin(5.*q-7.*t+p4)+.02*sin(2.*q+17.*t+p1))
            # A few slack wrinkles pulled across between the ears.
            slack=(.35+.65*_s(.5+.9*sin(q+p4)))*_s((t-.56)/.16)*(1.-_s((t-.93)/.06))
            d+=.034*slack*sin(44.*t+2.6*sin(q+p2)+1.5*cos(3.*q+p1))
            ear=_s((t-.86)/.12)*abs(cos(q))**14
            P[k,j]=(radius*d*rx*cos(q)*(1.+.1*ear),radius*d*ry*sin(q),
                    -height*t*(1.-.085*_s((t-.8)/.2)*cos(q)**2)+.013*(1.-_s(t/.06))*cos(9.*q+p2))
    N=np.cross(np.roll(P,-1,axis=1)-np.roll(P,1,axis=1),np.gradient(P,axis=0))
    if (N[m//2]*P[m//2]*[1.,1.,0.]).sum()<0:N=-N
    N/=np.maximum(1e-9,np.linalg.norm(N,axis=2,keepdims=True));N[-1]=(0.,0.,-1.)
    turn=radians(rng.uniform(18.,34.));c,s=cos(turn),sin(turn)
    R=np.array([[c,s,0.],[-s,c,0.],[0.,0.,1.]])
    P=P@R;N=N@R
    def tone(k,j):
        t=shape[k][0];j%=n
        # Soiled towards the foot, where sacks stand on floors, and greyer in
        # its lowest quarter: the sunlit street lights that end from below,
        # and without the grey it glows orange like a lantern.
        foot=_s((t-.5+.05*sin(3.*tau*j/n+p1))/.42)
        grey_=_s((t-.72)/.2)
        v=(.96-.3*exp(-((t-.1)/.035)**2))*(1.-.5*valley[k,j])*(1.-.6*foot)
        v*=1.+.05*sin(9.*t+3.*sin(tau*j/n+p3))
        return rgba((.66-.11*grey_)*v,.575*v,(.455+.065*grey_)*v)
    for k in range(m-1):
        for j in range(n):
            ids=[(k,j),(k+1,j),(k+1,(j+1)%n),(k,(j+1)%n)]
            pts=[tuple(P[i]+[x,y,z]) for i in ids]
            uv=[(j_*4.5/n,height*shape[k_][0]*2.78) for k_,j_ in ((k,j),(k+1,j),(k+1,j+1),(k,j+1))]
            quad(f,'Sackcloth',pts,[tone(*i) for i in ids],tuple(sum(N[i] for i in ids)),uv,[tuple(N[i]) for i in ids])
    for k in range(4):
        f.ring('Rope',x,y,z-height*.095+.011*(k-1.5),radius*.14+.002,.0075,20,6,c=.62)
    for s_ in (-1,1):
        f.rod('Rope',(x+s_*.028,y,z-height*.09),(x+s_*.01,y+s_*.01,z+.03),.0085,c=.66,n=6)
def loft(a):
    """Row 2.1 on the Bakehouse piece."""
    f=own(a,'MeseFrontLoft');rng=f.rng
    upper_block(f)
    for key,u in VENTS:
        t,_=face(f,key)
        slit(t,u,rng)
    loading_door(f,rng)
    loft_room(f,rng)
    hoist(f,rng)
    a.mesh.flush()


# --------------------------------------------------- 2.6 window lattices
def lattice(p,x,d,z,head,rng):
    """Diagonal lattice of square laths in a lath frame, set in the plane of
    the old bars (mid-wall, local y -.187) between jambs, sill and lintel. The
    frame runs 5 mm into them, so no face lies on theirs."""
    Y=-.187;fw=.05
    u0,u1=x-d*.5+.0695-.005,x+d*.5-.0695+.005
    v0,v1=z+.018-.005,head-.023+.005
    tone=lambda:rng.uniform(.56,.66)
    p.box('Wood',.5*(u0+u1),Y,v0,u1-u0,fw,fw,.005,c=tone(),grain=1)
    p.box('Wood',.5*(u0+u1),Y,v1-fw,u1-u0,fw,fw,.005,c=tone(),grain=1)
    for u in (u0+fw*.5,u1-fw*.5):
        p.box('Wood',u,Y,v0+fw,fw,fw,v1-v0-2*fw,.005,c=tone(),grain=3)
    # Laths at 45 degrees both ways, half lapped (one set in front), ending
    # on the centre lines of the frame laths.
    a0,a1,b0,b1=u0+fw*.5,u1-fw*.5,v0+fw*.5,v1-fw*.5
    spacing=.215*sqrt(2.)
    uc,vc=.5*(a0+a1),.5*(b0+b1)
    for sgn,dy in ((1.,.015),(-1.,-.015)):
        kc=vc-sgn*uc
        ks=[(b0-sgn*a0),(b0-sgn*a1),(b1-sgn*a0),(b1-sgn*a1)]
        kmin,kmax=min(ks),max(ks)
        n=int((kmax-kmin)/spacing)+2
        for i in range(-n,n+1):
            k=kc+(i+.5)*spacing
            if not kmin<k<kmax:continue
            # v = sgn*u + k inside [a0,a1] x [b0,b1]
            lo,hi=a0,a1
            ua,ub=(b0-k)/sgn,(b1-k)/sgn
            lo=max(lo,min(ua,ub));hi=min(hi,max(ua,ub))
            if hi-lo<.03:continue
            P=(lo,Y+dy,sgn*lo+k);Q=(hi,Y+dy,sgn*hi+k)
            p.beam('Wood',P,Q,.028,.034,c=tone())
def lattices(a):
    """Row 2.6 on the Bakehouse piece: the four ground-floor windows."""
    f=own(a,'MeseFrontLattice');rng=f.rng
    for (x,y,z,turn),wins in WINDOWS:
        p=f.sub(x,y,z,turn)
        for u,d,sill,head in wins:lattice(p,u,d,sill,head,rng)
    a.mesh.flush()
    # Final round: plank shutters, on generators of their own.
    import mese_shop_shutters
    mese_shop_shutters.shutters(a)


# ------------------------------------------------- 2.7 floured threshold
def _noise(shape,rng,sx,sy):
    """Unit-variance noise blurred by a gaussian of sx texels along the
    columns' axis and sy across the rows (FFT)."""
    ny,nx=shape
    w=rng.standard_normal(shape)
    fy=np.fft.fftfreq(ny)[:,None];fx=np.fft.fftfreq(nx)[None,:]
    out=np.real(np.fft.ifft2(np.fft.fft2(w)*np.exp(-2.*pi*pi*((fx*sx)**2+(fy*sy)**2))))
    return out/max(1e-9,out.std())
def _sm(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def sole(u,v,side):
    """The print of a flat leather sole, 0..1: soft at the rim, faint under
    the waist. v runs to the toe, u across; side -1 left foot, 1 right."""
    from scipy.interpolate import PchipInterpolator as curve
    at=(-.13,-.112,-.085,-.05,-.015,.025,.06,.09,.113,.13)
    vv=np.clip(v,-.13,.13)
    half=curve(at,(.008,.025,.031,.029,.026,.034,.041,.039,.028,.008))(vv)
    line=side*curve((-.13,-.02,.04,.13),(-.001,.004,.004,-.006))(vv)
    press=curve((-.13,-.09,-.03,.03,.075,.13),(.8,1.,.3,.7,1.,.6))(vv)
    return _sm(1.25-np.sqrt(((u-line)/half)**2+np.maximum(0.,(np.abs(v)-.118)/.012)**2))*press
# Prints of feet on the threshold: x, y of the middle, turn (0 walks out to
# the street, 180 in), foot, strength (above 0: meal carried on the sole,
# below 0: meal lifted off the film).
PRINTS=((-.78,.165,12.,-1,.3),(.5,.15,7.,-1,-.42),(.86,.175,-9.,1,.34),(-.33,.155,188.,1,-.38),
        (2.84,.165,6.,1,.28),(3.5,.15,-10.,-1,-.34))
MEAL_SALT='q'             # of the variants looked at, the one that lies best
def meal(X,Y,rng):
    """Cover of meal on the threshold, 0..1, over a grid of shop points.
    Meal is spilt where sacks and bread are carried through: most in the
    central bay, then the right bay, little in the left bay. A cloudy film,
    dense enough in places to hide the stone, that gathers in patches in the
    lee of the flags' edge, round the pier feet and in the joints; feet have
    drawn it out in short smears and left or lifted a few prints; it thins
    to bare stone towards the street edge."""
    px,py=X[0,1]-X[0,0],Y[1,0]-Y[0,0]
    noise=lambda sx,sy:_noise(X.shape,rng,sx/px,sy/py)
    film=.5+.2*noise(.17,.11)+.14*noise(.05,.044)+.075*noise(.016,.016)
    # Package 3a: thinner in the side bays by a fade behind each pier's foot
    # (it changed at one x and left a bright bar beside the slab joint).
    film-=.5*(1.-_sm((X+1.60)/.38))+.08*_sm((X-1.46)/.38)
    film-=.32*_sm((Y+.01)/.3)
    # Smears of feet: some spread the meal, some wipe the stone.
    picks=random.Random(seedfor(MEAL_SEED+'Smears'+MEAL_SALT))
    fibre=noise(.003,.003)
    for k in range(84):
        sx,sy=picks.uniform(X.min(),X.max()),picks.uniform(-.02,.3)
        turn=picks.gauss(0.,28.);size=picks.uniform(.07,.15);wide=picks.uniform(.015,.038)
        push=picks.uniform(.15,.33)*(1. if picks.random()<.42 else -1.);bend=picks.uniform(-1.4,1.4)
        near=np.abs(X[0]-sx)<.3
        x_,y_=X[:,near]-sx,Y[:,near]-sy
        c,s_=cos(radians(turn)),sin(radians(turn))
        v=-x_*s_+y_*c;u=x_*c+y_*s_+bend*v*v
        film[:,near]+=push*np.exp(-(u/wide)**2-(np.abs(v)/size)**3)*(1.+.3*fibre[:,near])
    # Banks in patches: against the flags, round the pier feet, in the joints.
    uneven=np.clip(.3+.75*noise(.075,.2),0.,1.5)
    reach=np.clip(.022+.012*noise(.06,9.),.006,.06)
    film+=.42*np.exp(-(np.maximum(Y-.002,0.)/reach)**2)*uneven
    for cx,hw in PIERS:
        d=np.maximum(np.maximum(cx-hw-X,X-cx-hw),0.)
        film+=.32*np.exp(-(d/.045)**2)*uneven
    for i in range(9):
        film+=.2*np.exp(-((X-W*(i/8-.5))/.025)**2)
    patchy=np.clip(.85+.3*noise(.018,.018)+.2*fibre,0.,1.3)
    for fx,fy,turn,side,k in PRINTS:
        near=np.abs(X[0]-fx)<.2
        c,s_=cos(radians(turn)),sin(radians(turn))
        u=(X[:,near]-fx)*c+(Y[:,near]-fy)*s_;v=-(X[:,near]-fx)*s_+(Y[:,near]-fy)*c
        film[:,near]+=k*sole(u,v,side)*patchy[:,near]
    # Bare under the flags (a gap between two of them shows a little of it)
    # and towards the street, along a ragged line.
    film-=1.1*_sm((-.013-Y)/.01)+.95*_sm((Y-.215+.03*noise(.05,.2))/.1)
    grain=noise(.0016,.0016)
    cover=.12*_sm((film+.1)/.4)+.78*_sm((film-.1)/.88+.04*grain)
    loose=np.clip(grain-2.1,0.,1.)*_sm((film+.25)/.5)
    return np.clip(np.maximum(cover*(1.+.05*grain),.65*loose),0.,.9)
def _threshold_maps(key):
    """The slab tops' own stone (SLAB, at the very place and scale planar
    mapping gives it, dirty and trodden: slab_wear) with the meal laid over
    it: colour blended in linear light, relief smoothed, the meal dead matt."""
    paths=[TEXTURES/(key+s) for s in ('_C.png','_N.png','_M.png')]
    if all(p.exists() for p in paths):return
    import cv2
    rng=np.random.default_rng(seedfor(MEAL_SEED+MEAL_SALT))
    from mese_shop_stone import slab_wear,groove
    base=surfaces[SLAB];mx,my=base['metres']
    maps=[cv2.cvtColor(cv2.imread(str(SCANS/(base[k]+'.png')),cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB).astype('f4')
          for k in ('colorMap','normalMap','armMap')]
    a=streetFrame(None).sub(*LOT)
    nu,nv=MEAL_SIZE[0],MEAL_SIZE[1]//2
    lin=lambda v:np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92)
    enc=lambda v:np.where(v>.0031308,1.055*np.maximum(v,1e-9)**(1/2.4)-.055,12.92*v)
    rows=[[],[],[]]
    whole=np.meshgrid(((np.arange(2*nu)+.5)/(2*nu)-.5)*W,MEAL_Y[0]+(np.arange(nv)+.5)/nv*(MEAL_Y[1]-MEAL_Y[0]))
    cover=meal(*whole,rng)              # one field, so nothing jumps at the middle joint
    worn=slab_wear(*whole);cut,shade_=groove(*whole);worn=worn*(1.-shade_[...,None])
    cover=cover*(1.-.62*shade_)         # meal lies in it too, and keeps its place
    for part in (np.s_[:,:nu],np.s_[:,nu:]):
        X,Y=(g[part] for g in whole)
        o=cover[part][...,None]
        n=maps[0].shape[0]
        U=((a.x+X*a.c-Y*a.s)/mx%1.)*n-.5;V=((a.y+X*a.s+Y*a.c)/my%1.)*n-.5
        C,N,M=(cv2.remap(np.pad(m,((1,1),(1,1),(0,0)),'wrap'),(U+1.).astype('f4'),(V+1.).astype('f4'),cv2.INTER_LINEAR) for m in maps)
        stone=lin(C/255.)*np.array(base['color'])*SLAB_TINT**(1./2.2)*worn[part]
        soft=_noise(X.shape,rng,30.,18.)[...,None];fine=_noise(X.shape,rng,1.1,1.1)[...,None]
        white=lin(np.array([230.,217.,193.])/255.)*(1.+.035*soft+.03*fine)
        rows[0].append(np.clip(enc(np.clip(stone*(1.-o)+white*o,0.,1.)),0,1)*255.)
        # Relief: the texture's axes turn from the world's to the shop's.
        nx,ny=N[...,0]/127.5-1.,N[...,1]/127.5-1.
        nx,ny=nx*a.c+ny*a.s,-nx*a.s+ny*a.c
        k=1.-.9*o[...,0]
        lump=.35*o[...,0]*_noise(X.shape,rng,4.,4.)+.5*o[...,0]
        nx=nx*k-.09*np.gradient(lump,axis=1);ny=ny*k-.09*np.gradient(lump,axis=0)
        nx=nx+4.*np.gradient(cut[part],axis=1);ny=ny+4.*np.gradient(cut[part],axis=0)
        nz=np.sqrt(np.clip(1.-nx*nx-ny*ny,.05,1.))
        rows[1].append(127.5+127.5*np.dstack([nx,ny,nz]))
        rough=M[...,1]*(1.-o[...,0])+247.*o[...,0];ao=M[...,0]*(1.-o[...,0])+252.*o[...,0]
        rows[2].append(np.dstack([ao,rough,0.*ao]))
    for p,r in zip(paths,rows):writeimage(p,np.vstack(r))
class SlabTops:
    """Stands in for the piece while bake_shell draws the threshold slabs:
    same generator, same geometry, but the faces that look up (the top and
    its bevels) are kept here for threshold(), which lays them again with
    their painted texture."""
    kept=[]
    def __init__(self,mesh):self._mesh=mesh
    def __getattr__(self,k):return getattr(self._mesh,k)
    def face(self,mat,pts,uv=None,n=None,color=(255,255,255,255),detail=None,rev=False):
        nrm=unit(cross(minus(pts[1],pts[0]),minus(pts[2],pts[0])))
        if nrm[2]>.3:self.kept.append(list(pts))
        else:self._mesh.face(mat,pts,uv,n,color,detail,rev)
def slab_tops(a):
    SlabTops.kept.clear()
    return a.sub(mesh=SlabTops(a.mesh))
def threshold(a):
    """Row 2.7: the upper faces of the eight threshold slabs, exactly where
    they were, in the stone-and-meal texture. The part in front of the floor
    flags is cut small so the baked occlusion is true to the place."""
    assert SlabTops.kept,'bake_shell draws the threshold slabs through slab_tops'
    def shop(p):
        dx,dy=p[0]-a.x,p[1]-a.y
        return dx*a.c+dy*a.s,-dx*a.s+dy*a.c,p[2]-a.z
    white=raw(1.,1.,1.)
    for face_ in SlabTops.kept:
        P=[shop(p) for p in face_]
        xm=sum(p[0] for p in P)/len(P);r=0 if xm<0. else 1
        def uv(x,y,r=r):
            return ((x+W*.5*(1-r))/(W*.5),.5*r+.5*(y-MEAL_Y[0])/(MEAL_Y[1]-MEAL_Y[0]))
        n=unit(cross(minus(P[1],P[0]),minus(P[2],P[0])))
        z=lambda x,y,p=P[0],n=n:p[2]-(n[0]*(x-p[0])+n[1]*(y-p[1]))/n[2]
        poly=Polygon([p[:2] for p in P]).buffer(0)
        x0,y0,x1,y1=poly.bounds
        # Final round: under the flags the slab dips by 13 mm. It stood higher than
        # their worn edges and showed as a pale notch at the end of every joint.
        dip=lambda v:.013*_s((-.017-v)/.011)
        for part,step in ((poly.intersection(cell(x0-1.,-1.,x1+1.,-.028)),.4),(poly.intersection(cell(x0-1.,-.028,x1+1.,-.017)),.4),(poly.intersection(cell(x0-1.,-.017,x1+1.,1.)),.045)):
            if part.is_empty or part.area<1e-9:continue
            skin(a,'MeseThresholdStone',part,lambda u,v:white,step,lambda u,v:(u,v,z(u,v)-dip(v)),n,uv)
    SlabTops.kept.clear()
    a.mesh.flush()
    # Final round: some of the boards that close the front at night.
    import mese_shop_shutters
    mese_shop_shutters.boards(a)


# ------------------------------------------------- 2.7 bread at the front
def trestle_board(f,cx,cy,length,depth,top,rng):
    """A thick plank on two trestles, its long side to the street."""
    f.box('Pine',cx,cy,top-.05,length,depth,.05,.008,c=.68,grain=1,offset=True)
    for s in (-1,1):
        x=cx+s*(length*.5-.24)
        # Final round: the wood of the top, a little darker (was the grey Wood,
        # which stood blue-black in the table's shade). Same draws.
        f.box('Pine',x,cy,top-.12,.08,depth-.06,.07,.006,c=LEGS*rng.uniform(.52,.6),grain=2,offset=True)
        for t in (-1,1):
            f.beam('Pine',(x,cy+t*(depth*.5-.05),0.),(x,cy+t*.07,top-.12),.06,.06,c=LEGS*rng.uniform(.5,.58))
    # Package 3a: a cross rail in each trestle, let into its legs, carries the
    # ends of the stretcher (which touched nothing). Fixed tints, no draws.
    for s in (-1,1):
        x=cx+s*(length*.5-.24)
        f.beam('Pine',(x,cy-.165,.26),(x,cy+.165,.26),.045,.055,c=LEGS*.54)
        f.rod('Pine',(x+s*.035,cy,.26),(x-s*.03,cy,.26),.013,c=LEGS*.62,n=8)
    f.beam('Pine',(cx-length*.5+.24,cy,.26),(cx+length*.5-.24,cy,.26),.05,.05,c=LEGS*.55)
def loaves(f,spots,rng,limit=42.):
    """Loaves: (x, y, z, mesh, scale, turn); without a turn one draw gives it.
    A spot without a mesh only takes its draw."""
    for x,y,z,key,k,*turn in spots:
        a=rng.uniform(0.,360.)
        if key:f.instance(key,x,y,z,turn[0] if turn else a,k,limit)
def display(a,b):
    """Row 2.7 on the BakeryTables piece: bread at the front of the right bay,
    faggots against the right edge pier. Out of every walking way:
    the central bay, the portico, the guide stand and the window bench are
    untouched, and nothing comes within 0.31 m of a review stop."""
    f=own(a,'MeseFrontDisplay');rng=f.rng
    cx,cy,length,depth,top=FRONT_BOARD
    trestle_board(f,cx,cy,length,depth,top,rng)
    # A shallow reed tray heaped with small rolls at the board's left end.
    # Package 3a: new bread everywhere; the turns below are still drawn one per
    # old loaf, so the faggots after them keep their shape. The baskets are
    # drawn as far as the bread in them.
    tx,ty=cx-length*.5+.37,cy
    f.instance('MeseTray',tx,ty,top+.0005,41.,1.,42.)          # package 3b: a real tray
    turn=[rng.uniform(0.,360.) for k in range(5)]
    f.instance('MeseRollHeap',tx,ty,top+.001,turn[0],1.,42.)
    # On the bare board: bran loaves behind, white loaves and rings in front;
    # the last is broken open, its halves one behind the other at the end.
    rows=[]
    for j,(y,keys) in enumerate(((cy-.13,('MeseLoaf3','MeseRingLoaf','MeseLoaf4',None)),
                                 (cy+.13,('MeseLoaf0','MeseLoaf1','MeseRingLoaf','MeseLoafBroken')))):
        for i,key in enumerate(keys):
            x=cx-.12+.25*i+.05*j
            rows.append((x-.015,y+.005,top+.001,key,.74,0.) if key=='MeseLoafBroken' else (x,y,top+.001,key,.76 if key!='MeseRingLoaf' else .74))
    rows+=[(cx+.02,cy+.005,top+.066,'MeseLoaf2',.72),(cx+.50,cy-.10,top+.062,'MeseLoaf3',.70)]
    loaves(f,rows,rng)
    # A tall reed basket of ring rolls on the threshold, between the table's
    # leg and the pier's foot.
    bx,by=cx-length*.5+.05,.06
    f.instance('MeseBasket0',bx,by,-.007,rng.uniform(0.,360.),1.,42.)
    turn=[rng.uniform(0.,360.) for k in range(7)]
    f.instance('MeseRingHeap',bx,by,-.007,turn[0],1.,42.)
    # Faggots stacked in the open against the edge pier's inner side.
    # (Placed clear of the folded shop leaf, which package C moved farther in.)
    for x0,z0,y0,y1 in ((4.63,0.,-.62,.14),(4.41,0.,-.6,.16),(4.52,.18,-.64,.12)):
        faggot(f,(x0,y0,z0),(x0,y1,z0),rng)
    # Final round: the table is solid (the contributor: "as it stands"); the basket of
    # rings and the faggots are not. The only collision this module adds.
    x,y,w,d,h=FRONT_BOX;b.box('Collision',x,y,0.,w,d,h)
    a.mesh.flush()


# --------------------------------------------------------- review views
def views():
    """MeseFront: review stops for the loft, the windows and the shop front.
    Existing routes are not edited. The roof vent of package 1 cannot be
    seen from any walkable point (the back eave hides it), so no stop aims
    at it; Back shows the loft's back face and roof."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        d=hypot(v-y,u-x)
        pitch=degrees(atan2(hgt-1.695-z,d))
        angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseFront',[
        gaze('Loft',3.4,9.2,3.1,0.,4.9,62,z=-.086),
        gaze('Hoist',2.2,2.6,3.35,.3,5.1,62,z=-.059),
        gaze('Display',2.3,2.2,3.2,-.35,.75,60,z=-.059),
        gaze('Fuel',3.3,1.6,4.6,-.25,.35,58,z=-.059),
        gaze('Meal',.6,1.25,.9,.1,0.,62,z=-.059),
        gaze('Lattice',-2.95,-1.95,-5.0,-2.31,2.1,62),
        gaze('Back',1.0,-13.0,.4,-8.6,5.6,72,z=-.109),
        gaze('Side',-9.0,-3.5,-5.44,-4.3,5.0,72,z=-.059),
        gaze('Doorway',2.52,5.03,3.42,0.,4.8,46,z=-.055),
        gaze('Night',1.6,2.7,2.4,-.3,1.9,76,True,z=-.059)])
