"""Survey the read-only game terrain and staging ground. Writes only inputs/. Run on the GoldenHorn master."""
import bpy, json, struct, sys, csv, math, numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parents[1]; SRC=Path(sys.argv[sys.argv.index('--')+1])
doc=json.loads((SRC/'world.json').read_bytes()); meta=doc['meshes']
dt=np.dtype([('pos','<3f'),('normal','<3f'),('uv','<2f'),('detail','<2f'),('rgba','4u1')])
def read(k):
    with (SRC/(k+'.regia')).open('rb') as f:
        m,nv,nf,nm=struct.unpack('<4i',f.read(16)); v=np.fromfile(f,dt,nv); t=np.fromfile(f,'<i4',nf*4).reshape(-1,4)
    return v,t
eye=np.array([[float(r[k]) for k in ('x','y','h','yaw')] for r in csv.DictReader((ROOT/'inputs/RiderSight.csv').open(encoding='utf-8-sig'))])
v,t=read('Sykai'); P=v['pos'].astype(float); T=t[:,:3]; c=P[T]
lo=eye[150:460,:2].min(0)-90; hi=eye[150:460,:2].max(0)+90
m=(c[:,:,0].max(1)>lo[0])&(c[:,:,0].min(1)<hi[0])&(c[:,:,1].max(1)>lo[1])&(c[:,:,1].min(1)<hi[1]); F=T[m]; mt=t[m,3]
u,inv=np.unique(F.ravel(),return_inverse=True); Q=P[u].copy(); Q[:,1]*=-1; Q[:,2]+=34.2; G=inv.reshape(-1,3)[:,::-1]
n=np.cross(Q[G[:,1]]-Q[G[:,0]],Q[G[:,2]]-Q[G[:,0]]); print('normal up',(n[:,2]>0).mean(),'tris',len(G),'edge',np.linalg.norm(Q[G[:,1]]-Q[G[:,0]],axis=1)[:].mean(),'mats',np.bincount(mt),flush=True)
if (n[:,2]>0).mean()<.5: G=G[:,::-1]
np.savez_compressed(ROOT/'inputs/BankTerrain.npz',v=Q,f=G,mat=mt,rgba=v['rgba'][u],uv=v['uv'][u])
bv=BVHTree.FromPolygons([Vector(q) for q in Q],G.tolist())
d=[bv.ray_cast(Vector((x,-y,200)),Vector((0,0,-1)))[0].z-(h-2.3) for x,y,h,_ in eye[165:425]]; print('axis minus mesh',np.min(d),np.max(d))
cut=[r for r in csv.DictReader((ROOT/'inputs/Cuts.csv').open(encoding='utf-8-sig')) if 170<int(r['s'])<420]
e=[bv.ray_cast(Vector((float(r['x']),-float(r['y']),200)),Vector((0,0,-1)))[0].z-float(r['H']) for r in cut]; print('cuts minus mesh',np.min(e),np.max(e))
# what else of the game sits in the corridor
near=[a for a in doc['actors'] if np.hypot(eye[170:420,0]-a[1],eye[170:420,1]-a[2]).min()<22]; json.dump([a[:8]+[meta[a[0]]['bbox'],meta[a[0]]['proxy']] for a in near],open(ROOT/'inputs/NearActors.json','w'))
for a in near: s=int(np.hypot(eye[:,0]-a[1],eye[:,1]-a[2]).argmin()); print(a[0],a[1:8],'s',s,round(float(np.hypot(eye[s,0]-a[1],eye[s,1]-a[2])),1),'w',round((meta[a[0]]['bbox'][1][0]-meta[a[0]]['bbox'][0][0])*a[5],1))
# far shore: every surface below each proposed tree
far=list(csv.DictReader((ROOT/'inputs/FarTrees.csv').open(encoding='utf-8-sig'))); XY=np.array([[float(r['x']),float(r['y'])] for r in far]); R=np.array([float(r['radius']) for r in far])
dg=bpy.context.evaluated_depsgraph_get(); print('OBJECTS',[(o.name,o.type,len(o.data.vertices) if o.type=='MESH' else '',o.hide_render,[c.name for c in o.users_collection]) for o in bpy.data.objects][:80])
hits=[[] for _ in far]; off=[(0,0)]+[(math.cos(a)*k,math.sin(a)*k) for k in (.15,.3,.45,.6,.7,.8,.9,1.) for a in np.arange(16)*math.pi/8]
def cast(name,bv,imat):
    for i,(x,y) in enumerate(XY):
        for j,(a,b) in enumerate(off):
            o=imat@Vector((x+a*R[i],-y+b*R[i],400)); d=imat.to_3x3()@Vector((0,0,-1)); L=d.length; h=bv.ray_cast(o,d/L)
            if h[0] is not None: w=(imat.inverted()@h[0]).z; hits[i].append((name,j,round(w,3)))
for o in bpy.data.objects:
    if o.type=='MESH' and not o.name.startswith(('STAGE_','GUIDE')): bm=o.evaluated_get(dg); me=bm.to_mesh(); vv=[q.co.copy() for q in me.vertices]; ff=[tuple(p.vertices) for p in me.polygons]; cast('GH:'+o.name,BVHTree.FromPolygons(vv,ff),o.matrix_world.inverted()) if ff else None; bm.to_mesh_clear()
from mathutils import Matrix
cache={}; cnt={}
for a in doc['actors']:
    k,x,y,z,h,sx,sy,sz=a[:8]; b=np.array(meta[k]['bbox']); rad=np.hypot(np.abs(b[:,0]).max()*sx,np.abs(b[:,1]).max()*sy)
    if meta[k]['proxy'] and 'Collision' not in k: continue
    if meta[k]['proxy']: continue
    if (np.hypot(XY[:,0]-x,XY[:,1]-y)<rad+4).any() and 'Water' not in k and 'Sky' not in k and 'Sea' not in k:
        cnt[k]=cnt.get(k,0)+1
        if k not in cache:
            v,t=read(k); p=v['pos'].astype(float); p[:,1]*=-1; q=t[:,:3]
            if len(q)>30000: # crop big terrains
                w=p[q];
                if rad>300: mm=(w[:,:,1].max(1)>200)&(w[:,:,1].min(1)<1700)&(w[:,:,0].max(1)>-1700)&(w[:,:,0].min(1)<900); q=q[mm]
            cache[k]=BVHTree.FromPolygons([Vector(s) for s in p],q.tolist()) if len(q) else None
        if cache[k]: cast('G:'+k,cache[k],(Matrix.Translation((x,-y,z+34.2))@Matrix.Rotation(-math.radians(h),4,'Z')@Matrix.Diagonal((sx,sy,sz,1))).inverted())
print('far game meshes',cnt)
json.dump({r['key']:h for r,h in zip(far,hits)},open(ROOT/'inputs/FarHits.json','w'))
