"""Clothed players and neighbours in the lane by the well.

A child rig starts from its own MPFB child landmarks. The eight directional
fold bones, two-bone legs, face and hand topology use the district format.
Only the head, neck and hands are exported from the base human mesh.
"""
from functools import lru_cache
import gzip,json
from math import pi,sin,cos,sqrt
import numpy as np
from figure import data,target
from human_sources import BASE,COMMIT
from stonework import ART,OUT,digest,writebytes
from tailor import Outfit,angle,LR,Pose,ease,unitrow,color,between,quatrow
from wardrobe import Person

# Pinned CC0 shape data, from the same revision as the base faces and rig.
CACHE=OUT/'Square'
SHAPES={
 'african-male-child':'578c3aad252de0868da7445d095f5acd8925b182c80812154065a37687c29b72',
 'asian-male-child':'f2a9d1ba67aa79b613ff4ce245787b1ff2c7420f34d63bc7cfb5df2950b623e2',
 'caucasian-male-child':'18188350f6cfca20725f4057ba207ac5c7c759bfcc5badb212edabfd8563a544',
 'african-female-child':'71478670a8285dc6469e10e74e4746c75fef0592190e4eb3a63130178e4fd865',
 'asian-female-child':'3791c73a4a0e05e475d88341ce32f29a6eeefb054217e900497a1723e89bf70d',
 'caucasian-female-child':'ad1ce6b7955e4d610b75648ebdcc456cc8aa7e9e46af399f65265164ea39c844'
}
def measures():
    dest=ART/'Measures'
    dest.mkdir(exist_ok=True,parents=True)
    record=[]
    for key,expected in SHAPES.items():
        name=key+'.target.gz'
        path=dest/name
        url=BASE+'src/mpfb/data/targets/macrodetails/'+name
        if path.is_file():
            blob=path.read_bytes()
        else:
            import requests
            for attempt in range(3):
                try:
                    reply=requests.get(url,timeout=40)
                    reply.raise_for_status()
                    blob=reply.content
                    break
                except requests.RequestException:
                    if attempt==2:raise
        if digest(blob)!=expected:raise ValueError('Shape source changed '+name)
        gzip.decompress(blob)
        writebytes(path,blob)
        record.append(dict(name=name,url=url,sha256=expected,bytes=len(blob)))
    sources=dict(source='MakeHuman Community, MPFB2',revision=COMMIT,
                 license='CC0 1.0',licensePage=BASE+'LICENSE.md',files=record)
    path=dest/'source.json'
    if not path.exists() or json.loads(path.read_text('utf8'))!=sources:
        writebytes(path,(json.dumps(sources,ensure_ascii=False,indent=1)+'\n').encode('utf8'))

@lru_cache(None)
def form(key):
    path=ART/'Measures'/(key+'.target.gz')
    raw=path.read_bytes()
    if digest(raw)!=SHAPES[key]:raise ValueError(key)
    a=np.fromstring(gzip.decompress(raw).decode('ascii'),sep=' ').reshape(-1,4)
    return a[:,0].astype('i'),a[:,1:4]

class Child:
    def __init__(self,gender,height,mix,features):
        v,self.groups,self.names,self.parents,H,T,self.W,self.uv,self.uvw=data()
        v=v.copy()
        assert abs(sum(mix)-1)<1.e-8
        for key,weight in zip(('caucasian','asian','african'),mix):
            ids,d=form(key+'-'+gender+'-child')
            v[ids]+=d*weight
        for key,weight in features.items():
            ids,d=target(key)
            v[ids]+=d*weight
        self.real=np.unique(self.groups['body'])
        self.height=height
        self.gender=gender
        foot=v[self.real,1].min()
        self.scale=height/(v[self.real,1].max()-foot)
        self.V=(v[:,[0,2,1]]-[0.,0.,foot])*self.scale
        self.H=np.array([self.V[i].mean(0) for i in H])
        self.T=np.array([self.V[i].mean(0) for i in T])
        self.eye=[self.V[np.unique(self.groups['joint-'+side+'-eye'])].mean(0) for side in 'lr']
        self.bones={key:i for i,key in enumerate(self.names)}
    def joint(self,key,end=False):
        return (self.T if end else self.H)[self.bones[key]]
    def quads(self,name='body'):
        return self.groups[name][:,::-1]

PLAYERS=('GameRed','GameBlue','GameYellow')
SEATED=('CourtyardElder','CourtyardGuest','LintelReader','LintelDyeworker')

