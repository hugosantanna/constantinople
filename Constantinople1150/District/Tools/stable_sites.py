"""First Hill set-out in metres. Art is right-handed, the city uses Y south.

The palace plot is placed against the polo field. Only the local campaign
slope changes. The full city and existing Mangana quay retain their grades.
"""
from dataclasses import dataclass
import numpy as np
from shore_plan import shore, YAW
from stonework import rot


@dataclass(frozen=True)
class Plot:
    name: str
    size: tuple
    centre: tuple
    yaw: float

    @property
    def base(self):
        return self.size[0]/2,self.size[1]/2,0.

    def at(self,x,y,h=0.):
        """From coordinates in the original drawings to the campaign."""
        u,v,_=self.base
        a,b,z=self.centre
        dx,dy=rot(x-u,v-y,self.yaw)
        return a+dx,b+dy,z+h

    def local(self,xy):
        c,s=rot(1.,0.,self.yaw)
        return (np.asarray(xy)-self.centre[:2])@np.array([[c,s],[s,-c]])+self.base[:2]


PALACE=Plot('Imperial',(18.,7.),(229.7762,476.138,-25.25),-48.)
LANDING=Plot('Landing',(8.,4.),(*shore(27.75,4.06),-30.991),YAW)
MARKET=Plot('Market',(3.2,3.2),(-90.,-160.,-.69),144.)
PLOTS=(PALACE,LANDING,MARKET)


# Preserve the training rail and Watch Road west of X -3.62. The approach
# to each gate is nearly level. Fall away more gently on the riding side.
RAMP=np.array([[2.87,7.20],[2.82,6.40]])
SHELF=np.array(PALACE.base[:2])+.70
BED=PALACE.centre[2]-.023


def weights(local):
    blend=np.where(local<0.,RAMP[0],RAMP[1])
    t=np.clip((SHELF+blend-np.abs(local))/blend,0.,1.)
    w=t*t*(3.-2.*t)
    grad=-6.*np.sign(local)*t*(1.-t)*w[...,::-1]/blend
    return w.prod(axis=-1),grad


def planting(x,y,z):
    """Apply the campaign height correction to both roots and trunk proxies."""
    if abs(x-PALACE.centre[0])>20 or abs(y-PALACE.centre[1])>20:
        return z
    t,_=weights(PALACE.local((x,y))-PALACE.base[:2])
    return float(z+t*(BED-z))


def _refine(v,f,centre,turn,maximum):
    """Split both sides of matching edges, including original UV seams.

    The existing triangles here are up to 12.65 m wide. A local patch needs
    finer sampling without cutting a hole, stacking a floor over grass or
    introducing cracks at the join. Eligibility depends only on edge ends.
    """
    pending=f.copy()
    done=[]
    for _ in range(32):
        ids=pending[:,:3]
        xy=(v['pos'][ids,:2]-centre)@turn
        other=xy[:,[1,2,0]]
        length=((xy-other)**2).sum(axis=-1)
        reaches=((np.minimum(xy,other)<=SHELF+RAMP[1])&
                 (np.maximum(xy,other)>=-SHELF-RAMP[0])).all(axis=-1)
        scores=np.where(reaches,length,0.)
        match=scores.max(axis=1)>maximum*maximum
        done.append(pending[~match])
        if not match.any():
            return v,np.vstack(done)
        split=pending[match]
        start=np.argmax(scores[match],axis=1)
        a,b,c=(split[np.arange(len(split)),(start+i)%3] for i in range(3))
        ends,new=np.unique(np.sort(np.column_stack((a,b)),axis=1),axis=0,return_inverse=True)
        k=new.ravel()+len(v)
        mid=np.empty(len(ends),dtype=v.dtype)
        for key in v.dtype.names:
            mean=v[key][ends].mean(axis=1)
            mid[key]=np.rint(mean) if key=='rgba' else mean
        mid['normal']/=np.maximum(np.linalg.norm(mid['normal'],axis=1,keepdims=True),1.e-8)
        v=np.concatenate((v,mid))
        first,second=split.copy(),split.copy()
        first[:,:3]=np.column_stack((a,k,c))
        second[:,:3]=np.column_stack((k,b,c))
        pending=np.vstack((first,second))
    raise ValueError('Stable terrace refinement did not converge')


def terrace(v,f):
    """Feather the court out into the slope. Collision uses this very mesh."""
    x,y,z=PALACE.centre
    centre=np.array([x,y])
    c,s=rot(1.,0.,PALACE.yaw)
    turn=np.array([[c,-s],[s,c]])
    v,f=_refine(v,f,centre,turn,1.04)
    local=(v['pos'][:,:2]-centre)@turn
    w,grad=weights(local)
    use=w>0.
    h=v['pos'][use,2].astype(float)
    n=v['normal'][use].astype(float)
    if not np.all((n[:,2]>.85)&(np.abs(h-z)<2.)):
        raise ValueError('Recheck palace site. The original slope has changed.')
    # Keep orchard soil below the bottom of the gaps between the pavers.
    dz=BED-h
    n[:,:2]=n[:,:2]*(1.-w[use,None])-n[:,2:]*dz[:,None]*(grad[use]@turn.T)
    v['normal'][use]=n/np.linalg.norm(n,axis=1,keepdims=True)
    v['pos'][use,2]=h+w[use]*dz
    return v,f
