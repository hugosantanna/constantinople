"""Read released glTF assets without modifying the source.
Handles parent transforms, split vertex colors, OpenGL normals and PBR packing.
"""
from stonework import *
from scipy.spatial.transform import Rotation
from PIL import Image,ImageOps
from io import BytesIO
def writeimage(path,image):
    import cv2
    data=np.asarray(image)
    if data.dtype!=np.uint8:data=np.clip(data,0,255).astype('u1')
    if data.ndim==3 and data.shape[2]==3:data=cv2.cvtColor(data,cv2.COLOR_RGB2BGR)
    elif data.ndim==3 and data.shape[2]==4:data=cv2.cvtColor(data,cv2.COLOR_RGBA2BGRA)
    ok,png=cv2.imencode('.png',data,[cv2.IMWRITE_PNG_COMPRESSION,2])
    if not ok:raise ValueError(path)
    writebytes(path,png.tobytes())
def inject(name,data,normal=False,flip=False,maxsize=None):
    """Preserve source data where possible, convert the green channel once."""
    path=TEXTURES/(name+'.png')
    if isinstance(data,Path):data=data.read_bytes()
    if isinstance(data,bytes):
        if not flip and not maxsize and data[:4]==b'\x89PNG':
            writebytes(path,data);return name
        data=Image.open(BytesIO(data))
    if isinstance(data,Image.Image):
        if maxsize and max(data.size)>maxsize:
            data.thumbnail((maxsize,maxsize),Image.Resampling.LANCZOS)
        data=np.array(data.convert('RGBA' if 'A' in data.getbands() and not normal else 'RGB'))
    if flip:data[:,:,1]=255-data[:,:,1]
    writeimage(path,data)
    return name
def detail_layers():
    for kind,out in [('Detail_Mask','Fine_Mask'),('DetailGrain_Normal','Fine_Grain_N'),('DetailMarble_Normal','Fine_Marble_N')]:
        if not (TEXTURES/(out+'.png')).exists():inject(out,SHARED/(kind+'.png'),out.endswith('_N'),out.endswith('_N'))
class Gltf:
    def __init__(self,path):
        self.path=Path(path)
        if path.suffix.lower()=='.glb':
            with self.path.open('rb') as f:
                head=f.read(20)
                assert head[:4]==b'glTF' and head[16:]==b'JSON'
                self.doc=json.loads(f.read(struct.unpack_from('<I',head,12)[0]))
                size,tag=struct.unpack('<I4s',f.read(8));assert tag==b'BIN\0'
                self.blobs=[memoryview(f.read(size))]
        else:
            self.doc=json.loads(path.read_text(encoding='utf8'))
            self.blobs=[memoryview(self.relative(d['uri']).read_bytes()) for d in self.doc['buffers']]
    def relative(self,path):
        from urllib.parse import unquote
        out=(self.path.parent/unquote(path)).resolve()
        assert out.is_relative_to(self.path.parent.resolve())
        return out
    def arr(self,id):
        a=self.doc['accessors'][id]
        view=self.doc['bufferViews'][a['bufferView']]
        dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1',5120:'i1',5122:'<i2'}[a['componentType']]
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        width=np.dtype(dtype).itemsize
        raw=np.ndarray(shape=(a['count'],size),dtype=dtype,buffer=self.blobs[view['buffer']],offset=view.get('byteOffset',0)+a.get('byteOffset',0),strides=(view.get('byteStride',size*width),width))
        if a.get('normalized',False):return raw.astype('f')/np.iinfo(dtype).max
        return raw
    def image(self,spec):
        blob=self.doc['images'][self.doc['textures'][spec['index']]['source']]
        if 'uri' in blob:return self.relative(blob['uri']).read_bytes()
        view=self.doc['bufferViews'][blob['bufferView']]
        off=view.get('byteOffset',0)
        return bytes(self.blobs[view['buffer']][off:off+view['byteLength']])
    def nodes(self,transform=np.eye(4)):
        def visit(i,parent):
            node=self.doc['nodes'][i]
            if 'matrix' in node:local=np.asarray(node['matrix']).reshape(4,4).T
            else:
                local=np.eye(4)
                if 'rotation' in node:local[:3,:3]=Rotation.from_quat(node['rotation']).as_matrix()
                local[:3,:3]*=np.asarray(node.get('scale',[1,1,1]))[None,:]
                local[:3,3]=node.get('translation',[0,0,0])
            world=parent@local
            if 'mesh' in node:
                mesh=self.doc['meshes'][node['mesh']]
                for tri in mesh['primitives']:
                    if tri.get('mode',4)==4:yield node.get('name',mesh.get('name',str(i))),tri,world
            for j in node.get('children',[]):yield from visit(j,world)
        for i in self.doc['scenes'][self.doc.get('scene',0)]['nodes']:yield from visit(i,transform)
    def geom(self,prim,matrix):
        attr=prim['attributes']
        p=self.arr(attr['POSITION'])@matrix[:3,:3].T+matrix[:3,3]
        tri=self.arr(prim['indices']).reshape(-1,3) if 'indices' in prim else np.arange(len(p)).reshape(-1,3)
        if np.linalg.det(matrix[:3,:3])<0:tri=tri[:,::-1]
        if 'NORMAL' in attr:n=self.arr(attr['NORMAL'])@np.linalg.inv(matrix[:3,:3])
        else:
            n=np.zeros_like(p)
            normals=np.cross(p[tri[:,1]]-p[tri[:,0]],p[tri[:,2]]-p[tri[:,0]])
            for a in range(3):np.add.at(n,tri[:,a],normals)
        n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
        uv=self.arr(attr['TEXCOORD_0']) if 'TEXCOORD_0' in attr else p[:,:2]
        color=np.full((len(p),4),255,'u1')
        if 'COLOR_0' in attr:
            c=self.arr(attr['COLOR_0']);color[:,:c.shape[1]]=np.clip(c*255+.5,0,255).astype('u1')
        return p,n,uv,tri,color
    def material(self,index,prefix='',details=None,two=False,overlay=None):
        source=self.doc['materials'][index]
        suffix=re.sub('[^_0-9A-Za-z]','_',source.get('name',str(index)))
        name=prefix+suffix
        if name in surfaces:return name
        args={}
        prop=source.get('pbrMetallicRoughness',{})
        for spec,kind,label in [(prop.get('baseColorTexture'),'colorMap','_C'),(source.get('normalTexture'),'normalMap','_N'),(prop.get('metallicRoughnessTexture'),'armMap','_M')]:
            if spec is None:continue
            ref=name+label
            if not (TEXTURES/(ref+'.png')).exists():
                inject(ref,self.image(spec),kind=='normalMap',kind=='normalMap')
            args[kind]=ref
        if 'emissiveFactor' in source:args['glow']=[float(v)*source.get('extensions',{}).get('KHR_materials_emissive_strength',{}).get('emissiveStrength',1.) for v in source['emissiveFactor']]
        if details and suffix in details:args['fine']=True
        if overlay:args.update(overlay)
        if source.get('alphaMode') in ('MASK','BLEND') and 'colorMap' in args:args['cutout']=True
        if two:args['both']=True
        return finish(name,prop.get('baseColorFactor',[1.,1.,1.]),prop.get('roughnessFactor',1.),prop.get('metallicFactor',0.),**args)
