"""Lamps, wall niche and air of the Bakery on the Mese (package 4).

What is known of lamps about 1150, and what is not (grades as in
Docs/HISTORICAL_SOURCES.md; research: third audit, December 2026):
- Which lamps a bakery or a shop had, where they hung and how many, no source
  says: places, number and light are ours (D).
- Glass lamp: round body, funnel neck, small foot, about 13 cm high, hung on
  three chains by small glass handles. A piece of one, greenish glass full of
  bubbles, its strip ending in a loop handle, lay in the storeroom beside the
  oven of the bakery excavated at Kherson; whether it was used there is not
  certain (Golofast and Ryzhov 2003; B for the form, B/C for a bakery). The
  same type is known from Constantinople, 11th to early 13th century (Hayes,
  Sarachane 2, cited there), and from Aigai, Demre, Hierapolis, Pergamon,
  Amorium and Sardis, mostly from churches (Cakmakci 2017). Its height follows
  older pieces of the same shape.
- Filling: lamps of a convent in the city were "filled with oil and water"
  (Kecharitomene typikon, about 1110 to 1116; A). Olive oil is attested for
  the lamps of a hospital in the city in 1136 (Pantokrator typikon; A);
  nothing names the oil of a bakery. Float and wick holder are a choice (D).
- Rod and chains: a lamp holder of bronze, a rod with a loop, two links and a
  hook, lay in a street of the same quarter at Kherson (B).
- Wall spike: plain forged iron with an upturned hook. Spike and hook are
  those of a costly wall bracket of the 11th century, an openwork leaf scroll
  of copper alloy (Met 1979.349; B); this plain form is D.
- Clay lamp: wheel-made open bowl with an oil chamber in its middle, a wick
  hole towards a pinched spout and a loop handle; bowl 6.9 to 8 cm across,
  2.3 to 3.4 cm high, unglazed light red clay. Amorium, 10th to 11th century;
  Corinth and Yumuktepe, 11th to 12th (Kurt 2025). B. The grain room of the
  Kherson bakery had a niche in its wall (B); a lamp in one is D.
- Strength: copies of single oil lamps give .25 to 1.7 candela, about a candle
  (Moullou, Doulos and Topalis 2015; C). The lamp by the scales stays
  within that (.3); the lamps beside the oven and in the niche give less (.08).
  The two hanging ones (1.8 and 2.0) stand just above it, for the sake of the
  faces.
- The lamp beside the oven burns by day because we want light there. That is
  an interpretation, not known practice: light was one of the bakers' costs
  (Book of the Eparch 18.1).
The flames are pieces of their own with the style Wick, so they show at night
only. Nothing here draws from a generator of an existing piece.
"""
from mason import *
from finishes import clone
import mese_rig

HANG=[(-2.54,-3.62,2.30,3.632),(2.773,-3.133,2.30,3.632)]     # x, y, foot of the glass, joist
# Two spikes in the walls. Each lamp hangs REACH in front of the wall.
REACH=.396
BRACKET=(-5.009,-3.92,1.872)                                  # wall face, y, foot of the glass; clear of the steelyard
# The second is in the back wall, left of the oven. No daylight reaches that
# corner, so its lamp burns by day as well: its flame has no style.
BYOVEN=(-1.55,-8.206,1.872)                                   # x, wall face, foot of the glass
# Height of the ring in which the three chains gather, over the lamp's foot.
# Short for the lamp beside the oven: from the door (7 to 9 m) no chain can
# be seen, and on the long one its glass seemed to float in the air.
LONG,SHORT=.440,.270
BAIL=.024                                                     # the bow over that ring, by which it all hangs
NICHE=dict(y=-3.145,half=.15,sill=1.38,spring=1.62,rise=.13,depth=.21)   # right wall, x 5.009

