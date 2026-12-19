"""Editable gait, work and conversation poses for the district.
Reference axes stay in model space so that every joint rotates about its
anatomical landmark. The exported tracks are parent relative and root free.
"""
from figure import *
def sat(k):return np.clip(k,0.,1.) if isinstance(k,np.ndarray) else max(0.,min(1.,k))
def ease(t):
    x=sat(t)
    return x*x*(3-2*x)
def basis(d,n):
    w=unitrow(d)
    y=unitrow(np.cross(n,w))
    return np.column_stack((w,y,np.cross(w,y)))
def twobone(base,target,pole,A,B):
    axis=target-base
    r=np.linalg.norm(axis)
    d=axis/max(1.e-6,r)
    a=min(A,max(-A,.5*(r*r+A*A-B*B)/max(1.e-6,r)))
    side=unitrow(pole-d*d.dot(pole))
    return base+d*a+sqrt(max(0.,A*A-a*a))*side
LR=[('_l',1),('_r',-1)]
class Rig:
    def __init__(self,a):
        self.a=a;self.k=a.height/1.731
        # The source order differs from Unreal's contiguous parent-first
        # convention. Add two skirt levers and independent eyelids and globes.
        names=[];heads=[];parent=[]
        def visit(i,p):
            name=a.names[i];j=len(names)
            names.append(name);heads.append(a.H[i]);parent.append(p)
            for child in np.flatnonzero(a.parents==i):visit(child,j)
        visit(a.bones['Root'],-1)
        def extra(name,pos,base):
            names.append(name);heads.append(pos);parent.append(names.index(base))
        for i,(s,_) in enumerate(LR):
            extra('globe'+s,a.eye[i],'head');extra('lid'+s,a.eye[i],'head')
        for i in range(8):extra('fold_'+str(i),a.joint('pelvis')+[0.,.01,.055*self.k],'pelvis')
        self.names=names
        self.b=dict(zip(names,range(len(names))))
        self.P=np.array(parent,'i')
        self.H=np.array(heads)
        self.map=np.array([self.b[q] for q in a.names])
        self.W=np.zeros((len(a.W),len(self.P)),'f')
        self.W[:,self.map]=a.W
        self.stride=1.171*self.k
        self.offsets=self.H-np.where((self.P<0)[:,None],0.,self.H[self.P])
    def weight(self,key):
        r=np.zeros(len(self.H),'f');r[self.b[key]]=1.
        return r
