"""Making and selling bread in the Bakery on the Mese, Constantinople about 1150.

Package 3a: rows 3.1 (linen), 3.2 (meal), 3.3 (dough), 3.4 (kneading trough),
3.5 (bread on display) and 3.6 (sieves), with the earthenware basin of row 3.9.
Shop-local metres, +Y towards the Mese, floor top z = 0 (the shop frame of
bakehouse.py).

Evidence. The Pantokrator typikon (Constantinople, 1136) budgets for its bakery
"kneading troughs and linen covers" and, every year, "sieves for the bakery"
(grade A for the things, C for a street shop, D for their form); a household
poem of the 12th century has flour sieved and put into the trough (skaphe). The
hollowed, boat-shaped trough is an inference from that word (C/D). Grades of
bread: fine white against ordinary bread in the same typikon (A); Symeon Seth
names pure and bran loaves in Constantinople in the 1070s. A small ring roll
(koullouritsi) existed in the 12th century (B), but the poem shows it at the
hearth of a home: that shops sold rings is not claimed. Stamps are known for
church bread only, so no loaf here is stamped. Rusks (paximadi) are reported
as the keeping bread of soldiers and sailors (C). The kinds of sieve are C:
Roman texts name horsehair, linen, rush and leather (Pliny, 18.108; the price
edict of 301, chapter 15). The look of the linen, the cuts in the loaves, the
number of sieves, the form of the basin and all arrangements are D.

Random numbers. Replaced calls either still run into mese_shell.sink or had no
draws; instances only change their mesh name; everything new draws from its own
random.Random(seedfor(key)). Collision: one box, the trough's (TROUGH_BOX).

Meal. The project's materials have no soft transparency, so meal is painted
into opaque plates: the kneading board's top (_board_maps) and the floor
stones on which it falls (MealFloor, called by mese_shell.floor).

Textures are generated when their files are missing: whoever changes a
generator below gives its texture a new name.
"""
from mason import *
from finishes import clone,norm,writeimage
from bread import LOT
from street import streetFrame
from mese_bakery import _s,quad,quad_poly,rgba,mixc
from mese_shell import own,sink,_field

TEX=TEXTURES
WOOD_SCAN=TEXTURES/'Wood_C.png'
# Kneading trough: centre x and y, half length (along y), half width at the
# rim, rim height; and its collision box: x, y, width, depth, height.
TROUGH=(4.665,-2.83,.73,.25,.76)
TROUGH_BOX=(4.665,-2.83,.52,1.48,.78)
BOARD_MAP='Panel_MeseBoardA'
BOARD_SIZE=(2.436,.827)
MEAL=(230.,217.,193.)      # sRGB of meal lying thick, as on the threshold
MADDER=(141.,58.,44.);WOAD=(66.,78.,100.)


def _save(path,im):writeimage(path,im)
def _have(key,parts='CNM'):
    return all((TEX/(key+'_'+s+'.png')).exists() for s in parts)
def _lin(v):
    v=np.asarray(v,'f8')
    return np.where(v>.04045,((v+.055)/1.055)**2.4,v/12.92)
def _enc(v):
    v=np.asarray(v,'f8')
    return np.where(v>.0031308,1.055*np.maximum(v,1e-9)**(1/2.4)-.055,12.92*v)
def _sm(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)
def _over(colour,layer,cover,soft=False):
    """Lay one sRGB colour (0..255) over another in linear light; soft: in
    sRGB, for thin meal on brown crust (linear blending turns it mauve)."""
    if soft:return np.clip(colour,0,255)*(1.-cover[...,None])+np.clip(layer,0,255)*cover[...,None]
    o=cover[...,None]
    return _enc(np.clip(_lin(np.clip(colour,0,255)/255.)*(1.-o)+_lin(np.clip(layer,0,255)/255.)*o,0.,1.))*255.


# ------------------------------------------------------------------ meshes
def dye(v,warm=0.):
    """Vertex colours (uint8, sRGB-encoded like rgba) from shader factors: an
    array of greys, or of r, g, b in the last axis."""
    v=np.asarray(v,'f8')
    if v.ndim==0 or v.shape[-1]!=3:v=np.stack([v,v*(1.-.5*warm),v*(1.-warm)],-1)
    out=np.full(v.shape[:-1]+(4,),255,'u1')
    out[...,:3]=np.clip(255.*np.clip(v,0.,1.)**2.2+.5,0,255).astype('u1')
    return out
def smooth(G,wrap=False):
    dj=np.gradient(G,axis=0)
    di=np.roll(G,-1,1)-np.roll(G,1,1) if wrap else np.gradient(G,axis=1)
    N=np.cross(di,dj)
    return N/np.maximum(1e-9,np.linalg.norm(N,axis=2,keepdims=True))
def lay(f,mat,G,T,C,wrap=False,toward=(0.,0.,1.),N=None):
    """A smooth surface over a grid of points G[row, column]; T are its UVs
    (one more column when wrap closes the rows into rings), C its vertex
    colours. `toward`, a vector or an array like G, tells the outer side."""
    G=np.asarray(G,'f8')
    if N is None:N=smooth(G,wrap)
    if np.sum(N*np.asarray(toward,'f8'))<0:N=-N
    if wrap:G,N,C=(np.concatenate([q,q[:,:1]],1) for q in (G,N,C))
    r,c=G.shape[:2]
    i=np.arange(r*c).reshape(r,c)
    q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4)
    P=G.reshape(-1,3);M=N.reshape(-1,3)
    face=np.cross(P[q[:,2]]-P[q[:,0]],P[q[:,3]]-P[q[:,1]])
    tri=np.concatenate([q[:,(0,1,2)],q[:,(0,2,3)]])
    if np.sum(face*M[q].sum(1))<0:tri=tri[:,::-1]
    W=np.column_stack([f.x+P[:,0]*f.c-P[:,1]*f.s,f.y+P[:,0]*f.s+P[:,1]*f.c,f.z+P[:,2]*f.k])
    R=np.column_stack([(M[:,0]*f.c-M[:,1]*f.s)/f.k,(M[:,0]*f.s+M[:,1]*f.c)/f.k,M[:,2]])
    f.mesh.raw(mat,W,R,np.asarray(T,'f8').reshape(-1,2),tri,colors=C.reshape(-1,4),detail=W[:,:2])
def _hash(i,j,k=0):
    h=(i*374761393+j*668265263+k*1274126177)&0xffffffff
    h=((h^(h>>13))*1274126177)&0xffffffff
    return ((h^(h>>16))&0xffff)/65535.
def cloud(x,y,size,salt=0):
    """Smooth value noise, 0..1, the same for the same place."""
    x/=size;y/=size
    i,j=floor(x),floor(y)
    u,v=_s(x-i),_s(y-j)
    a=_hash(i,j,salt)*(1-u)+_hash(i+1,j,salt)*u
    b=_hash(i,j+1,salt)*(1-u)+_hash(i+1,j+1,salt)*u
    return a*(1-v)+b*v


# ---------------------------------------------------------------- finishes
def _linen_maps(colours,shared):
    """Coarse tabby linen, 0.8 m across and 1.0 m along, v = 0 at the hem.
    One relief and one property map for all; each colour map carries its
    woven bands: (centre and half width in metres above the hem, sRGB)."""
    if _have(shared,'NM') and all(_have(k,'C') for k in colours):return
    n=2048;rng=np.random.default_rng(seedfor(shared))
    y,x=np.mgrid[0:n,0:n].astype('f')
    slub_u=_field(n,rng,1.6,300.);slub_v=_field(n,rng,300.,1.6)      # thick and thin yarns
    warp=.5+.5*np.sin(tau*x/4.+.3*slub_u);weft=.5+.5*np.sin(tau*y/4.+.3*slub_v)
    top=(np.floor(x/4.)+np.floor(y/4.))%2
    h=np.where(top>0,warp,weft)*.55+.22*slub_u+.22*slub_v
    soft=_field(n,rng,130.);fine=_field(n,rng,24.)
    tone=1.+.02*soft+.012*fine+.05*(h-.35)
    for key,bands in colours.items():
        c=np.array([214.,200.,172.],'f')[None,None,:]*tone[...,None]
        v=y/n
        for at,w,col in bands:
            # The edge steps from weft to weft, a little unevenly.
            edge=.5*(1.+np.tanh((w-np.abs(v-at)+.0004*slub_v)/.0007))[...,None]
            dyed=np.array(col,'f')[None,None,:]*(1.+.05*slub_v+.03*soft+.09*(h-.35))[...,None]
            c=c*(1.-edge)+dyed*edge
        _save(TEX/(key+'_C.png'),c)
    _save(TEX/(shared+'_N.png'),norm(h,.55))
    _save(TEX/(shared+'_M.png'),np.dstack([np.clip(.92+.08*h,0,1),np.clip(.94-.03*h,0,1),0.*h])*255.)
def _dough_maps(key):
    """Raw dough: matt and pale yellow, the skin drawn a little, with meal
    clinging to it in grains, thick here and rubbed off there."""
    if _have(key):return
    n=1024;rng=np.random.default_rng(seedfor(key))
    broad=_field(n,rng,120.);mid=_field(n,rng,26.);small=_field(n,rng,7.);fine=_field(n,rng,2.2);grain=_field(n,rng,1.1)
    pull=_field(n,rng,60.,5.,.5)                           # drawn skin
    pit=np.clip(_field(n,rng,6.)-1.7,0.,1.2)+.7*np.clip(_field(n,rng,3.)-2.,0.,1.)
    f=.50+.30*_field(n,rng,84.)+.13*mid+.10*small
    dust=_sm(f+(.34*grain+.16*fine)*np.exp(-((f-.45)/.45)**2))
    skin=np.array([229.,204.,150.])*(1.+.018*broad+.016*mid+.010*pull-.10*pit)[...,None]
    c=_over(skin,np.array([236.,223.,196.])*(1.+.02*grain)[...,None],.56*dust,soft=True)
    _save(TEX/(key+'_C.png'),c)
    _save(TEX/(key+'_N.png'),norm(1.1*broad+.5*mid+.22*small+.18*pull+dust*(.24*grain+.30*fine)-1.5*pit,.75))
    _save(TEX/(key+'_M.png'),np.dstack([np.clip(.99-.25*pit,0,1),.70+.26*dust,0*dust])*255.)
# Bread crust by how far it has baked, 0 pale to 1 dark (sRGB).
FINE=((.0,(234.,203.,150.)),(.35,(214.,166.,100.)),(.7,(172.,112.,60.)),(1.,(108.,62.,34.)))
BRAN=((.0,(186.,146.,102.)),(.35,(152.,110.,72.)),(.7,(112.,74.,46.)),(1.,(70.,44.,28.)))
def _baked(b,ramp):
    at=[p for p,c in ramp]
    return np.dstack([np.interp(b,at,[c[k] for p,c in ramp]) for k in range(3)])
def _loaf_cell(kind,rng,n):
    """One loaf crust seen from above and rolled out: x, y in metres from the
    top's centre, distance s measured along the crust. Returns colour (sRGB),
    height (mm), roughness."""
    px=.5/n
    X,Y=np.meshgrid((np.arange(n)+.5)*px-.25,(np.arange(n)+.5)*px-.25)
    s=np.hypot(X,Y);a=np.arctan2(Y,X)
    big=_field(n,rng,70.);mid=_field(n,rng,24.);small=_field(n,rng,7.);grain=_field(n,rng,1.1)
    blister=np.clip(_field(n,rng,5.)-1.25,0.,1.6)+.6*np.clip(_field(n,rng,11.)-1.5,0.,1.4)
    side=_sm((s-.140)/.04);foot=_sm((s-.198)/.016)
    if kind<2:
        b=.40+.10*big+.07*mid+.03*small+.17*np.exp(-((s-.115)/.036)**2)-.24*side+.50*foot+.14*blister
        h=.55*big+.35*mid+.12*small+.05*grain+.75*blister
        c=_baked(np.clip(b,0,1),FINE)*(1.+.014*grain)[...,None]
        rough=.70+.03*mid-.05*blister
        fibre=.6*_field(n,rng,1.6,7.)+.4*_field(n,rng,3.5)
        if kind==0:             # one long cut that opened in the oven
            mid_y=.006*np.sin(16.*X+.4)+.0022*_field(n,rng,60.)
            half=.0165*np.clip(1.-(np.abs(X)/.096)**2.6,0.,1.)**.8*(1.+.10*big)+.0008*_field(n,rng,14.)*_sm((.096-np.abs(X))/.01)
            half=np.maximum(half,1e-6)
            d=(Y-mid_y)/half
            on=np.abs(X)<.096
            inside=_sm((1.12-np.abs(d))/.50)*on
            lip=np.exp(-((d-1.06)/.24)**2)*on+.25*np.exp(-((d+1.10)/.22)**2)*on
            # Baked as it opened: palest where it tore last, golden at the edges.
            open_=np.clip(np.abs(d-.15),0,1)**1.5
            torn=np.array([230.,190.,128.])*(1.+.055*fibre+.02*grain)[...,None]*(1.-open_)[...,None]+np.array([202.,144.,80.])*(1.+.045*fibre)[...,None]*open_[...,None]
            shade_=1.-.12*np.clip(-d,0,1)
            c=c*(1.-.26*lip)[...,None]
            c=c*(1.-inside[...,None])+torn*shade_[...,None]*inside[...,None]
            h=h*(1.-inside)+inside*(-2.6*np.clip(1.-d*d,0,1)+.45*fibre)+1.5*lip
            rough=rough*(1-inside)+.88*inside
        else:                   # smooth top, burst along one side
            da=np.angle(np.exp(1j*(a-.7)))
            at=.150+.007*np.sin(5.*a+1.)+.0026*_field(n,rng,18.)
            half=.0115*np.clip(1.-(da/.95)**2,0,1)**.6+1e-6
            d=(s-at)/half
            on=np.abs(da)<.95
            inside=_sm((1.12-np.abs(d))/.50)*on
            lip=np.exp(-((np.abs(d)-1.10)/.24)**2)*on
            open_=np.clip(np.abs(d),0,1)**1.5
            torn=np.array([230.,192.,134.])*(1.+.075*fibre)[...,None]*(1.-open_)[...,None]+np.array([204.,148.,86.])*(1.+.06*fibre)[...,None]*open_[...,None]
            c=c*(1.-.22*lip)[...,None]
            c=c*(1.-inside[...,None])+torn*inside[...,None]
            h=h*(1.-inside)+inside*(-1.8+.7*fibre)+1.*lip
            rough=rough*(1-inside)+.88*inside
        # A breath of meal from the peel, in grains, and along the foot.
        meal=.09*_sm(.45+.4*_field(n,rng,70.)+.35*grain)*(1.-foot)+.26*np.exp(-((s-.192)/.016)**2)*_sm(.35+.4*mid+.3*grain)
    else:
        from scipy.spatial import cKDTree
        wx,wy=X+.0045*_field(n,rng,34.)+.0012*_field(n,rng,8.),Y+.0045*_field(n,rng,34.)+.0012*_field(n,rng,8.)
        count=62 if kind==2 else 26
        pts=rng.uniform(-.27,.27,(count*2,2))
        q,_=cKDTree(pts).query(np.column_stack([wx.ravel(),wy.ravel()]),k=2)
        gap=(q[:,1]-q[:,0]).reshape(n,n)
        wide=(.0024 if kind==2 else .0036)*np.clip(.75+.55*_field(n,rng,45.),.05,2.)*(1.-.75*_sm((s-.12)/.06))
        crack=np.exp(-(gap/np.maximum(wide,2e-4))**2)*_sm(wide/.0012)
        b=.46+.13*big+.08*mid+.05*small-.12*side+.45*foot+.12*blister
        c=_baked(np.clip(b,0,1),BRAN)*(1.+.03*grain)[...,None]
        fleck=np.clip(_field(n,rng,1.5)-1.9,0,1)
        husk=np.clip(_field(n,rng,2.6,1.2,.5)-2.1,0,1)
        c=c*(1.-.5*np.clip(fleck,0,.8))[...,None]
        c=c+np.clip(husk*1.3,0,.8)[...,None]*(np.array([196.,160.,112.])-c)
        rift=np.array([116.,72.,42.])*(1.+.08*small+.05*grain)[...,None]
        c=c*(1.-crack[...,None])+rift*crack[...,None]
        h=.7*big+.45*mid+.22*small+.12*grain+.4*fleck+.5*blister+1.4*(1.-np.exp(-(gap/.009)**2))-1.9*crack
        meal=_sm((.78 if kind==2 else .52)+.24*_field(n,rng,64.)+.07*_field(n,rng,16.)-.60*side+.10*grain)
        meal=(.70 if kind==2 else .52)*meal*(1.-.94*crack)*(1.-foot)
        rough=.86+0*s
    c=_over(c,np.array([234.,216.,182.])*(1.+.015*grain)[...,None],np.clip(meal,0.,.86),soft=True)
    rough=rough+(.95-rough)*np.clip(meal,0,1)
    return c,h*(1.-.35*np.clip(meal,0,1)),np.clip(rough,0,1)
