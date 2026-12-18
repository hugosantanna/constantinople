"""An original travelling visitor and a second customer at the bread stall.
All trajectories use the same local +Y forward convention as the district.
"""
from wardrobe import Person
from motion import *
from footwork import Footwork
from bread import PEOPLE
from functools import lru_cache

# The visitor and the resident customer share arm lengths. The visitor gets
# a dedicated face, a madder mantle, an indigo tunic and a small belt purse.
TRAVELLER=Person('Wayfarer',33,1.712,6,0x325265,.504,0x332218,0x644028,
    form=(.691,.201,.108),trim=0xd8ae6d,beard=.51,boot=.354,
    border=True,purse=True,cloak=0x873d31,hose=0x4c3831,shoe=0x4a3022,cut='curly')
WALK=1.38
RUN=2.54

def travelling_clothes(o):
    """Garment trim, leather strap and a small working satchel.
    Follow the actual mantle grid and its weights for the narrow bands.
    """
    idx=o.pieces['mantle'][0]
    _,v,w,uv,faces,c,n=o.buffers[idx]
    v=v.reshape(-1,72,3);w=w.reshape(*v.shape[:2],-1)
    # Sew the contrasting warp into the cloth. Slight piping catches light.
    def strip(rows,key,pattern=0):
        ids=np.arange(v.shape[0])[rows]
        b=v[rows].copy()
        scale=np.maximum(0.,b[:,:,2]-1.28)*.019
        b[:,:,1]-=.006
        b[:,:,2]+=.005+scale
        b[:,:,0]*=1.024
        t=np.linspace(0.,3.72,len(b[0]))[None,:]+np.zeros(b.shape[:2])
        u=np.linspace(.01,.99,len(ids))[:,None]+0.*t
        if pattern:
            o.sheet('WovenBands',b,w[rows],0xf8e1b1,cyclic=False,uv=np.stack((u,t),-1),tag=key)
        for i in [0,-1]:
            o.tube('Brocade',b[i],w[ids[i]],.0026,o.band,n=5,tag=key)
    strip(slice(10,13),'yoke',1)
    strip(slice(-6,-3),'hem',1)
    # Raised leather binding winds across the back from the left shoulder.
    # The grid is sampled in the same order everywhere along the path.
    u=np.linspace(0.,1.,51)
    cols=np.interp(u,[0.,.16,.50,.88,1.],[53.,46.,33.,22.,16.])
    rows=np.interp(u,[0.,.16,.52,1.],[6.7,10.1,14.3,17.24])
    def lookup(a,r,s):
        i=r.astype('i');j=s.astype('i')
        lo=a[i,j]+(a[i,j+1]-a[i,j])*(s-j)[:,None]
        hi=a[i+1,j]+(a[i+1,j+1]-a[i+1,j])*(s-j)[:,None]
        return lo+(hi-lo)*(r-i)[:,None]
    def line(dx):
        p=lookup(v,rows+dx,cols+dx*1.3)
        p[:,1]-=.023
        p[:,0]*=1.044
        p[:,2]+=.007+.012*(1.-u)**9
        return p
    weights=lookup(w,rows,cols)
    direction=line(.06)-line(-.06)
    direction/=np.maximum(np.linalg.norm(direction,axis=1)[:,None],.000001)
    points=line(0.)[:,None,:]+direction[:,None,:]*np.linspace(-.024,.024,5)[None,:,None]
    o.sheet('Cobbler',points,weights[:,None,:],0x5d341e,cyclic=False,tag='sling')
    for j in (0,-1):
        o.tube('Cobbler',points[:,j],weights,.0027,0x98603a,n=5,tag='sling')
    # A two-piece belt bag with a folded flap and a bronze catch.
    z=np.linspace(-1.,1.,17)
    x=np.linspace(-1.,1.,26)
    X,Z=np.meshgrid(x,z)
    centre=np.array([-.176,-.268,.969])
    def pocket(depth):
        yy=depth-.017*(1.-X*X)-.019*(1.-Z*Z)
        xx=.123*X*(1.-.13*Z**6)
        zz=.098*Z*(1.-.14*X**8)-.016*X
        return centre+np.stack([xx,yy-.037*X+.026*Z,zz],-1)*o.k
    tie=lookup(w,np.array([18.6]),np.array([18.]))[0]
    a=pocket(-.021);b=pocket(.068)
    o.sheet('Cobbler',a,tie,0x784327,cyclic=False,tag='pouch')
    o.sheet('Cobbler',b,tie,0x563821,cyclic=False,flip=True,tag='pouch')
    for part in (lambda q:q[:,0],lambda q:q[:,-1],lambda q:q[0],lambda q:q[-1]):
        o.sheet('Homespun',np.stack([part(a),part(b)]),tie,0x4f301e,cyclic=False,tag='pouch')
        o.tube('Cobbler',part(a),tie,.0031,0xb4793d,n=5,tag='pouch')
    flap=a[6:].copy();flap[:,:,1]-=.009
    flap[:,:,2]+=.031*X[6:]**2
    o.sheet('Cobbler',flap,tie,0x8b5230,cyclic=False,tag='pouch')
    o.tube('Brocade',flap[0],tie,.0031,0xcd9564,n=5,tag='pouch')
    o.bead('CopperThin',flap[1,13]+np.array([0.,-.006,.0]),tie,[.014,.006,.014],0xdca35b,n=16,tag='pouch')


