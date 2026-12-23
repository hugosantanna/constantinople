"""Mesh kit for Spring Lane. Metres, Z up. Colours are linear multipliers stored in point attribute 'Col'."""
import bpy, math, os, random
import numpy as np
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
V=lambda *a: np.array(a,float)
def nrm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)

# name: (texture, tile metres, tint, normal strength, metallic, kind)
MATS={
 'M_Limestone_Rubble':('Limestone',1.5,(1,1,1),1.,0,''),
 'M_Limestone_Dressed':('Limestone',1.5,(1,.98,.95),.45,0,''),
 'M_Lime_Mortar':('Limewash',2.,(.80,.75,.68),1.,0,''),
 'M_Limewash_Patched':('Limewash',2.,(1,1,1),1.,0,''),
 'M_Brick_Rose':('Clay',1.,(1,.98,.98),1.,0,''),
 'M_Clay_RoofTile':('Clay',1.,(1,1,1),1.,0,''),
 'M_Clay_Pottery':('Clay',1.,(1,1,1),.5,0,''),
 'M_Chestnut_Sawn':('Timber',1.,(1,1,1),1.,0,''),
 'M_Plank_Weathered':('Timber',1.,(.92,.92,.92),1.,0,''),
 'M_Wicker_Hazel':('Timber',1.,(1,.93,.80),1.,0,''),
 'M_Iron_Forged':('Iron',.5,(1,1,1),1.,.85,''),
 'M_Straw_Dry':('Straw',1.,(1,1,1),1.,0,''),
 'M_Linen_Wool':('Cloth',.5,(1,1,1),1.,0,''),
 'M_Flagstone_Worn':('Flagstone',1.5,(1,1,1),1.,0,''),
 'M_Soil_Tilled':('Earth',2.,(.50,.44,.40),1.,0,''),
 'M_Bark_Plane':('PlaneBark',1.6,(1,1,1),1.,0,''),
 'M_Bark_Grey':('GreyBark',1.,(1,1,1),1.,0,''),
 'M_Leaf_Atlas':('Leaves',1.,(1,1,1),.6,0,'leaf'),
 'M_Water_Spring':(None,1.,(.055,.10,.095),0,0,'water'),
 'M_Water_Falling':(None,1.,(.70,.78,.80),0,0,'falling'),
 'M_Charcoal_Soot':('Earth',2.,(.10,.095,.09),1.,0,''),
 'M_Ground_Composite':('Ground',32.,(1,1,1),1.,0,''),
 'M_Preview_South':('PreviewSouth',32.,(1,1,1),1.,0,''),
 'M_Preview_North':('PreviewNorth',32.,(1,1,1),1.,0,''),
 'M_Preview_Turf':('Turf',2.,(1,1,1),1.,0,''),
 'M_Preview_Earth':('Earth',2.,(1,1,1),1.,0,''),
}
TILE={k:v[1] for k,v in MATS.items()}
def srgb2lin(c): c=np.asarray(c,float); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def material(name):
    m=bpy.data.materials.get(name)
    if m: return m
    tex,tile,tint,ns,metal,kind=MATS[name]; m=bpy.data.materials.new(name)
    try: m.use_nodes=True
    except Exception: pass
    nt=m.node_tree; N=nt.nodes; L=nt.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); out=next(n for n in N if n.type=='OUTPUT_MATERIAL')
    m['uv_tile_metres']=tile; m['tint_linear']=tint; m['vertex_colour']="attribute 'Col' multiplies base colour (linear)"
    b.inputs['Metallic'].default_value=metal; mean=np.array(tint,float); rough=.85
    if tex:
        def img(sfx,cs):
            p=os.path.join(ROOT,'Textures',f'T_{tex}_{sfx}.png'); im=bpy.data.images.get(os.path.basename(p)) or bpy.data.images.load(p); im.colorspace_settings.name=cs
            n=N.new('ShaderNodeTexImage'); n.image=im; return n
        bc=img('BC','sRGB'); va=N.new('ShaderNodeVertexColor'); va.layer_name='Col'
        def mul(a,bv):
            x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1
            cs=[s for s in x.inputs if s.type=='RGBA']; L.new(a,cs[0])
            if hasattr(bv,'links'): L.new(bv,cs[1])
            else: cs[1].default_value=(*bv,1)
            return next(s for s in x.outputs if s.type=='RGBA')
        base=bc.outputs[0]
        if name in('M_Ground_Composite','M_Preview_South','M_Preview_North'):   # near detail: tiled earth / turf, mixed by the painted mask, 2 m repeat
            mk=img('Mask','Non-Color'); se=N.new('ShaderNodeSeparateColor'); L.new(mk.outputs[0],se.inputs[0]); uvn=N.new('ShaderNodeUVMap'); uvn.uv_map='UVMap'; mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(16,16,16); L.new(uvn.outputs[0],mp.inputs[0])
            def det(t,s,cs):
                q=os.path.join(ROOT,'Textures',f'T_{t}_{s}.png'); im=bpy.data.images.get(os.path.basename(q)) or bpy.data.images.load(q); im.colorspace_settings.name=cs; n=N.new('ShaderNodeTexImage'); n.image=im; L.new(mp.outputs[0],n.inputs[0]); return n.outputs[0]
            def mix(a,b_,f,mode='MIX'):
                x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; cs=[s for s in x.inputs if s.type=='RGBA']; L.new(a,cs[0]); L.new(b_,cs[1])
                if hasattr(f,'links'): L.new(f,x.inputs[0])
                else: x.inputs[0].default_value=f
                return next(s for s in x.outputs if s.type=='RGBA')
            def scl(f):
                q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; L.new(se.outputs[1],q.inputs[0]); q.inputs[1].default_value=f; return q.outputs[0]
            base=mix(base,mix(det('Turf','BC','sRGB'),det('Earth','BC','sRGB'),se.outputs[0]),scl(.42),'SOFT_LIGHT'); detn=mix(det('Turf','N','Non-Color'),det('Earth','N','Non-Color'),se.outputs[0]); m['detail']='soft light 0.42 of T_Turf/T_Earth by mask R, UV x16; normals mixed 0.55; both scaled by mask G, which falls to 0 at the plot edge'
        c=mul(base,va.outputs[0]); c=mul(c,tint) if tuple(tint)!=(1,1,1) else c
        L.new(c,b.inputs['Base Color'])
        nn=img('N','Non-Color'); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=ns; L.new(mix(nn.outputs[0],detn,scl(.55)) if name in('M_Ground_Composite','M_Preview_South','M_Preview_North') else nn.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
        r=img('R','Non-Color'); L.new(r.outputs[0],b.inputs['Roughness'])
        px=np.empty(len(bc.image.pixels),np.float32); bc.image.pixels.foreach_get(px); px=px.reshape(-1,4)[::97,:3]; mean=srgb2lin(px).mean(0)*tint
        pr=np.empty(len(r.image.pixels),np.float32); r.image.pixels.foreach_get(pr); rough=float(pr.reshape(-1,4)[::97,0].mean())
        if kind=='leaf':
            t=N.new('ShaderNodeBsdfTranslucent'); L.new(c,t.inputs['Color']); mx=N.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.38
            L.new(b.outputs[0],mx.inputs[1]); L.new(t.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],out.inputs['Surface'])
            m['two_sided']=True; m['translucency']=.38
    if kind=='water':
        b.inputs['Base Color'].default_value=(*tint,1); b.inputs['Roughness'].default_value=.06; rough=.06; b.inputs['IOR'].default_value=1.33; b.inputs['Alpha'].default_value=.82
    if kind=='falling': b.inputs['Base Color'].default_value=(*tint,1); b.inputs['Roughness'].default_value=.12; rough=.12; b.inputs['Alpha'].default_value=.6
    m.diffuse_color=(*[float(x) for x in np.clip(mean,0,1)],1); m.roughness=rough; m.metallic=metal; return m

