"""Bake the portrait photographs in object space on the evaluated Blender cage.

The material is fixed on the mesh. Each texel gets a visibility test from its
source camera. No camera projection is needed at render or export time.
"""
import argparse
import json
import cv2
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
from cameras import PHOTOS, SIZE, basis, marks, project
from form import STUDY, SOURCE, anatomy, ease, unitrow
from sight import rtcore_scene, TriangleMesh

cv2.setNumThreads(5)


def sample(image, xy):
    # Chunk maps to stay below the OpenCV dimension limit.
    return np.vstack([cv2.remap(image,t[:,None].astype('f'),None,cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_REPLICATE).reshape(len(t),-1)
                      for t in np.array_split(xy,len(xy)//28000+1)])


def photograph(name, cam, features,vertices):
    raw = cv2.imread(str(SOURCE/(name+'.png')))
    assert raw.shape == (SIZE[1],SIZE[0],3)
    rgb = raw[:,:,::-1].astype('f')/255.
    # Suppress the broad cast from the large window. Keep local creases,
    # chromatic detail, skin and lip variation. Avoid amplifying dark hair.
    g = rgb[:,:,1]
    light = cv2.GaussianBlur(g,(0,0),31.)
    gain = np.clip((.57/np.maximum(light,.21))**.69,.82,1.215)
    rgb *= gain[:,:,None]
    # Align each photograph's observed feature locations to the *same* 3D
    # points. Correct only the residual lens and generation discrepancies.
    obs = np.array([t or (0.,0.) for t in PHOTOS[name]])
    ok = obs[:,0]>0
    src = project(features[ok],cam)
    bounds=np.array([[0,0],[0,1447],[1085,0],[1085,1447],[540,50],[540,1380]])
    target=obs[ok]
    # Follow the outer helix and lobe as well as the original top/bottom.
    # Sample a few pixels in from the outline to avoid bringing the dark
    # backdrop onto the rim. Distant cartilage uses the near-side profile.
    ears={'ProfileRight':[(227,633),(228,692),(249,735),(286,814),(342,871),(394,886),(410,864)],
          'ProfileLeft':[(851,660),(851,717),(840,756),(806,841),(743,895),(691,907),(663,885)],
          'ThreeQuarterRight':[(106,639),(106,690),(119,744),(155,820),(216,878),(280,880),(291,853)],
          'ThreeQuarterLeft':[(1001,658),(1002,705),(987,757),(960,844),(919,893),(866,901),(842,879)]}
    if name in ears:
        ids=np.array([12038,12018,12039,12030,12028,12019,12013])-(6599 if 'Left' in name else 0)
        target=np.vstack((target,ears[name]))
        src=np.vstack((src,project(vertices[ids],cam)))
    offsets=RBFInterpolator(np.vstack((src,bounds)),np.vstack((target-src,0.*bounds)),
                            kernel='thin_plate_spline',smoothing=725.)
    j,i=np.mgrid[:1448:5,:1086:5]
    flow=offsets(np.column_stack((i.flatten(),j.flatten()))).reshape(*j.shape,2)
    flow=cv2.resize(flow.astype('f'),SIZE,interpolation=cv2.INTER_CUBIC)
    # Erase sclera and iris from the skin sampling region. Lids remain part
    # of the head. Globes, iris, pupil and wet rims are separate 3D surfaces.
    if name=='Front':
        mask=np.zeros(g.shape,'uint8')
        for path in [[(300,622),(335,596),(382,583),(413,586),(451,603),(478,626),
                      (419,638),(375,639),(335,634)],
                     [(630,626),(679,600),(708,590),(748,594),(788,613),(812,637),
                      (774,642),(726,646),(677,642)]]:
            cv2.fillPoly(mask,[np.array(path,dtype='i')],1)
        dilated=cv2.dilate(mask,np.ones((11,9),'uint8'))
        for j in range(3):
            rgb[:,:,j]=cv2.inpaint(rgb[:,:,j],dilated,8.,cv2.INPAINT_NS)
        # Fine hairs below the hairline are replaced with actual flyaways.
        j,i=np.mgrid[:SIZE[1],:SIZE[0]]
        weight=ease((j-145.)/62.)*ease((342.-j)/65.)*ease((162.-abs(i-552.))/55.)
        rgb+=weight[:,:,None]*(rgb[352+np.abs((j%83)-41),i]-rgb)
    return rgb,flow


def scene_for(v,f):
    scene=rtcore_scene.EmbreeScene()
    shape=TriangleMesh(scene,np.ascontiguousarray(v,'f'),np.ascontiguousarray(f,'i'))
    return scene,shape


def texels(data,size):
    uv=data['uv'].reshape(-1,2)
    v=np.column_stack((uv,np.zeros(len(uv))))
    scene,shape=scene_for(v,np.arange(len(v)).reshape(-1,3))
    tri=data['tri']
    for start in range(0,size,64):
        yy,xx=np.mgrid[start:min(size,start+64),:size].reshape(2,-1)
        src=np.column_stack(((xx+.5)/size,1.-(yy+.5)/size,np.ones(len(xx)))).astype('f')
        rays=np.zeros_like(src)
        rays[:,2]=-1.
        h=scene.run(src,rays,output=True)
        ok=h['geomID']>=0
        if not ok.any():
            continue
        f=tri[h['primID'][ok]]
        u,v=h['u'][ok],h['v'][ok]
        w=np.stack((1.-u-v,u,v),axis=1)
        p,n=(np.einsum('ij,ijk->ik',w,data[field][f]) for field in ('p','n'))
        yield (yy[ok],xx[ok]),p,unitrow(n)


def bake(size):
    params=json.loads((STUDY/'views.json').read_text())
    a,origin=anatomy()
    vertices=(a.V-origin)*1000.
    features=marks(vertices)
    views={name:photograph(name,cam,features,vertices) for name,cam in params.items()}
    # Band-limited pigment. Two incommensurate planes give the unobserved
    # nape and throat small, non-mirrored changes in tone without a seam.
    rng=np.random.default_rng(3697)
    grain_map=np.zeros((2048,2048),'f')
    for dim,weight in [(2048,.016),(851,.014),(419,.0087),(195,.007),(53,.009)]:
        grain_map+=cv2.resize(rng.normal(size=(dim,dim)).astype('f'),
                             (2048,2048),interpolation=cv2.INTER_CUBIC)*weight
    with np.load(STUDY/'surface.npz') as archive:
        data=dict(archive)
    scene,shape=scene_for(data['p'],data['tri'])
    out=np.zeros((size,size,3),'f')
    mask=np.zeros(out.shape[:2],bool)
    rough=np.zeros(out.shape[:2],'f')
    attenuation=np.ones_like(rough)
    for idx,p,n in texels(data,size):
        mask[idx]=True
        x,y,z=p.T
        ax=abs(x)
        # Occlusion-safe fallbacks on neck, interior mouth and under hair.
        col=np.broadcast_to([.724,.486,.364],p.shape).copy()
        weight=np.ones(len(x))*.002
        col*=weight[:,None]
        side=ease((ax-38.)/28.)+ease((-y-4.)/43.)
        nosewall=ease((abs(n[:,0])-.40)/.46)*ease((28.-ax)/9.)*ease((-z-6.)/12.)*ease((z+54.)/6.)
        side=np.maximum(side,.92*nosewall)
        side=np.minimum(side,1.)
        far=ease((-y-26.)/34.)
        ear=ease((ax-67.)/11.)*ease((-y-45.)/15.)*ease((y+110.)/12.)*ease((z+69.)/9.)*ease((15.-z)/12.)
        for name,cam in params.items():
            yaw,pitch,d=cam[:3]
            eye=basis(yaw,pitch)[2]*d
            if name=='Front':
                strength=1.-side
            else:
                strength=side*(far if 'Profile' in name else 1.-far)*(x*yaw>0.)
            direction=unitrow(eye-p)
            cosine=np.sum(n*direction,axis=1)
            angle=ease((cosine-.045)/.44)
            ear_weight=np.maximum(0.,cosine)**4*ease((cosine-.35)/.24)
            if name!='Front':
                ear_weight*=(x*yaw>0.)
            strength=(strength*angle*(1.-ear)+ear*ear_weight)*ease((z+121.)/28.)*ease((y+149.)/42.)
            select=np.where(strength>.00005)[0]
            if not len(select):
                continue
            hits=scene.run(np.ascontiguousarray(p[select]+.11*n[select],'f'),
                           np.ascontiguousarray(direction[select],'f'))
            select=select[hits<0]
            if not len(select):
                continue
            image,flow=views[name]
            xy=project(p[select],cam)
            xy+=sample(flow,xy)
            rgb=sample(image,xy)
            edge=ease(np.minimum(xy,np.asarray(SIZE)-1.-xy).min(1)/18.)
            contrib=strength[select]*edge
            col[select]+=rgb*contrib[:,None]
            weight[select]+=contrib
        col/=weight[:,None]
        # Roll into the neck below the jaw. The reference crops do not
        # cover the nape, the underside of the jaw or the collar opening.
        coverage=ease((z+120.)/24.)*ease((y+148.)/36.)
        detail=.016*np.sin(z*.055+x*.034)+.009*np.cos(y*.11+x*.071)
        nape=np.array([.776,.553,.41])+detail[:,None]
        col=nape+coverage[:,None]*(col-nape)
        # Suppress secondary projections of the ear onto the neck behind it.
        behind=ease((74.-ax)/12.)*ease((-y-54.)/19.)*ease((z+95.)/29.)*ease((-z-16.)/24.)
        col+=(nape*.86-col)*behind[:,None]
        # Avoid re-creating an inner ridge from a grazing view of the
        # original ear. Let the cartilage and the lobe supply the shadows.
        lobe=ear*ease((-z-25.)/17.)
        warm=np.array([.751,.472,.351])+detail[:,None]
        col+=(warm-col)*(ear*.42+lobe*.405)[:,None]
        attenuation[idx]=1.-.73*ear
        # Soft skin in the orbit, inside the mouth and behind the groom.
        orbit=np.hypot((ax-31.)/18.,(z+1.)/7.)
        inner=ease((-y+5.)/5.)*ease((1.14-orbit)/.16)
        col=col*(1-inner[:,None])+np.array([.55,.268,.213])*inner[:,None]
        # Remove the reflection at the edge of the eyelid. It would stretch
        # down over the eye during a blink, staying fixed as the lights move.
        lid=ease((1.19-orbit)/.46)*ease(y/10.)*ease((z-.027*x+1.5)/2.5)
        col+=lid[:,None]*(np.array([.694,.424,.306])-col)*.84
        lip=ease((29.-ax)/6.)*ease((-z-62.)/6.)*ease((z+89.)/7.)
        mouth=lip*(idx[0]>size*.67)*(idx[1]>size*.648)
        col=col*(1-mouth[:,None])+np.array([.205,.049,.046])*mouth[:,None]
        beard=ease((-z-32.)/22.)*ease((y+68.)/14.)*(1-lip)
        scalp=ease((z-64.)/21.)+ease((-y-98.)/25.)*ease((z+71.)/16.)
        shade=ease((.41-col[:,1])/.24)*np.maximum(beard,ease(scalp))
        col+=shade[:,None]*(np.array([.252,.139,.089])-col)*.49
        # The fine moustache is built out of strands. Soften the directional
        # pigment underneath it, especially near the corners of the mouth.
        stache=ease((36.-abs(x+3.))/11.)*ease((y-4.)/14.)*ease((-z-49.)/6.)*ease((z+74.)/9.)
        roots=ease((.474-col[:,1])/.29)*stache
        col+=roots[:,None]*np.array([.127,.072,.045])
        attenuation[idx]*=1.-.38*stache
        # Lower lip and the warm lower waterline.
        vermilion=np.exp(-((x+3.)/19.)**4-((z+77.)/6.)**4)*ease((y-16.)/9.)
        col*=1.+np.array([-.058,-.238,-.141])*vermilion[:,None]
        # A narrow fold and the scalloped shadow of the upper lid. Vary
        # pigment along the fold instead of baking a specular line.
        t=(ax-31.)/16.
        fold=z-.028*x+4.1*t*t-5.46
        crease=np.exp(-t**4-(fold/.93)**2)*ease((y-5.)/6.)
        col*=1.-crease[:,None]*np.array([.064,.101,.117])
        # Soft shadow of the root bed, including the unseen rear of the head.
        root=ease((-y-96.)/17.)*ease((z+66.)/24.)
        root=np.maximum(root,ease((z-76.)/14.)*ease((-y+17.)/22.))
        col+=root[:,None]*(np.array([.133,.083,.048])-col)*.936
        # Keep the photographed eyebrow pigment as a softer layer under hair.
        brow=ease((61.-ax)/8.)*ease(y/6.)*ease((z-4.)/4.)*ease((26.-z)/5.)
        col+=brow[:,None]*ease((.36-col[:,1])/.27)[:,None]*np.array([.047,.028,.012])
        # A low, rose-tinted capillary line under the lower lid.
        orbit=np.exp(-((ax-31.)/15.)**4-((z-.027*x+5.9)/1.73)**2)*ease(y/6.)
        col*=1.+orbit[:,None]*np.array([.055,-.073,-.051])
        cheek=np.exp(-((ax-42.)/26.)**2-((z+27.)/16.)**2)*ease((y+16.)/24.)
        ridge=np.exp(-((x/15.)**2+((z+25.)/23.)**2))*ease(y/23.)
        col*=1.+np.array([.003,-.064,-.058])*(cheek+.96*ridge)[:,None]
        col*=np.array([1.,.983,.954])
        # Add small changes in tone and a local freckle to the
        # unphotographed neck. Millimetre-scale variation stays on the UVs.
        neck=ease((-z-87.)/32.)*ease((-y+22.)/36.)
        a=sample(grain_map,np.column_stack((978.+7.9*x+2.05*(y+105.),1038.+6.*(z+122.)-1.8*x)))
        b=sample(grain_map,np.column_stack((1165.+7.66*(y+102.)-3.1*x,1022.+8.8*(z+138.)+.97*y)))
        col+=(a*.65+b*.57)*(neck+.59*behind+.54*ear)[:,None]
        mole=np.exp(-((x-53.)/1.5)**2-((z+114.)/1.27)**2-((y+99.)/8.)**2)
        col*=1.-.32*mole[:,None]
        out[idx]=np.clip(col,0.,1.)
        nose=np.exp(-((x/19.)**2+((z+28.)/28.)**2))*ease(y/23.)
        rough[idx]=.554-.085*nose+.117*shade-.019*lip-.081*orbit+.038*lid
    # Extend the baked borders for filtering at chart seams.
    near=distance_transform_edt(~mask,return_distances=False,return_indices=True)
    out=out[tuple(near)]
    rough=rough[tuple(near)]
    attenuation=attenuation[tuple(near)]
    g=out[:,:,1]
    high=(g-cv2.GaussianBlur(g,(0,0),size/820.))*attenuation
    rng=np.random.default_rng(1150)
    grain=rng.normal(size=rough.shape).astype('f')
    grain-=cv2.GaussianBlur(grain,(0,0),.82)
    out+=high[:,:,None]*.48
    relief=.5+1.64*high+.052*grain
    rough=rough-.31*high-.015*grain
    directory=STUDY/'Textures'
    directory.mkdir(exist_ok=True)
    for name,pixels in [('Face',out[:,:,::-1]),('Height',relief),('Roughness',rough)]:
        path=directory/(name+'.png')
        assert cv2.imwrite(str(path),np.clip(pixels*255.+.5,0.,255.).astype('uint8'))
    print('Atlas:',size,'square,',mask.sum(),'mapped texels')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--size',type=int,default=4096)
    bake(parser.parse_args().size)
