"""The Porters fisherman's pack animal, sculpted and bound in centimetres.
Local +Y is forward. Segment origins are also the solver's reference skeleton.
"""
from collections import defaultdict
from functools import lru_cache
from math import cos,sin,pi,tau
import numpy as np
import stonework as sw
from mason import Frame
from monastery_craft import tube
import shore_fishing_gear as gear


COAT='FH_Dun'
PELT='FH_ShortCoat'
TACK='FH_Tack'
BRASS='FH_Halter'
EYE='FH_Glaze'
LINE='FH_PackLine'
TIES=17
LEGS=('LH','LF','RH','RF')


def anchors():
    # Withers and poll correspond to the axis of the spine. Every child of
    # Root stores its own origin, including one joint per ring on the lead.
    points=dict(Root=(0,0,0),PackWithers=(0,0,89),NeckBase=(0,32,100),
                Poll=(0,64,133),EarL=(5,64,137),EarR=(-5,64,137),
                LidL=(8.3,77.5,127.5),LidR=(-8.3,77.5,127.5),
                TailBase=(0,-60,95),TailEnd=(0,-71,63),
                Saddle=(0,-5,108),PackCatch=(0,-5,108))
    for name in LEGS:
        sign=1 if name[0]=='L' else -1
        chain=[(-36,91),(-21,66),(-45,39),(-44,13),(-40,0)] if name[1]=='H' else [
            (34,91),(24,66),(36,39),(35,13),(40,0)]
        for i,(y,z) in enumerate(chain):
            points[name+str(i)]=(13*sign,y,z)
    for j,t in enumerate(np.linspace(0,1,TIES)):
        points[f'Line{j:02d}']=(12+17.3*t,97+127.5*t,99+3.1*t-61*t*(1-t))
    return points


@lru_cache(None)
def dye(hexcode):
    return np.array(sw.linear(hexcode))*255


def ink(hexcode):
    return (*dye(hexcode).round().astype(int),255)


def norm(v):
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))


def weights(key):
    return [(key,1.)] if isinstance(key,str) else key


def between(a,b,t):
    return [(a,1-t),(b,t)]