def young(index):
    gender,height,mix,features=[
        ('female',1.288,(.82,.1,.08),{'mouth-angles-up':.38,'head-round':.23}),
        ('male',1.352,(.65,.21,.14),{'head-oval':.19,'mouth-angles-up':.24,'nose-point-up':.12}),
        ('male',1.196,(.58,.08,.34),{'head-round':.32,'mouth-angles-up':.36,'chin-width-incr':.12})
    ][index]
    return Child(gender,height,mix,features)

def players(index,kit=None):
    a=young(index)
    skin,dye,trim,lining,hair,eyes,cut,hem,boot=[
        (1,0xad4832,0xeab563,0x553f32,0x432623,0x573924,'short',.468,.18),
        (0,0x3d7079,0xf1d5a6,0x794738,0x2f1c13,0x4e3427,'short',.579,.205),
        (2,0xc6893d,0x704433,0x5f6457,0x28201a,0x603318,'curly',.535,.16)
    ][index]
    name=PLAYERS[index]
    if kit:
        name,dye,trim,hair=kit
    o=Outfit(name,a,skin=skin,dye=dye,band=trim,lining=lining,
             hair=hair,eyes=eyes,leather=(0x573428,0x543527,0x67432f)[index])
    # Ear, temple, brow and hair scales follow the head rather than the
    # overall stature. The child landmark set has wider eyes and cranium.
    k=o.k
    o.k=k*1.31
    o.exposed()
    o.k=k*1.19
    o.brows();o.eyeset();o.hairline(cut)
    if index==0:
        # Two small plaits with woven ties behind the ears, carried on
        # the head bone. Leave space around the neck for a sideways turn.
        eye=np.mean(a.eye,axis=0)
        for sign in (-1,1):
            v=np.linspace(0.,1.,23)
            def anchor(t):
                return eye+o.k*np.stack([sign*(.066+.016*t),-.118+.013*t,-.016-.133*t],-1)
            for lock in range(3):
                phase=5*pi*v+2*pi*lock/3.
                xyz=anchor(v)+o.k*np.stack([.006*np.sin(phase),.006*np.cos(phase),.002*np.sin(phase)],-1)
                o.tube('Lock',xyz,'head',o.k*(.008-.003*v),o.hair*(.78+.19*lock),n=7,tag='plait')
            for h in (.835,.873):
                o.bead('Brocade',anchor(np.array(h)),'head',o.k*np.array([.014,.014,.0046]),o.band,n=14,m=6,tag='plait')
    o.k=k
    o.trunk(hem,index==0,False,True)
    o.sleeves();o.boots(boot)
    # Widen the pleated hem beneath a free-running knee.
    for tag in ('tunic','hem','braid'):
        for b in o.pieces[tag]:
            mat,v,w,tex,tri,c,n=o.buffers[b]
            grow=ease((a.joint('pelvis')[2]-v[:,2])/(.248*k))
            v[:,0]*=1.+.152*grow
            v[:,1]*=1.+.114*grow
    o.rig.stride=1.578*k
    return o

# Seat deck and bench center in the local view. Each pair sits on a
# shared plank. Their hips are set squarely on the wood at every frame.
DECK=.431
HIP=DECK+.101
SEATED_PEOPLE=(
    Person(SEATED[0],62,1.709,4,0x547064,.484,0x9a8b79,0x684936,mass=.058,
           beard=.81,trim=0xb89663,cut='receding',hose=0x644632,boot=.171),
    Person(SEATED[1],34,1.678,3,0x8c4433,.362,0x472c23,0x493424,
           scarf=0xc8a575,trim=0xd7b373,hose=0x58483c,boot=.152),
    Person(SEATED[2],44,1.721,2,0x5b526e,.495,0x402c21,0x594636,form=(.63,.26,.11),
           beard=.34,trim=0xbd8e55,hat=0xa08b68,hose=0x6f503d,boot=.21),
    Person(SEATED[3],28,1.751,0,0xa66837,.487,0x4c2c22,0x735733,
           cut='curly',trim=0xdac891,hose=0x474e43,boot=.182))
def hip_offset(o):
    return np.array([0.,-.033,HIP])-np.array([0.,*o.a.joint('thigh_l')[1:]])

def seated(index):
    """Re-cut the lower panels over the bent thighs, keeping wool pleats,
    piping and the belt seam. The rear folds rest on the seat. There is no
    standing hem passing through the board and no change in shoe height.
    """
    return fit_bench(SEATED_PEOPLE[index](),index)


