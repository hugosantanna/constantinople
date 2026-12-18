"""Skin, wool and leather surfaces for the close figures.
Overgarments, loops and stitching follow the same skin weights.
"""
from tailor import *
from finishes import writeimage,norm,noise

@lru_cache(None)
def swatches():
    n=1024
    rnd=np.random.default_rng(1150683)
    v,u=np.mgrid[0:n,0:n].astype('f')/n
    tuft=.413*noise(n,8,rnd)+.225*noise(n,16,rnd)+.213*noise(n,64,rnd)
    strand=.157*noise(n,256,rnd)+rnd.standard_normal((n,n),dtype='f')*.171
    thread=np.sin(tau*(u*159+v*52)+tuft*.54)*np.sign(np.sin(tau*(v*53-u*17)+tuft*.78))
    knot=np.sin(tau*v*211+tuft)*.412+.6*thread
    f=np.clip(189.+tuft*14.+strand*23.+knot*19.,90.,251.)
    writeimage(TEXTURES/'MadderWool_C.png',np.dstack((f*1.023,f*.999,f+tuft*11.)))
    writeimage(TEXTURES/'MadderWool_N.png',norm(.49*knot+tuft*.51+strand*.71,.328))
    writeimage(TEXTURES/'MadderWool_M.png',np.dstack((.957+knot*.044,.838+tuft*.117+knot*.046,.0*f))*255.)
    finish('MadderWool',0xffffff,.939,1.,colorMap='MadderWool_C',normalMap='MadderWool_N',
        armMap='MadderWool_M',both=True,person=True,nap=True)
    # Aperiodic pores, shallow sags and two directions of fine furrows.
    # The UV charts for the public domain anatomical model map the whole
    # body. The close surface in the shader is repeated independently.
    grit=rnd.standard_normal((n,n),dtype='f')
    pores=(.29*noise(n,128,rnd)+.16*noise(n,256,rnd)+.264*grit)
    relief=np.clip((pores-.33)*2.6,0.,1.)**1.69
    transverse=np.cos(tau*(u*77+v*63)+tuft*5.)-.721*np.cos(tau*(u*97-v*51)+tuft*2.)
    height=-.454*relief+.09*transverse+.207*tuft+.144*grit
    writeimage(TEXTURES/'Visage_N.png',norm(height,.32))
    writeimage(TEXTURES/'Visage_M.png',np.dstack((.98-.15*relief,.641+tuft*.107+.081*grit,.49+.113*tuft-.268*relief+.043*transverse))*255.)