# ---------------------------------------------------------------- finishes
def materials():
    # Dark, dull metal: a lamp's own light is only a hand away from it, and
    # a bright finish came out white-hot (ShopLamp's chains did).
    clone('MeseLampChain','Iron',[.10,.10,.10],rough=1.3)
    clone('MeseLampIron','Iron',[.17,.16,.15],rough=1.25)
    # Thin bottle glass: nearly clear on the round of the body, green only
    # where it is thick (foot, rim, handles). Kept dark, grey and clear: a
    # brighter or denser tint looked like mint-green paint by day.
    finish('MeseLampGlass',[.046,.056,.036],.14,0.,both=True,thin=True,opacity=.10)
    finish('MeseLampGlassEdge',[.028,.039,.025],.16,0.,both=True,thin=True,opacity=.38)
    finish('MeseLampWater',[.034,.046,.040],.10,0.,both=True,thin=True,opacity=.12)
    finish('MeseLampOil',[.13,.073,.012],.22,0.,thin=True,opacity=.50)
    # Light red clay: package 3b's clay maps, lighter than its red jugs.
    finish('MeseLampClay',[.88,.43,.25],1.15,0.,(.5,.5),colorMap='MeseClayB_C',normalMap='MeseClayB_N',armMap='MeseClayB_M')
    finish('MeseLampFlame',[1.,.42,.09],.3,0.,glow=[3.0,1.3,.20],both=True)
    # Light of the flame caught by rim and handles. Without it the glass could
    # not be seen at night; even all round it looked drawn. litWeave: the glow
    # follows the vertex colour (times a picture, here the shared lime render).
    finish('MeseLampGleam',[.048,.068,.043],.16,0.,both=True,thin=True,opacity=.38,colorMap='ChalkRender_C',glow=[.150,.106,.033],litWeave=True)
    finish('MeseSootLime',[.10,.085,.07],1.)

# ------------------------------------------------------------------ meshes
# Outside of the glass, (height, radius): foot, round body, neck. The rim is
# drawn in to 4.6 cm so that the chains pass it on their way to the handles.
CUP=[(0.,.0205),(.0015,.0226),(.0060,.0230),(.0100,.0172),(.0140,.0116),(.0185,.0120),(.0240,.0172),(.0310,.0292),(.0390,.0396),
     (.0470,.0453),(.0550,.0470),(.0630,.0456),(.0710,.0415),(.0790,.0361),(.0860,.0327),(.0930,.0312),(.1000,.0317),(.1090,.0350),
     (.1190,.0403),(.1280,.0446)]
STEM=.0240                                      # below: thick green foot; above: thin clear wall
WATER,OIL=(.0262,.0612),(.0612,.0742)           # mostly water, a thin layer of oil floating on it
# A handle, (radius, height): from the shoulder out and back to the neck.
LOOP=[(.0448,.0648),(.0506,.0640),(.0572,.0680),(.0604,.0762),(.0592,.0850),(.0540,.0914),(.0450,.0936),(.0336,.0926)]
EYE=(.0572,.0878)                               # where the chain's hook sits in it
def _curve(points,k):
    """A smooth curve through the points (Catmull-Rom), k steps between two."""
    P=np.array(points,'f8');Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for j in range(k):
            s=j/k;out.append(.5*(2*b+(c-a)*s+(2*a-5*b+4*c-d)*s*s+(3*b-a-3*c+d)*s**3))
    return np.array(out+[Q[-2]])
def _tube(f,mat,points,r,n=8,c=1.,closed=False,flat=1.):
    """A round strand along a path, smooth; r and c may change along it. flat
    squeezes it along its second axis."""
    P=np.array(points,'f8');m=len(P);r=np.broadcast_to(np.asarray(r,'f8'),(m,));c=np.broadcast_to(np.asarray(c,'f8'),(m,))
    T=(np.roll(P,-1,0)-np.roll(P,1,0)) if closed else np.vstack([P[1]-P[0],P[2:]-P[:-2],P[-1]-P[-2]])
    T/=np.linalg.norm(T,axis=1,keepdims=True);u=np.cross(T[0],(0.,0.,1.) if abs(T[0][2])<.9 else (1.,0.,0.));rows=[]
    for i in range(m):
        u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);v=np.cross(T[i],u);N=[]
        for j in range(n):a=tau*j/n;N.append((r[i]*(cos(a)*u+flat*sin(a)*v),flat*cos(a)*u+sin(a)*v))
        rows.append([(tuple(P[i]+o),tuple(d/np.linalg.norm(d))) for o,d in N])
    for i in range(m if closed else m-1):
        A,B=rows[i],rows[(i+1)%m]
        for j in range(n):
            k=(j+1)%n;q=[A[j],A[k],B[k],B[j]];e=[np.array(p[0]) for p in q]
            if np.cross(e[1]-e[0],e[3]-e[0])@np.array(q[0][1])<0:q=q[::-1]
            f.face(mat,[p[0] for p in q],c=.5*(c[i]+c[(i+1)%m]),normal=[p[1] for p in q])
    if not closed:
        for R,out in ((rows[0],-T[0]),(rows[-1],T[-1])):_panel(f,mat,[p[0] for p in R],out,.5*(c[0]+c[-1]))
