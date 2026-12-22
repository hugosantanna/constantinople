"""The visitor's saddled bay for the Galata ride, on the 49-joint mount rig.

The accepted stable bay is read from Horse-Game.npz and never written. Its
recorded stall stance is inverted to the sculpt's own square rest stance, so
each leg swings in one vertical plane. Saddle, irons and reins follow
riding_art.py, lifted 40 cm and fitted to this animal's measured barrel.
Tack and joints are in centimetres, horse vertices in metres. +Y is forward
and +X is the horse's left.
"""
from collections import defaultdict
from functools import lru_cache
from math import cos,pi,sin,tau
import json
import struct

import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import csr_matrix,diags
from scipy.spatial import cKDTree

import ensemble
import shore_pack_art as pack
import stonework as sw
from atelier_mesh import Master,fix_corners
from monastery_craft import tube
from shore_pack_art import Animal,between,ink,norm
from stable_horses import FABRIC,GAME,reduced_corners
from stable_motion import FLIP,rise

KEY='GT_RidingHorse'
STRIDE=144.
WOOL,TACK,BRASS,LINE='GT_SaddleWool','GT_Tack','GT_Brass','GT_Reins'
LIFT=40.27
# The ring lies on the corner of the lips. Reins leave from its rear edge.
RING=np.array((5.95,135.3,142.3))
BIT=(6.2,133.2,141.6)
GRIP=(12.8,31.,188.)
BOOT=(36.,4.,94.)
SEAT=(0.,-6.,165.)
BOW=(11.7,11.,158.)

# x, then (y,z) for each joint, from the contours of the approved sculpt.
FORE=(14.,((66,108),(48.5,87.5),(59.7,50),(60,19),(68.4,0)))
HIND=(16.3,((-66,126),(-46,98),(-77.5,56.5),(-81.2,19.5),(-74.8,0)))


def anchors():
    points=dict(Root=(0,0,0),PackWithers=(0,0,120),NeckBase=(0,60,136),
                Poll=(0,114,185),EarL=(5.5,118.2,186.8),EarR=(-5.5,118.2,186.8),
                LidL=(8.8,124.04,172.89),LidR=(-8.8,124.04,172.89),
                TailBase=(0,-74.5,146.2),TailEnd=(0,-93.8,85),
                Saddle=(0,-5,148),PackCatch=(0,-5,148))
    for name in pack.LEGS:
        x,chain=HIND if name[1]=='H' else FORE
        for i,(y,z) in enumerate(chain):
            points[name+str(i)]=(x if name[0]=='L' else -x,y,z)
    for j in range(pack.TIES):
        # Left bit is 0, left palm 7, the slack bight 8, right palm 9, right bit 16.
        side,i=(1,j) if j<8 else (-1,16-j)
        t=i/7
        x,y,z=(1-t)*np.array(BIT)+t*np.array(GRIP)
        points[f'Line{j:02d}']=(side*(x+3.4*sin(t*pi)),y,z-7.5*sin(t*pi))
    points['Line08']=(0.,GRIP[1]-2.74,GRIP[2]-7.)
    return points


# The bay entry of POSES in Horses/Source/horse_parts.py. Vertical positions
# are unchanged by it. All coordinates here are the Blender file's, in metres.
FORE_R,FORE_L,HIND_R,YAW,TAIL=-.115,.015,.205,6.,-.02
NECK_O=np.array((.63,1.31))
NECK_A=np.array((.74,.67))/np.hypot(.74,.67)


def stance(p,kind):
    """The forward stance, used to prove the inverse and to turn normals."""
    x,y,z=np.array(p,dtype=float).T
    if kind=='tail':
        return np.column_stack((x+TAIL*rise(-z,-1.25,-.3)*(1+.4*np.sin(6*z)),y,z))
    # Neck weights are evaluated after the feet have moved, as in the source.
    if kind=='legs':
        y=y+shift(x,y,z)
    w=rise((y-NECK_O[0])*NECK_A[0]+(z-NECK_O[1])*NECK_A[1],.02,.50)*(z>.9)
    a=np.radians(YAW)*w
    return np.column_stack((np.cos(a)*x-np.sin(a)*(y-.62),
                            .62+np.sin(a)*x+np.cos(a)*(y-.62),z))