def _loaf_maps(key):
    """Four crusts in one image, each half a metre square, so 1 UV = 1 m:
    fine white (cut, burst), bran (crackled under meal, rubbed)."""
    if _have(key):return
    n=1024;C=[];N=[];M=[]
    for kind in range(4):
        c,h,r=_loaf_cell(kind,np.random.default_rng(seedfor(key+str(kind))),n)
        C.append(c);N.append(norm(h,n/500.*.8));M.append(np.dstack([.97+0*r,r,0*r])*255.)
    for part,q in (('_C.png',C),('_N.png',N),('_M.png',M)):
        _save(TEX/(key+part),np.vstack([np.hstack(q[:2]),np.hstack(q[2:])]))
def _crust_maps(key):
    """Golden crust that tiles (0.3 m), for ring loaves and ring rolls."""
    if _have(key):return
    n=1024;rng=np.random.default_rng(seedfor(key))
    big=_field(n,rng,90.);mid=_field(n,rng,28.);small=_field(n,rng,8.);grain=_field(n,rng,1.2)
    blister=np.clip(_field(n,rng,7.)-1.3,0.,1.5)
    b=.42+.12*big+.08*mid+.03*small+.15*blister
    c=_baked(np.clip(b,0,1),FINE)*(1.+.014*grain)[...,None]
    meal=.09*_sm(.45+.4*_field(n,rng,70.)+.35*grain)
    c=_over(c,np.array([234.,216.,182.])*(1.+0*grain)[...,None],meal,soft=True)
    _save(TEX/(key+'_C.png'),c)
    _save(TEX/(key+'_N.png'),norm(.5*big+.4*mid+.14*small+.06*grain+.7*blister,1.6))
    _save(TEX/(key+'_M.png'),np.dstack([.97+0*b,np.clip(.70+.03*mid+.22*meal,0,1),0*b])*255.)
def _crumb_maps(key):
    """The open crumb of a broken loaf, 0.16 m tile."""
    if _have(key):return
    n=512;rng=np.random.default_rng(seedfor(key))
    hole=sum(np.clip(_field(n,rng,r)-c,0.,1.2) for r,c in ((3.,1.55),(6.,1.6),(11.,1.75)))
    mid=_field(n,rng,30.);fine=_field(n,rng,1.6)
    v=np.clip(1.+.03*mid+.03*fine-.26*np.clip(hole,0,1.6),.4,1.1)
    _save(TEX/(key+'_C.png'),np.array([228.,200.,154.])*v[...,None]*np.dstack([1.+0*v,.55+.45*v,.35+.65*v]))
    _save(TEX/(key+'_N.png'),norm(.5*mid+.3*fine-2.6*hole,.7))
    _save(TEX/(key+'_M.png'),np.dstack([np.clip(1.-.4*hole,.3,1),.95+0*v,0*v])*255.)
def _hair_maps(key):
    """Knotted horsehair, 128 mm tile: bundles of black, brown and grey hair
    3.2 mm apart. Opaque, with its holes drawn in: as a cut-out net it broke
    up into rows of dashes two metres away, where its holes are smaller than
    a texel and only chance ones pass the clip value."""
    if _have(key):return
    n,k=1024,40;rng=np.random.default_rng(seedfor(key));y,x=np.mgrid[0:n,0:n].astype('f');pitch=n/k;half=pitch*.25
    u=(x+.06*pitch*_field(n,rng,4.,90.))/pitch;v=(y+.06*pitch*_field(n,rng,90.,4.))/pitch
    du=np.abs(u-np.floor(u)-.5)*pitch;dv=np.abs(v-np.floor(v)-.5)*pitch
    iu,iv=np.floor(u).astype(int)%k,np.floor(v).astype(int)%k
    over=((np.floor(u)+np.floor(v))%2)>0
    ru,rv=(np.sqrt(np.clip(1.-(d/half)**2,0,1)) for d in (du,dv))
    warp=(du<half)&(over|(dv>=half));weft=(dv<half)&~warp;hole=~(warp|weft)
    h=np.where(warp,ru*np.where(over|(dv>half*1.6),1.,.7),np.where(weft,rv*np.where(~over|(du>half*1.6),1.,.7),0.))
    def tone():return np.array([[98.,79.,59.]])*np.clip(rng.normal(1.,.17,(k,1)),.66,1.42)*(1.+rng.normal(0,.012,(k,3)))
    tu,tv=tone(),tone();fine,fine2=_field(n,rng,1.,6.),_field(n,rng,6.,1.);broad=_field(n,rng,120.)
    c=np.where(warp[...,None],tu[iu]*(1.+.09*fine[...,None]),tv[iv]*(1.+.09*fine2[...,None]))*(.62+.38*np.clip(h,0,1))[...,None]
    c=np.where(hole[...,None],np.array([46.,36.,28.]),c)*(1.+.035*broad)[...,None]
    _save(TEX/(key+'_C.png'),c);_save(TEX/(key+'_N.png'),norm(h*half*.5,.7))
    _save(TEX/(key+'_M.png'),np.dstack([np.where(hole,.6,.86+.14*np.clip(h,0,1)),np.where(hole,.95,.74),0.*h])*255.)
def _net_maps(key,kind):
    """Sieve bottoms, 64 mm tile, holes in the alpha channel: 'hide' pierced
    skin, 'bolt' an open tabby for bolting flour."""
    if _have(key,'CN'):return
    n=512;rng=np.random.default_rng(seedfor(key))
    y,x=np.mgrid[0:n,0:n].astype('f')
    px=64./n                                    # mm
    if kind=='hide':
        pitch=n/6.
        d=np.full((n,n),1e9,'f')
        for j in range(-1,8):
            for i in range(-1,8):
                cx,cy=(i+.5*(j%2))*pitch+rng.normal(0,2.),j*pitch+rng.normal(0,2.)
                d=np.minimum(d,np.hypot(x-cx,y-cy))
        hole=np.clip((d*px-2.15)/.25,0,1)
        cl=_field(n,rng,60.);fi=_field(n,rng,2.)
        rim=np.exp(-((d*px-2.7)/.5)**2)
        c=np.array([206.,176.,128.])*(1.+.05*cl+.02*fi)[...,None]*(1.-.35*rim)[...,None]
        h=.3*cl+.1*fi+1.2*rim
    else:
        k,half,col=32,1.25/2/px,(214.,198.,166.)
        pitch=n/k
        wob_x=.10*pitch*_field(n,rng,3.,60.);wob_y=.10*pitch*_field(n,rng,60.,3.)
        u=(x+wob_x)/pitch;v=(y+wob_y)/pitch
        du=np.abs(u-np.floor(u)-.5)*pitch;dv=np.abs(v-np.floor(v)-.5)*pitch
        warp=np.clip((half+.5-du),0,1);weft=np.clip((half+.5-dv),0,1)
        hole=np.maximum(warp,weft)
        over=((np.floor(u)+np.floor(v))%2)>0
        hw=np.sqrt(np.clip(1.-(du/half)**2,0,1))*(1.+.35*np.where(over,1,-1));hf=np.sqrt(np.clip(1.-(dv/half)**2,0,1))*(1.-.35*np.where(over,1,-1))
        h=np.maximum(hw,hf)*half*.8
        tone_u=.85+.3*rng.random(k);tone_v=.85+.3*rng.random(k)
        t=np.where(hw>hf,tone_u[np.floor(u).astype(int)%k],tone_v[np.floor(v).astype(int)%k])
        c=np.array(col)*(t*(.72+.28*np.clip(h/(half*.8),0,1)))[...,None]
    _save(TEX/(key+'_C.png'),np.dstack([np.clip(c,0,255),255.*hole]))
    _save(TEX/(key+'_N.png'),norm(h,.8))
def _meal_maps(key):
    """Stone-ground meal in a heap, 0.2 m tile: cream, crumbly, a few flecks
    of bran, small slides and clots."""
    if _have(key):return
    n=512;rng=np.random.default_rng(seedfor(key))
    broad=_field(n,rng,70.);mid=_field(n,rng,17.);fine=_field(n,rng,4.5);grain=_field(n,rng,1.)
    clot=np.clip(_field(n,rng,6.)-1.1,0.,1.6);bran=np.clip(_field(n,rng,1.3)-2.5,0.,.8)
    h=.9*broad+1.0*mid+.55*fine+.25*grain+1.3*clot
    c=np.array([231.,217.,190.])*(1.+.012*broad+.022*mid+.02*fine+.016*grain)[...,None]
    c=c*(1.+.018*np.tanh(h))[...,None]
    c=c*(1.-bran[...,None])+np.array([176.,138.,92.])*bran[...,None]
    _save(TEX/(key+'_C.png'),c);_save(TEX/(key+'_N.png'),norm(.45*h+.25*grain+.25*fine,.42))
    _save(TEX/(key+'_M.png'),np.dstack([np.clip(.96+.03*h,.6,1),.97+0*h,0*h])*255.)
def _palm(X,Y,cx,cy,turn,side=1):
    """An open hand pressed flat, 0..1; side mirrors left and right."""
    c,s=cos(radians(turn)),sin(radians(turn))
    u=side*((X-cx)*c+(Y-cy)*s);v=-(X-cx)*s+(Y-cy)*c
    m=1.12-np.sqrt((u/.041)**2+((v+.004)/.047)**2)
    for root,tip,wide in (((-.031,.030),(-.047,.098),.0082),((-.010,.040),(-.014,.118),.0088),
                          ((.012,.039),(.016,.112),.0086),((.031,.029),(.044,.090),.0074),((-.036,-.018),(-.083,.030),.0100)):
        ax,ay=root;bx,by=tip;L=hypot(bx-ax,by-ay);ex,ey=(bx-ax)/L,(by-ay)/L
        t=np.clip((u-ax)*ex+(v-ay)*ey,0.,L)
        m=np.maximum(m,1.12-np.hypot(u-ax-t*ex,v-ay-t*ey)/wide)
    return _sm(m/.34)
