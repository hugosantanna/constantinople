"""Measure the exported mouth without relying on generator-side weights."""
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation


def surface_parts(attr,faces,nodes):
    """Identify separate crowns and the tongue by topology and controlling joint."""
    i,j = faces.ravel(),faces[:,[1,2,0]].ravel()
    graph = coo_matrix((np.ones(len(i)),(i,j)))
    count,group = connected_components(graph,directed=False)
    parts = {'upper':[],'lower':[],'tongue':[]}
    for k in range(count):
        rows = group==k
        active = attr['WEIGHTS_0'][rows]>0
        controls = set(attr['JOINTS_0'][rows][active])
        if controls=={nodes['head']}:
            key = 'upper'
        elif controls=={nodes['chin']}:
            key = 'lower'
        elif controls=={nodes['tongue'],nodes['chin']}:
            key = 'tongue'
        else:
            raise ValueError('Unexpected dental attachment')
        parts[key].append(faces[rows[faces[:,0]]])
    if len(parts['tongue'])!=1 or min(len(parts['upper']),len(parts['lower']))<6:
        raise ValueError('Incomplete mouth')
    return {key:np.vstack(f) for key,f in parts.items()}


class Surface:
    def __init__(self,attr,faces,rest):
        self.j = attr['JOINTS_0']
        self.p = attr['POSITION'][:,None]-rest[0,self.j]
        self.w = attr['WEIGHTS_0']/255.
        self.f = faces

    def points(self,xyz,basis,frame,head,origin,mm):
        value = xyz[frame,self.j]+np.einsum('vjab,vjb->vja',basis[frame,self.j],self.p)
        world = np.einsum('vja,vj->va',value,self.w)
        return (((world-xyz[frame,head]) @ basis[frame,head]-origin)/mm).astype('f')


def edges(f):
    pairs = np.sort(f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1)
    return np.unique(pairs,axis=0)


def crossings(v,tests,obstacles):
    scene = rtcore_scene.EmbreeScene()
    # Keep the mesh wrappers alive for the lifetime of the query.
    handles = [TriangleMesh(scene,points,tri.astype('i')) for points,tri in obstacles]
    a,b = v[tests].transpose(1,0,2)
    d = b-a
    distance = np.linalg.norm(d,axis=1)
    direction = d/np.maximum(distance[:,None],1.e-8)
    hit = scene.run(np.ascontiguousarray(a),np.ascontiguousarray(direction),output=True)
    # Only count segment interiors. An endpoint resting against the other
    # surface is valid. The local calculation is in millimetres.
    return np.count_nonzero((hit['geomID']>=0)&(hit['geomID']<len(handles))&
                            (hit['tfar']<distance-.015)&(hit['tfar']>.015))


def exposure(face,oral,skin,mouth,step=.21):
    """Return visible area in mm² from front and two slightly elevated sides."""
    x,y = np.meshgrid(np.arange(-31.,31.,step),np.arange(-18.,18.,step))
    points = np.stack([x,y,x*0.+79.],axis=-1).reshape(-1,3)
    rotations = Rotation.from_euler('YX',[[-32.,8.],[0.,0.],[32.,-8.]],degrees=True).as_matrix()
    origin = np.einsum('aij,vj->avi',rotations,points)+[0.,-68.,23.]
    direction = np.broadcast_to(rotations[:,None]@[0.,0.,-1.],origin.shape)
    scene = rtcore_scene.EmbreeScene()
    surfaces = [TriangleMesh(scene,face,skin.f.astype('i')),TriangleMesh(scene,oral,mouth.f.astype('i'))]
    hit = scene.run(np.ascontiguousarray(origin.reshape(-1,3),'f'),
                    np.ascontiguousarray(direction.reshape(-1,3),'f'),output=True)
    return np.sum(hit['geomID'].reshape(len(rotations),-1)==len(surfaces)-1,axis=1)*step**2


def speech(actor,xyz,basis,rest,full=False):
    parents = {'lip_upper':'head','lip_lower':'chin','tongue':'chin'}
    attachments = set(parents).intersection(actor.nodes)
    if not attachments and 'head_Mouth' not in actor.nodes:
        return None  # older catalogues precede the extra mouth controls
    for key,parent in parents.items():
        if key not in actor.nodes or actor.parent[actor.nodes[key]]!=actor.nodes[parent]:
            raise ValueError('Missing or misplaced '+key)
    skin = mouth = None
    for node,attr,indices in actor.meshes():
        if node['name'].startswith('head_Portrait'):
            skin = Surface(attr,indices,rest)
        if node['name']=='head_Mouth':
            mouth = Surface(attr,indices,rest)
            parts = surface_parts(attr,indices,actor.nodes)
    if not skin or not mouth:
        raise ValueError('Expected an articulated head')
    edge = {name:edges(f) for name,f in parts.items()}
    dental = np.vstack([edge['upper'],edge['lower']])
    i = actor.nodes
    head = i['head']
    centre = rest[0,[i['globe_l'],i['globe_r']]].mean(0)-rest[0,head]
    mm = actor.item['height']/1731.
    gap = xyz[:,i['lip_upper']]-xyz[:,i['lip_lower']]
    height = np.einsum('ij,ij->i',gap,basis[:,head,:,1])/mm
    peak = int(np.argmax(height))
    if abs(height[0])>.04 or not 6.<height[peak]<13.:
        raise ValueError('Missing speech seal or excessive mouth opening')
    all_edges = np.vstack([dental,edge['tongue']])
    for frame in range(len(xyz)) if full else (0,peak):
        face = skin.points(xyz,basis,frame,head,centre,mm)
        oral = mouth.points(xyz,basis,frame,head,centre,mm)
        if frame in (0,peak):
            area = exposure(face,oral,skin,mouth)
            if frame==0:
                if area.max()>.2:
                    raise ValueError(f'Exposed oral surface at rest {area.max():.2f} mm²')
            elif area[1]<30.:
                raise ValueError('Nothing visible during the open vowel')
        if crossings(oral,all_edges,[(face,skin.f)]):
            raise ValueError(f'Tooth or tongue crosses skin in talk at frame {frame}')
        if crossings(oral,edge['lower'],[(oral,parts['upper'])]):
            raise ValueError(f'Opposing teeth overlap in talk at {frame}')
        if crossings(oral,dental,[(oral,parts['tongue'])]):
            raise ValueError(f'Tongue crosses a tooth in talk at {frame}')
    return height[peak]
