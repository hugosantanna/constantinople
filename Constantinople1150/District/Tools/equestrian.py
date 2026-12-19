"""Original bronze for the column in the Augustaion.
Procopius, Buildings I.2.5-12 gives the pose. Anatomy, tack, crest design,
gilding and the paths of rain on the bronze are interpretations.
The rider looks down +X. His left is -Y in district coordinates.
"""
from mason import *
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline,PchipInterpolator
from scipy.spatial.transform import Rotation
from scipy.ndimage import gaussian_filter
from figure import unitrow

# Art measurements before the monument's 2.37x scale.
BODY='ImperialCopper'
PALE='FadedFireGold'
BROWN='UmberBronze'
DARK='CastShadow'
def materials():
    from finishes import maps,basis,norm,writeimage
    n=1024
    for i,(name,palette,metal,roughness) in enumerate([
       (BODY,([157,107,71],[54,111,97]),.835,.49),
       (PALE,([218,166,83],[107,116,76]),.882,.353),
       (BROWN,([128,86,58],[53,91,79]),.84,.526),
       (DARK,([81,57,41],[37,63,54]),.795,.61)]):
        if not (TEXTURES/(name+'_M.png')).is_file():
            rng=np.random.default_rng(592183+i*2309)
            def field(a,b):
                import cv2
                grain=rng.standard_normal((b,a),dtype='f')
                pad=np.pad(grain,1,'wrap')
                W=round(n/a);H=round(n/b)
                return cv2.resize(pad,(n+2*W,n+2*H),interpolation=cv2.INTER_CUBIC)[H:H+n,W:W+n]
            age=.44*field(8,4)+.38*field(32,4)+.226*field(128,16)+.133*field(256,32)
            dust=basis(n,rng)
            edge=np.clip((age+.17*dust-.284)*1.6,0,1)**1.36
            edge*=.773 if i==0 else .341 if i==1 else .392
            pore=field(512,512)
            scar=np.clip((dust-.95)*1.111,0.,1.)
            base,oxidized=[np.asarray(s,'f') for s in palette]
            colour=base+(oxidized-base)*edge[:,:,None]
            colour*=np.clip(1.+.057*dust+.034*pore-.142*scar,.63,1.38)[:,:,None]
            height=.34*edge+.179*field(64,16)+.043*pore+.117*dust-.289*scar
            writeimage(TEXTURES/(name+'_C.png'),colour)
            writeimage(TEXTURES/(name+'_N.png'),norm(height,.303))
            writeimage(TEXTURES/(name+'_M.png'),255.*np.dstack([
                np.clip(.975-.093*scar,.69,1.),np.clip(roughness+.26*edge+.043*dust,.19,.98),metal*(1.-.74*edge)]))
        maps(name,1.,1.,(.866,.991))

class Founder:
    """A local implicit field for continuous flanks, joints, muzzle and muscle.
    The output is ordinary indexed static geometry. No voxel work in play.
    """
    def __init__(self,start,end,unit):
        self.start=np.asarray(start,'f')
        self.unit=unit
        self.shape=np.ceil((np.asarray(end)-self.start)/unit).astype('i')+1
        self.vol=np.full(self.shape,.21,'f')
    def ellipsoid(self,center,radii,deg=0,euler=None,smooth=.022,remove=False):
        rot=Rotation.from_euler('xyz',euler if euler is not None else (0,deg,0),degrees=True).as_matrix().astype('f')
        rad=np.asarray(radii,'f');base=np.asarray(center,'f')
        extent=np.sqrt((rot**2)@rad**2)+max(smooth,.014)*1.73
        low=np.maximum(0,np.floor((base-extent-self.start)/self.unit).astype(int))
        high=np.minimum(self.shape,np.ceil((base+extent-self.start)/self.unit).astype(int)+1)
        if np.any(high<=low):raise ValueError(center)
        block=tuple(slice(a,b) for a,b in zip(low,high))
        xyz=[self.start[j]+np.arange(low[j],high[j],dtype='f')*self.unit-base[j] for j in range(3)]
        x,y,z=xyz[0][:,None,None],xyz[1][None,:,None],xyz[2][None,None,:]
        comp=[(x*v[0]+y*v[1]+z*v[2])/r for v,r in zip(rot.T,rad)]
        # Distance to first order at the surface.
        length=np.sqrt(sum(q*q for q in comp))
        denom=np.sqrt(sum((q/r)**2 for q,r in zip(comp,rad)))
        d=np.maximum(-min(rad),length*(length-1.)/np.maximum(denom,.00001))
        a=self.vol[block];s=-1. if remove else 1.
        r=np.maximum(0.,smooth-np.abs(s*a-d))
        a[:]=s*(np.minimum(s*a,d)-r*r*(.25/max(smooth,1.e-6)))
    def link(self,a,b,r,w=None,k=.021):
        start=np.asarray(a);end=np.asarray(b)
        delta=end-start;length=np.linalg.norm(delta);v=delta/length
        up=v[2];yaw=atan2(v[1],v[0])
        self.ellipsoid((start+end)/2,(length*.5+.44*r,r,w or r),
                       euler=(0.,-degrees(asin(up)),degrees(yaw)),smooth=k)
    def finish(self,limit):
        from skimage.measure import marching_cubes
        sys.path.insert(0,str(OUT/'libraries'))
        import fast_simplification as fs
        v,f,_,_=marching_cubes(gaussian_filter(self.vol,.527),level=0.,allow_degenerate=False,gradient_direction='ascent')
        v=self.start+v*self.unit
        if len(f)>limit:
            v,f=fs.simplify(v.astype('f8'),f.astype('i'),target_count=limit,agg=7.5,preserve_border=True)
        v=np.asarray(v,'f')
        a,b,c=v[f.T]
        if np.sum(a*np.cross(b,c))<0:f=f[:,::-1].copy()
        return v,f

