"""Small cast and carved waterworks shared by two different courts.

Coordinates are metres. The local +X axis is the flow direction on a face.
These are original solids. See Docs/EastSpouts.md for the textual evidence.
"""
from math import sin,cos,pi,tau,sqrt,hypot
from mason import unit,plus,minus,cross,times,dot


def ovoid(p,m,x,y,z,a,b,c,tone=.91,n=14):
    # A continuous casting. Use the ellipsoid gradient at the seams.
    def vertex(h,t):
        u,v,w=cos(h)*cos(t),sin(h)*cos(t),sin(t)
        mag=sqrt((u/a)**2+(v/b)**2+(w/c)**2)
        return (x+a*u,y+b*v,z+c*w),(u/(a*mag),v/(b*mag),w/(c*mag))
    band=8 if n>=12 else 6
    for i in range(n):
        u,v=tau*i/n,tau*(i+1)/n
        for j in range(band):
            s,t=pi*(j/band-.5),pi*((j+1)/band-.5)
            ring=[vertex(u,s),vertex(v,s),vertex(v,t),vertex(u,t)]
            if j==0:ring.pop(0)
            if j==band-1:ring.pop()
            xyz,ns=zip(*ring)
            p.face(m,xyz,tone,normal=ns)


def sweep(p,m,nodes,tone=.897,n=7,ref=(0.,1.,0.),aspect=1.):
    """A curved, tapering casting. Share the ring between successive spans."""
    previous=None
    for j,(*v,r) in enumerate(nodes):
        lo=nodes[max(0,j-1)]
        hi=nodes[min(len(nodes)-1,j+1)]
        d=minus(hi[:3],lo[:3])
        axis=unit(d)
        side=unit(minus(ref,times(axis,dot(axis,ref))))
        up=cross(axis,side)
        pitch=(lo[3]-hi[3])/hypot(*d)
        ring=[]
        for k in range(n):
            a=tau*k/n
            point=plus(v,plus(times(side,r*cos(a)),times(up,r*aspect*sin(a))))
            normal=unit(plus(times(axis,pitch),plus(times(side,cos(a)),times(up,sin(a)/aspect))))
            ring.append((point,normal))
        if previous is None:
            p.face(m,[w[0] for w in ring[::-1]],tone)
        else:
            for k in range(n):
                points,normals=zip(previous[k-1],previous[k],ring[k],ring[k-1])
                p.face(m,points,tone,normal=normals)
        previous=ring
    p.face(m,[w[0] for w in previous],tone)


def axial(p,material,profile,tone=.873,n=14):
    """A return for the lip of a nozzle, cast around its horizontal pipe."""
    last=None
    for x,r in profile:
        ring=[(x,r*cos(tau*j/n),r*sin(tau*j/n)) for j in range(n)]
        if last is not None:
            for i in range(n):
                p.face(material,[last[i-1],last[i],ring[i],ring[i-1]],tone)
        last=ring


def socket(p,r,m='Bronze'):
    """The mouth plane is X=0. A cored hole sits behind its moulding."""
    f=p.sub(k=r)
    axial(f,m,[(-5.28,1.672),(-.62,1.656),(-.465,1.894),
               (0.,1.763),(.027,1.169),(-.723,1.148)],.883,10)
    f.rod('Niello',(-.798,0,0),(-.676,0,0),1.198,n=10,c=.705)


def stream(f,x,z,target,water,arch,width=.021):
    """Sample a falling jet from the actual outlet to the surface below."""
    dx=target-x
    def ring(t):
        z0=z+(water-z)*t*t+arch*t*(1.-t)
        dz=2.*(water-z)*t+arch*(1.-2.*t)
        speed=sqrt(dx*dx+dz*dz)
        r=width*sqrt(sqrt(dx*dx+arch*arch)/speed)
        for i in range(7):
            a=tau*i/7.
            nx,ny,nz=dz*sin(a)/speed,cos(a),-dx*sin(a)/speed
            yield (x+dx*t+nx*r,ny*r,z0+nz*r),(nx,ny,nz)
    prev=list(ring(0.))
    for j in range(10):
        curr=list(ring((j+1)/10.))
        for i in range(7):
            xyz,ns=zip(prev[i-1],curr[i-1],curr[i],prev[i])
            f.face('Water',xyz,.963,normal=ns)
        prev=curr
    # Keep splashes deterministic and local to the jet. Varying the number
    # of outlets cannot advance the parent room's decoration generator.
    spread=.101+width*1.74
    if abs(dx)>1.4:
        # A few separated droplets follow the sides of the longest sheets.
        for i in range(3):
            t=.688+.096*i
            h=z+(water-z)*t*t+arch*t*(1.-t)
            side=width*(1.423+.538*i)*(-1 if i%2 else 1)
            f.round('Water',x+dx*t,side,h,width*.29,width*.932,n=5,c=.976)
    for d,k in ((spread*.426,.45),(spread,.314)):
        f.ring('Water',target,0,water+.003,d,min(.016,width*k),12,4,c=1.)
    for j in range(3):
        a=2.39996*j+target
        r=spread*(.34+.11*j)
        f.round('Water',target+r*cos(a),r*sin(a),water+.018+.057*(1.+cos(a)),
                width*.538,width*1.712,n=5,c=.966)


def pinecone(p,z,m,scale,water,landing,arch,width,holes=4,phase=22.,alternate=None):
    """The pierced cone is part of the plumbing. Its outlets feed real arcs."""
    f=p.sub(z=z,k=scale)
    core=[(0,.139),(.134,.211),(.347,.273),(.547,.279),
          (.766,.212),(.997,.061),(1.043,.01)]
    f.lathe(m,0,0,0,core,28,c=.667)
    def radius(h):
        for (a,x),(b,y) in zip(core,core[1:]):
            if h<=b:return x+(y-x)*(h-a)/(b-a)
        return .012
    # Each raised scale breaks out of the rounded core, widens to either
    # side of the central rib and returns into the stone at its tip.
    for j,n in enumerate((10,11,12,12,12,11,10,8)):
        h=.041+j*.108
        for i in range(n):
            t=f.sub(a=360*(i+.5*(j%2))/n)
            def row(d,reach,relief):
                r=radius(h+d)
                u=reach*tau/n
                return [((r+k)*cos(a),(r+k)*sin(a),h+d)
                        for a,k in ((-u,-.013),(0.,relief),(u,-.013))]
            prev=row(0.,.062,-.007)
            for d,reach,relief,tone in ((.057,.409,.027,.78),(.106,.521,.041,.897),
                                        (.143,.364,.032,.953),(.196,.037,-.006,.89)):
                curr=row(d,reach,relief)
                for k in range(2):
                    t.face(m,[prev[k],prev[k+1],curr[k+1],curr[k]],tone-.036*k)
                prev=curr
    for i in range(holes):
        pipe=p.sub(a=phase+360.*i/holes)
        x,h=.187*scale,z+.896*scale
        socket(pipe.sub(x,0,h),width,m)
        reach,lift=alternate if alternate is not None and i%2 else (landing,arch)
        stream(pipe,x-.004,h,reach,water,lift,width)