class Animal:
    """Keep detail mesh, coloured loft and the city's hand craft in one skin."""
    def __init__(self):
        self.bind=anchors()
        self.index={name:i for i,name in enumerate(self.bind)}
        self.groups=defaultdict(list)

    def add(self,m,v,f,skin):
        w=np.zeros((len(v),len(self.bind)),dtype='f')
        if isinstance(skin,str):
            w[:,self.index[skin]]=1
        else:
            for i,row in enumerate(skin):
                for k,t in weights(row):
                    w[i,self.index[k]]+=t
        self.groups[m].append((v,w,f))

    def craft(self,key,draw,fish=False):
        p=sw.Piece('ManganaPack',df=False)
        draw(Frame(p,k=1. if fish else .01))
        p.flush()
        v=np.concatenate([v for v,f in p.batches])
        f=np.concatenate([f for v,f in p.batches])
        if not fish:
            v['uv']*=.01
        for mat,index in p.surfaces.items():
            ids,tri=np.unique(f[f[:,3]==index,:3][:,::-1],return_inverse=True)
            verts=v[ids].copy()
            if fish:
                # Cast silver, green scales and the gill cut share a wet gloss.
                tint=np.array(sw.surfaces['Held'+mat]['color'])
                verts['rgba'][:,:3]=np.rint(verts['rgba'][:,:3]*tint).astype('u1')
                mat=EYE
            skin=key(verts['pos']*100) if callable(key) else key
            self.add(mat,verts,tri.reshape(-1,3).astype('i'),skin)

    def loft(self,key,rows,q=(0,1,0),n=24,mat=PELT,paint=None,deform=None,closed=True):
        """A row has centre, two half axes and coat colour. Local +X is
        transverse, q follows the other radius. Optional skinning per row.
        """
        records=np.asarray([r[:5] for r in rows],dtype=float)
        mid=records[:,:3,None].transpose(0,2,1)
        a=np.arange(n)*tau/n
        radial=(np.cos(a)[None,:,None]*records[:,3,None,None]*[1,0,0]+
                np.sin(a)[None,:,None]*records[:,4,None,None]*np.array(q))
        pos=mid+radial
        if deform:
            deform(pos,a)
        # Surface differential includes changing girth and the slant of the
        # head, poll, pasterns and quarters. Keep the main seams continuous.
        axis=np.gradient(pos,axis=0)
        across=np.roll(pos,-1,axis=1)-np.roll(pos,1,axis=1)
        normal=norm(np.cross(axis,across))
        reverse=np.sum(normal*radial)<0
        if reverse:
            normal=-normal
        c=np.repeat(np.asarray([dye(r[5]) for r in rows])[:,None,:],n,axis=1)
        if paint:
            paint(c,pos,a)
        v=np.empty(len(rows)*n,dtype=sw.VERTEX)
        v['pos']=pos.reshape(-1,3)*.01
        v['normal']=normal.reshape(-1,3)
        v['rgba'][:,:3]=np.rint(c.reshape(-1,3)).clip(0,255)
        v['rgba'][:,3]=255
        v['uv'][:,0]=np.tile(np.arange(n)/n,len(rows))
        v['uv'][:,1]=np.repeat(np.cumsum(np.linalg.norm(axis[:,0],axis=-1))*.01,n)
        if mat==PELT:
            # Hair runs along V. Duplicate the seam so that the flow of the
            # coat under the tack doesn't flip across the last triangle.
            v['uv'][:,0]*=max(1,round(np.mean(records[:,3])*tau/23))
            v['uv'][:,1]*=4.6
            first=np.arange(0,len(v),n)
            seam=v[first].copy()
            seam['uv'][:,0]=max(1,round(np.mean(records[:,3])*tau/23))
            v=np.concatenate((v,seam))
        i=np.arange(n*(len(rows)-1))
        j=i+1-(i%n==n-1)*n
        f=np.column_stack((i,i+n,j+n,i,j+n,j)).reshape(-1,3)
        if mat==PELT:
            for k in range(len(rows)-1):
                h=(k+1)*n-1
                m=len(rows)*n+k
                f[2*h:2*h+2]=[[h,h+n,m+1],[h,m+1,m]]
        if closed:
            a=np.arange(1,n-1)
            fan=np.column_stack((a*0,a,a+1))
            f=np.vstack((f,fan,fan[:,::-1]+(len(rows)-1)*n))
        if reverse:
            f=f[:,::-1]
        skin=key if isinstance(key,str) else [k for k in key for j in range(n)]+(key if mat==PELT else [])
        self.add(mat,v,f.astype('i'),skin)

    def egg(self,key,centre,r,col,mat=COAT,n=20,rows=10):
        x,y,z=centre
        self.loft(key,[(x,y,z+r[2]*sin(a),r[0]*cos(a),r[1]*cos(a),col)
                       for a in np.linspace(-1.545,1.545,rows+1)],n=n,mat=mat)

    def source(self):
        for m,blocks in self.groups.items():
            offset=0
            for v,w,f in blocks:
                f+=offset
                offset+=len(v)
            v,w,f=(np.concatenate(a) for a in zip(*blocks))
            if m==PELT:
                # Blend normals where the shoulder, thigh, neck and ribcage
                # meet, keeping the original contours of nose and pasterns.
                from scipy.spatial import cKDTree
                p=v['pos']
                ids=np.flatnonzero((p[:,2]>.63)&(p[:,2]<1.13)&(p[:,1]<.56))
                dist,near=cKDTree(p).query(p[ids],12)
                normal=v['normal']
                wgt=np.exp(-(dist/.071)**2)
                wgt*=np.maximum(0,np.einsum('ijk,ik->ij',normal[near],normal[ids]))**.6
                normal[ids]=norm(np.einsum('ij,ijk->ik',wgt,normal[near]))
                # The existing neutral hide tile tints an already coloured
                # vertex layer. Compensate for its mean reflectance.
                v['rgba'][:,:3]=np.clip(v['rgba'][:,:3]*1.57,0,255)
            yield m,v['pos'],w,v['uv'],f,v['rgba'],v['normal']


