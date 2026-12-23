"""Soft verges and return trails on the existing western hillside."""
from math import ceil, pi, cos, sin
from functools import lru_cache
import numpy as np
import district_land as land
from east_grove_site import BLOCK, FOSSIL, ground

# A junction is an actual shared waypoint. Each ribbon begins or ends at
# the low step of its own flight so players can recover after leaving a walk.
TRAILS={
    'sweep':(3.24,[(-36.,377.),(-40.453,377.),(-47.,378.49),(-52.,381.692),
        (-57.,386.),(-68.22,388.473),(-75.84,392.181),(-82.94,397.436),
        (-85.475,403.882),(-83.8,410.),(-81.46,414.418),(-80.271,421.412),
        (-84.,428.),(-90.,430.),(-96.,430.),(-99.,430.)]),
    'orchard':(2.64,[(-54.,394.),(-54.,391.),(-54.43,389.47),(-57.,386.)]),
    'slipway':(3.19,[(-73.5,409.5),(-76.256,409.5),(-80.45,410.799),(-83.8,410.)]),
    'cypresses':(2.91,[(-84.,428.),(-77.216,435.52),(-72.623,436.713),
        (-67.379,435.628),(-60.,434.442)]),
    'channel':(2.58,[(-60.,430.),(-60.,434.442),(-60.226,437.659),
        (-57.368,440.117),(-53.231,441.862),(-52.,444.),(-52.,446.)]),
    'western':(2.785,[(-84.,428.),(-88.701,434.321),(-90.274,440.777),
        (-89.482,449.445),(-87.109,457.736),(-81.933,462.176),
        (-77.536,462.637),(-73.218,462.),(-71.,462.)]),
    'lime':(2.38,[(-77.536,462.637),(-78.126,467.961),(-80.212,474.123),
        (-78.306,479.431),(-72.546,483.103),(-64.351,483.284),
        (-56.809,482.251),(-53.,480.159),(-53.,477.)]),
    'valley':(3.152,[(-53.,480.159),(-48.722,484.486),(-46.714,488.556),
        (-41.145,492.159),(-32.222,494.885),(-23.296,499.336),
        (-16.617,497.532),(-13.21,495.116),(-11.,495.)]),
    'spring':(2.846,[(-34.,462.),(-31.295,462.55),(-29.218,467.843),
        (-28.633,469.716),(-27.,470.)]),
    'bank':(2.429,[(-31.295,462.55),(-32.174,456.877),(-31.673,451.759),
        (-33.,445.),(-32.12,441.248),(-29.,440.)]),
    'crosswood':(2.871,[(-33.,445.),(-37.876,438.576),(-45.442,435.176),
        (-50.337,435.932),(-56.784,435.497),(-60.,434.442)]),
    'almond':(2.366,[(-23.296,499.336),(-24.422,490.922),(-26.379,483.752),
        (-29.174,475.601),(-29.218,467.843)]),
    'rainCorner':(1.935,[(16.346,486.412),(16.346,487.637),(18.147,488.093),
        (19.515,486.881),(19.633,485.49),(19.734,484.091)]),
    'upperReturn':(2.541,[(13.,377.),(16.735,377.331),(20.431,381.147),
        (19.751,384.631),(17.,386.116),(17.,389.)]),
    'lowerReturn':(2.511,[(10.,431.),(10.095,435.103),(7.,440.),
        (9.326,443.719),(13.837,447.512),(13.,452.676),(13.,455.)])
}


@lru_cache(None)
def trace(key):
    """Hermite interpolation, clipped tangents at very unequal intervals."""
    width,control=TRAILS[key]
    pts=np.asarray(control)
    diff=pts[1:]-pts[:-1]
    lengths=np.hypot(*diff.T)
    axes=diff/lengths[:,None]
    dirs=axes[1:]+axes[:-1]
    span=np.minimum(lengths[1:],lengths[:-1])
    tangent=np.vstack([diff[0],dirs*span[:,None]*.53,diff[-1]])
    part=[]
    for j,(a,b) in enumerate(zip(pts,pts[1:])):
        count=max(3,ceil(lengths[j]/.835))
        t=np.arange(count)[:,None]/count
        part.append((1.-t)**2*((1.+2.*t)*a+t*tangent[j])+
                    t*t*((3.-2.*t)*b-(1.-t)*tangent[j+1]))
    xy=np.vstack(part+[pts[-1]])
    z=land.ground_z(*xy.T)
    return np.column_stack((xy,z))


def trail_walks():
    return {k:trace(k).round(4).tolist() for k in TRAILS}


@lru_cache(None)
def verges():
    return np.vstack([np.column_stack((trace(k)[:,:2],np.full(len(trace(k)),w/2)))
                     for k,(w,_) in TRAILS.items()])


