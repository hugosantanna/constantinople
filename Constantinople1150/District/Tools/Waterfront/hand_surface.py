"""Fit the anatomical hand surface and register two independent reference plates.

The mask is defined on the source MakeHuman topology before splitting UVs.
Positions stay in metres. Only the shape of the back of the hand and the
centre of each nail change, leaving the grip and finger pads in place.
"""
import hashlib
import json
from pathlib import Path
import cv2
import numpy as np
from scipy.ndimage import distance_transform_edt
from figure import unitrow
from motion import ease, LR
from tailor import normals
from form import SOURCE, STUDY
from atlas import texels, sample

# Top-left pixel coordinates on the 1536 x 1024 plates. Each row follows
# index, middle, ring, little finger or thumb from its first joint to tip.
# The final number is a conservative sampling radius inside the digit.
BACK = [
    [[529,457,558,668,571,799,580,911,34],[406,452,418,699,427,852,432,985,35],
     [304,447,304,679,309,813,317,941,31],[192,433,177,600,170,712,171,815,24],
     [536,235,637,345,671,480,701,628,29]],
    [[1005,458,966,681,948,807,944,919,33],[1140,453,1107,715,1096,863,1087,991,34],
     [1241,449,1218,682,1214,830,1204,958,26],[1312,435,1344,611,1348,719,1346,822,24],
     [1004,238,876,342,840,484,813,632,28]]]
PALM = [
    [[308,516,302,665,300,765,297,905,36],[432,544,439,695,454,820,473,969,37],
     [530,522,560,641,585,768,605,907,30],[620,458,658,559,687,650,709,766,26],
     [313,215,170,305,136,416,83,554,28]],
    [[1194,513,1200,671,1201,773,1196,908,36],[1083,548,1069,704,1057,821,1043,970,32],
     [968,518,943,656,927,777,919,914,30],[887,458,853,554,826,660,818,772,23],
     [1200,216,1342,297,1388,440,1451,577,27]]]
DIGITS = ('index','middle','ring','pinky','thumb')


def frame(body,suffix,g):
    origin=body.joint('hand'+suffix)
    along=unitrow(body.joint('middle_01'+suffix)-origin)
    across=body.joint('pinky_01'+suffix)-body.joint('index_01'+suffix)
    back=g*unitrow(np.cross(across,along))
    return origin,along,g*np.cross(along,back),back


def triangles(q):
    return q[:,[[0,1,2],[0,2,3]]].reshape(-1,3)


def sculpt(body,ids,faces):
    v=body.V[ids].copy()
    n=normals(v,triangles(faces))
    adjust=np.zeros(len(v))
    for suffix,g in LR:
        origin,along,across,back=frame(body,suffix,g)
        u,r,h=((v-origin)@np.stack([along,across,back]).T*1000).T
        gate=ease((n@back-.3)/.45)*ease((h+10.)/7.)*ease((u-6.)/25.)*ease((52.-abs(r))/11.)
        for digit in DIGITS[:4]:
            p=(body.joint(digit+'_01'+suffix)-origin)*1000.
            length,width=p@along,p@across
            ridge=width*(.49+.51*np.clip(u/length,0.,1.))
            tendon=.77*np.exp(-((r-ridge)/4.7)**2)*ease((length-u)/17.)
            joint=1.05*np.exp(-((r-width)/8.4)**2-((u-length+5.)/8.8)**2)
            adjust+=gate*(tendon+joint)
    out=v+n*np.minimum(adjust,1.1)[:,None]*.001
    # The nail plate has its own inset topology, mirrored in the base OBJ.
    quads=ids[faces]
    nails=np.zeros(len(quads),bool)
    for offset in (0,6668):
        for i in range(5):
            pool=(np.r_[np.arange(8736,8748)+192*i,np.r_[9490:9493,9646:9649]+39*i]
                  if i<4 else np.arange(9434,9446))
            plate=np.isin(quads,pool-offset).all(1)
            if plate.sum()!=(10 if i<4 else 6):
                raise ValueError('Changed nail topology, reselect the ten plates')
            nails|=plate
            inner=(np.array([8746+192*i,8747+192*i,9492+39*i,9648+39*i]) if i<4
                   else np.array([9444,9445]))
            inset=np.isin(ids,inner-offset)
            out[inset]+=unitrow(n[faces[plate]].mean((0,1)))*.00032
    assert nails.sum()==92
    assert np.linalg.norm(out-v,axis=1).max()<.0012
    new_n=normals(out,triangles(faces))
    assert (new_n*n).sum(1).min()>.9
    return out,new_n,nails.astype('i')


