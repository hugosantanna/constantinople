"""The working end of the Mese, after the night air and a little rain.
D/E interpretation. Wetting, carts and repair are devices for legibility.
Coordinates follow street.py. Sun and reflections come from the runtime.
"""
from mason import *
from finishes import writeimage,clone,noise,norm
from street import streetFrame,MILION,ANGLE
from avenue import shop_runs,piers,WALK
from bread import LOT
import cv2

def columns():
    for side,west,shops in shop_runs():
        marks=piers(shops)
        for i,m in enumerate(marks):
            yield (-side*m,side*WALK,.455 if west else .557,i>0 and i%3==1)

def clip(a):return np.minimum(1.,np.maximum(0.,a))
def smooth(a):
    a=clip(a)
    return a*a*(3.-2.*a)
def field(shape,key,grid):
    rng=np.random.default_rng(seedfor(key))
    result=np.zeros(shape,'f')
    for units,amount in grid:
        v=rng.standard_normal((max(2,round(shape[0]/units)),max(2,round(shape[1]/units))),dtype='f')
        result+=amount*cv2.resize(v,shape[::-1],interpolation=cv2.INTER_CUBIC)
    return result
def runoff():
    # UV1 follows the boulevard, with a single consultation of this table
    # in the surface shader. Red = light reflected by the mineral when damp.
    # Green = roughness factor. Blue = silt, ochre and olive deposits.
    W,H=4096,1024
    path=TEXTURES/'MeseDrainage03.png'
    if path.exists():return
    x=np.linspace(-96.2,-10.8,W,dtype='f')[None,:]
    y=np.linspace(-9.65,9.65,H,dtype='f')[:,None]
    s=(H,W)
    stones=field(s,'Spill',[(210,.4),(77,.41),(30,.3),(12,.161),(4,.102),(1,.07)])
    patches=field(s,'Sump',[(124,.56),(62,.27),(27,.225),(13,.196),(6,.151),(2,.097),(1,.074)])
    grit=field(s,'Mineral',[(176,.47),(47,.47),(10,.25),(3,.19),(1,.2)])
    edge=np.abs(y)
    groove=smooth(1.-np.abs(edge-5.136+grit*.026)/.359)
    wet=smooth(.122+patches*.606+stones*.204)+groove*.62
    ochre=.19+grit*.174+groove*.487+smooth((edge-8.329)*.877)*.47
    worn=np.zeros_like(grit)
    # Only short runs of the paving have a common track width.
    for centre,l,r in [(-2.179,-94,-60),(1.039,-86,-49),(-.791,-62,-34),(-1.804,-34,-11),(2.211,-43,-18)]:
        t=centre+.127*np.sin(.568*x+centre)+grit*.022+.29*np.cos(.219*x)
        span=smooth(np.minimum(x-l,r-x)*.371)
        for side in (-1.,1.):
            worn+=span*.364*np.exp(-((y-t-side*.76)/(.105+.025*stones))**2)
    for u,v,r,drain in columns():
        sub=slice(max(0,round((u+96.2-3.24)*W/85.4)),min(W,round((u+96.2+3.24)*W/85.4)))
        side=1. if v>0. else -1.
        xx=x[:,sub]-u;yy=y-v
        q=np.maximum(np.abs(xx),np.abs(yy))
        a=smooth((r+1.04-q+.23*stones[:,sub])/1.024)
        wet[:,sub]+=.49*a
        ochre[:,sub]+=.601*a
        if drain:
            # Each open-ended spout projects out and 266 mm to one side.
            h=np.sqrt(((xx-.266*side)/1.01)**2+((yy+side*1.424)/1.558)**2)
            wet[:,sub]+=(1.5-h+.197*stones[:,sub]).clip(0,1.24)
            ochre[:,sub]+=.25*smooth(1.-h*.697)
    puddle=smooth((wet-.663+.067*grit)*6.59)
    tide=smooth(wet+.154)
    worn=smooth(worn*1.657)
    damp=np.maximum(.0,tide-.33*worn)
    absorb=clip(.932-.383*damp-.134*puddle-.096*ochre+.092*stones+.04*grit+.091*worn)
    scuff=clip(.899+.069*grit-.219*tide-.129*worn-.479*puddle)
    writeimage(path,np.dstack((absorb,scuff,clip(ochre-.127*worn)))*255.)