def stride(rig,phase,run=False):
    """One stride, including both contacts. Two full foot plants per loop.
    During running, there are two short airborne periods. The ankle travels
    at the inverse of the carrier speed during each supporting stance.
    """
    t=phase%1.
    u=tau*t
    q=sin(u);c=cos(u-.181)
    k=rig.k
    length=(RUN if run else WALK)*k
    p=Pose(rig)
    ankles=[];heels=[]
    for i,(s,g) in enumerate(LR):
        a=rig.a.joint('foot'+s)
        f=(t+.5*i)%1.
        if run:
            swing=sat((f-.317)/.683)
            y=length*(.116-f+ease(swing))
            toe=ease((f-.173)/.179)*(1.-ease((f-.485)/.361))
            heel=ease((f-.788)/.147)*(1.-ease((f-.942)/.127))+(1.-ease((f+.058)/.127))
            pitch=-53.*toe+8.*heel
            z=(.126*sin(radians(max(0.,-pitch)))+.061*sin(radians(max(0.,pitch)))+
                .218*sin(pi*swing)**2*(1.+.417*cos(pi*swing)))*k
        else:
            y,z,pitch=footpath(f,length,k)
        ankles.append(np.array([(.057 if run else .076)*k*g,.012*k+y,a[2]+.012*k+z]))
        heels.append(pitch)
    lift=(-.037-.038*cos(2*u-1.103)) if run else (-.041-.023*cos(2*u-.275))
    shift=(.027 if run else .034)*sin(u-.197)
    p.bone('pelvis',angle((9.8 if run else 6.5)*c)@angle(2.95*q,'Y'),np.array([shift,.0,lift])*k)
    p.bone('spine_01',angle(-7.8*c)@angle(-2.57*q,'Y')@angle(-6.2 if run else -3.,'X'))
    p.bone('spine_02',angle(-6.2*c if run else -3.1*c)@angle(-3.1 if run else 0.,'X'))
    p.bone('spine_03',angle(-6.6*c if run else -3.1*c)@angle(-1.52 if run else 1.32,'X'))
    p.look((9.7 if run else 6.9)*c,(6.5 if run else -1.1)-1.17*sin(2*u),-1.4*q)
    p.legs(ankles,3.6 if run else 5.,heels)
    for i,(s,g) in enumerate(LR):
        if run:
            p.arm(s,g,-21.-34.*g*c,68.-7.*g*c,13.,12.5+8.1*g*c,roll=6.,curl=32.,wrist=-6.)
        else:
            p.arm(s,g,-9.-22.*g*c,25.+3.6*g*c,13.,5.,roll=8.,curl=19.,wrist=-6.)
    for j in range(8):
        x,y=sin(j*pi/4),cos(j*pi/4)
        # Weights on the rear mantle share the centre skirt lever.
        a=(19. if run else 13.)*c*x+(21. if run else 14.)*y*abs(c)
        a+=3.4*q*x+2.1*(1.-c**2)
        if j==4:a-=4.+(14.+4.*cos(2*u+.47) if run else 0.)
        p.bone('fold_'+str(j),angle(a,'X')@angle(1.7*sin(u+4*x),'Y'))
    return p.solve()

