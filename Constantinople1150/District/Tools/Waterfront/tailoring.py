"""Dress the waterfront resident on the same fitted figure as the portrait."""
import json
import numpy as np
from form import anatomy, STUDY, skin
from motion import Pose, LR, motion, ease
from tailor import Outfit
from stonework import surfaces
from cloth import finish
from hand_surface import build as fit_hands


def influences(w):
    idx=np.argsort(-w,axis=1)[:,:4]
    ratios=np.take_along_axis(w,idx,axis=1)
    total=ratios.sum(axis=1,keepdims=True)
    assert total.min()>.65
    q=np.rint(ratios*255./total).astype('i')
    q[:,0]+=255-q.sum(axis=1)
    assert q.min()>=0 and q.max()<=255
    return idx.astype('i'),q.astype('uint8')


def stand(h):
    pose=Pose(h)
    for s,g in LR:
        pose.arm(s,g,-9.+g*1.43,24.-g*3.5,13.3,1.,roll=13.1+g*3.,curl=14.8+g*1.2,wrist=-7.4)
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
    payload['Hands_f']=inverse.reshape(-1,4).astype('i')
    hand_report=fit_hands(body,ids,mask,payload)
    print('Anatomical nail faces',payload['Hands_nails'].sum())
    payload['Hands_bones'],payload['Hands_weights']=influences(h.W[ids])
    payload['ids']=head['ids']
    print('Hands',len(ids),'vertices. Rig',len(h.names),'joints')
    data=dict(bones=h.names,tracks=tracks,parts=parts,hands=hand_report,materials={k:surfaces[k] for k in parts})
    np.savez(STUDY/'body.npz',**payload)
    (STUDY/'body.json').write_text(json.dumps(data,indent=2),'utf-8')


if __name__=='__main__':
    main()