def bay():
    """The south-west orientation. GLTF X points west, GLTF -Z points south.
    One reflection occurs only when changing the right-handed basis to UE axes.
    """
    source=json.loads((SHARED/'SouthAisleBay.placement.json').read_text(encoding='utf8'))
    ignore=set(source['context_objects_to_drop'])
    assert source['placements'][0]['azimuth_of_local_plus_x_deg_clockwise_from_true_north']==303.5
    assert tuple(source['anchor']['local'])==(-2.35,-20.75,0.)
    transform=np.array([[-1,0,0,-2.35],[0,0,-1,20.75],[0,1,0,0],[0,0,0,1]],dtype=float)
    details={'Shafts':(40.,19.),'Floor':(58.,58.),'Pier':(25.75,25.75),'Wall':(51.5,25.75)}
    detail_layers()
    batches={}
    audit={}
    for suffix in ('','.collision'):
        proxy=bool(suffix)
        model=Gltf(SHARED/('SouthAisleBay'+suffix+'.glb'))
        for name,prim,T in model.nodes(transform):
            if name in ignore or name.startswith('Context_'):continue
            if proxy:key='BayWalkProxy'
            elif name.startswith('Column'):key=name.rsplit('_',1)[0]
            elif name.startswith('Wall_'):key='WindowWall'
            elif name.startswith('Lamp_'):key='Lamp'
            elif name.startswith('Vault') or name.startswith('Arch'):key='Vault'
            else:key=name
            key='Aisle_'+key
            if key not in batches:batches[key]=Piece(key,'Proxy' if proxy else 'Art',df=key in ['Aisle_Vault','Aisle_WindowWall','Aisle_Floor'] or 'Column' in key)
            p,n,uv,tri,c=model.geom(prim,T)
            mat='Collision' if proxy else model.material(prim['material'],'Bay_',details,two=True)
            if name=='Wall_PierReturns' and mat=='Bay_Pier':
                # Seat the plinth at the junction with the wall. Lower
                # both bevels together to retain the 2.6 mm bed joint.
                end=(p[:,1]>34.70)&(np.abs(p[:,2]-.25)<.009)
                p[end,2]-=.005
            scale=details.get(mat.removeprefix('Bay_'),(1.,1.))
            batches[key].raw(mat,p,n,uv,tri,c,uv*np.asarray(scale))
            audit[name]=[np.round(p.min(0),4).tolist(),np.round(p.max(0),4).tolist(),mat,len(tri)]
        del model
    for key,m in batches.items():m.save()
    lamp((-7.02,25.85,3.72),'Oil',100,580,2400)
    # Temporary bounce to test exposure inside the enclosed bay.
    lamp((-6.1,26.,8.17),'SkyFill',425,1090,4600)
    emit(OUT/'BayImport.json',audit)
    print('visually integrated objects',sum(1 for x in audit if not x.startswith('Col_')),'collision helpers',sum(1 for x in audit if x.startswith('Col_')))
    inspection('Bay',[
        stop('Along',0.,25.85,0,13,178,1.7),
        stop('InBay',-6.65,22.35,0,7,93,1.2,False),
        stop('Vault',-6.83,25.0,0,67,157,1.15,False),
        stop('Capital',-3.78,23.74,0,57,-63,1.1,False),
        stop('Foot',-3.41,21.98,0,-39,-47,1.15,False),
        stop('Sunlight',0.,25.85,0,6,173,1.35,False),
        stop('Oil',-6.8,22.35,0,10,95,4.,False,True)])
if __name__=='__main__':
    bay();publish([0,25.85,0],[6,180])