def shift(x,y,z):
    r=rise(x,-.06,.06)
    w=1-np.clip((z-.115)/.86,0,1)
    w=w*(1+.35*(1-w)*w)
    return w*(rise(y,.28,.44)*(FORE_L*(1-r)+FORE_R*r)+(1-rise(y,-.46,-.30))*HIND_R*r)


def square(p,kind):
    """Undo the recorded stance, preserving every height and leg section."""
    p=np.array(p,dtype=float)
    x,y,z=p.T
    if kind=='tail':
        out=p-(stance(p,kind)-p)
    else:
        u,v=x.copy(),y.copy()
        for _ in range(40):
            w=rise((v-NECK_O[0])*NECK_A[0]+(z-NECK_O[1])*NECK_A[1],.02,.50)*(z>.9)
            a=np.radians(YAW)*w
            u=np.cos(a)*x+np.sin(a)*(y-.62)
            v=.62-np.sin(a)*x+np.cos(a)*(y-.62)
        if kind=='legs':
            lo,hi=v-.3,v+.3
            for _ in range(48):
                mid=(lo+hi)*.5
                low=mid+shift(u,mid,z)<v
                lo,hi=np.where(low,mid,lo),np.where(low,hi,mid)
            v=(lo+hi)*.5
        out=np.column_stack((u,v,z))
    error=np.abs(stance(out,kind)-p).max()
    assert error<2.e-6,error
    return out


def square_normals(rest,n,kind):
    # n_rest is parallel to J(transpose) * n_posed for posed = stance(rest).
    h=1.e-5
    columns=[(stance(rest+d,kind)-stance(rest-d,kind))/(2*h) for d in np.eye(3)*h]
    return norm(np.stack([np.einsum('ij,ij->i',c,n) for c in columns],axis=1)).astype('f')


def limb(w,index,p):
    """Distribute trunk weight down each leg, by joint height in metres."""
    x,y,z=p.T
    for name in pack.LEGS:
        mine=(x>0)==(name[0]=='L')
        if name[1]=='F':
            zone=rise(y,.35,.47)*(1-rise(z,.88,1.25))*(1-rise(y+.75*(z-1.05),.76,.98))
            s=(z-.875+.25*(y-.52),z-.50,z-.19)
            bands=(.11,.07,.036)
            low=(.74,.815)
        else:
            zone=(1-rise(y,-.47,-.34))*(1-rise(z,.90,1.29))
            s=(z-.98-.35*(y+.52),z-.565+.8*(y+.775),z-.195)
            bands=(.13,.075,.036)
            low=(.80,.93)
        # Below the belly every vertex belongs to its leg. Above it, the inside
        # of the limb fades towards the midline.
        side=np.maximum(rise(abs(x),0.,.10),1-rise(z,*low))
        share=np.where(mine,zone*side,0.)
        steps=[rise(-d,-b,b) for d,b in zip(s,bands)]
        # The entire horn wall is rigid, including the taller toe.
        steps.append(1-rise(z,.085,.128))
        for k in range(1,4):
            steps[k]=np.minimum(steps[k],steps[k-1])
        steps=[np.ones(len(p)),*steps,np.zeros(len(p))]
        trunk=index['PackWithers']
        for k in range(5):
            w[:,index[name+str(k)]]+=w[:,trunk]*share*(steps[k]-steps[k+1])
        w[:,trunk]*=1-share


def lids(w,index,p):
    """The upper lid closes over the fixed eye. Lower lid stays with the skull."""
    out=np.array((.900,0.,0.))
    down=np.array((.543,-.84))/np.hypot(.543,.84)
    brow=np.array((-down[1],down[0]))
    out[1:]+=brow*.42+down*.05
    out/=np.linalg.norm(out)
    slit=np.array((0.,.93,-.36))
    slit-=out*(slit@out)
    slit/=np.linalg.norm(slit)
    up=np.cross(slit,out)
    up*=np.sign(up[2])
    for side,name in ((1,'LidL'),(-1,'LidR')):
        q=p*[side,1,1]-np.array(EYE)
        a,b,c=q@slit,q@up,q@out
        margin=.0147*(1-np.clip(abs(a)/.0252,0,1)**2.1)
        t=rise(b,-.0005,.0025)*(1-rise(b-margin,.004,.021))
        t*=(1-rise(abs(a),.014,.030))*rise(c,.002,.012)
        poll=index['Poll']
        w[:,index[name]]+=w[:,poll]*t
        w[:,poll]*=1-t


EYE=(.0880,1.24038,1.72887)