def _board_maps(key):
    """Row 3.2: the kneading board's own top. Scrubbed plank with meal thrown
    where the dough is worked, swept into arcs by the forearms and the bench
    scraper, lifted by hands, clear where a round has stood, and packed into
    the grain further out. X runs along the board, Y away from the kneader
    (he stands at Y -.64; the lump he turns lies at 0, -.206)."""
    if _have(key):return
    import cv2
    W,H=4096,1024                   # powers of two, or the engine makes no mips
    rng=np.random.default_rng(seedfor(key));L,D=BOARD_SIZE
    X,Y=np.meshgrid((np.arange(W)+.5)/W*L-L/2,D/2-(np.arange(H)+.5)/H*D)
    X=X.astype('f4');Y=Y.astype('f4')
    src=cv2.cvtColor(cv2.imread(str(WOOD_SCAN)),cv2.COLOR_BGR2RGB).astype('f4')
    U=((Y+.41)/.48%1.)*src.shape[1];V=((X+1.3)/1.81%1.)*src.shape[0]
    wood=cv2.remap(np.pad(src,((1,1),(1,1),(0,0)),'wrap'),(U+1).astype('f4'),(V+1).astype('f4'),cv2.INTER_LINEAR)
    lum=wood.mean(2)
    wood=(.55*wood+.45*lum[...,None])*np.array([1.22,1.08,.92],'f4')*1.12
    groove=_sm((lum.mean()-6.-lum)/34.)           # the dark grain holds meal
    fx=np.fft.rfftfreq(W)[None,:]*W/L;fy=np.fft.fftfreq(H)[:,None]*H/D
    def nz(sx,sy,turn=0.):
        c,s=cos(turn),sin(turn);u=fx*c+fy*s;v=-fx*s+fy*c
        o=np.fft.irfft2(np.fft.rfft2(rng.standard_normal((H,W)))*np.exp(-2*pi*pi*((u*sx)**2+(v*sy)**2)),s=(H,W))
        return (o/o.std()).astype('f4')
    broad=nz(.075,.06);mid=nz(.022,.02);fine=nz(.006,.006);grain=nz(.0011,.0011)
    # The film: meal strewn round the working place, thinning softly outwards.
    r=np.sqrt((X/.66)**2+((Y+.10)/.31)**2)
    f=1.0*_sm((1.42-r+.10*broad+.05*mid)/1.02)
    # Two throws of meal from the hand, fanning out towards the far side.
    for ax,ay,turn,reach,k in ((-.16,-.30,2.05,.56,.42),(.20,-.28,.95,.50,.38)):
        dx,dy=X-ax,Y-ay;q=np.hypot(dx,dy);t=np.angle(np.exp(1j*(np.arctan2(dy,dx)-turn)))
        f+=k*np.exp(-(t/.46)**2)*np.exp(-((q-.55*reach)/(.44*reach))**2)*(.8+.25*mid)
    f=np.minimum(f,1.06)*(1.+.10*broad+.09*mid)
    # Strokes that drew the film about: forearms and the scraper on wide arcs
    # round the kneader, short wipes of a hand, dough dragged to the side.
    # Each clears a band in streaks that run along it, and leaves a low ridge
    # beside it and a bank where it ends. (centre, radius, middle angle from
    # +Y, half span, half width, strength; the end is at the + side)
    pick=random.Random(seedfor(key+'strokes'))
    def stroke(cx,cy,R,mid_,span,wide,k):
        x_,y_=X-cx,Y-cy
        t=np.angle(np.exp(1j*(np.arctan2(x_,y_)-mid_)))
        d=np.hypot(x_,y_)-R*(1.+.018*np.sin(3.*t+pick.uniform(0,6)))
        along=t/abs(span)*(1. if span>0 else -1.)
        line=np.array([pick.gauss(0,1) for _ in range(512)])
        fine_=np.convolve(line,np.hanning(5),'same');slow=np.convolve(line,np.hanning(25),'same')
        comb=fine_/fine_.std()*.55+slow/slow.std()*.45
        c_=np.interp(d/wide,np.linspace(-1.6,1.6,512),comb).astype('f4')
        ends=_sm((1.-np.abs(along)+.05*mid)/np.where(along>0,.10,.55))
        band=_sm((wide-np.abs(d)+.0015*mid)/(.30*wide))
        take=np.clip(k*(.82+.30*c_),0.,1.)*ends*band
        ridge=.20*k*np.exp(-((np.abs(d)-1.10*wide)/.0075)**2)*ends*(.8+.4*mid)
        bank=.55*k*np.exp(-((along-1.03)*abs(span)*R/.014)**2)*_sm((wide-np.abs(d))/(.6*wide))*(along>.5)
        return take,(ridge+bank)
    for q in ((0.,-.66,.600,-.55,-.42,.040,.88),(.02,-.66,.735,.34,.46,.034,.80),(-.03,-.66,.845,-.28,-.36,.024,.72),(.05,-.67,.565,.72,.24,.030,.75),
              (-.52,-.33,.190,.75,.70,.024,.78),(.60,-.36,.215,-.62,-.62,.026,.74),(-.30,.42,.260,3.25,.40,.018,.66),(.30,.50,.300,2.95,-.42,.016,.60)):
        take,add_=stroke(*q)
        f=f*(1.-take)+add_*_sm((f+.05)/.4)
    # Clear under the lump, with a rim of meal pushed up around it.
    ring=np.hypot(X/1.10,Y+.206)
    f+=.32*np.exp(-((ring-.200-.008*mid)/.022)**2)
    f*=1.-.93*_sm((.190-ring)/.045)
    # Hands: meal lifted off, a faint rim squeezed out beside the fingers.
    for cx,cy,turn,side,k,drag in ((-.335,-.060,20.,1,.74,26.),(.345,-.050,-17.,-1,.66,10.)):
        # A hand that slid a little as it left: blurred along the fingers.
        p=_palm(X,Y,cx,cy,turn,side).astype('f4')
        size=int(drag)*2+1;ker=np.zeros((size,size),'f4')
        c_,s_=cos(radians(turn)),sin(radians(turn))
        for q in np.linspace(0,drag,60):ker[int(size//2-q*c_*.8),int(size//2-q*s_*.8)]+=1.
        p=.55*p+.45*cv2.filter2D(p,-1,ker/ker.sum())
        p=cv2.GaussianBlur(p,(0,0),3.2)
        wide=cv2.GaussianBlur(p,(0,0),6.)
        f=f*(1.-k*p*np.clip(.86+.13*fine+.12*mid,0,1))+.12*np.clip(wide*1.8-1.5*p,0,1)*_sm(f/.4)
    # Halos round the five resting rounds and the bare ring of a sixth.
    for j in range(3):
        for side in (-1,1):
            q_=np.hypot(X+.514+.241*j,Y-.151*side)*(1.+.02*broad)
            here=not (j==2 and side==1)
            part=_sm(.45+.45*broad+.25*mid)              # never a full ring
            f+=(.34 if here else .42)*np.exp(-((q_-.112)/(.026 if here else .015))**2)*part
            f*=1.-(.6 if here else .85)*_sm((.106-q_)/.03)
            f+=.10*_sm((.165-q_)/.05)*_sm((q_-.100)/.02)*part
    # Spilt from the basin and beside the scoop's heap.
    for cx,cy,rad,k in ((.70,.144,.215,.40),(.985,.115,.115,.5)):
        q_=np.hypot(X-cx,Y-cy);f+=.8*k*np.exp(-((q_-rad*.9)/.05)**2)*_sm(.4+.4*mid+.35*broad)
    f+=.10*np.exp(-((Y-.385)/.03)**2)*_sm(.5+.4*nz(.09,.02))
    # A thin veil further out, and what the grain has kept.
    veil=np.exp(-(X/1.0)**4)*.17*_sm(.6+.35*broad+.15*mid)
    f=np.maximum(f,0.)
    # Dense meal is even; where it thins it breaks up into single grains.
    speck=(.30*grain+.12*fine)*np.exp(-(f/.55)**2)
    cover=(.86+.045*mid+.03*broad)*_sm((f+speck*_sm(f/.12))/1.04)
    cover=np.maximum(cover,veil*(.75+.22*grain))
    cover=np.clip(cover+.42*groove*(1.-cover)*np.exp(-(X/.95)**4)*_sm(.55+.3*broad),0.,.90)
    near=cv2.GaussianBlur(cover.astype('f4'),(0,0),40.)
    loose=np.clip(nz(.0008,.0008)-2.35+.9*_sm(near*2.),0.,1.)*_sm(near*3.5)
    cover=np.clip(np.maximum(cover,.8*np.clip(loose*2.2,0,1)),0.,.90)
    meal_=np.array(MEAL)[None,None,:]*(1.+.012*broad+.014*mid+.02*grain)[...,None]
    # The kneader's edge is darker, handled; old knife marks run across.
    wood=wood*(1.-.22*np.exp(-((Y+.41)/.045)**2)*_sm(1.3-np.abs(X)/.8))[...,None]
    cuts=np.zeros((H,W),'f4')
    pick=random.Random(seedfor(key+'cuts'))
    for k in range(46):
        x0,y0=pick.uniform(-.62,.66),pick.uniform(-.30,.27);ln=pick.uniform(.05,.21);an=pick.gauss(0.,.5)+(0. if k%4 else 1.2)
        p0=(int((x0+L/2)/L*W),int((D/2-y0)/D*H));p1=(int((x0+ln*cos(an)+L/2)/L*W),int((D/2-y0-ln*sin(an))/D*H))
        cv2.line(cuts,p0,p1,pick.uniform(.35,1.),1,cv2.LINE_AA)
    wood=wood*(1.-.34*cuts)[...,None]
    _save(TEX/(key+'_C.png'),_over(wood,meal_,cover))
    h=(lum-lum.mean())/40.*(1.-.88*cover)-.7*cuts*(1.-cover)+cover*(.55+.35*mid+.18*fine+.16*grain)
    _save(TEX/(key+'_N.png'),norm(h,.55))
    _save(TEX/(key+'_M.png'),np.dstack([.98+0*h,.72+.24*cover,0*h])*255.)
def materials():
    """Register the package's finishes before any geometry uses them. All names
    are new; no existing recipe or texture is redefined."""
    if 'MeseLinenRed' in surfaces:return
    _linen_maps({'MeseLinenRedA':[(.045,.0035,MADDER),(.076,.0125,MADDER),(.107,.0035,MADDER),(.134,.0022,MADDER)],
                 'MeseLinenBlueA':[(.050,.0048,WOAD),(.074,.0048,WOAD),(.114,.0024,WOAD)],'MeseLinenPlainA':[]},'MeseLinenA')
    for k in ('Red','Blue','Plain'):
        finish('MeseLinen'+k,0xffffff,1.,0.,(.8,1.),colorMap='MeseLinen'+k+'A_C',normalMap='MeseLinenA_N',armMap='MeseLinenA_M',both=True)
    def mapped(name,key,metres,tint=(1.,1.,1.),**kw):
        finish(name,list(tint),1.,0.,metres,colorMap=key+'_C',normalMap=key+'_N',armMap=key+'_M',**kw)
    _dough_maps('MeseDoughB');mapped('MeseDough','MeseDoughB',(.4,.4))
    _loaf_maps('MeseLoavesA');mapped('MeseLoafCrust','MeseLoavesA',(1.,1.))
    _crust_maps('MeseRingCrustA');mapped('MeseRingCrust','MeseRingCrustA',(.3,.3),(1.16,1.13,1.06))
    _crumb_maps('MeseCrumbA');mapped('MeseCrumb','MeseCrumbA',(.16,.16))
    _meal_maps('MeseMealB');mapped('MeseMeal','MeseMealB',(.2,.2))
    for k in FLOOR_SIZE:mapped('MeseFloorMeal'+k,FLOOR_MAP+k,(1.,1.))      # painted by MealFloor.finish
    _board_maps(BOARD_MAP);mapped('MeseBoardTop',BOARD_MAP,(1.,1.))
    clone('MeseTroughWood','Wood',[1.75,1.42,1.08],rough=1.08)
    clone('MeseSieveRim','Wood',[1.30,.88,.54],rough=1.35)
    _hair_maps('MeseSieveHairC');mapped('MeseSieveHair','MeseSieveHairC',(.128,.128))
    for name,kind in (('MeseSieveHide','hide'),('MeseSieveBolt','bolt')):
        _net_maps(name+'A',kind)
        finish(name,0xffffff,.86,0.,(.064,.064),colorMap=name+'A_C',normalMap=name+'A_N',cutout=True)
    # Coarse red-brown earthenware, duller than the shop's jugs.
    clone('MeseEarthenware','Pottery',[.74,.72,.68],rough=1.3)


# -------------------------------------------------------------- 3.1 linen
def linen(f,mat,x,y,z,w,d,drop,seed,fold=1.,rumple=0.):
    """One woven sheet over a shelf's front edge, in place of cloth_edge with
    the same arguments and envelope: flat from y-d to y, hanging `drop` at
    about y+.03, with folds that open downwards, a rolled hem and selvedges.
    The material is two-sided: the sheet is never drawn twice."""
    r=random.Random(seedfor('MeseLinen'+str(seed)))
    ph=[r.uniform(0,tau) for _ in range(5)]
    q0=d-.012;bend=.03;R=bend/(pi/2);L=q0+bend+drop-.012
    flat=max(2,int(q0/(.03 if rumple else .075)))
    m=max(4,int((drop-.012)/.02))
    qs=[q0*i/flat for i in range(flat)]+[q0+bend*i/4 for i in range(4)]+[q0+bend+(drop-.012)*i/m for i in range(m+1)]
    nu=max(14,int(w/.024));s=np.linspace(0.,1.,nu+1)
    # Soft creases where the sheet was folded and pulled: (across, along, turn, length, height).
    creases=[(r.uniform(-.5,.5)*w,r.uniform(.1,1.)*q0,r.gauss(1.35,.45),r.uniform(.08,.22),r.choice((-1,1))*r.uniform(.4,1.)) for _ in range(int(3+9*w))] if rumple else []
    rows=[]
    for q in qs:
        rip=np.sin(s*w*11.+ph[0])*.6+.4*np.sin(s*w*23.+ph[1])
        u=x+w*(s-.5)
        if q<=q0:
            lift=.0024+.0011*rip*sin(q*17.+ph[2])
            for a,b,t,ln,k in creases:
                du,dq=w*(s-.5)-a,q-b
                along=du*cos(t)+dq*sin(t);across=-du*sin(t)+dq*cos(t)
                lift=lift+rumple*k*np.exp(-(across/.013)**2-(along/ln)**2)
            rows.append(np.column_stack([u,0*u+y-d+q+.0053,0*u+z+np.maximum(lift,-.004)]))
        elif q<=q0+bend:
            a=(q-q0)/bend*pi/2
            rows.append(np.column_stack([u,0*u+y-.012+R*sin(a)+.0053,0*u+z+.0024-R*(1-cos(a))]))
        else:
            v=q-q0-bend;g=fold*(.004+.075*v)
            k=np.sin(s*w*31.+ph[3]+1.8*v)*.62+.3*np.sin(s*w*17.+ph[4]-2.*v)
            rows.append(np.column_stack([u+.012*v*np.sin(9.*s*w+ph[1]),y-.012+R+.0053+g*(k+.55),z+.0024-R-v*(1.-.04*np.abs(k)*fold)]))
    G=np.array(rows);Q=np.array(qs)[:,None]
    hang=np.clip((Q-q0-bend)/max(.01,drop),0.,1.)
    soil=np.array([[cloud(p[0]+3.*ph[0],q+ph[1],.13,1) for p in row] for row,q in zip(G,qs)])
    grip=np.exp(-((Q-q0-.03)/.035)**2)*.05                     # hands on the front edge
    v=.95-.09*hang-grip-.07*soil
    C=dye(np.stack([v,v*(.988-.012*soil),v*(.965-.03*soil)],-1))
    T=np.stack(np.broadcast_arrays(s[None,:]*w/.8,L-Q),-1)
    lay(f,mat,G,T,C,toward=(0.,.35,1.))
    for i in range(nu):f.rod('MeseLinenPlain',tuple(G[-1,i]),tuple(G[-1,i+1]),.0021,c=.8,n=5)
    for i in (0,nu):
        for j in range(len(qs)-1):f.rod('MeseLinenPlain',tuple(G[j,i]),tuple(G[j+1,i]),.0013,c=.8,n=4)
def wicker(f,x,y,z,R,h,rows,stakes=27,strand=.0044,mat='Rope',c=(.55,.85),rng=None):
    """Woven wall: R(t) is the radius at height share t; weavers pass in front
    of and behind the stakes, row by row the other way."""
    g=f.sub(x,y,z);rng=rng or random.Random(5)
    for i in range(stakes):
        a=tau*i/stakes
        pts=[(R(t)*cos(a),R(t)*sin(a),h*t) for t in (0.,.33,.66,1.)]
        for p,q in zip(pts,pts[1:]):g.rod(mat,p,q,strand*.9,c=rng.uniform(*c),n=5)
    for k in range(rows):
        t=(k+.5)/rows;col=rng.uniform(*c);n=2*stakes;prev=None
        for i in range(n+1):
            a=tau*i/n;s=(0. if i%2 else (1. if (i//2+k)%2 else -1.))
            p=((R(t)+s*strand*1.15)*cos(a),(R(t)+s*strand*1.15)*sin(a),h*t)
            if prev:g.rod(mat,prev,p,strand,c=col,n=5)
            prev=p
def lined_basket(f,x,y,z,r,h,turn):
    """Row 3.1: the two trays on the counter, which mask the loaf that changes
    hands. A wicker bowl lined with a square linen napkin whose four corners
    hang over the rim, pleated where it is pushed into the round. It stays
    inside the old lining's envelope: rim at most h+.022, radius at most
    1.155 r, the same closed bowl."""
    g=f.sub(x,y,z)
    wicker(f,x,y,z,lambda t:r*(.80+.215*sin(t*pi/2)),h,max(5,int(h/.0095)),25,.0041)
    g.drum('Rope',0,0,.0,r*.8,.006,25,c=.6)
    for k in range(2):g.ring('Rope',0,0,h-.001+.004*k,r*(1.0+.012*k),.006,31,6,c=.62)
    from scipy.interpolate import PchipInterpolator
    arc=[(.002,.022),(.32,.022),(.59,.024),(.728,.032),(.811,.049),(.856,h-.002),(.91,h+.017),(.979,h+.021),(1.05,h+.016)]
    prof=PchipInterpolator(np.arange(len(arc)),arc,axis=0)(np.linspace(0,len(arc)-1,24))
    n=120;a=tau*np.arange(n)/n
    pick=random.Random(seedfor('MeseNapkin%g'%turn))
    # Pleats: most of the slack gathers beside the four corners.
    pleats=[(radians(turn+90.*k+pick.gauss(0.,17.)),pick.uniform(.045,.10),pick.uniform(.5,1.)*(1 if j%3 else -1)) for k in range(4) for j in range(5)]
    crease=sum(k*np.exp(-(np.angle(np.exp(1j*(a-c)))/w)**2) for c,w,k in pleats)
    away=np.abs(((np.degrees(a)-turn)%90.)-45.)/45.             # 0 mid-side... 1 at a corner
    hang=.012+(h-.004)*np.clip(away,0,1)**1.9
    rows=[]
    for v,hh in prof:
        k=_sm((v-.42)/.4)
        rad=r*v*(1.+.008*np.sin(5*a+3*v))-.0042*k*crease
        rows.append(np.column_stack([rad*np.cos(a),rad*np.sin(a),hh+.0018*np.sin(7*a)*v+.0052*k*crease*(1.-.55*_sm((v-.85)/.1))]))
    for k in range(1,8):
        e=hang*k/7.;rad=r*(1.05+.05*np.minimum(1.,e/.03))+.0035*np.sin(9*a+2.)*k/7.+.0030*crease*k/7.
        rows.append(np.column_stack([rad*np.cos(a),rad*np.sin(a),np.maximum(.004,h+.016-e)]))
    G=np.array(rows)
    # Never above the old lining, never out over the counter.
    G[...,2]=np.minimum(G[...,2],h+.0225)
    far=np.hypot(G[...,0],G[...,1]);G[...,:2]*=np.minimum(1.,1.135*r/np.maximum(far,1e-6))[...,None]
    N=smooth(G,True);up=np.zeros_like(G);up[:len(prof),:,2]=1.;up[len(prof):,:,:2]=G[len(prof):,:,:2]/r
    deep=np.clip((G[...,2]-.02)/(h),0,1)
    v=.80+.15*deep-.11*np.clip(-crease,0,1)[None,:]*_sm((np.hypot(G[...,0],G[...,1])/r-.35)/.3)
    T=np.concatenate([G,G[:,:1]],1)[...,:2]*[1/.8,1.]+[.2,.35]
    lay(g,'MeseLinenPlain',G,T,dye(np.stack([v,v*.985,v*.955],-1)),wrap=True,toward=up,N=N)
    edge=G[-1]
    for i in range(n):g.rod('MeseLinenPlain',tuple(edge[i]),tuple(edge[(i+1)%n]),.0015,c=.8,n=4)
    g.drum('MeseLinenPlain',0,0,.004,.02,.018,19,c=.62)


# --------------------------------------------------------------- 3.2 meal
def board_top(t):
    """The kneading board: the old slab's place and size, its top exactly at
    z 0 of the board frame (BOARD), one painted plate with a worn bevel."""
    L,D=BOARD_SIZE;b=.010;th=.046;nx,ny=28,10
    xs=[-L/2+b+(L-2*b)*i/nx for i in range(nx+1)];ys=[-D/2+b+(D-2*b)*j/ny for j in range(ny+1)]
    uv=lambda x,y:((x+L/2)/L,(D/2-y)/D)
    c=rgba(1.,1.,1.);e=rgba(.62,.56,.48)
    for i in range(nx):
        for j in range(ny):
            q=[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])]
            quad(t,'MeseBoardTop',[(x,y,0.) for x,y in q],c,(0,0,1),[uv(*p) for p in q])
    o=[(-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2)];k=[(-L/2+b,-D/2+b),(L/2-b,-D/2+b),(L/2-b,D/2-b),(-L/2+b,D/2-b)]
    for i in range(4):
        j=(i+1)%4;w=((o[i][0]+o[j][0])/2,(o[i][1]+o[j][1])/2,.5)
        quad(t,'MeseBoardTop',[(*k[i],0.),(*k[j],0.),(*o[j],-b),(*o[i],-b)],[c,c,e,e],w,[uv(*k[i]),uv(*k[j]),uv(*o[j]),uv(*o[i])])
        quad(t,'PeelWood',[(*o[i],-b),(*o[j],-b),(*o[j],-th),(*o[i],-th)],e,(w[0],w[1],0.))
    quad(t,'PeelWood',[(*p,-th) for p in o],e,(0,0,-1))
def heap(f,x,y,z,r,h,seed,mat='MeseMeal',flat=0.,lip=None):
    """A slumped heap of meal or grain: a broad rounded top, uneven foot, small
    slips with their toes down the sides, clots, and the shallow hollow left
    by a scoop. All of it is a field over x and y: nothing runs together at
    the peak, or the heap looks like cloth drawn over a point. lip: it lies in
    a vessel; round the heap the meal runs out level, at z, to that radius,
    which is inside the vessel's wall."""
    rng=random.Random(seedfor('MeseHeap'+str(seed)));ph=[rng.uniform(0,tau) for _ in range(6)];n,m=84,26
    a=tau*np.arange(n)/n;ox,oy=rng.uniform(0,9),rng.uniform(0,9)
    t=np.arange(m+1)[:,None]/m
    out=lip if lip else r*(1.+(.06*np.sin(3*a+ph[0])+.04*np.sin(5*a+ph[1])+.02*np.sin(11*a+ph[4]))*t)
    X,Y=out*t*np.cos(a),out*t*np.sin(a);edge=np.broadcast_to(t,X.shape)
    grain=lambda size,salt:np.array([[cloud(ox+u,oy+v,size,salt)-.5 for u,v in zip(p_,q_)] for p_,q_ in zip(X,Y)])
    # The outline of a heap in a vessel is uneven too; its top lies off centre.
    big=grain(.07,2)
    q=np.hypot(X-.05*r*cos(ph[2]),Y-.05*r*sin(ph[2]))/r*(1.+.22*big) if lip else edge*(1.+.10*big*edge*(1.-edge))
    u=np.minimum(q,1.);e=.42;peak=sqrt(1.+e*e)
    hh=(.6*(peak-np.sqrt(u*u+e*e))/(peak-e)+.4*(1.-u*u)**1.5)*(1.-flat)+flat*(1.-u**6)
    if lip:hh=.5*(hh+np.sqrt(hh*hh+.0036))-.03*u                    # its foot runs out softly
    side=_sm((u-.18)/.3)*_sm((1.05-u)/.35)*(1.-.5*flat)
    for _ in range(11):
        w=rng.uniform(0,tau);d=rng.uniform(.45,.85)*r;x_,y_=X-d*cos(w),Y-d*sin(w)
        along=(x_*cos(w)+y_*sin(w))/(rng.uniform(.14,.26)*r);across=(-x_*sin(w)+y_*cos(w))/(rng.uniform(.07,.15)*r)
        hh=hh+rng.uniform(.03,.075)*side*np.exp(-along**2-across**2)*np.tanh(2.2*along-.6)       # a slip: hollow above, toe below
    w=ph[3];x_,y_=X-.60*r*cos(w),Y-.60*r*sin(w)
    hh=hh-.13*np.exp(-((x_*cos(w)+y_*sin(w))/(.26*r))**2-((-x_*sin(w)+y_*cos(w))/(.34*r))**2)
    rough=(.20*big+.11*grain(.030,4)+.055*grain(.012,5))*(1. if lip else _sm((1.-edge)/.25))
    hh=h*(hh+rough*(.45+.55*_sm((1.1-u)/.5)))
    if lip:hh=hh+.004*np.exp(-((lip-lip*edge)/.012)**2)              # a little clings to the wall
    else:hh=np.maximum(0.,hh)*(edge<1.)
    G=np.stack([x+X,y+Y,z+hh],-1);N=smooth(G,True);N[0]=N[1].mean(0)/np.linalg.norm(N[1].mean(0))
    T=np.concatenate([G,G[:,:1]],1)[...,:2]/.2+np.concatenate([G,G[:,:1]],1)[...,2:]*[1.5,2.5]
    v=.94+0*G[...,0]
    lay(f,mat,G,T,dye(np.stack([v,.992*v,.975*v],-1)),wrap=True,N=N)
SACKS=((2.943,-7.546),(3.561,-7.622),(3.226,-6.923),(4.569,-1.093),(4.029,-1.199),(4.581,-1.677))
def _spread(d,r):return np.exp(-(np.maximum(0.,d)/r)**2)
def meal_env(x,y):
    """0..1: how thick meal may lie on the floor at shop (x, y). Most where it
    falls: round the sacks, below the kneading table's long edges and where the
    kneader stands, along the trough and below its sieve; a thin film carried in
    over the threshold, further along the way through the central arch."""
    x,y=np.asarray(x,'f8'),np.asarray(y,'f8')
    ax,ay=.2079,.9781
    u=(x-3.186)*ax+(y+3.515)*ay;v=-(x-3.186)*ay+(y+3.515)*ax          # along the table and across it, +v the room
    wide=.36*_spread(np.hypot(np.maximum(0.,np.abs(u)-1.),np.maximum(0.,np.abs(v)-.3)),.45)
    edges=_spread(np.abs(u)-1.05,.28)*np.maximum(.66*np.exp(-((v-.50)/.17)**2),.74*np.exp(-((v+.52)/.24)**2))
    sacks=np.zeros_like(x)
    for a,b in SACKS:
        d=np.hypot(x-a,y-b)-.24
        sacks=np.maximum(sacks,np.maximum(.86*_spread(d,.12),.38*_spread(d,.36)))
    trough_=np.maximum(.52*_spread(np.abs(y+2.83)-.62,.30)*_spread(4.36-x,.26),.80*_spread(np.hypot(x-4.40,y+2.22)-.05,.22))
    bay=.12+.44*_sm((x+1.55)/.5)-.10*_sm((x-1.45)/.5)-.24*_sm((x-3.7)/.8)
    way=np.exp(-((x-.05-.10*y)/.50)**2)
    behind=np.maximum(0.,-y)
    front=((bay+.12*way)*np.exp(-(behind/(.42+.52*way))**1.4)+.34*bay*np.exp(-(behind/.15)**1.5))*(y>-1.6)
    return 1.-(1.-np.maximum(wide,edges))*(1.-sacks)*(1.-trough_)*(1.-front)
# Feet that carried meal along: x, y, turn (0 walks out to the street, 180 in),
# foot (-1 left, 1 right), strength (below 0: meal lifted off the film).
STEPS=((2.62,-2.62,24.,1,.62),(2.28,-2.16,30.,-1,.52),(2.10,-1.55,20.,1,.42),(1.72,-1.13,27.,-1,.33),(1.52,-.56,18.,1,.30),
       (3.93,-3.33,-8.,-1,-.50),(4.02,-3.88,205.,1,-.46),(4.13,-2.42,172.,1,-.55),(3.98,-2.02,14.,-1,.50),(3.62,-1.56,40.,1,.40),
       (.18,-.42,186.,-1,-.42),(-.02,-.92,193.,1,.30),(-.35,-1.36,204.,-1,.22),(.62,-.55,8.,1,-.36))
# The painted plates: x range, y range, v range in the image, image name.
FLOOR_PLATES=(((1.0,5.08),(-5.26,0.),(0.,1.),'A'),((-2.32,2.16),(-1.56,0.),(0.,.5),'B'),((2.2,4.25),(-8.30,-6.30),(.5,1.),'B'))
FLOOR_SIZE={'A':(2048,4096),'B':(2048,2048)}
FLOOR_MAP='Panel_MeseFloorMeal2'
FLOOR_SEED='MeseFloorMeal'
class MealFloor:
    """Row 3.2: meal on package 2a's floor. A stone on which no meal lies is
    handed back untouched. Another keeps its place, shape and stone, but its
    colour, relief and roughness come from a plate in which that same stone is
    painted at the same place and scale, with the meal lying on it; vertex
    colour cannot draw anything finer than the mesh, and the project's
    materials have no soft transparency. finish() paints the plates (when
    they are missing) and fills the joints between these stones with meal.
    The plates hold a picture of the stones: whoever changes the layout,
    tints or maps of mese_shell.floor must give FLOOR_MAP a new name."""
    def __init__(self):self.stones=[]
    @staticmethod
    def carries(x0,x1,y0,y1):
        X,Y=np.meshgrid(np.linspace(x0,x1,9),np.linspace(y0,y1,9))
        return meal_env(X,Y).max()>.05 or any(x0-.05<x<x1+.05 and y0-.14<y<y1+.14 for x,y,*_ in STEPS)
    def stone(self,mat,cell,rect,cf,uvf):
        x0,x1,y0,y1=cell
        if self.carries(x0,x1,y0,y1):
            for (a0,a1),(b0,b1),(v0,v1),name in FLOOR_PLATES:
                if x0>=a0 and x1<=a1 and y0>=b0 and y1<=b1:
                    self.stones.append((name,(a0,a1,b0,b1,v0,v1),mat,cell,rect,cf,uvf))
                    white=rgba(1.,1.,1.)
                    return 'MeseFloorMeal'+name,lambda x,y:white,lambda x,y:((x-a0)/(a1-a0),v0+(v1-v0)*(y-b0)/(b1-b0))
        return mat,cf,uvf
    def finish(self,f):
        for name,size in FLOOR_SIZE.items():
            if not _have(FLOOR_MAP+name):self.paint(name,*size)
        from shapely.geometry import Polygon,box as cell_
        from shapely.ops import unary_union
        from mese_shell import _pieces
        gaps=unary_union([cell_(c[0],c[2],c[1],c[3]) for *_,c,r,cf,uvf in self.stones]).difference(unary_union([cell_(r[0],r[2],r[1],r[3]) for *_,c,r,cf,uvf in self.stones]))
        def lies(x,y):return float(_sm(1.5*meal_env(x,y)*(.35+.95*cloud(x,y,.16,7))+.10*cloud(x,y,.03,8)-.10))
        # Thin meal shows the dark joint; darker mixes than .12 would round to
        # red and green in 8-bit vertex colour, so those cells are left open.
        def tint(k):return rgba(*mixc((.062,.044,.036),(.80,.785,.76),.92*max(k,.12)))
        for part in getattr(gaps,'geoms',[gaps]):
            x0,y0,x1,y1=part.bounds
            nx,ny=max(1,int(ceil((x1-x0)/.4))),max(1,int(ceil((y1-y0)/.4)))
            for i in range(nx):
                for j in range(ny):
                    bit=part.intersection(cell_(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,x0+(x1-x0)*(i+1)/nx,y0+(y1-y0)*(j+1)/ny))
                    c=bit.centroid if not bit.is_empty else None
                    if c is None or meal_env(c.x,c.y)<.10:continue
                    for g in getattr(bit,'geoms',[bit]):
                        if g.geom_type!='Polygon' or g.area<1e-7:continue
                        for q in _pieces(g,.05):
                            k=[lies(*v) for v in q]
                            if max(k)>.16:quad(f,'MeseMeal',[(*v,-.0084) for v in q],[tint(v) for v in k],(0.,0.,1.))
        # The threshold's slab (top z -.0070) reaches .11 m in under the first
        # flags, whose worn edges lie lower still: it hid the meal and left a
        # bare notch at the end of every joint. A tongue of meal just above
        # the slab and wider than the joint closes it, out to y -.016, where
        # the slab's own meal begins; dappled like the flags beside it.
        def dapple(x,y):
            k=float(_sm(.62*cloud(x,y,.026,9)+.38*cloud(x,y,.011,10)+.55*(lies(x,y)-.5)))
            return rgba(*mixc((.19,.178,.17),(.70,.68,.655),k))
        ends=gaps.intersection(cell_(-9.,-.11,9.,-.03))
        for g in getattr(ends,'geoms',[ends]):
            if g.is_empty:continue
            x0,y0,x1,y1=g.bounds
            if y1-y0<.06 or x1-x0>.06 or meal_env(.5*(x0+x1),-.06)<.10:continue
            for q in _pieces(Polygon([(x0,-.18),(x1,-.18),(x1+.014,-.116),(x1+.024,-.016),(x0-.024,-.016),(x0-.014,-.116)]),.013):
                quad(f,'MeseMeal',[(*v,-.0067) for v in q],[dapple(*v) for v in q],(0.,0.,1.))
    def paint(self,name,W,H):
        """Stone and meal in one image, in linear light (package 2b's method)."""
        import cv2
        from mese_front import sole
        C=np.zeros((H,W,3),'f4');N=np.zeros((H,W,3),'f4');N[...,2]=1.;M=np.zeros((H,W,2),'f4');M[...]=(.8,.95)
        O=np.zeros((H,W),'f4');L=np.zeros((H,W),'f4')
        scans={}
        def scan(mat):
            r=surfaces[mat]
            if mat not in scans:scans[mat]=[cv2.cvtColor(cv2.imread(str(TEXTURES/(r[k]+'.png')),cv2.IMREAD_COLOR),cv2.COLOR_BGR2RGB).astype('f4') for k in ('colorMap','normalMap','armMap')]
            return r,scans[mat]
        for region in dict.fromkeys(q[1] for q in self.stones if q[0]==name):
            a0,a1,b0,b1,v0,v1=region
            r0,r1=int(round(v0*H)),int(round(v1*H));h=r1-r0
            gx=a0+(np.arange(W)+.5)/W*(a1-a0);gy=b0+(np.arange(h)+.5)/h*(b1-b0)
            for grow in (4,0):                 # first a rim round each stone, for the mips
                for q in self.stones:
                    if q[0]!=name or q[1]!=region:continue
                    _,_,mat,cell,(x0,x1,y0,y1),cf,uvf=q
                    i0,i1=np.searchsorted(gx,(x0,x1));j0,j1=np.searchsorted(gy,(y0,y1))
                    i0,i1,j0,j1=max(0,i0-grow-1),min(W,i1+grow+1),max(0,j0-grow-1),min(h,j1+grow+1)
                    X,Y=np.meshgrid(gx[i0:i1],gy[j0:j1])
                    r,(tc,tn,tm)=scan(mat);n=tc.shape[0]
                    o=np.array(uvf(0.,0.));ex=np.array(uvf(1.,0.))-o;ey=np.array(uvf(0.,1.))-o
                    U=((o[0]+ex[0]*X+ey[0]*Y)%1.)*n-.5;V=((o[1]+ex[1]*X+ey[1]*Y)%1.)*n-.5
                    c,nn,m=(cv2.remap(np.pad(t,((1,1),(1,1),(0,0)),'wrap'),(U+1.).astype('f4'),(V+1.).astype('f4'),cv2.INTER_LINEAR) for t in (tc,tn,tm))
                    # The stone's own vertex colours, on a 25 mm grid.
                    kx,ky=max(2,int((x1-x0)/.025)),max(2,int((y1-y0)/.025))
                    hue=np.array([[cf(x0+(x1-x0)*(i+.5)/kx,y0+(y1-y0)*(j+.5)/ky)[:3] for i in range(kx)] for j in range(ky)],'f4')
                    hue=(hue/255.)**(1/2.2)
                    hue=cv2.remap(hue,((X-x0)/(x1-x0)*kx-.5).astype('f4'),((Y-y0)/(y1-y0)*ky-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                    s_=np.s_[r0+j0:r0+j1,i0:i1]
                    C[s_]=_lin(c/255.)*np.array(r['color'])*hue
                    tx,ty=nn[...,0]/127.5-1.,nn[...,1]/127.5-1.
                    du=np.array([ex[0],ey[0]]);dv=np.array([ex[1],ey[1]]);du=du/np.hypot(*du);dv=dv/np.hypot(*dv)
                    N[s_]=np.dstack([tx*du[0]+ty*dv[0],tx*du[1]+ty*dv[1],np.ones_like(tx)])
                    M[s_]=np.dstack([m[...,0]/255.,m[...,1]/255.*r['rough']])
            O[r0:r1],L[r0:r1]=self.cover(*np.meshgrid(gx,gy),name+str(int(v0*2)),sole)
        o=O[...,None]
        rng=np.random.default_rng(seedfor(FLOOR_SEED+name+'tone'))
        tone=_blur(rng,(H,W),24.,24.)*.02+_blur(rng,(H,W),1.,1.)*.03
        white=_lin(np.array(MEAL)/255.)*(1.+tone)[...,None]
        _save(TEX/(FLOOR_MAP+name+'_C.png'),_enc(np.clip(C*(1.-o)+white*o,0.,1.))*255.)
        nx,ny=(N[...,k]*(1.-.88*O)-.10*np.gradient(L,axis=1-k) for k in (0,1))
        nz=np.sqrt(np.clip(1.-nx*nx-ny*ny,.05,1.))
        _save(TEX/(FLOOR_MAP+name+'_N.png'),127.5+127.5*np.dstack([nx,ny,nz]))
        _save(TEX/(FLOOR_MAP+name+'_M.png'),np.dstack([M[...,0]*(1-O)+.98*O,np.clip(M[...,1]*(1-O)+.97*O,0,1),0*O])*255.)
    def cover(self,X,Y,salt,sole):
        """How much of the stone the meal hides (0..0.88), and its lumps."""
        import cv2
        px,py=X[0,1]-X[0,0],Y[1,0]-Y[0,0]
        rng=np.random.default_rng(seedfor(FLOOR_SEED+salt));pick=random.Random(seedfor(FLOOR_SEED+salt+'strokes'))
        nz=lambda a,b=None:_blur(rng,X.shape,a/px,(b or a)/py)
        env=meal_env(X,Y).astype('f4')
        broad=nz(.15);mid=nz(.042);fine=nz(.011);grain=nz(.0019)
        f=env*(1.+.36*broad+.22*mid+.09*fine)
        fibre=nz(.0035,.0035)
        # Feet and the hem of a broom draw it out: along the table beside it,
        # inwards and outwards behind the threshold.
        def near(x,y,r):
            return np.s_[max(0,np.searchsorted(Y[:,0],y-r)):np.searchsorted(Y[:,0],y+r),max(0,np.searchsorted(X[0],x-r)):np.searchsorted(X[0],x+r)]
        done=0
        for _ in range(4000):
            if done>=150:break
            x,y=pick.uniform(X[0,0],X[0,-1]),pick.uniform(Y[0,0],Y[-1,0])
            e=float(meal_env(x,y))
            if e<.10 or pick.random()>e*1.6:continue
            done+=1
            turn=pick.gauss(0.,30.) if y>-1.5 and x<3.6 else pick.gauss(-12.,34.)
            size,wide_=pick.uniform(.10,.26),pick.uniform(.016,.045)
            push=pick.uniform(.18,.42)*(1. if pick.random()<.36 else -1.)*min(1.,e*2.2);bend=pick.uniform(-1.1,1.1)
            w=near(x,y,.42);x_,y_=X[w]-x,Y[w]-y
            if not x_.size:continue
            c,s_=cos(radians(turn)),sin(radians(turn))
            v=-x_*s_+y_*c;u=x_*c+y_*s_+bend*v*v
            comb=np.interp(u/wide_,np.linspace(-2.5,2.5,81),[pick.gauss(0,1) for _ in range(81)])
            f[w]+=push*np.exp(-(u/wide_)**2-(np.abs(v)/size)**3)*(1.+.35*comb+.15*fibre[w])
        for x,y,turn,side,k in STEPS:
            w=near(x,y,.2);x_,y_=X[w]-x,Y[w]-y
            if not x_.size:continue
            c,s_=cos(radians(turn)),sin(radians(turn))
            f[w]+=k*sole(x_*c+y_*s_,-x_*s_+y_*c,side)*np.clip(.80+.28*mid[w]+.16*fibre[w],0.,1.3)
        reach=_sm((env-.03)/.10)
        for x,y,*_ in STEPS:reach=np.maximum(reach,_sm((.24-np.hypot(X-x,Y-y))/.08))
        f=np.maximum(0.,f)*reach
        # A haze wherever meal has settled, thicker drifts in it, loose grains.
        haze=.36*_sm(env/.60)*reach*np.clip(.70+.24*broad+.13*mid+.10*fine+.13*grain,0.,1.3)
        speck=(.15*grain+.08*fine)*np.exp(-(f/.6)**2)*_sm(f/.15)
        drift=.76*_sm((f+speck-.16)/1.02)*(1.+.05*grain)
        loose=np.clip(nz(.0014)-2.45+.8*_sm(f),0.,1.)*_sm(f/.20)
        o=1.-(1.-np.clip(haze,0.,1.))*(1.-np.clip(drift,0.,1.))
        o=np.clip(np.maximum(o,.62*np.clip(loose*2.,0,1)),0.,.84)
        return o,o*(.6+.35*mid+.25*fine+.12*grain)
def _blur(rng,shape,sx,sy):
    """Unit-variance noise blurred by sx texels along the rows, sy across."""
    H,W=shape
    fx=np.fft.rfftfreq(W)[None,:];fy=np.fft.fftfreq(H)[:,None]
    o=np.fft.irfft2(np.fft.rfft2(rng.standard_normal(shape,dtype='f4'))*np.exp(-2*pi*pi*((fx*sx)**2+(fy*sy)**2)),s=shape)
    return (o/o.std()).astype('f4')
def basin_mesh():
    """Row 3.9: a wide basin of coarse earthenware for the working flour, in
    place of the white dish (radius .208, height .131)."""
    p=Frame(Piece('MeseBasin',df=False))
    prof=[(0,.105),(.005,.117),(.012,.121),(.03,.131),(.058,.155),(.085,.178),(.106,.194),(.114,.203),(.122,.2075),(.128,.2065),
          (.131,.202),(.129,.195),(.121,.189),(.10,.176),(.074,.156),(.05,.135),(.03,.118),(.018,.100),(.016,.001)]
    p.lathe('MeseEarthenware',0,0,0,[(z,r*(1.+.004*sin(z*330.))) for z,r in prof],56,c=.92,warp=.006)
    p.mesh.save(False)


# -------------------------------------------------------------- 3.3 dough
def rounded(rx,ry,h,prof,seed,n=72,m=28,wave=1.,lean=0.):
    """A round loaf or lump as a grid from the top's centre to the middle of
    its underside, with the distance s along its skin. prof: (radius, height)
    shares from the top outwards and back under."""
    from scipy.interpolate import PchipInterpolator
    pick=random.Random(seedfor(seed));ph=[pick.uniform(0,tau) for _ in range(8)]
    q=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,m+1))
    a=tau*np.arange(n)/n
    plan=1.+wave*(.018*np.sin(3*a+ph[0])+.012*np.sin(5*a+ph[1])+.007*np.sin(8*a+ph[2]))
    rows=[]
    for p,z in q:
        tall=1.+wave*(.030*np.sin(2*a+ph[3])*p+.018*np.sin(5*a+ph[4])*p+.012*np.sin(3*a+ph[5])*p*p)
        k=p*(1.+(plan-1.)*_s(p/.5))
        rows.append(np.column_stack([rx*k*np.cos(a)+lean*z*h,ry*k*np.sin(a),np.maximum(0.,h*z*tall)]))
    G=np.array(rows)
    r_=.5*(rx+ry);s=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(q[:,0])*r_,np.diff(q[:,1])*h))])
    return G,s,a
