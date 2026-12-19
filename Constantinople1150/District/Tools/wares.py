"""Cook one copy of each portable secular object. All positions in metres.

A type owns the render mesh, named convex collision parts and physical
profile. A shop supplies a list of placements by type and a stable id.
Neither a mesh nor a scene actor is generated per placement.
"""
from scipy.spatial import ConvexHull
from transfer import Gltf
import potsherds
from stonework import SHARED, Piece, mesh_records, digest
import json, re, math
import numpy as np

# Blender (+X,-Y,+Z) -> district. glTF has already rotated +Z up to +Y.
BASIS=np.array([[1.,0,0,0],[0,0,1.,0],[0,1.,0,0],[0,0,0,1.]])
SOUNDS={'clay','wood','metal','wicker','food','cloth','glass'}
CARRY_LIMIT=15.
# Starting values in m/s along the contact normal. Play tuning, not
# measurements of medieval ceramics. Light bumps should survive.
FRACTURE={'clay':4.85,'glass':3.85}


def require(check, reason):
    if not check: raise ValueError(reason)


def pack(part, source, names):
    """Convexify in local space once. Keep disjoint parts separate."""
    require(set(source)==set(names) and 0<len(names)<=8,part+' UCX parts disagree')
    result=[]
    for name in names:
        cloud=np.unique(np.concatenate(source[name]).round(6),axis=0)
        hull=ConvexHull(cloud)
        points=cloud[hull.vertices]
        require(4<=len(points)<=64 and hull.volume>1e-7,part+' invalid hull '+name)
        result.append(points.tolist())
    return result


def mesh(base, name, record):
    path=(base/record['file']).resolve()
    require(path.parent==base.resolve() and path.suffix.lower()=='.glb',name+' source path')
    reader=Gltf(path)
    piece=Piece('Ware_'+name,df=False,nanite=False)
    collision={}
    pieces=[]
    for node,it,tr in reader.nodes(BASIS):
        p,n,u,f,c=reader.geom(it,tr)
        if node.startswith('UCX_'):
            require(node.startswith('UCX_'+name+'_'),name+' hull name '+node)
            collision.setdefault(node,[]).append(p)
            continue
        mat=reader.material(it['material'],'Ware_')
        piece.raw(mat,p,n,u,f,c,u)
        if record['breaks']:
            require(not pieces and record['sound']=='clay',name+' needs a fracture profile')
            pieces=potsherds.bake(name,mat,p,n,u,f,c)
    piece.save(False)
    hulls=pack(name,collision,record['hulls'])
    meta=mesh_records[piece.name]
    pts=np.concatenate(hulls)
    limits=np.stack([pts.min(0),pts.max(0)])
    require(np.max(abs(limits-np.array(meta['bbox'])))<.02,name+' hull does not fit art')
    # The import cache is keyed on the actual cooked inputs, including UCX.
    meta['convex']=hulls
    meta['hash']=digest((meta['hash']+json.dumps(hulls,separators=(',',':'))).encode())
    return piece.name,limits,pieces


def library(base=SHARED/'Props'):
    source=json.loads((base/'props.json').read_text(encoding='utf-8-sig'))
    require(source['units']=='metres','Props must be exported in metres')
    types={}
    for name,v in sorted(source['props'].items()):
        require(re.fullmatch('[A-Za-z][A-Za-z_0-9]*',name) and
                name.lower() not in {k.lower() for k in types},'Invalid object name '+name)
        require(v.get('sacred') is False,name+' is not secular')
        mass=float(v['mass_kg'])
        sound=v['sound']
        require(0.02<=mass<=200 and sound in SOUNDS,name+' profile')
        require(type(v['carry']) is bool and type(v['breaks']) is bool,name+' flags')
        require(not v['carry'] or mass<=CARRY_LIMIT,name+' cannot lift')
        require(not v['breaks'] or sound in FRACTURE,name+' missing fracture threshold')
        model,limits,pieces=mesh(base,name,v)
        com=np.asarray(v['centre_of_mass_approx'])*[1,-1,1]
        require(com.shape==(3,) and (com>limits[0]-.001).all() and (com<limits[1]+.001).all(),name+' invalid COM')
        types[name]=dict(mesh=model,kg=mass,com=com.round(6).tolist(),sound=sound,
                         carry=v['carry'],fracture=FRACTURE[sound] if v['breaks'] else 0.,
                         bounds=limits.tolist(),pieces=pieces)
    return dict(version=1,types=types,places=[])


class Shop:
    """Place on a measured support plane using the hull's true low point."""
    def __init__(self,catalogue,group,origin,yaw=0):
        require(all(p['group']!=group for p in catalogue['places']),'Duplicate shop '+group)
        self.book=catalogue
        self.group=group
        self.xyz=np.asarray(origin)
        self.yaw=yaw
        self.c=math.cos(math.radians(yaw))
        self.s=math.sin(math.radians(yaw))

    def add(self,label,kind,x,y,z=0.,yaw=0.):
        spec=self.book['types'][kind]
        key=self.group+'_'+label
        require(all(p['id']!=key for p in self.book['places']),'Duplicate place '+key)
        b,t=spec['bounds']
        pos=self.xyz+[x*self.c-y*self.s,x*self.s+y*self.c,z-b[2]+.0015]
        require(np.isfinite(pos).all() and math.isfinite(yaw),'Invalid position '+key)
        self.book['places'].append(dict(id=key,group=self.group,kind=kind,
                                       at=pos.round(6).tolist(),yaw=round(self.yaw+yaw,5)))
        return z+t[2]-b[2]+.0015
