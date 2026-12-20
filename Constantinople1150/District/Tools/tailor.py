"""Folded wool, linen, hair and leather for original dressed adult characters.
All panels carry explicit seams, normals and smooth weights. Samples in metres.
"""
from motion import *
import costume
import street_faces
@lru_cache(None)
def nap():
    """Build the shared cloth and pore charts once per district bake."""
    from costume import weave
    from atelier import swatches
    from portrait import complexion
    weave(TEXTURES)
    swatches()
    complexion()
    street_faces.expression_chart(TEXTURES)
    street_faces.iris_chart(TEXTURES)

def pigments(skin):
    nap()
    name='Portrait'+str(skin)
    finish(name,0xf0e0d8,.914,colorMap=name+'_C',person=True,face=True)
    finish('Iris',0xfff8ef,.219,person=True,colorMap='EyeGlass_C')
    def textile(mat,chart,rough,metal=0.,**options):
        finish(mat,0xffffff,rough,metal,person=True,colorMap=chart+'_C',
               normalMap=chart+'_N',armMap=chart+'_M',**options)
    textile('Lock','Tresses',.953,both=True)
    textile('Homespun','Kirtle',1.,both=True,nap=True)
    textile('Brocade','Kirtle',.673,both=True)
    textile('WovenBands','Threadband',.934,1.,both=True)
    textile('Cobbler','SkinHide',1.)
    finish('CopperThin',0xffeac6,.374,.78,person=True)
    return name
def normals(xyz,f):
    a,b,c=xyz[f[:,0]],xyz[f[:,1]],xyz[f[:,2]]
    n=np.cross(b-a,c-a)
    return unitrow(sum(np.stack([np.bincount(ids,weights=v,minlength=len(xyz)) for v in n.T],axis=-1) for ids in f.T))
def color(v):
    if isinstance(v,(int,np.integer)):return np.array(linear(int(v)))
    return np.array(v)
def between(a,b,v):
    t=np.asarray(v)
    return a+(b-a)*t[...,None]
def quatrow(x):
    return x/np.maximum(1.e-8,np.sum(x,axis=-1,keepdims=True))
