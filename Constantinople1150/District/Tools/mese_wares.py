"""Weighing, vessels, wall furniture, benches, baskets, sacks and the signs of
milling in the Bakery on the Mese, Constantinople about 1150.

Package 3b: rows 3.7 (weighing), 3.8 (small copper), 3.9 (vessels; the basin is
in mese_bread), 3.10 (upper walls), 3.11 (materials), 3.12 (milling, static) and
3.13 (incised cross). Shop-local metres, +Y towards the Mese, floor top z = 0
(the shop frame of bakehouse.py).

Evidence (the second authenticity audit of 22 December 2026 corrected the plan).
That bakers weighed is law: the first sentence of their chapter orders it (Book
of the Eparch 18.1: A). Weights: nests of bowl-shaped bronze weights with a lid,
and round discs with a raised rim, a boss and four signs (a cross above, the
ounce sign on the left, the number on the right, a star below) are the two
common Byzantine kinds of the ninth to thirteenth centuries (G. R. Davidson,
Corinth XII, 1952, pp. 205-210: B for the forms, C for a shop in the capital);
stone weights with an iron handle served for heavy goods, small balances with a
beam of some 18 cm for coins and light goods (same book). No stand for a balance
is known: it hangs from a hook on a small wooden gallows (D). A steelyard: a
lead ball for a large one lay in the bakery excavated at Kherson (Golofast and
Ryzhov 2003: B), and a merchant ship wrecked about 1025 carried a Byzantine
steelyard, three balances and two sets of balance weights, one Byzantine and
one Fatimid (Serce Limani: B); that scales carried the eparch's lead seal is law for other
trades (A there, C here). Copper: small flat coins of Manuel I with busts, no
cross (DOC IV.1: A/B). Amphorae: the types Guensenin I and III (B), their sizes
from finds; the board they stand in is D, a lidded chest for flour C, a wooden
measure in the open sack C (the Price Edict, 15, lists such measures). Bakers
ground their own grain with animals (Book of the Eparch 18, Pantokrator typikon
of 1136: A), but we found no published form or size of such a mill, so the large
flat stone is D; the two small ones have the size of the nine limestone stones found
in the Kherson bakery (B). Hay fed the mill horses of the Pantokrator (A). A
cross by the door: a slab with one most probably adorned the entrance of the
Kherson bakery, and three with forked ends were cut into the plaster of its
cistern, which most likely held grain (B for a cut cross in a bakery); its
place on the jamb is D. The things on the walls, their arrangement and all wear
are D.

Random numbers. Replaced helpers still run in their place with their art sent to
mese_shell.sink, so every draw is made in the same order; instances only change
their mesh; everything new draws from its own random.Random(seedfor(key)).
Collision: two shapes are added, the open grain sack's drum (GRAIN) and one box
for the leaning stones and the hay (MILL_BOX). Benches keep the shared helper's.

Vertex colour. `dye` takes the factor the shader sees. Meshes placed as
instances get no baked occlusion, so their hollows are darkened here.

Textures are generated when their files are missing: whoever changes a
generator below gives its texture a new name.
"""
from mason import *
from finishes import clone,norm
from bread import LOT,COUNTER
from street import streetFrame
from workshops import stallbench
from scipy.interpolate import PchipInterpolator
import mese_bread as mb
from mese_bread import lay,dye,cloud,smooth,heap,sieve,_sm,_turn
from mese_bakery import _s,quad,quad_poly,rgba,mixc,sheet,hexa
from mese_shell import own,sink,skin,_field
from shapely.geometry import Point,Polygon,box as cell_

WALL=5.009                          # plaster skin of the side walls (+-)
STEELYARD=(-4.957,-3.76,2.14)       # its wall hook, between the left windows
COINS=(-3.535,-3.425)               # small copper on the counter
AMPHORAE=(-3.285,-7.13,3.)          # the jars' stand: x, y, turn
BIN=(4.70,-4.01,.62,.42,.60)        # flour chest: x, y, length along y, depth, height
SHELF=(-2.90,-1.44,2.02,.23)        # right wall: y from, y to, top, depth
SHELF_CUT=.10                       # taken off at its street end (final round)
PEGS=(-4.15,1.86)                   # pegs in the right wall: middle y, height
PEELS=(-4.66,2.27,2.54)             # spare peels over them: middle y, heights of the two
STONE=(-1.715,.385,.125,13.)        # large millstone: y, radius, thickness, lean in degrees
QUERN=(-1.950,.210,.105,22.)        # stone of hand-mill size against it, the same
BEDSTONE=(-4.235,-.985,.213,.110)   # its fellow flat under the window bench: x, y, radius, thickness
HAY=(-4.685,-2.402)                 # hay truss: foot x, y
MILL_BOX=(-4.735,-1.965,.41,1.27,.86)   # collision of stone and hay: x, y, w, d, h
GRAIN=(2.735,-6.70,.95)             # open sack of wheat: x, y, scale
WET=((-.828,-.046,.105),(.633,0.,.262))  # water stand: wet rings of jar and tub (bench frame)


# ---------------------------------------------------------------- finishes
def _put(key,colour,height,strength,ao,rough,metal=None):
    mb._save(mb.TEX/(key+'_C.png'),np.clip(colour,0,255))
    mb._save(mb.TEX/(key+'_N.png'),norm(height,strength))
    mb._save(mb.TEX/(key+'_M.png'),np.dstack([np.clip(ao,0,1),np.clip(rough,0,1),0.*rough if metal is None else np.clip(metal,0,1)])*255.)
def _worn_maps(key):
    """A scrubbed, knife-marked table top from the project's own rough_wood scan
    (CC0): the grey of weathering taken out, the grain worn down, short cuts
    across it, darker where fat and hands have fed the wood. .48 m across the
    grain, 1.81 m along it, as the scan."""
    if mb._have(key):return
    import cv2
    n=2048;rng=np.random.default_rng(seedfor(key))
    c=cv2.cvtColor(cv2.imread(str(TEXTURES/'Wood_C.png')),cv2.COLOR_BGR2RGB).astype('f4')
    c=cv2.resize(c,(n,n),interpolation=cv2.INTER_AREA) if c.shape[0]!=n else c
    lum=c.mean(2);low=cv2.GaussianBlur(lum,(0,0),60.);grain=lum-low
    # Metres per pixel differ along and across the grain: fields in pixels.
    broad=_field(n,rng,200.,60.);mid=_field(n,rng,90.,26.);fat=_sm(.36+.42*broad+.20*mid)
    v=low.mean()+.35*(low-low.mean())+(.62-.16*fat)*grain
    base=np.dstack([v*1.30,v*1.115,v*.865])
    base=base*(1.-.17*fat)[...,None]*np.array([1.,.97,.91])**fat[...,None]
    cuts=np.zeros((n,n),'f4');pick=random.Random(seedfor(key+'cuts'))
    for k in range(210):
        x,y=pick.randrange(n),pick.randrange(n);a=pick.gauss(0.,.42)+(pi/2 if pick.random()<.12 else 0.)
        ln=pick.uniform(45.,250.)                          # pixels across the grain, 4.3 to the mm
        x1,y1=x+ln*cos(a),y+.265*ln*sin(a)
        cv2.line(cuts,(int(x),int(y)),(int(x1),int(y1)),pick.uniform(.15,1.)**1.6,2 if pick.random()<.15 else 1,cv2.LINE_AA)
    base=base*(1.-.21*cuts)[...,None]
    height=(.62-.2*fat)*grain/26.-.8*cuts
    _put(key,base,height,.55,.97-.05*cuts,.80-.20*fat+.08*cuts+.03*mid)
def _sack_maps(key):
    """Coarse undyed hemp sacking: a tabby of 3.7 threads to the centimetre with
    thick and thin yarns, slubs and loose fibres; .256 m tile."""
    if mb._have(key):return
    n=1024;k=96;rng=np.random.default_rng(seedfor(key));y,x=np.mgrid[0:n,0:n].astype('f')
    su=_field(n,rng,2.2,150.);sv=_field(n,rng,150.,2.2)
    u=x*k/n+.16*_field(n,rng,12.,60.);v=y*k/n+.16*_field(n,rng,60.,12.)
    du=np.abs(u-np.floor(u)-.5)*2.;dv=np.abs(v-np.floor(v)-.5)*2.
    over=((np.floor(u)+np.floor(v))%2)>0
    wide_u=.80+.07*su;wide_v=.80+.07*sv
    ru=np.sqrt(np.clip(1.-(du/np.clip(wide_u,.5,1.1))**2,0,1));rv=np.sqrt(np.clip(1.-(dv/np.clip(wide_v,.5,1.1))**2,0,1))
    # A thread rises over its neighbours and dips under them along its length.
    warp=ru*(.62+.38*np.where(over,1,-1)*np.cos(pi*dv/2));weft=rv*(.62-.38*np.where(over,1,-1)*np.cos(pi*du/2))
    h=np.maximum(warp,weft);first=warp>weft
    fibre=np.clip(_field(n,rng,1.,15.,.4)-2.1,0,1)+np.clip(_field(n,rng,1.,15.,-.7)-2.1,0,1)
    broad=_field(n,rng,120.);fine=_field(n,rng,1.)
    tone=(.66+.40*np.clip(h,0,1))*(1.+.030*np.where(first,su,sv)+.03*broad+.03*fine)+.16*fibre
    # Grey-beige, no yellower than the old cloth: the stitched seams of the flour
    # sacks (vertex colour, a clue of the story) keep their blue on it.
    c=np.array([195.,183.,158.])*tone[...,None]
    _put(key,c,2.4*h+.35*fibre,.8,.62+.38*np.clip(h,0,1),.94-.02*h)
def _clay_maps(key):
    """Wheel-thrown earthenware, near neutral so the finish carries the clay:
    fine turning lines along the rows, clouds from the kiln, sand, lime and dark
    grit, a few spalls; .5 m tile."""
    if mb._have(key):return
    n=1024;rng=np.random.default_rng(seedfor(key))
    fire=_field(n,rng,170.,110.);mott=_field(n,rng,34.);grain=_field(n,rng,.8);sand=_field(n,rng,1.7)
    turn=_field(n,rng,260.,1.6)+.7*_field(n,rng,340.,4.5)
    lime=np.clip(_field(n,rng,1.8)-2.65,0,None);dark=np.clip(_field(n,rng,1.5)-2.5,0,None)
    spall=np.clip(_field(n,rng,5.5)-2.75,0,.5)*2.
    v=196.+9.*fire+4.*mott+2.4*turn+3.*grain+30.*lime-44.*dark-24.*spall
    c=np.dstack([v*(1.+.012*fire),v*(1.-.012*fire),v*(.985-.035*fire)])
    _put(key,c,.38*turn+.22*sand+.12*grain-2.4*spall-.5*dark,.55,.98-.25*spall,.86+.03*grain-.02*turn+.05*spall)
def _wheat_maps(key):
    """Wheat lying loose: grains 6 to 7 mm long, each with its crease and its own
    colour, in several layers; .2 m tile."""
    if mb._have(key):return
    n=1024;s=n/200.;rng=random.Random(seedfor(key));C=np.zeros((n,n,3),'f4');H=np.full((n,n),-3.,'f4')
    C[...]=(54.,36.,20.)
    for layer,count in ((-1.6,3000),(-.7,2600),(.2,2100)):
        for _ in range(count):
            cx,cy,t=rng.uniform(0,n),rng.uniform(0,n),rng.uniform(0,pi);a,b=rng.uniform(2.9,3.5)*s,rng.uniform(1.25,1.6)*s
            z=layer+rng.uniform(-.35,.35);m=int(a+2)
            ix=np.arange(int(cx)-m,int(cx)+m+1);iy=np.arange(int(cy)-m,int(cy)+m+1);X,Y=np.meshgrid(ix-cx,iy-cy)
            u=X*cos(t)+Y*sin(t);v=-X*sin(t)+Y*cos(t);q=1.-(u/a)**2-(v/(b*(1.-.18*u/a)))**2
            on=q>0.
            if not on.any():continue
            face=rng.random()<.45                           # crease up
            hh=z+1.35*np.sqrt(np.clip(q,0,1))-(.55*np.exp(-(v/(.16*b))**2) if face else 0.)
            jx,jy=np.meshgrid(ix%n,iy%n);k=on&(hh>H[jy,jx])
            tone=rng.gauss(1.,.09)*(.70+.30*np.clip(q,0,1)**.5)*(1.-(.30*np.exp(-(v/(.15*b))**2) if face else 0.))*(.80+.10*(layer+1.6)/1.8)
            red=rng.gauss(0.,.03);col=np.stack([198.*(1.+red)*tone,152.*tone,90.*(1.-1.6*red)*tone],-1)
            H[jy[k],jx[k]]=hh[k];C[jy[k],jx[k]]=col[k]
    _put(key,C,np.maximum(H,-2.2)*1.5,.62,.62+.13*np.clip(H+2.2,0,3.2),.72+0.*H)
def _hay_maps(key):
    """Meadow hay pressed together: thousands of thin stalks and blades, most of
    them running up the image, bleached green to straw; .4 m tile."""
    if mb._have(key):return
    import cv2
    n=1024;pick=random.Random(seedfor(key));C=np.zeros((n,n,3),'f4');C[...]=(78.,64.,38.);H=np.zeros((n,n),'f4')
    for k in range(5200):
        x,y=pick.uniform(0,n),pick.uniform(0,n);a=pick.gauss(pi/2,.30 if k%5 else .8);bend=pick.gauss(0.,.5);ln=pick.uniform(90,420);w=pick.choice((1,1,2,2,3))
        lift=.35+.65*k/5200.
        green=pick.random()**1.6;tone=pick.uniform(.62,1.05)*(.55+.45*lift)
        col=np.array(mixc((212.,182.,122.),(172.,152.,98.),green))*tone;pts=[]
        for i in range(9):
            t=i/8.;pts.append((x,y));x+=ln/8.*cos(a+bend*(t-.5));y+=ln/8.*sin(a+bend*(t-.5))
        P=np.array(pts)
        for ox in (-n,0,n):
            for oy in (-n,0,n):
                q=(P+[ox,oy]).round().astype('i4')
                if q[:,0].max()<0 or q[:,0].min()>=n or q[:,1].max()<0 or q[:,1].min()>=n:continue
                cv2.polylines(C,[q.reshape(-1,1,2)],False,tuple(float(v) for v in col),w,cv2.LINE_AA);cv2.polylines(H,[q.reshape(-1,1,2)],False,float(lift),w,cv2.LINE_AA)
    _put(key,C,3.*cv2.GaussianBlur(H,(0,0),.7),1.,.60+.40*H,.88+0.*H)
def _mill_maps(key):
    """Cream-grey limestone dressed with the pick: close small dimples, pores, a
    few shells, rubbed smooth here and there; relief rather than colour; .5 m
    tile."""
    if mb._have(key):return
    n=1024;rng=np.random.default_rng(seedfor(key))
    cloud_=_field(n,rng,120.);mott=_field(n,rng,24.);grain=_field(n,rng,.9);peck=_field(n,rng,5.2);peck2=_field(n,rng,8.5)
    dim=np.clip(-peck-.35,0,1.6)+.6*np.clip(-peck2-.6,0,1.4);pore=np.clip(_field(n,rng,2.1)-2.0,0,1.2)
    worn=_sm(.42+.5*_field(n,rng,95.));shell=np.clip(_field(n,rng,3.4,1.3,.8)-2.5,0,1.)
    v=164.+7.*cloud_+4.*mott+3.*grain-4.*dim*(1.-.7*worn)-9.*pore+7.*shell+4.*worn
    _put(key,np.dstack([v,v*.966,v*.892]),-1.9*dim*(1.-.75*worn)-1.8*pore+.15*grain+.2*mott,.62,.98-.14*dim*(1.-worn)-.2*pore,.90+.03*grain-.08*worn)
def _bronze_maps(key):
    """Old cast bronze: a brown, dull skin, rubbed to metal here and there, dark
    and faintly green in the pits; .2 m tile."""
    if mb._have(key):return
    n=512;rng=np.random.default_rng(seedfor(key))
    broad=_field(n,rng,46.);mid=_field(n,rng,14.);fine=_field(n,rng,3.);grain=_field(n,rng,.9)
    rub=_sm(.46+.16*broad+.11*mid+.05*fine);pit=np.clip(_field(n,rng,2.4)-1.7,0,1.2);green=_sm(-.40+.45*_field(n,rng,24.)+.25*mid)*(1.-rub)
    dull=np.array([98.,71.,45.]);bright=np.array([146.,105.,61.]);verd=np.array([74.,90.,70.])
    c=dull*(1.-rub[...,None])+bright*rub[...,None];c=c*(1.-.40*green[...,None])+verd*.40*green[...,None]
    c=c*(1.+.05*mid+.04*fine+.03*grain-.35*pit)[...,None]
    _put(key,c,.25*mid+.22*fine+.12*grain-.9*pit,.4,.98-.2*pit,.60-.20*rub+.05*fine+.12*pit,.55+.37*rub-.3*pit)
