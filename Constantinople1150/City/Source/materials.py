"""CPU-built surfaces and ground atlas for the city. All sources are project originals.
The individual normal maps share the exact physical repeats of the colour layers.
"""
from model import *
from relief import *
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, gaussian_filter1d
rng=np.random.default_rng(1150)
N=512
shape=N,N
Y,X=np.mgrid[:N,:N].astype('f')/N
def noise(k,j=None):
    j=k if j is None else j
    a=rng.standard_normal((k,j),dtype='f')
    return ndi.map_coordinates(a,[Y*k,X*j],order=3,mode='grid-wrap').astype('f')
def vary(arr):
    a=np.asarray(arr,dtype='f')
    return a-a.mean()
def normal(h,size,rough):
    sy=(np.roll(h,-1,0)-np.roll(h,1,0))*(-.5*N/size)
    sx=(np.roll(h,-1,1)-np.roll(h,1,1))*(-.5*N/size)
    scale=np.sqrt(1+sx*sx+sy*sy)
    return np.dstack([.5+.5*sx/scale,.5+.5*sy/scale,rough+np.zeros_like(h)])
def grid(nx,ny,offset=.5,w=.002):
    v=Y*ny+noise(9)*w*ny
    row=np.floor(v)
    u=X*nx+(row%2)*offset+noise(13)*w*nx
    col=np.floor(u)
    a=rng.uniform(-1,1,(ny,nx)).astype('f')[(row%ny).astype(int),(col%nx).astype(int)]
    return u%1,v%1,np.minimum(np.abs(u-np.round(u))/nx,np.abs(v-np.round(v))/ny),a