def skin(part,p,index):
    w=np.zeros((len(p),len(index)),dtype=float)
    x,y,z=p.T
    if part=='Tail':
        w[:,index['TailEnd']]=rise(-z,-1.18,-.57)
        w[:,index['TailBase']]=1-w[:,index['TailEnd']]
    elif part.startswith('Ear_'):
        k=index['EarL' if part.endswith('_L') else 'EarR']
        w[:,k]=rise(z,1.843,1.905)
        w[:,index['Poll']]=1-w[:,k]
    elif part in ('Body','Mane','Fetlock_Hair'):
        neck=rise((y-.56)*.76+(z-1.3)*.65,-.10,.27)
        head=rise(y+.29*(z-1.56),.913,1.092)
        neck=np.maximum(neck,head)
        w[:,index['Poll']]=head
        w[:,index['NeckBase']]=neck-head
        w[:,index['PackWithers']]=1-neck
        if part!='Mane':
            limb(w,index,p)
        if part=='Body':
            lids(w,index,p)
    elif part.startswith('Lashes_'):
        w[:,index['Poll']]=1
        lids(w,index,p)
    else:
        w[:,index['Poll']]=1
    assert w.min()>-1.e-9 and np.allclose(w.sum(axis=1),1.)
    # At most eight influences fit in the resident vertex.
    assert (w>1.e-6).sum(axis=1).max()<=8
    return np.maximum(w,0.).astype('f')


NAMES={'Coat':'GT_BayCoat','Hoof':'GT_BayHoof','Eye_Wet':'GT_BayEye','Hair':'GT_BayHair',
       'Halter_Gilt':'GT_HalterGilt','Halter_Leather':'GT_HalterLeather',
       'Halter_Linen':'GT_HalterLinen','Lash':'GT_BayLash'}


def finishes():
    """The stable bay's pigments and the donkey tack's gloss under new names.

    SkinHide_C, Tresses_N and Tresses_M are already packed by the city bake.
    """
    spans={}
    for key,(span,rough,metal) in FABRIC.items():
        field={}
        if key=='Hair':
            span=(.15,.10,.08)
        tint=np.array(span)
        if key in ('Coat','Hair'):
            tint=tint*np.array((1.69,1.74,1.81))
            field=dict(colorMap='SkinHide_C',normalMap='Tresses_N',armMap='Tresses_M')
        sw.finish(NAMES[key],tint,rough,metal,person=True,both=key in ('Hair','Lash'),**field)
        spans[key]=span
    for m,r,t in ((WOOL,.9,0.),(TACK,.66,0.),(BRASS,.37,.73),(LINE,.89,0.)):
        sw.finish(m,0xffffff,r,t,person=True,both=True)
    return spans


def relaxed(master,rec,index,steps=45):
    """Diffuse the leg weights along the coat, never across the open groin.

    Hooves, fetlocks, the head and the barrel under the saddle stay fixed.
    """
    ids=np.arange(rec['v0'],rec['v0']+rec['nv'])
    p=square(master.p[ids],'legs')*FLIP
    _,first,back=np.unique(np.round(p,5),axis=0,return_index=True,return_inverse=True)
    p=p[first]
    w=skin('Body',p,index).astype(float)
    f=back.ravel()[master.f[rec['f0']:rec['f0']+rec['nf']]-rec['v0']]
    e=np.concatenate((f[:,:2],f[:,1:],f[:,::2]))
    e=np.concatenate((e,e[:,::-1]))
    n=len(p)
    link=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n))
    link.data[:]=1.
    link=diags(1./np.maximum(1.,np.asarray(link.sum(axis=1)).ravel()))@link
    x,y,z=p.T
    free=rise(z,.24,.32)*(1-rise(z,1.32,1.42))*(1-rise(y,.88,.96))
    free*=np.maximum(1-rise(y,-.36,-.33),rise(y,.25,.29))
    free=(free*.8)[:,None]
    for _ in range(steps):
        w+=free*(link@w-w)
    w[w<.004]=0.
    w/=w.sum(axis=1,keepdims=True)
    assert (w>0).sum(axis=1).max()<=8
    return cKDTree(p),w.astype('f')


def kind_of(part):
    return 'tail' if part=='Tail' else 'legs' if part in ('Body','Fetlock_Hair') else 'head'