def _block_maps(key):
    """Top of the chopping block: close growth rings, checks from the heart, a
    grey working surface scored by the axe, darker towards the bark. The image
    is .64 m square."""
    if mb._have(key):return
    import cv2
    n=1024;rng=np.random.default_rng(seedfor(key));pick=random.Random(seedfor(key));m=.64/n
    X,Y=np.meshgrid((np.arange(n)+.5)*m-.32,(np.arange(n)+.5)*m-.32);x,y=X+.021,Y-.013
    r=np.hypot(x,y);a=np.arctan2(y,x)
    wob=.010*np.sin(2*a+.6)*r/.29+.006*np.sin(3*a+2.)*r/.29+.0035*_field(n,rng,60.)
    q=(r+wob)/.0062;ring=.5+.5*np.cos(tau*(q+.18*_field(n,rng,30.)));late=ring**5;band=.5+.5*np.sin(tau*(r+wob)/.047+1.)
    faint=.55+.45*np.clip(.5+.5*_field(n,rng,50.),0,1)
    c=np.dstack([170.-23.*late*faint-14.*band,144.-22.*late*faint-12.*band,113.-18.*late*faint-9.*band])
    lum=c.mean(2,keepdims=True);grey=np.clip(.40+.20*_field(n,rng,80.)+.6*np.clip(r-.12,0,1),0,.85)[...,None]
    c=c*(1.-grey)+lum*np.array([.97,.95,.92])*grey
    check=np.zeros((n,n),'f4')
    for k in range(9):
        t=k*tau/9+pick.uniform(-.3,.3);r0,r1=pick.uniform(0.,.09),pick.uniform(.16,.285);p=[]
        for i in range(14):
            q_=r0+(r1-r0)*i/13;t+=pick.gauss(0,.022);p.append(((q_*cos(t)-.021+.32)/m,(q_*sin(t)+.013+.32)/m))
        cv2.polylines(check,[np.array(p).round().astype('i4').reshape(-1,1,2)],False,1.,2 if k%3 else 4,cv2.LINE_AA)
    scar=np.zeros((n,n),'f4')
    for k in range(120):
        u,v=pick.gauss(0.,.085),pick.gauss(0.,.085);t=pick.gauss(.4,.35) if k%4 else pick.uniform(0,pi);ln=pick.uniform(.02,.085)
        cv2.line(scar,(int((u+.32)/m),int((v+.32)/m)),(int((u+ln*cos(t)+.32)/m),int((v+ln*sin(t)+.32)/m)),pick.uniform(.35,1.),pick.choice((1,1,2)),cv2.LINE_AA)
    dirt=_sm((r-.20)/.10);fresh=np.exp(-(r/.12)**2)*np.clip(.5+.5*_field(n,rng,26.),0,1)
    c=c*(1.-.42*dirt-.10*np.clip(_field(n,rng,18.),0,2))[...,None]*(1.+.10*fresh[...,None])
    c=c*(1.-.62*np.clip(check,0,1))[...,None]*(1.-.34*scar)[...,None]+rng.standard_normal((n,n,1))*3.
    _put(key,c,.5*late-2.6*np.clip(check,0,1)-1.7*scar+.25*_field(n,rng,14.),.6,.97-.3*np.clip(check,0,1),.90-.05*fresh)
def _band_map(key):
    """Plain linen of package 3a with one band of madder, woven by hand: uneven in
    width and depth of colour."""
    if mb._have(key,'C'):return
    import cv2
    c=cv2.cvtColor(cv2.imread(str(mb.TEX/'MeseLinenPlainA_C.png')),cv2.COLOR_BGR2RGB).astype('f4');n=c.shape[0];rng=np.random.default_rng(seedfor(key))
    v=(np.arange(n)[:,None]+.5)/n;wob=_field(n,rng,240.,3.);fade=_field(n,rng,3.,70.)
    edge=.5*(1.+np.tanh((.0125+.0012*wob-np.abs(v-.082-.0010*_field(n,rng,300.,9.)))/.0009));lum=c.mean(2)/c.mean()
    red=np.array([141.,62.,46.])*(lum*(1.+.07*fade+.05*wob))[...,None]
    mb._save(mb.TEX/(key+'_C.png'),c*(1.-.92*edge[...,None])+red*.92*edge[...,None])
def materials():
    """Register the package's finishes before any geometry uses them. The names
    are new; no existing recipe or texture is redefined."""
    if 'MeseOak' in surfaces:return
    def mapped(name,key,metres,tint=(1.,1.,1.),rough=1.,metal=0.,**kw):
        finish(name,list(tint),rough,metal,metres,colorMap=key+'_C',normalMap=key+'_N',armMap=key+'_M',**kw)
    # Frames and small woodwork: the shop's timber, browner and less grey.
    clone('MeseOak','Wood',[1.30,1.0,.74],rough=1.05)
    _worn_maps('MeseWornTopD');mapped('MeseWornTop','MeseWornTopD',(.48,1.81))
    _sack_maps('MeseSackC');mapped('MeseSackcloth','MeseSackC',(.256,.256),both=True)
    mapped('MeseGrainSack','MeseSackC',(.256,.256),(.82,.74,.64),both=True)         # darker hemp, no stitching
    _clay_maps('MeseClayB')
    for name,tint in (('MeseClayRed',(.80,.33,.18)),('MeseClayBuff',(1.0,.62,.38)),('MeseClayPale',(1.0,.50,.29)),('MeseClayBrown',(.52,.24,.15))):
        mapped(name,'MeseClayB',(.5,.5),tint)
    _wheat_maps('MeseWheatA');mapped('MeseWheat','MeseWheatA',(.2,.2))
    _hay_maps('MeseHayB');mapped('MeseHay','MeseHayB',(.4,.4))
    _mill_maps('MeseMillC');mapped('MeseMillStone','MeseMillC',(.5,.5));mapped('MeseMillWorn','MeseMillC',(.5,.5),rough=.76)
    _bronze_maps('MeseBronzeA');mapped('MeseBronze','MeseBronzeA',(.2,.2),metal=1.)
    finish('MeseLead',0x75726c,.78,.12)
    finish('MeseBillon',0x6a5d4d,.52,.28)                                  # copper with a little silver, worn
    _band_map('MeseLinenBandA');finish('MeseLinenBand',0xffffff,1.,0.,(.8,1.),colorMap='MeseLinenBandA_C',normalMap='MeseLinenA_N',armMap='MeseLinenA_M',both=True)
    finish('MeseCopper',0x6d5847,.54,.25)                                  # a brown skin: only what is rubbed shows copper
    _block_maps('MeseBlockTopB');mapped('MeseBlockTop','MeseBlockTopB',(1.,1.))
    # Peeled willow, grown brown with use.
    clone('MeseReed','Rope',[.50,.34,.165])


# ------------------------------------------------------------------ helpers
class _Turned:
    """A mesh whose geometry is turned about the point o before it is kept, for
    what hangs or lies askew (a Frame turns about the vertical only)."""
    def __init__(self,mesh,R,o):self._mesh=mesh;self.rng=mesh.rng;self._R=np.asarray(R,'f8').T;self._o=np.asarray(o,'f8')
    def __getattr__(self,k):return getattr(self._mesh,k)
    def raw(self,mat,P,N,*a,**k):self._mesh.raw(mat,(P-self._o)@self._R+self._o,N@self._R,*a,**k)
    def face(self,mat,pts,uv=None,n=None,*a,**k):
        self._mesh.face(mat,[tuple(q) for q in (np.asarray(pts,'f8')-self._o)@self._R+self._o],uv,None if n is None else np.asarray(n,'f8')@self._R,*a,**k)
def panel(f,mat,poly,colour,step,place_,want,uv=None):
    """mese_shell.skin for a polygon with holes: it is cut open through the
    middle of every hole first, for the triangulation knows no inner rings."""
    parts=[poly]
    for h in poly.interiors:
        x=Polygon(h).centroid.x;parts=[q.intersection(b) for q in parts for b in (cell_(-99,-99,x,99),cell_(x,-99,99,99))]
    for q in parts:
        for g in getattr(q,'geoms',[q]):
            if g.geom_type=='Polygon' and g.area>1e-9:skin(f,mat,g,colour,step,place_,want,uv)
def along(pts,k=6,closed=False):
    """A smooth curve through the points, k steps between two of them."""
    P=np.asarray(pts,'f8')
    if closed:P=np.vstack([P[-2:],P,P[:3]])
    q=PchipInterpolator(np.arange(len(P)),P,axis=0)(np.linspace(0,len(P)-1,(len(P)-1)*k+1))
    return q[2*k:-3*k] if closed else q
def tube(f,mat,pts,r,c=.85,n=6,closed=False,squash=1.,caps=True):
    """A round strand along a path, one skin with smooth normals. r and c may
    change along it; squash flattens the section along its second axis."""
    P=np.asarray(pts,'f8')
    if closed:P=np.vstack([P,P[:1]])
    m=len(P);T=np.empty_like(P);T[1:-1]=P[2:]-P[:-2];T[0]=P[1]-P[0];T[-1]=P[-1]-P[-2]
    if closed:T[0]=T[-1]=P[1]-P[-2]
    T/=np.maximum(1e-12,np.linalg.norm(T,axis=1,keepdims=True))
    ref=np.array([0.,0.,1.]) if abs(T[0][2])<.9 else np.array([1.,0.,0.])
    u=np.cross(T[0],ref);u/=np.linalg.norm(u);U=[u]
    for i in range(1,m):
        u=U[-1]-T[i]*(U[-1]@T[i]);U.append(u/np.linalg.norm(u))
    U=np.array(U);V=np.cross(T,U)
    if closed:                                     # spread the closing twist
        w=atan2(U[-1]@V[0],U[-1]@U[0])*np.linspace(0,1,m)[:,None]
        U,V=U*np.cos(w)-V*np.sin(w),U*np.sin(w)+V*np.cos(w)
    a=tau*np.arange(n)/n;R=np.broadcast_to(np.asarray(r,'f8'),(m,))[:,None,None]
    X=U[:,None]*np.cos(a)[None,:,None];Y=V[:,None]*np.sin(a)[None,:,None]
    G=P[:,None]+R*(X+squash*Y);N=X*squash+Y;N/=np.linalg.norm(N,axis=2,keepdims=True)
    L=np.concatenate([[0.],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]);mu,mv=matfactors(mat)
    W=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*tau*float(R.max())/mu,L[:,None]/mv),-1)
    # c: one factor, a colour (tuple), or one of either per point (array).
    q=np.asarray(c,'f8')
    if isinstance(c,tuple):q=np.broadcast_to(q,(m,3))
    elif q.ndim==0:q=np.full(m,float(q))
    elif closed and len(q)==m-1:q=np.concatenate([q,q[:1]])
    if q.ndim==1:q=np.stack([q]*3,-1)
    C=dye(np.broadcast_to(q[:,None,:],(m,n,3)))
    lay(f,mat,G,W,C,wrap=True,toward=N,N=N)
    if caps and not closed:
        for i,s in ((0,-1.),(-1,1.)):
            quad_poly(f,mat,[tuple(p) for p in G[i]],[(.5*cos(t)*float(R[i,0,0])/mu,.5*sin(t)*float(R[i,0,0])/mv) for t in a],tuple(s*T[i]),tuple(int(v) for v in C[i,0]))
def pot(p,mat,prof,seed,n=56,ribs=(),c=(.95,.95,.95),foot=.30,wet=0.,chips=0,fine=4,deep=.06,oval=.006,turned=False):
    """A wheel-made vessel. prof: (height, radius) from the middle of the foot up
    the outside, over the rim and down inside. ribs: (z from, z to, step, height)
    of the turning ridges. The foot is soiled, the inside dark with depth, the
    rim a little chipped; wet: height to which water has soaked the foot;
    turned: of wood, its grain running level across the vessel. Returns how far
    the vessel leans, along x and y for a metre of height."""
    q=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,(len(prof)-1)*fine+1))
    z,r=q[:,0].copy(),np.maximum(0.,q[:,1]);k=int(np.argmax(z));top=z[k];pick=random.Random(seedfor('MesePot'+seed));ph=[pick.uniform(0,tau) for _ in range(6)]
    for z0,z1,step,h in ribs:
        s=np.clip(np.minimum(z-z0,z1-z)/.02,0.,1.)*(np.arange(len(z))<k);r=r+h*np.sin(tau*z/step)*s
    a=tau*np.arange(n)/n;out=np.arange(len(z))<=k
    R=r[:,None]*(1.+oval*(np.sin(2*a+ph[0])+.6*np.sin(3*a+ph[1])))
    X,Y=R*np.cos(a),R*np.sin(a);Z=np.repeat(z[:,None],n,1)
    X=X+.012*oval/.006*z[:,None]*cos(ph[2]);Y=Y+.012*oval/.006*z[:,None]*sin(ph[2])
    for _ in range(chips):
        w=np.angle(np.exp(1j*(a-pick.uniform(0,tau))))/pick.uniform(.05,.12);Z=Z-pick.uniform(.002,.005)*np.exp(-w**2)[None,:]*np.exp(-((np.arange(len(z))-k)/2.2)**2)[:,None]
    G=np.stack([X,Y,Z],-1);N=smooth(G,True);rad=np.stack([np.cos(a),np.sin(a),0*a],-1)[None]*np.where(out,1.,-1.)[:,None,None]
    want=rad+np.array([0,0,1.])*np.where(out,-.2*(z<.02)+0.,1.)[:,None,None]
    if np.sum(N[2:-2]*want[2:-2])<0:N=-N
    for i in (0,len(z)-1):
        if r[i]<1e-5:N[i]=(0.,0.,-1. if i==0 else 1.)
    L=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(z),np.diff(q[:,1])))]);mu,mv=matfactors(mat);rep=max(1,round(tau*r.max()/mu))
    W=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*rep+ph[3],-L[:,None]/mv),-1)
    if turned:W=np.stack([(1.9*Z+.35*X)/mu+ph[3],Y/mv],-1);W=np.concatenate([W,W[:,:1]],1)
    spots=np.array([[cloud(.13*cos(t)+ph[4],zz+.13*sin(t)+ph[5],.09,3) for t in a] for zz in z])
    v=(.90+.14*(spots-.5))*np.where(out,1.-foot*np.exp(-z/.035),.86*(.20+.80*np.exp(-np.maximum(0.,top-z)/deep)))[:,None]
    C=v[...,None]*np.array(c)
    if wet:
        s=_sm((wet*(.75+.5*spots)-z[:,None])/.03)*out[:,None];C=C*(1.-s[...,None]*np.array([.42,.46,.50]))
    lay(p,mat,G,W,dye(np.clip(C,0,1)),wrap=True,toward=want,N=N)
    return .012*oval/.006*cos(ph[2]),.012*oval/.006*sin(ph[2])
def lead_ball(f,x,y,z,r,seed):
    """A ball of lead cast in two halves: a seam round it, a neck where the loop
    was set, dents from years of use. z is its middle."""
    pick=random.Random(seedfor(seed));n,m=72,36;a=tau*np.arange(n)/n;b=np.linspace(-pi/2,pi/2,m+1)[:,None];D=np.stack(np.broadcast_arrays(np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)),-1)
    H=np.zeros(D.shape[:2])
    for _ in range(26):
        v=np.array([pick.gauss(0,1) for _ in range(3)]);v/=np.linalg.norm(v);w=pick.uniform(.05,1.)**2;H-=pick.uniform(.5,1.)*(.35+w)*np.exp(-((1.-D@v)/(.004+.040*w))**1.5)
    seam=np.exp(-((D@np.array([.42,.905,.06]))/.030)**2);neck=np.exp(-((1.-D[...,2])/.022)**2)
    mott=np.array([[cloud(1.9*q[0]+4.,1.9*q[1]+1.3*q[2],.55,6)-.5 for q in row] for row in D])
    G=(r*(1.+.028*mott-.03*_sm((-D[...,2]-.80)/.2))+.0011*H+.0009*seam+.0010*neck)[...,None]*D+[x,y,z];N=smooth(G,True)
    if np.sum(N*D)<0:N=-N
    N[0]=(0,0,-1.);N[-1]=(0,0,1.);v=.47+.16*mott+.13*np.clip(H,-1.4,0)+.12*seam-.12*neck
    lay(f,'MeseLead',G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n,b/pi),-1),dye(np.stack([v,.99*v,.97*v],-1)),wrap=True,toward=D,N=N)
def strap(p,mat,pts,w,t,c=(.86,.86,.86),seat=None):
    """A handle: a flat strap (half width w across, half thickness t) along a
    smooth curve in the local xz plane. seat (the jar's profile and its lean):
    both ends are cut to the round of the wall and stop in the middle of it, so
    that nothing comes out inside the neck."""
    q=along(pts,5);n=12;m=len(q);d=np.gradient(q,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True);nn=np.stack([-d[:,1],d[:,0]],-1)
    a=tau*np.arange(n)/n;e=np.sign(np.cos(a))*np.abs(np.cos(a))**.8;wide=w*(1.+.35*np.exp(-np.minimum(np.arange(m),m-1-np.arange(m))/2.))
    G=np.stack([q[:,0][:,None]+nn[:,0][:,None]*t*e,wide[:,None]*np.sin(a),q[:,1][:,None]+nn[:,1][:,None]*t*e],-1)
    N=np.stack([nn[:,0][:,None]*np.cos(a)/t,np.sin(a)/w+0*nn[:,:1],nn[:,1][:,None]*np.cos(a)/t],-1);N/=np.linalg.norm(N,axis=2,keepdims=True)
    if seat:
        prof,lx,ly=seat;P=np.array(prof);k=int(np.argmax(P[:,0]));z=G[...,2];ro=np.interp(z,P[1:k+1,0],P[1:k+1,1]);ri=np.interp(z,P[k:,0][::-1],P[k:,1][::-1])
        at=lx*z+np.sqrt(np.maximum(0.,(ro-np.minimum(.5*(ro-ri),.010))**2-(G[...,1]-ly*z)**2))
        for i in (*range(7),*range(m-7,m)):G[i,:,0]=at[i] if i in (0,m-1) else np.maximum(G[i,:,0],at[i])
    L=np.concatenate([[0.],np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]);mu,mv=matfactors(mat)
    W=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*tau*w/mu,L[:,None]/mv),-1)
    lay(p,mat,G,W,dye(np.broadcast_to(np.array(c),(m,n,3))),wrap=True,toward=N,N=N)
