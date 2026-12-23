"""Project the actual current baked surfaces without simplifying landmark bearings.
Pass the scene folder, output basename, camera XYZ yaw, horizontal field, width, culling, aspect (0 for a strip) and library path.
"""
import ctypes as C
import hashlib
from pathlib import Path
import sys,math,json
from collections import defaultdict
import numpy as np
import cv2

src=Path(sys.argv[1])
prefix=Path(sys.argv[2])
x,y,z,yaw,hfov=map(float,sys.argv[3:8])
w=int(sys.argv[8])
use_lod=bool(int(sys.argv[9]))
cam=np.array([x,y,z])
az=math.radians(yaw)
f=.5*w/math.tan(math.radians(hfov/2))
aspect=float(sys.argv[10])
h=round(w/aspect) if aspect else int(f*.176)
horizon=h*.5 if aspect else round(f*.14)
frame=np.array([[math.cos(az),math.sin(az),0.],[-math.sin(az),math.cos(az),0.],[0.,0.,1.]])
trace=C.CDLL(str(Path(sys.argv[11]).resolve(strict=True))).trace
ptr=C.c_void_p
trace.argtypes=[C.c_int,C.c_int,C.c_double,C.c_double,ptr,C.c_int,ptr,C.c_int,ptr,C.c_int,ptr,C.c_int]
trace.restype=None
dtype=np.dtype([('inverse','f4'),('id','i4'),('slot','i4'),('light','f4')])
screen=np.zeros((h,w),dtype=dtype)
descr=(src/'world.json').read_bytes()
j=json.loads(descr)
byname=defaultdict(list)
for a in j['actors']:
    k=a[0]
    if j['meshes'][k]['proxy'] or k=='GalataTower': continue
    byname[k].append(a[1:9])
names=['Sky'];lookup=[]
total=placements=0
for k,rows in byname.items():
    rec=j['meshes'][k]
    vals=np.array(rows,float)
    r=np.radians(vals[:,3]); M=np.zeros((len(vals),3,3))
    M[:,0,0]=M[:,1,1]=np.cos(r)
    M[:,0,1]=-np.sin(r);M[:,1,0]=np.sin(r);M[:,2,2]=1.
    M=M*vals[:,None,4:7]
    R=frame@M
    T=(vals[:,:3]-cam)@frame.T
    lo,hi=np.array(rec['bbox'])
    c=T+R@((hi+lo)*.5);rad=np.abs(R)@((hi-lo)*.5)
    bx=c+rad;bn=c-rad
    ok=(bx[:,0]>.2)&(np.abs(c[:,1])-rad[:,1]<=bx[:,0]*w/(2*f))&(bx[:,2]>-bx[:,0]*(h-horizon)/f)&(bn[:,2]<bx[:,0]*horizon/f)
    if use_lod:ok&=(vals[:,7]==0)|(np.linalg.norm(c,axis=1)<=vals[:,7]+np.linalg.norm(rad,axis=1))
    if not ok.any():continue
    matrix=np.ascontiguousarray(np.concatenate((R[ok],T[ok,:,None]),axis=2),'f8')
    path=src/(k+'.regia')
    b=path.read_bytes()
    tag,nv,nf,nm=map(int,np.frombuffer(b,'<i4',4))
    if tag!=115023 or nf!=rec['triangles'] or nv<1 or nf<1:
        raise ValueError(f'Invalid source mesh header in {path}')
    v=np.frombuffer(b,'u1',44*nv,16)
    indices=np.frombuffer(b,'<i4',4*nf,16+44*nv).reshape(-1,4)
    mats=rec['materials']
    # The projection library accepts contiguous native arrays. Validate the
    # indices before handing a raw pointer to the rasterizer.
    if indices.min()<0 or indices[:,:3].max()>=nv or indices[:,3].max()>=len(mats):
        raise ValueError(f'Invalid face or material index in {path}')
    invalid=[i for i,n in enumerate(mats) if j['materials'][n].get('thin') or j['materials'][n].get('waves') or j['materials'][n].get('fire')]
    if invalid:indices=indices[~np.isin(indices[:,3],invalid)]
    if not len(indices):continue
    trace(w,h,f,horizon,screen.ctypes.data,len(names),v.ctypes.data,nv,indices.ctypes.data,len(indices),matrix.ctypes.data,len(matrix))
    total+=len(indices)*len(matrix);placements+=len(matrix)
    names.append(k);lookup.append(mats)
print('Projected',total,'source triangles',placements,'placements',len(names)-1,'models',flush=True)
ids=screen['id'];slot=screen['slot'];light=screen['light']
def box(mask):
    a,b=np.where(mask)
    if len(b)==0:return None
    return dict(pixels=len(a),xmin=int(b.min()),xmax=int(b.max()),top=int(a.min()),bottom=int(a.max()),
                pitch=round(math.degrees(math.atan((horizon-a.min()-.5)/math.hypot(f,(b[a.argmin()]+.5-w*.5)))),4))
keynames={n:box(ids==i) for i,n in enumerate(names) if n.startswith('Landmark_')or n in ('GreatDome','DomeTransitions','Chalke','Augustaion','GreatSenate','Sykai','Kastellion')}
keynames={k:v for k,v in keynames.items()if v}
seen=ids>0
print('Targets',[(k,v['pixels'],v['top'])for k,v in keynames.items()],flush=True)
stats=dict(eye=list(cam),yaw=yaw,hfov=hfov,width=w,height=h,horizon=horizon,full_height_at_16_9=w*9/16,focal=f,landmark_pixels=keynames,world_sha=hashlib.sha256(descr).hexdigest(),distance_limits=use_lod,triangles=total,placements=placements)
prefix.with_suffix('.json').write_text(json.dumps(stats,indent=1),encoding='utf-8')
# Plane of false-colour measured triangles for the drawing artist. No game lighting.
lut=np.full((len(names),max(map(len,lookup)),3),[170,156,137],dtype='f')
for i,mm in enumerate(lookup,1):
    for b,n in enumerate(mm):
        z=n.lower()
        for keys,col in [(('lead','vault','slate'),[101,112,123]),(('brick','roof','tile','clay'),[175,106,73]),(('pine','wood','timber','beam','walnut'),[126,97,66]),(('gold','gilt'),[244,189,82]),(('garden','turf','green','grass','hedge','leaf','leaves','upland','cypress','bough'),[83,103,67]),(('sea','water','marmara'),[67,117,132])]:
            if any(t in z for t in keys):lut[i,b]=col;break
value=lut[ids,slot]*(.56+light[:,:,None]*.6)
water=np.broadcast_to(np.arange(h)[:,None]>=horizon,(h,w))
value[~seen&water]=[62,100,119]
value[~seen&~water]=[207,219,223]
if not cv2.imwrite(str(prefix)+'.png',np.clip(value[:,:,::-1],0,255).astype('u1')):
    raise OSError(f'Cannot save the trace for {prefix}')
traceid=np.where(seen,np.arange(h)[:,None],h).min(axis=0)
with open(str(prefix)+'.csv','w',encoding='utf8')as out:
    print('column,angle_deg,top_deg,model,metres',file=out)
    for u,q in enumerate(traceid):
        if q>=h:continue
        span=math.hypot(f,u+.5-w/2)
        length=span/f/screen['inverse'][q,u]
        print('%d,%.5f,%.5f,%s,%.2f'%(u,yaw+math.degrees(math.atan((u+.5-w/2)/f)),math.degrees(math.atan((horizon-q-.5)/span)),names[ids[q,u]],length),file=out)