def layout(v,faces,uv):
    packed=uv.copy()
    side=v[faces,0].mean(1)>0.
    forearm=uv[...,1].mean(1)>.5
    for left in (False,True):
        for wrist in (False,True):
            mask=(side==left)&(forearm==wrist)
            patch=uv[mask]
            packed[mask]=(patch-patch.min((0,1)))*(3.65 if wrist else 2.42)+[
                .5*left+(.10 if wrist else .015),.55 if wrist else .015]
    assert np.all((packed>.01)&(packed<.99))
    return packed


def lookup(body,points,normals,palm):
    """Use longitudinal phalanx coordinates for fingers, avoiding the gaps."""
    xy=np.zeros((len(points),2))
    weights=np.zeros(len(points))
    facing=-1 if palm else 1
    for k,(suffix,g) in enumerate((('_l',1),('_r',-1))):
        sel=np.flatnonzero(g*points[:,0]>.28)
        if not len(sel):
            continue
        v,n=points[sel],normals[sel]
        marks=np.asarray((PALM if palm else BACK)[k],float)
        def place(pos,w):
            better=w>weights[sel]
            xy[sel[better]]=pos[better]
            weights[sel[better]]=w[better]
        origin,along,across,back=frame(body,suffix,g)
        a,b=((v-origin)@np.stack([along,across]).T*1000).T
        t=(a/103).clip(0,1)
        u=b.clip(-35,43)
        centre=([410,1112] if palm else [364,1172])[k]
        x0=centre-g*facing*3.7*b.clip(-32,32)
        x1=np.interp(u,[-28,0,21,41],marks[:4,0])
        y1=np.interp(u,[-28,0,21,41],marks[:4,1])
        x1-=g*facing*4.*(u-u.clip(-28,41))
        y0=155 if palm else 205
        pos=np.c_[x0+(x1-x0)*t,y0+(y1-y0)*t]
        w=ease((a+8.)/18.)*ease((112.-a)/20.)*ease((45.-abs(b-2.))/9.)
        place(pos,w*ease((n@back*facing-.03)/.57))
        for i,name in enumerate(DIGITS):
            keys=[name+'_0'+str(m)+suffix for m in (1,2,3)]
            chain=[body.joint(label) for label in keys]+[body.joint(keys[-1],True)]
            plane=np.array([-.501*g,.513,.698]) if i==4 else back
            for m in range(3):
                axis=unitrow(chain[m+1]-chain[m])
                strip=unitrow(np.cross(plane,axis))*facing
                normal=np.cross(axis,strip)
                length=np.linalg.norm(chain[m+1]-chain[m])*1000.
                along,lat,h=((v-chain[m])@np.stack([axis,strip,normal]).T*1000.).T
                t=(along/length).clip(0,1)
                lat/=((11.,11.,10.,8.2,13.)[i]-(m+t)*.74)
                p0=marks[i,2*m:2*m+2]
                vector=marks[i,2*m+2:2*m+4]-p0
                off=lat.clip(-1,1)*marks[i,-1]*(1.-.6*t**3 if m==2 else 1.)
                pos=p0+t[:,None]*vector+off[:,None]*unitrow(vector[::-1]*[1,-1])
                w=ease((n@normal-.05)/.58)*ease((1.16-abs(lat))/.43)
                w*=ease((along+4.)/5)*ease((length+4.-along)/5)*ease((29.-abs(h))/9)
                if m==2 and not palm:
                    w*=ease((.38-t)/.18)
                place(pos,w)
    return xy,weights