def plank(f,mat,x0,x1,y0,y1,top,th,tint,rng,b=.007,step=.045,dents=6,under=.45):
    """A worn board along x with its top at `top`: rounded arrises, dents along
    them, the top cut finely so that vertex colour tint(x, y) can carry use."""
    mu,mv=matfactors(mat);ou,ov=rng.random(),rng.random();e=np.array([0.,.3,1.])*b;drop=np.array([1.,.3,0.])*b
    nx=max(2,int(ceil((x1-x0-2*b)/(1.6*step))));ny=max(1,int(ceil((y1-y0-2*b)/step)))
    xs=np.r_[x0+e,np.linspace(x0+b,x1-b,nx+1)[1:-1],x1-e[::-1]];dz=np.r_[drop,np.zeros(nx-1),drop[::-1]]
    ys=np.r_[y0,y0+e,np.linspace(y0+b,y1-b,ny+1)[1:-1],y1-e[::-1],y1];zs=np.r_[top-th,top-drop,np.full(ny-1,top),top-drop[::-1],top-th]
    # Dents: the arris is worn away here and there, never raised.
    wear=np.zeros((2,len(xs)))
    for k in range(dents):
        i=rng.randrange(2);wear[i]+=rng.uniform(.3,1.)*.8*b*np.exp(-((xs-rng.uniform(x0,x1))/rng.uniform(.012,.05))**2)
    X=np.repeat(xs[None,:],len(ys),0);Y=np.repeat(ys[:,None],len(xs),1);Z=np.repeat(zs[:,None],len(xs),1)
    Z[1:-1]=np.minimum(Z[1:-1],top-dz[None,:])
    for i,s,rows in ((0,1,(1,2,3)),(1,-1,(-2,-3,-4))):
        for j,k in zip(rows,(1.,.9,.55)):Y[j]+=s*wear[i]*k*.8;Z[j]-=wear[i]*k
    G=np.stack([X,Y,Z],-1);C=np.array([[tint(x,y) for x,y in zip(X[j],Y[j])] for j in range(len(ys))],'f8')
    C[[0,-1]]*=under;C[[1,-2]]*=.86
    side=np.array([-1.*th]+[0.]*(len(ys)-2)+[1.*th])[:,None];W=np.stack([(Y-y0+side)/mu+ou,X/mv+ov],-1)
    want=np.zeros_like(G);want[...,2]=1.;want[0]=(0,-1,0);want[-1]=(0,1,0);N=smooth(G);N[0]=(0,-1.,0);N[-1]=(0,1.,0)
    lay(f,mat,G,W,dye(np.clip(C,0,1)),toward=want,N=N if np.sum(N*want)>0 else np.where(np.arange(len(ys))[:,None,None]%(len(ys)-1)==0,N,-N))
    for i,s in ((0,-1.),(-1,1.)):
        ring=[tuple(q) for q in G[:,i]];c=tuple(int(v) for v in dye(.62*C[len(ys)//2,i]))
        quad_poly(f,mat,ring,[(q[1]/mu+ou,q[2]/mv) for q in ring],(s,0.,0.),c)
    quad(f,mat,[(x0,y0,top-th),(x1,y0,top-th),(x1,y1,top-th),(x0,y1,top-th)],rgba(under*.7,under*.62,under*.55),(0.,0.,-1.),[(y0/mu+ou,x0/mv),(y0/mu+ou,x1/mv),(y1/mu+ou,x1/mv),(y1/mu+ou,x0/mv)])


# ------------------------------------------------------------- 3.7 weighing
# Signs as strokes in a unit square, x to the reader's right, y up.
SIGNS={'G':((-.28,0,-.28,1),(-.28,1,.34,1)),'o':tuple((.30*cos(tau*i/8),.34+.30*sin(tau*i/8),.30*cos(tau*(i+1)/8),.34+.30*sin(tau*(i+1)/8)) for i in range(8)),
       'A':((-.38,0,0,1),(0,1,.38,0),(-.2,.38,.2,.38)),'B':((-.28,0,-.28,1),(-.28,1,.2,.80),(.2,.80,-.28,.53),(-.28,.53,.28,.27),(.28,.27,-.28,0)),
       '+':((0,-.05,0,1.05),(-.40,.60,.40,.60),(-.12,1.05,.12,1.05),(-.12,-.05,.12,-.05),(-.40,.50,-.40,.70),(.40,.50,.40,.70)),
       '*':((0,.05,0,.95),(-.39,.28,.39,.72),(-.39,.72,.39,.28))}
def signs(f,mat,s,x,y,z,h,r,c=.30):
    """Cut signs as fine dark strokes lying on z. The engine is left-handed: for
    a customer looking in from the street +x runs right and -y runs up."""
    u=-(len(s)-1)*.42*h
    for ch in s:
        for a,b,p,q in SIGNS[ch]:f.rod(mat,(x+u+a*h,y-(b-.5)*h,z),(x+u+p*h,y-(q-.5)*h,z),r,c=c,n=4)
        u+=.84*h
def cup(p,x,y,z,d,h,c=.9,rings=2):
    """One bowl-shaped weight: thick foot, sides flaring a little, raised rings."""
    R=d/2;prof=[(0,0.),(0,.86*R),(.08*h,.92*R),(.92*h,R),(h,.985*R),(h,.90*R),(.94*h,.875*R),(.42*h,.80*R),(.34*h,.70*R),(.34*h,0.)]
    p.lathe('MeseBronze',x,y,z,prof,30,c,smooth=False)
    for k in range(rings):p.ring('MeseBronze',x,y,z+h*(.30+.34*k),R*(.935+.022*k),.00055,30,5,c=c*1.1)
def disc(p,x,y,a,d,h,n):
    """An ounce disc: raised rim, boss, four signs round it, a border of dots."""
    q=p.sub(x,y,0.,a);R=d/2
    q.lathe('MeseBronze',0,0,0,[(0,0.),(0,.95*R),(.0008,R),(h-.0006,R),(h,.96*R),(h,.88*R),(h-.0011,.85*R),(h-.0011,.24*R),(h-.0002,.20*R),(h+.0003,.12*R),(h+.0004,0.)],32,.82,smooth=False)
    z=h-.0010;w=max(.00028,.011*d);t=.34*R
    signs(q,'MeseBronze','+',0.,-.54*R,z,t,w);signs(q,'MeseBronze','*',0.,.54*R,z,.8*t,w)
    signs(q,'MeseBronze','Go',-.53*R,0.,z,.62*t,w);signs(q,'MeseBronze',n,.53*R,0.,z,.8*t,w)
    for k in range(20):q.rod('MeseBronze',(.79*R*cos(tau*k/20),.79*R*sin(tau*k/20),z-.0002),(.79*R*cos(tau*k/20),.79*R*sin(tau*k/20),z+.0003),.0005,c=.3,n=5)
def weights_mesh():
    """A nest of bowl weights with its lid beside it, two bowls taken
    out, three ounce discs (forms and sizes: Corinth XII, nos. 1595-1604 and
    1622-1637). No pound sign on bronze: pounds are attested on stone weights."""
    p=Frame(Piece('MeseWeights',df=False))
    z=0.
    for d,h in ((.068,.036),(.058,.030),(.049,.0245),(.0405,.0195)):         # one in the other
        cup(p,-.052,.022,z,d,h,.86,3 if d>.06 else 1);z+=.34*h+.0006
    p.lathe('MeseBronze',-.052,.022,z,[(0,0.),(0,.0150),(.0046,.0155),(.0058,.0140),(.0050,.0120),(.0058,.0095),(.0050,.0070),(.0060,.0045),(.0062,0.)],24,.95,smooth=False)
    # Lid with turned grooves, a hinge lug and a loop in the middle.
    q=p.sub(-.060,-.052,0.,24.)
    q.lathe('MeseBronze',0,0,0,[(0,0.),(0,.0345),(.0052,.0355),(.0068,.0345),(.0082,.0290),(.0076,.0275),(.0090,.0240),(.0100,.0160),(.0094,.0145),(.0106,.0110),(.0108,0.)],34,.84,smooth=False)
    q.box('MeseBronze',.0365,0,.001,.007,.011,.0045,.0008,c=.7)
    tube(q,'MeseBronze',[(.0095*cos(t),0.,.0100+.0125*sin(t)) for t in np.linspace(0,pi,11)],.0013,.95,6)
    cup(p,.012,.040,0.,.038,.015,.95,1);cup(p,.052,.036,0.,.028,.0085,.9,0)
    disc(p,.004,-.010,6.,.040,.0062,'G');disc(p,.050,-.006,-14.,.035,.0056,'B');disc(p,.026,-.046,20.,.026,.0052,'A')
    p.mesh.save(False)
def stone_weight_mesh():
    """A stone weight of five pounds: a ball cut flat above and below, an iron
    handle set in lead, five strokes scratched on top (Corinth XII, no. 1656)."""
    p=Frame(Piece('MeseStoneWeight',df=False));pick=random.Random(seedfor('MeseStoneWeight'))
    R=.056;t=np.linspace(-.80,.80,13);h=.0448
    z=np.r_[0.,0.,h+R*np.sin(t*1.158),2*h,2*h];r=np.r_[0.,.028,R*np.cos(t*1.158),.028,0.]
    n=40;a=tau*np.arange(n)/n;rough=np.array([[cloud(6*cos(u)+3.,9.*q+3.*sin(u),.8,5)-.5 for u in a] for q in z*20.])
    G=np.stack([(r[:,None]*(1.+.045*rough))*np.cos(a),(r[:,None]*(1.+.045*rough))*np.sin(a),np.repeat(np.clip(z,0.,2*h)[:,None],n,1)],-1)
    N=smooth(G,True);want=G-[0,0,h]
    if np.sum(N*want)<0:N=-N
    N[:2]=(0,0,-1);N[-2:]=(0,0,1);L=np.linspace(0,.17,len(z))
    # Lifted by its iron every day: grey-brown, greasy round the handle.
    v=(.335-.12*np.exp(-z/.012)[:,None]+.08*rough)*(1.-.30*np.exp(-((2*h-z)/.016)**2))[:,None]
    lay(p,'MeseMillStone',G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n,L[:,None]/.5),-1),dye(np.stack([v,.94*v,.84*v],-1)),wrap=True,toward=want,N=N)
    for s in (-1,1):p.drum('MeseLead',s*.0185,0,2*h-.001,.0065,.0032,12,c=.7)
    tube(p,'Iron',along([(-.0185,0,2*h-.002),(-.0195,0,2*h+.016),(-.012,0,2*h+.030),(0,0,2*h+.034),(.012,0,2*h+.030),(.0195,0,2*h+.016),(.0185,0,2*h-.002)],4),.0036,.62,8)
    for k in range(5):p.rod('Dark',(-.010+.005*k,-.0205,2*h+.0001),(-.0105+.005*k+pick.uniform(-.001,.001),-.0115,2*h+.0001),.00055,n=4)
    p.mesh.save(False)
def balance_mesh():
    """A small equal-armed bronze balance for coins and light goods, hung from an
    iron hook on a wooden gallows: beam with a tongue in a U-shaped loop, two
    hammered pans on three cords each. Parts and proportions as Corinth XII no.
    1672 (beam 18 cm, pans 8 cm), half as large again; the gallows is D. Loaves
    and sacks go on the steelyard. It stands under the story's copper balance."""
    p=Frame(Piece('MeseBalance',df=False));rng=random.Random(seedfor('MeseBalance'));H=.392;y0=.050
    plank(p,'MeseOak',-.082,.082,-.046,.084,.017,.017,lambda x,y:tuple((.70-.16*exp(-((y-y0)/.035)**2-(x/.035)**2))*k for k in (1.,.95,.88)),rng,b=.003,step=.04,dents=3)
    # Post, let into the board; arm tenoned through it with a wedge; a brace.
    def stick(a,b,w0,d0,w1,d1,c):
        P=[(a[0]+i*w0/2,a[1]+j*d0/2,a[2]) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(b[0]+i*w1/2,b[1]+j*d1/2,b[2]) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
        hexa(p,'MeseOak',P,rgba(c,.95*c,.88*c))
    stick((0,y0,.013),(0,y0,H-.003),.021,.021,.0155,.0165,.74);p.box('MeseOak',0,y0,H-.005,.0185,.0195,.005,.0015,c=.52)
    p.box('MeseOak',0,.0205,H-.036,.0095,.107,.0175,.0015,c=.52,grain=2);p.box('MeseOak',0,.0630,H-.039,.0045,.006,.0235,.001,c=.40)
    p.beam('MeseOak',(0,y0-.004,H-.094),(0,.012,H-.0305),.0075,.0095,c=.48)
    y=-.020;zh=H-.0635                                      # the hook's inner foot
    tube(p,'Iron',along([(0,y,H-.014),(0,y,H-.048),(0,y-.004,H-.054),(0,y-.0085,zh+.003),(0,y-.004,zh-.0025),(0,y+.0015,zh-.002),(0,y+.0045,zh+.003)],4),.0017,.6,7)
    p.drum('Iron',0,y,H-.0180,.0045,.0024,10,c=.55)
    zb=zh-.0535;tilt=radians(1.6);yb=y-.003                    # pivot height; the pan with the weights hangs lower
    loop=along([(0,yb+.0058,zb-.006),(0,yb+.0066,zb+.018),(0,yb+.0054,zh-.0105),(0,yb,zh-.0040),(0,yb-.0054,zh-.0105),(0,yb-.0066,zb+.018),(0,yb-.0058,zb-.006)],4)
    tube(p,'MeseBronze',loop,.00125,.95,7);p.rod('MeseBronze',(0,yb-.0080,zb),(0,yb+.0080,zb),.0017,c=.8,n=9)
    p.rod('MeseBronze',(0,yb,zb),(.036*sin(tilt),yb,zb+.036),.0019,c=.95,n=7,end=.18)              # the tongue
    ends=[]
    for s in (-1,1):
        u=np.linspace(0,.141,9);z=zb+s*u*sin(tilt)
        tube(p,'MeseBronze',np.stack([s*u,0*u+yb,z],-1),.0040*(1.-.50*u/.141)+.0008*np.exp(-((u-.017)/.004)**2),.95,9)
        ex,ez=s*.141,float(z[-1]);ends.append((ex,ez))
        tube(p,'MeseBronze',[(ex+.0036*cos(t),yb,ez-.0046+.0036*sin(t)) for t in tau*np.arange(12)/12],.0009,.9,6,True)
    for (ex,ez),coin in zip(ends,(False,True)):
        ring=ez-.0090;pz=ring-.214;q=p.sub(ex,yb,pz,20. if coin else -14.)      # ring of the cords; pan, foot at pz
        q.lathe('MeseBronze',0,0,0,[(0,0.),(0,.016),(.0022,.030),(.0066,.0430),(.0118,.0500),(.0127,.0508),(.0132,.0503),(.0124,.0490),(.0073,.0418),(.0030,.0290),(.0009,.0155),(.0009,0.)],40,.86,warp=.004)
        for k in range(3):
            t=tau*k/3+.5;a=(.0490*cos(t),.0490*sin(t),.0124)
            tube(q,'Rope',along([(1.005*a[0],1.005*a[1],a[2]-.004),(1.045*a[0],1.045*a[1],a[2]),(.99*a[0],.99*a[1],a[2]+.004),(.0010*cos(t),.0010*sin(t),ring-pz)],3),.00075,.72,5)
        tube(q,'Rope',[(.0017*cos(t),.0005*sin(3*t),.214+.0028*sin(t)) for t in tau*np.arange(10)/10],.0008,.7,5,True)
        if coin:PAN[:]=[ex,yb,pz,20.]                             # final round: pan_coins lays struck ones in it
        else:
            cup(q.sub(-.008,.006,.0010,30.),0.,0.,0.,.028,.0085,.95,1)
            q.sub(.019,-.012,.0024).lathe('MeseBronze',0,0,0,[(0,0.),(0,.0080),(.0030,.0084),(.0037,.0078),(.0030,.0066),(.0030,0.)],22,.85,smooth=False)
    p.mesh.save(False)
def steelyard_mesh():
    """A bronze steelyard at rest on a wall hook: square bar with its scale, two
    suspension loops, two load hooks on chains, a lead ball on an iron loop (one
    lay in the bakery excavated at Kherson) and the eparch's lead seal on a cord.
    With nothing on its hooks the long arm is the heavier: it rests on a nail, the
    ball pushed up to the loop. Local x runs along the wall, +y into it; the wall's
    face is at y .052."""
    p=Frame(Piece('MeseSteelyard',df=False));z=-.092;lean=radians(2.4);zb=lambda x:z-x*tan(lean)          # the bar's axis
    bar=p.sub(mesh=_Turned(p.mesh,[[cos(lean),0.,sin(lean)],[0.,1.,0.],[-sin(lean),0.,cos(lean)]],(0.,0.,z)))
    tube(p,'Iron',along([(0,.085,.012),(0,.030,.006),(0,.004,-.001),(0,-.010,-.004),(0,-.0165,.006),(0,-.017,.018)],4),.0042,.6,8)
    def ringlet(c,r,w,plane,k=12,sq=1.,m='MeseBronze',tone=.88):
        a=tau*np.arange(k)/k;C,S=r*np.cos(a),r*sq*np.sin(a);O=0*a
        tube(p,m,np.array(c)+np.stack({'xz':(C,O,S),'yz':(O,C,S),'xy':(C,S,O)}[plane],-1),w,tone,6,True)
    def chain(a,b,link=.0165,w=.00125):
        v=np.array(b)-a;L=float(np.linalg.norm(v));n=max(2,int(round(L/(link*.74))));d=v/L;side=np.cross(d,(0.,1.,0.));side/=np.linalg.norm(side);other=np.cross(d,side);t=tau*np.arange(10)/10
        for i in range(n):
            s=side if i%2 else other
            tube(p,'MeseBronze',np.array(a)+v*(i+.5)/n+d*(link*.5*np.cos(t))[:,None]+s*(link*.27*np.sin(t))[:,None],w,.86,5,True)
    # Bar: thick at the short arm, square, a knob at its end.
    bar.box('MeseBronze',-.050,0,z-.0075,.140,.0145,.0150,.0016,c=.84,grain=1);bar.box('MeseBronze',.225,0,z-.0055,.418,.0105,.0110,.0012,c=.84,grain=1)
    bar.round('MeseBronze',.4405,0,z-.0085,.0085,.0170,14,c=.82);bar.round('MeseBronze',-.122,0,z-.0080,.0080,.0160,12,c=.82)
    for k in range(33):                                 # scale: dots, a line at every fifth
        x=.040+.0118*k
        if k%5:bar.rod('MeseBronze',(x,-.0050,z+.0015),(x,-.0056,z+.0015),.0008,c=.25,n=5)
        else:bar.rod('MeseBronze',(x,-.0054,z-.0042),(x,-.0054,z+.0044),.00055,c=.25,n=4)
    # It hangs by one loop, which passes through the ring on the hook; the other,
    # for heavier loads, hangs down unused.
    ringlet((0,0,-.0125),.0095,.0016,'xz',sq=1.05);tube(p,'MeseBronze',along([(0,-.0095,z-.002),(0,-.0105,z+.034),(0,-.0048,z+.069),(0,0.,z+.0731),(0,.0048,z+.069),(0,.0105,z+.034),(0,.0095,z-.002)],4),.0019,.9,7)
    p.rod('MeseBronze',(0,-.0125,z),(0,.0125,z),.0026,c=.8,n=8);z2,zc_=zb(-.045),zb(-.098)
    p.rod('MeseBronze',(-.045,-.0125,z2),(-.045,.0125,z2),.0026,c=.8,n=8)
    tube(p,'MeseBronze',along([(-.045,-.0098,z2+.002),(-.044,-.0108,z2-.030),(-.043,-.0045,z2-.052),(-.043,0.,z2-.0555),(-.043,.0045,z2-.052),(-.044,.0108,z2-.030),(-.045,.0098,z2+.002)],4),.0018,.84,7)
    # The nail under the long arm: driven into the wall, its head outside.
    xn=.372;zn=zb(xn)-.0055/cos(lean)-.0031;p.rod('Iron',(xn,.082,zn-.0045),(xn,-.0150,zn+.0008),.0032,c=.62,n=8);p.rod('Iron',(xn,-.0145,zn+.0008),(xn,-.0178,zn+.0010),.0068,c=.55,n=9,end=.7)
    # Load collar, chains and hooks at the end of the short arm.
    ringlet((-.098,0,zc_),.0125,.0018,'yz')
    for x,L,s in ((-.107,.150,-1.),(-.089,.176,1.)):
        a=(-.098+.004*s,0.,zc_-.0125);b=(x,.002*s,zc_-.0125-L);chain(a,b)
        h=np.array(b);tube(p,'MeseBronze',h+np.array(along([(0,0,.003),(0,0,-.018),(.004*s,0,-.030),(.013*s,0,-.036),(.022*s,0,-.029),(.0235*s,0,-.018)],4)),np.r_[np.full(13,.0027),np.linspace(.0027,.0012,8)],.88,7)
    # The sliding weight: a lead ball cast on an iron loop that rides the bar.
    x=.086;R=.0305;zx=zb(x);zc=zx-.0095-.040-R
    lead_ball(p,x,0,zc,R,'MeseLeadBall')
    tube(p,'Iron',along([(x,.0085,zc+R-.004),(x,.0098,zx-.026),(x,.0088,zx+.002),(x,0.,zx+.0072),(x,-.0088,zx+.002),(x,-.0098,zx-.026),(x,-.0085,zc+R-.004)],4),.0017,.6,7)
    # The seal hangs from the first loop.
    s=p.sub(.020,-.010,0.);tube(s,'Rope',along([(-.018,0,z+.006),(-.004,-.001,z-.004),(0,-.001,z-.030),(.0005,-.001,z-.050)],4),.0010,.6,5)
    s.rod('MeseLead',(0,-.0028,z-.0625),(0,.0014,z-.0625),.0130,c=.56,n=22);s.rod('MeseLead',(0,-.0036,z-.0625),(0,-.0026,z-.0625),.0098,c=.66,n=20)
    for u,v,w_ in ((-.0045,0.,.009),(0.,.0045,.0085)):s.box('MeseLead',0,-.0037,z-.0625-w_/2 if v else z-.0635,.0016 if v else .009,.0008,w_ if v else .0016,c=.44)
    p.mesh.save(False)


# ----------------------------------------------------------------- 3.8 coins
def bust(x,y,R,crown):
    """Relief of a small coin, 0 to 1, over points x, y (+y is down for the
    reader): a dotted border, a head in a halo or with a crown and its pendants,
    shoulders as a low arch. At this size and wear that is all one sees."""
    x,y=np.asarray(x,'f8')/R,np.asarray(y,'f8')/R;r=np.hypot(x,y);a=np.arctan2(y,x);h=np.hypot(x,y+.20)
    dots=np.exp(-((r-.85)/.030)**2)*(.5+.5*np.cos(30*a));head=np.clip(1.-(h/.21)**2,0,1)**.5
    halo=np.exp(-((h-.34)/.028)**2)*(y<.10) if not crown else np.exp(-((np.abs(x)-.245)/.026)**2)*np.exp(-((y+.02)/.17)**4)+.9*np.exp(-((y+.385)/.030)**2)*(np.abs(x)<.20)
    arch=np.clip(1.-(x/.50)**2-((y-.66)/.50)**2,0,1)**.45*(y<.66)*(h>.24)
    return np.maximum.reduce([.7*dots,head,.75*halo,.85*arch])
def coins_mesh():
    """The small change of about 1150, dark with use: flat copper of 18 to 20 mm,
    1.4 to 1.6 mm thick and clipped (DOC IV.1, Manuel I, no. 14), and the
    cup-shaped billon coin of 31 mm, copper with a little silver (no. 10). Busts,
    no cross; no gold in a bread shop."""
    for i,(r,t,k) in enumerate(((.0100,.0016,(1.,.94,.86)),(.0092,.0014,(.86,.87,.88)))):
        p=Frame(Piece('MeseTetarteron'+str(i),df=False,cast=False));_coin(p,'MeseCopper',r,t,0.,k,i,.0003);p.mesh.save(False)
    for i,(r,t,k) in enumerate(((.0155,.0009,(1.,.98,.94)),(.0152,.0009,(.90,.88,.84)))):
        p=Frame(Piece('MeseTrachy'+str(i),df=False,cast=False));_coin(p,'MeseBillon',r,t,.0031,k,i,.0004);p.mesh.save(False)
    pan_mesh()
def _coin(p,mat,r,t,cup_,tint,crown,relief,n=96,m=28):
    """A struck piece: thickness t, hollow by cup_, its outline clipped."""
    pick=random.Random(seedfor(p.mesh.name));a=tau*np.arange(n)/n
    out=r*(1.-.05*np.maximum(0.,np.sin(a+2.1*crown))**3-np.convolve(np.tile([pick.uniform(0,.022) for _ in range(n)],3),[.25,.5,.25],'same')[n:2*n])
    s=np.linspace(0,1,m+1)[:,None];X,Y=out*s*np.cos(a),out*s*np.sin(a);lift=cup_*(np.hypot(X,Y)/r)**2;turn=radians(35.*crown-20.)
    b=bust(X*cos(turn)+Y*sin(turn),-X*sin(turn)+Y*cos(turn),r,crown);T=np.stack([X*9,Y*9],-1);T=np.concatenate([T,T[:,:1]],1)
    # The field keeps its dark skin; what stands up is rubbed to the metal.
    field=.52 if cup_ else .34;dull=field+(1.-field)*np.clip(1.15*b,0,1)**.8+.05*_sm((s-.93)/.05)
    for z,sg,tone in ((t+lift+relief*b,1.,dull),(lift,-1.,.8*field+0.*b)):
        G=np.stack([X,Y,z],-1);N=smooth(G,True);N[0]=(0,0,sg)
        if np.sum(N[1:,:,2])*sg<0:N[1:]=-N[1:]
        lay(p,mat,G,T,dye(np.clip(np.stack([tone*k for k in tint],-1),0,1)),wrap=True,toward=(0.,0.,sg),N=N)
    top=np.stack([X[-1],Y[-1],(t+lift+relief*b)[-1]],-1);low=np.stack([X[-1],Y[-1],lift[-1]],-1);G=np.array([low,top]);D=np.stack([np.cos(a),np.sin(a),0*a],-1)
    lay(p,mat,G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]*.02,np.array([[0.],[.01]])),-1),dye(np.stack([np.full((2,n),1.15*field)*k for k in tint],-1)),wrap=True,toward=np.broadcast_to(D,G.shape),N=np.broadcast_to(D,G.shape).copy())