def body(a,master):
    spans=finishes()
    seen=set()
    for rec in master.parts:
        if 'Bay' not in rec['collections']:
            continue
        part=rec['name'][len('Bay_'):]
        assert rec['name'].startswith('Bay_') and not rec['proxy']
        seen.add(part)
        rows=np.arange(rec['f0'],rec['f0']+rec['nf'])
        if part=='Body':
            tree,coat=relaxed(master,rec,a.index)
        for slot in np.unique(master.mat[rows]):
            key=master.materials[slot][len('M_Bay_'):]
            ids,f=np.unique(master.f[rows[master.mat[rows]==slot]],return_inverse=True)
            rest=square(master.p[ids],kind_of(part))
            normal=square_normals(rest,master.n[ids],kind_of(part))*FLIP
            p=(rest*FLIP).astype('f')
            x,y,z=p.T
            # Same hair direction and density as the approved stable asset.
            if key=='Coat':
                uv=np.stack((z+.16*x+.31*np.maximum(y-.44,0.),y-.24*x),axis=1)/np.float32(.394)
            else:
                uv=np.stack((x+.75*y,-z+.19*y),axis=1)/np.float32(.263)
            p,normal,uv,rgba,f,stats=fix_corners(p,normal,uv.astype('f'),master.rgba[ids],
                                               f.reshape(-1,3),False,min_area=1.e-9)
            assert stats['tiny']<len(f)*.012+2
            v=np.empty(len(p),dtype=sw.VERTEX)
            v['pos'],v['normal'],v['uv'],v['detail']=p,normal,uv,uv
            c=rgba.copy()
            c[:,:3]/=spans[key]
            v['rgba']=np.rint(c.clip(0,1)*255)
            if part=='Body':
                gap,near=tree.query(p)
                assert gap.max()<.0001
                weights=coat[near]
            else:
                weights=skin(part,p.astype(float),a.index)
            a.groups[NAMES[key]].append((v,weights,f[:,::-1].astype('i')))
    assert {'Body','Mane','Tail','Forelock','Ear_L','Ear_R','Eye_L','Eye_R'}<=seen


class Barrel:
    """Radial section of the bare coat about a horizontal axis, in cm."""
    AXIS=115.

    def __init__(self,a):
        blocks=[]
        for v,w,f in a.groups[NAMES['Coat']]:
            q=v['pos'][f].astype(float)*100
            keep=(q[:,:,1].max(1)>-46)&(q[:,:,1].min(1)<36)&(q[:,:,2].min(1)>79)
            blocks.append(q[keep])
        tri=np.concatenate(blocks)
        self.y=np.arange(-42.,33.,1.5)
        self.t=np.linspace(-pi,pi,145)
        table=np.zeros((len(self.y),len(self.t)))
        base,e,g=tri[:,0],tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
        ways=np.column_stack((np.sin(self.t),0*self.t,np.cos(self.t)))
        for i,y in enumerate(self.y):
            near=(tri[:,:,1].min(1)<=y)&(tri[:,:,1].max(1)>=y)
            b,e1,e2=base[near],e[near],g[near]
            for j,d in enumerate(ways):
                h=np.cross(d,e2)
                det=np.einsum('ij,ij->i',e1,h)
                inv=np.divide(1.,det,out=np.zeros_like(det),where=abs(det)>1.e-10)
                s=np.array((0.,y,self.AXIS))-b
                q=np.cross(s,e1)
                u=inv*np.einsum('ij,ij->i',s,h)
                v=inv*(q@d)
                r=inv*np.einsum('ij,ij->i',e2,q)
                ok=(u>-1.e-6)&(v>-1.e-6)&(u+v<1.000001)&(r>1)
                assert ok.any(),(y,self.t[j])
                table[i,j]=r[ok].max()
        # Leather sits over the fuller side and spans shallow muscle grooves.
        table=np.maximum(table,table[:,::-1])
        smooth=gaussian_filter1d(gaussian_filter1d(table,1.2,axis=0,mode='nearest'),1.3,axis=1,mode='wrap')
        self.radius=RegularGridInterpolator((self.y,self.t),np.maximum(table,smooth))

    def at(self,y,t,off=0.):
        y,t,off=np.broadcast_arrays(np.asarray(y,dtype=float),np.asarray(t,dtype=float),off)
        turn=(t+pi)%tau-pi
        r=self.radius(np.stack((y,turn),axis=-1)).reshape(y.shape)+off
        return np.stack((r*np.sin(t),y,self.AXIS+r*np.cos(t)),axis=-1)