def trunk(a):
    def counter(c,p,t):
        x,y,z=p.transpose(2,0,1)
        under=np.clip((.11-np.sin(t))*.94,0,1)
        c[:]=c*(1-under[None,:,None])+.85*dye(0xbcae94)*under[None,:,None]
        # Dark shoulders, the transverse arm of the dorsal cross, and flank dappling.
        c[:]*=(1-.52*np.exp(-((y-24-(z-90)*.09)/4)**2)*np.clip((z-69)*.06,0,1))[:,:,None]
        c[:]*=(.98+.042*np.cos(x*4+y*.4)+.04*np.sin(z*1.4+y*2.4))[:,:,None]
    # Sections taken across the croup, flank, ribs and chest.
    a.loft('PackWithers',[(0,y,(lo+hi)*.5,w,(hi-lo)*.5,col) for y,lo,hi,w,col in [
        (-64,86,94,2.5,0x665748),(-62,79,98,10,0x716252),(-59,73,102,14,0x79695a),
        (-55,68,105,17,0x806d5c),(-49,65,107,19,0x877465),(-41,64,108,20.5,0x857666),
        (-34,65,107.7,20,0x786959),(-27,65,107,19.6,0x746556),(-21,63,106.3,20,0x786959),
        (-15,60,105.5,21.8,0x827361),(-8,58,105.8,23,0x867563),(0,56,106,23.8,0x847362),
        (8,56.4,107,23.7,0x847363),(15,57.8,108,22.5,0x7e7262),(21,59,109,21,0x807161),
        (25,59.5,110,20.4,0x80735F),(30,60,110,20.5,0x807365),(36,62,108,20.3,0x796959),
        (41,65,104,19.2,0x7c6e5b),(47,68,100,16,0x827060),(51,74,95,13,0x726455),
        (53,78,91,8,0x71604e),(54,82,87,3,0x6d5f4f)]],q=(0,0,1),n=36,paint=counter)
    def atlas(c,p,t):
        c[:]*=(.93+.15*np.sin(t))[None,:,None]
    a.loft(['PackWithers',between('PackWithers','NeckBase',.28),
            between('PackWithers','NeckBase',.56),between('PackWithers','NeckBase',.82),
            'NeckBase','NeckBase','NeckBase','NeckBase',between('NeckBase','Poll',.28),
            between('NeckBase','Poll',.57),'Poll'],[
        (0,35,82,14,17,0x736454),(0,35,90,16,20,0x817060),(0,35,96,16.5,20,0x827260),
        (0,36,101,15.2,19,0x7e6f5d),(0,38,106,13.7,18,0x776858),
        (0,42,111,12,16,0x7c6b59),(0,46,116,10.7,14,0x807160),
        (0,51,122,9.5,12.8,0x887562),(0,56,127,8.4,11,0x83705c),
        (0,61,132,7.3,9,0x796954),(0,65,135,5,6,0x655445)],q=(0,-.77,.64),paint=atlas)
    def stripe(f):
        tube(f,COAT,[(0,-62,97),(0,-55,105),(0,-42,107.5),(0,-34,107.3),
                     (0,-19,105.5),(0,-8,105)],1.15,8,ink(0x3f3228))
    a.craft('PackWithers',stripe)
    def mane(f):
        # Short, upright, uneven cut. Fibres lean opposite the direction of travel.
        back=[(0,24,111),(0,28,117),(0,34,122),(0,40,128),(0,45,132),
              (0,51,135),(0,56,137),(0,62,138)]
        tube(f,COAT,back,[1.2,2,2.3,2.6,2.3,2.1,1.9,1.5],10,ink(0x372e27))
        for i in range(76):
            x=f.rng.uniform(-1.9,1.9)
            y=f.rng.uniform(25,61)
            z=np.interp(y,[p[1] for p in back],[p[2] for p in back])
            h=f.rng.uniform(2.5,5)
            tube(f,COAT,[(x,y,z-.9),(x*1.14,y-1.3,z+1.5),(x*1.18,y-2.7,z+h)],
                 [.76,.69,.071],5,ink(f.rng.choice((0x2d2823,0x382e26,0x46372c,0x4e4136))))
    a.craft('NeckBase',mane)
    # Dock and switch follow two independent joints.
    a.loft(['TailBase']*4+[between('TailBase','TailEnd',.4),'TailEnd','TailEnd'],[
        (0,-58,98,3.7,4,0x5a4b3b),(0,-64,95,3.3,3.4,0x635441),(0,-67,90,2.6,2.7,0x675847),
        (0,-69,81,2,2.2,0x615341),(0,-71,68,1.5,1.7,0x564534),
        (0,-71,60,1.4,1.4,0x4b3f30),(0,-70,53,1.3,1.4,0x433627)],n=14)
    def switch(f):
        for _ in range(28):
            x=f.rng.uniform(-1.7,1.7)
            y=f.rng.uniform(-1.2,1.2)
            tube(f,COAT,[(x*.56,-71+y*.5,61),(x,-70+y,54),(x*1.42,-69+1.7*y,48),
                         (x*1.6,-70+1.7*y,40),(x*2.2-1.6,-72+2*y,f.rng.uniform(29,38))],
                 [.52,.79,.88,.69,.11],5,ink(f.rng.choice((0x30261e,0x3b2e22,0x49392d))))
    a.craft('TailEnd',switch)