def courser():
    # Narrow waist, convex barrel, a deeper breast and paired, angled
    # muscles. All four limbs are in one continuous bronze skin.
    c=Founder((-1.18,-.57,-.104),(1.636,.57,2.499),.00835)
    l,e=c.link,c.ellipsoid
    e((-.097,0,1.304),(.895,.341,.382),-2,smooth=.09)
    e((.163,0,1.291),(.55,.364,.413),-7,smooth=.09)
    e((-.566,0,1.361),(.46,.314,.338),2,smooth=.09)
    e((.429,0,1.408),(.36,.287,.378),-11,smooth=.092)
    # Up through the withers, arcing poll, nose turned in a little.
    e((.573,0,1.631),(.282,.232,.514),31,smooth=.1)
    e((.786,0,1.91),(.214,.175,.415),32,smooth=.085)
    e((.788,0,2.08),(.307,.122,.158),-22,smooth=.067)
    e((.947,0,2.129),(.204,.138,.154),-8,smooth=.041)
    e((1.061,0,2.066),(.171,.142,.244),-33,smooth=.048)
    e((1.209,0,1.953),(.106,.098,.21),-32,smooth=.04)
    e((1.277,0,1.833),(.095,.098,.138),-27,smooth=.027)
    e((1.313,0,1.766),(.092,.099,.081),14,smooth=.024)
    e((1.266,0,1.698),(.09,.081,.055),19,smooth=.022)
    e((1.186,0,1.797),(.076,.063,.155),-24,smooth=.035)
    e((1.345,0,1.7),(.083,.115,.014),20,smooth=.007,remove=True)
    for s in [-1,1]:
        e((1.024,.065*s,1.996),(.111,.089,.147),-16,smooth=.024)
        l((1.106,.097*s,2.057),(1.271,.069*s,1.831),.032,.044,.02)
        e((1.149,.096*s,2.113),(.067,.04,.035),17,smooth=.017)
        e((1.132,.142*s,2.069),(.052,.038,.029),8,smooth=.008,remove=True)
        e((1.337,.069*s,1.788),(.055,.042,.054),6,smooth=.014)
        e((1.364,.109*s,1.784),(.034,.037,.024),-27,smooth=.009,remove=True)
        e((1.001,.087*s,2.308),(.045,.038,.119),euler=(-12*s,14.,0.),smooth=.02)
        e((1.041,.101*s,2.33),(.033,.034,.078),euler=(-11*s,15.,0.),smooth=.011,remove=True)
        l((.496,.184*s,1.54),(.912,.119*s,2.079),.066,.075,.041)
        l((.64,.176*s,1.472),(.948,.094*s,1.963),.045,.079,.035)
        # Rump, haunch, gaskin, hock and slanted pastern.
        lift=.052*s
        hip=(-.711,.182*s,1.395)
        pin=(-.879,.147*s,1.31)
        stifle=(-.489+lift,.23*s,.961)
        hock=(-.793+lift,.157*s,.562)
        ank=(-.743+.741*lift,.146*s,.174)
        pas=(-.698+.75*lift,.142*s,.082)
        e(hip,(.282,.184,.31),21,smooth=.062)
        e((-.74,.216*s,1.247),(.228,.151,.357),-24,smooth=.065)
        l(pin,stifle,.152,.184,.046)
        l((-.677,.219*s,1.499),stifle,.128,.179,.05)
        e(stifle,(.107,.104,.131),29,smooth=.039)
        l(stifle,hock,.086,.117,.042)
        l((-.802,.184*s,1.165),hock,.062,.09,.044)
        l((-.72,.179*s,.918),(-.843+lift,.156*s,.594),.038,.043,.023)
        e(hock,(.081,.063,.099),9,smooth=.014)
        l(hock,ank,.05,.058,.025)
        l(np.add(hock,[-.046,0,0]),np.add(ank,[-.037,0,0]),.031,.028,.012)
        e(ank,(.068,.061,.069),smooth=.017)
        l(ank,pas,.052,.049,.016)
        e(pas,(.066,.056,.05),smooth=.012)
        # Left knee bent, hoof clear of the slab. Right foreleg in stance.
        if s==-1:
            elbow=(.493,-.223,1.02);knee=(.958,-.192,.877)
            fetlock=(.854,-.179,.485);toe=(.931,-.173,.392)
        else:
            elbow=(.334,.19,.969);knee=(.5,.194,.563)
            fetlock=(.473,.192,.184);toe=(.533,.192,.083)
        e((.484,.184*s,1.334),(.242,.16,.35),-14,smooth=.063)
        e((.583,.115*s,1.214),(.19,.157,.241),12,smooth=.046)
        l((.315,.261*s,1.592),(.594,.225*s,1.264),.082,.115,.04)
        l((.596,.223*s,1.252),elbow,.105,.151,.05)
        e(elbow,(.118,.101,.131),0,smooth=.04)
        l(elbow,knee,.078,.1,.027)
        low=np.array(elbow)*.36+np.array(knee)*.64
        l(elbow,low,.107,.117,.031)
        e(knee,(.078,.064,.084),8,smooth=.018)
        l(knee,fetlock,.05,.058,.018)
        l(np.add(knee,[-.046,0,0]),np.add(fetlock,[-.048,0,0]),.024,.026,.011)
        e(fetlock,(.069,.062,.069),11,smooth=.015)
        l(fetlock,toe,.049,.055,.016)
        e(toe,(.062,.062,.054),smooth=.013)
    return c.finish(44500)

def normals(v,f):
    a,b,c=v[f.T]
    w=np.cross(b-a,c-a)
    ns=np.zeros_like(v)
    for index in f.T:np.add.at(ns,index,w)
    return unitrow(ns)
def shell(p,m,v,f,n=None,shade=1.):
    v=np.asarray(v,'f');f=np.asarray(f,'i')
    if n is None:n=normals(v,f)
    x,y,z=v.T
    # Vertical runs on exposed flanks, tarnish where the sun is occluded.
    crest=n[:,2]
    water=.56*np.sin(19*x+9*y+.61*np.sin(z*7.))+ .28*np.sin(39*x+21*y+z)+.18*np.cos(81*x-17*y+z*2.)
    water=np.clip(water+.24*crest-.31,0.,1.)
    age=(.92+.069*crest+.053*np.cos(13*x+16*y+19*z))*shade
    patina=.77 if m==BODY else .52 if m==BROWN else .3
    colors=np.array([age*(1.-.77*water*patina),age*(1.-.07*water*patina),age*(1.-.019*water*patina),np.ones(len(x))]).T
    tint=np.clip(colors*255+.5,0,255).astype('u1')
    # Split projected UV seams without splitting normals.
    uv=np.empty((len(f),3,2),'f')
    a,b,c=v[f.T];ax=np.abs(np.cross(b-a,c-a)).argmax(axis=1)
    for j in range(3):
        k=ax==j
        if not k.any():continue
        u=[y,x,x][j];w=[-z,-z,-y][j]
        uv[k,:,0]=u[f[k]]*1.89+.16*j
        uv[k,:,1]=w[f[k]]*1.19
    v=v@np.array([[p.c,p.s,0.],[-p.s,p.c,0.],[0.,0.,p.k]])+[p.x,p.y,p.z]
    n=n@np.array([[p.c,p.s,0.],[-p.s,p.c,0.],[0.,0.,p.k]])/p.k
    ix=f.ravel()
    p.mesh.raw(m,v[ix],n[ix],uv.reshape(-1,2),np.arange(len(ix)).reshape(-1,3),tint[ix])