MIDDLE,FALL=-5.,1.83


def pad(f,s):
    # Same woven stack and colours. Each lower thickness shows as a border.
    turns=np.linspace(-FALL,FALL,33)
    stack=[(29.5,.44,0x62392a),(28.6,1.,0x9c5330),(27.7,1.37,0xc09558),
           (26.2,1.84,0x153943),(25.4,2.22,0x286170)]
    for k,(depth,off,col) in enumerate(stack):
        if k==4:
            bands=[np.linspace(-depth,depth,17)]
        else:
            bands=[np.linspace(-depth,-depth+4,3),np.linspace(depth-4,depth,3)]
        for band in bands:
            grid=[s.at(MIDDLE+y,turns,off) for y in band]
            for near,far in zip(grid,grid[1:]):
                for j in range(len(turns)-1):
                    f.face(WOOL,[near[j],near[j+1],far[j+1],far[j]],ink(col))
        for sign in (-1,1):
            tube(f,WOOL,s.at(MIDDLE+sign*depth,turns,off),.48,7,ink(col))
            tube(f,WOOL,s.at(MIDDLE+np.linspace(-depth,depth,17),sign*FALL,off),.53,7,ink(col))
    zigzag=np.linspace(-FALL,FALL,57)
    odd=np.arange(57)%2
    for end in (-1,1):
        for sign in (-1,1):
            tube(f,WOOL,s.at(MIDDLE+end*(22.4+sign*1.49*odd),zigzag,2.62),.227,5,ink(0xd0a466))
        for up,r,col in ((.13,.44,0xca914d),(.163,.24,0x461e19),(.196,.29,0xe1ba79)):
            tube(f,WOOL,s.at(MIDDLE+np.linspace(-24.8,24.8,17),end*(FALL-up),2.6),r,6,ink(col))
        for i in range(18):
            y=MIDDLE-25.2+i*50.4/17
            x,_,z=s.at(y,end*FALL,1.45)
            tube(f,WOOL,[(x,y,z),(x*.995,y,z-2.9),(x*.985,y-.4,z-4.9+.68*cos(5*i))],
                 .52,6,ink(0x985134 if i%3 else 0xbe985f))


def girth(f,s):
    turns=np.arange(72)*tau/72
    for dy in (-1.95,-.65,.65,1.95):
        tube(f,TACK,s.at(8.+dy,turns,.98),.86,7,ink(0x573124),True,(0,1,0))


def irons(f,s):
    for g in (-1,1):
        # Suspended outside the leather flap and inside the rider's calf.
        fall=s.at(np.array((6.3,7.7,9.1,10.2)),np.array((.82,1.02,1.22,1.40)),4.95)
        strap=np.vstack(((15.4,4.,155.),(20.7,5.2,150.6),fall,(35.9,11.,111.),(35.4,11.,103.7)))
        for dy in (-.74,.74):
            tube(f,TACK,[(g*x,y+dy,z) for x,y,z in strap],1.,7,ink(0x6a3a22))
        tube(f,TACK,[(g*(x+.95),y,z) for x,y,z in strap],.26,6,ink(0xb48656))
        for x,y,z in (strap[4],strap[6]-[.3,0,3.4]):
            tube(f,BRASS,[(g*(x+.5),y+t,z+u) for t,u in ((-2.6,-1.5),(-2.6,1.5),(2.6,1.5),(2.6,-1.5))],
                 .44,7,ink(0xb68446),True,(1,0,0))
        arc=[(-6.6,0),(-7.1,4.),(-6.3,8.8),(-4.1,13.2),(-1.45,16.6),
             (1.45,16.6),(4.1,13.2),(6.3,8.8),(7.1,4.),(6.6,0)]
        tube(f,BRASS,[(g*(37.6+x-.14*z),12.-.06*z,86.6+z) for x,z in arc],
             .79,9,ink(0x99713d),False,(0,1,0))
        for dy in (-1.,0.,1.):
            tube(f,BRASS,[(g*x,12.+dy,86.64) for x in (30.94,44.24)],.82,8,ink(0x8b632e))


def tilt(y):
    # The rear plate rises gently to clear the croup. The rider's seat at
    # y=-6 and everything ahead of it keep the shared calibration.
    return LIFT+max(0.,-7.-y)*.10


