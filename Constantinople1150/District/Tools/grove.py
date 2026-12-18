"""The garden plots and the growth between paving and houses.
All sizes and distributions here are an interpretation. The independent
source assets are in Art/PublicDomain. The licence of each is kept with it.
"""
from fixtures import *
from finishes import clone
sys.path.insert(0,str(OUT/'libraries'))
from fast_simplification import simplify as reduce_geometry
from scipy.spatial import cKDTree
import time
GROVE=ART/'Nursery'
GROVE.mkdir(exist_ok=True)
LEAF_TAG='leaf_05'
def game_material(g,i):
    source=g.doc['materials'][i]
    leaf=source.get('alphaMode','OPAQUE')!='OPAQUE'
    tag='Garden_'
    if not leaf:return g.material(i,tag),False
    suffix=re.sub('[^_0-9A-Za-z]','_',source.get('name',str(i)))
    stem=tag+suffix+'_C'
    if not (TEXTURES/(stem+'.png')).exists():
        rgb=Image.open(BytesIO(g.image(source['pbrMetallicRoughness']['baseColorTexture']))).convert('RGB')
        data=np.array(Image.open(g.path.parent/'alpha.png'))
        if data.ndim==3:data=data[:,:,0]
        if data.dtype==np.uint16:data=(data>>8).astype('u1')
        rgb.putalpha(Image.fromarray(data).resize(rgb.size,Image.Resampling.LANCZOS))
        inject(stem,rgb)
    name=g.material(i,tag,two=True,overlay={'foliage':True,'cutout':True})
    surfaces[name].update(metal=0.,rough=1.26,color=[1.182,1.286,1.112])
    return name,True
def rows(v):return v/np.maximum(1e-7,np.linalg.norm(v,axis=-1,keepdims=True))
def pruned(p,n,uv,t,c,ratio):
    q,f=reduce_geometry(p.astype('f8'),t.astype('i4'),target_reduction=1.-ratio,agg=6.2)
    # Retain the closest source wedge. Branch bark has texture seams, so a
    # weighted mean of arbitrary nearby UVs would blur across branch forks.
    _,index=cKDTree(p).query(q,workers=2)
    return q,n[index],uv[index],f,c[index]
