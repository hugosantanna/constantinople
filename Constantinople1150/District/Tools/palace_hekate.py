"""Three figures at the underground crossing. An original sculpture for Regia.

The Met's marble statuette 61.18 informs the pillar arrangement and the stiff
archaizing pleats (https://www.metmuseum.org/art/collection/search/255108).
The scale, basalt, inlays, poses and attribution to this fictional sanctuary
are artistic choices. All surfaces and forms are built here from curves.
No text, puzzle code, fire emitters or lights are part of these meshes.
"""
from math import pi, tau, sin, cos
import sys

import cv2
import numpy as np

import stonework as sw
from house_craft import fade, finish, mix, rgb, shade

ORIGIN=(23.,314.,-17.86)
SCALE=2.04
STEP=.664
OFFSET=.258
ANGLES=(pi,5.*pi/3.,pi/3.)
GRIPS=((.235,.305,1.238),(.222,.297,1.301),(.243,.311,1.166))
ELBOWS=((.238,.027,1.106),(.233,.047,1.137),(.239,.024,1.096))
WRIST=(.028,-.081,-.014)
CUP=.366
STONE='HekateBasalt'
GILT='HekateCopper'
EYE='HekateBone'
SHADE='HekateCut'
POLISH='HekateLip'
REPEATS={STONE:(.87,.87),GILT:(.381,.381)}


def _point(k,x,d,z):
    """From the sculpture's right, front, height coordinates to world space."""
    a=ANGLES[k]
    return tuple(round(c+t*SCALE,7) for c,t in zip(
        (ORIGIN[0],ORIGIN[1],ORIGIN[2]+STEP),
        ((OFFSET+d)*cos(a)-x*sin(a),(OFFSET+d)*sin(a)+x*cos(a),z)))


FLAMES=[_point(k,x,d,z+CUP) for k,(x,d,z) in enumerate(GRIPS)]


def make(key,n):
    """Small, seamless, independent basalt and cast bronze material maps."""
    rng=np.random.default_rng(sw.seedfor(key))
    u,v=np.meshgrid((np.arange(n,dtype='f')+.5)/n,(np.arange(n,dtype='f')+.5)/n)

    def g(m,h=None):
        h=h or m
        q=rng.standard_normal((h,m),dtype='f')
        return cv2.remap(q,u*m,v*h,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)

    body=.63*g(4)+.45*g(9)+.26*g(19)+.15*g(43)
    stone=.61*g(67)+.55*g(115)+.37*g(201)
    grain=.54*g(322)+.6*g(n)
    nick=fade(.76*grain+.43*stone-.91)
    if key==STONE:
        band=g(4,5)+.36*g(13,11)+.14*g(31)+.063*stone+.037*grain
        vein=fade(1.-abs(band+.26)/.069)*fade(.32+.63*body+.19*stone)
        feldspar=fade(.91*grain-.44*stone-.87)
        base=shade(rgb((83,90,94)),7.*body+5.*stone+5.3*grain-14.*nick)
        base=shade(base,25.*vein+23.*feldspar)
        h=.00025*body+.000133*stone+.000073*grain-.00043*nick
        r=.604+.042*body+.034*stone+.05*grain+.123*nick
        return finish(base,h,r,20.*nick,REPEATS[key])
    patina=fade(.88*body+.42*stone+.31*grain-.29)
    base=mix(rgb((194,129,67)),rgb((53,103,92)),patina)
    base=shade(base,12.*stone+5.*grain-14.*nick)
    h=.00014*body+.000068*stone+.000024*grain-.00021*nick
    r=.382+.035*stone+.04*grain+.37*patina
    return finish(base,h,r,16.*nick,REPEATS[key],.91-.72*patina)


def _materials(world):
    from district_surfaces import material
    for k in REPEATS:
        material(sys.modules[__name__],k,k,512)
    sw.surfaces[POLISH]=dict(sw.surfaces[STONE],color=[1.49,1.401,1.261],rough=.84)
    sw.finish(EYE,0xe5d5ad,.37)
    sw.finish(SHADE,0x212125,.69)
    world['materials'].update({k:sw.surfaces[k] for k in (STONE,GILT,EYE,SHADE,POLISH,'Collision')})


def _unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-13)


def _xyz(x,d,z):
    return np.stack(np.broadcast_arrays(x,d,z),-1)


def _curve(points,subdiv=2):
    """Cardinal spline through a list of sections or points."""
    p=np.asarray(points,float)
    q=np.vstack((2.*p[0]-p[1],p,2.*p[-1]-p[-2]))
    t=np.arange(subdiv,dtype=float)[None,:,None]/subdiv
    a,b,c,d=[q[i:i+len(p)-1,None] for i in range(4)]
    out=b+.5*t*(c-a+t*(2.*a-5.*b+4.*c-d+t*(-a+3.*b-3.*c+d)))
    return np.vstack((out.reshape(-1,p.shape[1]),p[-1]))