def paving_finish():
    runoff()
    for a,b,t,r in [('Via','Road',[1.02,.972,.867],.804),('Silver','Causeway',[.887,.921,.964],.79),
                    ('Paving','Limestone',[.617,.608,.590],.963),('Gutter','Shady',[.764,.753,.689],.831),
                    ('Patch','Limestone',[.482,.419,.356],1.069),('Crushed','Gravel',[.78,.7,.609],.88)]:
        clone('Regia'+a,b,t,rough=r,roadway=True)
    clone('HearthFlag','Limestone',[.525,.461,.393],rough=1.043,weathered=True,fine=True)
    clone('HearthDark','Limestone',[.396,.358,.309],rough=1.051,fine=True)
    clone('HearthChalk','Limestone',[.641,.582,.547],rough=.982,weathered=True)
    clone('ShopPlaster','Flaking',[.921,.767,.567],rough=1.067,weathered=True)
    clone('Reddle','Flaking',[.391,.16,.11],rough=1.08,weathered=True)
    clone('DullIron','Iron',[.442,.435,.459],rough=1.34)
    clone('Slip','Bedrock',[.351,.304,.243],rough=1.129,weathered=True)
    clone('RustClay','Pottery',[.565,.439,.377],rough=1.227,weathered=True)
    clone('WallBeech','Wood',[.62,.527,.447],rough=1.16)
def cobble(q,mat,x,y,dz,w,d,turn,tone,character=1.):
    # Each slab has an uneven perimeter, chipped shoulders and a shallow
    # dish. Paving levels keep the smooth walk capsule from bobbing.
    r=q.rng
    ca,sa=cos(radians(turn)),sin(radians(turn))
    offset=(r.random()*1.972,r.random()*1.941)
    scale=matfactors(mat)
    w*=.5;d*=.5
    rim=[];scoops=[];breaks=[]
    slopeX=r.uniform(-.009,.009)*character
    slopeY=r.uniform(-.015,.015)*character
    dish=r.uniform(.0027,.0124)*character
    def point(u,v,z):
        return (x+ca*u-sa*v,y+sa*u+ca*v,z+dz+slopeX*u+slopeY*v)
    def tex(p):
        return (p[0]/scale[0]+offset[0],p[1]/scale[1]+offset[1])
    def face(pts,gains,normal=None):
        detail=[((u+96.2)/85.4,(v+9.65)/19.3) for u,v,k in pts]
        q.face(mat,pts,c=[dim(tone,v) for v in gains],uv=[tex(p) for p in pts],normal=normal,detail=detail)
    for i,(sx,sy) in enumerate([(-1,-1),(1,-1),(1,1),(-1,1)]):
        chip=r.uniform(.006,.043)*(1.34 if r.random()<.19 else 1.)*character
        cx=min(chip*r.uniform(.65,1.19),w*.38);cy=min(chip*r.uniform(.57,1.41),d*.425)
        parts=[(sx*(w-cx),sy*d),(sx*w,sy*(d-cy))] if i%2 else [(sx*w,sy*(d-cy)),(sx*(w-cx),sy*d)]
        for u,v in parts:
            loss=r.uniform(.0,.007)*character
            rim.append((u,v,-loss))
        scar=r.random()<.186
        t=r.uniform(-.457,.457)
        for z in ([-.11,0.,.16] if scar else [0.]):
            k=(t+z)
            u,v=((-sx*k*w,sy*d) if not i%2 else (sx*w,-sy*k*d))
            wear=r.uniform(.0,.0037)*character
            if scar and z==0:
                wear+=r.uniform(.006,.021)*character
                if i%2:u-=sx*wear
                else:v-=sy*wear
            rim.append((u,v,-wear))
    size=len(rim)
    for u,v,z in rim:
        bevel=r.uniform(.007,.0144)*character
        transition=r.uniform(.611,1.289)
        scoops.append(point(u*(1-bevel/w),v*(1-bevel/d),z*.551))
        breaks.append(point(u,v,z-bevel*transition))
    centre=point(0.,0.,-dish)
    for i in range(size):
        j=(i+1)%size
        p,s=scoops[i],scoops[j]
        n=unit((-slopeX+.011*sin(i*2.49),-slopeY+.014*cos(i*1.714),1.))
        face([centre,p,s],[1.04,.927,.927],n)
        u,v=breaks[i],breaks[j]
        face([p,u,v,s],[.958,.837,.837,.958])
        foot=[(k[0],k[1],k[2]-.116) for k in (u,v)]
        face([u,*foot,v],[.616,.264,.264,.614])