def _inside(z):
    """Inner radius of the glass at height z."""
    C=_curve(CUP,6);return float(np.interp(z,C[:,0],C[:,1]))-.0017
def _spoke(j):a=tau*(j+.25)/3.;return cos(a),sin(a)
def glass_lamp():
    f=Frame(Piece('MeseGlassCup',cast=False,df=False,nanite=False))
    C=[(float(z),float(r)) for z,r in _curve(CUP,3)]
    f.lathe('MeseLampGlassEdge',0,0,0,[(0.,0.)]+[q for q in C if q[0]<=STEM+1e-6]+[(STEM,0.)],32,caps=False)
    f.lathe('MeseLampGlass',0,0,0,[q for q in C if q[0]>=STEM-1e-6],32,caps=False)
    f.ring('MeseLampGlassEdge',0,0,.1284,.0446,.0016,32,8)
    for j in range(3):                                                       # handles, each with the strip that runs down the body
        u,v=_spoke(j);at=lambda q:[(r*u,r*v,z) for r,z in q]
        _tube(f,'MeseLampGlassEdge',at(_curve(LOOP,4)),np.interp(np.linspace(0,1,29),[0,.2,.8,1],[.0044,.0033,.0031,.0040]),8)
        z=np.linspace(.0665,.0330,12);_tube(f,'MeseLampGlassEdge',at([(_inside(h)+.0021,h) for h in z]),np.linspace(.0042,.0012,12),8,flat=.45)
    pick=random.Random('MeseGlassCup, bubbles')
    for _ in range(26):                                                      # bubbles in the glass
        z,a=pick.uniform(.030,.122),pick.uniform(0,tau);r=_inside(z)+.0011
        f.round('MeseLampGlassEdge',r*cos(a),r*sin(a),z,pick.uniform(.0005,.0011),n=6)
    z=np.linspace(*WATER,9);f.lathe('MeseLampWater',0,0,0,[(WATER[0],0.)]+[(float(h),_inside(h)) for h in z],28,caps=False)
    # The layer of oil: golden from the side, dark from below but for the
    # middle under the flame. An even, flat underside shone like the disc of
    # an electric lamp, because the lamp's light stands under it.
    lo,hi=OIL;R=[0.,.009,.018,.027,.036,_inside(lo)-.0003]
    _disc(f,'MeseLampOil',lo,R,[.40,.36,.28,.19,.12,.08],-1)
    f.lathe('MeseLampOil',0,0,0,[(float(h),_inside(h)-.0003) for h in np.linspace(lo,hi,6)],32,caps=False)
    _disc(f,'MeseLampOil',hi-.0009,R[:-1]+[_inside(hi)-.0003],[1.,.95,.9,.85,.8,.8],1)
    f.mesh.save(False)
    # The short chains are stouter: they are seen from the door.
    _fitting('MeseGlassLamp',LONG,(.0180,.0035,.0015));_fitting('MeseGlassLampShort',SHORT,(.0200,.0041,.0019))
    # What of the glass catches the flame's light; shown with the flame.
    f=Frame(Piece('MeseLampGleam',cast=False,df=False,nanite=False))
    # Hand-blown glass is uneven: the rim lights up in patches, a handle where
    # it bends back over the flame.
    t=np.arange(48)*tau/48;patch=.18+.82*np.clip(.5+.5*np.sin(2.*t+1.1),0.,1.)**1.5*(.55+.45*np.sin(5.*t+.4))
    _tube(f,'MeseLampGleam',[(.0446*cos(a),.0446*sin(a),.1283) for a in t],.0017,8,c=patch,closed=True)
    for j in range(3):
        u,v=_spoke(j);P=[(r*u,r*v,z) for r,z in _curve(LOOP,4)][3:-2]
        q=np.linspace(0.,1.,len(P));_tube(f,'MeseLampGleam',P,.0034,8,c=.08+.92*q**2*(1.-.9*np.clip((q-.74)/.26,0.,1.)**1.5))     # dark again where the strand is cut off
    f.mesh.save(False)
