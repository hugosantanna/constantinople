"""Geometry QA, not a renderer. Requires numpy and the embreex wheel in
Checks/libraries. Traces the cooked inputs including instanced transforms.
Used to find holes between overlapping assemblies and check floor clearances.
"""
from stonework import *
sys.path.insert(0,str(OUT/'libraries'))
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
def read_mesh(name,folder=DATA):
    with (folder/(name+'.regia')).open('rb') as f:
        magic,nv,nf,nm=struct.unpack('<4i',f.read(16))
        assert magic==115023
        v=np.fromfile(f,VERTEX,nv)
        f=np.fromfile(f,'<i4',nf*4).reshape(-1,4)
    return v,f
class Probe:
    def __init__(self,visual=True,bounds=None,filter=None,manifest=None,folder=DATA):
        self.world=manifest or json.loads((DATA/'world.json').read_text('utf8'))
        self.engine=rtcore_scene.EmbreeScene()
        self.names=[]
        self.cache={}
        self.keep=[]
        triangles=0
        for name,x,y,z,yaw,sx,sy,sz,limit,static,kind in self.world['actors']:
            desc=self.world['meshes'][name]
            if desc['proxy'] if visual else not desc['collision']:continue
            if filter and not filter(name,desc):continue
            a=radians(yaw)
            M=np.array([[sx*cos(a),sx*sin(a),0],[-sy*sin(a),sy*cos(a),0],[0.,0.,sz]],'f')
            T=np.array([x,y,z],'f')
            if bounds is not None:
                L,H=np.array(desc['bbox'])
                center=(L+H)*.5@M+T
                d=(H-L)*.5@np.abs(M)
                if np.any(center+d<bounds[0]) or np.any(center-d>bounds[1]):continue
            if name not in self.cache:
                v,f=read_mesh(name,folder) if name.startswith('FH_') else read_mesh(name)
                self.cache[name]=v['pos'].copy(),f[:,:3].copy()
            p,i=self.cache[name]
            q=p@M+T
            self.keep.append(TriangleMesh(self.engine,q,i))
            self.names.append(name)
            triangles+=len(i)
        self.names.append('Sky')
        self.names=np.array(self.names)
        self.cache.clear()
        print('Tracing',triangles,'triangles and',len(self.keep),'placements')
    def cast(self,o,v,normal=False):
        o,v=np.broadcast_arrays(o,v)
        nd=o.shape[:-1]
        hit=self.engine.run(np.ascontiguousarray(o.reshape(-1,3),'f'),np.ascontiguousarray(v.reshape(-1,3),'f'),output=True)
        out=hit['tfar'].reshape(nd),hit['geomID'].reshape(nd)
        return out+(hit['Ng'].reshape(nd+(3,)),) if normal else out
    def survey(self,eye=(0.,0.,1.7),dx=.173,low=5.,top=90.,label='Sky',write=False):
        import cv2
        elev,az=np.mgrid[low:top:dx,-180:180:dx]
        t,h=np.radians(az),np.radians(elev)
        v=np.stack((np.cos(t)*np.cos(h),np.sin(t)*np.cos(h),np.sin(h)),axis=2)
        dist,ids=self.cast(eye,v)
        sky=np.isin(ids,np.where(self.names==label)[0]) if label!='Sky' else ids<0
        print(eye,label,round(100*sky.mean(),3),'% of samples')
        n,_,stats,mid=cv2.connectedComponentsWithStats(sky.astype(np.uint8))
        for idx in np.argsort(stats[1:,-1])[::-1][:9]+1:
            u,w,W,H,N=stats[idx]
            if N<4:break
            print(f' {N} rays at yaw {az[w,u]:.2f} to {az[w,u+W-1]:.2f}°, elevation {elev[w,u]:.2f} to {elev[w+H-1,u]:.2f}°')
        if write:
            col=np.random.default_rng(11).integers(40,226,(len(self.names),3),dtype='u1')
            col[-1]=(0,0,255)
            image=(col[ids].astype('f')*np.where(sky,1.,1.-.71*np.exp(-dist/40.))[:,:,None]).astype('u1')
            cv2.imwrite(str(OUT/('Trace'+str(int(eye[0]))+'_'+str(int(eye[1]))+'.png')),image[::-1])
        return sky,ids
if __name__=='__main__':
    probe=Probe(bounds=([-46,-36,1],[48,36,61]),filter=lambda k,m:not k.startswith(('Fit_','Glazing')))
    for where in [(0,0,1.70),(-31,0,1.7),(30,0,1.7),(-19,11,1.7),(0,28,1.7)]:
        probe.survey(where,.12,10.,write=True)