def broadleaves(p,n,uv,t,c,rng):
    # Source leaves are laid out in 21-point groups. Use a bent 2-segment
    # blade and recover the camber by fitting the source positions to UVs.
    # A planar quad would lose both directional shading and the midrib.
    P,N,U,C=(a.reshape(-1,21,a.shape[1]) for a in (p,n,uv,c))
    assert len(p)%21==0 and np.all(t.reshape(-1,72)//21==np.arange(len(P))[:,None])
    choose=rng.random(len(P))<.78
    P,N,U,C=(a[choose] for a in (P,N,U,C))
    lower=U.min(1,keepdims=True);extent=U.max(1,keepdims=True)-lower
    um=(U-lower)/np.maximum(extent,.001)
    x,y=um.transpose(2,0,1)
    fit=np.stack([np.ones_like(x),x,y,y*y,x*y],axis=2)
    lhs=np.swapaxes(fit,1,2)
    coef=np.linalg.solve(lhs@fit+.0001*np.eye(5)[None,:,:],lhs@(P-P.mean(1,keepdims=True)))
    centres=P.mean(1,keepdims=True)
    a=np.array([[.03,.0],[.97,.0],[-.034,.461],[1.034,.461],[.023,1.],[.977,1.]])
    x,y=a.T
    z=np.stack([np.ones_like(x),x,y,y*y,x*y],axis=1)
    blade=centres+1.126*(z@coef)
    tex=lower+extent*a[None,:,:]
    # Set topology from the fitted tangents, reducing two-sided artifacts.
    base_normal=rows(N.mean(1))
    normal=rows((N[:,:6]*.044+base_normal[:,None,:])*.74+rows(blade-centres)*.13)
    state=np.cross(blade[:,1]-blade[:,0],blade[:,2]-blade[:,0])
    forward=((state*base_normal).sum(1)>0)
    ts=np.array([[0,1,2],[1,3,2],[2,3,4],[3,5,4]],'i4')
    ids=np.where(forward[:,None,None],ts[None,:,:],ts[None,:,::-1])+np.arange(len(P))[:,None,None]*6
    light=np.clip(.95+.043*centres[:,:,2]+rng.uniform(-.17,.053,(len(P),1)),.73,1.)
    tint=np.ones((len(P),6,4),'u1')*255
    tint[:,:,:3]=np.clip(255*light[:,:,None]*np.array([.971,1.,.95]),0,255).astype('u1')
    return blade.reshape(-1,3),normal.reshape(-1,3),tex.reshape(-1,2),ids.reshape(-1,3),tint.reshape(-1,4)
def generate_tree(g,key):
    solid=Piece(key+'Bark',df=False)
    soft=Piece(key+'Leaves',df=False)
    count=0
    rng=np.random.default_rng(seedfor(key))
    for nm,raw,T in g.nodes(AXES):
        i=raw['material']
        name,leaf=game_material(g,i)
        p,n,uv,t,c=g.geom(raw,T)
        count+=len(t)
        prop=g.doc['materials'][i]['pbrMetallicRoughness']['baseColorTexture']
        transform=prop.get('extensions',{}).get('KHR_texture_transform',{})
        if 'scale' in transform:uv=uv*transform['scale']+transform.get('offset',[0.,0.])
        if leaf:
            if 'island_tree' in g.path.stem:
                p,n,uv,t,c=broadleaves(p,n,uv,t,c,rng)
            else:
                # Multi-leaf sprays, one sheet per compound stem. Select
                # whole groups for reduction so each leaf stays connected.
                p,n,uv,t,c=compound(p,n,uv,t,c,rng)
            soft.raw(name,p,n,uv,t,c)
        else:
            if len(t)>56800:p,n,uv,t,c=pruned(p,n,uv,t,c,.181 if len(t)>200000 else .535)
            solid.raw(name,p,n,uv,t,c)
    solid.save(False);soft.save(False)
    summary={k:mesh_records[k] for k in [solid.name,soft.name]}
    print(key,count,'to',sum(v['triangles'] for v in summary.values()),'triangles',flush=True)
    return summary
def compound(p,n,uv,t,c,rng):
    from scipy.sparse import coo_matrix,csgraph
    pair=np.hstack([t[:,[0,1]].T,t[:,[1,2]].T])
    num,label=csgraph.connected_components(coo_matrix((np.ones(pair.shape[1],'u1'),pair),shape=(len(p),len(p))),directed=False)
    # Shared topologies number about a dozen. Simplify the first occurrence
    # per UV layout, then replay the same corners on each morphed copy.
    count=np.bincount(label)
    groups=np.argsort(label,kind='stable')
    start=np.cumsum(count)-count
    faces=np.bincount(label[t[:,0]],minlength=num)
    index=np.argsort(label[t[:,0]],kind='stable')
    fst=np.cumsum(faces)-faces
    pieces=[];cells=[];adjusted=[];offset=0
    for size in sorted(set(count)):
        ids=np.where((count==size)&(rng.random(num)<(.8 if size>=60 else .643)))[0]
        if not len(ids):continue
        z=ids[0]
        if faces[z]==0:continue
        verts=groups[start[ids,None]+np.arange(size)]
        main=verts[0]
        tri=t[index[fst[z]:fst[z]+faces[z]]]
        abc=np.searchsorted(main,tri)
        # Grouping is stable across occurrences of the same authored mesh.
        # Remove collinear subdivisions from the original, retaining UV area.
        x=uv[main]
        template=np.c_[x,.32*(x[:,0]-x[:,0].mean())**2+.27*(x[:,1]-x[:,1].mean())**2]
        q,f=reduce_geometry(template.astype('f8'),abc.astype('i4'),target_count=max(4,round(faces[z]*.238)),agg=6.3,preserve_border=False)
        if not len(f):continue
        d,j=cKDTree(template).query(q)
        selected=verts[:,j]
        pts=p[selected]
        center=p[verts].mean(1,keepdims=True)
        pts=center+1.107*(pts-center)
        adjusted.append(pts.reshape(-1,3))
        pieces.append(selected.ravel())
        cells.append((f[None,:,:]+np.arange(len(selected))[:,None,None]*len(q)+offset).reshape(-1,3))
        offset+=len(selected)*len(q)
    choose=np.concatenate(pieces)
    return np.concatenate(adjusted),n[choose],uv[choose],np.concatenate(cells),c[choose]
def tree_library():
    # Files are independent of the scene. A scene build reuses them until
    # the geometry version or the source glTF changes.
    for sub,key in [('island_tree_01','Orchard'),('island_tree_02','Fig'),('tree_small_02','Shade')]:
        file=ART/'PublicDomain'/sub/(sub+'.gltf')
        memo=GROVE/(key+'.json')
        sig=LEAF_TAG+digest(file.read_bytes())
        saved=json.loads(memo.read_text('utf8')) if memo.exists() else {}
        if saved.get('stamp')==sig and all((DATA/(nm+'.regia')).exists() for nm in saved['geometry']):
            mesh_records.update(saved['geometry'])
            surfaces.update(saved['materials'])
        else:
            start=time.monotonic()
            geom=generate_tree(Gltf(file),key)
            mats={s:surfaces[s] for m in geom.values() for s in m['materials']}
            emit(memo,{'stamp':sig,'geometry':geom,'materials':mats})
            print('  generated in',round(time.monotonic()-start,2),'seconds')
if __name__=='__main__':tree_library()

from mason import unit,blend,minus,plus,times,cross,circle,shade
def small_plants():
    for sub,prefix,n in [('nettle_plant','Nettle',3),('shrub_sorrel_01','Sorrel',3),
                         ('periwinkle_plant','Bloom',3),('fern_02','Fern',4),
                         ('weed_plant_02','Herb',4),('shrub_04','Twig',1)]:
        g=Gltf(ART/'PublicDomain'/sub/(sub+'.gltf'))
        for j,(name,raw,T) in enumerate(g.nodes(AXES)):
            if j>=n:break
            key=prefix+str(j)
            piece=Piece(key,cast=True,df=False)
            mat,leaf=game_material(g,raw['material'])
            T=T.copy()
            T[:3,3]=0.
            p,normals,uv,t,c=g.geom(raw,T)
            if prefix=='Twig':p[:,0]+=.245
            # Root shading. Enlarge the few-centimetre herb samples for
            # clusters. Individual rotations remain available in the scene.
            fade=np.minimum(1.,.59+1.03*np.maximum(0.,p[:,2]/p[:,2].max()))
            c[:,:3]=np.clip(c[:,:3]*fade[:,None],0,255)
            if prefix=='Twig':p,normals,uv,t,c=pruned(p,normals,uv,t,c,.662)
            piece.raw(mat,p,normals,uv,t,c)
            piece.save(False)
def evergreen_surfaces():
    pine=ART/'PublicDomain'/'pine_tree_01'
    if not (TEXTURES/'Cypress_C.png').exists():
        for field,short in [('diff','C'),('nor_dx','N'),('arm','M')]:
            inject('Bark_'+short,pine/('pine_tree_01_bark_'+field+'_1k.jpg'))
        inject('Cypress_N',pine/'pine_tree_01_twig_nor_dx_1k.jpg')
        alpha=np.asarray(Image.open(pine/'pine_tree_01_twig_alpha_1k.png'))
        if alpha.ndim==3:alpha=alpha[:,:,0]
        if alpha.dtype==np.uint16:alpha=(alpha>>8).astype('u1')
        rgb=Image.open(pine/'pine_tree_01_twig_diff_1k.jpg').convert('RGB')
        rgb.putalpha(Image.fromarray(alpha))
        inject('Cypress_C',rgb)
    finish('Stem',0xe5dacc,.96,0.,(1.64,1.86),colorMap='Bark_C',normalMap='Bark_N',armMap='Bark_M')
    finish('GreenSpray',[.779,1.117,.87],1.,colorMap='Cypress_C',normalMap='Cypress_N',both=True,cutout=True,foliage=True)
def evergreen(key,h,r,base):
    # A compact Mediterranean silhouette. The stem and boughs are solid
    # tapered timber. Curved stems carry three-dimensional sprays. The faces
    # are sampled from the needle portion of a CC0 branch atlas.
    bark=Frame(Piece(key+'Bark',df=False))
    b=Frame(Piece(key+'Leaves',df=False))
    rng=b.rng
    def at(z):return (.018*z*cos(.514*z),.006*z*sin(.71*z),z)
    def radius(f):return max(.016,.19*(1.-f)**.836)
    for j in range(20):
        lo=j/20;hi=(j+1)/20
        bark.rod('Stem',at(lo*h-.133),at(hi*h+.043),radius(lo),n=14 if j<7 else 8,c=.83,end=radius(hi)/radius(lo))
    for j in range(11):
        a=j*tau/11
        bark.rod('Stem',circle(0,0,.127,a,.27),circle(0,0,rng.uniform(.32,.71),a,-.066),.089,c=.73,n=7,end=.25)
    def leaves(start,delta,w,tint,up,spin):
        side=unit(cross(delta,up))
        face=unit(cross(side,delta))
        side=times(plus(times(side,cos(spin)),times(face,sin(spin))),w)
        norm=unit(cross(side,delta))
        def vertex(k,j):
            bend=times(norm,.04*sin(k*pi))
            return plus(plus(start,times(delta,k)),plus(times(side,j*(.76+.27*k)),bend))
        for k in (0,.53):
            u=k+.53 if not k else 1.
            spec=[(k,-1),(k,1),(u,1),(u,-1)]
            uv=[(.131+s*.102,.448-f*.408) for f,s in spec]
            nd=[unit(plus(times(norm,.76),plus(times(delta,.298),times(side,s*.73)))) for f,s in spec]
            b.face('GreenSpray',[vertex(*s) for s in spec],c=[shade(tint*(.62+.38*f)) for f,s in spec],uv=uv,normal=nd)
    for j in range(236):
        progress=j/236
        z=base+(h-base-.57)*progress
        a=j*2.399963+rng.uniform(-.083,.083)
        magnitude=r*(1.-progress**2.61)**.736*(.472+.528*min(1.,progress*7.)**.34)*rng.uniform(.77,1.077)
        slope=rng.uniform(.27,.71)
        start=at(z);mid=circle(*start[:2],magnitude*.67,a,z+.169)
        end=circle(*start[:2],magnitude,a,min(z+slope,h-.19))
        bark.rod('Stem',start,mid,.026,n=5,c=.631,end=.461)
        bark.rod('Stem',mid,end,.014,n=5,c=.661,end=.306)
        for i in range(13):
            point=blend(start,mid,i*.126) if i<8 else blend(mid,end,(i-8)*.25)
            d=a+rng.uniform(-1.,1.)
            depth=rng.uniform(.375,.86)*(.413+.587*min(1.,(1.-progress)*4.))
            tip=circle(0,0,depth*rng.uniform(.124,.338),d,depth)
            for k in range(4):
                angle=rng.uniform(-.34,.34)+k*pi*.49
                leaves(point,tip,depth*rng.uniform(.198,.336),rng.uniform(.682,1.07),(-sin(d),cos(d),0.),angle)
        if j%36==0:b.mesh.flush()
    bark.mesh.save(False);b.mesh.save(False)
def nursery():
    tree_library();small_plants();evergreen_surfaces()
    evergreen('Spire',10.36,1.016,1.212)
    evergreen('Pillar',7.92,.826,1.348)
    # A few vessels for live herbs and flowers, flared terracotta rims.
    for i in range(3):
        key='HerbPot'+str(i)
        m=['Pottery','Amphora','Glaze'][i]
        p=Frame(Piece(key,df=False))
        h=[.344,.448,.591][i]
        r=[.237,.352,.411][i]
        p.lathe(m,0,0,0,[(0,r*.59),(.041,r*.64),(.05,r*.601),(h*.671,r*.921),(h*.837,r*.948),(h*.847,r),(h,r),(h+.013,r-.024),(h-.008,r-.047),(h-.247,r-.096)],32,c=.933,warp=.012)
        p.drum('Dust',0,0,h-.193,r-.046,.133,n=27,c=.486)
        for k in range(2):p.ring('Milk' if i==1 else 'RoofClay',0,0,h*.728+k*.031,r*(.91+k*.022),.009,25,6,c=.857)
        p.mesh.save(False)
def tree(p,key,x,y,z=0.,yaw=0.,scale=1.,proxy=None):
    p.instance(key+'Bark',x,y,z-.066*scale,yaw,scale)
    p.instance(key+'Leaves',x,y,z-.066*scale,yaw,scale)
    if proxy:
        a=proxy.sub(x,y,z,yaw,scale)
        a.drum('Collision',0,0,-.212,{'Fig':.429,'Orchard':.479,'Shade':.176}.get(key,.194),3.017,n=9)
def herbs(p,rng,x,y,z,kind='Fern',size=1.,angle=None):
    a=angle if angle!=None else rng.random()*360
    count={'Fern':4,'Herb':4,'Nettle':3,'Bloom':3,'Sorrel':3,'Twig':1}[kind]
    limit={'Fern':56.,'Herb':23.,'Nettle':31.,'Bloom':39.,'Sorrel':18.,'Twig':45.}[kind]
    p.instance(kind+str(rng.randrange(count)),x,y,z,a,size,limit)
def pots(p,x,y,z,index=0,style='Bloom',s=1.,seed=0):
    q=p.sub(x,y,z,seed*17.487,s)
    rng=random.Random(seed+417)
    q.instance('HerbPot'+str(index),limit=63.)
    r=[.237,.352,.411][index];h=[.344,.448,.591][index]-.069
    for i in range(3+index*2):
        xx,yy,_=circle(0,0,r*rng.uniform(.064,.59),i*1.974,0)
        herbs(q,rng,xx,yy,h,style if i%3 or i==0 else 'Herb',rng.uniform(.83,1.931)*(.573 if style=='Fern' else 1.))

def naturalised(p,rng,w,d,ground=0.,amount=1.):
    # Overlap patches, leave soil through the canopy. Keep to the stone rim.
    for j in range(round(amount*w*d*.229)):
        x0=rng.uniform(-w*.5+.29,w*.5-.29);y0=rng.uniform(-d*.5+.29,d*.5-.29)
        kind=rng.choice(['Fern','Fern','Fern','Twig','Bloom','Nettle','Bloom','Herb'])
        s={'Fern':1.247,'Twig':2.67,'Bloom':1.81,'Herb':2.432,'Nettle':2.34}[kind]
        if kind=='Twig' and w<2.5:s*=.63
        for k in range(rng.randint(4,8)):
            x,y,z=circle(x0,y0,.546*rng.random(),k*2.07,ground-.016)
            if abs(x)<w*.5-.227 and abs(y)<d*.5-.243:
                herbs(p,rng,x,y,z,kind if k%6 else 'Herb',s*rng.uniform(.726,1.324))
    for j in range(round(amount*(w+d)*2.49)):
        i=rng.choice([-1,1])
        if j%2:
            x=rng.uniform(-w*.48,w*.48)
            y=(.5*d-rng.uniform(.133,.58))*i
        else:
            x=(.5*w-rng.uniform(.173,.613))*i
            y=rng.uniform(-.48*d,.48*d)
        herbs(p,rng,x,y,ground-.007,rng.choice(['Sorrel','Sorrel','Herb','Bloom','Fern']),rng.uniform(.813,2.364))
def precinct_gardens():
    p=Frame(Piece('TendedEarth',df=False))
    # Two enclosed plots with raised coping. Trees on different sides of
    # each central axis permit angled views from the court and the gates.
    plans=[
        (-73.6,44.81,13.452,15.27,[('Orchard',-2.013,1.327,-119,1.935),('Spire',4.622,5.772,75,1.288),('Shade',3.318,-1.011,139,1.773),('Pillar',-4.893,-5.874,-57,1.276),('Fig',1.21,-5.722,95,.952)]),
        (-94.6,46.532,7.121,14.371,[('Shade',.02,1.523,21,1.475),('Pillar',-1.34,-4.362,26,1.265),('Fig',.988,-2.001,-117,1.208),('Spire',1.73,5.01,164,.93)])]
    rng=p.rng
    for x,y,w,d,placements in plans:
        a=p.sub(x,y,.203)
        for label,xx,yy,theta,s in placements:tree(a,label,xx,yy,0.,theta,s)
        naturalised(a,rng,w-.288,d-.32,0.,1.416)
        # Soil lip visible at the feet of the planting. Raised earth lies
        # inside an existing blocking volume. Loose stones have no collision.
        for i in range(70):
            xx=rng.uniform(-.45,.45)*w
            yy=rng.uniform(-.45,.45)*d
            t=rng.uniform(.012,.143)
            a.round(rng.choice(['Dust','Limestone','Blocks','Bedrock']),xx,yy,-.025,t,t*.859,n=6,c=rng.uniform(.29,.653))
        for j in range(4):
            L,H=(w,d) if j%2==0 else (d,w)
            f=p.sub(x,y,-.035,j*90).sub(0,H*.5+.204,0.)
            for i in range(round(L*.614)):
                midpoint=L*(rng.random()-.5)
                for k in range(rng.randint(1,6)):
                    herbs(f,rng,midpoint+.019*k,rng.uniform(.041,.129),-.006,rng.choice(['Herb','Sorrel','Sorrel','Nettle']),rng.uniform(.523,1.336))
        p.mesh.flush()
    for sign in (-1,1):
        for i in [-1,1]:
            # Put planted jars next to columns, keeping both entrances clear.
            pots(p,-61.375+i*3.672,sign*22.373,-.014,2,'Nettle',1.12,i+sign*2)
            pots(p,-86.655+i*4.02,sign*22.624,-.016,1,'Bloom',1.06,i-sign*2)
        pots(p,-42.372+sign*3.412,39.997,-.031,2,'Fern',1.064,int(sign*19))
    p.mesh.save()
    inspection('Shade',[
        stop('Approach',-62.619,60.792,-.315,4,-80,1.951),
        stop('Door',-49.685,61.762,-.315,5,-103,1.748),
        stop('Edge',-65.821,47.617,-.009,-11,-174,1.537),
        stop('Roots',-65.981,43.619,-.009,-15,141,1.936),
        stop('Porch',-60.327,36.132,-.009,8,53,1.642),
        stop('Open',-87.621,43.302,-.009,14,-17,1.438),
        stop('Distant',-69.371,128.569,-.319,11,-62,1.457),
        stop('Lamp',-61.352,43.416,-.009,8,-47,2.913,True,True)])