def _disc(f,mat,z,radii,tones,up,n=32):
    """A level disc, its tone changing from ring to ring; up: 1 seen from above, -1 from below."""
    ring=lambda r:[(r*cos(tau*j/n),r*sin(tau*j/n),z) for j in range(n)];c=[shade(t) for t in tones]
    for i in range(1,len(radii)):
        A,B=ring(radii[i-1]),ring(radii[i])
        for j in range(n):
            k=(j+1)%n
            if radii[i-1]<1e-6:_panel(f,mat,[A[j],B[j],B[k]],(0,0,up),[c[0],c[i],c[i]])
            else:_panel(f,mat,[A[j],B[j],B[k],A[k]],(0,0,up),[c[i-1],c[i],c[i],c[i-1]])
def _fitting(name,top,size):
    """Float, wick, chains, the ring they gather in: what is opaque of the lamp."""
    f=Frame(Piece(name,cast=False,df=False))
    hi=OIL[1]                                                                # the float with the wick
    f.drum('MeseLampChain',0,0,hi-.0012,.0095,.0030,12)
    f.rod('MeseLampChain',(0,0,hi),(0,0,.086),.0015,n=6)
    for j in range(3):
        u,v=_spoke(j);r,h=EYE;t=np.linspace(0,tau,13)[:-1]                       # a wire hook through the handle, then the chain
        _tube(f,'MeseLampChain',[(r*u-.0060*cos(b)*v,r*v+.0060*cos(b)*u,h+.0016+.0060*sin(b)) for b in t],.0013,6,closed=True)
        chain(f,(r*u,r*v,h+.0070),(.0200*u,.0200*v,top),*size)
    f.ring('MeseLampChain',0,0,top,.0200,.0027,20,7)
    t=np.linspace(0,pi,15);_tube(f,'MeseLampChain',[(.0200*cos(b),0.,top+BAIL*sin(b)**.8) for b in t],.0022,7)
    f.mesh.save(False)
def chain(f,p,q,link,half,wire):
    """Oval links, each turned a quarter against the next: length, half width and
    radius of the wire."""
    p,q=np.array(p),np.array(q);l=float(np.linalg.norm(q-p));d=(q-p)/l;n=max(2,int(round(l/(link*.78))));step=l/n;t=np.linspace(0,tau,11)[:-1]
    side=np.cross(d,(0.,0.,1.));side/=np.linalg.norm(side);up=np.cross(side,d)
    # The link that passes the rim of the glass lies along it, not towards it.
    rim=int((.1284-p[2])/(q[2]-p[2])*n)
    for i in range(n):
        s=side if (i-rim)%2==0 else up
        _tube(f,'MeseLampChain',[p+d*(step*(i+.5)+.62*step*cos(b))+s*half*sin(b) for b in t],wire,5,closed=True)
def flame(name,h,r):
    """A small steady flame standing on its origin."""
    f=Frame(Piece(name,cast=False,df=False,nanite=False))
    f.lathe('MeseLampFlame',0,0,0,[(0.,r*.35),(h*.16,r*.92),(h*.34,r),(h*.62,r*.55),(h*.86,r*.18),(h,.0002)],12)
    f.mesh.save(False)
def clay_lamp():
    f=Frame(Piece('MeseClayLamp',cast=False,df=False))
    n=40;prof=[(0.,.0),(.0,.026),(.004,.0275),(.014,.034),(.023,.0375),(.0245,.0372),(.022,.0345),(.013,.030),(.0055,.0225),(.005,.0165)]
    def pt(k,j):
        z,r=prof[k];a=tau*j/n;s=exp(-(min(a,tau-a)/.30)**2)*_ramp(z)
        pinch=1.-.18*exp(-((min(a,tau-a)-.42)/.20)**2)*_ramp(z)
        return (r*pinch*cos(a)+.016*s,r*pinch*sin(a)*(1.-.45*s),z+.002*s)
    burnt=lambda k,j:.90*(1.-.80*exp(-(min(tau*j/n,tau-tau*j/n)/.34)**2)*_ramp(prof[k][0]))   # soot at the spout
    _shell(f,'MeseLampClay',pt,len(prof),n,burnt)
    f.lathe('MeseLampClay',0,0,.004,[(0.,.0165),(.010,.0155),(.022,.0165),(.026,.0170),(.0265,.0148),(.018,.0130),(.012,.0)],22,c=.86)
    f.drum('MeseSootLime',.0168,0,.008,.0032,.004,8)                         # the wick hole, sooty
    f.rod('MeseLampChain',(.017,0,.0115),(.047,0,.0235),.0021,n=6)           # the wick, lying in the spout
    for t0,t1 in zip(np.linspace(0,1,8),np.linspace(0,1,8)[1:]):               # the loop handle
        g=lambda t:(-.0365-.017*sin(pi*t),0.,.012+.020*t+.004*sin(pi*t)) if t<.75 else (-.0365-.017*sin(pi*t)+.022*(t-.75)/.25,0.,.012+.020*t+.004*sin(pi*t))
        f.rod('MeseLampClay',g(t0),g(t1),.0042,n=7,c=.86)
    f.mesh.save(False)