def fitted(o):
    # Ray-trace ambient contact at the hood, eyes, beard and cuffs. Very
    # short ranges keep moving palms and the workbench independent.
    swatches()
    from sight import rtcore_scene,TriangleMesh
    scene=rtcore_scene.EmbreeScene()
    keep=[]
    rng=np.random.default_rng(seedfor(o.name+'lids'))
    for mat,V,W,T,F,C,N in o.buffers:
        if mat in ('Homespun','Lock','Brocade','MadderWool',o.skin):
            keep.append(TriangleMesh(scene,V.astype('f'),F.astype('i')))
    for ix,(mat,V,W,T,F,C,N) in enumerate(o.buffers):
        if mat not in (o.skin,'Homespun','Cobbler','Brocade','MadderWool'):continue
        if len(V)<84:continue
        ao=np.empty(len(V),'f')
        count=27 if mat==o.skin else 17
        for i in range(0,len(V),6400):
            p=V[i:i+6400];n=N[i:i+6400]
            rr=unitrow(rng.normal(size=(len(n),count,3)))
            d=unitrow(rr+n[:,None,:]).astype('f').reshape(-1,3)
            origins=np.repeat(p+n*.00113,count,axis=0).astype('f')
            hit=scene.run(origins,d,output=True)
            depth=hit['tfar'].reshape(-1,count)
            occ=np.where(hit['geomID'].reshape(-1,count)>=0,np.exp(-np.minimum(2.,np.abs(depth))*(56 if mat==o.skin else 36)),0)
            ao[i:i+len(n)]=(1.-occ.mean(1)*(.71 if mat==o.skin else .661))
        col=C.copy()*ao[:,None]
        if mat==o.skin:
            # Temperature changes account for circulation beneath the surface.
            # Reddish cheek and ear, cooler under-eye and a muted lip border.
            eye=o.a.eye[0]
            z=(V[:,2]-eye[2])/o.k
            x=np.abs(V[:,0]/o.k)
            side=np.clip((V[:,1]-eye[1]+.057)/.048,.0,1.)
            def patch(mx,mz,w,h):
                return np.exp(-((x-mx)/w)**2-((z-mz)/h)**2)*side
            cheek=patch(.046,-.028,.024,.018)
            lip=patch(0.,-.064,.025,.009)
            eyezone=patch(.031,-.011,.016,.008)
            nose=patch(.006,-.031,.014,.011)
            tint=1.-np.minimum(.46,cheek*.196+eyezone*.202+lip*.197+nose*.161)
            col[:,1]*=tint
            col[:,2]*=tint**.723
            col[:,0]*=1.-eyezone*.129
            col*=.937-.039*abs(o.a.height-1.65)
        if mat=='Homespun':
            # Handle wear around wrists and boot height, asymmetric dust
            # on the working sleeves of the dough maker.
            splash=np.clip((.47-V[:,2])/.246,0,1)
            warp=(.48+.23*np.sin(V[:,2]*76+V[:,0]*84)+.16*np.cos(V[:,1]*58.+V[:,0]*111.))
            col=between(col,np.array([.129,.099,.041]),splash*warp*.571)
            if o.name=='Kneader':
                zone=np.clip((np.abs(V[:,0])-.327)*4.7,0,1)*warp
                col=between(col,np.array([.67,.59,.477]),zone*.271)
        o.buffers[ix]=(mat,V,W,T,F,col,N)
    surfaces[o.skin].update(face=True,rough=.847)
    surfaces['Iris'].update(rough=.18,color=[1.,.971,.94])