def rounded(t):
    return np.r_[t[:1],(t[1:]+t[:-1])/2.,t[-1:]]
def longitudes(k,m,loop=True,caps=True):
    a=np.arange(k*m).reshape(k,m)
    i=a[:-1];j=a[1:]
    b=np.roll(i,-1,axis=1);d=np.roll(j,-1,axis=1)
    if not loop:i,b,d,j=(z[:,:-1] for z in (i,b,d,j))
    parts=[np.stack((i,b,d),axis=2).reshape(-1,3),np.stack((i,d,j),axis=2).reshape(-1,3)]
    if caps:
        for ix,reverse in [(0,True),(-1,False)]:
            part=a[ix]
            cc=np.stack((np.repeat(part[0],m-2),part[1:-1],part[2:]),axis=1)
            parts.append(cc[:,::-1] if reverse else cc)
    return np.concatenate(parts)
def rings(p,m,a,gain=1.,closed=True,cap=True):
    k,b,_=a.shape
    shell(p,m,a.reshape(-1,3),longitudes(k,b,closed,cap),shade=gain)
def circle2(n):
    t=np.arange(n)*2*pi/n
    return np.column_stack((np.cos(t),np.sin(t)))
def loft(p,m,seq,n=16,shade=1.,ripples=0.,count=7):
    # z x y a b. Circular sections for the boot, cuirass, hoof, and helmet.
    z,x,y,a,b=np.array(seq).T
    co,si=circle2(n).T
    dr=1.+ripples*np.cos(2.*pi*count*np.arange(n)/n)
    vs=np.empty((len(seq),n,3))
    vs[:,:,0]=x[:,None]+a[:,None]*(co*dr)
    vs[:,:,1]=y[:,None]+b[:,None]*(si*dr)
    vs[:,:,2]=z[:,None]
    rings(p,m,vs,shade)
def ball(p,m,pos,r,n=12,k=8,rot=None,shade=1.):
    h=np.linspace(-1.564,1.564,k+1)
    v=np.broadcast_to(np.sin(h)[:,None,None],(k+1,n,3)).copy()
    v[:,:,:2]=np.cos(h)[:,None,None]*circle2(n)
    v*=r
    if rot is not None:v=(v@Rotation.from_euler('xyz',rot,degrees=True).as_matrix().T)
    rings(p,m,v+pos,shade)
def curve(control,sub=3):
    ctrl=np.array(control,'f8')
    steps=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ctrl[:,:3],axis=0),axis=1)**.65)]
    values=np.r_[np.concatenate([np.linspace(a,b,sub,endpoint=False) for a,b in zip(steps,steps[1:])]),steps[-1]]
    return (CubicSpline(steps,ctrl[:,:3],axis=0,bc_type='natural')(values),
            PchipInterpolator(steps,ctrl[:,3:],axis=0)(values))
def pipe(p,m,ctrl,n=8,sub=3,hint=(0,1,0),ratio=1.,shade=1.,cuts=0.,count=7):
    v,r=curve(ctrl,sub)
    direction=unitrow(np.gradient(v,axis=0))
    # Parallel transport prevents the twisting that occurs at an inflection.
    a=np.zeros_like(v)
    t=np.array(hint,'f')
    for j,h in enumerate(direction):
        if abs(t@h)>.98:t=np.eye(3)[np.argmin(abs(h))]
        a[j]=t=unitrow(t-h*(h@t))
    b=np.cross(direction,a)
    u,w=circle2(n).T
    dr=1.+cuts*np.cos(2*pi*count*np.arange(n)/n)
    surface=v[:,None,:]+a[:,None,:]*(u*dr*r[:,0:1])[:,:,None]+b[:,None,:]*(w*dr*ratio*r[:,-1:])[:,:,None]
    rings(p,m,surface,shade)
def thread(p,m,points,r,n=7,sub=2,**args):
    pipe(p,m,[(*q,r) for q in points],n,sub,**args)
def wreath(p,m,origin,r,t,plane='xy',n=24,k=7):
    x,y,z=origin
    U,V=circle2(n).T
    a,b=(circle2(k)*t).T
    a=a[None,:]+r
    v=np.empty((n,k,3))
    v[:,:,0]=U[:,None]*a;v[:,:,1]=V[:,None]*a;v[:,:,2]=-b
    if plane=='xz':v=v[:,:,[0,2,1]];v[:,:,1]*=-1
    elif plane=='yz':v=v[:,:,[2,0,1]]
    rings(p,m,np.concatenate((v,v[:1]))+origin,cap=False)
def shoe(p,x,y,z,angle=0.):
    a=cos(radians(angle));b=sin(radians(angle))
    # Rolled toe, undercut heel, and a raised coronary band.
    seq=[(0.,.013,.085,.074),(.007,.014,.092,.078),(.032,.01,.087,.073),(.08,-.012,.072,.065),(.101,-.017,.064,.058)]
    v=np.zeros((len(seq),16,3));u,w=circle2(16).T
    for j,(h,off,s,t) in enumerate(seq):
        f=off+s*u
        v[j,:,0]=x+f*a+h*b
        v[j,:,1]=y+w*t*(1.+.113*u)
        v[j,:,2]=z+h*a-f*b
    rings(p,BROWN,v,.93)
    thread(p,DARK,np.concatenate((v[1],v[1,:1])),.0041,6,1)
    thread(p,BODY,np.concatenate((v[-2],v[-2,:1])),.006,6,1)