DOME=((0.,1.),(.28,.985),(.52,.935),(.72,.83),(.88,.65),(.97,.43),(1.,.27),(.985,.13),(.93,.03),(.80,0.),(.4,0.),(0.,0.))
FLAT=((0.,1.),(.42,.985),(.66,.93),(.83,.80),(.94,.58),(1.,.34),(.985,.16),(.92,.035),(.78,0.),(.4,0.),(0.,0.))
SLUMP=((0.,1.),(.30,.98),(.54,.91),(.73,.78),(.88,.57),(.965,.36),(1.,.18),(.985,.07),(.90,.0),(.75,0.),(.4,0.),(0.,0.))
def skinned(p,mat,G,s,a,centre,tone,clamp=None,turn=None):
    """Lay a rounded() body with a map rolled out from the top's centre;
    turn: mirrored and turned by so much (radians)."""
    s_=np.minimum(s,clamp) if clamp else s
    b=np.append(a,a[0]+tau)
    if turn is not None:b=turn-b
    T=np.stack([centre[0]+s_[:,None]*np.cos(b)[None,:],centre[1]+s_[:,None]*np.sin(b)[None,:]],-1)
    out=G-np.array([0.,0.,.35*G[...,2].max()])
    N=smooth(G,True)
    if np.sum(N*out)<0:N=-N
    N[0]=(0,0,1);N[-1]=(0,0,-1)
    lay(p,mat,G,T,dye(tone),wrap=True,toward=out,N=N)