def detail_plate(name):
    source=SOURCE/'Body'/(name+'.png')
    pixels=cv2.imread(str(source),cv2.IMREAD_COLOR)[:,:,::-1].astype('f')
    if pixels.shape!=(1024,1536,3):
        raise ValueError(f'Refit {source.name} to its own reference points')
    r,g,b=pixels.transpose(2,0,1)
    mask=((r-g>18)&(r-b>26)).astype('uint8')
    distance=cv2.distanceTransform(mask,cv2.DIST_L2,5)
    light=.299*r+.587*g+.114*b
    # Recover relief and small colour variations only. Lighting and finger
    # pose are different in the two photos. Average just the valid skin.
    def smooth(sigma):
        return (cv2.GaussianBlur(light*mask,(0,0),sigma)/
                np.maximum(.01,cv2.GaussianBlur(mask.astype('f'),(0,0),sigma)))
    low=smooth(13.)
    mid=smooth(2.1)
    detail=np.stack([((light-mid)/42.).clip(-1,1),
                     ((mid-low)/38.).clip(-1,1),distance],-1)
    return detail,hashlib.sha256(source.read_bytes()).hexdigest()


def nail_beds(body,data,nails,rgb,rough,height):
    """Map the short free edge, plate and cuticle on their existing UVs."""
    joints=[digit+'_03'+s for s,_ in LR for digit in DIGITS]
    bases=np.array([body.joint(j) for j in joints])
    tips=np.array([body.joint(j,True) for j in joints])
    axes=unitrow(tips-bases)
    # Reuse the exact face selection from the sculpt. Every texel has a
    # well-defined longitudinal coordinate, including the rotated thumbs.
    selected=np.repeat(nails.astype(bool),2)
    tri=data['tri'][selected]
    v=data['p']
    centres=v[tri].mean(1)
    label=np.linalg.norm(centres[:,None,:]-tips[None,:,:],axis=-1).argmin(1)
    coords=np.zeros((len(v),3))
    for i,d in enumerate(axes):
        ids=np.unique(tri[label==i])
        if len(ids)<9:
            raise ValueError('Unmatched digit '+joints[i])
        normal=unitrow(data['n'][ids].mean(0))
        across=unitrow(np.cross(d,normal))
        uv=v[ids]@np.column_stack((d,across))
        coords[ids,:2]=(uv-uv.min(0))/np.ptp(uv,axis=0)
    patch=dict(p=coords,n=data['n'],tri=tri,uv=data['uv'][selected])
    count=0
    for loc,p,_ in texels(patch,len(rgb)):
        y,x=p[:,:2].T
        x=x*2.-1.
        edge=ease((y+.094*x*x-.867)/.077)
        base=ease((.217-y-.102*x*x)/.09)
        side=ease((abs(x)-.62)/.38)
        light=.96+.016*np.cos(x*55.+y*2.7)+.013*np.sin(x*84.)-.24*side
        c=np.array([.528,.251,.19])+base[:,None]*[.047,.063,.058]
        colour=c+edge[:,None]*([.687,.49,.338]-c)
        rgb[loc]=light[:,None]*colour
        rough[loc]=.363+.08*side+.061*edge
        height[loc]=.052+.0082*np.cos(x*43.+y*3.5)-.044*side
        count+=len(p)
    if count<1000:
        raise ValueError('Nail atlas is missing detail')
    return count


