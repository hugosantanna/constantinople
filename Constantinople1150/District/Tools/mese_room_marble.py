"""The two inner entrance pillars of the Bakery on the Mese: reused marble
that has stood in a shop door for generations (final round).

It stays Proconnesian marble, white with grey layers. Under the portico it
looked blue: a neutral white in the light of the sky. Now it has the ivory
tone of old marble, soft grey layers instead of pen lines, grease where
shoulders and hands brush past, a film of smoke at the top, dust and splashes
at the foot (observation of old marble in general, no source for this shop: D).

Each pillar has a painting of its own, unrolled round its four sides (UNROLL),
so that a layer runs on round the corners and wear can stand in its place:
the side to the middle arch, where everybody passes, is the dirtiest. The
small cross on the right pillar (package 3b) lies in a calm, clean part.
Colours are linear light. No random draw of another generator is touched.
"""
from mason import *
import cv2
SIZE=2048;TOP,TALL=2.33,2.50        # the picture runs from z 2.33 down to -0.17
HW,HD=.1985,.3145                   # half sizes of the shaft (bakehouse: .397 wide)
MAP='MeseRoomPier'                  # MeseRoomPierLA, MeseRoomPierRA; a changed painting needs a new last letter
EDITION='B'
TEX=TEXTURES
def _save(path,image):
    from finishes import writeimage
    writeimage(path,image)
def name(x):return 'MeseRoomMarble'+('R' if x>0. else 'L')
def materials():
    for side,x in (('L',-1.),('R',1.)):
        k=MAP+side+EDITION
        if not all((TEX/(k+e)).exists() for e in ('_C.png','_N.png','_M.png')):paint(k,x)
        # The factor: a little warmer than painted. Seen in the game, the street side
        # still had a trace of blue (red to blue .94; the old plain marble had 1.04).
        finish(name(x),[1.01,.98,.905],1.,0.,(4.*(HW+HD),TALL),colorMap=k+'_C',normalMap=k+'_N',armMap=k+'_M',fine=True)
def wrap(cx,cy,hw,hd):
    """For a block of the pillar: its surface point (x, y, z) to the picture.
    Along the street face from +x to -x, then the -x side, the back, the +x side."""
    T=4.*(hw+hd)
    def uv(px,py,pz):
        px-=cx;py-=cy
        if abs(py)/hd>=abs(px)/hw:s=hw-px if py>0. else 3.*hw+2.*hd+px
        else:s=2.*hw+hd-py if px<0. else 4.*hw+3.*hd+py
        return (s/T,(TOP-pz)/TALL)
    return uv
def seam(q):
    """Texture places of one face: where it crosses the end of the picture, run on."""
    lo=min(p[0] for p in q)
    return [(p[0]-1.,p[1]) if p[0]-lo>.5 else p for p in q]
def _s(t):
    t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def _lin(c):
    c=np.asarray(c,'f4')/255.
    return np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92).astype('f4')