PAN=[]                              # the coin pan in the balance's frame: x, y, foot, turn (balance_mesh fills it)
def pan_mesh():
    """Four pieces of small copper, one across the others, for the pan of the
    balance (final round): struck like those on the counter, cut coarser,
    because one mesh of theirs has 11,000 triangles."""
    p=Frame(Piece('MesePanCoins',df=False,cast=False));kind=((.0100,.0016,(1.,.94,.86)),(.0092,.0014,(.86,.87,.88)))
    for x,y,z,a,i in ((-.007,.005,.0011,20.,0),(.012,-.003,.0012,205.,1),(.001,-.013,.0012,118.,0),(.0015,-.001,.0035,71.,1)):r,t,k=kind[i];_coin(p.sub(x,y,z,a),'MeseCopper',r,t,0.,k,i,.0003,48,12)
    p.mesh.save(False)
def pan_coins(t):
    """The coins in the pan of the balance that stands in frame t."""
    t.sub(*PAN).instance('MesePanCoins',0.,0.,0.,0.,1.,13.)
def coins(t):
    r=random.Random(seedfor('MeseCoins'));ox,oy=COINS
    for x,y,z,i in ((0,0,0,0),(.026,.008,0,1),(.011,.027,0,0),(-.022,.017,0,1),(.006,.012,.0017,1),(.047,-.010,0,0),(-.034,-.014,0,0)):
        t.instance('MeseTetarteron%d'%i,ox+x,oy+y,z,r.uniform(0,360),r.uniform(.95,1.05),13.)


# --------------------------------------------------------------- 3.9 vessels
AMPHORA_I=[(0,0.),(.002,.020),(.012,.044),(.050,.090),(.125,.139),(.215,.155),(.290,.141),(.345,.094),(.372,.053),(.395,.0435),(.420,.045),(.431,.050),(.440,.0495),(.441,.042),(.425,.035),(.385,.034),(.355,.050),(.31,.10),(.26,.11)]
AMPHORA_III=[(0,0.),(.003,.024),(.020,.053),(.110,.088),(.240,.126),(.355,.143),(.440,.135),(.505,.092),(.540,.051),(.570,.0365),(.605,.0335),(.616,.0365),(.622,.031),(.605,.0255),(.550,.026),(.515,.055),(.47,.10)]
def vessel_meshes():
    """Transport jars of the types Guensenin I and III, a water jar, a jug, a
    lidded crock, wooden bowls. Matt clays of different colours and wear."""
    p=Frame(Piece('MeseAmphoraI',df=False))          # squat pear body, short neck, handles below the rim
    lx,ly=pot(p,'MeseClayPale',AMPHORA_I,'AmphoraI',ribs=((.19,.345,.0105,.0012),(.05,.19,.013,.0006)),chips=2)
    for s,k in ((0,1.),(180,-1.)):strap(p.sub(a=s),'MeseClayPale',[(.040,.402),(.076,.424),(.109,.404),(.120,.352),(.112,.300)],.0165,.0095,seat=(AMPHORA_I,k*lx,k*ly))
    p.mesh.save(False)
    p=Frame(Piece('MeseAmphoraIII',df=False))        # tall pear body, ridged, handles rising above the rim
    lx,ly=pot(p,'MeseClayBrown',AMPHORA_III,'AmphoraIII',ribs=((.05,.48,.0155,.0019),),chips=1)
    for s,k in ((0,1.),(180,-1.)):strap(p.sub(a=s),'MeseClayBrown',[(.026,.586),(.0445,.601),(.0600,.648),(.086,.684),(.117,.640),(.1300,.560),(.1275,.492),(.110,.450)],.0215,.0110,seat=(AMPHORA_III,k*lx,k*ly))
    p.mesh.save(False)
    p=Frame(Piece('MesePitcher',df=False))           # plain jug
    jug=[(0,0.),(0,.050),(.006,.060),(.030,.066),(.100,.100),(.165,.104),(.225,.078),(.262,.052),(.300,.046),(.325,.053),(.336,.058),(.341,.055),(.335,.047),(.295,.040),(.24,.062),(.17,.094),(.10,.090)]
    lean=pot(p,'MeseClayRed',jug,'Pitcher',ribs=((.085,.225,.012,.0007),),chips=1,wet=.030)
    strap(p,'MeseClayRed',[(.047,.315),(.092,.336),(.129,.296),(.127,.216),(.096,.150)],.0145,.0080,seat=(jug,*lean));p.mesh.save(False)
    p=Frame(Piece('MeseWaterJar',df=False))          # two-handled jar, damp to the belly: porous clay cools its water
    jar=[(0,0.),(0,.075),(.008,.086),(.040,.100),(.160,.172),(.280,.186),(.370,.158),(.425,.100),(.460,.072),(.520,.070),(.545,.082),(.556,.086),(.559,.078),(.530,.060),(.46,.060),(.40,.11),(.34,.15)]
    lx,ly=pot(p,'MeseClayBuff',jar,'WaterJar',60,ribs=((.22,.40,.0155,.0008),),chips=2,wet=.105)
    for s,k in ((0,1.),(180,-1.)):strap(p.sub(a=s),'MeseClayBuff',[(.068,.512),(.118,.531),(.169,.481),(.184,.390),(.162,.318)],.0195,.0110,seat=(jar,k*lx,k*ly))
    p.mesh.save(False)
    p=Frame(Piece('MeseCrock',df=False))             # for salt or leaven, with a wooden lid
    pot(p,'MeseClayBuff',[(0,0.),(0,.060),(.006,.068),(.05,.084),(.11,.086),(.15,.072),(.166,.068),(.172,.072),(.176,.068),(.172,.060),(.14,.066)],'Crock',44,ribs=((.04,.14,.012,.0008),))
    p.lathe('MeseOak',0,0,.1745,[(0,0.),(0,.076),(.0015,.078),(.0110,.078),(.0130,.074),(.0140,.0150),(.0290,.0130),(.0350,.0165),(.0395,.0120),(.0405,0.)],30,c=.52);p.mesh.save(False)
    for name,fill in (('MeseBowlWood',0),('MeseMealBowl',1)):
        p=Frame(Piece(name,df=False))
        pot(p,'MeseOak',[(0,0.),(0,.045),(.004,.055),(.030,.092),(.062,.118),(.070,.121),(.0715,.1165),(.066,.110),(.035,.085),(.014,.050),(.011,0.)],name,48,c=(.80,.76,.70),deep=.05,oval=.008,turned=True)
        if fill:heap(p,0,0,.040,.070,.040,'Bowl',lip=.0855)
        p.mesh.save(False)
def reach(prof,r):
    """Height above a jar's foot at which it is as wide as r (a hole's edge)."""
    z,q=np.array(prof[:6]).T;s=np.linspace(0,5,400);c=PchipInterpolator(np.arange(6),np.array(prof[:6]),axis=0)(s);i=int(np.argmax(c[:,1]>=r));return float(c[i,0])
def amphora_stand(a):
    """Three jars with round feet stand in the holes of a low board, before the
    water stand and inside the old floor jars' collision box."""
    x,y,turn=AMPHORAE;f=own(a,'MeseAmphoraStand').sub(x,y,0.,turn);rng=f.rng;L,D,top,th=.99,.31,.105,.034
    jars=((-.330,'I',1.10,14.,.080),(.002,'III',1.02,62.,.072),(.332,'I',1.06,205.,.078));O=[]
    for u,kind,k,yaw,r in jars:O.append([(u+r*cos(tau*i/28),r*sin(tau*i/28)) for i in range(28)])
    tint=lambda u,v:rgba(*((.72-.20*exp(-((min(abs(hypot(u-q[0],v)-q[4]) for q in jars))/.02)**2)-.06*sin(9*u+30*v),)*3))
    uv=lambda u,v:(v/.48+.37,u/1.81+.2)
    box_=[(-L/2,-D/2),(L/2,-D/2),(L/2,D/2),(-L/2,D/2)]
    board=Polygon(box_,O);panel(f,'MeseOak',board,tint,.07,lambda u,v:(u,v,top),(0.,0.,1.),uv);panel(f,'MeseOak',board,lambda u,v:rgba(.3,.27,.24),.3,lambda u,v:(u,v,top-th),(0.,0.,-1.),uv)
    for loop,s in [(box_,1.)]+[(o,-1.) for o in O]:
        for p0,p1 in zip(loop,loop[1:]+loop[:1]):
            m=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);cen=(0.,0.) if s>0 else (min(jars,key=lambda q:abs(q[0]-m[0]))[0],0.)
            quad(f,'MeseOak',[(*p0,top-th),(*p1,top-th),(*p1,top),(*p0,top)],rgba(.52,.48,.42) if s>0 else rgba(.34,.31,.27),(s*(m[0]-cen[0]) if s<0 or abs(m[0])>L/2-.001 else 0.,s*(m[1]-cen[1]) if s<0 or abs(m[1])>D/2-.001 else 0.,0.),[(p0[1]/.48+p0[0]/.48,(top-th)/1.81),(p1[1]/.48+p1[0]/.48,(top-th)/1.81),(p1[1]/.48+p1[0]/.48,top/1.81),(p0[1]/.48+p0[0]/.48,top/1.81)])
    for s in (-1,1):f.box('MeseOak',s*(L/2-.045),0,0,.050,D-.03,top-th,.005,c=.44,grain=2,offset=True)
    for u,kind,k,yaw,r in jars:
        f.instance('MeseAmphora'+kind,u,0.,top-k*reach(AMPHORA_I if kind=='I' else AMPHORA_III,r/k),yaw,k,32.)
def flour_bin(a):
    """A lidded oak chest for flour behind the kneader, on short feet, with a
    wooden bowl of meal on the lid."""
    x,y,L,D,H=BIN;f=own(a,'MeseFlourBin').sub(x,y,0.,90.);rng=f.rng             # local x = shop +y, local +y = shop -x (the room)
    for s,t in product((-1,1),repeat=2):f.box('MeseOak',s*(L/2-.028),t*(D/2-.028),0,.056,.056,H-.032,.005,c=.50,grain=3,offset=True)
    zs=[.075,.205,.330,.450,H-.032]
    for z0,z1 in zip(zs,zs[1:]):
        for t in (-1,1):f.box('MeseOak',0,t*(D/2-.024),z0,L-.10,.022,z1-z0-.0025,.003,c=rng.uniform(.52,.66),grain=1,offset=True)
        for s in (-1,1):f.box('MeseOak',s*(L/2-.024),0,z0,.022,D-.10,z1-z0-.0025,.003,c=rng.uniform(.48,.60),grain=2,offset=True)
    for s,t in product((-1,1),repeat=2):
        for z in (.14,.39):f.rod('MeseOak',(s*(L/2-.028),t*(D/2-.002),z),(s*(L/2-.028),t*(D/2+.006),z),.0075,c=.38,n=8)
    dusty=lambda u,v:tuple(np.array([.86,.82,.76])*(1.-.16*cloud(u+3.,v,.10,4))*(1.-.18*_s((abs(v)-.12)/.1)))
    for k in range(3):plank(f,'MeseWornTop',-L/2-.012,L/2+.012,-D/2+k*D/3+.001,-D/2+(k+1)*D/3-.001,H,.028,dusty,rng,b=.005,step=.06,dents=2)
    for s in (-1,1):f.box('MeseOak',s*.19,0,H-.050,.045,D-.06,.0225,.003,c=.46,grain=2)
    f.instance('MeseMealBowl',-.13,.02,H+.0005,40.,.95,56.)