def mats():
    rgb=[];nrm=[];repeat=[]
    for which in SURFACES:
        grain=noise(254)
        coarse=noise(6)
        micro=noise(89)*.46+noise(29)*.27+grain*.31
        broad=coarse*.5+noise(2)*.29+noise(13)*.21
        rough=.72+.08*micro
        detail=micro*.052+broad*.087
        h=(micro*.001+coarse*.002).astype('f')
        hue=np.zeros((N,N,3),'f')
        size=4
        if which=='lime':
            size=3.6
            wear=smooth((broad-.52)*3+.28*micro)
            detail+=noise(3,48)*.045-wear*.18
            h+=.003*noise(21)-.016*wear
            hue[:]=wear[...,None]*np.array([.07,-.04,-.1])
        if which in ('clay','shingle'):
            size=2.4
            u,v,d,val=grid(12,8,0,.0011)
            wave=(.5+.5*np.cos(2*pi*u))**1.38
            detail+=wave*.14+val*.12-.26*(1-smooth(v*9))
            h+=.048*wave+v*.037
            hue[:,:,0]=val*.05;hue[:,:,2]=-val*.102
            rough=.63+micro*.09
        if which in ('ashlar','brick','band','pave','slab','rubble'):
            nx,ny,size,mt={
                'ashlar':(6,10,3.84,.008),'brick':(7,26,2.44,.013),
                'band':(6,12,3.6,.015),'pave':(6,9,4.2,.008),
                'slab':(4,4,4.,.004),'rubble':(8,13,3.2,.022)}[which]
            u,v,d,val=grid(nx,ny,0 if which=='slab' else .5,.0011 if which!='rubble' else .003)
            joint=1-smooth((d*size-mt+.0028*grain)/(.01+mt*.5))
            bevel=smooth((d*size-mt)/.02)
            h+=.006*val+.003*micro+.009*bevel-.012*joint
            detail+=val*.118-joint*.29+bevel*.057
            if which=='brick':hue+=np.dstack((joint*.15,joint*.29,joint*.32))
            if which=='band':
                a,b,d2,val2=grid(10,36,.5,.00072)
                mask=(Y>.744).astype('f')
                m=1-smooth((d2*size-.012)*80)
                detail=mix(detail,.085*val2+.12*micro-.07,mask)
                hue+=mask[:,:,None]*np.array([.05,-.24,-.315])*(1.-m[...,None]*.8)
                h=mix(h,(.004*val2+.008*micro-.01*m),mask)
            if which in ('slab','pave'):
                rough=.49+val*.093+joint*.3+micro*.092
                h*=.46
        if which in ('slate','lead'):
            size=4.8
            u,v,d,val=grid(6,4,0,.00068)
            seam=np.exp(-((np.abs(u-.5)-.5)*29)**2)
            folded=np.exp(-((np.abs(v-.5)-.5)*65)**2)
            detail+=val*.092+noise(5,34)*.03+.094*seam-.085*folded
            h=.038*seam+.017*folded+.004*noise(8,32)+.001*grain
            rough=.465+micro*.1+val*.06
        if which=='oak':
            size=2.5
            u,v,d,val=grid(10,1,0,.001)
            strands=noise(6,98)+.43*noise(15,217)
            h=.002*strands-.009*(d<.003)
            detail+=strands*.083+val*.132-.29*(d<.003)
        if which in ('glass','gilt','bronze','pool'):
            size=1.6
            rough=.24+.1*micro
            h*=.28
            if which=='bronze':
                hue+=smooth(broad*1.7-.5)[:,:,None]*np.array([-.18,.14,.15])
            if which=='pool':
                rough=.15;h=noise(90,26)*.01
            if which=='glass':
                u,v,d,val=grid(7,7,0,.0004)
                detail+=val*.18+.3*(d<.005)
        if which=='cloth':
            size=1.8;detail+=.076*noise(3,27)+.116*((X*8)%1<.11)
            h=.008*noise(6,24)+.001*grain
        if which in ('marble','verde','porphyry'):
            size=2.76
            f={'marble':'proconnesian','verde':'verde_antico','porphyry':'porphyry'}[which]
            raw=np.asarray(Image.open(ROOT.parent/'Library'/'Swatches'/(f+'.jpg')).resize(shape,Image.Resampling.LANCZOS),dtype='f')
            # Tile by reflection, keeping original mineral scale.
            raw=np.concatenate((raw,raw[:,::-1]),axis=1)
            raw=np.concatenate((raw,raw[::-1]),axis=0)
            raw=cv2.resize(raw,shape,interpolation=cv2.INTER_AREA)
            hue=(raw/raw.mean((0,1)) - 1)*.87
            size*=2
            detail*=.22;h*=.24;rough=.32+micro*.058
        if which in ('leaf','earth','reed','ochre'):
            size=5 if which in ('leaf','reed') else 9
            detail+=.13*noise(38)+.064*noise(132)
            hue+=np.dstack((micro*.05,coarse*.049,coarse*.03))
            h+=.008*noise(41)+.004*noise(90)
            rough=.87+micro*.08
        # Multiplier encoding, 0.71 corresponds to neutral.
        texel=np.clip((1.+detail[...,None]+hue)*.71,0,1)
        rgb.append((texel*255).astype('uint8'))
        nrm.append((np.clip(normal(h,size,rough),0,1)*255).astype('uint8'))
        repeat.append(size)
    def save(data,name):
        atlas=np.vstack([np.hstack(data[j:j+6]) for j in range(0,24,6)])
        Image.fromarray(atlas).save(OUT/name,quality=94,subsampling=0)
        Image.fromarray(atlas).resize((768,512)).save(QA/name,quality=91)
    save(rgb,'stone.jpg');save(nrm,'grain.jpg')
    return repeat
