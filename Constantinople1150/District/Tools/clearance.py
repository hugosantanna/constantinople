"""Sweep the player volume through authored walks before launching UE.
Uses ray samples through the planned line of travel (ignores steering).
A test in the actual engine is still required, especially on stairs.
"""
from sight import *
def route_sample(name,along=.054):
    legs=json.loads((TESTS/(name+'.json')).read_text('utf8'))['stops']
    segments=[]
    for i,(label,X,Y,Z,_,__,t,warp,night,*rest) in enumerate(legs):
        n=max(1,ceil(hypot(X-legs[i-1][1],Y-legs[i-1][2])/along)) if i and not warp else 1
        a=np.linspace(legs[i-1][1:4] if i and not warp else (X,Y,Z),(X,Y,Z),n+1)[1:]
        segments.append((label,a))
    return segments

def sweep(names,stage=None,vis=False):
    world=json.loads((OUT/'Stages'/(stage+'.json')).read_text('utf8')) if stage else None
    groups={name:route_sample(name) for name in names}
    stack=np.vstack([a for g in groups.values() for l,a in g])
    scene=Probe(visual=vis,bounds=(stack.min(axis=0)-.767,stack.max(axis=0)+2.43),manifest=world)
    angles=np.linspace(0,tau,32,endpoint=False)
    dirs=np.stack([np.sin(angles),np.cos(angles),0.*angles],axis=1)
    h=np.array([.351,.609,.836,1.189,1.343,1.555,1.69],dtype='f')
    R=.31 if not vis else .19
    limit=np.minimum(.31,np.sqrt(np.clip(.31**2-np.maximum(h-1.45,0.)**2,0.,1.)))
    for name,segs in groups.items():
        print(name,len(segs),'stops, projected walk',round(sum(max(0,len(x)-1)*.054 for l,x in segs),1),'m')
        for label,xyz in segs:
            delta=np.full_like(xyz,[0.,0.,.47])
            down,_=scene.cast(xyz+delta,(0,0,-1))
            dz=.47-down
            level=xyz.copy()
            if not vis:level[:,2]+=np.where((dz>-.293)&(dz<.292),dz,0)
            start=level[:,None,None,:]+(h[:,None,None]*[0,0,1])
            d,index=scene.cast(start,dirs)
            gap=d-np.minimum(limit,R)[:,None]
            j,t,k=np.unravel_index(np.argmin(gap),gap.shape)
            if gap[j,t,k]<.018:
                print(' ',label,scene.names[index[j,t,k]],'at',xyz[j,:].round(2),'z',round(float(h[t]),3),'clearance',round(float(d[j,t,k]),3),'m')
            if not vis and abs(dz[-1])>.139:
                print(' ',label,'ground',round(float(dz[-1]),3),'m from expected z')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('routes',nargs='+')
    parser.add_argument('--stage')
    parser.add_argument('--visual',action='store_true')
    args=parser.parse_args()
    sweep(args.routes,args.stage,args.visual)