def adorn_horse(p):
    for s in [-1,1]:
        shoe(p,-.683+s*.039,.142*s,0.)
        ball(p,DARK,(1.135,.122*s,2.067),(.042,.023,.026),16,9,(0.,19.,0.))
        ball(p,PALE,(1.146,.141*s,2.065),(.012,.007,.01),10,6)
        ball(p,DARK,(1.148,.146*s,2.066),(.0072,.004,.006),9,6)
        pipe(p,BODY,[(1.077,s*.136,2.067,.004),(1.127,s*.142,2.093,.009),(1.165,s*.135,2.079,.007),(1.186,s*.102,2.055,.002)],8)
        pipe(p,BROWN,[(1.086,s*.133,2.067,.003),(1.131,s*.14,2.046,.006),(1.172,s*.125,2.061,.003)],7)
        ball(p,DARK,(1.352,.084*s,1.784),(.035,.016,.019),12,8,(0.,-32.,s*-16.))
        pipe(p,DARK,[(1.019,s*.09,2.26,.004),(1.025,s*.099,2.307,.024),(1.049,s*.11,2.389,.003)],9,4,(0,1,0),.56)
        # Jaw to bit and the cheek bosses.
        pipe(p,BROWN,[(1.003,s*.115,2.247,.023),(.995,s*.151,2.153,.02),(1.027,s*.16,2.02,.019),(1.093,s*.143,1.919,.019),(1.21,s*.106,1.749,.016)],8,3,(1,0,0),.49)
        thread(p,PALE,[(1.013,s*.128,2.246),(1.008,s*.158,2.153),(1.042,s*.164,2.02),(1.105,s*.156,1.919),(1.221,s*.116,1.749)],.005)
        for x,y,z,r in [(1.007,.153,2.144,.038),(1.039,.157,2.006,.032),(1.136,.134,1.854,.027)]:
            ball(p,PALE,(x,s*y,z),(r,.018,r),12,6)
            ball(p,BROWN,(x,s*(y+.015),z),(r*.48,.008,r*.48),10,4)
        wreath(p,PALE,(1.209,.111*s,1.749),.05,.009,'xz',20)
        thread(p,BROWN,[(1.227,.106*s,1.783),(1.191,.108*s,1.815),(1.141,.092*s,1.762),(1.124,.02*s,1.754)],.012)
        thread(p,BROWN,[(1.218,s*.108,1.758),(1.16,s*.082,1.739),(1.14,0.,1.713)],.011)
        thread(p,PALE,[(1.024,s*.155,2.154),(1.121,s*.145,2.19),(1.19,0,2.211)],.0121)
        thread(p,PALE,[(1.145,.137*s,1.847),(1.275,.1*s,1.882),(1.36,.01*s,1.905),(1.36,0.,1.905)],.014)
        # A loose rein lies along the withers and tucks into the saddle.
        thread(p,BROWN,[(1.178,s*.12,1.721),(.951,s*.217,1.583),(.636,s*.291,1.565),(.313,s*.318,1.66),(.112,s*.251,1.758),(.023,s*.203,1.785)],.013,9,5)
        thread(p,PALE,[(1.161,s*.113,1.748),(.89,s*.178,1.648),(.61,s*.277,1.635),(.257,s*.302,1.703),(.05,s*.197,1.789)],.0061,6,4)
    shoe(p,.548,.192,0.)
    shoe(p,.961,-.173,.313,21.5)
    thread(p,DARK,[(1.298,-.079,1.711),(1.34,-.069,1.698),(1.362,0.,1.693),(1.34,.069,1.698),(1.298,.079,1.711)],.006)

def horsehair(p):
    pipe(p,BROWN,[(-.925,0,1.566,.062),(-1.059,.019,1.51,.099),(-1.109,.025,1.302,.091),
        (-1.18,.005,1.066,.107),(-1.172,-.057,.805,.12),(-1.216,-.093,.613,.122),
        (-1.318,-.151,.418,.1),(-1.341,-.167,.265,.047),(-1.382,-.183,.172,.003)],28,4,
        ratio=.89,cuts=.112,count=9)
    for j in range(13):
        a=2*pi*j/13
        s=.091*sin(a);c=.091*cos(a)
        pipe(p,BROWN if j%4 else BODY,[(-.908,s*.53,1.554+c*.44,.015),(-1.039-c*.96,s,1.515+c*.49,.032),
             (-1.092-c*.86,.033+s,1.271,.029),(-1.175-c,.017+s,1.098,.032),(-1.188-c*1.06,-.056+s*1.1,.805,.024),
             (-1.223-c*1.14,-.098+s*1.19,.609,.033),(-1.335-c,-.14+s*1.08,.457,.025),
             (-1.328-c,-.158+s,.293+1.14*s,.017),(-1.424-c,-.184+s,.181+s,.0025)],6,3,shade=.93)
    pipe(p,BROWN,[(.225,0,1.719,.04),(.384,0,1.858,.065),(.552,0,2.108,.094),
            (.683,0,2.226,.089),(.836,0,2.276,.075),(.983,0,2.277,.034)],16,4,cuts=.11)
    # Short waved locks over a low continuous ridge along the arched neck.
    top=np.array([(.268,1.787),(.387,1.912),(.458,2.037),(.564,2.161),
            (.634,2.221),(.77,2.285),(.899,2.317),(.965,2.31)])
    xx,zz=top.T
    for s in [-1,1]:
        for j,x in enumerate(np.linspace(.316,.941,18)):
            z=np.interp(x,xx,zz)
            vol=1.-.32*(x-.3)
            h=.189+.12*sin(j*.128)+.029*sin(1.88*j+s)
            a=1. if s>0 else .69
            pipe(p,BROWN if j%5 else BODY,[(x+.024,0,z-.018,.019),(x-.02,s*.05,z+.028,.037),
                  (x-.037,s*.092,z-.007,.036),(x-.069,s*.136*vol,z-.077,.032),
                  (x-.074,s*.186*vol,z-h*.62*a,.022),(x-.092,s*.223*vol,z-h*.79*a,.013),
                  (x-.132,s*.23*vol,z-h*a,.002)],8,2,(.9,0,-.35),.81,shade=.9+j%4*.025)
    for i in range(7):
        y=(i-3)*.014
        pipe(p,BROWN,[(.959,y,2.28,.023),(1.053,y*1.1,2.313,.023),(1.106,y*1.4,2.291,.021),
              (1.172,y*1.35,2.251,.014),(1.194,y,2.196+abs(y)*.722,.002)],7,2)

def sheet(p,m,vs,thickness=.005,shade=1.,reverse=False):
    a=np.asarray(vs)
    if reverse:a=a[:,::-1]
    h,w,d=a.shape
    f=longitudes(h,w,False,False)
    c=a.reshape(-1,3)
    n=normals(c,f)
    if not thickness:return shell(p,m,c,f,n,shade)
    t=h*w
    edge=np.arange(t).reshape(h,w)
    outline=np.concatenate([edge[0,:],edge[1:,-1],edge[-1,-2::-1],edge[-2:0:-1,0]])
    nex=np.roll(outline,-1)
    g=np.array([nex,outline,outline+t]).T
    h=np.array([nex,outline+t,nex+t]).T
    shell(p,m,np.concatenate((c,c-thickness*n)),np.concatenate((f,f[:,::-1]+t,g,h)),shade=shade)