# ----------------------------------------------------------- 3.10 upper walls
def shelf(a):
    y0,y1,z,d=SHELF;L=y1-y0;f=own(a,'MeseWallShelf').sub(WALL,(y0+y1)/2,0.,90.);rng=f.rng        # local x = shop +y, local +y into the room
    dust=lambda u,v:tuple(np.array([.78,.70,.60])*(1.-.18*cloud(u+5.,v,.09,6)))
    # Final round: 10 cm shorter at the street end, which seemed to run into the
    # folded shop leaf; the things on it stand closer.
    plank(f,'MeseOak',-L/2,L/2-SHELF_CUT,-.006,d,z,.032,dust,rng,b=.006,step=.06,dents=5)
    for u in (-L/2+.17,-.5*SHELF_CUT,L/2-SHELF_CUT-.17):                 # bracket: a post let into the wall, a bearer, a brace
        f.box('MeseOak',u,.012,z-.262,.052,.040,.232,.004,c=.46,grain=3,offset=True);f.box('MeseOak',u,d*.45,z-.074,.048,d*.88,.0425,.004,c=.48,grain=2,offset=True)
        f.beam('MeseOak',(u,.022,z-.225),(u,d*.70,z-.060),.032,.032,c=.44)
    PLACE={-.59:-.618,-.365:-.418,-.180:-.246,.055:-.038,.335:.222,.595:.488}
    for key,u,k,yaw in (('MesePitcher',-.59,.92,205.),('MeseCrock',-.365,1.,0.),('MeseCrockTied',-.180,.82,50.),('MeseSlipBowl',.055,1.,0.),('MeseAmphoraI',.335,.80,96.),('MeseBowlWood',.595,.98,0.)):
        f.instance(key,PLACE.get(u,u),{'MeseAmphoraI':.140,'MeseBowlWood':.128}.get(key,.120),z+(.0005 if key!='MeseAmphoraI' else .0030),yaw,k,32.)
    for k in (1,2):f.instance('MeseBowlWood',PLACE.get(.595,.595),.128,z+.0005+.0195*k,70*k,.98-.03*k,32.)
    # The round-footed jar stands in a ring of twisted rope.
    for j in range(3):
        t=tau*np.arange(48)/48;tube(f,'Rope',np.stack([PLACE.get(.335,.335)+(.0575+.0065*np.cos(9*t+tau*j/3))*np.cos(t),.140+(.0575+.0065*np.cos(9*t+tau*j/3))*np.sin(t),z+.0125+.0065*np.sin(9*t+tau*j/3)],-1),.0062,.72,6,True)
