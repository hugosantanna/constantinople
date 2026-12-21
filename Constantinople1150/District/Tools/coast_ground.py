"""Sample the actual reduced, already clipped shore in Boukoleon metres."""
from collections import defaultdict
from math import floor

import numpy as np

from campaign_mesh import load
import marmara_site as site


class Bank:
    def __init__(self,scene):
        data,faces=load(scene/'FH_DistancePeninsula.regia')
        x,y,z=data['pos'].astype('d').T
        u,v=site.local(x,y)
        p=np.column_stack((u,v,z-site.SEA))[faces[:,:3]]
        p=p[(p[:,:,0].max(1)>-3500.)&(p[:,:,0].min(1)<-170.)&
            (p[:,:,1].max(1)>-427.)&(p[:,:,1].min(1)<177.)]
        a,b,c=p[:,0],p[:,1],p[:,2]
        b=b-a
        c=c-a
        det=b[:,0]*c[:,1]-b[:,1]*c[:,0]
        assert np.all(abs(det)>.000001)
        self.coeff=np.column_stack((a,c[:,1]/det,-c[:,0]/det,
                                     -b[:,1]/det,b[:,0]/det,b[:,2],c[:,2])).tolist()
        self.bins=defaultdict(list)
        for i,(l,h) in enumerate(zip(np.floor(p[:,:,:2].min(1)/12.).astype(int),
                                     np.floor(p[:,:,:2].max(1)/12.).astype(int))):
            for m in range(l[0],h[0]+1):
                for n in range(l[1],h[1]+1):
                    self.bins[m,n].append(self.coeff[i])

    def __call__(self,x,y):
        z=-99.
        for u,v,w,a,b,c,d,e,f in self.bins.get((floor(x/12.),floor(y/12.)),()):
            da=(x-u)*a+(y-v)*b
            db=(x-u)*c+(y-v)*d
            if min(da,db)>=-1.e-5 and da+db<=1.00001:
                z=max(z,w+da*e+db*f)
        return z

    def shore(self,x):
        for v in range(150,-294,-2):
            if self(x,v)>=.0:
                a,b=float(v),float(v+2)
                for _ in range(7):
                    mid=.5*(a+b)
                    if self(x,mid)>=0.:a=mid
                    else:b=mid
                return .5*(a+b)
        raise ValueError(f'no dry shore at {x}')