class _Carver:
    """The mesh is local to ORIGIN, preserving the millimetre-scale carving."""
    def __init__(self,mesh,figure=None,head=False):
        self.mesh=mesh
        self.k=figure
        a=0. if figure is None else ANGLES[figure]
        self.scale=1. if figure is None else SCALE
        self.axes=np.array([[-sin(a),cos(a),0.],[cos(a),sin(a),0.],[0.,0.,1.]])
        self.base=np.zeros(3)
        if figure is not None:
            self.base=self.axes[1]*SCALE*OFFSET+[0.,0.,STEP]
        if head:
            # Look slightly down the three approaches. The side heads turn
            # outwards by different amounts, as does the gaze under each lid.
            nod=(.079,.043,.105)[figure]
            yaw=(.011,.081,-.124)[figure]
            r=np.array([[1.,0.,0.],[0.,cos(nod),-sin(nod)],[0.,sin(nod),cos(nod)]])
            q=np.array([[cos(yaw),-sin(yaw),0.],[sin(yaw),cos(yaw),0.],[0.,0.,1.]])
            pivot=np.asarray((0.,.021,1.515))
            self.base+=SCALE*(pivot-pivot@r@q)@self.axes
            self.axes=r@q@self.axes
        self.phase=np.array([.177,.301])*(figure or 0)

    def grid(self,p,mat=STONE,tone=1.,wrap=False,uv=None,flip=False):
        """Indexed quads, wrapped normals, metric mapping and local edge wear."""
        a=self.base+(np.asarray(p)*self.scale)@self.axes
        h,w,_=a.shape
        dx=np.gradient(a,axis=1)
        if wrap:
            dx[:,0]=dx[:,-1]=(a[:,1]-a[:,-2])*.5
        dz=np.gradient(a,axis=0)
        normals=_unit(np.cross(dx,dz))
        if uv is None:
            du=np.linalg.norm(np.diff(a,axis=1),axis=-1).mean(axis=0)
            dv=np.linalg.norm(np.diff(a,axis=0),axis=-1).mean(axis=1)
            uv=np.stack(np.meshgrid(np.r_[0.,du.cumsum()],np.r_[0.,-dv.cumsum()]),-1)
        uv=(uv+self.phase+a[h//2,0,:2])/sw.matfactors(mat)
        ids=np.arange(w*h).reshape(h,w)[:-1,:-1,None]
        tris=np.concatenate((ids+[0,1,w+1],ids+[0,w+1,w]),axis=0).reshape(-1,3)
        if flip:
            normals=-normals
            tris=tris[:,::-1]
        rgba=np.full((h,w,4),255,dtype='u1')
        level=np.broadcast_to(tone,(h,w))
        rgba[:,:,:3]=np.clip(255.*level+.5,0.,255.).astype('u1')[:,:,None]
        self.mesh.raw(mat,a.reshape(-1,3),normals.reshape(-1,3),
                      uv.reshape(-1,2),tris,rgba.reshape(-1,4))

    def lathe(self,sections,n,mat=STONE,tone=1.,x=0.,d=0.,squeeze=1.,phase=0.):
        """Radius, height, and optional local brightness at the turned arrises."""
        s=np.asarray(sections)
        a=np.linspace(phase,phase+tau,n+1)[None]
        if s.shape[1]>2:
            tone=s[:,2,None]*tone
        p=_xyz(x+s[:,0,None]*np.sin(a),d+s[:,0,None]*np.cos(a)*squeeze,s[:,1,None])
        self.grid(p,mat,tone,True)

    def thread(self,points,radius,mat=STONE,tone=1.,n=7,axis=(0.,1.,0.),flat=1.):
        """Tapered moulding swept on a bent centreline, all dimensions metric."""
        c=np.asarray(points,float)
        t=np.gradient(c,axis=0)
        if np.linalg.norm(c[0]-c[-1])<.000001:
            t[0]=t[-1]=c[1]-c[-2]
        t=_unit(t)
        a=_unit(np.cross(t,axis))
        b=np.cross(a,t)
        q=np.linspace(0.,tau,n+1)[None,:,None]
        shape=a[:,None]*np.sin(q)+b[:,None]*np.cos(q)*np.asarray(flat).reshape(-1,1,1)
        body=c[:,None]+np.asarray(radius).reshape(-1,1,1)*shape
        self.grid(body,mat,tone,True,flip=True)

    def pearl(self,c,size,mat=STONE,tone=1.,n=10,m=5):
        a=np.linspace(0.,tau,n+1)[None]
        b=np.linspace(-1.555,1.555,m+1)[:,None]
        pos=_xyz(np.cos(b)*np.sin(a),np.cos(b)*np.cos(a),np.sin(b))
        self.grid(c+pos*size,mat,tone,True)


# Head study. These are millimetres above 1.50 m on the unscaled figure.
# Each level describes the breadth, forward plane and back of the cranium.
_SECTIONS=np.array([
    (4,1,51,49),(7,2,72,67),(10,15,91,46),(15,25,101,33),(22,36,107,12),
    (31,44,109,-8),(39,49,107,-22),(46,53,106,-36),(53,56,108,-45),
    (59,59,109,-50),(67,62,108,-55),(75,65,106,-61),(79,66,105,-63),
    (82,67,105,-65),(86,68,105,-66),(90,69,106,-68),(95,70,105,-71),
    (103,72,104,-75),(111,74,104,-79),(118,75,104,-83),(124,76,104,-86),
    (130,76.5,105,-89),(136,77,105,-92),(142,77,106,-94),(149,77,106,-95),
    (159,76.5,105,-96),(172,76,103,-96),(185,75,100,-95),
    (197,72,94,-91),(210,66,85,-83),(223,57,72,-72),
    (234,45,55,-54),(243,29,38,-36),(249,3,6,-6)
],float)


def _bump(t):
    return np.exp(-t*t)


def _brow(x):
    return 139.7+6.6*_bump((x-35.)/16.)-.056*(x-25.)


def _skin(x,z):
    """Cheek, brow, orbit, nose, philtrum and chin as one continuous stone."""
    x=np.abs(x)
    w,f,b=[np.interp(z,_SECTIONS[:,0],col) for col in _SECTIONS.T[1:]]
    d=.5*(f+b)+.5*(f-b)*np.maximum(0.,1.-(x/w)**2)**.382
    d+=5.1*_bump((x-45.)/20.)*_bump((z-105.)/19.)
    d-=2.6*_bump((x-47.)/15.)*_bump((z-69.)/19.)
    d-=11.*_bump((x-32.)/22.)*_bump((z-126.)/13.)
    d+=4.2*_bump((x-29.)/26.)*_bump((z-_brow(x))/6.8)
    length=np.interp(z,[74,78,82,86,90,95,103,112,125,135,147,158],
                       [0,2,14,24,27,25,20,16,12,8,3,0],left=0.,right=0.)
    width=np.interp(z,[77,85,94,111,130,150],[4.5,8.3,9.7,10.3,10.6,11.7])
    d+=length*_bump(x/width)
    d+=13.*_bump((x-10.3)/6.8)*_bump((z-84.2)/6.2)
    d-=2.1*_bump((x-17.)/3.4)*_bump((z-84.)/9.)
    d+=1.8*_bump((x-4.)/2.9)*_bump((z-71.)/7.5)
    d-=1.9*_bump(x/18.)*_bump((z-42.)/5.6)
    return d


def _facepatch(p,x,z,h,mat=STONE,tone=1.,flip=False):
    d=_skin(x,z)+h
    p.grid(_xyz(x,d,1500.+z)*.001,mat,tone,False,flip=flip)


def _eye(p,side):
    u=np.linspace(-.996,.996,17)
    x=side*(32.+16.*u)
    bow=1.-u*u
    mid=126.1+1.13*u
    lower=mid-3.95*bow
    upper=mid+5.38*bow*(1.-.18*u)
    t=np.linspace(0.,1.,5)[:,None]
    # The pale inserts terminate under overlapping lids, never full spheres.
    _facepatch(p,x,lower+t*(upper-lower),.74+(3.52+2.44*np.sin(pi*t))*bow,
               EYE,.99-.28*t**2,side<0)
    for sign,edge in [(-1.,lower),(1.,upper)]:
        slices=np.array([(0.,.12,.32),(.35,1.63,.84),(1.29,2.18,.93),
                         (2.72,1.11,.69),(4.16,.28,.49),(6.31,-.64,.89)])
        step,height,ink=slices.T[:,:,None]
        z=edge+sign*step*(.3+.7*bow)
        y=.51+height+bow*(3.91-.69*step)
        _facepatch(p,x,z,y,STONE,ink,sign*side<0)
    # Small raised arc at the brow catches a grazing light.
    x=side*np.linspace(11.,57.,17)
    z=_brow(abs(x))
    k=np.sin(np.linspace(0.,pi,len(x)))
    span=np.array([-2.4,-1.2,.0,1.8])[:,None]
    front=np.array([-.81,1.17,1.41,-.69])[:,None]
    _facepatch(p,x,z+span*(.19+.81*k),front*k+.04,STONE,
               np.array([.55,.43,.69,.81])[:,None],side<0)
    a=np.linspace(-.972,.972,10)
    x=side*(8.65+4.6*a)
    z=80.91+.77*a
    q=(1.-a*a)*np.array([-1.33,-.86,.21,1.27,1.86])[:,None]
    # Roll both edges of the incised nostril back into the nose.
    depth=np.array([-1.8,1.03,1.37,1.09,-1.8])[:,None]*(1.-.69*a*a)-.97*a**6
    _facepatch(p,x,z+q,depth,SHADE,.32,side<0)


def _head(p):
    angles=np.array([0,.047,.094,.145,.201,.265,.339,.419,.503,.585,
                     .666,.751,.846,.958,1.105,1.267,1.425,pi/2.,1.78,
                     2.05,2.35,2.69,pi])
    a=np.r_[-angles[:0:-1],angles][None]
    z,w,f,b=_SECTIONS.T[:,:,None]
    x=w*np.sin(a)
    rear=.5*(f+b)+.5*(f-b)*np.cos(a)
    d=np.where(abs(a)<=pi*.5,_skin(x,z),rear)
    t=.87+.056*_bump((z-108.)/34.)-.14*_bump((z-126.)/8.)*_bump((abs(x)-32.)/19.)
    t-=.19*_bump((z-80.)/4.)*_bump((abs(x)-10.)/11.)
    p.grid(_xyz(x,d,1500.+z)*.001,STONE,t,True)
    for side in (-1.,1.):
        _eye(p,side)
        p.pearl((side*.073,.006,1.612),(.011,.014,.028),STONE,.73)
    # Closed lips with separate upper bows and a narrow recessed meeting.
    u=np.linspace(-.999,.999,23)
    x=u*23.8
    bow=1.-u*u
    center=55.3+.68*_bump(u/.19)-.88*u*u+.27*_bump((abs(u)-.51)/.22)
    lower=7.4*bow
    upper=(5.2+2.3*_bump((abs(u)-.29)/.239))*bow
    offsets=np.array([-lower,-.76*lower,-.42*lower,-.1*lower,-.02*lower,
                      .065*upper,.41*upper,.81*upper,upper*1.17])
    depth=np.array([-.72,2.94,4.79,2.91,1.74,3.2,5.03,4.31,-.45])[:,None]
    tint=np.array([.54,.74,.91,.55,.13,.28,.67,.84,.89])[:,None]
    _facepatch(p,x,center+offsets,.17+bow*depth,STONE,tint)


def _hair(p):
    # A parted, fluted mass behind the loose locks, cut under the ears.
    a=np.linspace(-pi,pi,53)[None]
    t=np.linspace(0.,1.,8)[:,None]
    ca=np.cos(a)
    bottom=1.558+.123*np.maximum(0.,ca)**.71-.075*np.maximum(0.,-ca)
    z=bottom+(1.754-bottom)*t
    q=14.*a+3.6*t+.35*np.sin(7.*t)
    lift=.0029*np.cos(q)+.0014*np.sin(2.*q)
    neck=fade((z-1.687)/.075)
    x=(.088+lift-.029*neck)*np.sin(a)
    d=.006+(.109+lift-.036*neck)*ca
    # Undercut the mass at the nape, including the two oblique approaches.
    hair=_xyz(x,d,z)
    under=_xyz(x[0]*.41,.009+.39*(d[0]-.009),z[0]-.0036)
    level=.534+.102*np.cos(q)+.19*t
    p.grid(np.vstack((under[None],hair)),STONE,np.vstack((.71*level[0],level)),True)

    # Two layers of rolled hair arch over each temple and tuck behind the ear.
    for side in (-1.,1.):
        for j in range(2):
            guide=np.array([[.000,.103,1.677],[.014,.107,1.690],[.036,.100,1.687],
                            [.062,.081,1.671],[.076,.061,1.654],[.082,.036,1.636],
                            [.084,.016,1.632],[.081,-.011,1.639],[.068,-.034,1.645]])
            guide[:,0]*=side
            guide[:,2]+=.017*j
            guide[:,1]-=.003*j
            points=_curve(guide,2)
            size=(.0097-.0013*j)*(.66+.52*np.sin(np.linspace(0.,pi,len(points))))
            p.thread(points,size,STONE,.794-.13*j,7,axis=(0.,0.,1.))
        # Loops of carved hair by the ear, then a long, ribbed tress on the
        # shoulder. Neck and collar follow the same line under those locks.
        t=np.linspace(0.,1.,19)
        q=np.linspace(0.,tau,11)[None]
        width=.0152*(1.-.51*t**7)
        width[-1]=.00025
        turn=5.*q-19.*t[:,None]
        x=side*(.077+.013*np.sin(t*3.33)+.005*np.sin(10.*t))
        d=.052+.081*t-.012*np.sin(2.*pi*t)
        z=1.655-.286*t
        strand=width[:,None]*(1.+.132*np.cos(turn))
        locks=_xyz(x[:,None]+strand*np.sin(q),d[:,None]+strand*np.cos(q),
                   z[:,None]+.30*width[:,None]*np.cos(q))
        p.grid(locks,STONE,.689+.141*np.cos(turn),True,flip=True)
        p.pearl((side*.079,.027,1.591),(.0108,.012,.018),GILT,.81,8,4)

    # A shallow polos, fluted in the stone, with a pair of chased rims.
    a=np.linspace(0.,tau,37)[None]
    z=np.array([1.707,1.718,1.727,1.747,1.806,1.822,1.828,1.828])[:,None]
    folds=.0032*np.cos(a*12.)
    radius=np.array([.073,.084,.085,.083,.092,.094,.094,.0003])[:,None]
    radius=radius+folds*np.array([0.,0.,0.,1.,1.,0.,0.,0.])[:,None]
    p.grid(_xyz(radius*np.sin(a),.006+1.046*radius*np.cos(a),z),STONE,
           .754+.118*np.cos(a*12.),True)
    p.lathe([(.082,1.718),(.088,1.721),(.088,1.731),(.083,1.735)],
            24,GILT,.79,d=.006,squeeze=1.046)
    p.lathe([(.092,1.808),(.097,1.811),(.097,1.819),(.092,1.823)],
            24,POLISH,.86,d=.006,squeeze=1.046)
    p.pearl((0.,.098,1.773),(.021,.006,.021),GILT,.81,12,4)
    p.pearl((0.,.104,1.773),(.012,.005,.012),STONE,.89,10,4)


def _sandals(p):
    # Low platform sandals and the toes visible below the upturned hem.
    for side in (-1.,1.):
        x=.082*side
        d=.045+(.015 if side==(-1.)**p.k else -.008)
        a=np.linspace(0.,tau,15)[None]
        ca=np.cos(a)
        r=np.array([.1,.91,1.,1.,.9,.11])[:,None]
        h=np.array([-.001,-.001,.003,.013,.017,.017])[:,None]
        p.grid(_xyz(x+.009*side*ca*r+.058*r*np.sin(a)*(.88+.15*ca),
                    d+.132*ca*r,h),POLISH,.76,True)
        z=np.array([.014,.024,.037,.049,.061,.099,.129])[:,None]
        rx=np.array([.044,.048,.047,.043,.039,.033,.031])[:,None]
        front=np.array([.113,.114,.105,.089,.061,-.003,-.024])[:,None]
        p.grid(_xyz(x+.009*side*ca+rx*np.sin(a),d-.061+(.063+front)*(.5+.5*ca),z),
               STONE,.864,True)
        for j in range(5):
            radius=.0109-.00072*j
            p.pearl((x+side*(-.024+.0163*j),d+.114-.002*j*j,.0147+radius),
                    (radius,.0158-.001*j,radius),STONE,.867,7,4)
        # A band about the vamp returns below the sole.
        p.thread([(x-.044,d+.068,.022),(x-.033,d+.073,.047),
                  (x,d+.072,.057),(x+.033,d+.073,.047),(x+.044,d+.068,.022)],
                 .0066,POLISH,.94,6,axis=(0.,1.,0.),flat=1.19)


def _skirt(p):
    # Pleats deepen below the hips. Their fall changes over the weight-bearing
    # knee and the other leg steps slightly ahead at the hem.
    sections=np.array([
        (.042,.112,.076,.31),(.049,.200,.137,.69),(.053,.216,.149,.97),
        (.060,.218,.150,.89),(.068,.212,.147,.66),(.079,.212,.148,.80),
        (.130,.207,.149,.76),(.223,.201,.146,.74),(.370,.192,.139,.76),
        (.496,.187,.130,.78),(.658,.183,.128,.79),(.789,.183,.131,.75),
        (.892,.185,.135,.75),(.992,.168,.128,.71),(1.055,.140,.108,.66)])
    z,w,depth,tone=sections.T[:,:,None]
    a=np.linspace(-pi,pi,69)[None]
    front=np.maximum(np.cos(a),0.)
    side=np.sin(a)
    k=(-1.)**p.k
    q=a+.034*np.sin(3.*a)*z+.061*k*(z-.46)+.016*np.sin(6.*a)*(1.-z)
    rib=15.*q+.28*np.sin(4.*a)+.086*p.k
    light=np.cos(rib)+.21*np.cos(2.*rib+.34)
    fall=.65+.35*np.sin(5.*a-.43)
    pleat=(.0149-.007*z)*light*(.83+.36*fall)
    knee=_bump((side-.457*k)/.397)*_bump((z-.484)/.188)*front
    lift=.019*front**2+.011*_bump((side+.42*k)/.26)*front+.004*np.cos(6.*a)
    h=z+lift*(1.-fade((z-.08)/.29))
    x=(w+pleat)*side+.008*k*np.sin(z*3.2)
    d=(depth+pleat)*np.cos(a)+.027*knee+.0061*np.cos(4.*q)*front**2
    p.grid(_xyz(x,d,h),STONE,tone+.133*light,True)


def _dress(p):
    # A peplos with a deep overfall. The hanging flutes turn into long nested
    # arcs pulled up from the centre of the chest to the two shoulder pins.
    section=np.array([
        (.913,.158,.122,.52),(.918,.194,.147,.75),(.925,.197,.154,.98),
        (.937,.196,.152,.81),(.977,.181,.143,.73),(1.031,.161,.121,.76),
        (1.081,.142,.106,.62),(1.112,.155,.121,.57),(1.131,.167,.131,.87),
        (1.146,.167,.128,.77),(1.157,.168,.124,.61),(1.169,.169,.135,.86),
        (1.199,.174,.139,.77),(1.221,.178,.135,.61),(1.238,.179,.149,.92),
        (1.266,.182,.151,.77),(1.282,.184,.144,.64),(1.296,.186,.149,.88),
        (1.318,.189,.136,.77),(1.333,.191,.119,.61),(1.343,.192,.122,.89),
        (1.363,.188,.111,.81),(1.377,.169,.104,.95),(1.385,.140,.095,.72),
        (1.392,.105,.082,.72),(1.395,.046,.036,.62)])
    z,w,depth,shade_level=section.T[:,:,None]
    a=np.linspace(-pi,pi,49)[None]
    sa,ca=np.sin(a),np.cos(a)
    front=np.maximum(ca,0.)
    fall=1.-fade((z-.925)/.149)
    lift=fade((z-1.110)/.21)
    pull=(1.449-z)*(.46+.28*lift)*fade((z-1.087)/.143)
    pull=pull*(sa**2+.35*np.maximum(-ca,0.)**2)
    h=z+pull-.044*fall*np.cos(2.*a+.52)+.008*fall*np.sin(8.*a)
    h+=.009*np.sin(a+.7*p.k)*lift
    # The deep underside where the short folds turn back is one solid piece.
    q=11.*a+.54*np.cos(3.*a)+.29*np.sin(2.*a)*np.sin(11.*z)+.087*p.k
    channels=np.cos(q)+.24*np.sin(2.*q)
    rib=(.0117-.007*lift)*channels*(.84-.44*front*lift)
    x=(w+rib)*sa+.0038*np.sin(4.*a+1.36)*lift
    breast=.017*_bump((abs(x)-.076)/.049)*_bump((h-1.298)/.071)*front
    d=(depth+rib)*ca+breast-.012*front*lift*sa**2
    cloth=_xyz(x,d,h)
    p.grid(cloth,STONE,shade_level+.125*channels,True)
    # The throat continues into the jaw. Its lower end goes under the yoke.
    v=np.array([(1.351,.104,.072,.012),(1.393,.137,.086,.011),
                (1.411,.138,.08,.009),(1.430,.103,.07,.006),
                (1.448,.062,.053,.006),(1.468,.051,.048,.008),
                (1.499,.049,.048,.011),(1.524,.053,.054,.013),
                (1.551,.053,.055,.014),(1.585,.047,.043,.010)])
    z,w,r,d0=v.T[:,:,None]
    a=np.linspace(-pi,pi,25)[None]
    notch=.0034*_bump((abs(np.sin(a))-.46)/.21)
    p.grid(_xyz(w*np.sin(a),d0+(r+notch)*np.cos(a),z),STONE,.838,True)
    # Belt and paired fibulae. No decoration depends on letters or symbols.
    p.lathe([(.137,1.055),(.154,1.061),(.153,1.069),(.152,1.092),
             (.156,1.099),(.149,1.108)],28,POLISH,.80,squeeze=.793)
    p.pearl((0.,.121,1.081),(.025,.009,.018),GILT,.62,10,4)
    for side in (-1.,1.):
        p.pearl((side*.131,.063,1.412),(.021,.013,.020),GILT,.87,10,4)
        p.pearl((side*.131,.074,1.412),(.010,.005,.010),POLISH,.84,7,3)
    return cloth


def _front(grid):
    """Sample the foremost pleat so the resting hand follows the relief."""
    a=grid[:-1,:-1].reshape(-1,3)
    b=grid[:-1,1:].reshape(-1,3)
    c=grid[1:,1:].reshape(-1,3)
    d=grid[1:,:-1].reshape(-1,3)
    p=np.vstack((a,a))
    u=np.vstack((b,c))-p
    v=np.vstack((c,d))-p
    determinant=u[:,0]*v[:,2]-u[:,2]*v[:,0]
    good=abs(determinant)>.00000001

    def sample(x,z):
        X=x-p[:,0]
        Z=z-p[:,2]
        scale=np.where(good,determinant,1.)
        s=(X*v[:,2]-Z*v[:,0])/scale
        t=(Z*u[:,0]-X*u[:,2])/scale
        outer=good&(s>=-.00001)&(t>=-.00001)&(s+t<=1.00001)
        return float(np.max((p[:,1]+s*u[:,1]+t*v[:,1])[outer],initial=0.))
    return sample


def _sleeve(p,side,elbow):
    a=np.linspace(-pi,pi,21)[None]
    r=np.array([
        (1.235,.204,.042,.028,.024,.44),(1.235,.205,.043,.060,.055,.66),
        (1.243,.205,.043,.063,.059,.95),(1.251,.205,.043,.058,.057,.71),
        (1.299,.198,.033,.061,.062,.75),(1.358,.187,.020,.064,.067,.81),
        (1.404,.168,.012,.059,.065,.83),(1.434,.151,.012,.035,.043,.84),
        (1.444,.145,.008,.013,.017,.76),(1.445,.144,.008,.0003,.0004,.73)])
    z,x,d,w,depth,ink=r.T[:,:,None]
    hem=fade((1.362-z)/.102)
    tip=fade((1.439-z)/.052)
    flute=np.cos(7.*a+side*(1.43-z)*3.)
    pleat=.0069*flute*hem
    x=x*side+(w+pleat)*np.sin(a)
    d=d+(depth+pleat)*np.cos(a)+hem*(elbow[1]-.047)*.63
    z=z+hem*(.019*side*np.sin(a)-.009*np.cos(a)+.005*flute)
    p.grid(_xyz(x,d,z),STONE,ink+.122*tip*flute,True)


def _arm(p,elbow,wrist,side):
    start=np.array([.178*side,.034,1.361])
    e=np.asarray(elbow)
    w=np.asarray(wrist)
    upper=start-e
    lower=w-e
    # A tangent arc preserves an inside radius through the flexed elbow.
    first,last=-_unit(upper),_unit(lower)
    angle=np.arccos(first@last)
    toward=_unit(last-(first@last)*first)
    bend=.050
    setback=bend*np.tan(angle*.5)
    a,b=e-first*setback,e+last*setback
    corner=a+toward*bend
    guide=[start,start+.42*(a-start),start+.76*(a-start)]
    for t in np.linspace(0.,angle,7):
        guide.append(corner+bend*(first*sin(t)-toward*cos(t)))
    guide.extend(b+t*(w-b) for t in (.231,.508,.755,.925,1.051))
    radius=np.array([.048,.044,.039,.035,.034,.034,.034,.035,.036,.038,
                     .035,.031,.026,.023,.0215])
    axis=_unit(np.cross(first,last))
    p.thread(guide,radius,STONE,.866,13,axis=axis,flat=.953)
    p.thread([e+t*lower for t in (.832,.845,.887,.901)],
             [.024,.0274,.0266,.0233],POLISH,.79,11,axis=(1.,0.,0.))


def _holding(p):
    grip=np.array(GRIPS[p.k])
    elbow=ELBOWS[p.k]
    wrist=grip+WRIST
    _sleeve(p,1.,elbow)
    _arm(p,elbow,wrist,1.)
    # Heel of the hand and solid knuckle block behind the four fingers.
    palm=np.array([(.028,-.089,-.017),(.027,-.077,-.013),
                   (.026,-.050,-.009),(.026,-.031,-.005),
                   (.029,-.011,0.),(.028,.001,.001),(.026,.009,0.)])
    p.thread(grip+palm,[.020,.022,.022,.023,.022,.017,.008],STONE,.868,10,
             axis=(0.,0.,1.),flat=[1.12,1.23,1.62,1.81,1.76,1.9,2.])
    for j in range(4):
        r=[.0102,.0104,.0098,.0089][j]
        a=np.linspace(1.89,-2.41+.17*j,9)
        reach=.0183+r+.0027*np.cos(3.*a+.3*j)
        reach[-1]=.013
        h=.030-j*.0194-.003*np.sin(.88*a+.21*j)
        c=grip+_xyz(np.sin(a)*reach,np.cos(a)*reach,h)
        radii=r*np.array([.71,.99,1.,.96,.953,.95,.893,.81,.4])
        p.thread(c,radii,STONE,.91,7,axis=(0.,0.,1.))
    thumb=np.array([(.026,-.068,.003),(.012,-.051,.017),
                    (-.009,-.038,.026),(-.024,-.021,.039),
                    (-.028,-.006,.042),(-.023,.008,.041),(-.009,.009,.031)])
    p.thread(grip+thumb,[.017,.018,.016,.014,.013,.011,.005],STONE,.88,8,axis=(0.,0.,1.))


def _resting(p,cloth):
    # Each free hand rests at a different height on the peplos. Finger
    # placement is evaluated on the underlying pleat rather than a flat palm.
    start=[(-.073,1.208,.284),(-.076,1.162,-.083),(-.084,1.263,.394)][p.k]
    elbow=[(-.226,.057,1.097),(-.228,.028,1.092),(-.224,.062,1.124)][p.k]
    x0,z0,ang=start
    f=_front(cloth)

    def at(t,w,h):
        x=x0+t*cos(ang)-w*sin(ang)
        z=z0+t*sin(ang)+w*cos(ang)
        d=f(x,z)
        return x,d+h,z
    wrist=at(0.,0.,.028)
    _sleeve(p,-1.,elbow)
    _arm(p,elbow,wrist,-1.)
    palm=[at(t,0.,h) for t,h in ((-.012,.026),(0.,.028),(.026,.023),
                                  (.051,.018),(.074,.015),(.089,.013),(.097,.008))]
    p.thread(palm,[.022,.023,.033,.039,.041,.037,.023],STONE,.893,10,
             flat=[.83,.78,.54,.49,.41,.349,.26])
    for j in range(4):
        y=.028-.019*j
        end=[.164,.173,.164,.141][j]
        r=[.0097,.0101,.0098,.0089][j]
        guides=[at(t,y*(.98+.14*i/7.),h) for i,(t,h) in enumerate(
            zip(np.linspace(.071,end,8),[.015,.016,.014,.012,.011,.009,.006,.0002]))]
        p.thread(guides,r*np.array([.87,1.,1.,.97,.91,.85,.62,.025]),STONE,.89,7)
    thumb=[at(t,w,h) for t,w,h in ((.012,.012,.027),(.025,.027,.017),
                                   (.044,.041,.013),(.061,.052,.011),
                                   (.079,.057,.010),(.088,.057,.006),(.093,.057,.0002))]
    p.thread(thumb,[.013,.015,.013,.012,.010,.007,.0002],STONE,.875,8)


def _torch(p):
    x,d,h=GRIPS[p.k]

    def turn(section,n=16,mat=GILT):
        data=np.array(section)
        data[:,1]+=h
        p.lathe(data,n,mat,x=x,d=d)
    # A bronze handle, narrow through the grasp, with a turned counterweight.
    turn([(.0004,-.251,.58),(.016,-.246,.76),(.026,-.237,.84),
          (.027,-.226,.92),(.019,-.207,.71),(.018,-.199,.51),
          (.025,-.197,.96),(.024,-.191,.87),(.016,-.188,.66),
          (.016,-.065,.79),(.023,-.062,1.),(.023,-.055,.89),
          (.017,-.052,.64),(.017,.056,.77),(.023,.060,.83),
          (.023,.066,.92),(.016,.069,.67),(.015,.230,.75),
          (.024,.239,.95),(.025,.253,.75)],14)
    # Narrow ribs catch raking light on the long neck above the fingers.
    a=np.linspace(0.,tau,25)[None]
    q=np.array([.066,.075,.093,.206,.222,.235])[:,None]
    r=np.array([.015,.018,.020,.022,.021,.016])[:,None]
    r=r+.0022*np.cos(8.*a)*np.array([0.,.4,1.,1.,.6,0.])[:,None]
    p.grid(_xyz(x+r*np.sin(a),d+r*np.cos(a),q+h),GILT,.733+.19*np.cos(8.*a),True)
    # The top annulus and FLAMES share the same height. The centre stays
    # hollow and unlit until the game supplies the appropriate flame.
    turn([(.020,.239,.54),(.038,.245,.88),(.040,.256,.99),
          (.031,.262,.69),(.033,.274,.72),(.059,.302,.76),
          (.073,.322,.88),(.076,.343,.69),(.075,.348,.60),
          (.085,.351,.99),(.085,.359,.96),(.078,CUP,.91),
          (.068,CUP,.97),(.065,.351,.61),(.056,.326,.43),
          (.044,.314,.36),(.0003,.313,.21)],24)
    turn([(.059,.330,.42),(.061,.345,.29),(.055,.351,.54),
          (.0004,.347,.35)],16,SHADE)
    # Eight narrow convex leaves return into the dark bed of each cup.
    leaf=np.array([(.271,.031,.115,.0015),(.281,.037,.233,.006),
                   (.306,.060,.312,.010),(.331,.073,.201,.007),
                   (.345,.074,.033,.001)])
    z,r,w,rise=leaf.T[:,:,None]
    s=np.array([-1.,-.29,0.,.29,1.])[None]
    r=r+rise*(1.-abs(s))
    for j in range(8):
        a=j*pi/4.+s*w+.143*p.k
        p.grid(_xyz(x+r*np.sin(a),d+r*np.cos(a),z+h),GILT,
               np.broadcast_to([.63,.87,1.,.85,.66],a.shape))


def _plinth(p):
    # Turned foot of the plinth, with small losses on the projecting steps.
    base=np.array([
        (.001,.000,.59),(1.372,.000,.52),(1.404,.019,.69),
        (1.404,.094,.81),(1.383,.114,.97),(1.330,.119,.79),
        (1.258,.119,.71),(1.244,.129,.64),(1.244,.144,.83),
        (1.230,.153,.98),(1.179,.153,.63),(1.164,.181,.72),
        (1.145,.194,.92),(1.095,.202,.59)])
    a=np.linspace(0.,tau,61)[None]
    r,z,light=base.T[:,:,None]
    dent=fade((np.sin(7.*a+.33)+.69*np.sin(18.*a+.761)-.63)/.69)
    chip=dent*_bump((z-.103)/.034)*(z>0.)
    p.grid(_xyz((r-.014*chip)*np.sin(a),(r-.014*chip)*np.cos(a),z-.006*chip),
           STONE,light-.172*chip,True)
    # A low cannelured drum. Rounded ends of each flute catch a narrow glint.
    a=np.linspace(0.,tau,109)[None]
    q=np.cos(27.*a+.065)
    z=np.array([.193,.213,.228,.268,.422,.462,.476,.503])[:,None]
    groove=np.array([0.,0.,.55,1.,1.,.55,0.,0.])[:,None]
    r=1.127-.018*(1.-q)*groove
    p.grid(_xyz(r*np.sin(a),r*np.cos(a),z),STONE,.707+.16*groove*q,True)
    p.lathe([(1.115,.202,.62),(1.136,.206,.83),(1.136,.216,.92),
             (1.122,.223,.71)],48,GILT)
    p.lathe([(1.106,.477,.51),(1.152,.490,.81),(1.162,.503,.97),
             (1.162,.518,.89),(1.144,.529,.66),(1.181,.550,.71),
             (1.202,.563,.91),(1.202,.587,.84),(1.187,.598,.61),
             (1.217,.608,.71),(1.217,.642,.80),(1.198,STEP,.96),
             (1.143,STEP,.83),(.19,STEP,.82)],60)
    p.lathe([(1.101,.663),(1.096,.667),(1.078,.667),(1.074,.663)],60,GILT,.76)

    # The pillar continues from the same stone between the three backs.
    a=np.linspace(0.,tau,37)[None]
    z=np.array([.638,.752,2.09,3.47,4.365,4.457])[:,None]
    r=.303+.006*np.cos(12.*a)
    p.grid(_xyz(r*np.sin(a),r*np.cos(a),z),STONE,.628+.072*np.cos(12.*a),True)
    p.lathe([(.286,4.406,.57),(.319,4.419,.81),(.321,4.449,.71),
             (.355,4.497,.87),(.389,4.512,.99),(.396,4.541,.81),
             (.351,4.561,.61),(.342,4.588,.74),(.307,4.609,.93),
             (.245,4.625,.86),(.0004,4.644,.84)],36)
    p.lathe([(.348,4.558),(.362,4.565),(.362,4.576),(.338,4.583)],36,GILT,.874)


def _hull(mesh,sections,n,x=0.,y=0.):
    """Closed radial collision surface. Adjacent rings share their vertices."""
    q=np.arange(n)*tau/n
    r,z=np.array(sections).T[:,:,None]
    rings=_xyz(x+r*np.cos(q),y+r*np.sin(q),z)
    mesh.face('Collision',rings[0,::-1])
    for base,top in zip(rings,rings[1:]):
        for j in range(n):
            mesh.face('Collision',[base[j-1],base[j],top[j],top[j-1]])
    mesh.face('Collision',rings[-1])


def _guard(mesh,start,end,radius):
    """A closed octagonal section along the extended forearm."""
    t=_unit(end-start)
    a=_unit(np.cross(t,[0.,0.,1.]))
    b=np.cross(t,a)
    angles=np.arange(8)[:,None]*(tau/8.)
    ring=radius*(np.cos(angles)*a+np.sin(angles)*b)
    mesh.face('Collision',start+ring[::-1])
    for i in range(len(ring)):
        mesh.face('Collision',[start+ring[i-1],start+ring[i],end+ring[i],end+ring[i-1]])
    mesh.face('Collision',end+ring)


def _collision(body):
    _hull(body,[(1.416,0.),(1.416,.114),(1.258,.127),(1.258,.161),
                (1.155,.205),(1.171,.489),(1.229,.563),(1.229,STEP+.004),
                (.948,STEP+.004),(.923,1.68),(.88,2.578),(.949,3.057),(.945,3.546),
                (.824,3.748),(.818,4.253),(.815,4.416),(.401,4.42),
                (.401,4.580),(.32,4.644)],24)
    # Keep the gaps between the torches clear instead of inflating the body.
    for k,(x,y,z) in enumerate(FLAMES):
        h=z-ORIGIN[2]
        g=h-SCALE*CUP
        _hull(body,[(.065,g-.515),(.065,g-.151),(.133,g-.099),(.133,g+.112),
                    (.059,g+.159),(.059,h-.268),(.088,h-.247),(.09,h-.214),(.112,h-.163),(.155,h-.121),
                    (.183,h-.078),(.183,h)],10,x-ORIGIN[0],y-ORIGIN[1])
        e=np.array(_point(k,*ELBOWS[k]))-ORIGIN
        hand=np.array(GRIPS[k])+.42*np.array(WRIST)
        end=np.array(_point(k,*hand))-ORIGIN
        _guard(body,e,end,.113)


def build(world):
    """Register the three figures, one pedestal and a separate collision mesh."""
    _materials(world)
    art=sw.Piece('FH_Hekate')
    body=sw.Piece('FH_HekateBody','Proxy')
    _plinth(_Carver(art))
    for k in range(3):
        p=_Carver(art,k)
        head=_Carver(art,k,True)
        _head(head)
        _hair(head)
        _sandals(p)
        _skirt(p)
        cloth=_dress(p)
        _holding(p)
        _resting(p,cloth)
        _torch(p)
    _collision(body)
    art.save(at=ORIGIN)
    body.save(at=ORIGIN)
    count=sum(sw.mesh_records[m.name]['triangles'] for m in (art,body))
    return dict(centre=ORIGIN,height=4.644,radius=1.45,flames=FLAMES,
                placements=2,triangles=count,lights=0)