def hung_cloth(f,u,axis,r,tip,w,h,seed,mat='MeseLinenBand'):
    """A towel thrown over a peg: it lies round the peg (axis(v): height of its
    axis v out from the wall, r: its radius), falls from the end `tip` in soft
    folds that open downwards, its corners hanging lowest; the warp is left as a
    short fringe."""
    pick=random.Random(seedfor('MeseHung'+seed));ph=[pick.uniform(0,tau) for _ in range(5)];nu,nv=44,32
    s=np.linspace(-1,1,nu+1);R=r+.0022;turn=np.radians(112.)*s;top=[]
    for v in np.linspace(.024,tip+.0030,6):top.append(np.stack([u+R*np.sin(turn),0*s+v,axis(v)+R*np.cos(turn)],-1))
    S,t=np.meshgrid(s,np.linspace(0,1,nv+1)[1:]);z0=top[-1][:,2][None];g=_sm(t/.10);open_=np.clip(t,0,1)**.62
    half=R+(.5*w-R)*open_*(1.-.16*t);X=u+half*(S*g+np.sin(1.95*S)*(1.-g))*(1.+.02*np.sin(3.*t+ph[0]))+.010*t*np.sin(2.*t+ph[1])
    fold=np.cos(5.*pi*S+ph[2]*.3)+.45*np.cos(9.*pi*S+ph[3]+1.4*t)
    Y=mix(tip+.0055,.052,_sm(t/.55))+(.0125-.0040*t)*fold*np.clip(1.7*t,0,1)
    Z=mix(z0,axis(tip)+.35*R,np.clip(t/.06,0,1))-h*t*(1.+.07*S*S)
    G=np.concatenate([np.array(top),np.stack([X,Y,Z],-1)]);m=len(top)
    k=np.concatenate([np.full((m,nu+1),.86),.93-.10*np.clip(-fold,0,1.4)*np.clip(1.4*t,0,1)-.08*(1.-open_)])
    L=np.concatenate([[0.],np.cumsum(np.linalg.norm(np.diff(G[:,nu//2],axis=0),axis=1))]);want=np.zeros_like(G);want[:m,:,2]=1.;want[m:,:,1]=1.
    lay(f,mat,G,np.stack(np.broadcast_arrays((s[None]+1.)*w/2/.8,(L[-1]-L)[:,None]),-1),dye(np.stack([k,.985*k,.95*k],-1)),toward=want)
    for row in (G[:,0],G[:,-1]):tube(f,'MeseLinenPlain',row,.0014,.86,5)
    low=G[-1]
    for i in range(130):
        q=pick.random()*nu;j=min(nu-1,int(q));e=low[j]*(1-q+j)+low[j+1]*(q-j);ln=pick.uniform(.012,.021);dx=pick.gauss(0,.0025)
        tube(f,'MeseLinenPlain',[e+[0,0,.003],e+[.5*dx,.0004,-.5*ln],e+[dx,pick.gauss(0,.001),-ln]],np.array([.0009,.0008,.0005]),.84,3,caps=False)
def pegs(a):
    """Pegs beside the kneading place, driven straight into the wall at uneven
    heights: a wide sieve, a paddle for the trough, a towel, a hand brush. Two
    stay free."""
    y,z=PEGS;f=own(a,'MesePegs').sub(WALL,y,0.,90.);rng=f.rng
    P=[(-.585,.012,.022),(-.395,-.021,.014),(-.150,.006,.020),(.095,-.012,.017),(.330,.019,.023),(.560,.0,.018)]         # along the wall, height, rise per .1 m
    at=lambda i,v:z+P[i][1]+P[i][2]*(v-.02)/.1                                 # height of peg i's axis, v out from the wall
    size=[]
    for i,(u,_,_) in enumerate(P):
        r=rng.uniform(.0095,.0115);e=.088+rng.uniform(-.006,.006);k=rng.uniform(.46,.60);size.append((r,e))
        f.rod('MeseOak',(u,-.012,at(i,-.012)),(u+rng.uniform(-.003,.003),e,at(i,e)),r,c=k,n=7,end=.80)
    # Sieve: its open side to the wall, the rim over the peg, the net before it.
    r=.185;sieve(f.sub(P[5][0]-.004,.104,at(5,.060)+.0085-(r-.005)+.0005,180.),r,.080,'hair')
    # Paddle with a hole at the head of its handle.
    u=P[3][0];g=f.sub(u,.066,0.);r3,e3=size[3];zt=at(3,.066)+r3*(1.-.20*.078/(e3+.012))+.0004-.0060       # the hole's upper edge lies on the peg
    pts=[(.016,zt+.018),(.0175,zt-.03),(.0145,zt-.16),(.0155,zt-.27),(.050,zt-.325),(.0585,zt-.40),(.0565,zt-.56),(.046,zt-.600),(0.,zt-.610)]
    q=along([(w,v) for w,v in pts],4);out=[(w,v) for w,v in q]+[(-w,v) for w,v in q[::-1][1:]]+[(-.010,zt+.024),(.010,zt+.024)]
    hole=[(.0125*cos(tau*i/14),zt-.0065+.0125*sin(tau*i/14)) for i in range(14)]
    tone=lambda w,v:rgba(*(np.array([.92,.86,.78])*(1.-.10*cloud(w+2.,v,.05,7)+.10*_s((zt-.40-v)/.1))))
    for sg in (1.,-1.):panel(g,'PeelWood',Polygon(out,[hole]),tone,.06,lambda w,v,sg=sg:(w,sg*.0078,v),(0.,sg,0.),lambda w,v:(w/.48+.3,v/1.81))
    for loop,s in ((out,1.),(hole,-1.)):
        for p0,p1 in zip(loop,loop[1:]+loop[:1]):
            e=(p1[1]-p0[1],-(p1[0]-p0[0]));m=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2);c0=(0.,zt-.3) if s>0 else (0.,zt-.0065);k=1. if (e[0]*(m[0]-c0[0])+e[1]*(m[1]-c0[1]))*s>0 else -1.
            if hypot(*e)<1e-7:continue
            quad(g,'PeelWood',[(p0[0],-.0078,p0[1]),(p1[0],-.0078,p1[1]),(p1[0],.0078,p1[1]),(p0[0],.0078,p0[1])],rgba(.62,.56,.50),(k*e[0],0.,k*e[1]))
    hung_cloth(f,P[2][0],lambda v:at(2,v),*size[2],.34,.50,'Towel')
    # Hand brush of thin twigs bound to a short stick, on a loop of cord.
    u=P[0][0];v=.055;zc=at(0,v);loop=[(-.0035,zc-.088)]+[(-.0135*cos(radians(t)),zc+.0135*sin(radians(t))) for t in (-25,10,50,90,130,170,205)]+[(.0035,zc-.088)]
    tube(f,'Rope',[(u+q0,v,q1) for q0,q1 in loop],.0021,.66,6);f.rod('MeseOak',(u,v,zc-.080),(u+.004,v,zc-.265),.0105,c=.60,n=10)
    pick=random.Random(seedfor('MeseBrush'))
    for k in range(120):
        t=pick.uniform(0,tau);q=sqrt(pick.random());x,y=q*cos(t),q*sin(t);ln=pick.uniform(.150,.190);b=pick.gauss(0,.006)
        tube(f,'MeseTwig',[(u+.003+.012*x,v+.010*y,zc-.205),(u+.004+.014*x,v+.011*y,zc-.262),(u+.005+.030*x+b,v+.018*y,zc-.262-.55*ln),(u+.006+.043*x+b,v+.024*y,zc-.262-ln)],np.array([.0014,.0015,.0012,.0008]),pick.uniform(.55,.9),4,caps=False)
    for z_ in (-.222,-.231,-.240,-.249):tube(f,'Rope',[(u+.0035+.0145*cos(t),v+.0130*sin(t),zc+z_) for t in tau*np.arange(16)/16],.0040,.62,6,True)
def spare_peel(g,s,length,wide,blade,pick,rise=0.):
    """A bread peel lying on its edge along local x, blade at the side s; it
    climbs by `rise` along x."""
    h=length-blade;path=[(-s*(.5*length)+s*h*t,.0015*sin(5*t)) for t in np.linspace(0,1,12)]
    tube(g,'PeelWood',[(x,0.,z+rise*x) for x,z in path],np.r_[.0145,np.full(9,.0165),.0165,.0150],np.array([.70+.10*sin(2.*t) for t in np.linspace(0,1,12)]),11)
    x0=s*(.5*length-blade)-s*.055;w=wide/2
    q=along([(0.,.016),(.05,.018),(.115,.55*w),(.20,.97*w),(.34,w),(blade-.03,.93*w),(blade+.015,.70*w),(blade+.045,.32*w),(blade+.052,0.)],4)
    out=[(x0+s*u,v) for u,v in q]+[(x0+s*u,-v) for u,v in q[::-1][1:]]
    tone=lambda u,v:rgba(*(np.array([.86,.80,.72])*(1.-.12*cloud(u+1.,v,.07,2)-.42*_s((s*(u-x0)-blade+.10)/.14)*(.7+.3*cloud(u,v,.03,3)))))      # scorched at the tip
    for sg in (1.,-1.):panel(g,'PeelWood',Polygon(out),tone,.06,lambda u,v,sg=sg:(u,sg*.0095,v+rise*u),(0.,sg,0.),lambda u,v:(v/.48+.4,u/1.81))
    for p0,p1 in zip(out,out[1:]+out[:1]):
        e=(p1[1]-p0[1],-(p1[0]-p0[0]));m=((p0[0]+p1[0])/2-x0-s*.25,(p0[1]+p1[1])/2);k=1. if e[0]*m[0]+e[1]*m[1]>0 else -1.
        if hypot(*e)>1e-7:quad(g,'PeelWood',[(p0[0],-.0095,p0[1]+rise*p0[0]),(p1[0],-.0095,p1[1]+rise*p1[0]),(p1[0],.0095,p1[1]+rise*p1[0]),(p0[0],.0095,p0[1]+rise*p0[0])],rgba(.56,.50,.44),(k*e[0],0.,k*e[1]))
def peels(a):
    """Two spare peels, a wide one and a narrow one, each on two stout pegs
    driven into the wall above the others."""
    y,z0,z1=PEELS;f=own(a,'MesePeels').sub(WALL,y,0.,90.);rng=f.rng
    for z,s,ln,w,b,us,lean in ((z0,1,2.04,.33,.50,(-.47,.36),1.3),(z1,-1,1.90,.22,.42,(-.33,.50),-1.8)):
        k=tan(radians(lean));r=.0135
        for u in us:
            top=z+u*k;f.rod('MeseOak',(u,-.014,top-.012),(u,.150,top+.018),r,c=rng.uniform(.46,.58),n=8,end=.84)
        # The handle (radius .0165) lies on both pegs, .085 out from the wall.
        spare_peel(f.sub(0.,.085,z+.0044+r*.93+.0165),s,ln,w,b,rng,k)
def boards(a):
    """Three boards for carrying rounds, stood on end behind the kneader, each
    leaning on the next, the first on the fillet of the dado."""
    f=own(a,'MeseBoards');rng=f.rng;th=.021;edge=(4.9625,.987)                    # fillet: face x, top z
    prev=None
    for y,lean,h,w in ((-4.715,8.5,1.18,.27),(-4.635,11.2,1.10,.28),(-4.775,14.2,1.02,.25)):
        t=radians(lean);s,c=sin(t),cos(t)
        # Back face: x = foot + z tan(lean); it touches the fillet's edge, or its own top edge touches the board behind.
        if prev is None:foot=edge[0]-.0005-edge[1]*tan(t)
        else:z=h*c;foot=(prev[0]+z*tan(prev[1])-th/cos(prev[1])-.0008)-z*tan(t)
        prev=(foot,t)
        P=lambda u,v,q:(foot+q*s-v*c,y+u,q*c+v*s)                                 # u across, v out of the back face, q up the board
        n=9;tone=rng.uniform(.62,.76);pale=rng.uniform(.0,.3);pu,pv=rng.random(),rng.random()
        for v,want in ((0.,(1.,0.,-.2)),(th,(-1.,0.,.2))):
            for i in range(n):
                for j in range(3):
                    q=[(-w/2+w*jj/3.,h*ii/n) for ii,jj in ((i,j),(i,j+1),(i+1,j+1),(i+1,j))]
                    k=[tone*(1.-.25*exp(-qq/.10))*(1.-.10*cloud(u+y,qq,.12,5)) for u,qq in q];m=[pale*_s((qq-.25)/.2)*(1.-_s((qq-.85)/.15))*cloud(u,qq+y,.10,8)*1.4 for u,qq in q]
                    quad(f,'PeelWood',[P(u,v,qq) for u,qq in q],[rgba(*mixc((kk,.94*kk,.86*kk),(1.,.96,.88),mm)) for kk,mm in zip(k,m)],want,[(u/.48+pu,qq/1.81+pv) for u,qq in q])
        ring=[(-w/2,0.),(w/2,0.),(w/2,h),(-w/2,h)]
        for (u0,q0),(u1,q1) in zip(ring,ring[1:]+ring[:1]):
            m=P((u0+u1)/2,th/2,(q0+q1)/2);cen=P(0,th/2,h/2);quad(f,'PeelWood',[P(u0,0,q0),P(u1,0,q1),P(u1,th,q1),P(u0,th,q0)],rgba(.50,.44,.38),minus(m,cen),[(u0/.48,q0/1.81),(u1/.48,q1/1.81),(u1/.48+.04,q1/1.81),(u0/.48+.04,q0/1.81)])


# ------------------------------------------------------------- 3.11 materials
def weave(p,R,h,rounds,stakes,strand,stake,tone,seed,z=0.,mat='MeseReed',per=2,dark=.45):
    """A wall of basketwork woven in one long spiral: with an odd number of
    stakes the rod passes in front of a stake in one round and behind it in the
    next. R(t): radius at height share t."""
    assert stakes%2
    pick=random.Random(seedfor('MeseWeave'+seed));amp=.92*(strand+stake)
    for i in range(stakes):
        a=tau*i/stakes+pick.gauss(0,.012);t=np.linspace(0,1,6);r=np.array([R(v) for v in t]);k=pick.uniform(*tone)
        tube(p,mat,np.stack([r*np.cos(a),r*np.sin(a),z+h*t],-1),stake,k*(.62+.38*t),5,caps=False)
    m=rounds*stakes*per;th=tau*np.arange(m+1)/(stakes*per);t=np.arange(m+1)/m;pitch=1./rounds
    r=np.array([R(v) for v in t])+amp*np.cos(.5*stakes*th);zz=z+h*(.5*pitch+t*(1.-pitch))+.10*strand*np.sin(3.1*th)
    # A new rod every couple of rounds, each with its own colour.
    cuts=[0]
    while cuts[-1]<m:cuts.append(cuts[-1]+int(pick.uniform(1.2,3.1)*stakes*per))
    tone_=np.zeros(m+1)
    for a,b in zip(cuts,cuts[1:]):tone_[a:b]=pick.uniform(*tone)
    tone_[-1]=tone_[-2];shade_=tone_*(dark+(1.-dark)*_sm(t/.35))*(1.-.10*np.cos(.5*stakes*th))
    tube(p,mat,np.stack([r*np.cos(th),r*np.sin(th),zz],-1),strand,shade_,5)
def twist(p,mat,r,z,thick,turns,n,tone,strands=3,x=0.,y=0.):
    """A ring of rods laid round each other: a basket's border or foot."""
    t=tau*np.arange(n)/n
    for j in range(strands):
        w=turns*t+tau*j/strands;q=r+thick*np.cos(w);tube(p,mat,np.stack([x+q*np.cos(t),y+q*np.sin(t),z+thick*np.sin(w)],-1),.86*thick,tone*(1.-.12*np.cos(w-pi/2))*(.94+.06*j),6,True)
def basket_meshes():
    """Willow baskets for this shop, footprint and height of the shared
    ReedBasket (radius .265, height .287): empty, and filled with wheat; and the
    shallow tray for the rolls on the front table."""
    for i in range(2):
        p=Frame(Piece('MeseBasket'+str(i),df=False));R=lambda t:.163+.082*sin(t*pi/2)
        weave(p,R,.262,19,27,.0058,.0050,(.62,.95),'Basket%d'%i,.008)
        p.lathe('MeseReed',0,0,.0,[(.004,0.),(.004,.166),(.014,.170),(.017,.160),(.017,0.)],40,c=.22)
        twist(p,'MeseReed',.169,.0085,.0056,17,102,.62);twist(p,'MeseReed',.2475,.2765,.0070,23,138,.92)
        if i:heap(p,0,0,.196,.165,.062,'Basket','MeseWheat',lip=R((.196-.008)/.262)-.0118)
        p.mesh.save(False)
    p=Frame(Piece('MeseTray',df=False));R=lambda t:.213+.035*sin(t*pi/2)
    weave(p,R,.062,6,35,.0046,.0040,(.62,.95),'Tray',.005);woven_floor(p,.055,.2095,.0170,23,20,.0031,.0026,'Tray')
    p.lathe('MeseReed',0,0,0,[(.0008,0.),(.0008,.212),(.010,.216),(.0112,.2125),(.0014,.2085),(.0014,0.)],44,c=.24)
    twist(p,'MeseReed',.217,.0070,.0042,22,132,.62);twist(p,'MeseReed',.250,.0705,.0056,27,162,.92);p.mesh.save(False)
    # The two baskets on top of the rack by the window stand in the sun: a square
    # of sacking lies in them, for light through open weave ends as crawling
    # grain on the floor before the oven.
    p=Frame(Piece('MeseBasketLined',df=False));R=lambda t:.163+.082*sin(t*pi/2)
    weave(p,R,.262,19,27,.0058,.0050,(.62,.95),'BasketLined',.008)
    p.lathe('MeseReed',0,0,.0,[(.004,0.),(.004,.166),(.014,.170),(.017,.160),(.017,0.)],40,c=.22)
    twist(p,'MeseReed',.169,.0085,.0056,17,102,.62);twist(p,'MeseReed',.2475,.2765,.0070,23,138,.92)
    lining(p,R,'BasketLined');p.mesh.save(False)
def woven_floor(p,r0,r1,top,spokes,rounds,strand,stick,seed,mat='MeseReed'):
    """The round bottom of a basket: rods laid in one spiral over and under an odd
    number of spokes, the highest of them at the height `top`."""
    pick=random.Random(seedfor('MeseFloor'+seed));amp=.92*(strand+stick);mid=top-amp-strand
    for i in range(spokes):
        a=tau*i/spokes+pick.gauss(0,.01);t=np.linspace(.45*r0,r1+.004,5);tube(p,mat,np.stack([t*cos(a),t*sin(a),mid+0*t],-1),stick,pick.uniform(.55,.80),5,caps=False)
    m=rounds*spokes*2;th=tau*np.arange(m+1)/(2*spokes);t=np.arange(m+1)/m;r=r0+(r1-r0)*t+.12*strand*np.sin(2.7*th);cuts=[0];v=np.zeros(m+1)
    while cuts[-1]<m:cuts.append(cuts[-1]+int(pick.uniform(.7,2.2)*spokes*2))
    for a,b in zip(cuts,cuts[1:]):v[a:b]=pick.uniform(.58,.90)
    v[-1]=v[-2];c=np.cos(.5*spokes*th);v=v*(1.+.12*c)*(1.-.22*np.exp(-((r1-r)/.012)**2))
    tube(p,mat,np.stack([r*np.cos(th),r*np.sin(th),mid+amp*c],-1),strand,v,5)
def lining(p,R,seed,h=.262,z0=.008,mat='MeseSackcloth'):
    """A square of sacking laid into a basket: a closed bowl inside the weave, over
    the border and down outside, its four corners hanging lowest."""
    pick=random.Random(seedfor('MeseLining'+seed));n=132;a=tau*np.arange(n)/n;turn=pick.uniform(0,90)
    pleats=[(radians(turn+90.*k+pick.gauss(0.,15.)),pick.uniform(.045,.10),pick.uniform(.5,1.)) for k in range(4) for j in range(4)]+[(pick.uniform(0,tau),pick.uniform(.05,.09),pick.uniform(.25,.6)) for j in range(6)]
    crease=np.minimum(1.2,sum(k*np.exp(-(np.angle(np.exp(1j*(a-c)))/w)**2) for c,w,k in pleats))
    away=np.abs(((np.degrees(a)-turn)%90.)-45.)/45.;hang=.024+.076*np.clip(away,0,1)**1.7+.004*np.sin(7*a+1.)
    path=[(0.,.0215),(.075,.0215),(.128,.0225),(.148,.0300)]+[(R(t)-.0205,z0+h*t) for t in (.13,.26,.40,.55,.70,.84,.95)]+[(.2295,.2770),(.2345,.2872),(.2420,.2930),(.2500,.2934),(.2582,.2890),(.2636,.2795)]
    q=PchipInterpolator(np.arange(len(path)),path,axis=0)(np.linspace(0,len(path)-1,3*(len(path)-1)+1));k=len(q);rows=[]
    for i,(r,z) in enumerate(q):
        u=_sm((r-.10)/.06)*(1.-.75*_sm((z-.265)/.02));rows.append(np.stack([(r-.0085*u*crease)*np.cos(a),(r-.0085*u*crease)*np.sin(a),z+.0016*np.sin(5*a+2.)*_sm(r/.06)*(z<.06)+.0022*crease*_sm((z-.275)/.012)],-1))
    for j in range(1,9):
        e=j/8.;r=.2640+e*(.0030*(1.+np.sin(9*a+2.))+.0065*crease);rows.append(np.stack([r*np.cos(a),r*np.sin(a),.2795+.0022*crease*(1.-e)-hang*e],-1))
    G=np.array(rows);N=smooth(G,True);want=np.zeros_like(G);want[:k-9]=-G[:k-9]*[1.,1.,0.]+[0.,0.,.12];want[k-9:k,:,2]=1.;want[k:,:,:2]=G[k:,:,:2]
    if np.sum(N*want)<0:N=-N
    N[0]=(0.,0.,1.);z=G[...,2];v=np.concatenate([(.90*(.30+.70*_sm((z[:k]-.01)/.26))),.90-.05*np.sin(9*a+2.)[None]*np.linspace(.1,1.,8)[:,None]])*(1.-.16*crease*_sm((np.hypot(G[...,0],G[...,1])-.12)/.06)*np.r_[np.ones(k),-.3*np.ones(8)][:,None])
    L=np.concatenate([[0.],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2).mean(1))])
    lay(p,mat,G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*6.,L[:,None]/.256),-1),dye(np.stack([v,.985*v,.95*v],-1)),wrap=True,toward=want,N=N)
    tube(p,mat,G[-1],.0017,.80,5,True)
OIL=(.44,.31,.21)
def worn(w,d,front=.5,back=.35,stains=(),wet=(),salt=0.):
    """Use of a table top as shader factors over (x, y) from its middle: hands
    have darkened the long edges, fat has soaked in here and there, vessels have
    left wet rings. front is the +y edge, back the -y edge."""
    def tint(x,y):
        n=cloud(x+salt,y,.16,1);m=cloud(x+salt,y+7.,.05,2);k=.94-.13*n-.06*m
        c=(k,.985*k,.96*k)
        e=max(front*exp(-((d/2-y)/.030)**2),back*exp(-((d/2+y)/.030)**2),.40*exp(-((w/2-abs(x))/.035)**2))*(.70+.6*n)
        for u,v,r,s in stains:e=max(e,s*exp(-(((x-u)**2+(y-v)**2)/(r*r)))*(.6+.8*m))
        c=mixc(c,OIL,min(1.,e))
        for u,v,r in wet:
            q=hypot(x-u,y-v);s=max(.78*exp(-((q-r)/.014)**2),.45*_s((r+.05-q)/.07),.30*_s((r+.16-q)/.12)*_s((m-.35)/.2));c=tuple(p*(1.-s*k_) for p,k_ in zip(c,(.60,.64,.68)))
        return c
    return tint
def bench(p,q,x,y,a=0,w=1.86,d=.762,h=.824,mat='Pine',tint=None,shelf=None,span=None):
    """workshops.stallbench for this shop. The shared helper still runs: its art
    goes to a sink (same draws), its collision to the real frame. The trestle
    here has pegged joints and no iron shoes, the top two or three wide worn
    boards exactly at h. shelf: a floor of loose boards on the lower rails, its
    top at this height, for baskets. span: (from, to) of the art along x where
    it is shorter than w."""
    stallbench(sink(p),q,x,y,a,w,d,h,mat);f=own(p,'MeseBench%d%d'%(round(x*100),round(y*100))).sub(x,y,0.,a);rng=f.rng
    x0,x1=span or (-w/2,w/2);cx=.5*(x0+x1);L=x1-x0;low=.154 if shelf is None else shelf-.022-.066
    for i,j in product((-1,1),repeat=2):
        u,v=cx+i*(L*.5-.115),j*(d*.5-.089)
        f.box('MeseOak',u,v,.0,.100,.100,h-.054,.011,c=rng.uniform(.46,.56),grain=3,offset=True,chip=.7)
        f.beam('MeseOak',(u-.02*i,v,h*.55),(u-.24*i,v,h-.09),.042,.052,.46)
        for z in (low+.033,h-.112):f.rod('MeseOak',(u,v+j*.044,z),(u,v+j*.060,z),.0095,c=.36,n=8)
    for s in (-1,1):
        f.box('MeseOak',cx,s*(d*.5-.093),h-.174,L-.104,.060,.122,.009,c=.50,grain=1,offset=True);f.box('MeseOak',cx+s*(L*.5-.106),0,low,.058,d-.178,.066,.008,c=.46,grain=2,offset=True)
    f.box('MeseOak',cx,0,low+.008,L-.05,.052,.050,.006,c=.45,grain=1,offset=True)
    if shelf is not None:
        for y0,y1 in ((-d/2+.143,-.004),(.004,d/2-.143)):plank(f,'MeseOak',cx-L/2+.075,cx+L/2-.075,y0,y1,shelf,.022,lambda u,v:(.62,.58,.52),rng,b=.004,step=.10,dents=3)
    n=2 if d<.65 else 3;ys=[-d/2]+[-d/2+d*(k+rng.uniform(-.09,.09))/n for k in range(1,n)]+[d/2]
    tint=tint or worn(w,d,salt=x)
    for y0,y1 in zip(ys,ys[1:]):
        k=rng.uniform(.90,1.);plank(f,'MeseWornTop',x0,x1,y0+.0015,y1-.0015,h,.054,lambda u,v,k=k:tuple(k*c for c in tint(u,v)),rng,b=.009,dents=int(4*L))
    return p.sub(x,y,0.,a).sub(z=h)
def rack_joints(p,w):
    """Bread racks: pegs through the shelf rails' tenons and short braces at the
    back in place of iron shoes, bronze bands and long crossed braces."""
    for s,j in product((-1,1),repeat=2):
        u=s*(w*.5-.085)
        for z in (.178,.579,.980,1.381,1.782):p.rod('Pine',(u-.0530,j*.300,z-.074),(u+.0530,j*.300,z-.074),.0105,c=.50,n=8)
    for s in (-1,1):
        u=s*(w*.5-.085)
        p.beam('Cedar',(u,-.262,1.455),(u-s*.30,-.262,1.738),.048,.042,.56);p.beam('Cedar',(u,-.262,.52),(u-s*.32,-.262,.150),.048,.042,.52)
def split_billet(f,x,y,z,length,r,theta,roll,rng,wedge=1.75):
    """A split piece of a log: bark on the round side, two riven faces that meet
    near the heart, torn along the grain, ends cut with the axe from two sides.
    roll (degrees) turns its section; it lies on z with its lowest edge."""
    g=f.sub(x,y,z,theta);k=rng.uniform(.86,1.);m=9;L=length;q=rng.randrange(4);cen=(.25+.5*(q%2),.25+.5*(q//2));ph=[rng.uniform(0,tau) for _ in range(4)]
    # Section in (y, z): heart at the origin, one face along +y, the bark from there round to `wedge`.
    # The grain runs on along the piece: ridges and one torn step on the riven faces, which also wind a little.
    rows=[];nx,w=14,5;t0,u0=rng.uniform(.30,.70),rng.uniform(.35,.65)
    for i in range(nx+1):
        t=i/nx;ax=np.linspace(0.,wedge*(1.+.07*sin(2.3*t+ph[1])),m);s=r*(1.-.05*t+.03*sin(4*t+ph[0]));bark=np.stack([s*np.cos(ax)*(1.+.03*np.sin(5*ax+ph[1]+2*t)),s*np.sin(ax)*(1.+.03*np.sin(4*ax+ph[2]))],-1)
        h=np.array([.007*sin(5*t+ph[3]),.004*(1.+sin(4*t+ph[2]))]);u=np.linspace(0,1,w+2)[1:-1,None]
        tear=lambda q,e:np.array([[(cloud(5.*v+3.*ph[e],2.2*L*t/.34+ph[e],1.,e)-.5+.35*(cloud(13.*v+ph[e],5.*L*t/.34,1.,e+4)-.5))*min(1.,5.*v*(1.-v))] for v in q[:,0]])
        f0=h*(1-u)+bark[0]*u+tear(u,0)*[0.,.0045];n1=np.array([-sin(ax[-1]),cos(ax[-1])]);f1=bark[-1]*(1-u)+h*u+(.0085*tear(u,1)-.0032*_sm((t-t0)/.05)*_sm((u-u0)/.15)*(1.-_sm((u-.88)/.12)))*n1
        f0[:,1]=np.maximum(0.,f0[:,1]);h[1]=0.              # the piece lies on the edges of its first face
        rows.append(np.vstack([[h],f0,bark,f1]))
    S=np.array(rows);H0=S.copy()                             # (nx+1, points, 2)
    c_,s_=cos(radians(roll)),sin(radians(roll));S=np.stack([S[...,0]*c_-S[...,1]*s_,S[...,0]*s_+S[...,1]*c_],-1)
    S=S-[S[...,0].mean(),0.]-np.stack([0*S[:,:1,0],S[...,1].min(1,keepdims=True)],-1)
    # Each end: a ridge through the middle, from which two facets fall away.
    cuts=[(rng.uniform(-.7,.7)+rng.choice((0.,pi)),rng.uniform(.50,.95),rng.uniform(.10,.40)) for _ in range(2)];mean=[S[i].mean(0) for i in (0,-1)]
    def cut(e,q):
        d,a_,b_=cuts[e];v=(q-mean[e])@np.array([cos(d),sin(d)]);return a_*np.maximum(0.,v)+b_*np.maximum(0.,-v)
    q0,q1=-.5*L+cut(0,S[0]),.5*L-cut(1,S[-1]);X=q0[None]+(q1-q0)[None]*np.linspace(0,1,nx+1)[:,None]
    G=np.stack([X,S[...,0],S[...,1]],-1);n=S.shape[1];a0,a1=w+1,w+m
    def skin(ids,mat,tone,uv):
        H=G[:,ids];N=smooth(H);mid=G.mean(1,keepdims=True)
        if np.sum(N*(H-mid))<0:N=-N
        lay(g,mat,H,uv(H,ids),dye(tone),toward=H-mid,N=N)
    ids=list(range(a0,a1+1));skin(ids,'MeseLogBark',np.full((nx+1,len(ids)),.80*k),lambda H,i:np.stack(np.broadcast_arrays(np.linspace(0,wedge*r,len(i))[None,:]/.79+ph[0],H[...,0]/.9),-1))
    for ids in (list(range(0,a0+1)),list(range(a1,n))+[0]):
        # Hollows of the torn face are darker, its ridges catch the light.
        e=np.linspace(0,1,len(ids));H=S[:,ids];chord=H[:,:1]*(1.-e)[None,:,None]+H[:,-1:]*e[None,:,None];away=H-chord;out_=chord-S.mean(1,keepdims=True)
        v=k*np.clip(.86+22.*np.sum(away*out_/np.maximum(1e-6,np.linalg.norm(out_,axis=2,keepdims=True)),2),.58,1.);skin(ids,'PeelWood',np.stack([v,.95*v,.86*v],-1),lambda H,i:np.stack(np.broadcast_arrays(np.linspace(0,r,len(i))[None,:]/.48+ph[1],H[...,0]/1.81+ph[2]),-1))
    for i,s,e in ((0,-1.,0),(-1,1.,1)):
        ring=[tuple(v) for v in G[i]];uv=[(cen[0]+.215*(v[0]-H0[i][0][0])/r,cen[1]+.215*(v[1]-H0[i][0][1])/r) for v in H0[i]]
        mid=(s*.5*L,*mean[e]);muv=tuple(np.mean(uv,0));d=cuts[e][0]
        for j in range(n):
            l=(j+1)%n;v=(.5*(ring[j][1]+ring[l][1])-mid[1])*cos(d)+(.5*(ring[j][2]+ring[l][2])-mid[2])*sin(d);v=k*(.66 if v>0. else .84)
            quad(g,'MeseEndGrain',[mid,ring[j],ring[l]],rgba(v,.95*v,.87*v),(s,0.,0.),[muv,uv[j],uv[l]])
def chopping_block(a,u,v):
    """The block keeps its place, footprint and height; bark and end grain are
    real, the top is hollowed and scored, and split wood lies on it."""
    f=own(a,'MeseBlock').sub(u,v,.0005,19.);rng=f.rng;n=72
    prof=np.array([(0,.318),(.020,.316),(.052,.302),(.130,.287),(.237,.278),(.360,.284),(.470,.293),(.520,.291),(.540,.286),(.5475,.279)]);q=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,28))
    a_=tau*np.arange(n)/n;ridge=np.array([[cloud(1.9*cos(t)+4.,z*1.1+1.9*sin(t),.13,1)-.5 for t in a_] for z,_ in q])
    R=q[:,1][:,None]*(1.+.014*np.sin(3*a_+.8)+.010*np.sin(5*a_+2.)+.030*np.exp(-q[:,0]/.05)[:,None]*np.sin(6*a_+1.))+.013*ridge
    G=np.stack([R*np.cos(a_),R*np.sin(a_),np.repeat(q[:,0][:,None],n,1)],-1);N=smooth(G,True);want=np.stack([np.cos(a_),np.sin(a_),0*a_],-1)[None]
    if np.sum(N*want)<0:N=-N
    k=(.86+.5*ridge)*(.55+.45*_sm(q[:,0]/.10))[:,None];T=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*2.,q[:,0][:,None]/.9),-1)
    lay(f,'MeseLogBark',G,T,dye(np.stack([k,.96*k,.90*k],-1)),wrap=True,toward=np.broadcast_to(want,G.shape),N=N)
    s=np.linspace(0,1,9)[:,None];D=R[-1]*s;z=.5475+.0015*(1.-s**8)-.0055*np.exp(-((D*np.cos(a_)-.05)**2+(D*np.sin(a_)+.02)**2)/.016)
    G=np.stack([D*np.cos(a_),D*np.sin(a_),z+0*D],-1);T=np.concatenate([G,G[:,:1]],1)[...,:2]/.64+.5;k=.96-.10*s**4+0*D
    N=smooth(G,True);N[0]=(0,0,1.);lay(f,'MeseBlockTop',G,T,dye(np.stack([k,.97*k,.92*k],-1)),wrap=True,toward=(0.,0.,1.),N=N)
    top=.5480
    for x,y,ln,r,th,roll,w in ((-.015,-.132,.380,.068,8.,0.,1.55),(.028,-.012,.340,.070,-5.,-128.,1.45),(-.012,.121,.310,.058,11.,196.,2.3)):split_billet(f,x,y,top,ln,r,th,roll,rng,w)