class Pose:
    def __init__(self,rig):
        self.rig=rig
        self.J=rig.H.copy()
        self.R=np.repeat(np.eye(3)[None],len(self.J),axis=0)
        self.hold=np.zeros(len(self.R),bool)
    def bone(self,key,rot=None,delta=None,world=False):
        i=self.rig.b[key];p=self.rig.P[i]
        if p<0:
            self.hold[i]=True
            return
        if not self.hold[p]:self.bone(self.rig.names[p])
        self.R[i]=self.R[p] if rot is None else rot if world else self.R[p]@rot
        self.J[i]=self.J[p]+self.R[p]@(self.rig.offsets[i]+(0 if delta is None else delta))
        self.hold[i]=True
    def pos(self,key):
        i=self.rig.b[key]
        if not self.hold[i]:self.bone(key)
        return self.J[i]
    def solve(self):
        for i in np.flatnonzero(~self.hold):
            if not self.hold[i]:self.bone(self.rig.names[i])
        return self
    def local(self):
        inv=np.transpose(self.R[self.rig.P],(0,2,1)).copy()
        inv[0]=np.eye(3)
        r=Rotation.from_matrix(inv@self.R).as_quat()
        p=np.einsum('nij,nj->ni',inv,self.J-np.where((self.rig.P<0)[:,None],0.,self.J[self.rig.P]))
        return np.column_stack((r,p*100.)).astype('f')
    def transform(self,V,N,W):
        m=(W@self.R.reshape(-1,9)).reshape(-1,3,3)
        t=W@(self.J-np.einsum('nij,nj->ni',self.R,self.rig.H))
        return np.einsum('nij,nj->ni',m,V)+t,unitrow(np.einsum('nij,nj->ni',m,N))
    def legs(self,ankles,turn,heels):
        for i,(s,g) in enumerate(LR):
            foot,calf,thigh='foot'+s,'calf'+s,'thigh'+s
            a=self.rig.a
            U=a.joint(calf)-a.joint(thigh)
            L=a.joint(foot)-a.joint(calf)
            target=ankles[i]
            hip=self.pos(thigh)
            knee=twobone(hip,target,np.array([.151*g,1.,0.]),np.linalg.norm(U),np.linalg.norm(L))
            self.bone(thigh,vector_rotation(U,knee-hip)@angle(-turn*g),world=True)
            self.bone(calf,vector_rotation(L,target-knee)@angle(-turn*g),world=True)
            # Calibrating the ankle on the floor takes priority over
            # femur roll. Recover the exact long-axis vectors.
            for key,vec,dest in [(thigh,U,knee-hip),(calf,L,target-knee)]:
                rot=self.R[self.rig.b[key]]
                self.bone(key,vector_rotation(rot@vec,dest)@rot,world=True)
            self.bone(foot,angle(-g*turn)@angle(heels[i],'X'),world=True)
            self.bone('ball'+s,angle(-min(0,heels[i])*.8,'X'))
    def arm(self,s,g,lift,flex,openangle,bring=0.,roll=0.,curl=24.,wrist=0.):
        a=self.rig.a
        upper,lower,hand='upperarm'+s,'lowerarm'+s,'hand'+s
        U=a.joint(lower)-a.joint(upper)
        L=a.joint(hand)-a.joint(lower)
        sourceN=unitrow(np.cross(U,L))
        motion=angle(bring*g)@angle(-openangle*g,'Y')@angle(lift,'X')
        d=motion[:,2]*-1.
        n=motion[:,0]
        self.bone(upper,basis(d,n)@basis(U,sourceN).T)
        bent=motion@angle(flex,'X')@angle(g*min(10.3,openangle+1.8),'Y')
        lowerR=basis(-bent[:,2],n)@basis(L,sourceN).T
        self.bone(lower,self.R[self.rig.b['clavicle'+s]]@lowerR,world=True)
        self.bone(hand,self.R[self.rig.b['clavicle'+s]]@bent@angle(g*roll)@angle(wrist,'X')@angle(-4.3*g,'Y')@bent.T@lowerR,world=True)
        # Fingertips close into the palm. Reduce the index and first knuckles.
        palm=unitrow(a.joint('thumb_03'+s)-a.joint(hand))
        line=unitrow(a.joint('middle_01'+s)-a.joint(hand))
        inward=unitrow(np.cross(palm,line))*g
        for finger,amp in [('index',.66),('middle',.94),('ring',1.16),('pinky',1.29)]:
            for i,part in enumerate([.54,.92,.59]):
                key=finger+'_0'+str(i+1)+s
                dir=unitrow(a.joint(key,True)-a.joint(key))
                self.bone(key,Rotation.from_rotvec(unitrow(np.cross(dir,inward))*radians(amp*part*curl)).as_matrix())
    def look(self,yaw,pitch,tilt=0.,saccade=0.,blink=0.):
        self.bone('neck_01',angle(.38*yaw)@angle(.41*pitch,'X')@angle(tilt*.43,'Y'))
        self.bone('head',angle(.62*yaw)@angle(.59*pitch,'X')@angle(tilt*.57,'Y'))
        for s,g in LR:
            self.bone('globe'+s,angle(saccade+.6*g)@angle(-1.2+.7*sin(radians(yaw*3.)),'X'))
            self.bone('lid'+s,angle(-33.*blink,'X'))