def saddle(p):
    # Cast border following the saddle cloth. Front and back droop over
    # the flank while the blanket gathers under the rider.
    arc=np.linspace(-1.844,1.844,55)
    grid=[]
    for x in np.linspace(-.572,.243,21):
        y=.388*np.sin(arc)
        z=1.337+.402*np.cos(arc)+.047*x-.13*(x+.18)**2
        outline=.008*np.sin(22*x+arc*3.)
        z+=outline-.082*(arc/1.844)**4*np.cos(7*(x+.21))
        grid.append(np.column_stack([np.full_like(arc,x),y,z]))
    a=np.array(grid)
    sheet(p,BROWN,a,.018,reverse=True)
    for i in [0,-1]:
        thread(p,PALE,a[i],.012,7,1)
        thread(p,PALE,a[:,i],.013,7,1)
        for x,y,z in a[1:-1:2,i]:
            ball(p,BODY,(x,y,z-.028),(.023,.013,.036),9,5)
    for s in [-1,1]:
        pipe(p,BROWN,[(-.48,s*.183,1.754,.054),(-.323,s*.166,1.726,.068),(-.11,s*.166,1.712,.086),(.153,s*.137,1.75,.061),(.229,s*.122,1.85,.021)],10)
        thread(p,PALE,[(-.505,s*.19,1.771),(-.46,s*.231,1.744),(-.302,s*.201,1.716),(-.063,s*.201,1.712),(.144,s*.179,1.76),(.203,s*.149,1.829)],.012)
        # Raised breast band with pierced bosses and pendants.
        pipe(p,BROWN,[(.095,s*.304,1.625,.041),(.361,s*.34,1.459,.045),(.58,s*.347,1.301,.042),(.713,s*.251,1.25,.046),(.788,s*.14,1.235,.046),(.793,0.,1.231,.047)],10,3,(0.,0.,1.),.37)
        for x,y,z in [(.346,.345,1.47),(.574,.352,1.31),(.726,.26,1.257),(.791,.136,1.234)]:
            ball(p,PALE,(x,s*y,z),(.028,.022,.034),10,5)
            ball(p,BODY,(x,s*y,z-.056),(.02,.016,.036),8,5)
    ball(p,PALE,(.786,0.,1.221),(.059,.085,.08),15,7)
    ball(p,BROWN,(.827,0.,1.226),(.034,.047,.046),12,6)

def face(p):
    # Reuse the project's CC0 adult base with a distinct set of shape keys.
    # Keep its fine lids, ears and lips. Exclude the arm and torso islands.
    from tailor import Outfit,Human
    a=Human(years=44,height=1.895,mass=.041,muscle=.352,features={'head-rectangular':.27,'nose-hump-incr':.33,'mouth-lowerlip-volume-incr':.093,'chin-width-incr':.251})
    o=Outfit('Bronze',a);o.exposed(True);o.brows();o.eyeset();o.hairline('capped')
    for tag,ids in o.pieces.items():
        for j,index in enumerate(ids):
            mat,V,W,T,F,C,N=o.buffers[index]
            if tag=='visible':
                F=F[V[F,2].min(1)>1.579]
                m=BODY
            elif tag=='eyes':
                if j%2:continue
                m=BODY
            elif tag=='brows':
                if j%3:continue
                m=BROWN
            elif tag=='lashes':m=DARK
            elif tag=='locks':m=BROWN
            elif tag=='cap':m=BROWN
            else:continue
            if not len(F):continue
            def turn(v):return np.stack((v[:,1],-v[:,0],v[:,2]),1)
            shell(p,m,(turn(V)-[.132,0.,1.733])*1.111+[.021,0.,2.541],F,turn(N))
    for s in [-1,1]:
        ball(p,DARK,(.046,s*.0353,2.586),(.002,.0073,.0069),14,6)
        ball(p,PALE,(.047,s*.0353,2.587),(.001,.0047,.0043),12,6)
        ball(p,DARK,(.048,s*.0353,2.587),(.0011,.0039,.0039),12,5)

def helmet(p):
    cx=-.065
    loft(p,PALE,[(2.599,cx,0.,.133,.114),(2.616,cx,0.,.147,.125),(2.645,cx,0.,.143,.12),
            (2.677,cx-.002,0.,.132,.112),(2.708,cx-.006,0.,.108,.094),
            (2.731,cx-.013,0.,.073,.07),(2.746,cx-.021,0.,.013,.017)],36,1.,.02,12)
    for z,r,h,x in [(2.603,.116,.0065,BROWN),(2.614,.126,.008,PALE),(2.64,.12,.0045,BROWN),(2.65,.12,.004,PALE)]:
        thread(p,x,[(cx+1.192*r*cos(a),r*sin(a),z) for a in np.linspace(0,2*pi,33)],h,7,1)
    for s in [-1,1]:
        for j in range(1,6):
            a=pi*j/6
            thread(p,BODY,[(cx+cos(a)*r*1.19,s*r*sin(a),z) for r,z in [(.123,2.648),(.114,2.678),(.095,2.704),(.074,2.732),(.027,2.743)]],.0041)
        for j in range(1,9):
            a=pi*j/9
            ball(p,BROWN,(cx+.143*cos(a),s*.123*sin(a),2.629),.007,7,4)
        ball(p,PALE,(-.056,s*.114,2.59),(.033,.013,.04),15,7)
        ball(p,BODY,(-.048,s*.127,2.593),.014,9,5)
        pipe(p,PALE,[(-.054,s*.113,2.6,.02),(-.033,s*.103,2.561,.028),(-.013,s*.095,2.504,.024),(-.007,s*.072,2.472,.011)],11,3,(1,0,0),.46)
        thread(p,BROWN,[(-.031,s*.119,2.591),(-.006,s*.107,2.556),(.01,s*.094,2.511),(.009,s*.075,2.477)],.0049)
        # hinged neck lames
        for j in range(3):
            pipe(p,BROWN,[(-.083,.097*s,2.599-.025*j,.014),(-.168,.083*s,2.58-.024*j,.018),
                  (-.208,.047*s,2.571-.022*j,.023),(-.217,0.,2.566-.022*j,.023)],8,2,(0,0,1),.43)
    ball(p,PALE,(.081,0.,2.628),(.019,.029,.028),14,7)
    ball(p,BODY,(.095,0.,2.628),(.008,.017,.017),12,6)
    # Riveted comb supports the toupha. Gilded ribs fan backward in two ranks.
    pipe(p,BROWN,[(.022,0.,2.693,.012),(-.016,0.,2.744,.023),(-.115,0.,2.762,.025),(-.194,0.,2.69,.012)],11,3,(0,1,0),1.2)
    for j in range(17):
        t=j/16
        az=radians(82.+110.*t)
        a,b=cos(az),sin(az)
        x0=-.051-.073*t;z0=2.749-.035*t*t
        u=.053*sin(t*pi*2)
        k=.256+.167*sin(pi*t*.935)
        def tip(f,y=0.,d=0.):
            return (x0+a*k*f-b*d-.062*f**2,u*f+y,z0+k*b*f+a*d-.079*f**3)
        pipe(p,PALE if j%4!=3 else BODY,[(*tip(0.),.009),(*tip(.42),.024),
            (*tip(.79),.037),(*tip(.96),.023),(*tip(1.05),.0018)],9,3,(-b,0.,a),.399)
        for s in [-1,1]:
            thread(p,BROWN,[tip(f,s*r) for f,r in [(.124,.005),(.528,.012),(.808,.015),(.984,.006)]],.0029,5)
            if j%2==0:
                for f in [.52,.64,.77,.88]:
                    thread(p,BODY,[tip(f,s*.012),tip(f+.064,s*.011,.016),tip(f+.11,s*.007,.024)],.00255,5,1)