# --------------------------------------------------------------- 3.12 milling
def _outline(seed,r,n=108):
    """A stone's worn round: angles, radii, chips on the face's arris, two offsets."""
    rng=random.Random(seedfor(seed));sx,sy=rng.uniform(0,9),rng.uniform(0,9)
    a=tau*np.arange(n)/n;out=np.minimum(r,r*(1.+.007*np.sin(3*a+sx)+.005*np.sin(7*a+sy)));chip=np.zeros(n)
    for _ in range(6):chip+=rng.uniform(.004,.016)*np.exp(-(np.angle(np.exp(1j*(a-rng.uniform(0,tau))))/rng.uniform(.04,.10))**2)
    return a,out,chip,sx,sy
def _inner(eye,notch):return max(eye*1.35,eye+notch[0]+.018 if notch else 0.)     # to here the face is level
def _level(R,r,th,inner):
    """Height of the worn grinding face above the back at the radius R."""
    return th-.045*th*(1.-np.clip((R-inner)/(r-inner),0,1)**2.2)
def quern(f,O,ax,up,side,r,th,eye,seed,notch=None,turn=0.,tint=(1.,.98,.94)):
    """A round limestone millstone. O: middle of its back; ax out of its grinding
    face, up and side in it. The face is pecked all over, worn a little hollow,
    smoother and lighter towards the rim. notch (length, width, depth): the two
    seats for the iron bar (rynd) that drove an upper stone, running out from the
    eye and wider at their ends."""
    from mese_shell import _pieces
    from shapely.affinity import rotate
    O,ax,up,side=(np.asarray(v,'f8') for v in (O,ax,up,side));a_,out,chip,sx,sy=_outline(seed,r);n=len(a_)
    P=lambda R,A,w:O+up*(R*np.sin(A))[...,None]+side*(R*np.cos(A))[...,None]+ax*np.asarray(w)[...,None]
    mott=lambda x,y,sg:cloud(x+sx+9.,y+sy+sg+9.,.16,2)-.5
    lit=lambda tone:dye(np.clip(np.stack([tone*k for k in tint],-1),0,1))
    meal=lambda x,y:.34*_s((cloud(x+sx,y+sy,.075,6)-.40)/.35)*(1.-_s((hypot(x,y)-.55*r)/(.35*r)))        # rubbed into the face
    inner=_inner(eye,notch);w0=_level(0.,r,th,inner)
    def face(sg,s0,s1,mat,m):
        s=np.linspace(s0,s1,m+1)[:,None];R=s*(out-.012-chip*(sg>0));A=np.broadcast_to(a_,R.shape)
        t=(R-inner)/(r-inner);w=_level(R,r,th,inner) if sg>0 else 0.*R
        tone=.68+.16*np.array([[mott(x*cos(b),x*sin(b),sg) for x,b in zip(row,a_)] for row in R])
        if sg>0:tone=tone*(.94+.16*_sm((t-.35)/.45))
        G=P(R,A,w);N=smooth(G,True);want=np.broadcast_to(sg*ax,G.shape)
        if np.sum(N*want)<0:N=-N
        T=np.stack([R*np.cos(A)/.5+sx,R*np.sin(A)/.5+sy],-1);C=np.stack([tone*k for k in tint],-1)
        if sg>0:e=np.array([[meal(x*cos(b),x*sin(b)) for x,b in zip(row,a_)] for row in R])[...,None];C=C*(1.-e)+np.array([.93,.90,.84])*e
        C=C*(1.-.42*np.exp(-np.maximum(0.,G[...,2])/.045))[...,None]                       # dirt from the floor
        lay(f,mat,G,np.concatenate([T,T[:,:1]],1),dye(np.clip(C,0,1)),wrap=True,toward=want,N=N)
    face(-1.,eye/(r-.012),1.,'MeseMillStone',5)
    # Grinding face from the level middle out: pecked, then worn smooth.
    s0=inner/(r-.012);s1=s0+(1.-s0)*.52
    ring=lambda R,k:Polygon([(R*cos(tau*i/k),R*sin(tau*i/k)) for i in range(k)])
    at=lambda x_,y_,w:tuple(O+up*y_+side*x_+ax*w)
    face(1.,s0,s1,'MeseMillStone',5);face(1.,s1,1.,'MeseMillWorn',6)
    hole=ring(eye,n);cut=hole
    if notch:
        ln,wd,dp=notch;arm=Polygon([(0.,-.44*wd),(eye+ln-.012,-.50*wd),(eye+ln,-.62*wd),(eye+ln,.62*wd),(eye+ln-.012,.50*wd),(0.,.44*wd)])
        slot=rotate(arm,turn,origin=(0,0)).union(rotate(arm,turn+180.,origin=(0,0)));cut=hole.union(slot)
    def flat(poly,w,tone):
        for g in getattr(poly,'geoms',[poly]):
            for q in _pieces(g,.04):quad(f,'MeseMillStone',[at(*v,w) for v in q],[rgba(*mixc(tuple((tone+.16*mott(*v,1.))*k for k in tint),(.93,.90,.84),meal(*v))) for v in q],tuple(ax),[(v[0]/.5+sx,v[1]/.5+sy) for v in q])
    # (a ring has a hole in it, which the triangulation does not know: two halves)
    disc_=Polygon([tuple(v) for v in np.stack([s0*(out-.012-chip)*np.cos(a_),s0*(out-.012-chip)*np.sin(a_)],-1)]).difference(cut)
    for h in (cell_(-9,-9,0,9),cell_(0,-9,9,9)):flat(disc_.intersection(h),w0,.64)
    if notch:flat(slot.difference(hole),w0-dp,.44)
    c=list(cut.exterior.coords);dp=notch[2] if notch else 0.
    for (x0,y0),(x1,y1) in zip(c,c[1:]) if notch else ():
        nx,ny=y1-y0,-(x1-x0);l=hypot(nx,ny)
        if l<1e-9:continue
        s=1. if cut.contains(Point((x0+x1)/2+nx/l*1e-4,(y0+y1)/2+ny/l*1e-4)) else -1.
        quad(f,'MeseMillStone',[at(x0,y0,w0-dp),at(x1,y1,w0-dp),at(x1,y1,w0),at(x0,y0,w0)],rgba(*(.48*k for k in tint)),tuple(s*(side*nx+up*ny)),[(x0/.5+y0/.5,0.),(x1/.5+y1/.5,0.),(x1/.5+y1/.5,.05),(x0/.5+y0/.5,.05)])
    G=P(np.full((2,n),eye),np.broadcast_to(a_,(2,n)),np.array([[0.],[float(w0)-dp]])+np.zeros((2,n)));N=-(P(np.full((2,n),1.),np.broadcast_to(a_,(2,n)),np.zeros((2,n)))-O)
    lay(f,'MeseMillStone',G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*.5,np.array([[0.],[th/.5]])),-1),lit(np.full((2,n),.32)),wrap=True,toward=N,N=N)
    # Rim: tooled, its arrises rounded, darker where it stands on the floor.
    rows=[(0.,.012),(.004,.003),(.014,0.),(th*.5,0.),(th-.016,0.),(th-.005,.003),(th,.012)]
    R=np.array([out-d-(chip if w>=th*.8 else 0.) for w,d in rows]);A=np.broadcast_to(a_,R.shape);W=np.array([w for w,d in rows])[:,None]+0*R;G=P(R,A,W)
    want=P(R+1.,A,W)-G;N=smooth(G,True)
    if np.sum(N*want)<0:N=-N
    k=.64-.18*np.exp(-np.maximum(0.,G[...,2])/.05)+.05*np.sin(23*A);T=np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*max(1,round(tau*r/.5)),np.array([w for w,d in rows])[:,None]/.5),-1)
    lay(f,'MeseMillStone',G,T,lit(k),wrap=True,toward=want,N=N)
def millstones(a):
    """Static signs that this baker grinds his own grain: a large flat
    upper stone, as an animal would turn it, leaning on the dado under the front
    window (that bakers' animals turned mills is A, the stone's size D); against
    it a limestone stone of hand-mill size, its fellow flat under the bench: nine
    such stones, 40 to 47 cm across, lay in the bakery excavated at Kherson."""
    side=np.array([0.,1.,0.])
    def axes(t):return np.array([cos(t),0.,sin(t)]),np.array([-sin(t),0.,cos(t)])
    def back(seed,r,ax,up):
        """The back's arris from the middle of the back: what touches floor and wall."""
        a_,out,*_=_outline(seed,r);return np.concatenate([up*((out-d)*np.sin(a_))[:,None]+side*((out-d)*np.cos(a_))[:,None]+ax*w for w,d in ((.004,.003),(.014,0.))])
    y,r,th,t=STONE;t=radians(t);ax,up=axes(t);f=own(a,'MeseMillstone');notch=(.115,.036,.021);eye=.052
    q=back('MeseMillstone',r,ax,up);O=np.array([-4.9705+.0008-q[:,0].min(),y,.0004-q[:,2].min()])
    quern(f,O,ax,up,side,r,th,eye,'MeseMillstone',notch,68.,(1.,.975,.93))
    # Two wedges under the rim, one on either side of the point it stands on.
    # each pushed in until it touches (rim: the stone's round, a_ about its middle).
    a_,out,*_=_outline('MeseMillstone',r,720);rim=np.concatenate([O+up*(out*np.sin(a_))[:,None]+side*(out*np.cos(a_))[:,None]+ax*k for k in np.linspace(.014,th-.016,24)])
    u=.19;xb=O[0]+r*sin(t)+.42*th*cos(t);w=.036;half=.075;rise=.62
    for s in (-1,1):
        q=rim-[xb,y+s*u,0.];q=q[(np.abs(q[:,0])<w)&(np.abs(q[:,1])<half)&(q[:,2]<.2)];mid=float((q[:,2]-s*rise*q[:,1]).min())+.0008
        lo,hi=max(.003,mid-rise*half),mid+rise*half;g=f.sub(xb,y+s*u)
        P=[(-w,-half,0.),(w,-half,0.),(w,half,0.),(-w,half,0.)];Z=[lo,lo,hi,hi] if s>0 else [hi,hi,lo,lo];hexa(g,'MeseOak',P+[(p_[0],p_[1],z_) for p_,z_ in zip(P,Z)],rgba(.60,.54,.46))
    # The small stone: moved along until its back's arris touches the large one's face.
    y2,r2,th2,t2=QUERN;t2=radians(t2);ax2,up2=axes(t2);q=back('MeseQuern0',r2,ax2,up2);O2=np.array([O[0]+.15,y2,.0004-q[:,2].min()])
    for _ in range(6):
        v=q+O2-O;R=np.hypot(v@up,v@side);on=R<r-.02;need=(_level(R,r,th,_inner(eye,notch))+.0006-v@ax)/ax[0];O2[0]+=need[on].max()
    quern(own(a,'MeseQuern0'),O2,ax2,up2,side,r2,th2,.035,'MeseQuern0',(.062,.032,.018),-22.,(1.,.95,.86))
    x3,y3,r3,th3=BEDSTONE;quern(own(a,'MeseQuern1'),(x3,y3,.0004),(0.,0.,1.),(0.,1.,0.),(1.,0.,0.),r3,th3,.033,'MeseQuern1',None,0.,(.98,.94,.86))
def grain_sack_mesh():
    """An open hemp sack with its mouth rolled down, wheat almost to the brim and
    a small turned measure sunk in it (wooden measures for grain: Price Edict 15,
    C). No stitching: stitched sacks are a clue of the story."""
    p=Frame(Piece('MeseGrainSack',df=False));pick=random.Random(seedfor('MeseGrainSack'));ph=[pick.uniform(0,tau) for _ in range(7)];n=96
    prof=[(0.,0.),(0.,.12),(.006,.205),(.030,.246),(.085,.272),(.170,.282),(.280,.274),(.390,.262),(.480,.256),(.545,.252),(.590,.250),(.612,.257),(.618,.268),(.606,.279),(.570,.285),(.530,.286),(.512,.281),(.508,.272)]
    q=PchipInterpolator(np.arange(len(prof)),prof,axis=0)(np.linspace(0,len(prof)-1,70));a=tau*np.arange(n)/n
    # roll: 1 on the cuff outside, growing towards it on the wall within.
    z,r=q[:,0][:,None],q[:,1][:,None];belly=np.exp(-((z-.15)/.13)**2);top=int(np.argmax(q[:,0]));within=(np.arange(len(q))<=top)[:,None];roll=np.where(within,_sm((z-.50)/.115),_sm((z-.49)/.03))
    fold=.010*np.sin(5*a+ph[0]+3*z)+.006*np.sin(9*a-7*z+ph[1])+.0045*np.sin(17*a+ph[2]+9*z)*_sm((z-.25)/.2)+.0095*belly*np.sin(46*z+2.3*np.sin(3*a+ph[3])+1.2*np.sin(2*a))
    k=np.clip(r/.2,0,1);R=r+fold*k*(1.-.45*roll);sag=.014*np.sin(2*a+ph[4])+.007*np.sin(5*a+ph[5])
    G=np.stack([R*np.cos(a),.94*R*np.sin(a),np.maximum(0.,z+sag*_sm((z-.30)/.25)-.022*roll*(.5+.5*np.sin(7*a+ph[6])))],-1);N=smooth(G,True);want=np.stack([np.cos(a),np.sin(a),0*a],-1)[None]
    if np.sum(N[6:40]*want)<0:N=-N
    N[0]=(0,0,-1.);hollow=np.clip(-fold/.016,0,1)*k
    tone=(.93-.30*np.exp(-z/.045)-.20*hollow-.10*roll*np.cos(14*a+ph[2]))*np.ones((1,n));edge=.553     # the wheat's height at the cloth
    # Above the wheat the wall is seen from within only (outside, the cuff hides it): dark towards the grain.
    tone=tone*np.where(within,1.-_sm((z-.508)/.02)*(.48-.48*_sm((G[...,2]-edge)/.060)),1.);L=np.concatenate([[0.],np.cumsum(np.hypot(np.diff(q[:,0]),np.diff(q[:,1])))])
    lay(p,'MeseGrainSack',G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*7.,L[:,None]/.256),-1),dye(np.stack([tone,.98*tone,.94*tone],-1)),wrap=True,toward=N,N=N)
    # The cloth is two-sided and needs no lining. Where the wheat meets it:
    wall=[]
    for j in range(n):
        i=int(np.argmax(G[:top+1,j,2]>=edge));u=(edge-G[i-1,j,2])/(G[i,j,2]-G[i-1,j,2]);wall.append(G[i-1,j]*(1.-u)+G[i,j]*u)
    mx,my,k,tilt,toward=-.018,.010,1.10,20.,30.                       # the measure: place, scale, tilt of its mouth and where to
    H=wheat(p,np.array(wall),edge,.040,'GrainSack',(mx,my,.072*k,radians(toward)))
    # Sunk so far that the lowest point of its rim stands 46 mm out of the wheat.
    s,c=sin(radians(tilt)),cos(radians(tilt));low=np.array([mx,my])+(.112*k*s+.075*k*c)*np.array(angled(toward));mz=H(*low)+.046-.112*k*c+.075*k*s
    measure(p.sub(mesh=_Turned(p.mesh,_turn(0.,radians(tilt),radians(toward)),(mx,my,mz))).sub(mx,my,mz,70.,k),tilt,toward-70.);p.mesh.save(False)