def fit_bench(o,index):
    """Drape a dressed figure over a plank at DECK in its own frame."""
    k=o.k
    shift=hip_offset(o)
    mid=o.a.joint('pelvis')[2]
    join=mid+.077*k
    low=o.hem*k
    side=.424*k
    forward=side-.033
    # (distance down the original skirt, front/back y, front/back z, half width)
    hem=.205 if index==1 else .337
    stations=np.array([
        (0.,.146*k+shift[1],-.111*k+shift[1],join+shift[2],join+shift[2],.184*k),
        (.12,forward*.745,-.125,.658,.565,.202*k),
        (.25,forward+.029,-.145,.643,.489,.220*k),
        (.39,forward+.087,-.141,.612,DECK+.008,.235*k),
        (.52,forward+.106,-.059,.577,DECK+.004,.248*k),
        (.64,forward+.103,.143,.534,DECK+.005,.250*k),
        (.77,forward+.106,.267,.471,DECK+.012,.241*k),
        (.91,forward+.121,.306,.402,hem+.048,.234*k),
        (1.,forward+.133,.298,hem,hem-.012,.232*k)
    ])
    for tag in ('tunic','braid'):
        for i in o.pieces[tag]:
            mat,V,W,T,F,C,N=o.buffers[i]
            factor=np.clip((join-V[:,2])/(join-low),0.,1.)
            if not np.any(factor):continue
            t=ease(factor/.137)
            projected=np.column_stack([np.interp(factor,stations[:,0],curve) for curve in stations[:,1:].T])
            yfront,yback,zfront,zback,width=projected.T
            angle0=np.arctan2(V[:,0]/(.211*k),(V[:,1]-.018*k)/(.161*k))
            x=np.sin(angle0);y=np.cos(angle0)
            x0=np.sign(x)*np.abs(x)**.55
            f=.5+.5*np.sign(y)*np.abs(y)**.48
            r=.004*np.cos(angle0*29.+factor*5)*k+.005*np.cos(angle0*13.-factor*8)*k
            # Preserve the original hem stripe, with a slight wave.
            h=f*zfront+(1.-f)*zback+(.005*np.sin(8.*angle0)+.005*np.cos(3.*angle0))*factor
            h=np.where((factor<.75)&(f<.48),np.maximum(DECK+.002,h),h)
            pt=np.column_stack([x0*(width+r),yback+(yfront-yback)*f+r*y,h])-shift
            V=between(V,pt,t)
            W=between(W,o.rig.weight('pelvis'),t)
            from tailor import normals
            o.buffers[i]=(mat,V,W,T,F,C,normals(V,F))
    return o

def leg_targets(o,index):
    foot=[]
    for s,g in LR:
        j=o.a.joint('foot'+s)
        z=j[2]+.0111*o.k
        # Set the ankle a little ahead of the knee. The leg solver bends
        # both knees with the correct femur and shin lengths.
        front=.419*o.k+.033+(.045 if g==(1 if index%2 else -1) else -.017)
        x=.134*o.k*g+(.023 if index==1 else -.008)
        foot.append(np.array([x,front,z]))
    return foot

def rest_hand(o,p,s,g,index):
    """Place one hand across the wool on the knee. Solve the elbow
    from this wrist, leaving the other arm free to gesture."""
    from motion import basis,twobone
    from scipy.spatial.transform import Rotation
    a=o.a
    upper,lower,hand='upperarm'+s,'lowerarm'+s,'hand'+s
    target=np.array([g*(.131 if index==0 else .133),.248+.021*(index%2),(.694,0.,.690,.6865)[index]])
    A=p.pos(upper)
    U=a.joint(lower)-a.joint(upper)
    V=a.joint(hand)-a.joint(lower)
    normal=np.cross(U,V)
    elbow=twobone(A,target,np.array([g*.78,-1.,-.57]),np.linalg.norm(U),np.linalg.norm(V))
    pole=np.cross(elbow-A,target-elbow)
    p.bone(upper,basis(elbow-A,pole)@basis(U,normal).T,world=True)
    p.bone(lower,basis(target-elbow,pole)@basis(V,normal).T,world=True)
    fingers=a.joint('middle_01'+s)-a.joint(hand)
    across=a.joint('index_01'+s)-a.joint('pinky_01'+s)
    along=np.array([g*(-.32 if index==0 else -.054),1.,-.038])
    palm=basis(along,np.array([-g,0.,.22 if index==0 else .29]))@basis(fingers,across).T
    p.bone(hand,palm,world=True)
    p.bone('thumb_01'+s,angle(22.,'X')@palm,world=True)
    for finger,dip in zip(('index','middle','ring','pinky'),(3.,4.,4.,4.)):
        axis=unitrow(np.cross(along,np.array([0.,0.,-1.])))
        for i,q in enumerate((.37,.57,.67)):
            name=finger+'_0'+str(i+1)+s
            p.bone(name,Rotation.from_rotvec(axis*dip*q*pi/180.).as_matrix()@p.R[o.rig.P[o.rig.b[name]]],world=True)