def body(p):
    # Breast and back are arranged around the seated pelvis, with a slight
    # twist towards the right shoulder that is thrust forward.
    cx=-.097
    loft(p,BROWN,[(1.682,-.149,0,.159,.181),(1.736,-.129,0,.233,.217),
        (1.883,cx,0,.163,.166),(2.059,cx,0,.141,.148)],18)
    loft(p,BODY,[(1.835,cx,0,.151,.171),(1.883,cx,0,.176,.181),
        (2.024,cx,0,.131,.157),(2.093,cx,0,.149,.183),(2.181,cx,0.,.177,.221),
        (2.271,-.101,0.,.162,.233),(2.325,-.106,0.,.141,.216),(2.397,-.101,0.,.108,.12),
        (2.411,-.1,0.,.085,.081)],28)
    for j in range(3):
        for s in [-1,1]:
            ball(p,BODY,(.027+.009*j,s*.048,1.997+.066*j),(.037,.045,.049),13,7,(s*9,-11.,0.))
    for s in [-1,1]:
        ball(p,BODY,(.018,s*.087,2.213),(.082,.105,.077),20,11,(s*9,-14.,0.))
        thread(p,PALE,[(.001,s*.196,2.27),(.066,s*.151,2.273),(.086,s*.09,2.272),(.083,s*.047,2.268),(.058,0,2.243)],.009)
        # Deltoid and overlapping upper arm tabs.
        ox=-.064+.031*s
        ball(p,BROWN,(ox,s*.212,2.273),(.119,.108,.107),15,9)
        for j in range(7):
            a=(j-3)*.43
            x=sin(a)*.124;y=cos(a)*.129
            v=[(ox+.015*s+x*.62,s*(.193+y*.69),2.344,.036),
               (ox+x,s*(.203+y*.9),2.293,.034),(ox+.04*s+x,s*(.214+y),2.213,.029)]
            pipe(p,BODY,v,8,2,(cos(a),-s*sin(a),0),.415)
            x,y,z,_=v[-1]
            ball(p,PALE,(x,y,z),(.028,.018,.02),9,4)
        # Fitted thigh and knee below two tiers of pteryges.
        knee=(.147,.438*s,1.461)
        pipe(p,BROWN,[(-.148,.142*s,1.775,.176),(-.007,.307*s,1.688,.129),(.094,.405*s,1.531,.1),(*knee,.069)],16,4)
        ball(p,BODY,knee,(.091,.082,.091),15,9)
        pipe(p,BODY,[(.161,.436*s,1.473,.06),(.137,.455*s,1.383,.075),(.084,.452*s,1.286,.076),(.041,.437*s,1.147,.047),(.03,.427*s,1.032,.041)],13,4)
        # Half-boots and straps. The knee and a section of shin are visible.
        loft(p,BROWN,[(.933,.089,.431*s,.117,.067),(.96,.084,.431*s,.119,.067),
            (.997,.031,.434*s,.073,.059),(1.056,.036,.438*s,.061,.056),
            (1.136,.047,.44*s,.066,.062),(1.226,.071,.45*s,.086,.075),
            (1.275,.079,.454*s,.078,.066)],16)
        ball(p,BROWN,(.152,.438*s,.953),(.107,.071,.054),15,8,(0.,7.,0.))
        ball(p,BODY,(.121,.433*s,.912),(.149,.072,.024),16,6,(0,6,0))
        for j in range(3):
            z=1.054+j*.096
            thread(p,PALE if j==2 else BODY,[(.036+.019*j+(.064+.009*j)*cos(t),(.438+.008*j+(.061+.007*j)*sin(t))*s,z+.018*cos(t)) for t in np.linspace(0,2*pi,19)],.0095,6,1)
        for k in [-1,1]:
            thread(p,BODY,[(.018,s*.49,1.016),(.044+k*.049,s*.503,1.117),(.068-k*.048,s*.517,1.195),(.081,s*.527,1.254)],.009,7,3)
    # Gilt edging and leather cingulum.
    for j,(z,rx,ry,mat,r) in enumerate([(1.882,.179,.184,PALE,.014),(1.93,.171,.18,BROWN,.039),(1.961,.162,.18,PALE,.009)]):
        thread(p,mat,[(cx+rx*cos(t),ry*sin(t),z-.019*cos(t)) for t in np.linspace(0,2*pi,37)],r,9,1)
    ball(p,PALE,(.097,0,1.913),(.038,.077,.054),16,8)
    ball(p,BODY,(.132,0,1.913),(.014,.046,.033),12,6)
    # Broad lappets follow the outsides of the seated thighs, giving two
    # staggered rows with scalloped tips instead of a cylinder through the horse.
    for s in [-1,1]:
        for tier in range(2):
            for i in range(10):
                t=(i+.46*tier)/9.
                a=t*pi
                b=cos(a)
                x0=cx+.185*b
                y0=.19*sin(a)
                x1=.279*b-.066
                y1=.335*sin(a)
                x2=.303*b-.068+.052*(1.-abs(b))
                y2=.263+.209*sin(a)
                h1=1.838-.055*t
                h2=1.635-.085*(1.-b*b)+.06*t
                if tier:
                    x2=.27*x1+.73*x2;y2=.36*y1+.64*y2+.032;h2+=.088
                path=[(x0,s*y0,1.9,.035),(x1,s*y1,h1,.05),(.38*x1+.62*x2,s*(.24*y1+.76*y2),h2+.102,.05),(x2,s*y2,h2,.043)]
                pipe(p,BODY if tier else BROWN,path,10,3,(-sin(a),s*b,0),.284,shade=.858+.113*tier)
                ball(p,PALE,(x2,s*(y2+.009),h2),(.029,.017,.018),10,5)
                ball(p,BROWN,(x2,s*(y2+.024),h2),.007,8,4)
    for j in range(2):
        thread(p,PALE if j else BROWN,[(cx+.106*cos(a),.119*sin(a),2.359-.03*cos(a)+.027*j) for a in np.linspace(0,2*pi,36)],.019-.011*j,8,1)

