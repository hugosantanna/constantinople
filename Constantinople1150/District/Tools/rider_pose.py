"""Saddle, mount and dismount keys for the existing Wayfarer skeleton.

Work in the mount's +Y forward frame in metres. Store sparse local joints
so the same traveller retains his expression, blinking, hair and cloak.
There is no second human figure when changing from the street to the seat.
"""
from pathlib import Path
import struct
import numpy as np
from scipy.interpolate import PchipInterpolator
from bakers import reach
from motion import LR, Pose, angle, ease, twobone, vector_rotation
from riding_art import BOOT, GRIP, SEAT

V=np.array
# Each approach is authored in a reflected coordinate system. The file's
# actual leg lengths and asymmetries are retained in either direction.
MOUNT_SECONDS=1.68
BOARD_OFFSET=.798
BASE=V(SEAT)*.01
HAND=V(GRIP)*.01
IRON=V(BOOT)*.01


class Traveller:
    """Consult the shipped bind, without rebuilding or duplicating the mesh."""
    def __init__(self,path):
        self.k=1.712/1.731
        self.a=self
        with Path(path).open('rb') as f:
            token,n,materials,lods=struct.unpack('<4i',f.read(16))
            assert token==115071 and 64<n<=255
            self.names=[]
            self.P=np.zeros(n,dtype='i')
            self.H=np.zeros((n,3))
            self.offsets=np.zeros_like(self.H)
            for i in range(n):
                name,j,*offset=struct.unpack('<32si3f',f.read(48))
                self.names.append(name.rstrip(b'\0').decode('ascii'))
                self.P[i]=j
                self.offsets[i]=V(offset)*.01
                self.H[i]=self.H[j]+self.offsets[i]
        self.b={k:i for i,k in enumerate(self.names)}
        assert self.names[0]=='Root' and 'HeldLoaf' in self.b
        self.indices=[i for i,k in enumerate(self.names) if
                      k.startswith(('spine_','clavicle','upperarm','lowerarm','hand','index_',
                         'middle_','ring_','pinky_','thumb_','thigh','calf','foot','ball',
                         'fold_','gore_')) or k=='pelvis']

    def joint(self,key):
        return self.H[self.b[key]]


def path(rows):
    a=np.array(rows)
    return PchipInterpolator(a[:,0],a[:,1:])


# weight into near iron, rise on the near leg, pass the far boot *over*
# the croup, lower into the seat, then take the second stirrup.
HIPS=path([
    (0.,BOARD_OFFSET,-.038,.922,52.,2.,0.),
    (.16,.708,-.051,.893,58.,11.,-4.),
    (.31,.596,-.036,.912,55.,21.,-8.),
    (.39,.536,-.029,.864,46.,26.,-11.),
    (.54,.358,-.059,1.262,22.,29.,-13.),
    (.63,.235,-.086,1.359,9.,36.,-10.),
    (.715,.095,-.093,1.364,-9.,35.,-6.),
    (.83,.019,-.084,1.312,-10.,24.,-.86),
    (.917,.0,-.064,1.237,-3.,15.,0.),
    (1.,*BASE,0.,7.,0.)])
NEAR=path([
    (0.,.88,.104,.071,48.,0.),(.112,.786,.101,.107,44.,-4.),
    (.214,.581,.072,.425,27.,-13.),(.30,.387,-.019,.56,16.,-13.),
    (.365,*IRON,-11.,3.),(1.,*IRON,-11.,3.)])
FAR=path([
    (0.,.688,-.168,.071,53.,0.),(.375,.688,-.168,.071,53.,0.),
    (.46,.644,-.189,.234,53.,-36.),(.54,.619,-.346,.536,25.,-59.),
    (.619,.558,-.659,.974,-12.,-68.),(.693,.108,-.771,1.304,-64.,-74.),
    (.745,-.357,-.644,1.166,-81.,-63.),(.819,-.49,-.382,.819,-57.,-38.),
    (.901,-.423,-.017,.591,-26.,-13.),(.943,-.352,-.023,.566,-17.,-12.),
    (1.,-IRON[0],*IRON[1:],11.,3.)])
