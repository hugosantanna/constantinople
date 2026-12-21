"""Seeded guide and strand grooms rooted on the evaluated limit surface.

All dimensions are millimetres. Curves are ordered root to tip. A smaller
set of the same paths can be sampled to make strips for a real-time mesh.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from form import STUDY, UPPER, LOWER, unitrow, ease

UP=np.array([0.,0.,1.])


def field(x,points):
    return np.interp(x,*np.array(points).T)


def hairline(p):
    x,y,z=p.T
    az=np.degrees(np.arctan2(abs(x),y+75.))
    h=field(az,[(0,79),(13,82),(28,79),(40,69),(51,58),(58,45),(64,17),
                (68,-16),(74,-23),(80,-4),(88,9),(103,9),(112,5),
                (118,-16),(126,-59),(138,-72),(180,-76)])
    h+=3.1*np.sin(.23*x)+1.6*np.sin(.44*x+.13*y)+1.8*np.sign(x)
    h+=8.*ease((abs(x)-77.)/6.)
    return z-h


class Groom:
    def __init__(self):
        self.rng=np.random.default_rng(28931)
        with np.load(STUDY/'surface.npz') as a:
            self.v,self.n,self.tri=a['p'],a['n'],a['tri']
        self.tree=cKDTree(self.v)
        A,B,C=self.v[self.tri].transpose(1,0,2)
        self.area=np.linalg.norm(np.cross(B-A,C-A),axis=1)*.5
        self.output={}

    def roots(self,count):
        ids=self.rng.choice(len(self.tri),size=count,p=self.area/self.area.sum())
        tri=self.tri[ids]
        w=self.rng.dirichlet(np.ones(3),count)
        p,n=[np.einsum('ij,ijk->ik',w,X[tri]) for X in (self.v,self.n)]
        return p,unitrow(n)

    def save(self,key,curves,radius):
        rng=self.rng
        count,steps,_=curves.shape
        width=np.linspace(0.,1.,steps)[None,:]
        radius=radius*rng.uniform(.69,1.19,(count,1))*(1.-.91*width**3)
        assert np.isfinite(curves).all() and np.isfinite(radius).all()
        self.output[key]=curves.astype('f')
        self.output[key+'_width']=radius.astype('f')
        print(key,count,'strands of',steps,'points')

    def scalp(self,p,n):
        rng=self.rng
        line=hairline(p)
        x,y,z=p.T
        keep=(abs(x)<85.)&(z>-105.)&(line>-5.)&(rng.random(len(x))<ease((line+5.)/14.))
        keep&=~((abs(x)>68.)&(y< -65.)&(y> -106.)&(z<10.))
        p,n=p[keep],n[keep]
        # Near neighbours share a curl, with continuous changes in phase
        # and clump size. Turn the temple curls over the ear, toward the nape.
        size=min(len(p),69800)
        p,n=p[:size],n[:size]
        groups=size//118
        _,idx=cKDTree(p[:groups]).query(p)
        origin,N=p[idx],n[idx]
        x,y,z=origin.T
        def variate():
            return rng.normal(size=groups)[idx]
        top=ease((z-32.)/63.)
        back=ease((-y-91.)/48.)
        sides=np.sign(x)
        right=np.tanh(x/24.)
        wide=(.72*top-.31)*np.cos(z*.042)+.25*right+.4*variate()
        flow=np.stack((wide,-.85+.26*variate()+1.13*back,
                       -.64+.57*top+.42*variate()),axis=1)
        B=unitrow(np.cross(N,flow))
        A=unitrow(np.cross(B,N))
        t=np.linspace(0.,1.,26)[None,:]
        loose=rng.random(size)<.014
        U=t*(1.+.084*rng.normal(size=size)+.14*loose)[:,None]
        phase=variate()*3.1
        phase+=.16*rng.normal(size=size)
        wave=np.clip(variate()*.29+1.61,1.08,2.34)
        angle=phase[:,None]+2.*np.pi*(wave+.044*rng.normal(size=size))[:,None]*U
        length=np.clip(28.+9.*variate()+5.*top,12.,51.)
        length*=.69+.31*ease((z+18.)/52.)
        curl=np.clip(6.9+variate()*2.3,3.,12.)*(1.+rng.normal(size=size)*.083)
        lift=np.clip(11.7+variate()*3.4,5.,20.)+2.2*top+3.1*back
        lift+=1.3*ease((abs(x)-51.)/18.)
        lift-=2.58*top
        lift+=1.46*rng.normal(size=size)+loose*6.
        # Curl in an oblique plane, dip back into the supporting hair.
        D=length[:,None]*U+(.83*curl)[:,None]*(np.sin(angle)-np.sin(phase[:,None]))
        E=curl[:,None]*(np.cos(angle)-np.cos(phase[:,None]))*np.sign(variate())[:,None]
        H=lift[:,None]*ease(U/.45)*(1.-.67*ease((U-.62)/.56))
        H+=.51*curl[:,None]*(np.sin(angle+.41)-np.sin(phase[:,None]+.41))
        H=np.maximum(H,1.7*ease(U/.18))-.48-(D**2+E**2)/187.
        smooth=p[:,None,:]+A[:,None,:]*D[:,:,None]+B[:,None,:]*E[:,:,None]+N[:,None,:]*H[:,:,None]
        smooth+=(origin-p)[:,None,:]*.839*ease(U/.48)[:,:,None]
        smooth+=rng.normal(size=smooth.shape)*(.05+.071*U[:,:,None])
        smooth[:,:,2]-=2.8*U**2
        # An exclusion volume follows the sloping auricle on both sides.
        sx,sy,sz=smooth.transpose(2,0,1)
        through=(abs(sx)>63.)&(((sy+79.-.18*sz)/29.)**2+((sz+28.)/36.)**2<1.14)
        self.save('Curls',smooth[~through.any(axis=1)],.042)
        # Wispy, low centre forelock. Curve ends follow the forehead so
        # the silhouette works when viewed from the side as well.
        front=(abs(p[:,0])<14.)&(p[:,1]>-19.)&(p[:,2]>77.)&(p[:,2]<88.)
        roots=p[front][:185]
        if len(roots):
            q=roots[:,None,:].repeat(23,axis=1)
            u=np.linspace(0.,1.,23)[None,:]*rng.uniform(.66,1.12,(len(q),1))
            a=6.2*u+rng.normal(0.,.43,(len(q),1))
            q[:,:,0]+=-12.*np.sin(a)*u+u*rng.normal(6.,2.,(len(q),1))
            q[:,:,2]-=u*(24.8+9.2*np.sin(a+2.6))
            q[:,:,1]+=ease(u/.49)*(16.1+3.5*np.cos(a+1.4))
            q[:,:,1]+=np.sin(u*2.82)*rng.uniform(3.,8.,(len(q),1))
            self.save('Forelock',q,.037)

    def beard(self,p,n):
        rng=self.rng
        x,y,z=p.T
        u=x+3.
        ax=abs(u)
        # Cheek line fades to individual filaments. Leave real gaps either
        # side of the soul patch and under the corners of the lower lip.
        top=field(ax,[(0,-84),(6,-85),(12,-94),(18,-96),(23,-86),(27,-69),
                      (33,-57),(45,-48),(53,-42),(65,-27),(73,-14)])
        top+=11.*ease((-y-25.)/31.)+.94*np.sin(.66*x)
        top-=9.*ease((ax-27.)/14.)*ease((y+37.)/24.)
        keep=(z<top+8.)&(z>-126.)&(y> -64.)&(p[:,1]>-(abs(x)*.88)-11.)
        keep&=(n[:,1]>-.29)&(abs(x)<75.)&(z<-9.)
        keep&=~((abs(x)>65.)&(y< -48.)&(z>-42.))
        coverage=ease((top+10.-z)/24.)*(.147+.85*ease((top+2.-z)/28.))
        coverage*=.26+.74*ease((-z-42.)/53.)
        keep&=rng.random(len(x))<coverage
        self.whiskers('Beard',p[keep][:12300],n[keep][:12300])
        # Moustache grows laterally out of the upper lip, turns downward
        # around the mouth, and overlaps the beard only near the corners.
        top=-53.-.36*ax-2.15*np.exp(-.5*(u/2.4)**2)
        bottom=-66.-.085*ax-9.8*ease((ax-14.)/12.)
        keep=(ax<26.8)&(z<top)&(z>bottom)&(y>16.)&(n[:,1]>.35)
        self.whiskers('Moustache',p[keep][:2840],n[keep][:2840])

    def whiskers(self,key,p,n):
        rng=self.rng
        moustache=key=='Moustache'
        count=len(p)
        guides=p[:max(2,count//24)]
        j=cKDTree(guides).query(p)[1]
        def common():
            return rng.normal(size=count)[j]
        side=np.tanh((p[:,0]+2.7)/4.7)
        x,y,z=p.T
        jaw=ease((-z-44.)/57.)
        sideburn=ease((-y-20.)/33.)
        if moustache:
            flow=np.stack((side*.67,.01+.05*common(),-.79-.31*abs(side)),axis=1)
            length=(9.74+2.65*ease((abs(x)-12.)/9.))*(.58+.45*ease((abs(x)-1.5)/9.))
            curl=.59
        else:
            flow=np.stack((-.29*side+.14*common(),.32+.25*sideburn+.06*common(),-.93+0.*side),axis=1)
            length=5.+22.5*jaw+2.*sideburn
            curl=2.39
        tangent=unitrow(flow+n*((.15 if moustache else .21)+.06*common())[:,None]+.092*rng.normal(size=p.shape))
        A=unitrow(np.cross(n,tangent))
        B=unitrow(np.cross(tangent,A))
        t=np.linspace(0.,1.,21)[None,:]
        u=t*np.clip(1.+.16*rng.normal(size=count)+.089*common(),.54,1.49)[:,None]
        phase=(common()+.23*rng.normal(size=count))[:,None]*2.3
        scale=curl*np.clip(.8+.36*common(),.28,1.7)[:,None]
        theta=((4.8 if moustache else 12.5)+common()[:,None]*2.38)*u+phase
        radial=scale*(np.sin(theta)-np.sin(phase))
        depth=scale*(np.cos(theta)-np.cos(phase))
        lift=ease(u/.32)*(1.43 if moustache else 1.9)*(1.-.61*u)
        strands=p[:,None,:]+tangent[:,None,:]*(u*length[:,None])[:,:,None]
        strands+=n[:,None,:]*(lift-.32)[:,:,None]
        strands+=A[:,None,:]*radial[:,:,None]+B[:,None,:]*depth[:,:,None]
        strands+=.49*(guides[j]-p)[:,None,:]*ease(u/.44)[:,:,None]
        strands+=.078*rng.normal(size=strands.shape)*t[:,:,None]
        self.save(key,strands,.053 if moustache else .063)

    def brows(self,p,n):
        rng=self.rng
        x,y,z=p.T
        ax=abs(x)
        level=field(ax,[(3.,11.),(11.,14.3),(22.,16.7),(32.,17.3),(43.,14.8),(57.,6.4),(63.,3.)])
        level+=1.46+np.sign(x)*.82
        thick=2.1+2.43*ease((53.-ax)/32.)
        keep=(ax>4.)&(ax<57.)&(y>-4.)&(n[:,1]>.25)
        keep&=rng.random(len(x))<np.exp(-((z-level)/thick)**2)*ease((ax-3.)/11.)
        p,n=p[keep][:1090],n[keep][:1090]
        side=np.sign(p[:,0])
        v=ease((abs(p[:,0])-5.)/47.)
        across=np.stack((side,0.*v,1.31-2.1*v),axis=1)+.27*rng.normal(size=p.shape)
        d=unitrow(across-n*np.sum(n*across,axis=1)[:,None])
        t=np.linspace(0.,1.,9)[None,:,None]
        q=p[:,None,:]+d[:,None,:]*rng.uniform(5.1,10.8,(len(p),1,1))*t
        q+=n[:,None,:]*(-.19+1.57*np.sin(t*2.59))
        q[:,:,2]-=1.7*t[:,:,0]**2
        self.save('Brows',q,.039)

    def lashes(self):
        with np.load(STUDY/'form.npz') as obj:
            V=np.zeros((14000,3))
            V[obj['ids']]=(obj['skin']-obj['origin'])*1e3
        rng=self.rng
        strands=[]
        for j,g in enumerate((1,-1)):
            for upper,ids in enumerate((LOWER,UPPER)):
                contour=V[ids-6596*j]
                f=CubicSpline(contour[:,0]*g,contour)
                x=np.linspace(19.,46.4,174 if upper else 63)
                roots=f(x)
                t=np.linspace(0.,1.,8)[None,:]
                u=t*rng.uniform(.62,1.14,(len(x),1))*ease((x-18.)/8.)[:,None]
                u*=.65+.35*ease((46.8-x)/4.)[:,None]
                q=np.repeat(roots[:,None,:],8,axis=1)
                q[:,:,0]+=u*g*((x-30.)/5.8+rng.normal(size=len(x))*.63)[:,None]
                q[:,:,1]+=.29+(6.44 if upper else 3.8)*u-1.4*u*u
                q[:,:,2]+=(.26-2.65*u+5.9*u**2 if upper else -.21-2.13*u-.71*u**2)
                strands.append(q)
        self.save('Lashes',np.concatenate(strands),.053)

    def generate(self):
        p,n=self.roots(498000)
        self.scalp(p,n)
        self.beard(p,n)
        self.brows(p,n)
        self.lashes()
        np.savez(STUDY/'groom.npz',**self.output)


if __name__=='__main__':
    Groom().generate()