def sculpt_hand(p,anatomy,right=True,debug=False):
    """Pose the complete hand in one piece. Work from the project's CC0
    topology in the wrist's own orthonormal frame and keep finger lengths.
    The palm stays attached across the thumb saddle and the finger webs.
    """
    from figure import vector_rotation
    a=anatomy
    s,g=('_r',-1) if right else ('_l',1)
    def align(along,dorsal):
        y=unitrow(np.array(along,dtype=float))
        x=unitrow(np.cross(y,dorsal))
        return np.column_stack([x,y,np.cross(x,y)])
    wrist=a.joint('hand'+s)
    along=a.joint('middle_01'+s)-wrist
    across=g*(a.joint('pinky_01'+s)-a.joint('index_01'+s))
    rest=align(along,np.cross(across,along))
    q=(a.V-wrist)@rest
    keep=(q[:,1]>-.057)&(abs(q[:,0])<.165)&(abs(q[:,2])<.161)
    faces=a.quads()
    faces=faces[keep[faces].all(1)]
    ix,faces=np.unique(faces.ravel(),return_inverse=True)
    v=q[ix];faces=faces.reshape(-1,4)
    rests=(a.H-wrist)@rest
    tips=(a.T-wrist)@rest
    # Phalange inclinations and abduction angles, absolute, from the heel
    # to the tip. The last two fingers relax inwards more than the index.
    if right:
        angles={'index':((2,-3,-10),(16,18,18)),
            'middle':((5,-2,-7),(2,3,3)),
            'ring':((1,-6,-14),(-10,-12,-12)),
            'pinky':((-4,-11,-20),(-24,-26,-27)),
            'thumb':((-18,-21,-24),(73,59,47))}
        origin=np.array([.556,.386,2.516])
        target=align((.239,.086,.962),(-.919,-.366,.213))
    else:
        angles={'index':((-11,-28,-48),(6,4,2)),
            'middle':((-8,-25,-45),(-1,-1,-1)),
            'ring':((-10,-26,-49),(-5,-4,-3)),
            'pinky':((-15,-28,-53),(-11,-8,-6)),
            'thumb':((-37,-47,-53),(-68,-55,-46))}
        origin=np.array([.224,-.392,2.141])
        target=align((.996,-.058,.063),(-.06,.013,-.99))
    dest=v.copy()
    for key,(curl,spread) in angles.items():
        pivot=None
        for i in range(3):
            b=a.bones[key+'_0'+str(i+1)+s]
            t=radians(curl[i]);r=radians(spread[i])
            d=np.array((sin(r)*cos(t),cos(r)*cos(t),sin(t)))
            orient=vector_rotation(tips[b]-rests[b],d)
            if pivot is None:pivot=rests[b]
            dest+=((v-rests[b])@orient.T+pivot-v)*a.W[ix,b:b+1]
            pivot=pivot+orient@(tips[b]-rests[b])
    # Carry the heel of the hand into the sleeve. Increase the depth toward
    # the back so the dorsal tendons are legible on a three-storey monument.
    fore=np.clip(-dest[:,1:2]/.055,0.,1.)
    dest*=np.array((1.11,1.028,1.179))
    dest[:,2:3]*=1.+.81*fore
    local=dest@target.T
    source=np.array([.522,.373,2.469]) if right else np.array([.174,-.385,2.117])
    local+=fore*(source-origin+.055*target[:,1])
    v=local+origin
    if not right:
        centre=np.array((.34,-.4,2.306))
        # Roll up the far phalanges and cup the palm under the sphere.
        delta=v-centre
        d=np.linalg.norm(delta,axis=1)[:,None]
        limit=.132+.003*np.exp(-((delta[:,1:2])/.01)**2)
        v+=unitrow(delta)*np.maximum(0.,limit-d)
        # The thumb pad carries part of the load. Preserve the half-round
        # orb rim, deforming the fingertips rather than the globe.
        thumb=np.clip((-delta[:,1:2]-.039)/.026,0.,1.)*np.clip((v[:,0:1]-.269)/.036,0.,1.)
        v-=unitrow(v-centre)*np.clip(np.linalg.norm(v-centre,axis=1,keepdims=True)-.134,0.,.033)*thumb
    # Rounded cuticle, metacarpals and knuckles. Subdivide the closed
    # loops uniformly without subdividing the rest of the anatomical mesh.
    for _ in range(1):
        n=len(v);h=len(faces)
        ab=np.stack([faces,np.roll(faces,-1,1)],axis=2).reshape(-1,2)
        edges,back=np.unique(np.sort(ab,axis=1),axis=0,return_inverse=True)
        mid=(v[edges[:,0]]+v[edges[:,1]])*.5
        centre=v[faces].mean(1)
        back=back.ravel()
        count=np.bincount(back,minlength=len(edges))[:,None]
        total=np.zeros_like(mid)
        np.add.at(total,back,centre.repeat(4,axis=0))
        what=np.where(count==2,.5*mid+.25*total,mid)
        avg=np.zeros_like(v)
        np.add.at(avg,ab[:,0],2*mid[back]+centre.repeat(4,axis=0))
        val=np.bincount(ab[:,0],minlength=n)[:,None]
        moved=v+(avg/np.maximum(1,val)-3*v)/np.maximum(1,val)
        cut=edges[count[:,0]!=2]
        moved[cut.ravel()]=v[cut.ravel()]
        v=np.vstack((moved,what,centre))
        e=back.reshape(-1,4)+n
        faces=np.stack([faces,e,(n+len(edges)+np.arange(h)[:,None])*np.ones_like(e),np.roll(e,1,axis=1)],axis=2).reshape(-1,4)
    f=np.vstack([faces[:,[0,1,2]],faces[:,[2,3,0]]])
    if not right:
        delta=v-np.array((.34,-.4,2.306))
        d=np.linalg.norm(delta,axis=1,keepdims=True)
        v+=unitrow(delta)*np.maximum(0.,.132-d)
    if debug:return v,f
    shell(p,BODY,v,f)