def tailor_cloak(o):
    # A small fan of weighted gores. Each tracks its own region of the
    # lower hem during a stride. The upper yoke is held at the shoulders.
    o.buffers=[b for i,b in enumerate(o.buffers) if i not in set(o.pieces['mantle'])]
    o.pieces['mantle']=[]
    rig=o.rig;b=rig.weight
    for j in range(5):
        key='gore_'+str(j)
        i=rig.b[key]
        rig.H[i]=rig.a.joint('pelvis')+np.array([.131*(j-2),-.143,.119])*o.k
        rig.P[i]=rig.b['pelvis']
        rig.offsets[i]=rig.H[i]-rig.H[rig.P[i]]
    # Resolved directly on the cloth, so neither slot uses a floating trim.
    h=68;w=113
    u=np.linspace(-1.,1.,w)[None,:]
    v=np.linspace(0.,1.,h)[:,None]
    neck=o.a.joint('neck_01')[2]/o.k
    sweep=ease((v-.009)/.144)
    q=pi+u*pi*(1.-.646*ease((v-.041)/.279))
    stretch=.083+(.314-.083)*sweep+.053*v+.031*np.exp(-((v-.286)/.163)**2)
    g0=15.53*u+2.11*v+.78*np.sin(7.*v+3.44*u)
    pleat=np.sin(g0)*.0247+np.sin(34.*u+3.1*v)*.0084+np.sin(51.*u-5.73*v)*.005
    crease=np.sin(41.*v-6.4*u+.721*np.sin(9.*u))*.0115*np.exp(-((v-.252)/.191)**2)
    pinch=np.exp(-((u+.61)/.17)**2-((v-.521)/.19)**2)
    roll=(pleat*(.34+.66*v)+crease-.025*pinch)*sweep
    X=-(stretch+roll)*np.sin(q)
    Y=.024+(.076+.117*sweep+.071*v+roll)*np.cos(q)-.097*ease((v-.283)/.421)+.008*np.sin(8.*u+1.8*v)*v
    # Keep the elbow free as it swings back during the faster third of
    # the stride. Leave the opening in front for the reaching arm.
    Y-=.044*np.exp(-((v-.381)/.204)**2)*np.sin(q)**2*sweep
    # Top of the shoulder tightens at the collarbone, with a heavy hem at
    # the bottom and a slight draw upwards at the strap.
    Z=neck+.037-.079*sweep-.898*v**1.189-.008*np.abs(np.sin(q))**3*sweep
    Z+=.0161*np.sin(14.*u+1.14)*v+.011*np.sin(27.*u+v)*v-.041*np.cos(q)*np.exp(-v*11.)
    Z+=.024*pinch+.028*np.exp(-((u-.644)/.153)**2-v*7.)
    # Lay the upper cape over the outer edge of the indigo sleeve.
    Z+=.042*np.abs(np.sin(q))**3*np.exp(-((v-.153)/.062)**2)
    V=np.stack([X,Y,Z],-1)*o.k
    for _ in range(2):
        V[1:-1]=.55*V[1:-1]+.225*(V[:-2]+V[2:])
        V[:,1:-1]=.69*V[:,1:-1]+.155*(V[:,:-2]+V[:,2:])
    base=between(b('spine_03'),b('pelvis'),ease((v-.161)/.38))
    warp=np.linspace(0.,4.,w)
    fan=sum(b('gore_'+str(j))*np.clip(1.-abs(warp-j),0,1)[:,None] for j in range(5))
    W=between(base,fan,ease((v-.376)/.448))
    beam=1.+.153*np.sin(g0)+.053*np.sin(37.*u-4.*v)+.073*np.cos(25.*v+3.1*u)
    thread=beam[...,None]*color(0x974835)
    clip01=(.47+.281*np.sin(14.*u+2.2*v)+.141*np.cos(38.*v-18.*u))
    thread=between(thread,color(0x945b3b),clip01*ease((v-.778)/.202))
    thread[[-2,-5]]*=.471
    thread[1]=color(0xb48e59)
    o.sheet('MadderWool',V,W,thread,scale=.357,cyclic=False,flip=True,tag='mantle')
    idx=o.pieces['mantle'][0]
    normals=o.buffers[idx][-1].reshape(V.shape)
    def at(yy,xx):
        yy,xx=np.broadcast_arrays(yy,xx)
        fy=np.clip(yy*(h-1),0,h-1.001);fx=np.clip((xx+1)*.5*(w-1),0,w-1.001)
        a=fy.astype('i');c=fx.astype('i')
        def pick(arr):
            return between(between(arr[a,c],arr[a,c+1],fx-c),between(arr[a+1,c],arr[a+1,c+1],fx-c),fy-a)
        return pick(V),pick(W),unitrow(pick(normals))
    # Tablet-woven guard at the hem with two separate lengths of piping.
    for j in (0,-1):
        o.tube('MadderWool',V[:,j],W[:,j],.0036,0x794531,n=5,tag='mantle')
    for i in [-2,-4]:
        o.tube('Brocade',V[i]+.0027*normals[i],W[i],.00192,0xd3a469,n=5,tag='guard')
    a,b,c=at(np.linspace(.943,.981,4)[:,None],u)
    uv=np.stack(np.broadcast_arrays(np.linspace(0.,1.,len(a))[:,None],u*3.73),-1)
    o.sheet('WovenBands',a+.0033*c,b,0xc9a37a,flip=True,cyclic=False,uv=uv,tag='hem')
    # The hood and the sling share a parametrisation of the upper back.
    # Match the displacement at their crossing even when the pelvis turns.
    def fall(x):
        return .181+.161*np.cos(2.84*x)**2+.011*np.sin(6.4*x)
    def fold(x,y):
        t=(y-.04)/(fall(x)-.04)
        r=np.clip(1.-(x/.553)**2,0.,1.)
        fat=.025+.047*np.sin(pi*t)+.016*np.sin(18.*t+2.*x)+.004*np.sin(11*t+11*x)
        return (.008+fat*r)*ease(t/.23)*ease((1.12-t)/.14)*ease((.558-np.abs(x))/.083)
    s=np.linspace(-.552,.552,89)[None,:];t=np.linspace(0.,1.,39)[:,None]
    depth=.04+t*(fall(s)-.04)
    P,weights,N=at(depth,s)
    d=fold(s,depth)
    P[:,:,1]-=d
    P[:,:,2]+=.015*np.sin(14.*t+2.*s)*np.sin(t*pi)*np.cos(2.84*s)**2
    C=(.91+.119*np.sin(17.*t+2*s)+.045*np.cos(27.*s+2.*t)+.028*np.sin(11.*s-34.*t))[...,None]*color(0x88412e)
    o.sheet('MadderWool',P,weights,C,flip=True,cyclic=False,scale=.344,tag='cowl')
    for j,r,tint in [(-1,.006,0x592a21),(-3,.003,0x673123)]:
        o.tube('MadderWool',P[j],weights[j],r,tint,n=7,tag='cowl')
    o.tube('Brocade',P[-1]+[0.,-.005,0.],weights[-1],.00167,0xd0a163,n=5,tag='cowl')
    # A belt has greater bending stiffness than the folds of the linen.
    # Drape it over the ridges. Fill the valleys without cutting through.
    s=np.linspace(0.,1.,125)[:,None];q=np.linspace(-1.,1.,9)[None,:]
    lat=.501-1.114*s+.064*np.sin(pi*s)
    y=.145+.45*s+.0145*q
    x=lat+.051*q
    P,weights,N=at(y,x)
    skin=P[:,:,1]-fold(x,y)
    ceiling=skin-.012-.029*ease((s-.752)/.248)
    contact=ceiling.copy()
    for k in range(188):
        contact[1:-1]=np.minimum(ceiling[1:-1],.5*(contact[:-2]+contact[2:])+.000118)
        contact[:,1:-1]=np.minimum(ceiling[:,1:-1],.5*(contact[:,:-2]+contact[:,2:])+.00015)
    P[:,:,1]=contact-.002*(1.-q**2)
    for k in range(32):
        P[1:-1,:,::2]=.48*P[1:-1,:,::2]+.26*(P[:-2,:,::2]+P[2:,:,::2])
    o.sheet('Cobbler',P,weights,0x84462c,flip=True,cyclic=False,tag='sling')
    o.sheet('Cobbler',P+[0.,.0039,0.],weights,0x43281d,cyclic=False,tag='sling')
    for j in [0,-1]:
        o.tube('Cobbler',P[:,j],weights[:,j],.00265,0xa6764a,n=6,tag='sling')
    for j in [1,-2]:
        for i in range(3,len(s)-2,2):
            a=P[i:i+2,j]+[0.,-.0027,0.]
            o.tube('Brocade',a,weights[i:i+2,j],.00091,0xc39b68,n=4,tag='sling')
    tie=weights[-1,4]
    # A broad bronze slide sits clear of the woven cloak.
    for i,j,a,b in [(88,0,99,0),(88,-1,99,-1),(88,0,88,-1),(99,0,99,-1),(94,0,94,4)]:
        path=np.linspace(P[i,j],P[a,b],6)+[0.,-.004,0.]
        o.tube('CopperThin',path,np.linspace(weights[i,j],weights[a,b],6),.0033,0xd4af6a,n=7,tag='sling')
    return P[-1,4],tie
def garment(p,t,run=False,idle=False):
    # Secondary motion has a delayed phase and a small lateral component.
    # Blend back into the drafted pose for two-handed actions.
    for j in range(5):
        key='gore_'+str(j)
        if key not in p.rig.b:continue
        u=tau*t
        side=(j-2)*.5
        if idle:
            lift=-1.7-.584*sin(u+side*1.528)
            yaw=.331*sin(2.*u+side*1.375)
            cross=.51*sin(3.*u+side)
        else:
            fall=cos(u-.596+.81*side)
            lift=(-24. if run else -9.3)-(8.2 if run else 3.86)*cos(2.*u-.718+side*.894)
            lift-=(14.7 if run else 10.7)*side*fall
            yaw=4.78*sin(u-.617+side*1.31)
            cross=(4.45 if run else 2.67)*sin(u-.585+side)
        p.bone(key,angle(lift,'X')@angle(yaw)@angle(cross,'Y'))
    return p
