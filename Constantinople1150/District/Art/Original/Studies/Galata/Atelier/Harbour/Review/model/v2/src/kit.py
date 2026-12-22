"""Mesh, UV and corner colour assembly. Blender metres. X along quay, Y inland, Z above sea."""
import bpy, math, numpy as np, zlib
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
CLEAN={} # mesh name -> faces put right on the way out
MATS={} # name -> metres per UV unit
WOOD={'TimberAged','TimberFresh','TimberWet'}
def seed(*k):return np.random.default_rng(zlib.crc32('|'.join(map(str,k)).encode()))
A=lambda *p:np.array(p,float)
def T(x=0,y=0,z=0,rz=0,rx=0,ry=0,s=1):return Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(s,4)
class MB:
    def __init__(s,tag=''):
        s.V=[];s.n=0;s.P=[];s.mats=[];s.r=seed('mb',tag);s.tag=tag
    def add(s,V,F,mat,uv=None,tint=1.,smooth=False,M=None,flip=False,up=False,off=True):
        V=np.asarray(V,float).reshape(-1,3);F=np.asarray(F,int)
        if F.ndim==1:F=F[None]
        if not len(F):return
        k,m=F.shape
        if mat not in s.mats:s.mats.append(mat)
        P=V[F]
        if uv is None:
            nr=np.zeros((k,3))
            for j in range(m):nr+=np.cross(P[:,j],P[:,(j+1)%m])
            ax=np.abs(nr).argmax(1);sc=MATS[mat]
            if mat in WOOD:
                L=int(np.ptp(V,axis=0).argmax());ot=[i for i in range(3) if i!=L]
                Ua=np.where(ax==L,ot[0],L);Va=np.where(ax==L,ot[1],np.where(ax==ot[0],ot[1],ot[0]))
            else:
                Ua=np.where(ax==0,1,0);Va=np.where(ax==2,1,2)
            idx=np.arange(k)[:,None];jj=np.arange(m)[None]
            uv=np.stack([P[idx,jj,Ua[:,None]],P[idx,jj,Va[:,None]]],2)/sc
            if off:uv=uv+s.r.random(2)
        else:
            uv=np.asarray(uv,float)
            if uv.ndim==2:uv=uv[F]
        t=np.asarray(tint,float)
        if t.ndim==0:t=np.full((k,m,3),float(t))
        elif t.ndim==1 and len(t)==3 and not(len(V)==3 and False):t=np.broadcast_to(t,(k,m,3))
        elif t.ndim==2:t=t[F]
        if M is not None:
            R=np.array(M);V=V@R[:3,:3].T+R[:3,3]
            if np.linalg.det(R[:3,:3])<0:flip=not flip
        if up:
            q=V[F];nz=np.zeros(k)
            for j in range(m):a,b=q[:,j],q[:,(j+1)%m];nz+=a[:,0]*b[:,1]-a[:,1]*b[:,0]
            w=nz<0
            F=F.copy();uv=uv.copy();t=np.array(t);F[w]=F[w][:,::-1];uv[w]=uv[w][:,::-1];t[w]=t[w][:,::-1]
        if flip:F=F[:,::-1];uv=uv[:,::-1];t=t[:,::-1]
        s.V.append(V);s.P.append((F+s.n,s.mats.index(mat),uv,np.array(t),smooth));s.n+=len(V)
    # ---- primitives
    def quad(s,p,mat,n=None,**k):
        p=np.asarray(p,float);nn=np.zeros(3)
        for j in range(len(p)):nn+=np.cross(p[j],p[(j+1)%len(p)])
        fl=n is not None and np.dot(nn,n)<0
        s.add(p,np.arange(len(p)),mat,flip=fl,**k)
    def box(s,lo,hi,mat,tint=1.,M=None,bev=0.,off=True):
        lo=np.minimum(lo,hi)*1.;hi=np.maximum(np.asarray(lo),np.asarray(hi))*1.
        x0,y0,z0=lo;x1,y1,z1=hi
        if bev<=0:
            V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
            s.add(V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat,tint=tint,M=M,off=off);return
        b=min(bev,.45*min(hi-lo));V=[];ix={}
        for i in range(8):
            sg=[(i>>a)&1 for a in range(3)];c=[(lo,hi)[sg[a]][a] for a in range(3)]
            for a in range(3):
                p=[c[q]if q==a else c[q]+(b if sg[q]==0 else -b) for q in range(3)];ix[i,a]=len(V);V.append(p)
        Q=[];TR=[]
        for a in range(3):
            u,v=[(1,2),(2,0),(0,1)][a]
            for sd in(0,1):
                r=[(sd<<a)|(p<<u)|(q<<v) for p,q in((0,0),(1,0),(1,1),(0,1))];q=[ix[c,a]for c in r];Q.append(q if sd else q[::-1])
        cen=(lo+hi)/2;V=np.array(V)
        for a in range(3):
            u,v=[(1,2),(2,0),(0,1)][a]
            for p in(0,1):
                for q in(0,1):
                    c0=(p<<u)|(q<<v);c1=c0|(1<<a);f=[ix[c0,u],ix[c1,u],ix[c1,v],ix[c0,v]]
                    nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]])
                    Q.append(f if np.dot(nn,V[f].mean(0)-cen)>0 else f[::-1])
        for c in range(8):
            f=[ix[c,0],ix[c,1],ix[c,2]];nn=np.cross(V[f[1]]-V[f[0]],V[f[2]]-V[f[0]]);TR.append(f if np.dot(nn,V[f].mean(0)-cen)>0 else f[::-1])
        of=s.r.random(2) if off else 0
        st=s.r.bit_generator.state;s.add(V,Q,mat,tint=tint,M=M);s.r.bit_generator.state=st;s.add(V,TR,mat,tint=tint,M=M)
    def beam(s,a,b,w,h,mat='TimberAged',tint=1.,up=(0,0,1),bev=0.,ext=0.):
        a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);x=d/L
        up=np.asarray(up,float)
        if abs(np.dot(x,up))>.98:up=A(0,1,0) if abs(x[1])<.9 else A(1,0,0)
        y=np.cross(up,x);y/=np.linalg.norm(y);z=np.cross(x,y)
        M=Matrix(((x[0],y[0],z[0],a[0]),(x[1],y[1],z[1],a[1]),(x[2],y[2],z[2],a[2]),(0,0,0,1)))
        s.box((-ext,-w/2,-h/2),(L+ext,w/2,h/2),mat,tint,M,bev)
    def tube(s,path,r,mat,n=6,tint=1.,cap=True,uvr=None,M=None):
        P=np.asarray(path,float);m=len(P);r=np.broadcast_to(np.asarray(r,float),(m,))
        t=np.gradient(P,axis=0);t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]
        u=np.cross(t[0],A(0,0,1));
        if np.linalg.norm(u)<.1:u=np.cross(t[0],A(1,0,0))
        U=[]
        for i in range(m):u=u-np.dot(u,t[i])*t[i];u/=np.linalg.norm(u);U.append(u)
        U=np.array(U);W=np.cross(t,U);a=np.linspace(0,2*np.pi,n+1)
        V=P[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*U[:,None]+np.sin(a)[None,:,None]*W[:,None])
        L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];sc=MATS[mat]
        c=max(1,round(2*np.pi*r.max()/sc*1)) if uvr is None else uvr
        rep=2*np.pi*r.max()/sc if uvr is None else uvr
        uv=np.zeros((m,n+1,2));uv[:,:,0]=L[:,None]/sc;uv[:,:,1]=a[None]/(2*np.pi)*rep
        i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');k=(i*(n+1)+j).ravel()
        s.add(V.reshape(-1,3),np.stack([k,k+1,k+n+2,k+n+1],1)[:,::-1] if False else np.stack([k,k+n+1,k+n+2,k+1],1)[:,::-1],mat,uv.reshape(-1,2),tint if np.ndim(tint)<2 else np.repeat(tint,n+1,0),True,M)
        if cap:
            for q,fl in((0,True),(m-1,False)):s.add(V[q,:n],np.arange(n),mat,tint=np.asarray(tint)*.9 if np.ndim(tint)<2 else 1.,M=M,flip=fl)
    def cyl(s,a,b,r,mat='TimberAged',r2=None,n=10,tint=1.,cap=True):
        s.tube([a,b],[r,r if r2 is None else r2],mat,n,tint,cap)
    def lathe(s,prof,mat,n=14,tint=1.,M=None,vert=False,smooth=True,tints=None):
        p=np.asarray(prof,float);m=len(p);a=np.linspace(0,2*np.pi,n+1);sc=MATS[mat]
        V=np.stack([p[:,0,None]*np.cos(a),p[:,0,None]*np.sin(a),np.repeat(p[:,1,None],n+1,1)],2)
        L=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))];R=max(1,round(2*np.pi*p[:,0].max()/sc)) if mat=='Wicker' else 2*np.pi*p[:,0].max()/sc
        uv=np.stack([np.repeat((a/(2*np.pi)*R)[None],m,0),np.repeat(L[:,None]/sc,n+1,1)],2)
        if vert:uv=uv[:,:,::-1]
        i,j=np.meshgrid(np.arange(m-1),np.arange(n),indexing='ij');k=(i*(n+1)+j).ravel()
        t=tint if tints is None else np.repeat(np.asarray(tints,float).reshape(m,-1)*np.ones((1,3)),n+1,0)
        s.add(V.reshape(-1,3),np.stack([k,k+1,k+n+2,k+n+1],1),mat,uv.reshape(-1,2),t,smooth,M)
    def grid(s,P,mat,uv=None,tint=1.,smooth=True,up=False,flip=False):
        P=np.asarray(P,float);m,n=P.shape[:2];i,j=np.meshgrid(np.arange(m-1),np.arange(n-1),indexing='ij');k=(i*n+j).ravel()
        s.add(P.reshape(-1,3),np.stack([k,k+n,k+n+1,k+1],1),mat,None if uv is None else np.asarray(uv).reshape(-1,2),tint if np.ndim(tint)<2 else np.asarray(tint).reshape(-1,3),smooth,None,flip,up,off=False)
    def poly(s,pts,mat,**k):
        """Triangulated planar cap for concave outlines."""
        P=[Vector(p) for p in pts];tr=tessellate_polygon([P])
        s.add(np.array(pts,float),np.array(tr),mat,**k)
    # ---- clean faces
    def clean(s,eps=1e-5,tiny=2e-8):
        """Faces written to a mesh have distinct corners and no zero-area triangle. Quad strips that close on an axis, a ridge or a
        gable point repeat a corner there: the repeat goes and the face stays as a triangle with its own UV, tint and winding.
        A face that is a line has no surface and goes. Corners in line are taken out of a face, so no opening is left."""
        V=np.concatenate(s.V);out=[];st_=s.cleaned=dict(repeated_corner=0,no_surface=0,resplit=0,lost_area_m2=0.)
        ar=lambda q:.5*float(np.linalg.norm(sum(np.cross(q[a]-q[0],q[a+1]-q[0])for a in range(1,len(q)-1))))if len(q)>2 else 0.
        cr=lambda p,q,r:float(np.linalg.norm(np.cross(q-p,r-p)))
        for F,mi,uv,tn,sm in s.P:
            P=V[F];m=F.shape[1];bad=np.zeros(len(F),bool)
            for j in range(m):bad|=np.linalg.norm(P[:,j]-P[:,(j+1)%m],axis=1)<eps
            for j in range(1,m-1):bad|=np.linalg.norm(np.cross(P[:,j]-P[:,0],P[:,j+1]-P[:,0]),axis=1)<tiny
            if m>3:
                for j in range(m):bad|=np.linalg.norm(np.cross(P[:,j]-P[:,j-1],P[:,(j+1)%m]-P[:,j]),axis=1)<tiny
            if not bad.any():out.append((F,mi,uv,tn,sm));continue
            g=~bad
            if g.any():out.append((F[g],mi,uv[g],tn[g],sm))
            new={}
            for i in np.nonzero(bad)[0]:
                k=[];rep=False
                for j in range(m):
                    if k and np.linalg.norm(P[i,j]-P[i,k[-1]])<eps:rep=True;continue
                    k.append(j)
                if len(k)>1 and np.linalg.norm(P[i,k[0]]-P[i,k[-1]])<eps:k.pop();rep=True
                go=len(k)>3
                while go:                                   # corners in line
                    go=False
                    for q in range(len(k)):
                        if cr(P[i,k[q-1]],P[i,k[q]],P[i,k[(q+1)%len(k)]])<tiny:k.pop(q);go=len(k)>3;break
                if len(k)<3 or len(k)==3 and cr(*P[i,k])<tiny:st_['no_surface']+=1;st_['lost_area_m2']+=ar(P[i]);continue
                st_['lost_area_m2']+=abs(ar(P[i])-ar(P[i,k]));st_['repeated_corner'if rep else'resplit']+=1;new.setdefault(len(k),[]).append((i,k))
            for q,L in new.items():
                I=np.array([l[0]for l in L])[:,None];Kk=np.array([l[1]for l in L]);out.append((F[I,Kk],mi,uv[I,Kk],tn[I,Kk],sm))
        s.P=out;return st_
    # ---- output
    def tris(s):return sum(len(p[0])*(p[0].shape[1]-2) for p in s.P)
    def mesh(s,name,anchor=(0,0,0)):
        CLEAN[name]=s.clean();V=np.concatenate(s.V)-np.asarray(anchor,float);me=bpy.data.meshes.new(name)
        lt=np.concatenate([np.full(len(p[0]),p[0].shape[1]) for p in s.P]);li=np.concatenate([p[0].ravel() for p in s.P]);us,li=np.unique(li,return_inverse=True);V=V[us]
        me.vertices.add(len(V));me.vertices.foreach_set('co',V.astype(np.float32).ravel())
        me.loops.add(len(li));me.loops.foreach_set('vertex_index',li.astype(np.int32))
        me.polygons.add(len(lt));me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype(np.int32));
        me.polygons.foreach_set('material_index',np.concatenate([np.full(len(p[0]),p[1]) for p in s.P]).astype(np.int32))
        me.polygons.foreach_set('use_smooth',np.concatenate([np.full(len(p[0]),p[4]) for p in s.P]))
        for m in s.mats:me.materials.append(bpy.data.materials['HB_'+m])
        uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',np.concatenate([p[2].reshape(-1,2) for p in s.P]).astype(np.float32).ravel())
        c=np.clip(np.concatenate([p[3].reshape(-1,3) for p in s.P]),0,1);c=np.c_[c,np.ones(len(c))]
        at=me.color_attributes.new('Tint','BYTE_COLOR','CORNER');at.data.foreach_set('color',c.astype(np.float32).ravel());me.color_attributes.active_color=at
        me.update(calc_edges=True);return me