def gesture(p):
    # Right arm in adlocutio. Fingers spread, palm turned toward the square.
    pipe(p,BODY,[(-.038,.221,2.264,.088),(.104,.269,2.253,.092),(.202,.304,2.237,.071),
          (.282,.306,2.247,.064),(.362,.324,2.317,.068),(.476,.358,2.418,.052),
          (.542,.38,2.504,.034),(.552,.386,2.519,.031)],16,4,(0,1,0),1.088)
    pipe(p,BROWN,[(.086,.262,2.263,.093),(.106,.268,2.265,.096),(.121,.272,2.264,.091)],20,2,(0,1,0),1.029)
    pipe(p,PALE,[(.115,.268,2.263,.099),(.122,.27,2.262,.099),(.128,.273,2.262,.097)],16,2)
    pipe(p,PALE,[(.52,.37,2.47,.05),(.531,.375,2.489,.053),(.541,.382,2.509,.049),(.545,.383,2.517,.044)],14,2)
    from figure import Human
    anatomy=Human(years=44,height=1.895,mass=.041,muscle=.352)
    sculpt_hand(p,anatomy,True)
    # The left forearm carries the globus cruciger, with the thumb on
    # the near side and four flexed fingers under the weight.
    pipe(p,BODY,[(-.087,-.226,2.269,.092),(-.066,-.307,2.116,.086),(-.027,-.368,2.028,.072),
        (.024,-.378,2.006,.068),(.13,-.386,2.044,.071),(.198,-.389,2.121,.041),(.225,-.391,2.14,.032)],16,4,(1,0,0))
    pipe(p,BROWN,[(-.079,-.285,2.155,.092),(-.074,-.305,2.121,.093),(-.059,-.315,2.104,.09)],15,2,(1,0,0))
    pipe(p,PALE,[(-.068,-.306,2.115,.097),(-.059,-.318,2.105,.098)],16,2,(1,0,0))
    pipe(p,PALE,[(.189,-.387,2.117,.046),(.198,-.388,2.125,.054),(.222,-.391,2.143,.049),(.231,-.392,2.147,.041)],14,2)
    sculpt_hand(p,anatomy,False)
    x=.34;y=-.4;z=2.306;r=.132
    ball(p,BODY,(x,y,z),r,36,20)
    for plane in ['xy','xz','yz']:wreath(p,PALE,(x,y,z),r,.0067,plane,32)
    for j in range(8):
        t=(j+.5)*pi/4
        ball(p,PALE,(x+.116*cos(t),y+.116*sin(t),z+.064),.009,8,5)
    ball(p,PALE,(x,y,z+r),(.036,.036,.019),14,6)
    p.box(PALE,x,y,2.445,.023,.023,.177,.003)
    p.box(PALE,x,y,2.542,.023,.13,.022,.003)
    for a,b in [(0.,.065),(0.,-.065),(.081,0),(-.096,0)]:
        ball(p,PALE,(x,y+b,2.542+a),.015,10,5)

def cloak(p):
    # A heavy chlamys fastened at the right shoulder, curling across the
    # croup. The pleats widen into a wind-lifted bronze edge.
    u=np.linspace(0.,1.,53)
    v=np.linspace(0.,1.,29)[:,None]
    waves=np.sin((u+.049*v)*2*pi*5.5+.483*v)+.32*np.sin(u*2*pi*10-2.9*v)
    upper=np.column_stack([-.189+.178*(u-.47)**2,-.272+.512*u,2.318+.083*np.sin(pi*u)])
    low=np.column_stack([-.755-.28*np.sin(pi*u)-.104*u,-.486+.779*u-.13*np.sin(pi*u),
         1.306+.364*np.sin(pi*u)+.196*u+.07*np.sin(5.*u)])
    panel=(1.-v[:,:,None])*upper+v[:,:,None]*low
    panel[:,:,0]-=.071*np.sin(v*pi)+.049*(v+.119)*waves
    panel[:,:,1]+=.031*waves+.112*np.sin(v*6.2+u*2)*v
    panel[:,:,2]+=.057*np.sin(v*pi)+.039*waves*v
    sheet(p,BROWN,panel,.017)
    for bord in [panel[-1],panel[-3],panel[:,0],panel[:,-1]]:
        thread(p,PALE,bord,.008,7,1)
    for i in [7,16,25,34,44]:
        thread(p,BODY,panel[:,i],.0087,6,1)
    for j in range(4):
        t=.014*j
        pipe(p,BROWN,[(-.166,-.243,2.328-.75*t,.042),(-.057,-.224,2.362-1.26*t,.042),
             (.012,-.131,2.374-t,.043),(.057,.0,2.332-t,.041),(.046,.125,2.331-t,.045),
             (.012,.216,2.335-t,.026)],10,3,(1.,0.,0.),.63)
    pipe(p,BODY,[(-.246,-.034,2.304,.082),(-.213,-.125,2.388,.076),(-.099,-.134,2.392,.051),
        (-.023,-.132,2.37,.049)],12,3)
    pipe(p,BROWN,[(-.192,.175,2.321,.056),(-.106,.196,2.362,.061),(.018,.211,2.322,.047)],12,3)
    ball(p,PALE,(.061,.175,2.325),(.037,.058,.055),18,10)
    ball(p,BROWN,(.094,.175,2.325),(.018,.035,.035),15,7)
    ball(p,PALE,(.111,.175,2.325),.016,10,6)
    for j in range(3):
        a=.156+.021*j
        thread(p,PALE,[(.075,a,2.299),(.089,a,2.267-.017*(j%2))],.003)
        ball(p,PALE,(.09,a,2.261-.017*(j%2)),(.009,.009,.014),10,6)

def sculpture(p):
    materials()
    # We keep the approved continuous bronze skin as a source asset. The
    # rest of the sculpture, including the rider, is regenerated every bake.
    with np.load(SHARED/'Augustaion'/'Courser.npz',allow_pickle=False) as obj:
        v=obj['v'];f=obj['f']
    assert v.shape[1]==3 and f.shape[1]==3 and np.isfinite(v).all()
    shell(p,BODY,v,f)
    adorn_horse(p)
    horsehair(p)
    saddle(p)
    body(p)
    face(p)
    helmet(p)
    gesture(p)
    cloak(p)
if __name__=='__main__':
    # Optional offline sculpt. The approved file is intentionally not
    # overwritten. Use the checks copy for comparison before promotion.
    v,f=courser()
    tri=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1)
    count=np.unique(tri,axis=0,return_counts=True)[1]
    if not np.all(count==2):raise ValueError('Nonmanifold skin')
    np.savez_compressed(OUT/'Courser.npz',v=v,f=f)