DOUGH=((.150,.145,.100),(.154,.140,.090),(.158,.152,.066))
def dough_body(i):
    rx,ry,h=DOUGH[i]
    return rounded(rx,ry,h,SLUMP,'MeseDough'+str(i),wave=1.15,lean=.05*(i-1))
def dough_meshes():
    """Row 3.3: raw rounds with the footprint of Unbaked (radius .147), so the
    instances swap one for one: soft, slumped, no ribs."""
    for i,(rx,ry,h) in enumerate(DOUGH):
        p=Frame(Piece('MeseDough'+str(i),df=False));G,s,a=dough_body(i)
        v=.97*(.66+.34*_sm(G[...,2]/(.3*h)))
        skinned(p,'MeseDough',G,s/.4,a,(.3+.2*i,.4),np.stack([v,v*.985,v*.955],-1));p.mesh.save(False)
def lying(f,x0,x1,y0,y1,z0,z1):
    """The raw rounds already placed inside this box of the frame, as a height
    field for cover(): how far their skin stands above z0 at points X, Y (0
    beside them). It reads the placements themselves, so a cloth laid over
    them fits whatever turn and size bread_rack gave them."""
    import stonework
    from scipy.interpolate import LinearNDInterpolator
    parts=[]
    for key,wx,wy,wz,yaw,kx,ky,kz,*_ in stonework.chunks:
        if not key.startswith('MeseDough'):continue
        dx,dy=wx-f.x,wy-f.y;x,y,z=dx*f.c+dy*f.s,dy*f.c-dx*f.s,wz-f.z
        if not(x0<x<x1 and y0<y<y1 and z0-.02<z<z1):continue
        G=dough_body(int(key[-1]))[0]*[kx,ky,kz];t=radians(yaw-f.a)
        top=G[:int(np.argmax(np.hypot(G[...,0],G[...,1]).mean(1)))+1].reshape(-1,3)       # out to where it is widest
        P=np.column_stack([x+top[:,0]*cos(t)-top[:,1]*sin(t),y+top[:,0]*sin(t)+top[:,1]*cos(t)])
        P,first=np.unique(P.round(6),axis=0,return_index=True)
        parts.append(LinearNDInterpolator(P,z-z0+top[first,2],fill_value=0.))
    assert parts,'no rounds under the linen'
    return lambda X,Y:np.max([q(X,Y) for q in parts],0)
