"""Probe the actual apertures in all seven shells and the period grille.
Check the middle of each rectangular light separately. Rays start on the
nave side of the grille. Hitting a colliding member means the new opening
has been stopped up while modelling. This checks the shells and grilles,
not exterior shadows or how luminous glass will appear in the renderer.
"""
from collections import Counter
from math import cos,sin,radians,sqrt
from pathlib import Path
import json,numpy as np
from stonework import DATA,VERTEX,OUT
from vaultlights import FORM
import apse
def read(path):
    m,n,f,g=np.fromfile(path,'<i4',4)
    assert m==115023
    pts=np.fromfile(path,VERTEX,n,offset=16)['pos']
    index=np.fromfile(path,'<i4',f*4,offset=16+44*n).reshape(-1,4)
    return pts[index[:,:3]].astype('f8'),index[:,3]
def points():
    for side in (0,180):
        center=np.array([16.672 if side==0 else -16.672,0.,23.654])
        yield 'Axial'+str(side),'Axial',center,side,15.762,15.762,1.255
        for corner in (-60,60):
            ang=side+corner
            mid=center+np.array([cos(radians(ang)),sin(radians(ang)),0.])*16.905
            rise=sqrt(15.762**2-14.404**2)
            yield 'Axial'+str(side),'Corner',mid,ang,rise+.039,rise-.063,1.121
    yield 'Sanctuary','Apse',np.array([apse.X,0,apse.BASE]),0.,apse.R,apse.H,apse.SKIN
def probe(t,u,z):
    # Intersections of a radial, horizontal segment with a mesh in local
    # X (width), Y (radial distance), Z (height).
    dx=t[:,:,0]-u;dz=t[:,:,2]-z
    q=(dx[:,[1,2,0]]*dz[:,[2,0,1]]-dz[:,[1,2,0]]*dx[:,[2,0,1]])
    use=((q>=-1.e-9).all(1)|(q<=1.e-9).all(1))&(abs(q.sum(1))>1.e-10)
    return (t[use,:,1]*q[use]).sum(1)/q[use].sum(1),use
def run(folder=DATA,ledger='world.json'):
    w=json.loads((folder/ledger).read_text('utf8'))
    glass,labels=read(folder/'ConchLights.regia')
    assert w['meshes']['ConchLights']['cast']==False
    assert len(glass)==35*23
    stats=Counter();faults=[]
    prev=None
    for name,key,mid,yaw,r,h,thick in points():
        if name!=prev:
            tri,slot=read(folder/(name+'.regia'))
            names=w['meshes'][name]['materials']
            prev=name
        sill,high,rad,depth,rows,cols=FORM[key]
        for phi in range(-60,61,30):
            if key=='Apse':phi*=apse.STEP/30.
            angle=radians(yaw-phi)
            rake=apse.GRILLE_RISE if key=='Apse' else 0.
            c,s=cos(angle),sin(angle)
            M=np.array([[s,c,0.],[-c,s,0.],[0.,0.,1.]])
            def subset(T):
                h0=mid[2]+sill
                q=(T[:,:,2].max(1)>=h0)&(T[:,:,2].min(1)<=h0+high+rad+rake)
                u=(T[q]-mid)@M
                a=(u[:,:,0].min(1)<rad)&(u[:,:,0].max(1)>-rad)&(u[:,:,1].min(1)<r+thick+.2)&(u[:,:,1].max(1)>r-1.6-(2.16 if key=='Axial' else 0.))
                return u[a],np.flatnonzero(q)[a]
            stone,indices=subset(tri)
            panes,_=subset(glass)
            stats[key]+=1
            for i in range(cols):
                for j in range(rows):
                    x=(2*(i+.5)/cols-1)*(rad-.071)
                    z=sill+high*(j+.5)/rows
                    if rake:
                        # A rising light path from the mouth to the raised grille.
                        r0=sqrt(max(.001,r*r*(1.-z*z/h**2)-x*x))
                        slope=rake/(6.851-depth*.5-r0)
                        for a in (stone,panes):
                            a[:,:,2]-=slope*np.clip(a[:,:,1]-r0,0.,rake/slope)
                    hits,where=probe(stone,x,z)
                    f=indices[where]
                    lo=sqrt(max(0.,r*r*(1.-z*z/(h*h))-x*x))-.054
                    hi=r+thick+.03
                    inside=(hits>lo)&(hits<hi)
                    g,_=probe(panes,x,z)
                    if inside.any() or not ((g>=lo)&(g<=hi)).any():
                        faults.append((name,key,yaw,phi,i,j,sorted(set(names[k] for k in slot[f[inside]])),hits[inside].round(3).tolist(),g.round(3).tolist()))
                    stats['clear cells']+=1
                    if rake:
                        for a in (stone,panes):
                            a[:,:,2]+=slope*np.clip(a[:,:,1]-r0,0.,rake/slope)
            for u,z in [(0.,sill+high*.343),(.28*rad,sill+.5*high)]:
                if z==sill+.5*high and rows%2:continue
                count,_=probe(stone,u,z+rake)
                assert len(count)>=2,(name,key,yaw,phi,u,z,'missing marble')
                stats['bar tests']+=1
    print(dict(stats),'faults',len(faults))
    if faults:
        print(Counter((k[0],k[1],str(k[6]))for k in faults))
        for k in faults[:5]:print(k)
        raise ValueError('Aperture check failed')
    assert stats['Axial']==10 and stats['Corner']==20 and stats['Apse']==5
if __name__=='__main__':run()