def pavement():
    from street import streetFrame
    g=streetFrame(Piece('WornWay',df=True))
    r=g.rng
    # Bed and joints under the principal run.
    g.slab('Slip',-53.5,0,-.089,85.,19.1,.604,c=.646)
    edges=[.38,1.061,1.783,2.245,2.933,3.724,4.311,4.939]
    edges=[-t for t in edges[::-1]]+edges
    for j,(l,h) in enumerate(zip(edges,edges[1:])):
        u=-96.
        centre=.5*(l+h)
        g.slab('Gravel',-53.5,centre,-.051-.037*(abs(centre)/4.9)**2,85.,h-l+.001,.11,c=.703)
        while u< -11.01:
            length=r.uniform(.651,1.541)
            if u+length> -11.37:length=-11.-u
            x=u+.5*length
            damage=(.5+.5*sin(x*.621+centre*.913))**4
            base=-.026-.037*(centre/4.9)**2+r.uniform(-.006,.008)
            mat=r.choices(['Via','Silver','Paving','Patch'],[36,12,13,1.6+damage*8.])[0]
            tint=shade(r.uniform(.695,.912),r.uniform(-.023,.063))
            cobble(g,'Regia'+mat,x,centre,base,length-r.uniform(.008,.014),h-l-.011,r.uniform(-.31,.31),tint,r.uniform(.85,1.23)+damage*.433)
            u+=length
        g.mesh.flush()
    for side in (-1,1):
        g.slab('Gravel',-53.5,side*7.398,-.011,85.,3.822,.27,c=.603)
        g.slab('Shady',-53.5,side*5.155,-.082,84.98,.457,.213,c=.627)
        g.slab('Shady',-53.5,side*9.14,-.026,85.,.77,.193,c=.695)
        for l,h in [(5.57,6.317),(6.317,7.028),(7.028,7.802),(7.802,8.51),(8.51,9.389)]:
            u=-96.
            while u< -11.01:
                d=r.uniform(.611,1.338)
                if u+d> -11.36:d=-11-u
                mat=r.choices(['Paving','Patch','Via','Silver'],[36,19,9,7])[0]
                cobble(g,'Regia'+mat,u+.5*d,side*.5*(l+h),r.uniform(.008,.018),d-.009,h-l-.01,r.uniform(-.24,.24),shade(r.uniform(.652,.877),r.uniform(-.021,.049)),r.uniform(.811,1.171))
                u+=d
            g.mesh.flush()
        u=-96.
        while u< -11.01:
            d=r.uniform(.585,1.391)
            if u+d> -11.41:d=-11-u
            g.box('Bedrock',u+d*.5,side*5.477,-.22,d-.017,.301,.281,.031,c=r.uniform(.611,.791),chip=1.473,offset=True)
            if r.random()<.21:
                for k in range(5):g.box('Slip',u+d*(k+.5)/5,side*5.14,-.123,d/5-.024,.438,.147,.016,c=.693,chip=1.346)
            u+=d
        g.mesh.flush()
    g.mesh.save()
    # Preserve the walk collision and the earlier mesh in the stage cache.
    chunks[:]=[a for a in chunks if a[0]!='Regia_Paving']
    mesh_records.pop('Regia_Paving',None)


def fit_floor():
    # Separate stains from the actual object shadows. Trace short rays
    # against the complete shop, including the baskets, food and tools.
    # Store occlusion as a linear vertex multiplier so it survives LODs.
    # A vertex with alpha 254 brings its shade along and is left alone.
    from sight import Probe,read_mesh
    boxes=['BakeryTables','Bakehouse','WornWay','ExchangeSEast','ExchangeNEast','ExchangeNWest','ExchangeSWest']
    chosen=[s for s in boxes if s in mesh_records]
    for i in range(1,13):
        for key in [f'House_{i:02}',f'House_{i:02}_Trim',f'Trades{i:02}']:
            if key in mesh_records:chosen.append(key)
    # Classify each model in its authored local frame.
    targets={k:[p for p in chunks if p[0]==k] for k in chosen}
    probe=Probe(bounds=((-229.,84.,-2.),(-127.,180.,12.)),
                manifest=dict(actors=chunks,meshes=mesh_records))
    done={}
    for name,rows in targets.items():
        if len(rows)!=1:continue
        data,faces=read_mesh(name)
        w,x,y,z,ang,sx,sy,sz,*_=rows[0]
        if sx!=1 or sy!=1 or sz!=1:continue
        T=cos(radians(ang));U=sin(radians(ang))
        M=np.array([[T,U,0.],[-U,T,0.],[0.,0.,1.]],'f')
        pts=data['pos']@M+np.array([x,y,z],'f')
        normals=data['normal']@M
        colors=data['rgba'][:,:3]
        ao=np.ones(len(pts),'f')
        for start in range(0,len(pts),8200):
            pp=pts[start:start+8200]
            nn=normals[start:start+8200]
            select=(pp[:,2]>-.578)&(pp[:,2]<8.66)
            if name=='WornWay':select&=(nn[:,2]>.27)
            if not select.any():continue
            nn=nn[select]; pp=pp[select]+.0042*nn
            # Cosine-weighted hemisphere in a stable tangent frame.
            n=23 if name in ('Bakehouse','BakeryTables') else 13
            ix=np.arange(n)
            phi=ix*2.399963
            r=np.sqrt((ix+.5)/n)
            seed=np.where(np.abs(nn[:,2:])>.85,np.array([0.,1.,0.],'f'),np.array([0.,0.,1.],'f'))
            s1=np.cross(nn,seed)
            s1/=np.maximum(.00001,np.sqrt((s1*s1).sum(1,keepdims=True)))
            s2=np.cross(nn,s1)
            dirs=(s1[:,None,:]*(r*np.cos(phi)).astype('f')[None,:,None]+s2[:,None,:]*(r*np.sin(phi)).astype('f')[None,:,None]+nn[:,None,:]*np.sqrt(1.-r*r).astype('f')[None,:,None])
            dist,ids=probe.cast(pp[:,None,:],dirs)
            local=np.where(ids>=0,np.exp(-np.minimum(8.,np.abs(dist))*4.7),0.).mean(1)
            broad=np.where(ids>=0,np.exp(-np.minimum(8.,np.abs(dist))*1.078),0.).mean(1)
            result=(1.-.577*local-.277*broad).clip(.284,1.)
            ao[start:start+8200][select]=result
        # Alpha 254: this vertex carries its shade already (the old plaster of the
        # bakery's walls, mese_room_plaster.KEEP). All else that is shaded here has 255.
        given=data['rgba'][:,3]==254;ao[given]=1.;data['rgba'][given,3]=255
        # Unique output instead of overwriting a cached shell file.
        meta=mesh_records[name].copy()
        if meta['collision']:continue
        colors[:]=np.clip(colors.astype('f')*ao[:,None]+.5,0,255).astype('u1')
        new='Weather_'+name
        mesh=Piece(new,df=meta['df'],cast=meta['cast'],nanite=meta['nanite'])
        mesh.surfaces={v:k for k,v in enumerate(meta['materials'])}
        mesh.batches=[(data,faces)]
        mesh.save(False)
        rows[0][0]=new
        del mesh_records[name]
        done[name]=(len(ao),round(float(ao.mean()),4),round(float(ao.min()),4))
    print('Contact samples',len(done),sum(q[0] for q in done.values()),done.get('Bakehouse'),flush=True)
    emit(OUT/'PorticoContacts.json',done)