def face(a):
    def colour(c,p,t):
        x,y,z=p.transpose(2,0,1)
        mask=np.exp(-((y-77)/5.8)**2-((z-127)/4.4)**2)
        c[:]=c*(1-mask[:,:,None])+.98*dye(0xdfcdb0)*mask[:,:,None]
        c[:]*=(.91+.17*np.sin(t))[None,:,None]
    a.loft('Poll',[(0,y,z,w,d,b) for y,z,w,d,b in [
        (59,136,3,3.4,0x5f5042),(63,134,6.2,6.6,0x766450),
        (66,132,7.9,8.2,0x836e5b),(69,129,8.7,9.3,0x83705c),
        (72,126,8.9,10.4,0x907760),(75,123,8.7,10.1,0x88725d),
        (78,120,8,9.1,0x806d56),(81,117,7.1,8.3,0x836f59),
        (85,113,5.9,7.4,0x89735d),(88,110.5,5.6,7.1,0x94816a),
        (90,108,5.5,6.8,0xad9a7e),(92,106,5.9,6.7,0xc6b293),
        (94,104,6.35,6.55,0xdbcaac),(96,102,6.5,6.7,0xe0d2b7),
        (98,99.8,6.4,6.7,0xd4c3a7),(99.4,98.3,5.9,6.1,0xb6a78c),
        (101,97.1,4.9,5.4,0x8a7964),(102.2,96.1,3.6,3.8,0x776957),
        (103,95.4,1.9,2.5,0x756353)]],(0,.69,.724),32,paint=colour)
    a.egg('Poll',(0,96.8,94.54),(5.32,5.94,3.19),0xb2a186)
    def fringe(f):
        for _ in range(27):
            x=f.rng.uniform(-3.4,3.4)
            h=f.rng.uniform(0,2)
            tube(f,COAT,[(x*.74,62,137),(x,67,140+h),(x*1.23,70,139+h),
                         (x*1.29+.8,74+h,136+h)],[.59,.69,.49,.05],5,
                 ink(f.rng.choice((0x302521,0x49372b,0x53402f))))
    a.craft('Poll',fringe)
    for sign,id_ in ((1,'L'),(-1,'R')):
        def ear(c,p,t):
            amt=np.clip((np.sin(t)-.28)*2.7,0,1)[None,:,None]
            c[:]=c*(1-amt)+dye(0xa7755b)*amt
            c[:,-1,:]*=.66
            c[-2:]*=.47
            c[:]*=(1-.27*np.cos(t)**8)[None,:,None]
        def cup(p,t):
            # The open side faces forward. The inside is concave, leaving
            # a raised black rim catching light along the leaf.
            s=np.clip(np.sin(t),0,1)
            p[:,:,1]-=np.sin(np.linspace(0,pi,len(p)))[:,None]*(s**4)*3.55
        a.loft('Ear'+id_,[(sign*x,y,z,w,d,col) for x,y,z,w,d,col in [
            (4.5,64,135,1.8,2,0x72604c),(5.3,64,139,2.6,2.2,0x71604b),
            (6,64.2,142,2.9,2.4,0x71604c),(7,64.4,146,3.6,2.7,0x837057),
            (8.5,64.3,151,4,2.6,0x867157),(9.7,64.1,155,3.6,2.4,0x796449),
            (11,63.9,159,2.5,1.84,0x4c3c2c),(11.9,63.7,161.5,1.3,1,0x3e3329),
            (12.3,63.5,162.5,.32,.37,0x30251d)]],paint=ear,deform=cup)
        def fuzz(f):
            for j in range(19):
                x=f.rng.uniform(-1.6,1.6)
                z=f.rng.uniform(141,149)
                off=sign*(6+.27*(z-142))
                tube(f,COAT,[(off+x,64,z),(off+x,65,z+1.6),
                             (off+x*1.4+sign*.76,65.3,z+f.rng.uniform(2.4,5.4))],
                     [.27,.19,.014],4,ink(f.rng.choice((0xcca887,0xb28e70,0x8e6d53))))
        a.craft('Ear'+id_,fuzz)
        # Soft orbit and lower jaw. The iris, transverse pupil and small
        # catchlight are separate curved surfaces behind the upper lid.
        a.egg('Poll',(5.73*sign,72.2,120.8),(3.17,6.6,5.37),0x86725a,PELT)
        a.egg('Poll',(7.6*sign,77.2,127.3),(1.66,3.86,3.01),0xcab695,PELT)
        a.egg('Poll',(8.52*sign,77.72,127.35),(1.03,2.43,1.71),0x33271d)
        a.egg('Poll',(8.97*sign,77.82,127.32),(.99,1.99,1.26),0x392619,EYE)
        a.egg('Poll',(9.43*sign,78.08,127.34),(.61,1.17,1.13),0x765035,EYE)
        a.egg('Poll',(9.83*sign,78.18,127.38),(.29,1.19,.49),0x161513,EYE)
        a.egg('Poll',(10.06*sign,78.76,127.79),(.085,.23,.17),0xdad5c8,EYE,n=10,rows=6)
        def lower(f):
            tube(f,COAT,[(sign*x,y,z) for x,y,z in (
                (8.9,75.1,127.92),(9.2,76.2,126.4),(9.43,77.8,126.02),
                (9.31,79.1,126.34),(8.79,80.1,127.14))],[.21,.27,.26,.26,.14],7,ink(0x453327))
            tube(f,COAT,[(sign*x,y,z) for x,y,z in (
                (8.5,74,129),(9.2,76,130),(9.23,78,129.8),(8.12,80.8,128.86))],
                 [.36,.67,.62,.25],8,ink(0x82674d))
        a.craft('Poll',lower)
        def upper(f):
            tube(f,COAT,[(sign*x,y,z) for x,y,z in (
                (8.9,75.1,127.92),(9.36,76,128.52),(9.58,77.41,128.79),
                (9.49,78.59,128.65),(9.2,79.62,128.13),(8.79,80.1,127.14))],
                 [.21,.37,.4,.39,.32,.14],7,ink(0x30231a))
            for k in range(8):
                y=76+.32*k
                z=128.75-.14*(77.5-y)**2
                tube(f,COAT,[(9.53*sign,y,z),(10.14*sign,y-.08,z+.16),(10.46*sign,y-.26,z+.33)],
                     [.095,.076,.014],4,ink(0x211b17))
        a.craft('Lid'+id_,upper)
        # Nostrils are set across the widening part of the muzzle.
        a.egg('Poll',(4.59*sign,100.8,101.01),(2,2.9,2.68),0x988672)
        a.egg('Poll',(5.79*sign,101.87,101.08),(1.09,1.87,2.13),0x3e332c)
        def muzzle(f):
            tube(f,COAT,[(sign*x,y,z) for x,y,z in (
                (5.5,99.6,101.1),(6.31,100.5,102.91),(6.26,102,103.11),
                (5.99,103.33,101.84),(5.81,103.39,100.32),(5.1,102.63,99.4))],
                [.34,.49,.48,.41,.39,.22],8,ink(0xbbaa91))
            tube(f,COAT,[(sign*x,y,z) for x,y,z in (
                (4.2,92,95.4),(5.57,95.4,95.2),(5.28,98,94.4),
                (4.38,100,93.9),(2.96,101.5,93.5),(0,102.5,93.6))],
                [.15,.35,.42,.42,.36,.29],7,ink(0x423429))
            for j in range(15):
                y=f.rng.uniform(96,101)
                z=f.rng.uniform(95.7,99.1)
                tube(f,COAT,[(5*sign,y,z),(sign*f.rng.uniform(6.1,7.8),y+1,z-.26)],
                     [.07,.014],4,ink(0x655345))
        a.craft('Poll',muzzle)