def wheat(p,W,z,h,seed,bed):
    """Wheat in a soft sack: a low mound, dug here and there, that runs out into the
    cloth. W: the cloth's inside at the height z where the wheat meets it, one
    point for each column; the last ring lies 5 mm behind the cloth, where the
    rolled cuff hides it. bed: the measure (x, y, radius, where its mouth points):
    grain is heaped against it, with the hollow it last dug before it. Returns
    the surface's height as a function of x and y."""
    rng=random.Random(seedfor('MeseWheat'+seed));ph=[rng.uniform(0,tau) for _ in range(4)];ox,oy=rng.uniform(0,9),rng.uniform(0,9);bx,by,br,to=bed
    def height(x,y,gap=1.):
        big,mid,fine=(cloud(ox+x,oy+y,s_,k_)-.5 for s_,k_ in ((.075,2),(.030,4),(.012,5)))
        u=min(1.,hypot(x-.012*cos(ph[0]),y-.012*sin(ph[0]))/.215*(1.+.22*big));v=h*(.55*(1.-u*u)**1.5+.45*(1.-_s(u)))
        d=max(0.,hypot(x-bx,y-by)-br);v+=.009*exp(-(d/.020)**2)                                     # against the measure
        e=(x-bx)*cos(to)+(y-by)*sin(to)-br-.052;g=-(x-bx)*sin(to)+(y-by)*cos(to);v-=.013*exp(-(e/.034)**2-(g/.050)**2)*(1.+.5*tanh(60.*e))
        return z+v+(.006*big+.0045*mid+.0024*fine)*(.4+.6*_s(gap/.03))+.005*exp(-(gap/.011)**2)      # a little clings to the wall
    t=np.r_[np.linspace(0.,.985,46),1.022][:,None];X,Y=t*W[:,0],t*W[:,1];gap=(1.-t)*np.hypot(W[:,0],W[:,1])
    G=np.stack([X,Y,np.array([[height(*q) for q in zip(*r_)] for r_ in zip(X,Y,np.maximum(0.,gap))])],-1);N=smooth(G,True);N[0]=(0.,0.,1.)
    d=np.maximum(0.,np.hypot(X-bx,Y-by)-br);v=(.95-.46*np.exp(-np.maximum(0.,gap)/.013)-.34*np.exp(-d/.010))*(1.+.10*np.array([[cloud(ox+q,oy+r_,.09,8)-.5 for q,r_ in zip(*k_)] for k_ in zip(X,Y)]))
    T=np.concatenate([G,G[:,:1]],1);lay(p,'MeseWheat',G,T[...,:2]/.2+T[...,2:]*[1.5,2.5],dye(np.stack([v,.99*v,.97*v],-1)),wrap=True,N=N)
    return height
def measure(g,tilt,toward):
    """A small turned measure of wood, 15 cm across and 11 cm high in its own
    frame, with two raised bands, half full. The vessel leans (tilt, in degrees,
    towards the angle `toward`); the wheat in it lies level."""
    prof=[(0,0.),(0,.0600),(.0022,.0655),(.0070,.0685),(.0180,.0695),(.0215,.0668),(.0500,.0690),(.0800,.0716),(.0835,.0744),(.0960,.0754),(.0995,.0734),(.1085,.0750),(.1120,.0736),(.1126,.0700),(.1105,.0664),(.1000,.0650),(.0750,.0628),(.0500,.0606),(.0400,.0598)]
    pot(g,'MeseTroughWood',prof,'Measure',56,c=(1.,.95,.87),deep=.045,oval=.006,turned=True,foot=.12)
    n=56;a=tau*np.arange(n)/n;t=np.r_[np.linspace(0,.96,13),1.][:,None];d=np.array(angled(toward));k=tan(radians(tilt));level=.071
    q=np.array(prof[14:])[::-1];edge=level+k*.064*(np.cos(a)*d[0]+np.sin(a)*d[1]);R=t*(np.interp(edge,q[:,0],q[:,1])+.0022);X,Y=R*np.cos(a),R*np.sin(a)
    Z=level+k*(X*d[0]+Y*d[1])+.0040*(1.-t**2)+np.array([[.0050*(cloud(q_+3.,r_+5.,.028,3)-.5)+.0024*(cloud(q_+3.,r_+5.,.011,4)-.5) for q_,r_ in zip(*k_)] for k_ in zip(X,Y)])
    G=np.stack([X,Y,Z],-1);N=smooth(G,True);N[0]=N[1].mean(0)/np.linalg.norm(N[1].mean(0));v=.95*(1.-.45*np.exp(-(1.-t)/.12))*(.42+.58*_sm((Z-.035)/.06));T=np.concatenate([G,G[:,:1]],1)
    lay(g,'MeseWheat',G,T[...,:2]/.2+.37,dye(np.stack([v,.99*v,.97*v],-1)),wrap=True,N=N)
def sack_meal(p):
    """The flour in the open flour sack (bakehouse.provisions, sack 0): a slumped
    heap that runs out to the cloth, in place of a smooth dome."""
    heap(p,.052,.012,.562,.165,.058,'FlourSack',lip=.187)
def grain(a,b):
    """The open sack of wheat beside the flour sacks. New collision: its drum,
    the primitive of the other sacks."""
    x,y,k=GRAIN;a.instance('MeseGrainSack',x,y,.0005,150.,k,38.);b.drum('Collision',x,y,0.,.263*k,.609*k,10)
def hay(a):
    """A truss of hay for the animals of the mill: pressed, tied twice with rope,
    stood on end against the wall beside the stone."""
    f=own(a,'MeseHayTruss');rng=f.rng;H=.80;t=radians(7.);x0,y0=HAY;n=60
    P=lambda x,y,z:(max(-4.9625,x0+x-z*sin(t)),y0+y,.0015+max(0.,z*cos(t)))                   # flattened where it rests on the dado
    plan=lambda b:1./(abs(cos(b)/.138)**2.8+abs(sin(b)/.164)**2.8)**(1/2.8)                     # a rounded block in plan
    tied=lambda z:1.-.30*exp(-((z-.235)/.055)**2)-.30*exp(-((z-.560)/.055)**2)+.08*_s((z-.62)/.18)
    lump=lambda q,z:.80+.34*cloud(1.4*cos(q)+2.,.45*z+1.4*sin(q),.11,3)+.10*(cloud(1.4*cos(q)+2.,z+1.4*sin(q),.05,9)-.5)
    b=tau*np.arange(n)/n;zs=np.r_[0.,np.linspace(.0,H-.03,25)[1:]];rows=[]
    for z in zs:rows.append([P(plan(q)*tied(z)*lump(q,z)*cos(q),plan(q)*tied(z)*lump(q,z)*sin(q),z) for q in b])
    G=np.array(rows);N=smooth(G,True);want=np.stack([np.cos(b),np.sin(b),0*b],-1)[None]
    if np.sum(N*want)<0:N=-N
    k=(.82-.34*np.exp(-zs/.05)-.22*np.exp(-((zs-.235)/.03)**2)-.22*np.exp(-((zs-.560)/.03)**2))[:,None]*np.ones((1,n))
    lay(f,'MeseHay',G,np.stack(np.broadcast_arrays(np.arange(n+1)[None,:]/n*3.,-zs[:,None]/.4),-1),dye(np.stack([k,k,.95*k],-1)),wrap=True,toward=np.broadcast_to(want,G.shape),N=N)
    C=np.array([G[-1],G[-1]*.45+np.mean(G[-1],0)*.55+[0,0,.035],np.repeat(np.mean(G[-1],0)[None]+[0,0,.045],n,0)]);M=smooth(C,True);M[-1]=(0,0,1.)
    lay(f,'MeseHay',C,np.concatenate([C,C[:,:1]],1)[...,:2]/.4,dye(np.full((3,n),.40)),wrap=True,toward=(0.,0.,1.),N=M if np.sum(M[...,2])>0 else -M)
    # Loose stalks and blades that stand out from the pressed body.
    for j in range(1900):
        q=rng.uniform(0,tau);z=rng.uniform(.0,H-.12);ln=rng.uniform(.12,.38);d=rng.gauss(0.,.40);c=rng.uniform(.52,1.)**1.2;green=rng.random()**1.4;pts=[];lift=rng.uniform(.0,.045);bow=rng.uniform(.0,.09)
        if j>1120:z=H-rng.uniform(.16,.03);ln=rng.uniform(.08,.20);d*=1.5;inner=sqrt(rng.random())          # the top
        else:inner=1.
        for i in range(5):
            v=i/4.;zz=min(H+.075,z+ln*v*cos(d));qq=q+ln*v*sin(d)/.16;o=((.985+lift+bow*sin(pi*v))*lump(qq,min(zz,H-.03))+(.22*v*v*rng.uniform(.3,1.) if z>.60 else 0.))*plan(qq)*tied(min(zz,H-.03))*inner
            near=min(abs(zz-.235),abs(zz-.560))
            if near<.07:o=mix(min(o,plan(qq)*tied(zz)*lump(qq,zz)*1.005),o,_s((near-.022)/.048))              # held down by the ropes
            pts.append(P(o*cos(qq),o*sin(qq),zz))
        tube(f,'MeseHay',pts,np.array([.9,1.,1.,.8,.4])*rng.uniform(.0011,.0026),tuple(np.array(mixc((1.,.95,.82),(.86,.85,.64),green))*c),3,squash=.55,caps=False)
    for z,kn in ((.235,.6),(.560,-.4)):
        for dz in (-.006,.006):
            tube(f,'Rope',[P((plan(q)*tied(z)*(.42*lump(q,z)+.60)+.001)*cos(q),(plan(q)*tied(z)*(.42*lump(q,z)+.60)+.001)*sin(q),z+dz+.004*sin(q+kn)) for q in tau*np.arange(48)/48],.0078,.92,6,True)
        q=kn;c=np.array(P((plan(q)*tied(z)+.009)*cos(q),(plan(q)*tied(z)+.009)*sin(q),z));f.round('Rope',c[0],c[1],c[2]-.015,.0145,.030,9,c=.80)
        for s in (-1,1):tube(f,'Rope',[c,c+[.012,.020*s,-.012],c+[.013,.034*s,-.050],c+[.010,.040*s,-.085]],.0052,.90,6)
def litter(a):
    """What gathers at the feet of hay and stones: stalks shed by the truss, some
    trodden towards the door, chips and crumbs of limestone under the rims. All
    of it lies flat on the flags (they end up to 5 mm below z 0)."""
    f=own(a,'MeseMillLitter');rng=f.rng;hx,hy=HAY
    for j in range(170):
        if j%4:                                    # close round the truss, thinning out
            t=rng.uniform(-1.75,1.75);d=.150+.02*rng.random()+abs(rng.gauss(0.,.070));x,y=hx+d*cos(t),hy+1.12*d*sin(t)
        else:y=rng.uniform(-2.22,-1.38);x=(-4.66 if y>-1.80 else -4.52)+abs(rng.gauss(0.,.075))      # along the stones
        ln=rng.uniform(.05,.21);w=rng.uniform(0.,tau);bend=rng.gauss(0.,.7);r=rng.uniform(.0009,.0019);pts=[];u,v=x-.5*ln*cos(w),y-.5*ln*sin(w);lift=rng.uniform(0.,.007)*(rng.random()<.5)
        for i in range(5):
            pts.append((u,v,.0004+.8*r+.0012*rng.random()+lift*(i/4.)**2));k=w+bend*(i/4.-.5);u+=ln/4.*cos(k);v+=ln/4.*sin(k)
        # None through a stone's foot or a wedge, none under the bench or far into the room.
        if any(u<-4.93 or u>-4.27 or v>-1.31 or u<-4.535 and -2.07<v<-1.83 or u<-4.675 and -2.<v<-1.41 for u,v,_ in pts):continue
        green=rng.random()**1.4;tube(f,'MeseHay',pts,np.array([.9,1.,1.,.8,.5])*r,tuple(np.array(mixc((1.,.95,.82),(.86,.85,.64),green))*rng.uniform(.55,.95)),4,squash=.6,caps=False)
    for j in range(90):
        big_=j%3==0;y=rng.uniform(-2.10,-1.40);x=(-4.655 if y>-1.76 else -4.500)+abs(rng.gauss(0.,.045))+.008;s=rng.uniform(.0022,.0065)*(1.5 if big_ else 1.);w=rng.uniform(0,pi)
        P=[]
        for z in (0.,1.):
            for u,v in ((-1,-1),(1,-1),(1,1),(-1,1)):
                u*=.5*s*rng.uniform(.7,1.5);v*=.5*s*rng.uniform(.5,1.);P.append((x+u*cos(w)-v*sin(w),y+u*sin(w)+v*cos(w),-.004 if not z else .0008+s*rng.uniform(.25,.6)))
        k=rng.uniform(.62,.88);hexa(f,'MeseMillStone',P,rgba(k,.97*k,.90*k))
def mill_collision(b):
    """New collision: one box for the leaning stone and the hay beside it."""
    x,y,w,d,h=MILL_BOX;b.box('Collision',x,y,0.,w,d,h)


# --------------------------------------------------------- 3.13 incised cross
CROSS=(1.475,.075,.0525,.018)      # centre z, half height, half width, height of the arms above the centre
def cross_patch(f,mat,x0,x1,y,z0,z1,colour,uv):
    """The street face of the right inner pier between two of its levels, laid
    again with a small cross cut 4 mm into it: strokes of 9 mm that widen at
    their ends. Same marble, same mapping: its bands run on across the face."""
    cz,h,w,up=CROSS;cx=.5*(x0+x1)-.004;s,e=.0043,.0085;k=.012
    P=[(-s,-h+k),(-e,-h),(e,-h),(s,-h+k),(s,up-s),(w-k,up-s),(w,up-e),(w,up+e),(w-k,up+s),(s,up+s),(s,h-k),(e,h),(-e,h),(-s,h-k),(-s,up+s),(-w+k,up+s),(-w,up+e),(-w,up-e),(-w+k,up-s),(-s,up-s)]
    hand=random.Random(seedfor('MeseCross'));t=radians(1.3);P=[(u+hand.uniform(-.0009,.0009),v+hand.uniform(-.0011,.0011)) for u,v in P]
    C=[(cx+u*cos(t)-v*sin(t),cz+u*sin(t)+v*cos(t)) for u,v in P];d=.004;place=lambda u,v:uv(u,-v)
    # The pier's faces have points on their arrises only, so their dirt is blended
    # straight across. The panel has points in its middle too: they take the same
    # blend, or it stands out as a lighter field.
    arris=colour
    def colour(u,y_,v):return tuple(int(round(p+(q-p)*(u-x0)/(x1-x0))) for p,q in zip(arris(x0,y_,v),arris(x1,y_,v)))
    panel(f,mat,Polygon([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],[C]),lambda u,v:colour(u,y,v),.5,lambda u,v:(u,y,v),(0.,1.,0.),place)
    dark=lambda u,v:rgba(*(.52*(c/255.)**(1/2.2) for c in colour(u,y,v)[:3]))
    sheet(f,mat,C,dark,.03,'y',y-d,1.,place)
    for (a0,b0),(a1,b1) in zip(C,C[1:]+C[:1]):
        # Walls face the hollow: the outline runs clockwise or not, so ask the polygon.
        nx,nz=b1-b0,-(a1-a0);l=hypot(nx,nz)
        if l<1e-9:continue
        inside=Polygon(C).contains(Point((a0+a1)/2+nx/l*.0004,(b0+b1)/2+nz/l*.0004));q=1. if inside else -1.
        quad(f,mat,[(a0,y,b0),(a1,y,b1),(a1,y-d,b1),(a0,y-d,b0)],rgba(*(.66*(c/255.)**(1/2.2) for c in colour((a0+a1)/2,y,(b0+b1)/2)[:3])),(q*nx,0.,q*nz),[place(a0,b0),place(a1,b1),place(a1,b1+.004),place(a0,b0+.004)])


# ----------------------------------------------------------------- assembly
def meshes():
    """Everything that is placed as an instance, before the pieces that use it."""
    weights_mesh();stone_weight_mesh();balance_mesh();steelyard_mesh();coins_mesh();vessel_meshes();basket_meshes();grain_sack_mesh()
    import mese_shop_small
    mese_shop_small.meshes()                                               # final round: two things for the shelf
def furnish(a,b):
    """Everything new in the shop, at the end of the BakeryTables piece."""
    coins(a.sub(z=COUNTER+.0005));a.instance('MeseStoneWeight',-4.075,-3.715,COUNTER+.0005,20.,1.,29.)
    a.instance('MeseSteelyard',*STEELYARD,90.,1.,32.)
    amphora_stand(a);flour_bin(a);shelf(a);pegs(a);peels(a);boards(a)
    millstones(a);hay(a);mill_collision(b);grain(a,b);litter(a)


# --------------------------------------------------------------- review views
def views():
    """MeseWares: review stops for this package. Existing routes are not
    edited. Every stop stands on open floor."""
    base=streetFrame(None).sub(*LOT)
    def gaze(name,x,y,u,v,hgt,fov=74,night=False,z=0.,wait=1.763):
        d=hypot(v-y,u-x);pitch=degrees(atan2(hgt-1.695-z,d));angle=degrees(atan2(v-y,u-x))+base.a
        return stop(name,*base.pt(x,y,z),pitch,angle,wait,True,night)+[float(fov)]
    inspection('MeseWares',[
        gaze('Wall',2.55,-1.90,5.00,-3.05,1.72,74,wait=4.),
        gaze('Scales',-3.20,-2.62,-3.80,-3.53,.98,42,wait=4.),
        gaze('Weights',-3.70,-2.88,-3.80,-3.41,.875,36,wait=3.),
        gaze('Steelyard',-3.25,-2.60,-4.96,-3.60,2.00,34,wait=3.),
        gaze('Vessels',-2.20,-5.60,-3.25,-7.30,.45,62,wait=3.),
        # The buyer walks to the window and back in 6.4 s, right through this view
        # (and he waits where a visitor stands in his way): after 5.4 to 6.4 s here
        # he is gone.
        gaze('Mill',-3.20,-1.55,-4.62,-1.98,.40,50,wait=6.),
        gaze('Chest',2.18,-4.42,4.70,-4.25,.50,48,wait=3.),
        gaze('Grain',2.85,-6.05,2.78,-7.10,.42,74,wait=3.),
        gaze('Block',-.75,-3.55,.23,-4.30,.45,56,wait=3.),
        gaze('Cross',1.95,1.25,1.65,.12,1.47,40,z=-.059,wait=3.),
        gaze('Rack',-3.22,-4.72,-4.62,-5.30,1.93,56,wait=3.),
        gaze('Night',.60,-2.30,4.70,-3.20,1.55,74,True)])