def _ramp(z):return min(1.,max(0.,(z-.008)/.013))
def _shell(f,mat,pt,m,n,tone):
    P=np.array([[pt(k,j) for j in range(n)] for k in range(m)])
    for k in range(m-1):
        for j in range(n):
            q=[P[k,j],P[k,(j+1)%n],P[k+1,(j+1)%n],P[k+1,j]]
            keep=[q[0]]
            for v in q[1:]:
                if min(np.linalg.norm(v-w) for w in keep)>1e-6:keep.append(v)
            if len(keep)>2:f.face(mat,[tuple(v) for v in keep],c=.5*(tone(k,j)+tone(k+1,j)),uv=[(j/n*.4,-k*.02)]*len(keep))
def spike():
    """One forged iron spike, driven straight into the wall. Origin at the wall
    face, +X into the room, z 0 where the lamp's bow rests. It rises a little,
    dips where the lamp hangs and turns up into a hook."""
    f=Frame(Piece('MeseLampSpike',cast=False,df=False))
    f.beam('MeseLampIron',(-.060,0,-.0168),(.336,0,.0012),.0136,end=.62)
    path=_curve([(.330,0,.0010),(.362,0,.0010),(REACH,0,-.0036),(.4120,0,-.0010),(.4200,0,.0090),(.4205,0,.0220),(.4160,0,.0340)],5)
    _tube(f,'MeseLampIron',path,np.linspace(.0046,.0018,len(path)),8)
    f.mesh.save(False)
def meshes():
    glass_lamp();clay_lamp();spike()
    flame('MeseLampWick',.026,.0062)
    flame('MeseClayWick',.021,.0050)

# ---------------------------------------------------------------- the shop
def hang(a,x,y,foot,k=1.,turn=0.,style='Wick',fitting='MeseGlassLamp'):
    a.instance(fitting,x,y,foot,turn,k,limit=51.)
    a.instance('MeseGlassCup',x,y,foot,turn,k,limit=51.)
    a.instance('MeseLampWick',x,y,foot+.086*k,turn,k,limit=48.,style=style)
    a.instance('MeseLampGleam',x,y,foot,turn,k,limit=48.,style=style)
def spiked(a,x,y,foot,turn,twist,k=.80,style='Wick',fitting='MeseGlassLamp',top=LONG):
    """A lamp on its spike in the wall: x, y on the wall face, foot of the glass."""
    seat=foot+(top+BAIL-.0022)*k                                              # the bow's underside
    a.instance('MeseLampSpike',x,y,seat,turn,limit=51.)
    hang(a,x+REACH*cos(radians(turn)),y+REACH*sin(radians(turn)),foot,k,twist,style,fitting)
def lamps(a):
    """All instances; call it at the end of the Bakehouse piece."""
    for i,(x,y,foot,top) in enumerate(HANG):
        hang(a,x,y,foot,turn=73.*i)
        # A plain iron rod from the joist; its hook holds the bow of the ring.
        c,s=cos(radians(73.*i)),sin(radians(73.*i));z=foot+LONG+BAIL-.0050;q=.0066
        bend=[(-q,.030)]+[(-q*cos(b),q-q*sin(b)) for b in np.linspace(0,pi,9)]+[(q+.0012,.0145)]
        _tube(a,'MeseLampChain',[(x-s*u,y+c*u,z+h) for u,h in bend],.0028,7)
        a.rod('MeseLampChain',(x+s*q,y-c*q,z+.022),(x+s*q,y-c*q,top),.0045,n=6)
    # Turned so that the flame shows between two chains from the room.
    x,y,foot=BRACKET;spiked(a,x,y,foot,0.,67.)
    x,y,foot=BYOVEN;spiked(a,x,y,foot,90.,-6.,style='',fitting='MeseGlassLampShort',top=SHORT)
    n=NICHE;s=n['sill']
    a.instance('MeseClayLamp',5.105,n['y'],s+.001,180.,limit=30.)            # spout to the room
    a.instance('MeseClayWick',5.105-.047,n['y'],s+.0245,180.,limit=48.,style='Wick')
    a.instance('MeseClayLamp',5.120,n['y']+.092,s+.001,128.,limit=30.)       # a second one, not lit

