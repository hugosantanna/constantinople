"""Check the baked hands with the actual 8-bit weights and clip keys.

Run after Bake. Cast a ray through each skinned hand vertex from inside
the loaf. This is a radial clearance estimate for the closed crust, not
a contact solver. The crumb, seeds, sleeves and cuff are excluded.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import struct,json
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
from bakers import PERSON,library_folder
from sight import TriangleMesh,rtcore_scene

class Rig:
    def __init__(self,path):
        with open(path,'rb') as file:
            magic,n,materials,levels=struct.unpack('<4i',file.read(16))
            assert magic==115071 and 1<n<=255
            self.names=[];self.parents=[];self.rest=np.zeros((n,3))
            for i in range(n):
                text,j,*offset=struct.unpack('<32si3f',file.read(48))
                self.names.append(text.rstrip(b'\x00').decode('ascii'))
                self.parents.append(j)
                self.rest[i]=self.rest[j]+np.array(offset)*.01
            count,tri=struct.unpack('<2i',file.read(8))
            geom=np.fromfile(file,PERSON,count)
            face=np.fromfile(file,'<i',tri*4).reshape(-1,4)
        key='HeldLoaf' if 'HeldLoaf' in self.names else 'SaleBread'
        self.loaf=self.names.index(key)
        self.centre=np.array([0.,0.,.048])
        pts=geom['corner']['pos'].astype('f8')
        fi=face[geom['bones'][face[:,0],0]==self.loaf]
        section=np.bincount(fi[:,3]).argmax()
        fv=fi[fi[:,3]==section,:3]
        self.scene=rtcore_scene.EmbreeScene()
        self.mesh=TriangleMesh(self.scene,pts.astype('f'),fv.astype('i'))
        self.hands=[]
        for side in ('_l','_r'):
            names=['hand'+side]+[f+'_0'+str(i)+side for f in ('thumb','index','middle','ring','pinky') for i in (1,2,3)]
            ids=[self.names.index(s) for s in names]
            idx=np.isin(geom['bones'][:,0],ids)&(np.abs(pts[:,0])>.293)
            assert idx.sum()>1000
            self.hands.append((pts[idx],geom['bones'][idx],geom['weights'][idx].astype('f8')/255.))
    def pose(self,data):
        n=len(data)
        rotation=Rotation.from_quat(data[:,:4]).as_matrix()
        pos=data[:,4:].astype('f8')*.01
        for i in range(1,n):
            j=self.parents[i]
            pos[i]=pos[j]+rotation[j]@pos[i]
            rotation[i]=rotation[j]@rotation[i]
        bias=pos-np.einsum('nij,nj->ni',rotation,self.rest)
        def deform(v,i,w):
            return np.einsum('njkl,nl,nj->nk',rotation[i],v,w)+np.einsum('nj,njk->nk',w,bias[i])
        hands=[deform(*db) for db in self.hands]
        return hands,pos[self.loaf],rotation[self.loaf]
    def gaps(self,pose,spin=0.):
        hands,centre,axes=pose
        axes=axes@Rotation.from_euler('z',spin,degrees=True).as_matrix()
        def gap(x):
            rays=(x-centre)@axes-self.centre
            radius=np.linalg.norm(rays,axis=1)
            hit=self.scene.run(np.tile(self.centre,(len(radius),1)).astype('f'),
                               (rays/radius[:,None]).astype('f'),output=True)
            assert (hit['geomID']>=0).mean()>.985
            return float(np.min((radius-hit['tfar'])[hit['geomID']>=0])*1000.)
        return [gap(q) for q in hands]
def blend(a,b,t):
    # Engine pose tracks use the shortest quaternion path, then normalize.
    c=b.copy()
    c[(a[:,:4]*c[:,:4]).sum(1)<0,:4]*=-1.
    return a+t*(c-a)
def check():
    path=library_folder()
    report=json.loads((path/'Bakers.json').read_text('utf-8'))['people']
    tracks={}
    with open(path/'Bakers.anim','rb') as file:
        for person in report:
            name=person['key']
            n,_=struct.unpack('<if',file.read(8))
            assert n==person['bones']
            clips=[]
            for index in range(6 if name=='Wayfarer' else 3):
                f,seconds=struct.unpack('<if',file.read(8))
                clips.append(np.fromfile(file,'f',f*n*7).reshape(f,n,7))
            tracks[name]=clips
        assert not file.read(1)
    seller=Rig(path/'BreadSeller.person')
    visitor=Rig(path/'Wayfarer.person')
    walk,run,stride,offer,examine,put=tracks['Wayfarer']
    sale=tracks['BreadSeller'][0]
    assert len(sale)==len(offer)==324
    def band(title,tests):
        gaps=np.array(tests)
        print(title,'pairs',len(gaps),'range / mm',gaps.min(axis=0).round(2),gaps.max(axis=0).round(2))
        return [round(float(m),3) for m in [gaps.min(),gaps.max()]]
    stable=visitor.pose(examine[len(examine)//2])
    spin=band('Full rotation',[visitor.gaps(stable,n) for n in range(360)])
    angle=band('Tilt and carry',[visitor.gaps(visitor.pose(d)) for d in np.concatenate((examine,put))])
    start=blend(offer[128],offer[129],.397*324-128.)
    receive=band('Lift from counter',[visitor.gaps(visitor.pose(blend(start,examine[20],t))) for t in np.linspace(0.,1.,43)])
    both=[];giving=[];taking=[];near=[];origins=[]
    for j in range(24,140):
        a=seller.pose(sale[j]);b=visitor.pose(offer[j])
        dist=seller.gaps(a)+visitor.gaps(b)
        both.append(dist)
        if 37<=j<=118:giving.append(dist[:2])
        if 117<=j<=129:taking.append(dist[2:])
        if j>=102 and j<=133:
            # Measure nearest points of the actual hands in one coordinate
            # frame. Align both actors at the root used by the trade.
            # Pose already includes the skeletal root. Use the same stall
            # spacing as PlayVisitor and keep the two solutions independent.
            body=np.array([0.,1.21,0.]);opp=np.array([-1.,-1.,1.])
            near.append(1000.*cKDTree(np.concatenate(a[0])).query(body+np.concatenate(b[0])*opp)[0].min())
            origins.append(1000.*np.linalg.norm(a[1]-body-b[1]*opp))
    offered=band('Seller lifting',giving)
    received=band('Visitor contact',taking)
    summary=dict(spin=spin,tilt=angle,lift=receive,offer=offered,contact=received,
                 worstApproach=round(float(np.min(both)),3),nearestHands=round(float(min(near)),3),
                 largestLoafOffset=round(float(max(origins)),3))
    print('Millimetres',summary)
    # Hold the observed scale of overlap during the release and the lift.
    # These tolerances are engineering checks, not measures of comfort.
    assert max(b[1] for b in (spin,angle,receive,offered,received))<2.5
    assert min(b[0] for b in (spin,angle,receive,offered,received))>-7.5
    assert summary['worstApproach']>-8.
    assert summary['nearestHands']>10.
    assert summary['largestLoafOffset']<3.
    return summary

if __name__=='__main__':
    check()