def tack(a,hook=True):
    def harness(f):
        for z,y,wide,depth in ((108.8,89.4,5.85,6.95),(130.6,68.5,8.79,9.34)):
            loop=[(wide*cos(t),y+.69*depth*sin(t),z+.724*depth*sin(t))
                  for t in np.arange(32)*tau/32]
            for d in (-.46,.46):
                tube(f,TACK,[(x,y-d*.69,z+d*.724) for x,y,z in loop],
                     .68,8,ink(0x663b22),True,(0,.724,-.69))
            tube(f,TACK,[(x*1.071,y+.32*sin(t),z+.32*sin(t))
                         for (x,y,z),t in zip(loop,np.arange(32)*tau/32)],.2,5,ink(0xb08251),True,(0,.724,-.69))
        for s in (-1,1):
            side=[(s*x,y,z) for x,y,z in ((5.7,62,137),(8.76,66,131),(9.36,71,125),
                                          (9.5,75,121),(8.54,80,117),(7.28,85,113),(6.3,89.5,109))]
            tube(f,TACK,side,.94,9,ink(0x653d26))
            tube(f,TACK,[(x+.86*s,y,z) for x,y,z in side],.19,6,ink(0xbf844d))
            for j in (1,3,6):
                x,y,z=side[j]
                f.round(BRASS,x+1.09*s,y,z-.44,.44,n=8,c=ink(0xba8843))
            loop=[(6.9*s,89+1.7*cos(t),107.8+1.7*sin(t)) for t in np.arange(18)*tau/18]
            tube(f,BRASS,loop,.35,7,ink(0xb68946),True,(1,0,0))
        if not hook:
            return
        tube(f,TACK,[(7,89.8,106.7),(8.3,92.7,104.4),(10.2,94.7,100.7),(11.1,96,99.65)],
             .74,8,ink(0x74462c))
        loop=[(11.44,96.55+1.8*cos(t),99.19+1.83*sin(t)) for t in np.arange(20)*tau/20]
        tube(f,BRASS,loop,.36,8,ink(0xc79753),True,(1,0,0))
        tube(f,TACK,[(11.22,96.75,98.1),(12.11,97.4,99.6),(12.53,98.7,98.9)],
             1.12,8,ink(0xa98559))
    a.craft('Poll',harness)