def lighting(a):
    """Replaces the body of bakehouse.lighting: objects and lights."""
    lamps(a)
    for _,kind,at,value,reach,kelvin,_own in mese_rig.POINTS:lamp(a.pt(*at),kind,value,reach,kelvin)

def air(origin):
    """The haze box; call it from breeze.furnace (after street_finish, so that
    the baked occlusion never sees it). origin is the shop frame."""
    import mese_haze
    mese_haze.recipe(finish,mese_rig.HAZE)
    (x0,y0,z0),(x1,y1,z1)=mese_haze.BOX
    p=Frame(Piece('MeseHaze',cast=False,df=False,nanite=False))
    p.box('MeseHaze',.5*(x0+x1),.5*(y0+y1),z0,x1-x0,y1-y0,z1-z0)
    p.mesh.save(False)
    place('MeseHaze',origin.pt(0,0,0),origin.a,limit=45.)

# ------------------------------------------------- the niche, a real recess
# The right wall is one box (bake_shell.return_wall, no windows) 42.9 cm thick,
# with the skin of mese_shell.walls (plaster or lime wash) 6 mm in front of its
# inner face.
# Both are opened; the lining closes the hole from the skin to the back.
HALF_DEPTH=8.639/2
def opening(n=18,grow=0.):
    """Outline of the niche in shop (y, z), counter-clockwise from the sill."""
    q=NICHE;h=q['half']+grow
    arc=[(q['y']+h*cos(pi*i/n),q['spring']+(q['rise']+grow)*sin(pi*i/n)) for i in range(n+1)]
    return [(q['y']-h,q['sill']-grow),(q['y']+h,q['sill']-grow)]+arc
def _panel(f,mat,pts,want,c,uv=None):
    """One convex face whose front looks along want (frame directions)."""
    a,b,d=(np.array(pts[i],'f8') for i in (0,1,2));m=np.cross(b-a,d-a)
    if m@np.array(want)<0:
        pts=pts[::-1];c=c[::-1] if isinstance(c,list) else c
    f.face(mat,pts,c=c)
def wall_face(p,x0,x1,z0,z1,mat='ShopPlaster',tone=.893):
    """In return_wall, for the box whose inner face (id 2) is omitted: the same
    face again, in four pieces round the niche. Local x = -(shop y) - D/2."""
    q=NICHE;y=-.4265;m=-q['y']-HALF_DEPTH;l,r=m-q['half'],m+q['half'];b,t=q['sill'],q['spring']+q['rise']
    for a0,a1,h0,h1 in ((x0,l,z0,z1),(r,x1,z0,z1),(l,r,z0,b),(l,r,t,z1)):
        _panel(p,mat,[(a0,y,h0),(a1,y,h0),(a1,y,h1),(a0,y,h1)],(0,-1,0),tone)
def _smoke(c,s):
    v=[int(round(255*max(0.,min(1.,(a+(b-a)*s)))**2.2)) for a,b in zip(c,(.05,.046,.042))]
    # Package 2a's trap: near black, rounding channel by channel leaves codes
    # like (1,1,0), which show as coloured stains. Use one value for all three.
    return (*([max(1,min(v))]*3 if max(v)<8 else v),255)
def _cells(outline,step):
    """Triangles of an outline cut on a grid (as mese_shell._pieces does)."""
    from shapely.geometry import Polygon,box as cell
    poly=Polygon(outline);u0,v0,u1,v1=poly.bounds;nu,nv=max(1,round((u1-u0)/step)),max(1,round((v1-v0)/step))
    for i in range(nu):
        for j in range(nv):
            q=poly.intersection(cell(u0+(u1-u0)*i/nu,v0+(v1-v0)*j/nv,u0+(u1-u0)*(i+1)/nu,v0+(v1-v0)*(j+1)/nv))
            for g in getattr(q,'geoms',[q]):
                if g.geom_type!='Polygon' or g.area<1e-9:continue
                r=[tuple(map(float,v)) for v in g.exterior.coords[:-1]]
                for t in triangulate(tuple(r)):yield [r[k] for k in t]
