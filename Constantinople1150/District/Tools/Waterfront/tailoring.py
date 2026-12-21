"""Dress the waterfront resident on the same fitted figure as the portrait."""
import json
import numpy as np
from form import anatomy, STUDY, skin
from motion import Pose, LR, motion, ease
from tailor import Outfit
from stonework import surfaces
from cloth import finish
from figure import unitrow


def influences(w):
    idx=np.argsort(-w,axis=1)[:,:4]
    ratios=np.take_along_axis(w,idx,axis=1)
    total=ratios.sum(axis=1,keepdims=True)
    assert total.min()>.65
    q=np.rint(ratios*255./total).astype('i')
    q[:,0]+=255-q.sum(axis=1)
    assert q.min()>=0 and q.max()<=255
    return idx.astype('i'),q.astype('uint8')


def hands(body,ids):
    """Shade the actual phalanges and cuticles across both mirrored hands."""
    v=body.V[ids]
    rgb=np.broadcast_to([.411,.187,.11],v.shape).copy()
    nail=np.zeros(len(v))
    for suffix,sign in LR:
        side=body.joint('pinky_01'+suffix)-body.joint('index_01'+suffix)
        hand=body.joint('hand'+suffix)
        center=body.joint('middle_01'+suffix)-hand
        back=sign*unitrow(np.cross(side,center))
        span=unitrow(np.cross(center,back))
        a=(v-hand)@unitrow(center)
        b=sign*(v-hand)@span
        dorsum=ease(((v-hand)@back+.003)/.019)*ease((.094-a)/.032)*ease((a+.002)/.033)
        vein=.0
        for branch in [-.021,.005,.019]:
            route=branch+.0043*np.sin(118.*a+.7*sign+42.*branch)+branch*(a-.056)
            vein+=np.exp(-((b-route)/.0045)**2)
        rgb-=dorsum[:,None]*vein[:,None]*np.array([.068,.015,.002])
        for digit in ['index','middle','ring','pinky','thumb']:
            name=digit+'_03'+suffix
            base,tip=body.joint(name),body.joint(name,True)
            axis=unitrow(tip-base)
            normal=sign*unitrow(np.cross(side,axis))
            if digit=='thumb':
                normal=unitrow(np.cross(axis,[sign*.86,0.,sign*(-.3)]))*-sign
                normal=unitrow(normal+[-.24*sign,0.,0.])
            extent=np.linalg.norm(tip-base)*1e3
            strip=unitrow(np.cross(normal,axis))
            length=(v-base)@axis*1e3
            tall=(v-base)@normal*1e3
            across=(v-base)@strip*1e3
            weight=body.W[ids,body.bones[name]]
            region=(weight>.24)&(length>extent*.44)
            cap=np.percentile(tall[region],94.)
            middle=np.median(across[region&(tall>cap-2.5)])
            t=(length-extent*.81)/(.34*extent)
            radius={'pinky':4.95,'thumb':7.25}.get(digit,5.95)
            u=(across-middle)/radius
            coverage=ease((1.39-u**4-t**4)/.88)*ease((tall-cap+4.4)/2.5)*ease(weight/.43)
            nail=np.maximum(nail,coverage)
            # Local reddish pads, darker creases and pressure at the joints.
            for j in ['01','02','03']:
                joint=body.joint(digit+'_'+j+suffix)
                q=(v-joint)*1e3
                r=np.linalg.norm(q,axis=1)
                glow=np.exp(-(r/(18. if j=='01' else 12.4))**2)
                crease=np.exp(-((q@axis)/1.95)**2)*ease((19.-r)/8.)
                rgb+=glow[:,None]*np.array([.052,-.045,-.02])
                rgb-=crease[:,None]*np.array([.092,.047,.032])
            rgb+=weight[:,None]*np.array([.024,-.022,-.014])
            keratin=np.array([.515,.249,.195])+ease((t-.47)/.39)[:,None]*[.052,.102,.084]
            rgb+=coverage[:,None]*(keratin-rgb)
    rgba=np.column_stack((np.clip(rgb,.02,1.),np.ones(len(rgb))))
    return rgba.astype('f'),nail