# In the first half the neighbour clears the counter and turns towards
# the side table. In the second half he takes a different line back.
@lru_cache(None)
def customer_path(k,back):
    x,y,yaw=PEOPLE['BreadBuyer']
    a=(x,y,yaw,.12,.063)
    b=(-4.036,-1.833,8.,.117,-.039)
    marks=[
      (.09,.51,1,-2.799,-2.865,136.,.119,.028),
      (.51,.92,-1,-3.014,-2.743,111.,.132,.008),
      (.92,1.31,1,-3.33,-2.631,75.,.105,.022),
      (1.31,1.72,-1,-3.603,-2.434,49.,.107,.003),
      (1.72,2.12,1,-3.826,-2.17,36.,.116,.013),
      (2.12,2.54,-1,*b),
      (2.54,2.92,1,*b)]
    leaving=[
      (.08,.49,-1,-3.92,-1.911,-46.,.122,.016),
      (.49,.91,1,-3.719,-2.083,-86.,.111,.011),
      (.91,1.34,-1,-3.421,-2.281,-118.,.118,.003),
      (1.34,1.73,1,-3.163,-2.491,-135.,.123,.027),
      (1.73,2.12,-1,-2.909,-2.717,-138.,.113,.009),
      (2.12,2.55,1,x,y,-180.,.12,.063),
      (2.55,2.93,-1,x,y,-180.,.12,.063)]
    track=Footwork(k,b if back else a,leaving if back else marks)
    if back:track.start=np.array(a[:3])
    return track

def customer(o,t):
    from bakers import settle,reach,between
    p=Pose(o.rig)
    sec=t*6.4
    back=sec>=3.2
    track=customer_path(p.rig.k,back)
    track.apply(p,sec-3.2 if back else sec)
    u=t*tau
    f=ease(sec/.42)*(1.-ease((sec-5.94)/.46))
    gaze=ease((sec-2.02)/.81)*(1.-ease((sec-3.34)/.8))
    settle(p,t,5.33+2.37*gaze,[.04*p.sway,.022,-.015-.03*f+p.bob],-4.33+3.3*p.sway,
           1.314+1.9*p.sway,(6.23+11.*gaze,-6.-16.*gaze),.12,.063)
    for s,g in LR:
        arm=np.array([.219*g,.241+.032*sin(g),1.008+.031*sin(.55*g)])
        if g<0:arm[2]+=.107*(.5+.5*sin(.76))
        at=between(arm,np.array([.265*g,.133+.048*g*sin(7.*u),.94+.016*p.sway]),f)
        reach(p,s,g,at,[-.254*g,.711,-.52-.69*f],[g,0.,.191],16.,elbow=.263,thumb=7.)
    return p.solve()

# A parameterised two-handed grip. Table endpoints are different, so the
# runtime clamps the input to the last baked key before the looping seam.
def hold(o,r,move=0.):
    from bakers import settle,reach
    p=Pose(o.rig)
    eat=max(0.,move);put=max(0.,-move)
    settle(p,.406,8.1+4.*eat,[.012,.043,-.024],-3.,1.15,(1.,-25.),.12,.063)
    # The lower edge drops below the lens at the belt. At the other
    # extreme the upper crust meets the mouth as the wrists turn up.
    roll=angle(-6.+26.*r+38.*eat-26.*put,'X')
    centre=np.array([-.051*put,.443-.092*eat-.187*put,1.291+.018*r+.208*eat-.417*put])
    pivot=np.array([.0,.0,.053])
    p.bone('HeldLoaf',roll@angle(174.),centre-roll@pivot-p.rig.H[0])
    for s,g in LR:
        pos=centre+roll@np.array([.146*g,-.082,-.008])
        reach(p,s,g,pos,roll@np.array([.121*g,1.,.063]),roll@np.array([g,0.,-.27]),
              16.7,elbow=.225,thumb=23.)
    return p.solve()