NEAR_HAND=path([
    (0.,.703,.232,.86),(.208,.353,.237,1.112),(.346,.144,.131,1.221),
    (.65,.137,.131,1.227),(.815,.094,.249,1.409),(1.,*HAND)])
FAR_HAND=path([
    (0.,.559,-.086,.882),(.164,.382,-.201,1.041),(.331,.109,-.239,1.218),
    (.45,.133,-.239,1.231),(.626,.202,-.071,1.469),
    (.805,-.091,.181,1.364),(1.,-HAND[0],*HAND[1:])])


# Each mount has its own hand, boot and pelvis tracks. Keep the original
# keys as the default so the bakery and Hippodrome use their original fit.
DONKEY=(HIPS,NEAR,FAR,NEAR_HAND,FAR_HAND)


def stirrup(p,s,g,side,phase,fit=DONKEY):
    foot,calf,thigh='foot'+s,'calf'+s,'thigh'+s
    key=p.rig.joint
    U=key(calf)-key(thigh)
    L=key(foot)-key(calf)
    hip=p.pos(thigh)
    near=side==g
    x,y,z,turn,tip=fit[1 if near else 2](phase)
    ankle=V((side*x,y,z))
    turn*=side
    # The far knee opens at the hip to clear the back of the seat.
    push=ease((phase-.435)/.23)*(1.-ease((phase-.741)/.186)) if not near else 0.
    bend=angle(turn)@V([.49*g,1.,.0])
    bend=bend*(1.-push)+V([.43*g,-.04,.78])*push
    knee=twobone(hip,ankle,bend,np.linalg.norm(U),np.linalg.norm(L))
    for name,src,goal in [(thigh,U,knee-hip),(calf,L,ankle-knee)]:
        rest=angle(turn)@angle(-push*44.*g,'Y')
        p.bone(name,vector_rotation(rest@src,goal)@rest,world=True)
    p.bone(foot,angle(turn)@angle(tip,'X'),world=True)
    p.bone('ball'+s,angle(-min(0.,tip)*.33,'X'))


def tunic(p,side,t):
    # Pull the front up over the bow and part the hem over the two knees.
    # Leave the lower rear edge spread along the blanket, under the mantle.
    for j in range(8):
        row=min(j,8-j)
        g=1 if j<=4 else -1
        over=ease((t-.19)/.414)
        up=ease((t-(.11 if g==side else .393))/.35)
        f=up if row in (1,2) else over
        out=(.0,.121,.145,.091,.0)[row]*f
        ahead=(.106,.099,.035,-.016,-.034)[row]*f
        rise=(.321,.186,.074,.127,.232)[row]*f
        p.bone('fold_'+str(j),angle((15.,8.,3.,-5.,-6.)[row]*f,'X'),V([g*out,ahead,rise]))
    for j in range(5):
        p.bone('gore_'+str(j),angle(-31.*ease((t-.367)/.254),'X'),
               V([0.,-.041,.007])*ease((t-.361)/.297))


def pose(h,side,t,fit=DONKEY):
    p=Pose(h)
    p.errors=[]
    p.targets={}
    x,y,z,twist,lean,roll=fit[0](t)
    mid=V([side*x,y,z])
    p.bone('pelvis',angle(twist*side)@angle(-lean*.17,'X')@angle(roll*side,'Y'),
           mid-h.joint('pelvis'))
    for j,gain in enumerate([.25,.26,.32]):
        p.bone(f'spine_0{j+1}',angle(-lean*gain,'X'))
    for s,g in LR:
        stirrup(p,s,g,side,t,fit)
        p.bone('clavicle'+s,angle(g*(9.+.246*lean))@angle(g*2.7,'Y'))
        at=fit[3 if g==side else 4](t)
        at[0]*=side
        grip=ease((t-.651)/.293)
        wrist=angle(twist*side)@V([-.272*g,.59+.18*grip,-.81+.19*grip])
        back=angle(twist*side)@V([g,.32,.93-.8*grip])
        reach(p,s,g,at,wrist,back,63.+21.*grip,elbow=-.17,thumb=81.,lower=.53)
    tunic(p,side,t)
    return p.solve()


def frames(h,side,count=51,fit=DONKEY):
    return np.stack([pose(h,side,t,fit).local()[h.indices] for t in np.linspace(0.,1.,count)])