def niche(a):
    """The lining: back, sides and vault in the wall's finish, black over the flame; a
    thin stone shelf as the sill. Draws no random number."""
    q=NICHE;x0,x1=5.009,5.009+q['depth'];yc=q['y'];h=q['half']
    import mese_room_plaster
    mat,lime=mese_room_plaster.lining('MeseLimewash',(.60,.545,.46))        # as the wall round it
    def soot(y,z,deep=1.):
        t=min(1.,max(0.,(z-1.43)/.30));t=t*t*(3.-2.*t)                      # starts softly over the flame
        return min(.93,(.82*exp(-((y-yc)/(.05+.36*max(0.,z-1.45)))**2)*t+.35*max(0.,(z-1.5)/.25))*deep)
    ring=opening()
    # back: cut from the same outline as the opening, so that no sliver is left
    for tri in _cells(ring,.03):
        _panel(a,mat,[(x1,y,z) for y,z in tri],(-1,0,0),[_smoke(lime,soot(y,z)) for y,z in tri])
    # sides and vault, front to back
    M=6
    for (y0,z0),(y1,z1) in zip(ring[1:],ring[2:]+ring[:1]):
        if abs(z0-q['sill'])<1e-9 and abs(z1-q['sill'])<1e-9:continue
        steps=max(1,int(abs(z1-z0)/.045))
        for s in range(steps):
            p0=(y0+(y1-y0)*s/steps,z0+(z1-z0)*s/steps);p1=(y0+(y1-y0)*(s+1)/steps,z0+(z1-z0)*(s+1)/steps)
            for m in range(M):
                u0,u1=x0+(x1-x0)*m/M,x0+(x1-x0)*(m+1)/M
                k=[(u0,*p0),(u1,*p0),(u1,*p1),(u0,*p1)];mid=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2)
                _panel(a,mat,k,(0.,yc-mid[0],q['spring']-.05-mid[1]),[_smoke(lime,soot(v[1]*.5+yc*.5,v[2],.55+.45*(v[0]-x0)/(x1-x0))) for v in k])
    a.box('Limestone',.5*(x0+x1)-.0075,yc,q['sill']-.034,x1-x0+.035,2*h+.05,.034,.003,c=.70)   # 1 cm into the back
def lamp_soot(x,y,z):
    """0..1 for mese_shell.wall_soot: a tongue of soot over the niche on the
    right wall and one over each of the two lamps that hang from a spike."""
    if x<-4.9:
        up=max(0.,z-2.05);return .7*exp(-((y-BRACKET[1])/(.10+.22*up))**2)*min(1.,up/.25)
    if y<-8.1:                                               # over the lamp beside the oven
        up=max(0.,z-2.05);return .7*exp(-((x-BYOVEN[0])/(.10+.22*up))**2)*min(1.,up/.25)
    return niche_soot(x,y,z)
def niche_soot(x,y,z):
    """0..1 for mese_shell.wall_soot on the right wall: the tongue above it."""
    if x<4.9:return 0.
    up=max(0.,z-1.70);return .8*exp(-((y-NICHE['y'])/(.07+.16*up))**2)*min(1.,max(0.,(z-1.66)/.10))*max(0.,1.-up/.42)

def views():
    """MeseLight: review stops of package 4. Existing routes are not edited."""
    from street import streetFrame
    from bread import LOT
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov,night=False,z=0.,wait=2.4):
        pitch=degrees(atan2(hgt-1.695-z,hypot(v-y,u-x)));angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseLight',[
        gaze('Store',1.45,-4.15,.60,-6.25,.42,60),
        gaze('Shafts',1.45,-2.35,-5.0,-3.7,1.85,84),
        gaze('Under',-.35,-2.2,.7,-6.2,2.75,80),
        gaze('Hearth',1.25,-2.45,.35,-6.2,1.05,78,True),
        gaze('Lamps',-1.0,-2.3,-3.6,-3.85,1.95,62,True),
        gaze('Niche',2.45,-1.75,5.0,-3.145,1.55,40,True),
        gaze('Kneader',2.0,-2.5,3.75,-3.62,1.42,46,True),
        gaze('LoftNight',3.4,9.2,.2,.3,4.62,62,True,-.086),
        gaze('FrontNight',1.6,2.7,.9,-1.6,2.0,76,True,-.059)])