def sitter(o,index,t):
    p=Pose(o.rig)
    u=2*pi*t
    side=-1. if index%2==0 else 1.
    # The elder listens as his companion explains herself. The
    # reader briefly follows the runners approaching from the right.
    breath=sin(2.*u+.8)
    listen=ease((sin(u-.22)+.6)/1.5)
    nod=sin(5.*u+.27)
    watch=ease((cos(u+.44)-.17)/.72) if index==2 else 0.
    p.bone('pelvis',delta=hip_offset(o))
    twist=side*(6.3+9.*listen+3.*watch)
    p.bone('spine_01',angle(twist*.46)@angle(-3.3-.64*breath,'X'))
    p.bone('spine_02',angle(twist*.34)@angle(-2.-1.1*sin(u),'X'))
    p.bone('spine_03',angle(twist*.25)@angle(.73*breath,'X')@angle(.92*sin(u),'Y'))
    blink=lambda s:ease((t-s+.024)/.023)*(1.-ease((t-s)/.029))
    glance=side*(15.+31.*listen)
    if index==0:glance=side*(31.+19.*listen)
    if index==2:glance+=(side*58.-glance)*watch
    p.look(glance+2.*nod,3.9-2.2*cos(u)+(1.1 if index%2 else 2.7)*nod-2.6*watch,
           1.19*sin(2*u),side*(4.9+1.7*sin(6*u)),blink(.23)+blink(.77))
    p.legs(leg_targets(o,index),9.,[0.,0.])
    for j,(s,g) in enumerate(LR):
        active=j==(index%2)
        if not active and index!=1:
            rest_hand(o,p,s,g,index)
            continue
        offer=ease((sin(u-.58+index*.59)+.12)/1.1) if active else 0.
        if index==0:offer*=.58
        if index==2:offer*=1.-watch
        if index==1 and not active:offer=.56*ease((sin(u-.68)+.34)/1.4)
        lift=12.+4.*offer+.68*sin(2.*u+g)
        elbow=(76.,74.,78.,81.)[index]+offer*(27.+6.*sin(4.*u))
        if index==1 and not active:
            p.arm(s,g,13.+3.*offer,80.+18.*offer,18.+1.8*offer,8.+1.*offer,
                  roll=-21.-offer*41.,curl=22.+3.*breath,wrist=-1.-offer*3.)
        else:
            p.arm(s,g,lift,elbow,17.+1.5*g+6.*offer,(11.+2.*offer if index==1 else 13.+7.*offer),
                  roll=-21.-offer*42.,curl=21.+2.8*breath-9.*offer,wrist=-1.-offer*3.)
    return p.solve()


def running_step(rig,t,short=1.):
    """A short, quick chase gait. One leg supports the body for 38 percent
    of a stride. In the remaining 12 percent before the opposite contact
    both feet are clear of the stone. Positive heel pitches raise the toe.
    """
    q=t%1.
    k=rig.k
    lift=ease((q-.24)/.18)*(1.-ease((q-.51)/.26))
    heel=ease((q-.81)/.164)*(1.-ease((q-.971)/.078))+(1.-ease((q+.029)/.078))
    swing=max(0.,min(1.,(q-.385)/.615))
    f=rig.stride*(.19-q+ease(swing))-.084*k*sin(pi*swing)**2
    pitch=short*(-39.*lift+7.*heel)
    h=(.137-.021*lift)*k*sin(pi/180.*max(0.,-pitch))+.069*k*sin(pi/180.*max(0.,pitch))
    h+=short*k*(.102+.054*cos(swing*pi))*sin(pi*swing)**2
    return short*f,h,pitch