def clip(sub,win):
    """Clip any outline (sub) by a convex, counter clockwise window."""
    out=[tuple(p) for p in sub];m=len(win)
    for i in range(m):
        a,b=win[i],win[(i+1)%m];ins=lambda p:(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        inp=out;out=[]
        for j in range(len(inp)):
            p,q=inp[j-1],inp[j];dp,dq=ins(p),ins(q)
            if (dp>=0)!=(dq>=0):t=dp/(dp-dq);out.append((p[0]+t*(q[0]-p[0]),p[1]+t*(q[1]-p[1])))
            if dq>=0:out.append(q)
        if not out:return []
    o=[]
    for p in out:
        if not o or math.hypot(p[0]-o[-1][0],p[1]-o[-1][1])>.004:o.append(p)
    if len(o)>1 and math.hypot(o[0][0]-o[-1][0],o[0][1]-o[-1][1])<.004:o.pop()
    return o
def area(p):return .5*sum(p[i-1][0]*p[i][1]-p[i][0]*p[i-1][1] for i in range(len(p)))
def inside(poly,x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);r=np.zeros(x.shape,bool)
    for i in range(len(poly)):
        (x0,y0),(x1,y1)=poly[i-1],poly[i]
        if y0==y1:continue
        r^=((y0>y)!=(y1>y))&(x<(x1-x0)*(y-y0)/(y1-y0)+x0)
    return r
def rect(x0,y0,x1,y1):return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