class Outfit:
    def __init__(self,name,human,skin=0,dye=0x465575,band=0xb38346,lining=0xc8b18a,leather=0x603d30,hair=0x452c22,eyes=0x67401d):
        self.name=name
        self.rig=Rig(human)
        self.a=human;self.k=self.rig.k
        self.skin=pigments(skin)
        self.dye=color(dye);self.band=color(band);self.lining=color(lining);self.leather=color(leather)
        self.hair=color(hair);self.eyes=color(eyes)
        self.cut=costume.Cut(self)
        street_faces.shape(self)
        self.buffers=[];self.rng=np.random.default_rng(seedfor(name));self.pieces=defaultdict(list)
    def emit(self,mat,V,W,T,F,C=0xffffff,N=None,flip=False,tag=''):
        if isinstance(W,str):W=self.rig.weight(W)
        V=V.reshape(-1,3)
        W=quatrow(np.broadcast_to(np.asarray(W).reshape(-1,len(self.rig.H)),(len(V),len(self.rig.H))))
        if np.min(W.sum(axis=-1))<.99:raise ValueError(('missing weights',tag))
        F=F[:,::-1] if flip else F
        if N is None:N=normals(V,F)
        elif flip:N=-N
        N=N.reshape(-1,3)
        C=np.broadcast_to(color(C).reshape(-1,3),V.shape)
        if mat=='Iris' and tag!='cornea':
            # Same MI_Iris slot in the local actor rig. Glass pins and
            # the original bakery eyes sample a neutral white corner.
            T=.015+.01*np.remainder(T,1.)
        self.pieces[tag].append(len(self.buffers))
        self.buffers.append((mat,V,W,T.reshape(-1,2),F,C,N))
    def sheet(self,mat,v,w,c,flip=False,cyclic=True,uv=None,scale=.427,tag='',seam=None):
        # A row traces the circumference counter-clockwise from front.
        # The stack rises toward the head. u increases with the ring.
        v=np.asarray(v,dtype='f8')
        h,n,d=v.shape
        I=np.arange(n*h).reshape(h,n)
        lo=I[:-1,:];hi=I[1:,:]
        ix=np.roll(lo,-1,axis=-1);jx=np.roll(hi,-1,axis=-1)
        a=np.stack((lo,ix,hi),axis=2)
        b=np.stack((ix,jx,hi),axis=2)
        if not cyclic:a=a[:,:-1];b=b[:,:-1]
        faces=np.vstack((a.reshape(-1,3),b.reshape(-1,3)))
        N=normals(v.reshape(-1,3),faces).reshape(v.shape)
        if cyclic:
            v=np.concatenate((v,v[:,0:1]),1)
            N=np.concatenate((N,N[:,0:1]),1)
            if not isinstance(w,str):
                w=np.broadcast_to(np.asarray(w),(h,n,len(self.rig.H)))
                w=np.concatenate((w,w[:,0:1]),1)
            if color(c).ndim>1:
                c=np.broadcast_to(color(c),(h,n,3))
                c=np.concatenate((c,c[:,0:1]),1)
            faces+=faces//n
            for row in [0,1]:
                j=faces[(h-1)*n*row:(h-1)*n*(row+1)].reshape((h-1,n,3))
                j[:,-1,1-row:2]+=n
        if mat=='Lock':scale=.062
        if uv is None:
            u=np.cumsum(np.linalg.norm(np.diff(v,axis=1),axis=-1),axis=1)
            u=np.pad(u,[(0,0),(1,0)])
            if cyclic:u=np.linspace(0.,u[:,-1].mean(),n+1)[None,:]+np.zeros((h,1))
            y=-np.pad(np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=-1).mean(1)),(1,0))
            uv=np.stack([u,np.broadcast_to(y[:,None],u.shape)],axis=-1)/scale
        if not isinstance(w,str):w=np.broadcast_to(w,(*v.shape[:2],len(self.rig.H)))
        if color(c).ndim>1:c=np.broadcast_to(c,v.shape)
        self.emit(mat,v,w,uv,faces,c,N,flip,tag)
    def tube(self,mat,xyz,w,r,c,n=6,flatten=1.,axis=None,tag=''):
        # Parallel transport a frame along a fibre.
        path=np.asarray(xyz);d=unitrow(np.gradient(path,axis=0))
        if axis is None:axis=np.eye(3)[abs(d[0]).argmin()]
        x=[]
        for z in d:
            x.append(unitrow(np.cross(np.cross(z,axis),z)))
            axis=x[-1]
        x=np.array(x);y=np.cross(d,x)
        A=np.arange(n)*(2*pi/n)
        shape=x[:,None,:]*np.cos(A)[None,:,None]+flatten*y[:,None,:]*np.sin(A)[None,:,None]
        self.sheet(mat,path[:,None,:]+np.asarray(r).reshape(-1,1,1)*shape,w if isinstance(w,str) else np.asarray(w).reshape(len(path) if np.asarray(w).ndim>1 else 1,1,-1),c if color(c).ndim<2 else color(c).reshape(-1,1,3),tag=tag)
    def bead(self,mat,center,w,r,c,n=12,m=7,axis=None,tag=''):
        b=np.linspace(-1.569,1.569,m)[:,None];a=np.arange(n)[None,:]*(2*pi/n)
        pts=np.stack([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)+a*0.],axis=-1)*r
        if axis is not None:pts=pts@axis.T
        self.sheet(mat,pts+center,w,c,tag=tag)
    def data(self):
        # Group surfaces by draw call, preserve source order within each.
        groups=defaultdict(list)
        for mat,*buf in self.buffers:groups[mat].append(buf)
        for mat,buf in groups.items():
            V,W,T,F,C,N=zip(*buf)
            offs=np.cumsum([0]+[len(q) for q in V])
            faces=np.concatenate([f+i for i,f in zip(offs,F)]).astype('i')
            cols=np.concatenate(C)
            rgba=np.zeros((len(cols),4),'u1')+255
            rgba[:,:3]=np.clip(np.rint(cols*255),0,255).astype('u1')
            if mat==self.skin and self.cut.street:
                rgba[:,3]=street_faces.relief_strength(self,np.concatenate(V))
            yield mat,np.concatenate(V),np.concatenate(W),np.concatenate(T),faces,rgba,np.concatenate(N)
    def snapshot(self,key,phase=0.,clip='Idle',marble=False):
        m=Piece(key,nanite=False,df=False)
        p=motion(self.rig,phase,clip)
        for mat,V,W,T,F,C,N in self.data():
            x,n=p.transform(V,N,W)
            if marble:
                C[:,:3]=np.clip(183.+C[:,:3].mean(axis=1,keepdims=True)*.231,0,255)
                mat=marble;T=x[:,[0,2]]*.549
            m.raw(mat,x,n,T,F,colors=C)
        return m.save(False)
    def exposed(self,rolled=False):
        a=self.a;rig=self.rig
        F=a.quads()
        idx=[i for i,k in enumerate(a.names) if any(part in k for part in ['head','neck','hand','middle','ring','pinky','thumb','index'])]
        keep=a.W[:,idx].sum(1)[F].max(1)>.022
        v=a.V[F].mean(axis=1)
        # The helix extends outside the narrow shoulder cut on the
        # broadest heads. Keep the full auricle above the neckline.
        neckline=a.joint('neck_01')[2]
        half=np.where((v[:,2]>neckline+.041*self.k)&self.cut.street,.109,.084)
        keep&=(((v[:,2]>neckline-.048*self.k)&(abs(v[:,0])<half*self.k))|(abs(v[:,0])>a.joint('hand_l')[0]-.069*self.k))
        if rolled:
            # Continue actual forearm skin underneath the gathered cuff.
            for s,g in LR:
                H=a.joint('hand'+s)
                E=a.joint('lowerarm'+s)
                axis=H-E
                along=((v-E)@axis)/axis.dot(axis)
                skin=a.W[:,[a.bones['lowerarm'+s],a.bones['hand'+s]]].sum(1)[F].max(1)
                keep|=(along>.36)&(skin>.047)
        selected=F[keep]
        # Retain a single averaged normal across UV border splits.
        N=normals(a.V,np.vstack((F[:,[0,1,2]],F[:,[0,2,3]])))
        uv=a.uvw[:,::-1][keep]
        pairs,j=np.unique(np.stack([selected,uv],-1).reshape(-1,2),axis=0,return_inverse=True)
        j=j.reshape(-1,4)
        tris=np.vstack((j[:,[0,1,2]],j[:,[0,2,3]]))
        V=a.V[pairs[:,0]]
        T=a.uv[pairs[:,1]].copy();T[:,1]=1.-T[:,1]
        W=rig.W[pairs[:,0]].copy()
        for i,(s,g) in enumerate(LR):
            # The temporal corner is deeper than the inner tear duct.
            # Carry the upper lid farther outward to close over the iris.
            zone=street_faces.eyelid_weight(self,V,i)
            W=between(W,rig.weight('lid'+s),zone)
        # Turn the lowest loops in under the raised neckline.
        V=V.copy()
        low=np.clip((a.joint('neck_01')[2]+.012*self.k-V[:,2])/(.059*self.k),0.,1.)
        low*=abs(V[:,0])<.141*self.k
        V[:,0]*=1.-.413*low
        V[:,1]+=(.028*self.k-V[:,1])*.284*low
        if self.cut.street:
            # Return the exposed shoulder cut below the folded collar.
            # Project only the trapezius outside the inner neck ellipse.
            x,y,z=(V/self.k).T
            fold=ease((a.joint('neck_01')[2]/self.k+.036-z)/.031)*(abs(x)<.141)
            dist=np.hypot(x/.052,(y-.021)/.049)
            scale=1.-fold*(1.-1./np.maximum(1.,dist))
            V[:,0]*=scale
            V[:,1]=(.021+(y-.021)*scale)*self.k
        N=N[pairs[:,0]]
        if self.cut.street:
            V,W,T,tris,N=street_faces.cheek_surface(self,V,W,T,tris,N)
        tint=costume.complexion(self,V) if self.cut.street else 0xffffff
        self.emit(self.skin,V,W,T,tris,tint,N,tag='visible')
    def eyeset(self):
        if self.cut.street:
            for i in range(2):street_faces.eye(self,i)
            return
        for index,(s,g) in enumerate(LR):
            joint='globe'+s
            a=self.a
            base=a.eye[index]
            helper=a.V[np.unique(a.quads('helper'+s.replace('_','-')+'-eye'))]
            rx,ry,rz=np.ptp(helper,axis=0)*.5
            n=48
            b=np.array([.001,.087,.148,.161,.214,.255,.312,.353,.379,.404,.416,.47,.65,.82,1.14,1.58,2.,2.6,3.13])[:,None]
            phase=np.arange(n)[None,:]*(2*pi/n)
            v=np.stack([np.sin(b)*np.cos(phase),np.cos(b)+0*phase,np.sin(b)*np.sin(phase)],axis=-1)
            v*=np.array([rx*1.031,ry*.997,rz*1.058])
            v[:,:,1]+=.0005*np.maximum(0.,1.-(b/.51)**2)-.00021
            v[:,:,2]-=.00248*self.k
            fibre=self.rng.uniform(.61,1.39,n)
            C=np.full(v.shape,color(0xe6d9cc))
            C[b[:,0]<.412]=self.eyes*fibre[None,:,None]
            C[4:8]*=np.array([1.09,.91,1.14,.74])[:,None,None]
            C[4:7]+=color(0x292320)*fibre[None,:,None]
            C[8:10]=color(0x352720)
            C[:4]=color(0x100b0b)
            C[10:13]=color(0xd6c7ba)
            C*=np.clip(.98-(v[:,:,2]+.002)*21.,.66,1.15)[:,:,None]
            self.sheet('Iris',base+v,joint,C,flip=False,tag='eyes')
            self.bead('Iris',base+[.00231*self.k,ry+.00032*self.k,-.00067*self.k],joint,[.00074,.00039,.00074],0xffefdb,n=7,m=5,tag='eyes')

    def forehead(self):
        from sight import TriangleMesh,rtcore_scene
        scene=rtcore_scene.EmbreeScene()
        f=self.a.quads()
        hidden=self.a.V[f].mean(axis=1)[:,2]<self.a.joint('neck_01')[2]-.041*self.k
        f=f[~hidden]
        mesh=TriangleMesh(scene,self.a.V.astype('f'),np.vstack([f[:,[0,1,2]],f[:,[0,2,3]]]).copy())
        def sample(start,axis):
            start,axis=np.broadcast_arrays(start,axis)
            hits=scene.run(np.ascontiguousarray(start.reshape(-1,3),'f'),np.ascontiguousarray(axis.reshape(-1,3),'f'),output=True)
            d=hits['tfar'].reshape(start.shape[:-1])
            return d
        self.cast=sample;self.facial_mesh=mesh
    def brows(self):
        self.forehead()
        if self.cut.street:
            return street_faces.brows(self)
        for i,(s,g) in enumerate(LR):
            k=self.k
            base=self.a.eye[i]
            u=np.linspace(0,1,15)
            def line(l,z):
                return base+np.column_stack([g*l,np.full(len(l),.089),z])*k
            brow=line(-.016+.042*u,.0161+.0047*np.sin(pi*u)-.0034*u)
            brow[:,1]-=self.cast(brow,[0,-1,0])
            thickness=(.001+.0019*np.sin(pi*(u+.13))**2)*k
            tint=self.hair*.65
            self.tube('Lock',brow,'head',thickness*.81,tint,flatten=.59,axis=[0.,0.,1.],tag='brows')
            for j in range(19):
                z=j/18.
                i=min(13,round(14*z))
                d=np.linspace(0,1,4)[:,None]
                fibre=brow[i]+thickness[i]*([-.3*g,.39,-.91]+d*[1.75*g,.46,2.15-1.23*z])
                fibre[:,1]+=.00028*np.sin(d[:,0]*pi)
                self.tube('Lock',fibre,'head',[.00024,.00046,.00039,.00008],tint*self.rng.uniform(.61,1.58),n=3,tag='brows')
            # Follow the upper eyelid from the tear duct to the temple.
            u=np.linspace(0.,1.,15)
            lid=line(-.0106+.024*u,-.0032+.00485*np.sin(pi*u*.975)+.0007*u)
            lid[:,1]=base[1]+k*(.01752-.00476*(2*u-1)**2-.00235*u**4)
            w=between(self.rig.weight('head'),self.rig.weight('lid'+s),.43+.55*np.sin(pi*u))
            self.tube('Lock',lid,w,k*(.00012+.00044*np.sin(pi*u)),self.hair*.52,5,tag='lashes')
    def hairline(self,cut='short'):
        if self.cut.street:
            return street_faces.hairline(self,cut)
        a=self.a;k=self.k
        # Project a fitted cap over the forehead, crown and nape.
        O=a.eye[0].copy()+k*np.array([0.,-.077,.011])
        O[0]=0
        def scalp(angle,t):
            co=np.cos(angle);si=np.sin(angle)
            line=np.interp(co,[-1,-.58,-.27,-.02,.12,.27,.44,.69,.86,1.],[-.078,-.064,-.047,.004,.01,-.027,.023,.041,.056,.052])
            if cut=='receding':line+=.021*np.maximum(0,co)+.012*np.sin(4*angle)**2
            e=(1-t)*line/.103+t*1.564
            n=np.stack(np.broadcast_arrays(-si*np.cos(e),co*np.cos(e),np.sin(e)),-1)
            D=self.cast(O,n)
            D=np.clip(D,.054*k,.149*k)
            return O+n*D[...,None],n
        n=86;h=21
        A=np.arange(n)[None,:]*2*pi/n;v=np.linspace(0.,1.,h)[:,None]
        q,N=scalp(A,v)
        if cut=='capped':
            # Short locks tuck under the felt at the occipital ridge.
            q+=k*N*(.0034+.0036*np.sin(np.minimum(1,v/.21)*pi)+.0008*np.sin(27*A+5*v))[:,:,None]
            q[0,:,2]+=k*.0021*np.sin(17.*A[0])
        elif cut=='veiled':
            q+=k*N*((.0017-.004*np.clip(v/.13,0.,1.))+.0007*np.sin(31.*A+8.*v))[:,:,None]
        else:q+=k*N*(.001+.009*np.clip(v/.13,0,1)+.003*np.sin(31.*A+8.*v))[:,:,None]
        c=self.hair*(.717+.14*np.sin(31*A+8*v)+.038*np.sin(59*A))[:,:,None]
        self.sheet('Lock',q,'head',c,tag='cap')
        if cut=='veiled':return
        if cut=='capped':
            for j in range(55):
                t=np.linspace(0.,1.,10)
                phi=pi+(j-27)*.059
                ang=phi+.059*np.sin(4*t+6.*phi)+.18*t
                path,normals=scalp(ang,t*.352)
                path[:,2]-=k*(1.-t)**3*self.rng.uniform(.008,.027)
                path+=normals*k*(.0013+.0061*np.sin(pi*t))[:,None]
                radius=k*(.00029+.0046*np.sin(pi*t)**.67)
                self.tube('Lock',path,'head',radius,self.hair*self.rng.uniform(.71,1.41),5,tag='locks')
            return
        for j in range(62):
            a0=(j+self.rng.uniform(-.21,.21))*2*pi/62
            front=cos(a0)
            u=np.linspace(0,1,16)
            t0=self.rng.uniform(.49,.83) if j%2==1 else self.rng.uniform(.72,1.)
            ang=a0+.082*np.sin(6*u+3*a0)+.456*u
            xyz,N=scalp(ang,u*t0)
            if front<.33:
                xyz[:2,2]-=.019*k*np.array([1.,.27])
            xyz+=N*k*(.0037+.0063*np.sin(u*pi))[:,None]
            if cut=='curly':
                tangent=np.stack([np.cos(ang),np.sin(ang),ang*0],-1)
                xyz+=k*.0053*np.sin(u[:,None]*13+j)*tangent
            for _ in range(3):xyz[1:-1]=.467*xyz[1:-1]+.2665*(xyz[:-2]+xyz[2:])
            r=np.interp(u,[0,.17,.37,.83,1.],[.0001,.0051,.0081,.0081,.0005])*self.rng.uniform(.71,1.32)*k
            self.tube('Lock',xyz,'head',r,self.hair*self.rng.uniform(.61,1.56),n=6,flatten=1.36,axis=N[0],tag='locks')
            if front>.28:
                for m in [-1,1]:
                    fiber=xyz[:9]+N[:9]*r[:9,None]*.91
                    fiber[:,0]+=m*r[:9]*.57
                    fiber[0]+=k*np.array([m*.0024,.00091,-.004])
                    self.tube('Lock',fiber,'head',np.linspace(.000086,.00068,len(fiber)),self.hair*self.rng.uniform(.91,2.),n=3,tag='stray')
        for j in range(43):
            u=np.linspace(0,1,12)
            a0=j/43*2*pi
            d=np.linspace(.29,1.,len(u))
            xyz,N=scalp(a0+.74*u,d)
            xyz+=N*k*(.004+.009*np.sin(u*pi))[:,None]
            for _ in range(2):xyz[1:-1]=.467*xyz[1:-1]+.2665*(xyz[:-2]+xyz[2:])
            self.tube('Lock',xyz,'head',(.0007+.0061*np.sin(pi*u))*k,self.hair*self.rng.uniform(.71,1.37),n=6,flatten=1.25,axis=N[0],tag='locks')

    def trunk(self,end=.608,ornate=False,tabard=False,collar=True):
        a=self.a;k=self.k
        self.hem=end
        # A fabric tube is tightened at the middle and gathered above the
        # belt. Eight carriers control the shared skirt over the legs.
        cut=self.cut
        cut.ornate=ornate
        width=a.joint('upperarm_l')[0]/.185/k
        stout=np.clip((a.joint('thigh_l')[0]/k-.105)*1.08+.995,.9,1.137)
        n=104;A=np.arange(n)*2*pi/n
        x=-np.sin(A);y=np.cos(A)
        mid=a.joint('pelvis')[2]/k
        belt=mid+.148+cut.waist
        end=min(end,mid-.182)
        neck=a.joint('neck_01')[2]/k
        shoulder=a.joint('upperarm_l')[2]/k
        phase=self.rng.uniform(0,2*pi)
        def lining(z):
            b=self.rig.weight
            j=np.clip((z-mid-.021)/.078,0.,1.)
            m=np.clip((z-(mid+.101))/.061,0.,1.)
            top=np.clip((z-(mid+.166))/.079,0.,1.)
            W=between(b('pelvis'),b('spine_01'),j)
            W=between(W,b('spine_02'),m)
            return between(W,b('spine_03'),top)
        angle=(-A*4/pi)%8.
        cloth=self.rig
        guides=np.vstack([cloth.weight('fold_'+str(j)) for j in range(8)])
        seg=angle.astype(int)
        roles=between(guides[seg],guides[(seg+1)%8],angle-seg)
        # z, width, depth, centre, fold depth
        panels=[(end+.069,.216,.184,.02,.013),(mid-.071,.207,.155,.016,.013),(mid+.006,.201,.138,.019,.013),(belt-.046,.178,.126,.021,.012),(belt-.017,.158,.117,.021,.007),(belt,.157,.114,.021,.003),(belt+.016,.159,.116,.021,.004),(belt+.027,.174,.135,.022,.014),(belt+.023,.187,.147,.022,.014),(belt+.036,.188,.149,.023,.014),(belt+.067,.181,.142,.023,.009),(belt+.113,.192,.141,.025,.007),(shoulder-.125,.201,.139,.025,.008),(shoulder-.061,.203,.133,.021,.006),(shoulder-.006,.211,.119,.017,.005),(shoulder+.037,.232,.089,.009,.005),(neck-.041,.181,.081,.011,.004),(neck-.022,.124,.074,.015,.003),(neck-.018,.081,.071,.019,.003),(neck-.016,.071,.062,.021,.003),(neck-.012,.063,.059,.025,.003),(neck-.003,.062,.058,.025,.003)]
        # Rows at the hem create two contrasting lines and a broad strip.
        bottom=[]
        for z in [end,end+.006,end+.012,end+.016,end+.025,end+.029,end+.047,end+.05,end+.056,end+.059]:
            bottom.append((z,.233+.088*(.603-end),.193+.109*(.603-end),.017,.015))
        for z in np.arange(end+.083,mid-.066,.053):
            f=(z-end)/(mid-end)
            bottom.append((z,.231+.096*(.603-end)*(1-f)-.026*f,.192+.122*(.603-end)*(1-f)-.037*f,.016,.015))
        # Support diagonal strain around the arm and belt with intermediate
        # rings. Keep the hem ledge and the last six neckline rings intact.
        seq=bottom+panels[1:10]
        for p,q in zip(panels[9:16],panels[10:17]):
            count=max(1,round(abs(q[0]-p[0])/.016))
            seq.extend(np.linspace(p,q,count+1)[1:])
        seq+=panels[17:]
        def panel(z,w,d,cy,billow):
            free=np.clip((belt-z)/.294,0.,1.)
            slope=np.clip((z-shoulder-.005)/.052,0.,1.)*np.clip((neck-z)/.068,0.,1.)
            neckband=np.clip((z-neck+.083)/.067,0.,1.)
            pull=np.clip(1.-abs(z-belt)/.118,0.,1.)
            twist=sin((z-mid)*10.+phase)*.044+free*.062*np.sin(3*A+z*10.)
            lift=z-belt
            chest=ease((lift-.019)/.098)*ease((neck-z)/.071)
            ribs=ease((lift-.047)/.089)*ease((shoulder+.02-z)/.187)
            waist=np.exp(-((lift-.012)/.16)**2)
            side=np.sin(A)
            # Folds splay downwards from the belt. Direction changes at
            # each armhole. Soft diagonal ridges gather above the waist.
            sweep=A+.091*np.sin(4*A+phase)+.051*np.cos(3*A-12*z+phase)
            sweep+=.187*chest*np.sin(2*A+4*lift)
            pleats=(.64*np.sin(13*sweep+phase+4*twist)+.32*np.sin(26*sweep-phase+8*twist)
                    +.32*np.sin(7*A+12*twist)+.16*np.sin(22*A+19*z))
            drape=lift+.026*np.sin(2.*A+phase)-.048*cut.slant*side
            diagonal=np.sin(84*drape+.67*np.sin(4*A+7*lift))
            gathered=(.63*diagonal+.42*np.cos(155*drape+1.72*side))*np.exp(-((lift-.104)/.107)**2)
            strain=.63*np.sin(61*(z-.136*abs(side)+.038*np.sin(3*A+phase)))*abs(side)**1.64
            relief=pleats*(1.-.71*chest)+gathered+strain*chest
            rise=.007*np.sin(3*A+phase)+.011*np.sin(6*A+phase+z*2.)
            seam=.0036*np.sin(A+.331)+.0025*np.sin(2*A+phase)
            r=billow*relief
            knee=np.exp(-((z-.543)/.175)**4)*np.maximum(0.,y)
            # The forward knee pushes on the quadrant, not the centre of
            # the skirt. The back hem has to clear a departing heel.
            pull_aside=knee*np.abs(x)**1.6
            trail=ease((.374-z)/.218)*np.maximum(0.,-y)**3
            y0=y*(d*stout*(1.+waist*cut.loose-.10*ribs)+r)+cy+.034*knee+.048*pull_aside-.037*trail
            x0=x*(w*width*(1.+waist*cut.loose-.059*ribs)+r+.008*knee+.048*pull_aside)
            h=z+free*rise+pull*seam-.032*slope*(abs(x)**5)*np.clip((w-.092)/.113,0.,1.)-.045*neckband*np.maximum(0,y)**2
            h+=.008*free*cut.slant*x+.008*waist*side*cut.slant
            if a.gender=='female':
                puff=.024*np.clip(1.-abs(z-shoulder+.121)/.156,0.,1.)*np.maximum(0.,y)
                y0+=puff
            V=k*np.stack([x0,y0,h],-1)
            W=between(lining(z),roles,ease((mid+.049-z)/.221))
            C=(.912+.129*relief+.043*np.sin(13*A+9*z))[:,None]
            return V,W,C
        V,W,C=map(np.stack,zip(*(panel(*row) for row in seq)))
        shade=C*self.dye
        for row in [0,1,4,5,6,7]:
            shade[row]=C[row]*(self.band if ornate or cut.bound else .62*self.dye+.105*self.band)
        shade[[0,1]]=C[[0,1]]*cut.cream*.793
        if ornate:
            shade[[4,7]]=C[[4,7]]*self.lining
            shade[5:7]*=(.52+.57*np.cos(26*A)**2)[None,:,None]
        self.sheet('Homespun',V,W,shade,tag='tunic')
        if collar:
            costume.front(self,V,W,ornate)
        if ornate:
            # From the upper edge of the girdle to the shoulder yoke.
            # Use arc length along the folds so no motif is stretched.
            start=len(bottom)+8
            for j in (8,n-8):
                span=slice(j-2,j+3)
                patch=V[start:-5,span].copy()
                normal=np.stack([x[span],y[span],x[span]*0.],-1)
                patch+=.0034*k*normal
                ww=W[start:-5,span]
                travel=np.linalg.norm(np.diff(patch[:,2],axis=0),axis=1)
                v=np.r_[0.,np.cumsum(travel)]/(.167*k)
                tex=np.stack(np.meshgrid(np.linspace(0.,1.,5),v),-1)
                self.sheet('WovenBands',patch,ww,0xffffff,uv=tex,cyclic=False,tag='clavi')
                for col in (0,-1):
                    self.tube('Brocade',patch[:,col],ww[:,col],.00155*k,self.band,4,tag='clavi')
            edge=V[3:8].copy()
            edge[:,:,1]+=.0024*y
            edge[:,:,0]+=.0024*x
            tex=np.stack(np.meshgrid(np.linspace(8.,0.,n+1),np.linspace(0.,1.,len(edge))),-1)[:,:,::-1]
            self.sheet('WovenBands',edge,W[3:8],0xffffff,uv=tex,tag='hem')
        thread=self.band if ornate or cut.bound else self.dye*.67
        for i in (1,7):
            costume.turned(self,'Brocade',V[i],W[i],.00169,thread*.92,'braid')
        # Side seams track the actual skirt and all eight fold controls.
        for i in (n//4,3*n//4):
            seam=V[1:len(bottom)+4,i].copy()
            seam[:,0]+=.0017*x[i]*k
            self.tube('Brocade',seam,W[1:len(bottom)+4,i],.0019*k,self.dye*.54,4,tag='braid')
        costume.girdle(self,panel,belt,V,W,tabard)

    def sleeves(self,rolled=False):
        a=self.a;rig=self.rig;k=self.k
        n=36;A=np.arange(n)*2*pi/n
        for s,g in LR:
            H=a.joint('hand'+s)
            E=a.joint('lowerarm'+s)
            S=a.joint('upperarm'+s)
            d1=unitrow(H-E);d2=unitrow(E-S)
            normal=unitrow(np.cross(d1,d2))
            phase=self.rng.uniform(-pi,pi)
            def ring(t,r,noise,shift=0.):
                b=rig.weight
                wt=ease((t-.68)/.57)
                shoulder=ease((t-1.69)/.44)
                wrist=ease((.259-t)/.364)
                W=between(b('lowerarm'+s),b('upperarm'+s),wt)
                W=between(W,b('hand'+s),wrist*.42)
                W=between(W,b('clavicle'+s),shoulder)
                center=(H+(E-H)*t if t<1. else E+(S-E)*(t-1.))+shift*k*np.array([0.,0.,1.])
                axis=unitrow(between(-d1,-d2,ease((t-.72)/.466)))
                radial=np.cos(A)[:,None]*normal[None]+np.sin(A)[:,None]*np.cross(axis,normal)
                pinch=exp(-((t-.904)/.245)**2)+.79*exp(-((t-.264)/.171)**2)
                crease=np.sin(51*t+2.1*np.sin(A+phase)+.57*np.sin(3*A-14*t))
                wrinkle=.47*np.cos(7*A+sin(t*6.+phase))+.2*np.sin(14*A+t*8.25)+pinch*.694*crease
                fullness=1.+ease((t-.16)/.213)*(.54*self.cut.loose-.073)
                relief=(r*fullness+noise*wrinkle)*k
                bunch=axis[None]*(noise*.67*np.sin(3*A+phase+14*t))[:,None]*k
                V=center+relief[:,None]*radial+bunch
                return V,np.repeat(W[None],n,axis=0),(.84+.094*wrinkle)[:,None]
            profile=[(-.031,.028,.001),(-.023,.042,.002),(.001,.043,.003),(.023,.044,.003),(.06,.044,.003),(.073,.045,.003),(.111,.046,.004),(.122,.046,.004),(.145,.045,.002)]
            if rolled:profile=[(.42,.043,.002),(.418,.067,.004),(.43,.069,.005),(.46,.074,.003),(.5,.07,.005),(.52,.074,.003),(.555,.07,.005),(.603,.074,.003),(.641,.066,.003)]
            for t in np.linspace(.153 if not rolled else .674,1.81,25):
                width=np.interp(t,[.13,.269,.565,.728,.909,1.024,1.184,1.421,1.61,1.81],[.047,.051,.061,.068,.063,.069,.068,.072,.076,.082])
                profile.append((t,width+.0021*sin(31*t+phase)*min(1.,t),.006))
            profile+=[(1.923,.079,.003),(2.014,.071,.003),(2.093,.058,.002),(2.16,.044,.002),(2.25,.009,.001)]
            V,W,C=map(np.stack,zip(*(ring(*row) for row in profile)))
            tint=self.dye*C
            lining=self.cut.cream
            if rolled:
                tint[:9]=lining*C[:9]
                tint[[3,6]]*=.66
            else:
                tint[:4]=lining*C[:4]
                tint[4:9]=(self.band*.81 if self.cut.ornate else self.dye*.62)*C[4:9]
                tint[[5,7]]*=1.32
            self.sheet('Homespun',V,W,tint,tag='sleeves')
            for i,thread in [(1,lining),(8,self.band if not rolled else lining*.76)]:
                costume.turned(self,'Brocade',V[i],W[i],.0019,thread,'cuff')
            if not rolled and (self.cut.work or self.cut.ornate or self.cut.bound):
                costume.over_sleeve(self,V,W)

    def boots(self,high=.25):
        k=self.k;a=self.a;b=self.rig.weight
        for s,g in LR:
            hip=a.joint('thigh'+s);knee=a.joint('calf'+s);heel=a.joint('foot'+s)
            n=40;A=np.arange(n)*2*pi/n
            x=np.cos(A);y=np.sin(A)
            # Mended soles continue around the heel. Leather upper, welt,
            # inset strips and a wrapped fastening at the top.
            height=high
            def leg(z):
                center=between(heel,knee,(z*k-heel[2])/(knee[2]-heel[2])) if z*k<knee[2] else between(knee,hip,(z*k-knee[2])/(hip[2]-knee[2]))
                W=between(b('calf'+s),b('thigh'+s),ease((z-knee[2]/k+.102)/.186))
                return center,W
            def shoe(z,w,d,forward,rib=0.,lift=0.):
                O,W=leg(max(z,heel[2]/k))
                R=(1.+rib*np.cos(9*A+z*18.))
                X=x*w*(1.+.119*y-.041*np.cos(3*A))+g*.004*y
                H=z+.013*lift*np.maximum(0.,y)**3
                V=np.stack([X*R,d*y*R+forward,H],axis=-1)*k+[O[0],O[1],0.]
                ball=ease((.014+d*y+forward-.124)/.069)
                B=between(b('foot'+s),b('ball'+s),ball)
                weights=between(B,W,ease((z-.049)/.085))
                return V,weights,(.93+.069*x+.05*np.cos(6*A))[:,None]
            profile=[(-.011,.001,.001,.079,0.,0),(-.011,.052,.132,.069,0.,.22),(-.007,.056,.135,.069,0.,.34),(.004,.056,.136,.069,0.,.34),(.007,.054,.135,.069,0.,.56),(.009,.055,.135,.069,.003,.68),(.012,.052,.134,.069,.003,.73),(.023,.052,.133,.068,.012,.87),(.036,.051,.123,.061,.007,.809),(.052,.049,.106,.044,.021,.09),(.068,.047,.076,.022,.019),(.083,.041,.061,.009,.047),(.106,.042,.057,.001,.039)]
            for z in np.arange(.122,height-.024,.015):
                w=.046+.015*ease((z-.14)/.182)+.0025*sin(143.*z)
                profile.append((z,w,w+.006,-.003,.054))
            w=.048+.013*ease((height-.16)/.15)
            profile+=[(height-.022,w,w+.006,-.004,.041),(height-.018,w+.005,w+.007,-.004,.016),(height-.004,w+.005,w+.007,-.004,.021),(height,w+.004,w+.006,-.004,.026),(height,w-.008,w-.006,-.004,.017)]
            V,W,C=map(np.stack,zip(*(shoe(*row) for row in profile)))
            tint=C*self.leather
            tint[:4]*=.336;tint[[5,-2]]*=1.52
            self.sheet('Cobbler',V,W,tint,tag='shoes')
            for idx in (5,-4):
                self.tube('Cobbler',np.concatenate((V[idx],V[idx,:1])),np.concatenate((W[idx],W[idx,:1])),.0018*k,self.leather*1.52,n=5,tag='welt')
            z=np.linspace(height-.084,height-.014,72)
            theta=np.linspace(0.,5*pi,len(z))
            V=[];W=[]
            for t,l in zip(theta,z):
                u,bw=leg(l)
                r=.045+.015*ease((l-.14)/.182)+.004
                V.append(u+k*np.array([r*cos(t),(.006+r)*sin(t)-.004,0]))
                W.append(bw)
            self.tube('Cobbler',np.array(V),np.array(W),.0028*k,self.leather*.61,n=5,tag='welt')
            def hose(z):
                O,W=leg(z)
                width=np.interp(z,[.09,.21,.33,.4,.49,.52,.58,.72,.88],[.033,.041,.056,.063,.054,.055,.064,.078,.082])
                freq=sin(z*56.+g)
                R=width+.003*np.cos(10*A+freq)+.0022*sin(z*89)*np.sin(A+z*29)
                # Taper the hidden return inside the tunic. A full thigh
                # at the upper cut was visible through the side at rest.
                turn=ease((z-end+.012)/.074)
                V=O+k*np.stack([x*R*(1.-.33*turn)-g*.012*turn,
                                y*(R+.006)*(1.-.27*turn)-.021*np.exp(-((z-.413)/.143)**2),
                                .004*np.sin(3*A+32*z)],-1)
                return V,np.repeat(W[None],n,axis=0),(.74+.059*np.cos(10*A+freq))[:,None]
            end=getattr(self,'hem',.593)
            if end+.146>height:
                limit=min(.793,end+.146)
                heights=np.linspace(max(.101,height-.069),limit,max(6,round(42*(limit-height))))
                V,W,C=map(np.stack,zip(*(hose(z) for z in heights)))
                self.sheet('Homespun',V,W,C*self.lining,tag='hose')

    def whiskers(self,size=.52):
        if self.cut.street:
            return street_faces.whiskers(self,size)
        # Project the cheek and chin onto the shape of the individual jaw.
        k=self.k;eye=self.a.eye[0].copy();eye[0]=0.
        O=eye-k*np.array([0.,.055,.083])
        n=77;t=np.linspace(-1.91,1.91,n)
        x=np.sin(t);y=np.cos(t)
        radial=np.stack([x,y,x*0],-1)
        u=np.linspace(0,1,14)[:,None]
        z0=np.interp(abs(t),[0,.47,.654,.94,1.22,1.69,1.91], [.004,-.004,.005,.021,.033,.06,.037])
        z1=-.041+.032*(1.-np.maximum(0.,y))**.35
        z0+=np.minimum(1.,(abs(t)/1.73)**4)*.012
        z1+=.048*np.maximum(0.,(abs(t)-1.01)/.9)**1.4
        z=between(z1[:,None],z0[:,None],u)[:,:,0]
        depth=(.061+.015*y+.003*np.sin(21*t+2*u))
        root=O+k*(z[:,:,None]*[0.,0.,1.]+radial*depth[:,:,None])
        U=O+k*(z[:,:,None]*[0.,0.,1.]+radial*.142)
        hit=self.cast(U,-radial)
        base=U-radial*hit.clip(0.,.14*k)[:,:,None]
        base=np.where((hit<.108*k)[:,:,None],base,root)
        base[:,:,2]-=k*(.048*size*(.53+.47*y)*(1-u)**3)
        base[:,:,1]+=k*.005*size*(1.-u)**2
        base+=radial*k*((.0012+.005*size+.0017*np.sin(t*38.+u*9.))*np.clip((1.05-u)*4.,0,1))[:,:,None]
        for _ in range(3):
            base[:,1:-1]=.48*base[:,1:-1]+.26*(base[:,2:]+base[:,:-2])
            base[1:-1]=.61*base[1:-1]+.195*(base[2:]+base[:-2])
        center=O+k*np.array([0.,-.028,-.021-.026*size])
        base[:,[0,-1],:]+=k*np.array([[.012,.005,0.],[-.012,.005,0.]])
        V=np.concatenate((np.tile(center,(1,n,1))+.00004*radial,base),axis=0)
        self.sheet('Lock',V,'head',self.hair*.63,flip=True,cyclic=False,tag='beard')
        for j in range(n-1,0,-1):
            line=V[1:,j].copy()
            end=11+(j%3)
            l=np.linspace(0.,pi,14)
            line+=k*radial[j]*.0027
            line[0,2]-=k*self.rng.uniform(.002,.007)*size
            line[:,0]+=.0021*k*np.sin(2*l+j*.21)
            r=self.rng.uniform(.0032,.0051)*np.power(np.maximum(.05,np.sin(l)),.61)*k
            self.tube('Lock',line[:end+1],'head',r[:end+1],self.hair*self.rng.uniform(.62,1.42),5,tag='beard')
        for g in [-1,1]:
            for j in range(11):
                u=np.linspace(.0,1.,13)
                # Shorter hairs at the centre. Sweep the tips outside the
                # mouth instead of covering the lip corners when he smiles.
                x=.00124+j*.00051+u*(.0253-.00017*j+.00093*np.sin(1.81*j))
                z=-.0538-.0047*u-.0092*u*u-.00067*j+.00089*np.sin(j+7*u)
                v=eye+k*np.stack([g*x,u*0.,z],-1)
                v[:,1]=eye[1]+k*.069
                v[:,1]-=self.cast(v,[0.,-1.,0.])
                v[:,1]+=k*(.00075+.0018*np.sin(pi*u)+.00026*j)
                for _ in range(2):v[1:-1]=.52*v[1:-1]+.24*(v[:-2]+v[2:])
                self.tube('Lock',v,'head',k*(.00021+.00126*np.sin(pi*u)**.61),self.hair*self.rng.uniform(.74,1.33),n=5,tag='moust')

    def hat(self,shade=0x8c5443,style='felt'):
        k=self.k;a=self.a
        n=74;t=np.arange(n)*2*pi/n
        O=a.eye[0].copy();O[0]=0;O[1]-=.08*k
        rows=[(.006,.081,.09),(.006,.093,.112),(.012,.096,.115),(.029,.098,.115),(.034,.095,.115),(.032,.093,.111),(.057,.091,.108),(.079,.089,.101),(.104,.078,.084),(.12,.056,.059),(.128,.031,.034),(.133,.001,.001)]
        if style=='linen':
            rows=[(.012,.081,.092),(.012,.101,.123),(.018,.109,.125),(.041,.108,.124),(.046,.102,.118),(.044,.098,.116),(.061,.104,.121),(.079,.098,.121),(.097,.093,.114),(.115,.083,.099),(.139,.066,.084),(.143,.048,.06),(.145,.001,.001)]
        def ring(z,w,d):
            f=ease(z/.128)
            P=.002*np.cos(9*t+31*z)*f+.0032*np.sin(t-.1+z*40.)
            V=O+k*np.stack([-(w*1.055+P)*np.sin(t)-.009*f,(d*1.044+P)*np.cos(t)+(.003 if style=='felt' else -.002)-.005*f,z+.013*f+(.025*np.cos(t)+.013*np.sin(t))*(1-f)+P*.42],axis=-1)
            return V
        V=np.stack([ring(*row) for row in rows])
        self.sheet('Homespun',V,'head',shade,tag='cap')
        for i in [1,3,5]:
            self.tube('Brocade',np.vstack([V[i],V[i,:1]]),'head',k*.0023,self.band,5,tag='cap')
        if style=='linen':
            for j in range(4):
                t=np.linspace(.281+1.8*j,2*pi+.91+j*1.8,72)
                h=.052+.018*j+.011*np.sin(t+.702*j)+.008*np.sin(t*2+1.51*j)+.011*np.cos(t-pi*.5)
                path=O+k*np.stack([-.101*np.sin(t)-.007*j/4.,.12*np.cos(t),h],axis=-1)
                self.tube('Homespun',path,'head',.014*k,color(shade)*(.965+sin(3*j)*.13),7,1.24,axis=[0.,0.,1.],tag='wrap')
    def veil(self,shade=0xd2b28a,trim=0x935139,tail=.5,rich=False):
        # Half-arch of cloth fitted over the hair. The sides are gathered
        # just ahead of the collar, the lower part drops onto the shoulders.
        a=self.a;k=self.k;b=self.rig.weight;shade=color(shade);trim=color(trim)
        O=a.eye[0].copy();O[0]=0;O[1]-=.076*k
        n=85
        f=np.linspace(-1.,1.,n)
        s=np.sign(f);r=np.abs(f)
        def hood(t):
            # A cross-section from the shoulder under the ear to crown and
            # down the other side. The far edge of the hood closes behind.
            s0=np.interp(t,[0,.12,.32,.54,.72,.83,.91,1.],[1.,1.07,1.147,1.155,1.,.872,.672,.064])
            width=np.interp(r,[0,.085,.15,.224,.27,.34,.437,.495,.558,.64,.73,.84,.933,1.],[0,.044,.069,.079,.083,.088,.086,.086,.081,.078,.072,.053,.025,-.017])
            high=np.interp(r,[0,.089,.15,.23,.28,.348,.442,.51,.63,.752,.84,.931,1.],[.079,.064,.041,.013,-.021,-.059,-.103,-.126,-.143,-.165,-.191,-.218,-.246])
            fall=np.clip((r-.425)/.279,0.,1.)
            swelling=sin(t*pi)
            width+=fall*(.101*swelling**1.4+.034*t)
            high+=np.clip(1.-r*3.,0.,1.)*(.066*sin(pi*t)+.003)
            high-=fall*(tail*(.017+.072*t)*np.maximum(0.,np.cos(4.*t)))
            high-=.099*fall*swelling**2
            high-=ease((t-.7)/.33)*.145*(1.-np.clip(1.9*r,0.,1.))
            high-=np.clip(t-.42,0.,1.)*.077*(1.-np.clip(2.*r,0.,1.))
            y=np.interp(r,[0,.17,.29,.382,.56,.74,1.],[.111,.098,.071,.069,.059,.089,.144])
            y=y*(1.-t)+t*(-.129-.018*fall)-.028*swelling
            if self.cut.street:
                # Open the front of the veil around the temples. The
                # crown stays outside the hair after the setback.
                reveal={'Dyer':.027,'Seller':.017,'Widow':.006,
                        'Ceramist':.038,'Cloth':.023,'Spinner':.014}.get(self.name,.018)
                opening=ease((.391-r)/.263)*(1.-ease(t/.49))
                y-=opening*(reveal+.009*self.cut.slant*np.sin(f*7.))
                y-=ease((r-.46)/.171)*(1.-ease(t/.27))*.022
                width+=opening*.007*np.sin(r*9.)
            y+=np.clip((r-.56)/.34,0.,1.)*.03*np.cos(t*2*pi)
            p=.0079*np.sin(24.*t+13*r-.26*s)+.0035*np.sin(49*t+29*r)
            width=width*s0+p*(.22+.67*r)
            high+=p*(.42+r)
            # Press upper hood outside a fitted elliptical crown.
            arc=np.sqrt(np.clip(1.-(width/.102)**2-((y+.001)/.128)**2,0.,1.))
            high=np.where((r<.31)&(t<.83)&(high>.005),np.maximum(high,.144*arc+.001),high)
            y+=.019*fall*(1.-t)
            y-=.019*fall*t
            X=width*s
            row=O+k*np.stack([X,y,high],-1)
            weight=between(b('head'),b('spine_03'),np.clip((r-.286)/.363,0,1))
            weight=between(weight,b('neck_01'),np.clip(1.-abs(r-.441)*6,0.,1.)*.52)
            tone=.822+.083*np.sin(24*t+11*r)+.116*np.cos(13.*r+37*t)+.062*np.sin(31*r-14*t)
            return row,weight,tone[:,None]*shade
        cols=[0.,.014,.029,.046,.061,.078]+list(np.linspace(.097,1.,35))
        V,W,C=map(np.stack,zip(*(hood(t) for t in cols)))
        for _ in range(4):
            V[:,1:-1]=.6*V[:,1:-1]+.2*(V[:,2:]+V[:,:-2])
            V[1:-1]=.61*V[1:-1]+.195*(V[2:]+V[:-2])
        C[[1,3]]=trim
        self.sheet('Homespun',V,W,C,cyclic=False,flip=True,tag='veil')
        margin=6 if self.cut.street else 15
        for i in [0,2,5]:
            self.tube('Brocade',V[i,margin:-margin],W[i,margin:-margin],k*.0019,trim,n=5,tag='veil')
        # Fold under at the back of the neck.
        v=np.linspace(-1.,1.,36)
        z=np.linspace(-.229,-.059,11)[:,None]
        X=v*(.099-.402*(z+.092))
        Y=-.124-.013*(.6+np.cos(pi*v))+.033*v*v+z*0
        points=O+k*np.stack([X,Y,z-.018*np.cos(v*5.)],-1)
        ww=between(b('spine_03'),b('head'),np.clip((z+.182)/.126,0,1))
        self.sheet('Homespun',points,ww,shade,cyclic=False,flip=True,tag='veil')
        # Broad crossed scarf under the chin.
        u=np.linspace(-1.,1.,46)
        w=np.linspace(0.,1.,12)[:,None]
        X=.138*u*(1.+.457*w)
        Z=-.117-.143*w+.026*u-.038*np.cos(u*2.4+w*1.1)-.057*np.abs(u)**2
        Y=.04+.103*np.cos(1.83*u)+.025*w+.009*np.sin(17*w-5*u)
        if self.cut.street:
            # Wrap the scarf ends around the neck. Fold behind the hood
            # once at each side, clear of the crossed piping in front.
            turn=2.24*u
            tuck=ease((np.abs(u)-.568)/.366)
            X=.095*np.sin(turn)*(1.+.532*w)
            X*=1.-.142*ease((np.abs(u)-.454)/.236)*(1.-ease(w/.361))-.37*tuck
            Z=-.119-.129*w+.019*u-.028*np.cos(u*2.4+w*1.1)-.031*np.abs(u)**2
            Z+=.006*np.sin(5.*u+3.6*w+self.cut.phase)-.061*tuck
            Y=.071+.087*np.cos(turn)+.031*w+.006*np.sin(15*w-5*u)
            Y+=.007*np.sin(9.1*w+.36*u+self.cut.phase)-.057*tuck
        points=O+k*np.stack([X,Y,Z],-1)
        ww=between(b('neck_01'),b('spine_03'),np.clip(.38+1.*w,0,1))
        self.sheet('Homespun',points,ww,shade*.944,cyclic=False,tag='veil')
        if self.cut.street:
            # A folded return across the shoulder, continuous with the
            # upper scarf edge. Ends turn down inside the visible cloth.
            anchor=a.joint('neck_01')+k*np.stack([
                .043*np.sin(turn),.043*np.cos(turn),-.014-.013*np.cos(turn)],-1)
            t=np.linspace(0.,1.,7)[:,None]
            inner=between(points[0],anchor,t)
            inner[:,:,2]-=k*(.008+.005*np.sin(6.*u+self.cut.phase))*np.sin(pi*t)
            inside=between(ww[0],b('spine_03'),t*.68)
            lining=(.76*shade+.124*trim)*(.93-.44*t)[:,:,None]
            self.sheet('Homespun',inner,inside,lining,cyclic=False,tag='lining')
        for i in (0,-1):
            self.tube('Brocade',points[i],ww[i,0],.0027*k,trim,5,tag='veil')
        if rich:
            # Little bronze and glass pin.
            P=points[5,31]
            if self.cut.street:
                n=normals(points.reshape(-1,3),self.buffers[self.pieces['veil'][5]][4])
                normal=n[5*46+31]
                if normal[1]<0.:normal=-normal
                costume.brooch(self,P+.015*k*normal,ww[5,0],normal)
            else:
                self.bead('CopperThin',P,b('spine_03'),k*np.array([.028,.008,.028]),0xd6a864,n=16,m=9,tag='pin')
                self.bead('Iris',P+k*np.array([0.,.007,0.]),b('spine_03'),k*np.array([.014,.004,.014]),0x066167,n=14,m=8,tag='pin')
    def mantle(self,shade=0x744039,length=.851,full=False):
        a=self.a;k=self.k;neck=a.joint('neck_01')[2]/k;b=self.rig.weight
        u=np.linspace(-1.,1.,72)
        def row(v):
            spread=.555 if full else .635
            t=pi+u*pi*(1.-spread*ease((v-.066)/.362))
            open0=ease(v/.22)
            radius=.073+.247*open0+v*.039
            depth=.071+.104*open0+.078*v
            r=(.009*np.sin(15*t+v*4.)+.005*np.sin(t*31.-3.*v))*(.3+.7*open0)
            X=-(radius+r)*np.sin(t)
            Y=.026+(depth+r)*np.cos(t)-.134*ease((v-.27)/.624)+.015*np.sin(9*u-6*v)*v
            Z=neck+.029-.079*open0-ease((v-.166)/.834)*(length-.03)-.032*np.abs(np.sin(t))**3*open0+.014*np.sin(3.*t+.72)*v-.047*np.cos(t)*ease((.414-v)/.33)
            Z-=.058*ease((v-.147)/.157)
            Z-=.053*ease((v-.213)/.143)*np.abs(np.sin(t))**3
            c=.786+.107*np.sin(15*t+v*4.)+.04*np.cos(7*t+3*v)
            P=k*np.stack([X,Y,Z],-1)
            W=between(b('spine_03'),b('pelvis'),ease((v*length-.204)/.302))
            W=between(W,b('fold_4'),.842*ease((v*length-.381)/.401))
            return P,np.repeat(W[None],len(u),axis=0),c[:,None]*color(shade)
        V,W,C=map(np.stack,zip(*(row(v) for v in [0.,.005,.013,.021]+list(np.linspace(.033,.957,27))+[.971,.975,.987,.998,1.])))
        for _ in range(2):V[1:-1]=.61*V[1:-1]+.195*(V[2:]+V[:-2])
        C[[1,-2,-4]]=self.band
        self.sheet('Homespun',V,W,C,cyclic=False,flip=True,tag='mantle')
        if self.cut.street:
            # Fold the upper opening back against the neck, with a narrow
            # band of the mantle lining visible across the shoulders.
            rim=V[0].copy()
            inner=rim.copy()
            inner[:,:2]*=.54
            inner[:,2]-=.035*k
            self.sheet('Homespun',np.stack([inner,rim,V[1]]),
                       np.stack([W[0],W[0],W[1]]),color(shade)*.71,
                       cyclic=False,flip=True,tag='mantle')
            self.tube('Brocade',rim,W[0],.0021*k,self.band*.83,n=5,tag='mantle')
        for j in [0,-1]:self.tube('Brocade',V[:,j],W[:,j],.004*k,self.band,n=6,tag='mantle')
        if self.cut.street:
            costume.brooch(self,V[7,0]+[0.,.009*k,0.],W[7,0],unitrow(np.array([-.14,1.,.33])))
        else:
            self.bead('CopperThin',V[7,0],W[7,0],k*np.array([.023,.011,.023]),self.band,n=16,m=8,tag='mantle')