def runner(o,index,t,short=1.):
    u=2*pi*t
    q=sin(u)
    step=cos(u-.17)
    k=o.k
    p=Pose(o.rig)
    a=o.a
    feet=[];heels=[]
    for i,(s,g) in enumerate(LR):
        f,z,h=running_step(o.rig,t+i*.5,short)
        feet.append(np.array([.078*k*g,.019*k+f,a.joint('foot'+s)[2]+.0116*k+z]))
        heels.append(h)
    # Derive the oscillation limit from this child's leg lengths rather
    # than assuming that an adult stride will reach the stance foot.
    p.bone('pelvis',angle(7.*short*step)@angle(2.6*short*q,'Y'),k*np.array([.019*short*q,-.005,-.073+.029*short*cos(2*u+.61)]))
    lowest=0.
    for i,(s,g) in enumerate(LR):
        thigh=a.joint('thigh'+s)
        knee=a.joint('calf'+s)
        limit=np.linalg.norm(thigh-knee)+np.linalg.norm(knee-a.joint('foot'+s))-.003
        delta=p.pos('thigh'+s)-feet[i]
        lowest=max(lowest,delta[2]-sqrt(max(0.,limit**2-np.dot(delta[:2],delta[:2]))))
    p.J[o.rig.b['pelvis'],2]-=lowest
    p.hold[o.rig.b['thigh_l']]=p.hold[o.rig.b['thigh_r']]=False
    p.bone('spine_01',angle(-7.1*step)@angle(-3.*q,'Y')@angle(-6.-index,'X'))
    p.bone('spine_02',angle(-5.*step)@angle(-2.,'X'))
    p.bone('spine_03',angle(-4.1*step)@angle(.52,'X'))
    p.look(9.1*step,4.-1.4*sin(2*u),-1.47*q)
    p.legs(feet,4.2,heels)
    for i,(s,g) in enumerate(LR):
        p.arm(s,g,2.-20.*g*step,59.+11.*g*step,16.+1.7*index,11.,
              roll=-18.,curl=38.+3.*q,wrist=-4.)
    return knee_fold(o,p)

def reach(o,index,t):
    # The tagger reaches forward, makes contact with a sleeve and draws
    # the arm back. The independent leg track fades with travel speed.
    # Store a shorter gait and its folds on the lower body. Pose()
    # samples those at footfall phase and the arms at gesture phase.
    p=runner(o,index,t,.54)
    p.hold[2:o.rig.b['thigh_l']]=False
    hands=(1.-cos(2.*pi*t))*.5
    bearing=1. if index==1 else -1.
    # Each player always tags the next one. The tallest (blue)
    # reaches down to the smallest, who leans further for the return.
    tilt,lift,flex,bring=[(-9.,74.,34.,5.),(-13.,75.,35.,8.),(-14.,87.,38.,7.)][index]
    p.bone('spine_01',angle(3.*bearing*hands)@angle(tilt*hands,'X'))
    p.bone('spine_02',angle(bearing*2.*hands))
    p.bone('spine_03',angle(2.1*hands,'X'))
    p.look(-6.*bearing*hands,1.-hands*2.)
    for s,g in LR:
        if g==bearing:
            p.arm(s,g,6.+hands*lift,43.-hands*flex,14.-hands*7.,hands*bring,
                  roll=-23.-hands*42.,curl=22.-hands*17.,wrist=3.)
        else:
            p.arm(s,g,2.-hands*23.,26.+hands*18.,15.+hands*7.,3.,roll=-5.,curl=32.,wrist=-4.)
    return p.solve()

def knee_fold(o,p):
    # The fabric follows the leading knee and leaves the trailing leg
    # room on the back side of the skirt. Unlike a fixed-phase kick this
    # also works while waiting for the next turn or touching a sleeve.
    pelvis=p.R[o.rig.b['pelvis']]
    theta=[]
    for side,_ in LR:
        axis=pelvis.T@(p.pos('calf'+side)-p.pos('thigh'+side))
        theta.append(np.degrees(np.arctan2(axis[1],-axis[2])))
    for j in range(8):
        x,y=sin(j*pi/4),cos(j*pi/4)
        base=theta[0] if x>0 else theta[1]
        front=max(theta)
        back=min(theta)
        target=(front-7.) if y>0.98 else (back-4.) if y<-.98 else (
              .74*base+.26*front-5. if y>.25 else .72*base+.28*back-6. if y<-.25 else base-5.)
        p.bone('fold_'+str(j),angle(target,'X')@angle(-2.5*x,'Y'))
    return p.solve()