def limbs(a):
    for name in LEGS:
        s=1 if name[0]=='L' else -1
        hind=name[1]=='H'
        root,bend,knee,ankle,sole=(name+str(i) for i in range(5))
        # Profiles from shoulder through elbow and carpus, or from hip
        # through stifle to the pronounced backward angle of the hock.
        profile=[
            (9,-36,100,7.5,12),(11,-38,96,9.3,16),(11.8,-39,90,10.5,18.1),
            (12,-39,82,11.2,19.4),(12.6,-36,75,10.4,18.2),(13,-33,68,9.7,16.8),
            (13,-32,64,9.1,14.8),(13,-32,59,7.8,11.5),(13,-35,54,6.7,10.1),
            (13,-39,49,5.5,8.2),(13,-43,44,4.3,6.6),(13,-45,41,3.9,5.9),
            (13,-45,38,3.76,5.8),(13,-45,35,3.4,4.9),(13,-44.7,31,3,4.2),
            (13,-44.6,25,2.73,3.48),(13,-44.2,18,2.84,3.54),
            (13,-44.2,15,3.43,4.3),(13,-44.3,12,3.57,4.3),(13,-43.6,10,3.33,3.8),
            (13,-42.34,8.2,3.22,3.91),(13,-41.5,6.2,3.73,4.31)] if hind else [
            (9.2,33,100,7,10),(11.8,34,96,8.3,12.8),(12.3,35,90,9.35,14),
            (12.3,35,84,9.52,14.43),(12.4,33,76,9.09,13.88),(12.6,31,69,8,12.1),
            (12.86,29,65,7.35,10.7),(13,30,60,6.8,9.4),(13,32,56,5.7,7.9),
            (13,34,50,4.6,5.82),(13,35,44,3.72,4.63),(13,36,41,3.92,4.76),
            (13,36,38,4,4.8),(13,35.9,35,3.6,4.32),(13,35.45,31,3.16,3.8),
            (13,35.2,25,2.75,3.6),(13,35,18,2.96,3.64),
            (13,35,15,3.45,4.3),(13,35,12,3.67,4.5),(13,36.1,10,3.31,3.85),
            (13,37.7,8.2,3.3,4.02),(13,38.6,6.2,3.76,4.28)]
        colours=[0x7d6c5b,0x806e5c,0x84725e,0x806e59,0x7f6c56,0x7c6b57,0x82725e,
                 0x897760,0x8f7e65,0x97856c,0x887962,0x786752,0x715d49,0x675542,
                 0x60503c,0x594736,0x52402e,0x493729,0x493a2d,0x514435,0x5e503f,0x6b5b49]
        keys=['PackWithers','PackWithers',between('PackWithers',root,.04),
              between('PackWithers',root,.095),between('PackWithers',root,.23),
              between('PackWithers',root,.53),[('PackWithers',.21),(root,.52),(bend,.27)],
              between(root,bend,.72),bend,bend,bend,between(bend,knee,.26),between(bend,knee,.65),
              between(bend,knee,.87),knee,knee,knee,between(knee,ankle,.26),between(knee,ankle,.6),
              ankle,between(ankle,sole,.28),between(ankle,sole,.68)]
        def shading(c,p,t):
            c[:]*=(.93+.094*s*np.cos(t)+.042*np.cos(4*t))[None,:,None]
        a.loft(keys,[(x*s,y,z,w,d,col) for (x,y,z,w,d),col in zip(profile,colours)],
               n=20,paint=shading)
        y=a.bind[sole][1]
        a.loft(sole,[(13*s,y+dy,z,w,d,b) for dy,z,w,d,b in [
            (-1.4,8.3,3.7,4,0x392d26),(-1.32,7.6,4.1,4.3,0x5b4c40),
            (-1.2,7.12,4.3,4.5,0x8e7f6a),(-1.1,6.8,4.4,4.7,0x544941),
            (-.34,3.2,4.6,5.37,0x463c35),(.14,.66,4.84,5.71,0x392f2b),
            (.13,.19,4.73,5.63,0x5d5348),(.04,0,4.44,5.24,0x352f2b)]],mat=TACK)


def breast_and_breeching(a):
    """Bind both leather bands to the actual fitted coat. In motion the
    skin across a shoulder or a haunch can travel outside the fixed saddle.
    Each section inherits the weights of the surface under its centre.
    """
    from scipy.spatial import cKDTree
    from scipy.ndimage import gaussian_filter1d
    chunks=[]
    for v,w,f in a.groups[PELT]:
        if w[:,a.index['TailBase']].any():
            continue
        p=v['pos'][f]*100
        mask=(p[:,:,2].max(1)>75)&(p[:,:,2].min(1)<105)
        if np.any(mask):
            chunks.append((p[mask],w[f[mask]]))
    triangles,skin=(np.concatenate(x) for x in zip(*chunks))
    base=triangles[:,0]
    edge=triangles[:,1]-base
    side=triangles[:,2]-base
    names=list(a.bind)
    def pick(y,probe):
        start=np.array([0.,y,probe[2]])
        direction=norm(probe-start)
        h=np.cross(direction,side)
        denominator=np.einsum('ij,ij->i',edge,h)
        inv=np.divide(1.,denominator,out=np.zeros_like(denominator),where=np.abs(denominator)>1.e-9)
        delta=start-base
        k=np.cross(delta,edge)
        u=inv*np.einsum('ij,ij->i',delta,h)
        v=inv*np.einsum('ij,j->i',k,direction)
        dist=inv*np.einsum('ij,ij->i',k,side)
        hit=np.where((u>=-.00001)&(v>=-.00001)&(u+v<=1.00001)&(dist>0),dist,0.)
        index=np.argmax(hit)
        assert hit[index]>10
        row=np.maximum([1-u[index]-v[index],u[index],v[index]],0.)@skin[index]
        return start+direction*hit[index],row
    def band(y,half):
        # Interpolated probes express only the intended path on the coat.
        # Project outwards to the most exposed surface, including shoulder.
        points=np.array(half+[(-x,v,z) for x,v,z in half[-2::-1]])
        dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
        t=np.linspace(0,dist[-1],85)
        nominal=np.column_stack([np.interp(t,dist,col) for col in points.T])
        found=[pick(y,p) for p in nominal]
        centres,w=(np.stack(x) for x in zip(*found))
        w=gaussian_filter1d(w,1.4,axis=0)
        centres=gaussian_filter1d(centres,.9,axis=0)
        tangent=norm(np.gradient(centres,axis=0))
        outward=norm(np.cross(tangent,[0,0,1]))*(1 if y>0 else -1)
        centres+=outward*.89
        weights=[]
        for row in w:
            weights.append([(names[j],row[j]) for j in np.flatnonzero(row>.000001)])
        tree=cKDTree(centres)
        def fit(p):
            return [weights[k] for k in tree.query(p)[1]]
        def leather(f):
            for dz,col,width in ((-1.17,0x54301f,.75),(0.,0x805030,.93),(1.17,0x633822,.75)):
                tube(f,TACK,centres+[0,0,dz],width,8,ink(col),guide=(0,0,1))
            for j in range(2,len(centres)-2,2):
                for dz in (-1.35,1.35):
                    start=centres[j]+outward[j]*.74+[0,0,dz]
                    end=centres[j+1]+outward[j+1]*.74+[0,0,dz]
                    f.rod(TACK,start,end,.097,n=5,c=ink(0xd6ac72))
            for j in (15,len(centres)-16):
                # Leather tabs come up to a brass ring with a short tongue.
                c=centres[j]+outward[j]*1.14
                ring=[c+2.38*tangent[j]*cos(t)+[0,0,2.38*sin(t)] for t in np.arange(20)*tau/20]
                tube(f,BRASS,ring,.43,7,ink(0xc4934d),True,outward[j])
                tube(f,BRASS,[c-[0,0,2.26],c+outward[j]*.51,c+[0,0,1.6]],
                     [.28,.29,.15],6,ink(0xa96e37))
                for k in (-3,3):
                    x,y,z=centres[j+k]+outward[j+k]*1.04
                    f.round(BRASS,x,y,z-.46,.46,n=8,c=ink(0xad7543))
        a.craft(fit,leather)
    band(14,[(22,14,101),(23,24,95),(23.3,34,89),(22,40,85),
             (17,48,82),(11,52,81),(0,55,80.6)])
    band(-23,[(22,-25,96),(22,-36,89),(23.2,-44,85),(21,-51,82),
              (18.3,-56,81),(11,-61,81),(0,-63,81)])


