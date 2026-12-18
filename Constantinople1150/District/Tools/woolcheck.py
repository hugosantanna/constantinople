"""Review the shipped mantle with quantized weights and the actual action clips."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import json,struct
import numpy as np
from scipy.spatial.transform import Rotation
from bakers import PERSON,library_folder
from sight import TriangleMesh,rtcore_scene

def actions(path,who):
    people=json.loads((path/'Bakers.json').read_text('utf-8'))['people']
    with open(path/'Bakers.anim','rb') as file:
        for person in people:
            name=person['key']
            n,rate=struct.unpack('<if',file.read(8))
            assert n==person['bones']
            clips=[]
            for index in range(6 if name=='Wayfarer' else 3):
                f,seconds=struct.unpack('<if',file.read(8))
                clips.append((seconds,np.fromfile(file,'f',f*n*7).reshape(f,n,7)))
            if name==who:return person,clips
    raise KeyError(who)
class Garment:
    def __init__(self,folder=None,who='Wayfarer',level=0):
        path=folder or library_folder()
        self.person,self.clips=actions(path,who)
        with open(path/(who+'.person'),'rb') as file:
            magic,n,materials,levels=struct.unpack('<4i',file.read(16))
            assert magic==115071 and 1<n<=255 and level<levels
            self.names=[];self.parents=[];self.rest=np.zeros((n,3))
            for i in range(n):
                name,j,*offset=struct.unpack('<32si3f',file.read(48))
                self.names.append(name.rstrip(b'\x00').decode('ascii'))
                self.parents.append(j)
                self.rest[i]=self.rest[j]+np.array(offset)*.01
            for _ in range(level+1):
                count,tri=struct.unpack('<2i',file.read(8))
                geom=np.fromfile(file,PERSON,count)
                face=np.fromfile(file,'<i',tri*4).reshape(-1,4)
        self.pts=geom['corner']['pos'].astype('f8')
        self.bones=geom['bones']
        self.weights=geom['weights'].astype('f8')/255.
        self.mats={m:face[face[:,3]==i,:3] for i,m in enumerate(self.person['materials'])}
        self.ids={s:i for i,s in enumerate(self.names)}
    def pose(self,data):
        r=Rotation.from_quat(data[:,:4]).as_matrix()
        pos=data[:,4:].astype('f8')*.01
        for i in range(1,len(r)):
            j=self.parents[i]
            pos[i]=pos[j]+r[j]@pos[i]
            r[i]=r[j]@r[i]
        return pos,r
    def deform(self,indices,pos,r):
        bias=pos-np.einsum('nij,nj->ni',r,self.rest)
        v,i,w=self.pts[indices],self.bones[indices],self.weights[indices]
        p=np.zeros_like(v)
        for k in range(8):
            enabled=w[:,k]>0
            if not np.any(enabled):break
            bones=i[enabled,k]
            p[enabled]+=w[enabled,k,None]*(np.einsum('ijk,ik->ij',r[bones],v[enabled])+bias[bones])
        return p

def edges(faces):
    return np.unique(np.sort(np.vstack([faces[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
def crossings(vertices,faces,pts,links):
    scene=rtcore_scene.EmbreeScene()
    mesh=TriangleMesh(scene,vertices.astype('f'),faces.astype('i'))
    delta=pts[links[:,1]]-pts[links[:,0]]
    result=scene.run(pts[links[:,0]].astype('f'),delta.astype('f'),output=True)
    keep=(result['geomID']>=0)&(result['tfar']<1.)
    return pts[links[keep,0]]+result['tfar'][keep,None]*delta[keep],result['primID'][keep]
def crop(faces):
    ids,inv=np.unique(faces,return_inverse=True)
    return ids,inv.reshape(faces.shape)
class Probe:
    def __init__(self,g):
        fabric=g.mats['MadderWool']
        # The first section is the continuous outer pattern, starting at the collar.
        self.base=fabric.min()
        self.dress,self.faces=crop(fabric[fabric.max(1)<self.base+68*113])
        assert len(self.dress)==68*113
        v=np.concatenate([g.mats[n] for n in ('Homespun','WovenBands','Brocade',g.person['materials'][0])])
        keys=[i for n,i in g.ids.items() if n.startswith(('upperarm','lowerarm','hand','clavicle','thumb','index','middle','ring','pinky'))]
        mask=np.isin(g.bones[:,0],keys)
        self.body,self.sleeves=crop(v[mask[v].any(1)])
        self.links=edges(self.sleeves)
    def run(self,g,pose):
        dress=g.deform(self.dress,*pose)
        arms=g.deform(self.body,*pose)
        start,end=dress.min(0),dress.max(0)
        broad=np.all((arms>start-.02)&(arms<end+.02),1)
        pts,tri=crossings(dress,self.faces,arms,self.links[broad[self.links].any(1)])
        return pts,np.round(self.faces[tri].mean(1)/113).astype(int)
def examine(g,skip=8):
    probe=Probe(g)
    for i,(_,clip) in enumerate(g.clips):
        print('clip',i,flush=True)
        for j in range(0,len(clip),skip):
            pos,rot=g.pose(clip[j])
            pts,row=probe.run(g,(pos,rot))
            if len(row):
                print(j,len(row),'rows',row.min(),row.max(),'xyz cm',np.round(pts.min(0)*100,1),np.round(pts.max(0)*100,1),'elbow y',np.round(pos[[g.ids['lowerarm_l'],g.ids['lowerarm_r']],1]*100,1))

from pathlib import Path
import subprocess

def simulate(g,test,cases):
    nodes=[g.ids['wool_%02d_%02d'%(i,j)] for i in range(13) for j in range(13)]
    body=[g.ids[k+s] for s in ('_l','_r') for k in ('upperarm','lowerarm','hand','middle_02','thigh','calf','foot')]
    body+=[g.ids[k] for k in ('pelvis','spine_03','neck_01')]
    poses=[];packet=bytearray()
    for key,dt,run,shift,yaw,wind in cases:
        p,r=g.pose(key)
        packet+=np.asarray(p[nodes+body]*100.,'f').tobytes()
        packet+=np.asarray([*shift,yaw,dt,run,*wind],'f').tobytes()
        poses.append((p,r))
    out=subprocess.run([test],input=packet,check=True,stdout=subprocess.PIPE)
    grid=np.frombuffer(out.stdout,'f').reshape(len(poses),169,3).astype('f8')*.01
    assert np.isfinite(grid).all()
    for i,(p,r) in enumerate(poses):
        p[nodes]=grid[i]
    return poses

def sweep(g,test,step=1,diagnose=False):
    probe=Probe(g)
    name=['wait','run','walk','offer','examine','stow']
    failed=0
    for i,(seconds,clip) in enumerate(g.clips):
        dt=seconds/len(clip)
        speed=[0.,406.,164.,0.,0.,0.][i]
        samples=[(key,dt,float(i==1),[0.,-dt*speed,0.],0.,[0.,0.,0.]) for key in clip]
        poses=simulate(g,test,samples*2)[len(clip):] if test else list(map(g.pose,clip))
        pairs=[]
        for j in range(0,len(clip),step):
            pts,row=probe.run(g,poses[j])
            if not len(row):continue
            if diagnose and len(pairs)<3:
                print(' ',j,len(row),'rows',row.min(),row.max(),'xyz cm',np.round(pts.min(0)*100,1),np.round(pts.max(0)*100,1))
            pairs.append((j,len(row),row.min(),row.max()))
        print(name[i],len(pairs),'intersected poses of',len(clip[::step]),'worst',max(pairs,key=lambda q:q[1]) if pairs else '-',flush=True)
        failed+=len(pairs)
    return failed

def sample(clip,t):
    from gripcheck import blend
    k=(t%1.)*len(clip)
    a=int(k)
    return blend(clip[a],clip[(a+1)%len(clip)],k-a)
def transitions(g,test,hz):
    # Acceleration, a turn, a step up and down, abrupt stops, a reach and
    # a return to walking. Include a teleport to test history rejection.
    from gripcheck import blend
    probe=Probe(g)
    idle,run,walk,offer,examine,put=[c for _,c in g.clips]
    dt=1./hz
    samples=[];phase=.0
    clamp=lambda v:max(.0,min(1.,v))
    for j in range(hz*6):
        t=j*dt
        pace=clamp(6.*(t-.18))*clamp(6.*(2.34-t))+clamp(6.*(t-4.92))
        fast=clamp(5.2*(t-.61))*clamp(5.2*(2.38-t))
        phase+=(1.19+.49*fast)*dt*pace
        gait=blend(sample(walk,phase),sample(run,phase),fast)
        key=blend(sample(idle,t/5.8),gait,pace)
        key=blend(key,sample(offer,.158+t*.077),clamp(2.3*(t-2.91))*clamp(3.7*(4.9-t)))
        speed=(165.+242.*fast)*pace
        rise=7.*np.sin(12.*t) if 1.25<t<2.02 or 5.1<t<5.94 else 0.
        move=[0.,-speed*dt,rise]
        yaw=dt*np.radians(489.)*(int(.89<t<1.248)-int(1.55<t<1.914))
        if j==hz*4:move=[1118.,-8134.,32.]
        wind=[57.*np.sin(1.51*t),-52.,8.] if t<2.3 else [0.,0.,0.]
        samples.append((key,dt,fast,move,yaw,wind))
    poses=simulate(g,test,samples)
    failures=[];length=[];hem=[];step=[];peak=[]
    n0=g.ids['wool_00_00']
    wind=[]
    for j,pose in enumerate(poses):
        pts,row=probe.run(g,pose)
        pos=pose[0][n0:n0+169].reshape(13,13,3)
        rest=g.pose(samples[j][0])[0][n0:n0+169].reshape(13,13,3)
        off=(pos-rest)*100.
        peak.append(np.linalg.norm(off,axis=2).max())
        height=np.linalg.norm(np.diff(pos,axis=0),axis=2)
        baseline=np.linalg.norm(np.diff(rest,axis=0),axis=2)
        length.append(np.abs(height/baseline-1.))
        hem.append(off[-1,6])
        if len(row):
            failures.append(j)
            if len(failures)<5:print(' ',j,len(row),'rows',row.min(),row.max(),'xyz cm',np.round(pts.min(0)*100,1),np.round(pts.max(0)*100,1))
    hem=np.asarray(hem)
    print(hz,'Hz',len(failures),'intersected frames of',len(samples),
          'largest shift cm',round(max(peak),2),'p95 seam strain %',round(np.percentile(length,95)*100.,2),
          'lateral hem range cm',round(np.ptp(hem[:,0]),2),'vertical cm',round(np.ptp(hem[:,2]),2),flush=True)
    return len(failures)


def check():
    import argparse,sys,shutil
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--solver',type=Path,help='Already compiled testwool binary')
    parser.add_argument('--baseline',action='store_true',help='Count sleeve crossings without simulation')
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--folder',type=Path,default=library_folder())
    opt=parser.parse_args()
    g=Garment(opt.folder)
    if opt.baseline:
        sweep(g,None,4 if opt.quick else 1)
        return
    test=opt.solver
    if not test:
        compiler=shutil.which('g++') or shutil.which('clang++')
        if not compiler:parser.error('Compile Tools/testwool.cpp with a C++17 compiler and pass the executable to --solver')
        test=opt.folder.parent/('testwool.exe' if sys.platform=='win32' else 'testwool')
        exe=[compiler,'-std=c++17','-O3',str(Path(__file__).with_name('testwool.cpp')),'-o',str(test)]
        if sys.platform=='win32' and 'g++' in compiler:exe.append('-static')
        subprocess.run(exe,check=True)
    failed=sweep(g,test,4 if opt.quick else 1,True)
    for hz in ([24] if opt.quick else [20,24,30,43,60,121]):failed+=transitions(g,test,hz)
    if failed:sys.exit('%d frames with crossings'%failed)
    print('The probed sleeve edges clear the outer mantle.')
if __name__=='__main__':check()
