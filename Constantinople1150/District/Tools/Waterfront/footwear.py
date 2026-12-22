"""The resident's ankle shoes and hose, fitted to the original walking sole."""
import numpy as np
from scipy.interpolate import PchipInterpolator, interp1d
from figure import unitrow
from motion import ease, LR


def replace_sheet(suit,index,v,w,col,scale):
    suit.sheet(suit.buffers[index][0],v,w,col,scale=scale,tag='fitting')
    suit.buffers[index]=suit.buffers.pop()
    suit.pieces.pop('fitting')


def discard(suit,tags):
    reject={i for tag in tags for i in suit.pieces.pop(tag,[])}
    keep=[i for i in range(len(suit.buffers)) if i not in reject]
    index={v:i for i,v in enumerate(keep)}
    suit.buffers=[suit.buffers[i] for i in keep]
    for tag,indices in suit.pieces.items():
        suit.pieces[tag]=[index[i] for i in indices if i in index]


def seams(suit,v,weights,radial,side):
    """Small hand-stitches follow the actual vamp and the heel join."""
    rng=np.random.default_rng(1324+side)
    dark=suit.leather*np.array([.56,.64,.72])
    thread=np.array([.263,.14,.087])
    ring=v[5]*.4+v[6]*.6
    skin=weights[5]*.4+weights[6]*.6
    normal=unitrow((ring-ring.mean(0))*[1.,1.,0.])
    def seam(points,bones,n,spacing):
        # Interpolate by arc length. A stitch enters the top of the leather
        # and ends underneath it so it stays attached as the foot bends.
        dist=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=-1))]
        count=round(dist[-1]/spacing)
        t=np.linspace(0.,1.,5)
        stops=(np.arange(count)[:,None]+.1+.78*t)*dist[-1]/count
        xyz=interp1d(dist,points,axis=0)(stops)
        norms=unitrow(interp1d(dist,n,axis=0)(stops))
        w=interp1d(dist,bones,axis=0)(stops)
        for p,h,b in zip(xyz,norms,w):
            path=p+h*(.00087*np.sin(np.pi*t)-.0002)[:,None]
            suit.tube('Brocade',path,b,.00043,thread*rng.uniform(.66,1.07),n=4,tag='sole stitches')
    loop=np.r_[0:40,0]
    seam(ring[loop],skin[loop],normal[loop],.0064)
    # The single quarter seam leans into the heel and continues to the lip.
    row=np.arange(6,49)
    col=30+side*2
    axis=np.broadcast_to(radial[col],(len(row),3))
    line=v[row,col]+axis*.00042
    w=weights[row,col]
    suit.tube('Cobbler',line,w,.00095,dark,5,tag='heel')
    seam(line+.0014*axis,w,axis,.0048)