def room(x,y):
    a=verges()
    d=np.hypot(x-a[:,0],y-a[:,1])
    return float((d-a[:,2]).min())


def pathways(p):
    """The visual shoulders taper into the native relief, no floating curbs."""
    for i,(k,(width,_)) in enumerate(TRAILS.items()):
        a=trace(k)
        xy=a[:,:2]
        delta=np.gradient(xy,axis=0)
        direction=delta/np.hypot(*delta.T)[:,None]
        normal=direction[:,::-1]*(-1,1)
        length=np.cumsum(np.hypot(*delta.T))
        r=width*.5
        deform=(sin(i+.63)+np.sin(length*.342+i)+.47*np.sin(length*.831+2*i))*.045
        u=np.array([-1.281,-.99,-.796,0.,.796,.99,1.281])
        lane=u[None,:]+np.abs(u[None,:])*deform[:,None]
        # On a tight bend the two edges must not fold over the centreline.
        arc=np.diff(xy,axis=0)
        turn=np.diff(direction,axis=0)
        radii=.589*np.hypot(*arc.T)/np.maximum(np.hypot(*turn.T),1.e-6)
        half=np.minimum(r,np.minimum(np.r_[r,radii],np.r_[radii,r]))
        for j in range(1,len(half)):
            half[j]=min(half[j],half[j-1]+.212)
        for j in range(len(half)-1,0,-1):
            half[j-1]=min(half[j-1],half[j]+.212)
        points=xy[:,None,:]+half[:,None,None]*lane[:,:,None]*normal[:,None,:]
        # The west edge is open to the level verge, outside the Hippodrome.
        points[:,:,0]=np.maximum(points[:,:,0],-99.)
        grade=land.ground_z(*points.transpose(2,0,1))
        layer=.014+(i%5)*.009
        lift=np.array([-.013,layer,layer+.007,layer+.014,layer+.007,layer,-.013])
        grade=grade+lift[None,:]
        xyz=np.concatenate([points,grade[:,:,None]],axis=2)
        for j in range(len(a)-1):
            for t in range(len(u)-1):
                mat='GroveCartGrit' if t in (2,3) else 'GroveLeafVerge'
                mark=.977 if t in (2,3) else (.809 if t in (1,4) else .722)
                quad=[xyz[j,t],xyz[j+1,t],xyz[j+1,t+1],xyz[j,t+1]]
                p.face(mat,quad,mark+.035*cos(j*.511))
            if j<3 or j>len(a)-4:continue
            side=1 if j%2 else -1
            if j%6==2:
                x,y=points[j,1 if side<0 else -2]
                h=ground(x,y)
                if x<-97:continue
                f=p.sub(x,y,h,a=p.rng.random()*360.)
                f.drum(FOSSIL,0,0,-.057,.113,.162,7,c=.791,top=.079)
                f.drum(BLOCK,.188,.128,-.038,.076,.115,6,c=.74,top=.044)
            if j%4==1:
                # A few wind-blown scraps mark shade, not a uniform leaf carpet.
                for n in range(p.rng.randint(2,6)):
                    x,y=xy[j]+normal[j]*(r*side*p.rng.uniform(.37,.936))+direction[j]*p.rng.uniform(-.3,.34)
                    z=ground(x,y)+layer+.024
                    f=p.sub(x,y,z,p.rng.random()*360.)
                    t=p.rng.uniform(.63,1.236)
                    f.face('GroveFallenLeaf',[(-.07*t,0,0),(.013,-.027*t,.006),(.073*t,0,.014),(.016,.027*t,.006)],
                           p.rng.uniform(.7,.98),[(.02,.51),(.52,.03),(.98,.5),(.52,.96)])


def pathbed(p,x,y,w,d,seed):
    """Irregular bed of fallen leaves at the original ground height."""
    phase=seed*.711
    n=15
    u=np.arange(n)*2*pi/n
    radius=1+.117*np.sin(u*3+phase)+.09*np.cos(u*7+phase*3)
    X=x+w*radius[None,:]*np.cos(u)[None,:]*np.array([[.34],[.662],[.885],[1.]])
    Y=y+d*radius[None,:]*np.sin(u)[None,:]*np.array([[.34],[.662],[.885],[1.]])
    terrain=land.ground_z(X,Y)
    Z=terrain+np.array([[.012],[.016],[.012],[-.047]])
    mid=(x,y,ground(x,y)+.017)
    layer=np.stack([X,Y,Z],axis=2)
    for i in range(n):
        j=(i+1)%n
        p.face('GroveWoodland',[mid,layer[0,i],layer[0,j]],.647)
        for r in range(3):
            mat='GroveWoodland' if r==0 else 'GroveLeafVerge'
            points=[layer[r,i],layer[r+1,i],layer[r+1,j],layer[r,j]]
            p.face(mat,points,.784 if r==0 else .902)