def cargo(a):
    breast_and_breeching(a)
    def saddle(f):
        # Padded blanket follows the ribs. Sewn ochre borders and a second
        # folded layer sit below the two wooden crosspieces of the pack tree.
        rib=[(-23.2,78),(-23.4,88),(-21,98),(-16,103.7),(-9,107.5),(0,109),
             (9,107.5),(16,103.7),(21,98),(23.4,88),(23.2,78)]
        for dy,col,off in ((32,0x71432b,1.3),(30.4,0xb18447,2.1),(29.7,0x5a3024,2.3),
                           (28.5,0x875032,2.6),(26,0x314744,3),(25,0x98613f,3.3),(24,0x344e4c,3.6)):
            curve=[(x*(1+off*.011),z+off) for x,z in rib]
            for j in range(len(curve)-1):
                f.face(COAT,[(x,y-5,z) for y,u in ((-dy,j),(-dy,j+1),(dy,j+1),(dy,j))
                             for x,z in [curve[u]]],ink(col))
            for end in (-dy-5,dy-5):
                tube(f,COAT,[(x,end,z) for x,z in curve],.55,6,ink(col))
        # Two narrow zigzag selvedges across the coloured wool.
        for end in (-1,1):
            curve=np.array([(x*1.038,z+3.78) for x,z in rib])
            steps=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
            coords=np.column_stack([np.interp(np.linspace(0,steps[-1],48),steps,x)
                                    for x in curve.T])
            tube(f,COAT,[(x,-5+end*(21.4+1.55*(k%2)),z) for k,(x,z) in enumerate(coords)],
                 .26,5,ink(0xc89d55))
        for y in (-21,11):
            for s in (-1,1):
                f.rod('HeldCedar',(-4*s,y,120),(22.7*s,y,100),2.56,n=8)
                f.rod('HeldCedar',(20*s,y,102),(29*s,y,102),1.98,n=8)
            for i in (-1,0,1):
                tube(f,TACK,[(6.2*cos(t),y+3.1*sin(t),117.7+i*.86+1.1*cos(t))
                             for t in np.arange(20)*tau/20],.53,6,ink(0x6c442a),True,(0,0,1))
        # Belly girth.
        for y,r,z in ((10,24,83),):
            for j in (-1.3,0,1.3):
                tube(f,TACK,[(r*cos(t),y+j,z+27.38*sin(t)) for t in np.arange(48)*tau/48],
                     .87,7,ink(0x663a26),True,(0,1,0))
        for s in (-1,1):
            f.rod('HeldCedar',(21.6*s,-28,102),(21.6*s,18,102),2.1,n=9)
    a.craft('Saddle',saddle)
    for s in (-1,1):
        x=41*s
        y=-5
        # Deep, flared panniers. A dark interior and base remain visible
        # on the way home. Neither the willow nor its handles shrink away.
        def hamper(f):
            def ring(r,b,z):
                return [(x+r*cos(t),y+b*sin(t),z) for t in np.arange(28)*tau/28]
            shape=[(11.7,17,71),(12,17.4,72),(12.7,18.1,78),(14.1,20.2,94),
                   (14.7,21,101),(14.7,21,103),(13.8,20,103.1),(13.5,19.8,101),(11,16.4,73)]
            circles=[ring(*r) for r in shape]
            for k,(one,two) in enumerate(zip(circles,circles[1:])):
                for i in range(len(one)):
                    j=(i+1)%len(one)
                    f.face('HeldWare_Wicker',[one[i],one[j],two[j],two[i]],
                           .94 if k<6 else .63,[(i*2.3,one[i][2]*1.45),((i+1)*2.3,one[i][2]*1.45),
                                             ((i+1)*2.3,two[i][2]*1.45),(i*2.3,two[i][2]*1.45)])
            f.face('HeldWare_Wicker',circles[0][::-1],.45)
            f.face('HeldWare_Wicker',circles[-1],.37)
            for i in range(28):
                tube(f,TACK,[row[i] for row in circles[:6]],.43,5,
                     ink(f.rng.choice((0x976033,0xa17244,0x805128,0x704429))))
            for z,r,b,w in ((71.8,12,17.4,.81),(76,12.45,17.8,.48),
                            (93,14.1,20.2,.42),(99,14.7,20.8,.61),(102.8,14.5,20.86,1.05)):
                tube(f,TACK,ring(r,b,z),w,6,ink(0xae7840),True,(0,0,1))
            for end in (-1,1):
                for i in (-.49,.49):
                    tube(f,TACK,[(u*s,y+end*v+i,z) for u,v,z in (
                        (49,15.5,93.5),(51,16,96),(51.6,16.7,101),(50.9,17.5,104.5),
                        (48.3,18.4,107.2),(44,18.8,109.4),(39,19,110.1),
                        (34,18.5,109.4),(30,18,108),(23,16,105),(20,16,103),(19,16,101),
                        (21,15.6,99),(25,15,96),(29.5,14,92.5),(32,12,91))],
                         .67,7,ink(0xc29658 if i<0 else 0xa47b47))
                for off in (-1,0,1):
                    tube(f,TACK,[(s*(22+3.27*cos(t)),y+end*(16+off*.97),102+3.25*sin(t))
                                 for t in np.arange(16)*tau/16],
                         .56,6,ink(0xb5864d),True,(0,1,0))
                f.round(TACK,s*50.5,y+end*16.1,94.62,1.48,n=9,c=ink(0x9f713d))
                # Short toggles lock the splices through the willow.
                f.rod('HeldCedar',(s*46,y+end*16.78,94.4),
                      (s*51.67,y+end*12.68,93.3),.68,n=7)
                f.rod('HeldCedar',(s*30,y+end*8.8,91.7),
                      (s*34,y+end*14.3,90.7),.63,n=7)
            for i in (-.7,.7):
                tube(f,TACK,[(u*s,y+i,z) for u,z in ((22,104),(28,91),(32,70),
                             (42,69.6),(53,70.7),(55,83),(56.7,97),(55.8,102))],
                     .86,7,ink(0x734829))
            f.box(TACK,57.66*s,y,90,1.05,5.3,6.2,b=.41,c=ink(0x603622))
            f.round(BRASS,58.4*s,y,92,.85,c=ink(0xbd8445),n=9)
        a.craft('Saddle',hamper)
        def catch(f):
            # The lower layers lie against the base. Keep the most detailed
            # gills, ray fins and eyes on the visible surface of the catch.
            for row in range(5):
                for slot in (-1,0,1):
                    u=slot*(5.35+row*.17)
                    v=.47*sin(slot+row*3.)
                    f0=f.sub((x+s*u)*.01,(y+s*v)*.01,(75.5+4.39*row)*.01,
                             90+180*((row+slot)%2)+3.8*sin(slot*1.7+row))
                    gear.fish(f0,.229+row*.008-.03*abs(slot),85+6*slot,detail=False)
            for i,(u,v,z,l,w,ang) in enumerate((
                (-5,-1,97,.30,85,84),(3,2,97,.305,85,99),(0,-6,99,.215,88,5),
                (-6.1,0,102.1,.269,83,91),(6,1,102,.279,97,-91),(-.7,0,103.4,.346,78,-78),
                (1,4,107,.27,73,45))):
                gear.fish(f.sub((x+s*u)*.01,(y+s*v)*.01,z*.01,ang+(180 if s<0 else 0)),
                          l,w,detail=i>2)
        a.craft('PackCatch',catch,True)


def lead(a):
    # A continuous cord with transverse rings. Each bone controls exactly
    # one ring, so the end triangles remain attached to both hands and tack.
    keys=[f'Line{i:02d}' for i in range(TIES)]
    a.loft(keys,[(*a.bind[k],.81,.81,0xb39366) for k in keys],q=(0,0,1),n=8,mat=LINE)


def model(equipment=(cargo,lead),hook=True):
    # Use the short grain for pigmentation and the fibre relief for hair
    # direction. The long locks' stripes overwhelm the coat at street range.
    sw.finish(PELT,0xffffff,.99,0.,person=True,both=True,
              colorMap='SkinHide_C',normalMap='Tresses_N',armMap='Tresses_M')
    for m,r,t in ((COAT,.9,0.),(TACK,.66,0.),(BRASS,.37,.73),(EYE,.19,.09),(LINE,.89,0.)):
        sw.finish(m,0xffffff,r,t,person=True,both=True)
    a=Animal()
    trunk(a)
    face(a)
    tack(a,hook)
    limbs(a)
    for fn in equipment:
        fn(a)
    return a
