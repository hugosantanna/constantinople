"""Route preflight on the collision geometry in metres.

Measure the ribbon swept along ordinary walk segments including the door
reveals. Check the floor steps, head space and horizontal clearance with
Embree before importing. This is complementary to the character controller
tests in the package. Flight and disconnected jumps are excluded.
"""
from sight import Probe,DATA,TESTS,np,json,sys
from math import hypot,ceil

RADIUS=.303
RISER=.257
HEIGHT=1.83

def path(name):
    return json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']

def examine(probe,name):
    points=path(name)
    length=0.
    warnings=[]
    tripped=0
    tested=0
    worst=.0
    for a,b in zip(points,points[1:]):
        if b[7]:
            tripped+=1
            continue
        dx=b[1]-a[1]
        dy=b[2]-a[2]
        d=hypot(dx,dy)
        if d<.01:continue
        length+=d
        t=np.linspace(0.,1.,ceil(d/.048)+1)
        origin=(np.array(a[1:4])[None,:]*(1.-t[:,None])+np.array(b[1:4])[None,:]*t[:,None])
        eyes=origin[:,None,:]+np.linspace(-RADIUS,RADIUS,7)[None,:,None]*np.array([-dy/d,dx/d,0.])
        eyes[:,:,2]+=1.183
        down,ids,normal=probe.cast(eyes,[0.,0.,-1.],True)
        z=eyes[:,:,2]-down
        eyes[:,:,2]=np.maximum(eyes[:,:,2]-2.51,z)+.053
        up,index,reverse=probe.cast(eyes,[0.,0.,1.],True)
        valid=(down<2.51)&(normal[:,:,2]<=0.)&(reverse[:,:,2]>=0.)&(up>HEIGHT-.053)
        dd=np.abs(z[1:]-z[:-1])
        good=valid[1:]&valid[:-1]
        ok=valid.all(1)
        ok[1:]&=np.max(dd,1)<RISER
        tested+=len(ok)
        if good.any():worst=max(worst,dd[good].max())
        for j in (0,len(ok)-1):
            if abs(z[j,3]-origin[j,2])>.146:ok[j]=False
        if not ok.all():
            j=int(np.nonzero(~ok)[0][0])
            k=3 if valid[j].all() else np.nonzero(~valid[j])[0][0]
            fmt=lambda val:('%.3f'%val) if abs(val)<999 else 'void'
            warnings.append(f"{a[0]} to {b[0]} near {eyes[j,k,0]:.3f} {eyes[j,k,1]:.3f}  ground {fmt(z[j,k])} {probe.names[ids[j,k]]}  above {fmt(up[j,k])} {probe.names[index[j,k]]}  {sum(~ok)} samples")
    print(f"{name}  {length:.2f} m  {tested} stations  max rise or fall {worst:.3f} m  resets after start {tripped}")
    for text in warnings:print('  '+text)
    return not warnings and not tripped and tested>0

def main(routes):
    probe=Probe(visual=False)
    results=[examine(probe,name) for name in routes]
    if not all(results):raise SystemExit('Review the listed spans in the walk.')

if __name__=='__main__':
    main(sys.argv[1:] or ['Senate','Council','Chalke','GateCrossing','GateLamps'])