def dressing():
    g=streetFrame(Piece('KerbReturns',df=False))
    r=g.rng
    for x,y,radius,outlet in columns():
        side=1 if y>0 else -1
        for k in range(32 if outlet else 16):
            u=x+r.uniform(-.845,.845)
            v=side*r.uniform(4.766,5.34)
            rad=r.uniform(.01,.084)
            g.round(r.choice(['Slip','Bedrock','Mortar','ArchBrick']),u,v,-.067,rad,.621*rad,n=5,c=r.uniform(.28,.82))
        for i in range(4 if outlet else 2):
            u=x+r.uniform(-.679,.679);v=side*r.uniform(4.851,5.242)
            for n in range(r.randint(3,8)):
                h=r.uniform(.032,.131)
                t=r.uniform(0.,6.28);w=r.uniform(.008,.029)
                stem=(u,v,-.056);tip=(u+cos(t)*.087,v+sin(t)*.067,h*.542)
                leaf=(u+.034*cos(t),v+.041*sin(t),h*.491)
                cross=(.5*w*sin(t),-.5*w*cos(t),.0)
                for a in [-1,1]:
                    cut=tuple(j+a*k for j,k in zip(leaf,cross))
                    g.face('Ivy',[stem,cut,tip] if a<0 else [stem,tip,cut],shade(r.uniform(.41,.77),.103))
        for i in range(21):
            turn=tau*r.random()
            t=radius+r.uniform(.04,.241)
            u=x+t*cos(turn);v=y+t*sin(turn)
            h=.014 if 5.6<abs(v)<8.9 else -.055
            d=r.uniform(.004,.042)
            g.round(r.choice(['Slip','ArchBrick','Mortar']),u,v,h-.006,d,r.uniform(.45,.83)*d,5,c=.527)
        g.mesh.flush()
    # A scattering of sweepings has lodged against the shop-front piers.
    for j in range(75):
        u=r.uniform(-94.47,-11.36);v=r.choice([-1,1])*r.uniform(8.546,9.177)
        for k in range(r.randint(2,9)):
            t=r.random()*tau;h=r.uniform(.036,.212)
            x=u+r.uniform(-.162,.162);y=v+r.uniform(-.16,.16)
            if k%3==0:g.round('Slip',x,y,.009,r.uniform(.008,.023),.008,n=5,c=.691)
            else:g.rod('Pine',(x,y,.017),(x+h*cos(t),y+h*sin(t),.023),.0028,n=4,c=.623)
    g.mesh.save(limit=42.)
def street_finish():
    paving_finish()
    pavement()
    dressing()
    from portico import reuse
    reuse()
    fit_floor()
