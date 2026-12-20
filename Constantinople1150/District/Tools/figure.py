"""Anatomical base for clothed adult figures. Coordinates are metres with
+Z vertical and +Y anterior. All MPFB data files are CC0. The core mesh is
used only for skin sections visible beyond our garments.
"""
from human_sources import *
from functools import lru_cache
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree
def unitrow(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)
def angle(a,axis='Z'):
    return Rotation.from_euler(axis,a,degrees=True).as_matrix()
def vector_rotation(x,y):
    a=unitrow(np.array(x));b=unitrow(np.array(y))
    n=np.cross(a,b)
    l=np.linalg.norm(n)
    if l<1.e-6:return np.eye(3) if a.dot(b)>0 else angle(180,'Y')
    return Rotation.from_rotvec(n*(atan2(l,a.dot(b))/l)).as_matrix()
@lru_cache(maxsize=1)
def data():
    groups=defaultdict(list)
    vertices=[];uv=[];uvf=defaultdict(list)
    for row in open(HERE/'base.obj',encoding='utf8'):
        if row.startswith('v '):vertices.append(row.split()[1:4])
        elif row.startswith('vt '):uv.append(row.split()[1:3])
        elif row.startswith('g '):group=row.split()[1]
        elif row.startswith('f '):
            values=[q.split('/') for q in row.split()[1:]]
            groups[group].append([int(t[0])-1 for t in values])
            uvf[group].append([int(t[1])-1 for t in values])
    verts=np.array(vertices,dtype='f8')
    rig=json.loads((HERE/'rig.game_engine.json').read_text('utf8'))
    tree=list(rig)
    indices=np.array([tree.index(b['parent']) if b['parent'] else -1 for b in rig.values()])
    def joint(rec):
        return np.unique(groups[rec['cube_name']]) if rec['strategy']=='CUBE' else np.array(rec['vertex_indices'])
    heads=[joint(b['head']) for b in rig.values()]
    tails=[joint(b['tail']) for b in rig.values()]
    weights=json.loads((HERE/'weights.game_engine.json').read_text('utf8'))['weights']
    W=np.zeros((len(verts),len(tree)),'f')
    for i,name in enumerate(tree):
        for k,v in weights[name]:W[k,i]=v
    W/=np.maximum(W.sum(axis=1,keepdims=True),.0001)
    return verts,{k:np.array(v,'i') for k,v in groups.items()},tree,indices,heads,tails,W,np.array(uv,'f'),np.array(uvf['body'],'i')
@lru_cache(maxsize=88)
def target(name):
    p=HERE/(name+'.target.gz')
    data=gzip.decompress(p.read_bytes()).strip()
    a=np.fromstring(data.decode('ascii'),sep=' ',dtype='f8').reshape(-1,4) if data else np.zeros((0,4))
    return a[:,0].astype('i'),a[:,1:4]
class Human:
    def __init__(self,gender='male',years=33,height=1.731,mass=.17,muscle=.186,form=(.832,.106,.062),features={}):
        base,self.groups,self.names,self.parents,H,T,self.W,self.uv,self.uvw=data()
        assert gender in ('male','female') and 18<=years<=80
        V=base.copy()
        def add(key,amount):
            if abs(amount)<1.e-5:return
            i,d=target(key)
            V[i]+=d*amount
        age=min(1.,max(0.,(years-25)/47.))
        for label,w in [('young',1-age),('old',age)]:
            for origin,weight in zip(['caucasian','african','asian'],form):add(origin+'-'+gender+'-'+label,w*weight)
            for size,weight,amount in [('average','average',1.-abs(mass)-muscle),('max','average',muscle),('average','max' if mass>0 else 'min',abs(mass))]:
                add(f'universal-{gender}-{label}-{size}muscle-{weight}weight',w*amount)
        for name,factor in features.items():add(name,factor)
        ids=np.unique(self.groups['body'])
        z=V[ids,1].min()
        self.scale=height/(V[ids,1].max()-z)
        self.V=(V[:,[0,2,1]]-[0,0,z])*self.scale
        self.H=np.array([self.V[a].mean(axis=0) for a in H])
        self.T=np.array([self.V[a].mean(axis=0) for a in T])
        self.eye=[self.V[np.unique(self.groups['joint-'+side+'-eye'])].mean(axis=0) for side in 'lr']
        self.bones=dict(zip(self.names,range(len(self.names))))
        self.real=ids
        self.height=height
        self.years=years
        self.gender=gender
    def joint(self,key,end=False):
        return (self.T if end else self.H)[self.bones[key]]
    def quads(self,name='body'):
        # The transform Y/Z is a reflection. Restore the right handed
        # winding convention expected by our geometric construction kit.
        return self.groups[name][:,::-1]
if __name__=='__main__':
    a=Human()
    for k in ['pelvis','thigh_l','calf_l','foot_l','spine_01','spine_03','neck_01','head','upperarm_l','lowerarm_l','hand_l','middle_01_l','middle_03_l']:
        print(k,np.round(a.joint(k),3),np.round(a.joint(k,True),3))
    print('eyes',np.round(a.eye,4),'zero-weight',sum(a.W[a.real].sum(axis=1)<.9))
    for k in ['body','helper-tights','helper-skirt','helper-hair']:
        ids=np.unique(a.groups[k]);V=a.V[ids]
        print(k,len(ids),len(a.groups[k]),np.round(V.min(axis=0),3),np.round(V.max(axis=0),3),sum(a.W[ids].sum(axis=1)<.9))