def _enc(c):return np.where(c>.0031308,1.055*np.maximum(c,1e-9)**(1/2.4)-.055,12.92*c)
WHITE_=_lin((209,203,191));GREY=_lin((121,121,120));OLD=_lin((197,165,119));GREASE=_lin((104,82,56));MUD=_lin((98,84,66));DUST=_lin((158,144,120));SMOKE=_lin((74,68,60))
def paint(key,x):
    n=SIZE;rng=np.random.default_rng(seedfor(key));T=4.*(HW+HD);pu,pv=T/n,TALL/n
    s=((np.arange(n)+.5)*pu).astype('f4');z=(TOP-(np.arange(n)+.5)*pv).astype('f4')[:,None]
    fx=np.fft.rfftfreq(n)[None,:];fy=np.fft.fftfreq(n)[:,None]
    def nz(a,b=None):                                   # unit variance, joined at both ends; a metres along, b up
        o=np.fft.irfft2(np.fft.rfft2(rng.standard_normal((n,n),dtype='f4'))*np.exp(-2*pi*pi*((fx*a/pu)**2+(fy*(b or a)/pv)**2)),s=(n,n));return (o/o.std()).astype('f4')
    a,b=2*HW,2*HD                                       # the four sides: street, -x, back, +x
    px=np.where(s<a,HW-s,np.where(s<a+b,-HW,np.where(s<2*a+b,s-a-b-HW,HW)));py=np.where(s<a,HD,np.where(s<a+b,HD-(s-a),np.where(s<2*a+b,-HD,s-2*a-b-HD)))
    street=_s((py+.02)/.30)*np.ones_like(z)             # 1 towards the street, 0 at the back
    inner=np.where(px<=-HW+1e-6 if x>0 else px>=HW-1e-6,1.,0.).astype('f4');q=np.concatenate([inner]*3)[None];inner=cv2.GaussianBlur(q,(0,0),.012/pu)[:,n:2*n]   # the side to the middle arch
    corner=np.exp(-np.min([np.abs((s-c+T/2)%T-T/2) for c in (0.,a,a+b,2*a+b)],axis=0)/.040)[None]
    pass_=np.exp(-np.min([np.abs((s-c+T/2)%T-T/2) for c in ((a,a+b) if x>0 else (0.,2*a+b))],axis=0)/.055)[None]   # its two arrises
    broad,mid,fine_,grain=nz(.30),nz(.085),nz(.018),nz(.0022)
    # ---- the layers of the stone: planes that dip a little, so they run round the corners
    dip=rng.uniform(-.14,.14,2);t=z+dip[0]*px[None]+dip[1]*py[None]+.017*nz(.42,.30)+.0045*nz(.10,.06)+.0012*nz(.02,.012)
    def layer(size,seed):
        g=np.random.default_rng(seedfor(key+seed)).standard_normal(4096).astype('f4');step=.0011;g=cv2.GaussianBlur(g[None],(0,0),size/step)[0];g/=g.std();return np.interp(t,np.arange(4096)*step-.9,g).astype('f4')
    vein=.44*_s((layer(.050,'zone')+.55)/2.2)+.86*_s((layer(.0115,'band')-.08)/1.6)*np.clip(.68+.40*nz(.26,.10),0.,1.)+.30*_s((layer(.0045,'line')-1.05)/1.3)*np.clip(.45+.5*nz(.18,.05),0.,1.)
    vein=np.clip(vein*(.90+.10*mid),0.,1.)
    vein=vein[...,None];C=WHITE_*(1.-.92*vein)+GREY*.92*vein;vein=vein[...,0]
    C*=(1.+.030*broad+.022*mid+.026*fine_+.030*grain)[...,None]                            # coarse crystals
    def over(colour,o):
        nonlocal C
        o=np.clip(o,0.,1.)[...,None];C=C*(1.-o)+colour*o
    # ---- age: an ivory skin, thicker towards the street, thin where the stone was rubbed
    over(OLD,.10+.27*street+.08*broad+.06*mid+.04*fine_)        # towards the room, where the light is warm, the stone is whiter
    calm=1.-(_s(1.6-np.hypot((s-HW)/.11,(z-1.44)/.17)) if x>0 else 0.)                      # round the cross
    # ---- hands and shoulders
    smear=np.clip(.62+.28*nz(.05,.16)+.22*mid+.10*nz(.008,.05),0.,1.3)
    high=np.exp(-((z-1.24-.05*broad)/.30)**2);hand=high*np.clip(.16+.30*inner+.62*pass_+.26*corner*street,0.,1.)*smear*(.25+.75*calm)
    over(GREASE,.92*hand)
    # ---- a film of smoke at the top, less towards the street
    over(SMOKE,.30*_s((z-1.45)/.85)*(1.-.5*street)*np.clip(.9+.25*mid+.2*broad,0.,1.3))
    # ---- the foot: splashes, brooms, street dust; the upper edge wanders
    line=.050*broad+.032*mid+.010*fine_;foot=np.exp(-np.maximum(0.,z-.33+line)/.15);low=np.exp(-np.maximum(0.,z-.20+line)/.58)
    over(DUST,.44*low*(1.+.12*mid+.05*fine_));over(MUD,.76*foot*np.clip(.84+.14*mid+.09*fine_+.07*nz(.006,.02),0,1.15)*(.82+.18*street))
    spots=np.clip(nz(.005)-2.2,0.,1.)*np.exp(-np.maximum(0.,z-.3)/.30);over(MUD,.5*spots)
    # ---- arrises rubbed and nicked, a few scratches and pits
    nick=np.exp(-np.min([np.abs((s-c+T/2)%T-T/2) for c in (0.,a,a+b,2*a+b)],axis=0)/.013)[None]*np.clip(nz(.009,.014)-.75,0.,1.2);over(_lin((190,178,156)),.55*nick*(1.-.6*foot))
    pits=np.clip(nz(.0035)-2.6,0.,1.);over(MUD,.5*pits)
    # ---- form (metres) and gloss
    Z=.00042*broad*.6+.00025*mid+.00007*fine_-.00012*vein-.0008*pits-.0011*nick+.00005*nz(.003,.03)
    R=np.clip(.60+.03*mid-.17*hand+.26*foot+.10*low+.03*grain+.05*vein,.30,.97);A=np.clip(1.-.3*pits-.15*nick,0.,1.)
    gx=(np.roll(Z,-1,1)-np.roll(Z,1,1))/(2*pu);gy=np.gradient(Z,pv,axis=0);nn=1./np.sqrt(1.+gx*gx+gy*gy)
    _save(TEX/(key+'_C.png'),np.clip(_enc(np.clip(C,0.,1.))*255.+.5,0,255).astype('u1'))
    _save(TEX/(key+'_N.png'),np.clip(np.dstack([-gx*nn,-gy*nn,nn])*127.5+128.,0,255).astype('u1'))
    _save(TEX/(key+'_M.png'),(np.dstack([A,R,0.*R])*255.+.5).astype('u1'))