class Fr:
    """Planar frame: u x v = n (outward)."""
    def __init__(s,o,u,v): s.o=V(*o); s.u=nrm(u); s.v=nrm(v); s.n=np.cross(s.u,s.v)
    def __call__(s,a,b,c=0.):
        a,b,c=np.broadcast_arrays(np.asarray(a,float),np.asarray(b,float),np.asarray(c,float))
        return s.o+a[...,None]*s.u+b[...,None]*s.v+c[...,None]*s.n

class MB:
    def __init__(s,seed=0): s.v=[];s.c=[];s.f=[];s.uv=[];s.m=[];s.sm=[];s.n=0; s.r=random.Random(seed); s.mats=[]
    def add(s,v,faces,uv,mat,col=(.92,.92,.92),smooth=False):
        """uv: (N,2) per vertex in metres, or list of per-face arrays."""
        v=np.asarray(v,float).reshape(-1,3); c=np.clip(np.broadcast_to(np.asarray(col,float),(len(v),3)),0,1)
        if mat not in s.mats: s.mats.append(mat)
        mi=s.mats.index(mat); t=TILE[mat]; per=isinstance(uv,list) and isinstance(uv[0],np.ndarray)
        if not per: uv=np.asarray(uv,float)
        s.v.append(v); s.c.append(c)
        for i,f in enumerate(faces):
            s.f.append([x+s.n for x in f]); s.uv.append((np.asarray(uv[i],float) if per else uv[list(f)])/t); s.m.append(mi); s.sm.append(smooth)
        s.n+=len(v)
    def merge(s,o):
        for a,c in zip(o.v,o.c): s.v.append(a); s.c.append(c)
        mp=[]
        for m in o.mats:
            if m not in s.mats: s.mats.append(m)
            mp.append(s.mats.index(m))
        s.f+=[[x+s.n for x in f] for f in o.f]; s.uv+=o.uv; s.m+=[mp[i] for i in o.m]; s.sm+=o.sm; s.n+=o.n
    def shade(s,k=.12,warm=.04,base=.9):
        g=base+s.r.uniform(-k,k*.7); w=s.r.uniform(-warm,warm); return (g*(1+w),g,g*(1-w*1.3))
    # --- primitives
    def box(s,lo,hi,mat,col=None,grain=None,inset=0):
        lo=V(*lo);hi=V(*hi); s.obox((lo+hi)/2,np.eye(3),(hi-lo)/2,mat,col,grain)
    def obox(s,c,R,h,mat,col=None,grain=None):
        """Oriented box; R rows are axes, h half sizes. 24 verts, metric uv, u along the longest side."""
        col=col or s.shade(); c=np.asarray(c,float);h=np.asarray(h,float); g=int(np.argmax(h)) if grain is None else grain; off=V(s.r.random(),s.r.random())*3
        v=[];f=[];uv=[]
        for ax in range(3):
            a,b=(ax+1)%3,(ax+2)%3
            for sg in (1,-1):
                q=[(-1,-1),(1,-1),(1,1),(-1,1)]; q=q if sg>0 else q[::-1]; k=len(v)
                for (p,r) in q:
                    d=np.zeros(3); d[ax]=sg*h[ax]; d[a]=p*h[a]; d[b]=r*h[b]; v.append(c+d@R)
                    uv.append(off+(V(p*h[a],r*h[b]) if (a==g or b!=g) else V(r*h[b],p*h[a])))
                f.append([k,k+1,k+2,k+3])
        s.add(v,f,np.array(uv),mat,col)
    def beam(s,p0,p1,w,h,mat='M_Chestnut_Sawn',col=None,up=(0,0,1),cham=.012,seg=1,wob=.0,smooth=False):
        """Chamfered sawn timber, w across, h along 'up'. Centreline p0-p1."""
        p0=V(*p0);p1=V(*p1);d=p1-p0;L=np.linalg.norm(d)
        if L<1e-4: return
        d/=L; up=V(*up)
        if abs(d@up)>.98: up=V(1,0,0) if abs(d[0])<.9 else V(0,1,0)
        x=nrm(np.cross(d,up)); y=np.cross(x,d); a,b=w/2,h/2; k=min(cham,a*.6,b*.6)
        pr=np.array([(-a+k,-b),(a-k,-b),(a,-b+k),(a,b-k),(a-k,b),(-a+k,b),(-a,b-k),(-a,-b+k)]); per=np.r_[0,np.cumsum(np.linalg.norm(np.roll(pr,-1,0)-pr,axis=1))]
        col=col or s.shade(.14,.03); off=V(s.r.random()*4,s.r.random()*4); v=[]
        for i in range(seg+1):
            t=i/seg; o=p0+d*L*t; w_=V(s.r.uniform(-wob,wob),s.r.uniform(-wob,wob)) if 0<i<seg else V(0,0)
            for q in pr: v.append(o+x*(q[0]+w_[0])+y*(q[1]+w_[1]))
        f=[];uv=[]
        for i in range(seg):
            for j in range(8):
                j2=(j+1)%8; f.append([i*8+j,i*8+j2,(i+1)*8+j2,(i+1)*8+j]); u0,u1=L*i/seg,L*(i+1)/seg
                uv.append(off+np.array([(u0,per[j]),(u0,per[j+1]),(u1,per[j+1]),(u1,per[j])]))
        f.append(list(range(7,-1,-1))); uv.append(off+pr[::-1]*[.15,1]); f.append([seg*8+j for j in range(8)]); uv.append(off+pr*[.15,1])
        s.add(v,[q[::-1] for q in f],[q[::-1] for q in uv],mat,col,smooth)
    def tube(s,pts,rad,mat,col=None,seg=8,cap=True,smooth=True,ruv=None,lobes=None):
        """Swept tube with parallel transport. V runs along, U around, in metres."""
        P=np.asarray(pts,float); n=len(P); R=np.broadcast_to(np.asarray(rad,float),(n,)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        a=V(0,0,1) if abs(T[0][2])<.9 else V(1,0,0); x=nrm(np.cross(a,T[0])); v=[];uv=[]; dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; rm=ruv or max(R.mean(),.004); o=s.r.random()*3
        for i in range(n):
            x=nrm(x-T[i]*(x@T[i])); y=np.cross(T[i],x)
            for j in range(seg+1):
                th=2*math.pi*j/seg; rr=R[i]*(lobes(i,th) if lobes else 1); v.append(P[i]+x*math.cos(th)*rr+y*math.sin(th)*rr); uv.append((o+th*rm,o+dist[i]))
        k=seg+1; f=[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(n-1) for j in range(seg)]
        col=s.shade() if col is None else col
        if cap: f+= [[j for j in range(seg-1,-1,-1)],[(n-1)*k+j for j in range(seg)]]
        s.add(v,f,np.array(uv),mat,col,smooth)
    def lathe(s,c,prof,mat,col=None,seg=16,axis=None,smooth=True,colf=None):
        """prof: list of (radius,z)."""
        c=V(*c); n=len(prof); v=[];uv=[]; cs=[]; ar=0; A=np.eye(3) if axis is None else axis; col=col or s.shade(); rm=max(p[0] for p in prof)
        for i,(r,z) in enumerate(prof):
            if i: ar+=math.hypot(r-prof[i-1][0],z-prof[i-1][1])
            for j in range(seg+1):
                th=2*math.pi*j/seg; v.append(c+V(r*math.cos(th),r*math.sin(th),z)@A); uv.append((th*rm,ar)); cs.append(np.array(col)*(colf(i/(n-1),th) if colf else 1))
        k=seg+1; f=[[i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j] for i in range(n-1) for j in range(seg)]
        s.add(v,f,np.array(uv),mat,np.array(cs),smooth)
    def slab(s,poly,z0,z1,mat,col=None):
        """Vertical prism from CCW plan polygon; z may be callables of (x,y)."""
        p=np.array(poly,float); n=len(p); g=lambda z:np.array([z(*q) if callable(z) else z for q in p]); a=np.c_[p,g(z0)];b=np.c_[p,g(z1)]
        col=col or s.shade(); s.add(b,[list(range(n))],p,mat,col); s.add(a,[list(range(n-1,-1,-1))],p,mat,col)
        for i in range(n):
            j=(i+1)%n; l=np.linalg.norm(p[j]-p[i]); s.add([a[i],a[j],b[j],b[i]],[[0,1,2,3]],[(0,a[i][2]),(l,a[j][2]),(l,b[j][2]),(0,b[i][2])],mat,col)
    # --- masonry
    def stones(s,fr,u0,u1,z0,z1,holes=(),mat='M_Limestone_Rubble',cell=.092,prot=(.0,.022),joint=.013,top=None,mask=None,arch=None,wmax=6,hmax=3,embed=.03,shade=None,crisp=.6):
        """Random-bond relief stones in a planar frame. holes: (a0,a1,b0,b1). arch: (uc, spring, R) keeps stones outside R."""
        nu=max(1,round((u1-u0)/cell)); nz=max(1,round((z1-z0)/cell)); du=(u1-u0)/nu; dz=(z1-z0)/nz; occ=np.zeros((nz,nu),bool); r=s.r
        def blocked(u,z):
            if any(a<u<b and c<z<d for a,b,c,d in holes): return True
            if arch and ((z<=arch[1] and abs(u-arch[0])<arch[2]) or (z>arch[1] and math.hypot(u-arch[0],z-arch[1])<arch[2]*.97)): return True
            return bool(top) and z>top(u)
        for i in range(nz):
            for j in range(nu): occ[i,j]=blocked(u0+(j+.5)*du,z0+(i+.5)*dz)
        for i in range(nz):
            for j in range(nu):
                if occ[i,j]: continue
                h=r.choice([q for q in (1,2,2,2,3,3) if q<=hmax]); w=r.randint(max(2,h),max(wmax,3)); h=min(h,nz-i); w=min(w,nu-j); k=1
                while k<w and not occ[i,j+k]: k+=1
                w=k; k=1
                while k<h and not occ[i+k,j:j+w].any(): k+=1
                h=k; occ[i:i+h,j:j+w]=True
                a0,a1,b0,b1=u0+j*du,u0+(j+w)*du,z0+i*dz,z0+(i+h)*dz
                for (p,q,c,d) in holes:
                    if p<a1 and q>a0 and c<b1 and d>b0:
                        o=[(a1-p,0),(q-a0,1),(b1-c,2),(d-b0,3)]; m=min(o)[1]
                        if m==0:a1=p
                        elif m==1:a0=q
                        elif m==2:b1=c
                        else:b0=d
                jj=joint*r.uniform(.35,.75); a0+=jj;a1-=jj;b0+=jj;b1-=jj
                if a1-a0<.035 or b1-b0<.035: continue
                if mask and not mask((a0+a1)/2,(b0+b1)/2): continue
                J=min(.016,.1*(b1-b0),.1*(a1-a0)); c1=min(a1-a0,b1-b0)*r.uniform(.07,.2); q=lambda: r.uniform(-J,J)*.6
                P=np.array([(a0+c1,b0+abs(q())),(a1-c1,b0+abs(q())),(a1-abs(q()),b0+c1),(a1-abs(q()),b1-c1),(a1-c1,b1-abs(q())),(a0+c1,b1-abs(q())),(a0+abs(q()),b1-c1),(a0+abs(q()),b0+c1)])
                if top: P[:,1]=np.minimum(P[:,1],[top(x)-.01 for x in P[:,0]])
                if arch:
                    for p in P:
                        if p[1]>arch[1]:
                            d=math.hypot(p[0]-arch[0],p[1]-arch[1])
                            if d<arch[2]+.008: p[:]=V(arch[0],arch[1])+(p-V(arch[0],arch[1]))/max(d,1e-6)*(arch[2]+.008)
                        elif abs(p[0]-arch[0])<arch[2]+.008: p[0]=arch[0]+math.copysign(arch[2]+.008,p[0]-arch[0])
                cen=P.mean(0); H=r.uniform(*prot); q2=cen+(P-cen)*(1-min(.018,.12*(b1-b0))/max((b1-b0)/2,.03)); q3=cen+(q2-cen)*crisp
                tilt=V(r.uniform(-.02,.02),r.uniform(-.02,.02)); f=lambda Q,h: fr(Q[:,0],Q[:,1],h+(Q-cen)@tilt)
                vs=np.concatenate([fr(P[:,0],P[:,1],-embed),f(q2,H-.004),f(q3,H+r.uniform(.0,.006)),fr(cen[0],cen[1],H+r.uniform(0,.008))[None]])
                fs=[[k,(k+1)%8,8+(k+1)%8,8+k] for k in range(8)]+[[8+k,8+(k+1)%8,16+(k+1)%8,16+k] for k in range(8)]+[[16+k,16+(k+1)%8,24] for k in range(8)]
                uvp=np.concatenate([P,q2,q3,cen[None]])+V(r.random()*1.5,r.random()*1.5)
                g=(shade or s.shade)(.17,.05) if shade is None else shade(); cc=np.tile(g,(25,1)); cc[:8]*=.72; s.add(vs,fs,uvp,mat,cc)
    def quoins(s,x,y,sx,sy,z0,z1,mat='M_Limestone_Dressed',out=.022,long=.46,short=.27,hr=(.2,.3)):
        """Alternating corner blocks. Building lies on the +sx,+sy side of corner (x,y)."""
        z=z0;k=s.r.random()<.5
        while z<z1-.03:
            h=min(s.r.uniform(*hr),z1-z); h=z1-z if z1-z-h<.1 else h; a,b=(long,short) if k else (short,long); a*=s.r.uniform(.88,1.1); b*=s.r.uniform(.88,1.1); k=not k
            xs=sorted((x-sx*out,x+sx*a)); ys=sorted((y-sy*out,y+sy*b)); s.cbox((xs[0],ys[0],z+.006),(xs[1],ys[1],z+h-.006),mat,s.shade(.13,.04),.012); z+=h
    def cbox(s,lo,hi,mat,col=None,cham=.01):
        """Chamfered box: 24 verts, 26 faces."""
        lo=V(*lo);hi=V(*hi);col=col or s.shade();v=[];ix={}
        for ax in range(3):
            for i in range(8):
                p=[hi[k] if i>>k&1 else lo[k] for k in range(3)]
                for k in range(3):
                    if k!=ax: p[k]+= -cham if i>>k&1 else cham
                ix[ax,i]=len(v); v.append(p)
        f=[];uv=[];c=(lo+hi)/2; off=V(s.r.random(),s.r.random())*2
        def fa(ids):
            P=np.array([v[i] for i in ids]); n=np.cross(P[1]-P[0],P[2]-P[1]);
            if n@(P.mean(0)-c)<0: ids=ids[::-1];P=P[::-1]
            a=int(np.argmax(np.abs(n))); o=[k for k in range(3) if k!=a]; f.append(ids);uv.append(P[:,o]+off)
        for ax in range(3):
            a,b=[k for k in range(3) if k!=ax]
            for sg in (0,1): fa([ix[ax,(sg<<ax)|(p<<a)|(q<<b)] for p,q in ((0,0),(1,0),(1,1),(0,1))])
            for p in (0,1):
                for q in (0,1): # edges parallel to ax between faces a and b
                    i=(p<<a)|(q<<b); j=i|(1<<ax); fa([ix[a,i],ix[a,j],ix[b,j],ix[b,i]])
        for i in range(8): fa([ix[0,i],ix[1,i],ix[2,i]])
        s.add(v,f,uv,mat,col)
    def wall(s,fr,L,z0,z1,t,ops,mat_out,mat_in,rec=0.,top=None,cell=.24,colf=None,colin=None,wav=.006,reveal=None,ends=False,inner=True):
        """Wall skin with openings, deep reveals and optional gable top. ops: dict u0,u1,z0,z1[,arch spring]."""
        r=s.r; U={0.,L};Z={z0,z1}
        for o in ops: U|={o['u0'],o['u1']}; Z|={o['z0'],o['z1']}; Z|={o['arch']} if 'arch' in o else set()
        for o in ops:
            if 'arch' in o:
                R=(o['u1']-o['u0'])/2;c=(o['u0']+o['u1'])/2; U|={c-R*math.cos(math.pi*k/16) for k in range(17)}
        if top: U|={L/2}
        def fill(S):
            S=sorted(S); S=[S[0]]+[b for a,b in zip(S,S[1:]) if b-a>1e-5]; o=[]
            for a,b in zip(S,S[1:]): n=max(1,math.ceil((b-a)/cell)); o+=[a+(b-a)*k/n for k in range(n)]
            return np.array(o+[S[-1]])
        U=fill(U);Z=fill(Z); ph=[r.uniform(0,6) for _ in range(6)]
        def inside(u,z):
            for o in ops:
                if o['u0']<u<o['u1'] and o['z0']<z<o['z1']:
                    return o
        def dent(u,z):
            m=1.
            for o in ops:
                du=max(o['u0']-u,u-o['u1'],0);dz=max(o['z0']-z,z-o['z1'],0); m=min(m,math.hypot(du,dz)/.3)
            m=min(m,u/.3,(L-u)/.3); return max(m,0)*wav*(math.sin(1.9*u+ph[0])*math.sin(2.3*z+ph[1])+.6*math.sin(4.7*u+ph[2]+z)*math.sin(4.1*z+ph[3]))
        def skin(off,mat,flip,cf,dn):
            nu,nz=len(U),len(Z); UU,ZZ=np.meshgrid(U,Z);
            if top: ZZ=np.minimum(ZZ,np.array([[top(u) for u in U]]))
            D=np.array([[dn(u,z) for u,z in zip(a,b)] for a,b in zip(UU,ZZ)]); P=fr(UU,ZZ,off+D).reshape(-1,3)
            C=np.array([cf(u,z) for u,z in zip(UU.ravel(),ZZ.ravel())]); F=[]
            for i in range(nz-1):
                for j in range(nu-1):
                    um=(U[j]+U[j+1])/2; zm=(Z[i]+Z[i+1])/2; o=inside(um,zm)
                    if o and not('arch' in o and zm>o['arch']): continue
                    if o: continue
                    q=[i*nu+j,i*nu+j+1,(i+1)*nu+j+1,(i+1)*nu+j]
                    if top and abs(ZZ[i,j]-ZZ[i+1,j])+abs(ZZ[i,j+1]-ZZ[i+1,j+1])<1e-5: continue
                    F.append(q[::-1] if flip else q)
            s.add(P,F,np.c_[UU.ravel(),ZZ.ravel()],mat,C,True)
            for o in ops:   # spandrels between arch curve and square head
                if 'arch' not in o: continue
                c=(o['u0']+o['u1'])/2;R=(o['u1']-o['u0'])/2; us=[u for u in U if o['u0']-1e-6<=u<=o['u1']+1e-6]
                for a,b in zip(us,us[1:]):
                    za,zb=[o['arch']+math.sqrt(max(R*R-(q-c)**2,0)) for q in (a,b)]; Q=[(a,za),(b,zb),(b,o['z1']),(a,o['z1'])]; Q=Q[::-1] if flip else Q
                    s.add([fr(*q,off) for q in Q],[[0,1,2,3]],Q,mat,cf((a+b)/2,o['z1']))
        flat=lambda u,z:(.9,.9,.9)
        skin(-rec,mat_out,False,colf or flat,dent)
        if inner: skin(-t,mat_in,True,colin or flat,lambda u,z:-dent(u,z)*.7)
        for o in ops:
            m=reveal or mat_in; a,b,c,d=o['u0'],o['u1'],o['z0'],o['z1']; k=(.86,.85,.83)
            path=[(a,c),(b,c)]
            if 'arch' in o:
                R=(b-a)/2;cu=(a+b)/2; path+=[(cu+R*math.cos(math.pi*q/16),o['arch']+R*math.sin(math.pi*q/16)) for q in range(17)]
            else: path+=[(b,d),(a,d)]
            acc=0
            for p,q in zip(path,path[1:]+path[:1]):
                l=math.dist(p,q)
                if l<1e-6: continue
                s.add([fr(*p,-rec),fr(*p,-t),fr(*q,-t),fr(*q,-rec)],[[3,2,1,0]],[(0,acc),(t,acc),(t,acc+l),(0,acc+l)],m,k); acc+=l
    # --- roof
    def clip(s,p,n):
        """Keep geometry where (x-p).n >= 0."""
        P=np.concatenate(s.v);C=np.concatenate(s.c); d=(P-V(*p))@V(*n); vv=list(P);cc=list(C);F=[];Uv=[];M=[];S=[]
        for f,uv,m,sm in zip(s.f,s.uv,s.m,s.sm):
            df=d[f]
            if (df<0).all(): continue
            if (df>=0).all(): F.append(f);Uv.append(uv);M.append(m);S.append(sm);continue
            nf=[];nu=[]
            for i in range(len(f)):
                j=(i+1)%len(f)
                if df[i]>=0: nf.append(f[i]);nu.append(uv[i])
                if (df[i]>=0)!=(df[j]>=0):
                    t=df[i]/(df[i]-df[j]); vv.append(P[f[i]]*(1-t)+P[f[j]]*t);cc.append(C[f[i]]*(1-t)+C[f[j]]*t); nf.append(len(vv)-1); nu.append(uv[i]*(1-t)+uv[j]*t)
            if len(nf)>2: F.append(nf);Uv.append(np.array(nu));M.append(m);S.append(sm)
        used=sorted({i for f in F for i in f}); mp={a:b for b,a in enumerate(used)}
        s.v=[np.array([vv[i] for i in used]).reshape(-1,3)];s.c=[np.array([cc[i] for i in used]).reshape(-1,3)];s.f=[[mp[i] for i in f] for f in F];s.uv=Uv;s.m=M;s.sm=S;s.n=len(used)
    def tiles(s,o,e,up,W,Ls,pitch=.19,expo=.335,clips=()):
        """Pan and cover barrel tiles. o: eave corner on the crown plane, e along eave, up the slope."""
        t=MB(s.r.random()); r=t.r; o=V(*o);e=nrm(e);up=nrm(up);n=np.cross(e,up); nc=max(1,round(W/pitch)); p=W/nc; nr=math.ceil(Ls/expo)
        for j in range(nc+1):
            age=r.uniform(-.05,.05)
            for i in range(nr):
                y0=i*expo-.012+r.uniform(-.008,.008); L=min(.42,Ls-y0+.01)
                if L<.05: continue
                for cover in (1,0):
                    if not cover and j==nc: continue
                    x=(j if cover else j+.5)*p+r.uniform(-.006,.006); x=min(max(x,.07),W-.07) if cover else x; ra,rb=(.082,.066) if cover else (.082,.094); sk=r.uniform(-.018,.018); K=5 if cover else 4
                    ax=-.078 if cover else -.018; lift=.016 if cover else .014; sg=1 if cover else -1; v=[];uvs=[]
                    for (yy,rr,li,ins) in ((0,ra,lift,0),(L,rb,-.004,0),(0,ra-.014,lift,1)):
                        for k in range(K+1):
                            th=math.pi*(k/K) if cover else math.pi*(.1+.8*k/K); q=o+e*(x+sk*yy-math.cos(th)*rr)+up*(y0+yy)+n*(ax+li+sg*math.sin(th)*rr); v.append(q); uvs.append((k/K*.26,yy+ins*.02))
                    a=K+1; f=[[k,k+1,a+k+1,a+k] for k in range(K)]+([[2*a+k,2*a+k+1,k+1,k] for k in range(K)] if cover else [])
                    if not cover: pass
                    g=.80+age*1.4+r.uniform(-.22,.2); w=r.uniform(-.10,.05);
                    if r.random()<.09: g*=.70
                    if r.random()<.12: w-=.16
                    cc=np.tile((g*(1+w*.5),g*(1-w*.2),g*(1-w*.5)),(3*a,1)); cc[a:2*a]*=.8; cc[2*a:]*=.55
                    if i==0: cc[:a]*=.9
                    if not cover: cc*=.66
                    t.add(v,f,np.array(uvs)+V(r.random(),r.random()),'M_Clay_RoofTile',cc,True)
        for c in clips: t.clip(*c)
        s.merge(t)
    def ridge(s,p0,p1,rad=.105,step=.36):
        p0=V(*p0);p1=V(*p1);d=p1-p0;L=np.linalg.norm(d);d/=L; n=max(1,round(L/step)); x=nrm(np.cross(d,V(0,0,1))); y=np.cross(x,d); r=s.r
        s.beam(p0-y*.055,p1-y*.055,.17,.10,'M_Lime_Mortar',(.72,.69,.64),up=y)
        for i in range(n):
            a=p0+d*(L*i/n-.02); b=p0+d*(L*(i+1)/n+.03); v=[];uv=[]
            for (q,rr,l) in ((a,rad,.012),(b,rad*.86,0),(a,rad-.016,.012)):
                for k in range(7): th=math.pi*k/6; v.append(q+x*math.cos(th)*rr+y*(math.sin(th)*rr-.055+l)); uv.append((k/6*.33,np.linalg.norm(q-p0)))
            g=.88+r.uniform(-.16,.1); f=[[k,7+k,8+k,k+1] for k in range(6)]+[[k,k+1,15+k,14+k] for k in range(6)]
            cc=np.tile((g,g*.98,g*.95),(21,1)); cc[14:]*=.5; s.add(v,f,np.array(uv)+V(r.random(),0),'M_Clay_RoofTile',cc,True)

def collection(name,parent=None):
    c=bpy.data.collections.get(name)
    if not c: c=bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def mesh(name,mb,origin=(0,0,0)):
    me=bpy.data.meshes.new(name); P=(np.concatenate(mb.v)-V(*origin)).astype(np.float32); C=np.concatenate(mb.c).astype(np.float32); F=[];Uv=[];Mi=[];Sm=[]
    for f,uv,mi,sm in zip(mb.f,mb.uv,mb.m,mb.sm):   # collapsed corners (lathe poles, clipped tips) become true triangles
        k=[i for i in range(len(f)) if np.abs(P[f[i]]-P[f[i-1]]).max()>2e-6]
        if len(k)<3: continue
        if len(k)==4:   # split thin quads on the diagonal that leaves the larger minimum triangle
            q=P[[f[i] for i in k]].astype(float); ar=lambda a,b,c: np.linalg.norm(np.cross(q[b]-q[a],q[c]-q[a])); d1=min(ar(0,1,2),ar(0,2,3)); d2=min(ar(1,2,3),ar(1,3,0))
            if min(d1,d2)<=2e-9 or (max(d1,d2)>0 and min(d1,d2)<1e-3*max(d1,d2)):
                for t in (((0,1,2),(0,2,3)) if d1>=d2 else ((1,2,3),(1,3,0))):
                    if ar(*t)>1.5e-9: F.append([f[k[i]] for i in t]);Uv.append(uv[[k[i] for i in t]]);Mi.append(mi);Sm.append(sm)
                continue
        elif len(k)==3 and np.linalg.norm(np.cross(*(P[[f[k[1]],f[k[2]]]].astype(float)-P[f[k[0]]])))<=1.5e-9: continue
        F.append([f[i] for i in k]);Uv.append(uv[k]);Mi.append(mi);Sm.append(sm)
    used=np.unique(np.array([i for f in F for i in f])); mp=np.full(len(P),-1); mp[used]=np.arange(len(used)); P=P[used];C=C[used]
    ln=np.array([len(f) for f in F],np.int32); idx=mp[np.array([i for f in F for i in f])].astype(np.int32)
    me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(len(idx)); me.loops.foreach_set('vertex_index',idx); me.polygons.add(len(ln)); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(ln)[:-1]].astype(np.int32))
    for m in mb.mats: me.materials.append(material(m))
    me.update(calc_edges=True); me.polygons.foreach_set('material_index',np.array(Mi,np.int32)); me.polygons.foreach_set('use_smooth',np.array(Sm,bool))
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(Uv).astype(np.float32).ravel())
    a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[C,np.ones(len(C),np.float32)].astype(np.float32).ravel()); me.color_attributes.active_color=a
    me.validate(clean_customdata=False); me.update(); return me
def put(name,data,coll,loc=(0,0,0),rz=0.,sc=1.,**props):
    if isinstance(data,MB): data=mesh(name,data)   # builders already work in local space
    o=bpy.data.objects.new(name,data); o.location=loc; o.rotation_euler[2]=rz; o.scale=(sc,)*3 if np.isscalar(sc) else sc; coll.objects.link(o)
    for k,v in props.items(): o[k]=v
    return o
_ucx={}
def ucx(owner,pts,coll):
    """Convex hull collision. pts: Nx3 world points (object space matches owner at identity)."""
    import bmesh
    i=_ucx.get(owner,0); _ucx[owner]=i+1; n=f'UCX_{owner}_{i:02d}'; bm=bmesh.new(); [bm.verts.new(p) for p in pts]; r=bmesh.ops.convex_hull(bm,input=bm.verts)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.dissolve_limit(bm,angle_limit=.01,verts=bm.verts,edges=bm.edges); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); coll.objects.link(o); o.display_type='WIRE'; o.hide_render=True; o['collision_for']=owner; return o
def bx(lo,hi): return [(x,y,z) for x in (lo[0],hi[0]) for y in (lo[1],hi[1]) for z in (lo[2],hi[2])]