def cover(f,under,x0,x1,y0,y1,z,seed,mat='MeseLinenPlain',step=.016,ease=.005,slack=46.):
    """Linen laid over proving rounds. under(X, Y) is the height above z of
    what lies there (lying()). The sheet clears it everywhere by `ease` or
    more: each of its corners is held above the highest spot of the cells
    that meet there. Between the rounds it hangs (`slack`, 1/m, is how fast it
    falls away), and it lies flat towards its rim, a rolled hem."""
    rng=random.Random(seedfor('MeseCover'+str(seed)));ph=[rng.uniform(0,tau) for _ in range(6)]
    nx,ny=max(6,int((x1-x0)/step)),max(6,int((y1-y0)/step));dx,dy=(x1-x0)/nx,(y1-y0)/ny
    X,Y=np.meshgrid(np.linspace(x0,x1,nx+1),np.linspace(y0,y1,ny+1))
    rim=np.minimum(np.minimum(X-x0,x1-X),np.minimum(Y-y0,y1-Y))
    X,Y=X+.0045*np.sin(19.*Y+ph[2])+.0015*np.sin(53.*Y+ph[5]),Y+.0045*np.sin(21.*X+ph[3])
    lie,hem=.0060,.0050
    held=np.full(X.shape,-1.)
    for a in np.linspace(-1.15,1.15,11):
        for b in np.linspace(-1.15,1.15,11):held=np.maximum(held,under(X+a*dx,Y+b*dy))
    held=np.where(held>0.,held+ease,0.)
    low=np.maximum(held,lie);edge=rim<1e-6;low[edge]=hem
    H=low.copy()
    for _ in range(500):
        p=np.pad(H,1,'edge')
        H=np.where(edge,hem,np.maximum(low,.25*(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2])-slack*dx*dy/4.))
    # Creases stand up from the sheet, most where it hangs free, never down.
    free=.35+.65*_sm((H-held)/.012)
    wr=.0016*(1.+np.sin(23.*X+7.*Y+ph[0])*np.sin(9.*Y-5.*X+ph[1]))+.0009*(1.+np.sin(41.*Y+ph[4]+3.*np.sin(6.*X)))
    H=H+wr*free*_sm(rim/.05)
    G=np.stack([X,Y,z+H],-1)
    # The weave follows the sheet, measured along it from the middle and from
    # the end y1, where the woven bands lie.
    U=np.concatenate([0*X[:,:1],np.cumsum(np.hypot(np.diff(X,axis=1),np.diff(H,axis=1)),1)],1);U=U-U[:,[nx//2]]+(x1-x0)/2
    V=np.concatenate([0*X[:1],np.cumsum(np.hypot(np.diff(Y,axis=0),np.diff(H,axis=0))[::-1],0)],0)[::-1]
    deep=1.-.12*np.exp(-((H-lie)/.02)**2)
    lay(f,mat,G,np.stack([U/.8,V],-1),dye(np.stack([.95*deep,.935*deep,.90*deep],-1)))
    # The hem is rolled under. The roll lies sunk to its middle in the cloth
    # below: a gap or an undercut there breaks into dark dashes at a distance.
    for row in (G[0],G[-1],G[:,0],G[:,-1]):
        for p,q in zip(row-[0.,0.,.0036],row[1:]-[0.,0.,.0036]):f.rod('MeseLinenPlain',tuple(p),tuple(q),.0036,c=.88,n=6)
def drape(f,mat,spots,x0,x1,y0,y1,end,side,z,seed,step=.022):
    """A linen laid over a trough or table: its flat part runs from x0 to x1 and
    y0 to y1 at height z, lifted by the spots (x, y, radius, height); it hangs
    `end` down over x0 and `side` over y1 (the woven bands lie along that hem),
    with a loose fold at the corner, and sags where it ends at x1."""
    rng=random.Random(seedfor('MeseCover'+str(seed)));ph=[rng.uniform(0,tau) for _ in range(6)]
    U,V=np.meshgrid(np.linspace(x0-end,x1,int((x1-x0+end)/step)+1),np.linspace(y0,y1+side,int((y1-y0+side)/step)+1))
    a=np.maximum(0.,x0-U);b=np.maximum(0.,V-y1)
    X=np.maximum(U,x0);Y=np.minimum(V,y1)
    h=0.*U
    for x,y,r,k in spots:
        d=np.hypot(X-x,Y-y)/r
        h=np.maximum(h,np.where(d<1.,k*(1.-np.minimum(1.,d)**2.6),0.))
        h=np.maximum(h,k*.55*np.exp(-((np.maximum(d,.86)-.86)/.34)**2))
    for _ in range(2):
        p=np.pad(h,1,'edge');h=np.maximum(h,.25*(p[2:,1:-1]+p[:-2,1:-1]+p[1:-1,2:]+p[1:-1,:-2]))
    inner=np.minimum(np.minimum(X-x0,(y1-Y)),Y-y0)
    h=h*_sm((inner+.012)/.07)
    sag=-.026*_sm((X-x1+.10)/.10)*_sm(inner/.06)             # the free edge between the rims
    wr=.0030*np.sin(23.*U+7.*V+ph[0])*np.sin(9.*V-5.*U+ph[1])+.0016*np.sin(41.*V+ph[4]+3.*np.sin(6.*U))
    # Beyond an edge the cloth hangs: out over the rim in a small curve, then
    # down in folds that open. At the corner the two hanging parts pass into
    # each other round the corner of the rim, flaring as cloth does there.
    down=np.hypot(a,b);turn=np.arctan2(b,a+1e-12)*(down>0)
    g=.006+.055*down
    wx=np.sin(31.*V+ph[2]+3.*a)*.6+.35*np.sin(17.*V+ph[3]);wy=np.sin(29.*U+ph[4]+3.*b)*.6+.35*np.sin(15.*U+ph[5])
    wx=np.where(b>0,np.sin(31.*y1+ph[2]+3.*a)*.6+.35*np.sin(17.*y1+ph[3]),wx);wy=np.where(a>0,np.sin(29.*x0+ph[4]+3.*b)*.6+.35*np.sin(15.*x0+ph[5]),wy)
    k=turn/(pi/2);lean=.40*np.sin(2.*turn)
    out=.014*np.sin(np.minimum(down/.022,1.)*pi/2)+g*((1.-k)*(wx+.55)+k*(wy+.55))*np.minimum(1.,down/.02)+lean*down
    X=X-out*np.cos(turn)*(down>0);Y=Y+out*np.sin(turn)
    fall=np.maximum(0.,down-.008)*np.sqrt(1.-lean**2)
    Z=z+.004+h+sag+wr*_sm(inner/.03)-fall
    G=np.stack([X,Y,Z],-1)
    soil=np.array([[cloud(q[0]+2.*ph[0],q[1],.12,1) for q in row] for row in np.stack([U,V],-1)])
    v=.95-.35*down-.06*soil
    T=np.stack([(U-x0)/.8,(y1+side-V)/1.],-1)
    toward=np.stack([-1.*(a>0),1.*(b>0),1.*(down<=0)],-1)
    lay(f,mat,G,T,dye(np.stack([v,v*(.988-.012*soil),v*(.965-.03*soil)],-1)),toward=toward)
    for k,row in enumerate((G[0],G[-1],G[:,0],G[:,-1])):
        for p,q in zip(row,row[1:]):f.rod('MeseLinenPlain',tuple(p),tuple(q),.0019 if k==1 else .0014,c=.8,n=4)
def proving(a):
    """Row 3.3: a linen over the three rounds at the street end of the proving
    rack's top shelf (instances placed by bread_rack, z 1.388)."""
    f=own(a,'MeseProving');box=(4.345,4.850,-6.12,-5.125)
    cover(f,lying(f,*box,1.386,1.40),*box,1.386,'Proving','MeseLinenBlue')
def leaven(t):
    """The piece of old dough the kneader speaks of ("that little piece there
    starts tomorrow's bread"), at the far edge of his board."""
    t.instance('MeseDough1',.335,.262,.0005,40.,(.36,.35,.50),24.)


# ------------------------------------------------------------- 3.4 trough
def trough(a,b):
    """Kneading trough hollowed from one log, on two trestles behind the
    kneader: risen dough under linen at the far end, a sieve on two laths and
    the sifted meal at the street end. One collision box."""
    f=own(a,'MeseTrough');rng=f.rng;cx,cy,hl,hw,top=TROUGH
    g=f.sub(cx,cy,0.,90.)              # local x = shop +y, local y = shop -x (the room)
    depth,wall=.30,.034;nx,ns=26,14
    def sec(u,inner):
        """Half width and depth along the length: blunt, boat-shaped ends."""
        e=_s((hl-abs(u))/.16);return (hw-(wall if inner else 0.))*(.80+.20*e),(depth-(wall if inner else 0.))*(.72+.28*e)
    def shell(inner):
        L=hl-(.055 if inner else 0.);rows=[]
        for i in range(nx+1):
            u=-L+2*L*i/nx;w,d=sec(u,inner);row=[]
            for k in range(ns+1):
                t=pi*k/ns;row.append((u,-w*copysign(abs(cos(t))**.72,cos(t)),top-d*abs(sin(t))**.72))
            rows.append(row)
        return rows
    # Facets of the adze: one tone each, cut across the grain in short rows.
    for inner in (False,True):
        R=shell(inner)
        for i in range(nx):
            for k in range(ns):
                pts=[R[i][k],R[i+1][k],R[i+1][k+1],R[i][k+1]];mid=[sum(p[q] for p in pts)/4 for q in range(3)]
                want=(0.,mid[1],mid[2]-top);want=tuple(-v for v in want) if inner else want
                c=rng.uniform(.66,.84) if not inner else .60+.22*max(0.,(mid[2]-top+depth)/depth)
                quad(g,'MeseTroughWood',pts,shade(c),want,[((k_*.045)+.1,p[0]/1.81) for p,k_ in zip(pts,(k,k,k+1,k+1))])
        for i,s in ((0,-1),(nx,1)):
            row=R[i];quad_poly(g,'MeseTroughWood',row,[(p[1]/.48,p[2]/1.81) for p in row],(s if not inner else -s,0,0),shade(.74))
    O,I=shell(False),shell(True)
    for i in range(nx):
        for k in (0,ns):quad(g,'MeseTroughWood',[O[i][k],O[i+1][k],I[i+1][k],I[i][k]],shade(.88),(0,0,1))
    for s,i in ((-1,0),(1,nx)):
        quad(g,'MeseTroughWood',[O[i][0],O[i][ns],I[i][ns],I[i][0]],shade(.88),(0,0,1))
        g.box('MeseTroughWood',s*(hl+.03),0,top-.075,.10,.16,.055,.014,c=.74,grain=1)          # lugs to carry it by
    for s in (-1,1):                       # two trestles
        u=s*.46;g.box('Wood',u,0,.43,.07,.40,.06,.008,c=.6,grain=2)
        for t in (-1,1):g.beam('Wood',(u+s*.07,t*.21,0.),(u,t*.13,.45),.05,.055,c=.58)
        # A cross rail let into the legs, and the stretcher's tenon through it.
        g.beam('Wood',(u+s*.044,-.18,.18),(u+s*.044,.18,.18),.045,.060,c=.55)
        g.rod('Wood',(u+s*.050,0.,.18),(u+s*.078,0.,.18),.0125,c=.62,n=8)
    g.beam('Wood',(-.512,0,.18),(.512,0,.18),.040,.046,c=.56)
    # Risen dough fills the far part and shows beyond the edge of the linen
    # laid over it; sifted meal at the street end.
    spots=[(-.42,.01,.27,.085),(-.04,-.01,.28,.105)]
    U,V=np.meshgrid(np.linspace(-.67,.27,30),np.linspace(-.212,.212,16))
    edge=np.minimum(np.minimum(.27-U,U+.67)/.10,(.212-np.abs(V))/.05).clip(0.,1.)
    lump=sum(k*np.exp(-(((U-x)/(.8*r))**2+((V-y)/(.8*r))**2)) for x,y,r,k in spots)
    Z=top-.105+.085*np.sqrt(1.-(1.-edge)**2)+lump*edge**.5*.92+.004*np.sin(31.*U+9.*V)*np.sin(23.*V-7.*U)
    G=np.stack([U,V,Z],-1);v=.72+.24*edge
    lay(g,'MeseDough',G,G[...,:2]/.4,dye(np.stack([v,v*.985,v*.955],-1)))
    # (over the far end only by a hem's width: the lug sticks out below it)
    drape(g,'MeseLinenBlue',spots,-.735,.165,-.245,.258,.022,.185,top+.003,'Trough')
    heap(g,.47,0.,top-.20,.172,.15,'Trough',flat=.25)
    for t in (-.14,.14):g.box('Wood',.47+t,.012,top+.002,.035,.54,.022,.004,c=.66,grain=2)     # laths under the sieve
    sieve(g.sub(.47,.02,top+.026,20.),.165,.085,'hair',flat=True)
    x,y,w,d,h=TROUGH_BOX;b.box('Collision',x,y,0.,w,d,h)


# ------------------------------------------------------------- 3.6 sieves
def sieve(f,r,depth,kind,flat=False):
    """Bent-wood sieve with a clamping hoop round its bottom. The axis is the
    frame's z when flat, else its y (open side towards +y). kind: 'withy'
    (split withies, coarse), 'hair', 'hide' (pierced), 'bolt' (cloth)."""
    t=.005;n=48
    P=lambda a,rr,z:(rr*cos(a),rr*sin(a),z) if flat else (rr*cos(a),z,rr*sin(a))
    ax=P(0,0,1.)
    def hoop_(z0,z1,ro,tone):
        for i in range(n):
            a0,a1=tau*i/n,tau*(i+1)/n;mid=P((a0+a1)/2,1.,0.);inw=tuple(-v for v in mid)
            n0,n1=P(a0,1.,0.),P(a1,1.,0.);nn=[n0,n1,n1,n0];ni=[tuple(-v for v in q) for q in nn]
            uv=[(z0/.48,a0*ro/1.81),(z0/.48,a1*ro/1.81),(z1/.48,a1*ro/1.81),(z1/.48,a0*ro/1.81)]
            quad(f,'MeseSieveRim',[P(a0,ro,z0),P(a1,ro,z0),P(a1,ro,z1),P(a0,ro,z1)],shade(tone),mid,uv,nn)
            quad(f,'MeseSieveRim',[P(a0,ro-t,z0),P(a1,ro-t,z0),P(a1,ro-t,z1),P(a0,ro-t,z1)],shade(tone*.86),inw,uv,ni)
            for z,s in ((z0,-1),(z1,1)):quad(f,'MeseSieveRim',[P(a0,ro,z),P(a1,ro,z),P(a1,ro-t,z),P(a0,ro-t,z)],shade(tone*.95),tuple(s*v for v in ax))
    hoop_(0.,depth,r,.72);hoop_(0.,.028,r+.0055,.64)
    # The lap of the hoop, sewn with bast.
    for z in (.4,.62,.84):f.rod('Rope',P(1.05,r+.0012,depth*z),P(1.22,r+.0012,depth*(z+.05)),.0016,c=.62,n=4)
    zm,k=.012,r-t
    if kind=='withy':
        gap=.0135;m=int(k/gap)
        for i in range(-m,m+1):
            u=i*gap;e=sqrt(max(0.,k*k-u*u))
            if e<.01:continue
            for j,(A,B) in enumerate((((u,-e),(u,e)),((-e,u),(e,u)))):
                z=zm+(.0011 if (i+j)%2 else -.0011)
                f.rod('Rope',(*A,z) if flat else (A[0],z,A[1]),(*B,z) if flat else (B[0],z,B[1]),.0017,c=.55+.12*((i*7+j*3)%3),n=4)
        return
    mat={'hair':'MeseSieveHair','hide':'MeseSieveHide','bolt':'MeseSieveBolt'}[kind];tile=surfaces[mat]['metres'][0]
    if kind=='hair':                       # with corners inside the ring, for the baked shading
        a=tau*np.arange(n)/n;R=np.array([0.,.42,.78,1.])[:,None]*k;U,V=R*np.cos(a),R*np.sin(a)
        for s in (1,-1):
            z=0.*U+zm+.0004*s;G=np.stack([U,V,z] if flat else [U,z,V],-1)
            T=np.concatenate([np.stack([U,V],-1),np.stack([U,V],-1)[:,:1]],1)/tile+.5
            lay(f,mat,G,T,dye(.96+0.*U),wrap=True,N=np.broadcast_to(s*np.array(ax,'f8'),G.shape),toward=s*np.array(ax,'f8'))
        return
    ring=[(k*cos(tau*i/n),k*sin(tau*i/n)) for i in range(n)]
    for s in (1,-1):
        z=zm+.0004*s
        quad_poly(f,mat,[(u,v,z) if flat else (u,z,v) for u,v in ring],[(u/tile+.5,v/tile+.5) for u,v in ring],tuple(s*v for v in ax),shade(.92))
def sieves(a):
    """Row 3.6: five sieves of different mesh on the old hooks and rail, each
    by a loop of cord through its rim."""
    f=own(a,'MeseSieves')
    for j,(r,d,kind) in enumerate(((.168,.085,'withy'),(.158,.075,'hair'),(.172,.09,'hide'),(.150,.075,'bolt'),(.165,.085,'hair'))):
        u=2.497+.372*j;sieve(f.sub(u,-5.135,2.655-r-.012),r,d,kind)
        # The hook: radius .012, axis at z 2.661, along y.
        loop=[(-.008,2.632)]+[(-.0152*cos(radians(t)),2.661+.0152*sin(radians(t))) for t in (-35,0,35,70,110,145,180,215)]+[(.008,2.632)]
        for p,q in zip(loop,loop[1:]):f.rod('Rope',(u+p[0],-5.135+.55*d,p[1]),(u+q[0],-5.135+.55*d,q[1]),.0027,c=.6,n=5)


# -------------------------------------------------------------- 3.5 bread
CELL=((.25,.25),(.75,.25),(.25,.75),(.75,.75))      # MeseLoafCrust: fine cut, fine burst, bran crackled, bran rubbed
LOAVES=((0,.150,.146,.104,DOME,1.),(1,.146,.150,.098,DOME,.97),(1,.151,.143,.100,DOME,.80),
        (2,.152,.148,.080,FLAT,.98),(3,.147,.153,.074,FLAT,.95),(2,.149,.152,.077,FLAT,.80))
def loaf_body(i,k=1.):
    kind,rx,ry,h,prof,bake=LOAVES[i]
    G,s,a=rounded(rx*k,ry*k,h*k,prof,'MeseLoaf'+str(i),wave=1.)
    if kind==0:                        # the cut has opened a shallow valley
        X,Y=G[...,0],G[...,1];top=_sm((G[...,2]-.5*h)/(.3*h))
        G[...,2]-=.0045*top*np.exp(-((Y-.006*np.sin(16.*X+.4))/.015)**2)*_sm((.098-np.abs(X))/.03)
    v=bake*(.55+.45*_sm(G[...,2]/(.34*h*k)))
    warm=(1.-bake)*.5
    return G,s,a,CELL[kind],np.stack([v,v*(.985-.35*warm),v*(.96-.9*warm)],-1)
def bread_meshes():
    """Row 3.5: loaves without stamps, nominal radius .15 like BreadBatch0-3,
    so instances swap one for one: 0 to 2 fine white, 3 to 5 bran bread."""
    for i in range(len(LOAVES)):
        p=Frame(Piece('MeseLoaf'+str(i),df=False));G,s,a,c,tone=loaf_body(i)
        # Loaves 1 and 2 share a picture: 2 has it mirrored, its burst seam 100
        # degrees further round, so that neighbours are no twins.
        skinned(p,'MeseLoafCrust',G,s,a,c,tone,clamp=.236,turn=1.4-1.745 if i==2 else None);p.mesh.save(False)
    p=Frame(Piece('MeseRingLoaf',df=False));ring(p,.100,.0475,.92,2,1,seeds=70);p.mesh.save(False)
    broken_mesh();rusk_basket();heap_meshes()          # rolls and small rings lie in the two heaps
def _place(G,T):
    return G if T is None else np.asarray(G)@T[0].T+T[1]
def roll(p,k,T=None,bake=.96):
    """A small white roll, .116 m across, in the picture of the smooth loaf."""
    G,s,a=rounded(.058*k,.056*k,.050*k,DOME,'MeseRoll',n=40,m=18)
    v=bake*(.50+.50*_sm(G[...,2]/(.02*k)))
    b=np.append(a,a[0]+tau);u=np.minimum(s*2.45/k,.236)
    c=CELL[1];UV=np.stack([c[0]+u[:,None]*np.cos(b),c[1]+u[:,None]*np.sin(b)],-1)
    N=smooth(G,True);out=G-[0,0,.017*k]
    if np.sum(N*out)<0:N=-N
    N[0]=(0,0,1);N[-1]=(0,0,-1)
    if T is not None:G,N,out=_place(G,T),N@T[0].T,out@T[0].T
    lay(p,'MeseLoafCrust',G,UV,dye(np.stack([v,v*.985,v*.955],-1)),wrap=True,toward=out,N=N)
def ring(p,R,r,flat,around,across,seeds=0,seed=0,T=None,bake=1.):
    """A ring of dough baked on the hearth: thick, untwisted, browned on top,
    pale at the sides, its foot flat."""
    pick=random.Random(seedfor('MeseRingBody%d%g'%(seed,R)));ph=[pick.uniform(0,tau) for _ in range(4)]
    n,m=(72,20) if R>.08 else (44,14)
    a=tau*np.arange(n)/n;b=tau*np.arange(m+1)/m-pi/2                  # from the foot round and back
    A,B=np.meshgrid(a,b)
    fat=r*(1.+.07*np.sin(2*A+ph[0])+.05*np.sin(5*A+ph[1])+.02*np.sin(9*A+ph[2]))
    rad=R*(1.+.02*np.sin(3*A+ph[3]))+fat*np.cos(B)
    z=fat*flat*(.86+np.sin(B));z=np.where(z<.10*r,.10*r*np.exp((z-.10*r)/(.10*r)),z)*1.
    G=np.stack([rad*np.cos(A),rad*np.sin(A),z],-1)
    mid=np.stack([R*np.cos(A),R*np.sin(A),0*A+.86*r*flat],-1);out=G-mid
    N=smooth(G,True)
    if np.sum(N*out)<0:N=-N
    up=np.clip((np.sin(B)+.35)/1.35,0,1)
    v=bake*(.42+.58*_sm(z/(.75*r)))*(1.-.20*up**2)
    U=np.stack(np.broadcast_arrays(np.append(a,tau)[None,:]/tau*around,(b[:,None]+pi/2)/tau*across+.13*seed),-1)
    if T is not None:G,N,out=_place(G,T),N@T[0].T,out@T[0].T
    lay(p,'MeseRingCrust',G,U,dye(np.stack([v,v*(.985-.06*up),v*(.955-.14*up)],-1)),wrap=True,toward=out,N=N)
    for k in range(seeds):
        i,j=pick.randrange(n),int(round((pick.uniform(.45,2.7)+pi/2)/tau*m))
        o=G[j,i]+N[j,i]*.0006;q=unit(cross(tuple(N[j,i]),(pick.gauss(0,1),pick.gauss(0,1),pick.gauss(0,1))))
        p.rod('Wheaten',tuple(o-np.array(q)*.0021),tuple(o+np.array(q)*.0021),.0011,c=.80,n=5,end=.45)
def _turn(yaw,tilt,toward):
    """Rotation: yaw about z, then a tilt towards the direction `toward`."""
    c,s=cos(yaw),sin(yaw);Z=np.array([[c,-s,0],[s,c,0],[0,0,1.]])
    k=np.array([-sin(toward),cos(toward),0.]);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]])
    return (np.eye(3)+sin(tilt)*K+(1-cos(tilt))*K@K)@Z