def saddle(a,s):
    a.craft('PackWithers',lambda f:pad(f,s))
    a.craft('PackWithers',lambda f:girth(f,s))
    a.craft('Saddle',lambda f:irons(f,s))
    def bows(f):
        for face,y,w,h in [(-1,-25.,14.,122.8),(1,14.,11.,121.3)]:
            arch=[(t*w,y+face*(1.5-abs(t)),h+tilt(y)-10.8*t*t) for t in np.linspace(-1.,1.,23)]
            for dd,rad,col in ((-2.,2.14,0x4f2519),(0.,1.8,0x79432a),(1.2,.71,0xa56134)):
                tube(f,TACK,[(x,yy,z+dd) for x,yy,z in arch],rad,10,ink(col))
            tube(f,TACK,[(x,yy+1.33*face,z+.64) for x,yy,z in arch],.28,6,ink(0xc99652))
            for x,yy,z in arch[2:-1:3]:
                f.round(BRASS,x,yy+1.7*face,z-.68,.57,n=10,c=ink(0xd4aa5b))
    a.craft('Saddle',bows)
    plate=[(-27.2,8.,113.,2.,0x44281d),(-25.,14.5,114.2,4.6,0x67371e),
           (-21.,16.6,114.,4.5,0x64341f),(-14.,17.,113.6,3.8,0x764326),
           (-7.,15.7,113.,3.7,0x8d5636),(-1.,14.4,113.,3.9,0x935c35),
           (7.,12.8,113.,4.6,0x834726),(13.,13.,114.,4.2,0x663722),
           (16.,8.,113.7,2.3,0x552918)]
    a.loft('Saddle',[(0.,y,z+tilt(y),x,r,c) for y,x,z,r,c in plate],q=(0,0,1),n=28,mat=TACK)
    ys,wide,high,deep=(np.array([r[i] for r in plate]) for i in range(4))
    for g in (-1,1):
        # Stuffed bearing panels close the space above this broader back.
        rows=[]
        for y,part,col in ((-23.,.55,0x4b2a1d),(-20.,.9,0x5a311f),(-13.,1.,0x68391f),
                           (-5.,1.,0x68391f),(4.,1.,0x68391f),(10.,.9,0x5a311f),(13.,.55,0x4b2a1d)):
            x=9.4
            low=s.at(y,.31,2.0)[2]
            w=np.interp(y,ys,wide)
            top=np.interp(y,ys,high)+tilt(y)-np.interp(y,ys,deep)*np.sqrt(max(.1,1-(x/w)**2))+1.2
            rows.append((g*x,y,(low+top)*.5,6.4*part,max(1.2,(top-low)*.5+.5)*part,col))
        a.loft('Saddle',rows,q=(0,0,1),n=16,mat=TACK)
        # A shaped flap covers the girth and keeps leathers off the wool.
        flap=[(11.5,0,154.7,13.,-5.),(15.8,0,153.6,15.,-5.),(19.3,0,150.6,16.,-4.6),
              (0,.80,3.,16.,-4.),(0,.94,3.,15.6,-3.2),(0,1.08,3.,14.6,-2.2),
              (0,1.21,3.,12.8,-1.3),(0,1.31,3.,10.,-.6),(0,1.36,3.,6.5,-.3)]
        def drape(pos,t):
            for row,(x,turn,z,half,mid) in zip(pos,flap):
                y=mid+half*np.sin(t)
                if turn:
                    row[:]=s.at(y,turn,3.05+.38*g*np.cos(t))*[g,1,1]
                else:
                    row[:]=np.column_stack((g*x+.38*np.cos(t),y,z+.38*g*np.cos(t)))
        a.loft('Saddle',[(g*(20+i),r[4],150-4*i,.4,r[3],c) for i,(r,c) in enumerate(zip(flap,
            (0x5a301f,0x6b3a22,0x764326,0x7b4728,0x764326,0x6f3f25,0x673922,0x5a311f,0x44281d)))],
            q=(0,1,0),n=28,mat=TACK,deform=drape)
        rim=[]
        for t in np.linspace(0.,pi,25):
            y,k=-3.7+15.*cos(t),sin(t)**.62
            rim.append(s.at(y,.80+.47*k,3.75)*[g,1,1])
        a.craft('Saddle',lambda f:tube(f,TACK,rim,.17,5,ink(0xc99652)))