def stand(h):
    pose=Pose(h)
    for s,g in LR:
        pose.arm(s,g,-9.+g*1.43,24.-g*3.5,13.3,1.,roll=13.1+g*3.,curl=30.+g*4.,wrist=-7.4)
    ankles=[h.a.joint('foot'+s).copy() for s,g in LR]
    for point,g in zip(ankles,(1,-1)):
        point[0]=.126*g
        point[1]=.025*g
        point[2]+=.011
    pose.legs(ankles,7.,[0.,0.])
    return pose.solve()


def take(h):
    tracks=[]
    samples=[]
    for name,count,duration in [('Portrait',1,1.),('Idle',96,5.8),('Walk',48,1.06)]:
        tracks.append(dict(name=name,count=count,seconds=duration))
        for k in range(count):
            if name=='Portrait':
                p=stand(h)
            else:
                p=motion(h,k/count,name,'Waterfront')
            samples.append(p.local())
    return tracks,np.stack(samples)


def main():
    body,origin=anatomy()
    # The named traveller pattern opts out of street face randomisation.
    # Supply the new face and proportions *before* measuring the garment.
    suit=Outfit('Wayfarer',body,skin=6,dye=0x883133,band=0x993e32,lining=0x59483c,
                leather=0x573628,hair=0x30201a,eyes=0x5c351a)
    suit.name='Waterfront'
    suit.cut.work=True
    suit.cut.ornate=False
    suit.cut.sash=False
    suit.cut.bound=False
    suit.cut.cream=np.array([.796,.661,.492])
    suit.trunk(.486,False,True,True)
    suit.cut.work=False
    suit.sleeves(False)
    suit.boots(.262)
    finish(suit)
    h=suit.rig
    head=skin(body,origin)
    payload={'heads':h.H,'parents':h.P}
    face=h.W[head['ids']].copy()
    face=(1.-ease(((head['skin'][:,2]-origin[2])+.134)/.047)[:,None])*face
    face[:,h.b['head']]+=1.-face.sum(axis=1)
    payload['Face_bones'],payload['Face_weights']=influences(np.maximum(face,0.))
    tracks,payload['poses']=take(h)
    parts=[]
    for key,v,w,uv,f,rgba,n in suit.data():
        parts.append(key)
        uv=uv.copy()
        uv[:,1]=1.-uv[:,1]
        ids,weights=influences(w)
        for field,value in dict(v=v.astype('f'),uv=uv.astype('f'),f=f,rgba=rgba,
                                 bones=ids,weights=weights,n=n.astype('f')).items():
            payload[key+'_'+field]=value
        print(key,len(v),len(f))
    # Welded hand loops retain the anatomical fingers and all phalanges.
    q=body.quads()
    mask=np.zeros(len(q),bool)
    for s,g in LR:
        mask|=g*(body.V[q].mean(axis=1)[:,0]-body.joint('hand'+s)[0])>-.066*suit.k
    ids,inverse=np.unique(q[mask],return_inverse=True)
    payload['Hands_v']=body.V[ids].astype('f')
    payload['Hands_f']=inverse.reshape(-1,4).astype('i')
    payload['Hands_tint'],nails=hands(body,ids)
    payload['Hands_nails']=(nails[payload['Hands_f']].mean(1)>.33).astype('i')
    print('Nail faces',payload['Hands_nails'].sum())
    payload['Hands_uv']=body.uv[body.uvw[:,::-1][mask]]
    payload['Hands_bones'],payload['Hands_weights']=influences(h.W[ids])
    payload['ids']=head['ids']
    print('Hands',len(ids),'vertices. Rig',len(h.names),'joints')
    data=dict(bones=h.names,tracks=tracks,parts=parts,materials={k:surfaces[k] for k in parts})
    np.savez(STUDY/'body.npz',**payload)
    (STUDY/'body.json').write_text(json.dumps(data,indent=2),'utf-8')


if __name__=='__main__':
    main()