def bake(body,v,n,faces,uv,nails,folder,size=2048):
    plates=[detail_plate(name) for name in ('Hands','Palms')]
    data=dict(uv=uv[:,[[0,1,2],[0,2,3]]].reshape(-1,3,2),tri=triangles(faces),p=v,n=n)
    # Use one repeatable tangent-space material in Blender and Unreal.
    filled=np.zeros((size,size),bool)
    rgb=np.zeros((size,size,3),'f')
    height=np.zeros((size,size),'f')
    rough=np.zeros_like(height)
    rng=np.random.default_rng(1150)
    hits=[0,0]
    for loc,p,normal in texels(data,size):
        filled[loc]=True
        albedo=np.broadcast_to([.493,.213,.116],p.shape).copy()
        pores=rng.normal(0.,.013,len(p))
        depth=pores*1.56
        gloss=.54+pores
        for suffix,g in LR:
            org,axis,r,back=frame(body,suffix,g)
            h=ease((-normal@back+.18)/.83)*ease(((p-org)@axis+.021)/.067)
            albedo+=h[:,None]*[.043,.04,.027]
            for digit in DIGITS:
                for j in ('01','02','03'):
                    joint=body.joint(digit+'_'+j+suffix)
                    d2=np.sum((p-joint)**2,axis=1)
                    warm=np.exp(-d2/(.00038 if j=='01' else .00017))
                    albedo+=warm[:,None]*[.022,-.014,-.004]
        for idx,(detail,_) in enumerate(plates):
            xy,w=lookup(body,p,normal,bool(idx))
            mask=w>0.
            if not np.any(mask):
                continue
            fine,crease,margin=sample(detail,xy[mask]).T
            scale=w[mask]*ease((margin-4.)/2.)
            hits[idx]+=int((scale>.12).sum())
            albedo[mask]*=(1.+scale*(.35*fine+.41*crease))[:,None]
            depth[mask]+=scale*(.21*fine+.37*crease)
            gloss[mask]-=scale*(.08*fine+.073*crease)
        rgb[loc]=albedo*(1.+pores[:,None])
        height[loc]=depth
        rough[loc]=gloss
    assert min(hits)>.14*filled.sum(),hits
    nail_texels=nail_beds(body,data,nails,rgb,rough,height)
    nearest=tuple(distance_transform_edt(~filled,return_distances=False,return_indices=True))
    # Fill across UV boundaries before taking derivatives. +Y is down on
    # the DirectX normal map. The Blender reader converts the green channel.
    red=rgb[nearest].clip(.001,1.)
    dy,dx=np.gradient(cv2.GaussianBlur(height[nearest],(3,3),.61))
    bumps=unitrow(np.stack([-dx,-dy,np.ones_like(dx)],-1))
    channels=np.stack([np.ones_like(rough),rough[nearest],np.zeros_like(rough)],-1)
    encoded=np.where(red<.0031308,12.92*red,1.055*red**(1./2.4)-.055)
    folder.mkdir(exist_ok=True,parents=True)
    for suffix,values in [('C',encoded),('N',.5+.5*bumps),('M',channels)]:
        target=folder/('Palm_'+suffix+'.png')
        if not cv2.imwrite(str(target),np.rint(values[...,::-1].clip(0.,1.)*255.).astype('uint8')):
            raise OSError(target)
    print('Hand texels',int(filled.sum()),'dorsal and palm detail',hits)
    return dict(size=size,pixels=int(filled.sum()),nail_texels=nail_texels,accepted=hits,photos=[p[1] for p in plates])


def build(body,ids,mask,out):
    f=out['Hands_f']
    v,n,nails=sculpt(body,ids,f)
    uv=layout(v,f,body.uv[body.uvw[:,::-1][mask]])
    out.update(Hands_v=v.astype('f'),Hands_uv=uv.astype('f'),Hands_nails=nails,
               Hands_tint=np.ones((len(v),4),'f'))
    inputs=hashlib.sha256()
    for a in (v,n,f,uv):
        inputs.update(np.ascontiguousarray(a))
    for file in (SOURCE/'Body/Hands.png',SOURCE/'Body/Palms.png',__file__):
        inputs.update(Path(file).read_bytes())
    maps=STUDY/'Textures'
    receipt=STUDY/'hand-bake.json'
    sha=inputs.hexdigest()
    if receipt.is_file():
        previous=json.loads(receipt.read_text())
        if previous['input']==sha and all((maps/key).is_file() and
                hashlib.sha256((maps/key).read_bytes()).hexdigest()==value
                for key,value in previous['outputs'].items()):
            return previous
    report=bake(body,v,n,f,uv,nails,maps)
    report.update(input=sha,outputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                                     for p in maps.glob('Palm_?.png')})
    receipt.write_text(json.dumps(report,indent=2),'utf8')
    return report