def broken_mesh():
    """A fine loaf broken in two, the only place where the crumb shows. Both
    halves lie flat on their foot, the crumb to the street: one at the
    board's front edge, the other behind it, beside the bran loaves (mese_front
    places the mesh by the front half's middle)."""
    p=Frame(Piece('MeseLoafBroken',df=False));pick=random.Random(seedfor('MeseLoafBroken'));np_=np.random.default_rng(seedfor('MeseLoafBroken'))
    G,s,a,c,tone=loaf_body(1);n=len(a);N=smooth(G,True);out=G-[0,0,.035]
    if np.sum(N*out)<0:N=-N
    N[0]=(0,0,1);N[-1]=(0,0,-1);s_=np.minimum(s,.236)
    for half,(yaw,shift) in enumerate(((3.04,(-.007,-.286,0.)),(.31,(0.,0.,0.)))):
        ids=np.arange(half*n//2,half*n//2+n//2+1);b=np.append(a,a+tau)[ids]
        # The tear is uneven: push the two edge columns in and out together.
        g=G[:,ids%n].copy();M=N[:,ids%n]
        side=1. if half==0 else -1.
        Rm=_turn(yaw,0.,0.);tr=lambda q:q@Rm.T+np.array(shift)
        low=tr(g)[...,2].min();sh=np.array([0,0,-low])
        UV=np.stack([c[0]+s_[:,None]*np.cos(b),c[1]+s_[:,None]*np.sin(b)],-1)
        lay(p,'MeseLoafCrust',tr(g)+sh,UV,dye(tone[:,ids%n]),toward=(out[:,ids%n])@Rm.T,N=M@Rm.T)
        # Crumb between the two edge columns.
        w=22;t=np.linspace(0,1,w+1)[None,:,None]
        F=g[:,:1]*(1-t)+g[:,-1:]*t
        edge=np.minimum(np.minimum(np.arange(w+1),w-np.arange(w+1))[None,:]/3.,np.minimum(np.arange(len(g)),len(g)-1-np.arange(len(g)))[:,None]/3.).clip(0,1)
        bump=np_.normal(0,1,F.shape[:2]);q=np.pad(bump,1,'edge');bump=(bump+.5*(q[2:,1:-1]+q[:-2,1:-1]+q[1:-1,2:]+q[1:-1,:-2]))/1.6
        F[...,1]+=.0045*bump*edge*1.+.006*np.sin(F[...,0]*38.)*edge*side
        face=np.array([0.,-side,0.])
        v=.98-.30*(1.-edge)**1.5
        lay(p,'MeseCrumb',tr(F)+sh,np.stack([F[...,0]/.16,-F[...,2]/.16],-1),dye(np.stack([v,v*(.985-.10*(1.-edge)),v*(.95-.22*(1.-edge))],-1)),toward=face@Rm.T)
    for k in range(26):
        # Crumbs before the broken faces.
        u,v=pick.gauss(0.,.075),abs(pick.gauss(0.,.035))+.006;q=pick.uniform(.0012,.0034);y0=0. if k%4 else -.286
        p.round('MeseCrumb' if k%3 else 'Wheaten',u-.33*v,y0+.32*u+v,0.,q,q*1.5,6,c=.80)
    p.mesh.save(False)
class Pile:
    """Drops loaves into a basket one by one: a height map of what lies there,
    several tries for each piece, the lowest that fits is kept."""
    def __init__(self,R,floor_,key,size=.32,n=128):
        self.n=n;self.size=size;x=(np.arange(n)+.5)/n*2*size-size
        self.X,self.Y=np.meshgrid(x,x);self.H=floor_(np.hypot(self.X,self.Y));self.R=R;self.rng=random.Random(seedfor(key))
    def drop(self,body,rad,spread,tries=46,tilt=.45):
        """body: (points of the lower skin, points of the upper skin)."""
        best=None
        for _ in range(tries):
            t=self.rng.uniform(0,tau);q=(self.R-rad)*sqrt(self.rng.random())*spread;x,y=q*cos(t),q*sin(t)
            M=_turn(self.rng.uniform(0,tau),abs(self.rng.gauss(0,tilt)),self.rng.uniform(0,tau))
            lo=body[0]@M.T
            i=np.clip(((lo[:,0]+x+self.size)/(2*self.size)*self.n).astype(int),0,self.n-1);j=np.clip(((lo[:,1]+y+self.size)/(2*self.size)*self.n).astype(int),0,self.n-1)
            lift=np.sort(self.H[j,i]-lo[:,2])[-max(1,len(lo)//30):].mean()            # let it settle a hair
            up=body[1]@M.T;score=lift+up[:,2].max()+.35*(np.ptp(self.H[j,i]))
            if best is None or score<best[0]:best=(score,x,y,lift,M,up)
        _,x,y,z,M,up=best
        i=np.clip(((up[:,0]+x+self.size)/(2*self.size)*self.n).astype(int),0,self.n-1);j=np.clip(((up[:,1]+y+self.size)/(2*self.size)*self.n).astype(int),0,self.n-1)
        np.maximum.at(self.H,(j,i),up[:,2]+z)
        return M,np.array([x,y,z])
def _skin_points(kind):
    t=np.linspace(0,tau,40,endpoint=False)
    if kind=='ring':
        b=np.linspace(0,tau,14,endpoint=False);A,B=np.meshgrid(t,b);r=.0175
        q=np.stack([(.047+r*np.cos(B))*np.cos(A),(.047+r*np.cos(B))*np.sin(A),r*(.86+np.sin(B))],-1).reshape(-1,3)
        return q[q[:,2]<.86*r],q[q[:,2]>.86*r]
    b=np.linspace(0,1,9);A,B=np.meshgrid(t,b)
    top=np.stack([.057*B*np.cos(A),.057*B*np.sin(A),.050*np.sqrt(np.clip(1-.92*B**2.4,0,1))],-1).reshape(-1,3)
    low=np.stack([.050*B*np.cos(A),.050*B*np.sin(A),0*B],-1).reshape(-1,3)
    return low,top
def rusk(pick):
    """One rusk (paximadi) as two rough faces and the crust round them: a thick
    slice, dried in the falling oven, with worn corners and here and there one
    broken short. Returns the two faces, each a grid from its middle outwards
    to the crust, and that middle."""
    L,H=pick.uniform(.082,.104),pick.uniform(.044,.058);n=22;a=tau*np.arange(n)/n
    # A slice's outline: a flat foot, a domed top, corners knocked off.
    u=.5*L*np.sign(np.cos(a))*np.abs(np.cos(a))**.55
    v=np.where(np.sin(a)<0,-.42*H*np.abs(np.sin(a))**.40,.58*H*np.sin(a)**.80)
    if pick.random()<.35:                                           # broken short, unevenly
        cut=pick.uniform(.08,.26)*L;k=pick.uniform(-.35,.35);u=np.minimum(u,cut+k*v+.0016*np.sin(9.*a+pick.uniform(0,tau)))
    ox=pick.uniform(0,9);ragged=1.+.16*(np.array([cloud(ox+.5*L*cos(t),.5*L*sin(t),.014,6) for t in a])-.5)
    u=(u+.0018*np.sin(3*a+pick.uniform(0,tau)))*ragged;v=(v+.0016*np.sin(4*a+pick.uniform(0,tau)))*ragged
    ring_=np.column_stack([u,v]);mid=ring_.mean(0)
    slope=(pick.gauss(0,.05),pick.gauss(0,.08));thick=pick.uniform(.015,.025)
    faces=[]
    for sg in (-1,1):
        rows=[]
        for k in (0.,.25,.47,.67,.84,.95,1.):
            q=mid+(ring_-mid)*k;edge=_s((1.-k)/.12) if k<1. else 0.
            bump=np.array([.6*cloud(ox+x+.2*sg,y+.5,.011,3)+.4*cloud(ox+x+.2*sg,y+.5,.005,4)-.5 for x,y in q])*.0066*(.25+.75*edge)
            rows.append(np.column_stack([q,sg*(.5*thick+(slope[0]*q[:,0]+slope[1]*q[:,1])*(sg>0)-.0030*(1.-edge))+bump]))
        faces.append(np.array(rows))
    return faces,mid
def rusk_basket():
    """Twice-baked bread (paximadi) in a wicker basket. Dalby reports it as the
    keeping bread of soldiers and sailors; a street baker's basket of it is an
    artistic choice (C/D)."""
    p=Frame(Piece('MeseRuskBasket',df=False));R=lambda t:.105+.045*sin(t*pi/2)
    wicker(p,0,0,0,R,.085,8,25,.0042,rng=random.Random(seedfor('MeseRuskWicker')))
    p.drum('Rope',0,0,0.,.106,.006,25,c=.5)
    for k in range(2):p.ring('Rope',0,0,.084+.0045*k,.150+.0015*k,.0062,34,6,c=.62)
    pile=Pile(.142,lambda r:np.where(r<.10,.012,.012+2.1*np.maximum(0.,r-.10)),'MeseRuskBasket',.2,96)
    pick=random.Random(seedfor('MeseRusk'))
    for k in range(19):
        faces,mid=rusk(pick);low,top=(q.reshape(-1,3) for q in faces)
        M,o=pile.drop((low,top),.052,1. if k<11 else .72,tilt=.38);b=pick.uniform(.78,1.08);red=pick.uniform(-.03,.03)
        for G,sg in zip(faces,(-1,1)):
            # Toasted brown, darker towards the crust and in the hollows.
            rim=np.array([0.,0.,.04,.12,.30,.70,1.])[:,None];dip=np.clip(-(G[...,2]*sg-G[...,2].max()*(sg>0)+G[...,2].min()*(sg<0))/.006,0,1)*.18
            tone=b*(1.-.42*rim-dip*(1.-rim))
            C=np.stack([.585*tone*(1.+red),.405*tone,.262*tone*(1.-red)],-1)
            T=np.concatenate([G,G[:,:1]],1)[...,:2]/.12+[.13*k,.31*k+.5*(sg>0)]
            N=smooth(G,True);N[0]=(0,0,1.) if N[1,:,2].mean()>0 else (0,0,-1.)
            lay(p,'MeseCrumb',G@M.T+o,T,dye(np.clip(C,0,1)),wrap=True,toward=M@np.array([0.,0.,float(sg)]),N=N@M.T)
        A,B=faces[0][-1],faces[1][-1];n=len(A);out=A+B;out=out/2-[*mid,0.]
        side=np.stack([A,.5*(A+B)+.0022*out/np.linalg.norm(out,axis=1,keepdims=True),B]);foot=np.clip(-(side[...,1]-mid[1])/.012,0,1)
        c=b*(.44-.10*foot);T=np.stack(np.broadcast_arrays(np.linspace(0.,.8,n+1)[None,:]+.1*k,np.array([0.,.04,.08])[:,None]),-1)
        lay(p,'MeseRingCrust',side@M.T+o,T,dye(np.stack([c,c*.76,c*.56],-1)),wrap=True,toward=np.broadcast_to(out,side.shape)@M.T)
    for k in range(16):
        t=pick.uniform(0,tau);r=.10*sqrt(pick.random());q=pick.uniform(.0012,.003)
        p.round('MeseCrumb',r*cos(t),r*sin(t),.0062,q,q*1.4,6,c=.55)
    p.mesh.save(False)
def heap_meshes():
    """Bread piled as it falls, one mesh each with its basket's bread in it, so
    every piece lies on others, tilted, with its own bake: MeseRingHeap for the
    tall basket on the threshold (foot at the basket's foot), MeseRollHeap for
    the shallow tray on the board."""
    p=Frame(Piece('MeseRingHeap',df=False))
    pile=Pile(.225,lambda r:np.where(r<.215,.150+.25*np.maximum(0,r-.12)**1.2,.262),'MeseRingHeap');pts=_skin_points('ring')
    p.drum('MeseLinenPlain',0,0,.135,.205,.004,26,c=.42)
    for k in range(34):
        T=pile.drop(pts,.066,1. if k<18 else .82 if k<27 else .6)
        ring(p,.047,.0175,1.,1,.4,seeds=20 if k%3==0 else 0,seed=k%7,T=T,bake=pile.rng.uniform(.76,1.))
    p.mesh.save(False)
    p=Frame(Piece('MeseRollHeap',df=False))
    pile=Pile(.215,lambda r:np.where(r<.19,.018,.018+.9*np.maximum(0,r-.19)),'MeseRollHeap');low=_skin_points('roll')
    for k in range(17):
        if k%5==4:ring(p,.047,.0175,1.,1,.4,seeds=20,seed=k,T=pile.drop(pts,.066,.9,tilt=.3),bake=.95)
        else:roll(p,1.,pile.drop(low,.058,1. if k<9 else .7,tilt=.22),pile.rng.uniform(.80,1.))
    p.mesh.save(False)
# Old mesh to new mesh by the old key, so every draw in bread_rack, sell_bread
# and workday stays. BreadBatch1 and part of BreadBatch3 keep their old shape:
# the seller and the oven hand hold loaves of those two kinds.
def stock(key,n=0):
    return {'BreadBatch0':('MeseLoaf0','MeseLoaf1','MeseLoaf2')[n%3],
            'BreadBatch3':('MeseLoaf3','MeseLoaf4','MeseLoaf5','BreadBatch3')[n%4],
            'BreadBatch2':'MeseRingLoaf','Unbaked':'MeseDough'+str(n%3)}.get(key,key)
def rise(key):
    """Height at which a second loaf lies on one of this kind (times its scale)."""
    return {'MeseLoaf0':.093,'MeseLoaf1':.091,'MeseLoaf2':.093,'MeseLoaf3':.073,'MeseLoaf4':.068,'MeseLoaf5':.070,
            'MeseRingLoaf':.076,'BreadBatch2':.083}.get(key,.108)


# --------------------------------------------------------- review views
def views():
    """MeseBread: review stops for this package. Existing routes are not
    edited. Every stop stands on open floor."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        d=hypot(v-y,u-x)
        pitch=degrees(atan2(hgt-1.695-z,d));angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    # The first stop of a route renders before all its textures have come in, so
    # the route opens on the trays (linen) and gives the board more time.
    inspection('MeseBread',[
        gaze('Trays',-2.05,-2.50,-2.70,-3.62,.92,58,wait=4.),
        gaze('Racks',-3.55,-5.00,-4.65,-6.25,1.00,72,wait=3.),
        gaze('Sieves',2.20,-3.90,3.20,-5.14,2.42,64,wait=4.),
        gaze('Proving',2.20,-4.42,4.55,-5.75,1.15,62,wait=3.),
        gaze('Board',2.32,-2.95,3.25,-3.42,.83,62,wait=4.),
        gaze('Trough',3.55,-1.75,4.62,-2.75,.72,62,wait=3.),
        gaze('Meal',1.60,-1.60,3.60,-3.20,0.,78),
        gaze('Front',2.55,1.05,2.95,-.25,.72,62,z=-.059,wait=3.),
        gaze('Bench',-2.90,-1.75,-4.05,-.95,.95,56,wait=3.),
        gaze('Night',2.10,-2.05,4.10,-3.15,1.00,74,True)])