def bridle(a):
    def bit(f):
        x,y,z=RING
        for g in (-1,1):
            tube(f,BRASS,[(g*(x+.12*sin(t)),y+2.1*cos(t),z+2.1*sin(t)) for t in np.arange(20)*tau/20],
                 .36,7,ink(0xb68946),True,(1,0,0))
            # Cheek strap from the accepted halter's own ring to the bit.
            strap=[(7.05,127.6,149.2),(6.65,129.5,147.4),(6.4,132.,145.5),(6.1,134.3,144.4)]
            for dy in (-.42,.42):
                tube(f,TACK,[(g*u,v+dy*.6,w+dy*.8) for u,v,w in strap],.5,7,ink(0x653d26))
            tube(f,TACK,[(g*(u+.42),v,w) for u,v,w in strap],.16,5,ink(0xbf844d))
        # The mouthpiece disappears between the lips on each side.
        f.rod(BRASS,(-x,y,z),(x,y,z),.42,n=8,c=ink(0x8f7a52))
    a.craft('Poll',bit)


def reins(a):
    for side in (1,-1):
        keys=[f'Line{i if side==1 else 16-i:02d}' for i in range(8)]
        a.loft(keys,[(*a.bind[k],.5,.87,0x6b3822) for k in keys],q=(0,0,1),n=8,mat=LINE)
    def loop(f):
        tube(f,LINE,[a.bind['Line07'],a.bind['Line08'],a.bind['Line09']],.69,8,ink(0x633520))
    def weights(points):
        w=np.clip(points[:,0]/GRIP[0],-1.,1.)
        return [between('Line08','Line07' if x>0 else 'Line09',abs(x)) for x in w]
    a.craft(weights,loop)


@lru_cache(None)
def master():
    return Master(GAME)


def model():
    a=Animal()
    a.bind={k:tuple(map(float,v)) for k,v in anchors().items()}
    assert list(a.bind)==list(a.index)
    body(a,master())
    a.barrel=Barrel(a)
    saddle(a,a.barrel)
    bridle(a)
    reins(a)
    a.groups[LINE]=a.groups.pop(LINE)
    return a


def weld(v,f):
    used,rev=np.unique(f[:,:3],return_inverse=True)
    v=v[used]
    _,take,remap=np.unique(v.view('V'+str(v.itemsize)),return_index=True,return_inverse=True)
    f=f.copy()
    f[:,:3]=remap.ravel()[rev.reshape(-1,3)]
    return v[take],f


def library(folder,*,compose=None,name=KEY):
    """Write name.person and return its record and three resident rest clips."""
    if folder.resolve()==(sw.ART/'Scene').resolve():
        raise ValueError('The riding horse belongs to the campaign overlay')
    animal=(compose or model)()
    bind=animal.bind
    src=list(animal.source())
    assert src[-1][0]==LINE and len(bind)==49
    data=bytearray(struct.pack('<4i',115071,len(bind),len(src),4))
    for i,(joint,p) in enumerate(bind.items()):
        data+=struct.pack('<32si3f',joint.encode('ascii'),0 if i else -1,*p)
    # Rein rings carry one joint each. Keep all of them at every distance.
    _,line,strip=ensemble.packed(src[-1:])
    strip[:,3]=len(src)-1
    counts=[]
    for level in range(4):
        mats,v,f=ensemble.packed(src[:-1],level)
        if level:
            # A collapse can leave a shoe up to 3 mm below the paving.
            ground=v['corner']['pos'][:,2]
            assert ground.min()>-.004
            np.maximum(ground,0.,out=ground)
        mats.append(LINE)
        f=np.concatenate((f,strip+np.array([len(v)]*3+[0],dtype='i')))
        # Closing caps and collapsed edges receive their own split normals.
        v,f=weld(*reduced_corners(np.concatenate((v,line)),f))
        counts.append([len(v),len(f)])
        data+=struct.pack('<2i',*counts[-1])+v.tobytes()+f.astype('<i4').tobytes()
    sw.writebytes(folder/(name+'.person'),bytes(data))
    code=sw.digest(bytes(data)+json.dumps(mats).encode())
    rec=dict(key=name,hash=code,materials=mats,lods=counts,bones=len(bind))
    rest=np.zeros((len(bind),7),dtype='<f4')
    rest[:,3]=1
    rest[:,4:]=list(bind.values())
    still=struct.pack('<if',2,1.)+2*rest.tobytes()
    return rec,struct.pack('<if',len(bind),STRIDE)+3*still
