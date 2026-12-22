"""Dress the waterfront resident on the same fitted figure as the portrait."""
import json
import numpy as np
from form import anatomy, STUDY, skin
from figure import unitrow, vector_rotation
from motion import Pose, LR, motion, ease
from tailor import Outfit
from stonework import surfaces
import fibre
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
    a=h.a
    # Flex in the plane of this palm, independent of thumb abduction.
    # Absolute yaw and flexion of the three phalanges in the portrait.
    targets=(('index',(2,14,16),(25,49,62)),
             ('middle',(0,10,13),(27,54,68)),
             ('ring',(5,-4,-4),(30,57,72)),
             ('pinky',(9,-20,-29),(33,57,73)),
             ('thumb',(-51,-25,8),(40,22,18)))
    for s,g in LR:
        pose.arm(s,g,-9.+g*1.43,24.-g*3.5,16.5-.8*g,1.,roll=13.1+g*3.,curl=0.,wrist=-7.4)
        d=unitrow(a.joint('middle_01'+s)-a.joint('hand'+s))
        b=g*unitrow(np.cross(a.joint('pinky_01'+s)-a.joint('index_01'+s),d))
        frame=pose.R[h.b['hand'+s]]@np.column_stack((d,g*np.cross(d,b),b))
        for finger,yaws,bends in targets:
            for j,(yaw,bend) in enumerate(zip(yaws,bends),1):
                key=f'{finger}_0{j}{s}'
                R=pose.R[h.P[h.b[key]]]
                y,t=np.radians([yaw,bend])
                goal=frame@[np.cos(t)*np.cos(y),np.cos(t)*np.sin(y),-np.sin(t)]
                pose.bone(key,vector_rotation(R@(a.joint(key,True)-a.joint(key)),goal)@R,world=True)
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
    # Use the fitted hand as the resting influence in the two unarmed
    # review clips. Live weapon grips still come from the original driver.
    samples=np.stack(samples)
    fingers=[i for i,key in enumerate(h.names) if key.partition('_')[0] in
             ('thumb','index','middle','ring','pinky')]
    q=samples[1:,fingers,:4]
    rest=samples[0,fingers,:4]
    q*=np.where((q*rest).sum(2,keepdims=True)<0.,-1.,1.)
    q=.39*q+.61*rest
    samples[1:,fingers,:4]=q/np.linalg.norm(q,axis=2,keepdims=True)
    return tracks,samples


def sections(suit):
    # Outfit.data groups draw calls by material. Keep named ranges so
    # fit tests can isolate the shoe or bag without guessing vertex IDs.
    tags={i:tag for tag,indices in suit.pieces.items() for i in indices}
    counts={}
    groups={}
    for i,(mat,v,_,_,f,*_) in enumerate(suit.buffers):
        start,first=counts.get(mat,(0,0))
        counts[mat]=(start+len(v),first+len(f))
        tag=tags[i]
        rows=groups.setdefault(tag,[])
        if rows and rows[-1][0]==mat and rows[-1][2]==start:
            rows[-1][2]=start+len(v)
            rows[-1][4]=first+len(f)
        else:
            rows.append([mat,start,start+len(v),first,first+len(f)])
    return groups


def main():
    body,origin=anatomy()
    # The named traveller pattern opts out of street face randomisation.
    # Supply the new face and proportions *before* measuring the garment.
    suit=Outfit('Wayfarer',body,skin=6,dye=0x974f44,band=0x934133,lining=0x695245,
                leather=0x88604a,hair=0x30201a,eyes=0x5c351a)
    suit.name='Waterfront'
    suit.cut.work=True
    suit.cut.ornate=False
    suit.cut.sash=False
    suit.cut.bound=False
    suit.cut.cream=np.array([.796,.661,.492])
    suit.cut.waist-=.061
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
    data=dict(bones=h.names,tracks=tracks,parts=parts,hands=hand_report,
              sections=sections(suit),materials=fibre.materials(parts,surfaces),fabrics=fibre.bake(STUDY))
    np.savez(STUDY/'body.npz',**payload)
    (STUDY/'body.json').write_text(json.dumps(data,indent=2),'utf-8')


if __name__=='__main__':
    main()