def atlas(size=6144):
    dx=L/size
    def pt(pts):return np.round((np.asarray(pts)-[X0,Z0])/dx-.5).astype(np.int32)
    floor=np.zeros((size,size,3),np.uint8);floor[:]=[123,132,76]
    # Distant land stays less cultivated.
    cv2.fillPoly(floor,[pt(city.exterior.coords)],(143,142,87))
    for p in bounds(europe):
        cv2.polylines(floor,[pt(p.exterior.coords)],True,(161,150,106),int(23/dx),cv2.LINE_AA)
    cv2.polylines(floor,[pt(coast)],False,(160,145,107),int(53/dx),cv2.LINE_AA)
    cv2.polylines(floor,[pt(landwall)],False,(139,134,83),int(78/dx),cv2.LINE_AA)
    cv2.polylines(floor,[pt(lycus)],False,(87,108,72),max(3,int(20/dx)),cv2.LINE_AA)
    cv2.polylines(floor,[pt(lycus)],False,(74,104,98),max(2,int(8/dx)),cv2.LINE_AA)
    for i,pts,angle in fabric['fields']:
        col=choose(((153,136,79),(137,117,66),(160,125,75),(189,159,92))) if i==0 else [(0,0,0),(114,125,63),(140,136,75),(123,119,63),(176,147,94)][i]
        color=tuple(int(v*span(.91,1.07)) for v in col)
        cv2.fillPoly(floor,[pt(pts)],color)
        cv2.polylines(floor,[pt(pts)],True,(106,108,63),2,cv2.LINE_AA)
        if i in [0,4]:
            hull=Polygon(pts)
            x,z=hull.centroid.coords[0]
            x0,z0,x1,z1=hull.bounds
            r=max(x1-x0,z1-z0)
            # Parallel cultivation traces inside only this plot.
            for v in np.arange(-r/2,r/2,span(4.1,7.8)):
                p,q=pos(x,z,angle,-r,v),pos(x,z,angle,r,v)
                cut=LineString([p,q]).intersection(hull)
                for seg in shp.get_parts(cut):
                    if not seg.is_empty:cv2.polylines(floor,[pt(seg.coords)],False,tuple(int(k*.87) for k in color),1,cv2.LINE_AA)
    for x,z,u,v,h in fabric['rows']:cv2.line(floor,*pt([(x,z),(u,v)]),(94,104,48),2,cv2.LINE_AA)
    for pts in fabric['yards']:
        cv2.fillPoly(floor,[pt(pts)],choose(((173,145,109),(189,157,116),(156,143,91),(157,134,95),(175,153,111))))
    for k,width,pts in sorted(fabric['roads'],key=lambda r:-r[0]):
        cv2.polylines(floor,[pt(pts)],False,[(207,186,153),(192,169,134),(175,151,114)][k],max(1,round(width/dx)),cv2.LINE_AA)
    # Baked contact darkening for sub-pixel structures when shadows are distant.
    occ=np.zeros(floor.shape[:2],'uint8')
    for x,z,w,d,a,*_ in fabric['houses']:
        cv2.fillConvexPoly(occ,pt(rect(x,z,w+.8,d+.8,a).exterior.coords),230)
    for x,z,r,e,k in fabric['trees']:
        cv2.circle(occ,tuple(pt([x,z])),max(1,round(r/dx)),181,-1)
    for pts in [water_bridge,landwall,blach,coast]:
        cv2.polylines(occ,[pt(pts)],False,211,4)
    for name,x,z,a,k,s in sacred:
        w,d={'sophia':(74,69),'apostles':(65,55),'pantokrator':(37,46),'eirene':(58,37)}.get(k,(24,17))
        cv2.fillConvexPoly(occ,pt(rect(x,z,w*s,d*s,a).exterior.coords),220)
    base=cv2.GaussianBlur(occ,(0,0),1.6/dx)
    broad=cv2.GaussianBlur(occ,(0,0),5.7/dx)
    # Chunk the colour pass to bound memory even at 8192 square.
    pattern=[]
    for wavelength,sigma in [(630,.065),(167,.065),(36,.07),(9,.055),(2.8,.05)]:
        n=int(L/wavelength)
        pattern.append((rng.standard_normal((n,n),dtype=np.float32)*sigma,n))
    for y in range(0,size,256):
        s=slice(y,y+256)
        rows=base[s].shape[0]
        factor=1-base[s].astype('f')*.0018-broad[s].astype('f')*.0011
        v,u=np.mgrid[y:y+rows,:size].astype('f')/size
        for texture,n in pattern:factor+=cv2.remap(texture,u*n,v*n,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        floor[s]=np.clip(floor[s]*factor[...,None],0,255).astype('uint8')
    Image.fromarray(floor).save(OUT/'ground.jpg',quality=90)
    Image.fromarray(floor).resize((1024,1024)).save(QA/'ground.jpg',quality=94)
    # Shadowing and road response at close range.
    print('Ground',floor.shape)
if __name__=='__main__':
    (BUILD/'repeat.json').write_text(json.dumps(mats()))
    atlas()