def footpath(t,D,k):
    # Support 58% of a cycle. Swing phase toes clear the stone while
    # travelling a single stride before the next contact.
    f=t%1.
    swing=sat((f-.58)/.42)
    forward=D*(.259-f+ease(swing))
    toes=ease((f-.41)/.174)*(1.-ease((f-.63)/.23))
    heel=ease((f-.8)/.171)*(1.-ease((f-.97)/.08))+(1.-ease((f+.03)/.08))
    pitch=-26.*toes+9.*heel
    h=(.134-.013*toes)*k*sin(radians(max(0.,-pitch)))+.064*k*sin(radians(max(0.,pitch)))
    h+=.046*k*sin(pi*swing)**2
    return forward,h,pitch
# Leave hand-authored prop, counter and children's tracks out of this
# variation. The placement keys are stable even when the model order moves.
STREET_ADULTS=frozenset(('SilkBuyer','Latomos','Dyer','Traveller','Spinner',
    'Baker','Potter','Pilgrim','Spice','Seller','Widow','Clerk','Ceramist',
    'Tavern','Courier','Reader','Cloth','Gardener','Guest','Cook'))

def motion(rig,phase=0.,clip='Walk',role=''):
    a=rig.a;p=Pose(rig);k=rig.k
    t=(phase%1.);u=2*pi*t
    walk=clip=='Walk'
    # A stable gesture pattern per adult. Keep the first and last frames
    # continuous so a long conversation does not have a visible reset.
    pattern=sum((i+1)*ord(ch) for i,ch in enumerate(role))%7
    street=clip in ('Idle','Talk') and (role in STREET_ADULTS or role.startswith('Lane_')
                                     or role==getattr(rig,'street_person',None))
    if street:
        identity=seedfor(role+'/stance')
        rest=u+(identity%31)*tau/31.
        lead=(identity//31)%2
        posture=(identity//62)%5
        lean=sin(rest)*.75+cos(2*rest+.64)*.25
    q=sin(u);c=cos(u)
    step=cos(u-.19)
    ankles=[];heels=[]
    turn=4.8 if walk else 10.
    for i,(s,g) in enumerate(LR):
        J=a.joint('foot'+s)
        y,z,h=footpath(t+.5*i,rig.stride,k) if walk else (.062*k*g,0.,0.)
        ankles.append(np.array([(.074 if walk else .124)*k*g,.012*k+y,J[2]+.012*k+z]))
        heels.append(h)
    if walk:
        offset=[.033*q,-.002,-.024-.020*cos(2*u-.29)]
        p.bone('pelvis',angle(6.*step)@angle(2.7*q,'Y'),np.array(offset)*k)
        p.bone('spine_01',angle(-5.8*step)@angle(-2.5*q,'Y')@angle(-3.,'X'))
        p.bone('spine_02',angle(-4.*step))
        p.bone('spine_03',angle(-3.2*step)@angle(1.8,'X'))
        p.look(6.4*step,-3.-1.*sin(2*u),-1.1*q)
    else:
        s2=sin(u*2+.35);s3=sin(3*u-.6)
        offset=[.016+.012*q,.003*s2,-.009-.002*c]
        if street:
            offset[0]=(.015 if lead else -.015)+.016*lean
            offset[1]+=.006*cos(rest)
            offset[2]-=.0028*(1.-lean)
        p.bone('pelvis',angle(4.+1.4*q)@angle(1.6+.82*q,'Y'),np.array(offset)*k)
        p.bone('spine_01',angle(-4.+1.2*s2)@angle(-2.3-.46*q,'Y')@angle(-.77*s3,'X'))
        p.bone('spine_02',angle(-2.1*q))
        talk=clip=='Talk'
        p.bone('spine_03',angle(-1.78*s2)@angle(-.62*s3,'X'))
        B=lambda center:ease((t-center+.014)/.013)*(1.-ease((t-center)/.022))
        if street:
            # The eyes start a glance before the chin follows. Offset
            # blinks across the cast so a group doesn't blink in unison.
            dart=3.7*tanh(3.8*sin(2.*rest+.83))+1.38*sin(5.*rest)
            pause=(identity%19)/190.
            blink=B(.192+pause)+B(.743+pause)
            p.look((5.8 if talk else 8.+pattern*1.48)*sin(rest+.34)+2.8*s3,
                   -.83-posture*.74+2.48*sin(2*rest)+(2.21*sin(5*u) if talk else lean),
                   2.6*cos(rest)+1.44*lean,dart,blink)
        else:
            p.look((6.3 if talk else 10.+pattern*1.05)*sin(u+.49)+3.*s3,-5.+2.*s2+(3.*sin(5*u) if talk else 1.4*s3),2.9*c,4.*s3+2.*sin(7*u),B(.272)+B(.823))
    p.legs(ankles,turn,heels)
    for i,(s,g) in enumerate(LR):
        if walk:p.arm(s,g,-7.-19.*g*step,20.+7.*g*step,15.,1.,roll=8.,curl=19.,wrist=-6.)
        elif street and clip=='Talk' and i==lead:
            beat=ease(.49+.48*sin(u-.52)+.163*sin(3*u-.15))
            p.arm(s,g,-7.+(17.+4.*q)*beat,27.+(49.+3.*posture)*beat,
                  15.+4.*beat,(18.+10.*c)*beat,
                  roll=6.-(36.+posture*6.)*beat,curl=26.-18.*beat+5.*s2,
                  wrist=2.+5.*cos(2.*rest))
        elif street:
            if i!=lead and posture in (1,3):
                p.arm(s,g,-6.+1.6*lean,54.+6.*cos(rest),18.+1.4*lean,
                      38.+3.*s2,roll=8.+3.*q,curl=27.+4.*s2,wrist=-6.)
            elif clip=='Talk' and posture>=2:
                f=ease(.37+.52*sin(u+.91)+.15*s2)
                p.arm(s,g,-8.+5.*f,22.+37.*f,14.+6.*f,12.+17.*f,
                      roll=-24.*f,curl=19.+8.*s2,wrist=-2.+5.*f)
            else:
                p.arm(s,g,-8.+2.2*g*lean-1.25*posture,15.+3.4*posture+4.1*g*cos(rest),
                      14.7+1.62*(i==lead)+1.3*g*lean,2.+3.4*g*lean,
                      roll=3.+3.1*posture+4.*s3,curl=17.+3.7*posture+2.9*s2,wrist=-2.+3.*g*c)
        elif clip=='Talk' and i==pattern%2:
            f=ease(.56+.53*sin(u-.62)+.19*s3)
            p.arm(s,g,-6.+(16.+6*q)*f,24.+(56.+14*s3)*f,17.+7.*f,(24.+12*c)*f,roll=-41.*f,curl=18.+9*s2,wrist=6.*f)
        elif clip=='Talk' and pattern in (2,4,6):
            f=ease(.276+.57*sin(u+.75)+.2*s2)
            p.arm(s,g,-7.+f*18.,22.+f*45.,15.+7.*f,18.*f,roll=-38.*f,curl=15.+9.*s2,wrist=2.)
        elif clip=='Idle' and i==1 and pattern in (1,4):
            p.arm(s,g,-9.+1.9*q,62.+4.*c,21.+1.24*q,48.+3.*s2,roll=2.,curl=26.+2.*s2,wrist=-3.)
        else:p.arm(s,g,-9.+1.3*g*s2,19.+1.5*s3,14.+.78*q,2.,roll=5.,curl=23.+2.*s2,wrist=-4.)
    for j in range(8):
        # Front and back folds are pushed by the forward and trailing
        # knees, with damping as they cross. Lateral folds follow nearer leg.
        x,y=sin(j*pi/4),cos(j*pi/4)
        ql=step*x
        front=y*abs(step)
        p.bone('fold_'+str(j),angle((12.*ql+14.*front+3.4*q*x+3.5*(1-step**2)) if walk else 3.5*x+.6*s2,'X')@angle(.6*sin(u+4*x),'Y'))
    return p.solve()
if __name__=='__main__':
    r=Rig(Human())
    for phase in np.arange(0,1,.125):
        p=motion(r,phase)
        print('t',phase,*[k+str(np.round(p.pos(k+'_l'),3)) for k in ['calf','foot','lowerarm','hand','index_03','pinky_03']])