def low_boot(s):
    # Keep the original support points, toe rocker, ball and foot weights.
    # The front and side references put the mouth near half a sole length.
    k=s.k
    a=np.arange(40)[None,:]*(np.pi/20)
    x,y=np.cos(a),np.sin(a)
    for i,(side,g) in enumerate(LR):
        j=s.pieces['shoes'][i]
        _,v,w,*_=s.buffers[j]
        V=v.reshape(-1,41,3)[:14,:40].copy()
        W=w.reshape(-1,41,w.shape[-1])[:14,:40]
        V[:,:,2]+=k*.001*np.array([0,0,-2,-9,-10.5,-11,-11,-10,-9,-7,-2,0,0,4])[:,None]
        V[0,:,:2]=.070*V[1,:,:2]+.930*V[0,:,:2].mean(0)
        V[1:8,:,2]+=k*.0038*np.exp(-((y+.18)/.27)**2)
        rim=.0031*np.sin(a*2+g)+.0025*np.cos(a*3-.8*g)-.003*y
        V[-2:,:,2]+=k*np.array([[.4],[1.]])*rim
        V[9:]=.5*V[9:]+.25*(np.roll(V[9:],1,1)+np.roll(V[9:],-1,1))
        # A low vamp slopes into a fine welt, keeping the support rows.
        toe=ease((y+.13)/1.11)
        V[2:7,:,2]=V[1,:,2]+k*.001*np.array([2,5.3,7,8.6,10.9])[:,None]
        V[7:12,:,2]-=k*.001*np.array([11,15.2,14.3,8.8,1.8])[:,None]*toe
        V[6:11,:,1]-=k*.001*np.array([1.,3.,5.,4.,2.])[:,None]*toe
        V[6:11,:,0]-=k*.001*np.array([1.4,2.3,5.,4.,1.])[:,None]*x*ease((y+.51)/.72)
        V[4:6,:,:2]=V[3,:,:2]+np.array([.19,.46])[:,None,None]*(V[6,:,:2]-V[3,:,:2])
        t=np.r_[0:6,np.linspace(6.,13.,43)]
        W=interp1d(np.arange(14),W,axis=0)(t)
        V=PchipInterpolator(np.arange(14),V)(t)
        q=t[:,None]
        h=q+.23*g*x+.19*np.cos(a*2+q*.7)
        ridges=sum(np.exp(-((h-p)/.29)**2)-.55*np.exp(-((h-p-.39)/.21)**2)
                   for p in (8.15,9.23,10.67,11.84))
        fold=(.0009+.0037*np.maximum(y,0))*ridges*ease((q-7)/.81)*ease((12.85-q)/.8)
        fold*=.33+.67*ease((q-8.35)/2.43)
        n=unitrow(np.cross(np.roll(V,-1,1)-np.roll(V,1,1),np.gradient(V,axis=0)))
        V+=k*fold[...,None]*n
        rgb=s.leather*np.array([1.315,1.472,1.588])
        value=.91+.085*ridges+.11*x*y+.15*ease((y-.54)/.39)*ease((9.-q)/1.3)
        value[:7]*=np.array([.42,.51,.75,.59,.86,.78,.59])[:,None]
        value[-1]*=1.31
        radial=np.stack([x[0],y[0],y[0]*0],axis=-1)
        V+=.00085*k*ease((q-12.51)/.49)[...,None]*radial
        lip=np.array([[.27,.7,1.08],[1.,1.05,1.18],[1.73,.7,.98],
                      [2.,0,.78],[3.,-4.,.48],[19.,-15.,.23]])
        dr,dz,shade=lip.T
        V=np.concatenate([V,V[-1:]+.001*k*(dz[:,None,None]*[0.,0.,1.]-dr[:,None,None]*radial)])
        W=np.concatenate([W,W[[-1]*len(lip)]])
        value=np.concatenate([value,value[-1:]*shade[:,None]])
        replace_sheet(s,j,V,W,value[...,None]*rgb,.21)
        k0=np.arange(1,39)
        s.emit('Cobbler',V[0],W[0],V[0,:,:2]/.21,np.stack([0*k0,k0+1,k0],1),rgb*.42,tag='sole')
        seams(s,V,W,radial,g)
        j=s.pieces['hose'][i]
        H,E,K=(s.a.joint(b+side) for b in ('foot','calf','thigh'))
        z=np.linspace(.092,s.hem+.146,108)[:,None]
        bend=ease((z-E[2]/k+.102)/.186)
        o=H+(E-H)*(z*k-H[2])/(E[2]-H[2])
        o=np.where(z*k<E[2],o,E+(K-E)*(z*k-E[2])/(K[2]-E[2]))
        b=s.rig.weight
        calf=b('calf'+side)
        w=calf+(b('thigh'+side)-calf)*bend
        w=b('foot'+side)+(w-b('foot'+side))*ease((z-.049)/.085)
        q=z+.009*np.sin(a+27*z+g)+.004*np.cos(3*a-14*z+g)
        rise=sum(np.exp(-((q-p)/.009)**2)-.55*np.exp(-((q-p-.012)/.006)**2)
                 for p in (.155,.183,.218,.427,.46,.49))
        # The fabric collects to one side of the calf and changes
        # direction between the knee and the mouth of the shoe.
        rise*=.57+.37*np.sin(a*g+z*13.)+.13*np.cos(3*a-11*z+g)
        r=np.interp(z,[.092,.121,.15,.248,.34,.39,.45,.495,.56,.635],
            [.028,.035,.042,.045,.059,.061,.053,.054,.063,.047])+.0058*rise+.0015*np.sin(5*a+21*z+.8*g)
        back=.013*np.exp(-((z-.373)/.081)**2)
        V=o[:,None]+k*np.stack([x*r-.012*g*ease((z-s.hem)/.072),y*(r+.004)-back,z*0+y*0],-1)
        replace_sheet(s,j,V,w[:,None],(.89+.15*rise+.061*x)[...,None]*s.lining,.236)
        s.buffers[j]=('Hose',*s.buffers[j][1:])
    discard(s,['welt'])
