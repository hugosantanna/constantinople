"""Fit the First Hill traveller without changing the city or its motion library.

Only the period garment is baked here. The original head remains a complete
fallback until a separately installed actor and all its hair can draw.
"""
import json
from math import tau
import struct

import numpy as np

import stonework as sw


POINT=np.dtype([('corner',sw.VERTEX),('bones','8u1'),('weights','8u1')])
KEY='FH_TravellingCoat'


def smooth(x,width):
    u=np.clip(x/width,0.,1.)
    return u*u*(3.-2.*u),6.*u*(1.-u)/width


def tailor(verts):
    """Take in the waist. Use the inverse transpose for the cloth normals."""
    corner=verts['corner']
    x,y,z=corner['pos'].T
    low,dl=smooth(z-.40,.54)
    high,dh=smooth(1.43-z,.36)
    mid,dm=smooth(.307-np.abs(x),.126)
    w=low*high*mid
    dx=-low*high*np.sign(x)*dm
    dz=(dl*high-low*dh)*mid
    a,b=.087,.115
    normals=corner['normal']
    nx,ny,nz=normals.T
    ny/=1.-b*w
    nx[:]=(nx+b*y*dx*ny)/(1.-a*(w+x*dx))
    nz+=(a*x*nx+b*y*ny)*dz
    normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1.e-9)
    x*=1.-a*w
    y*=1.-b*w


def underlap(verts,faces,slots):
    """Tuck the original neckline and the tops of the woven bands under
    the new facing. Leave all weights, cuffs, sleeve seams and skin alone.
    """
    shirt=[slots.index(key) for key in ('Homespun','WovenBands','Brocade')]
    ids=np.unique(faces[np.isin(faces[:,3],shirt),:3])
    corner=verts['corner']
    x,y,z=corner['pos'][ids].T
    y-=.024
    radius=np.maximum(np.hypot(x,y),1.e-6)
    shoulder,dr=smooth(.180-radius,.071)
    neck,dz=smooth(z-1.342,.113)
    depth=.032
    corner['pos'][ids,2]-=depth*shoulder*neck
    normal=corner['normal'][ids]
    normal[:,2]/=1.-depth*shoulder*dz
    radial=depth*neck*dr*normal[:,2]/radius
    normal[:,0]-=radial*x
    normal[:,1]-=radial*y
    corner['normal'][ids]=normal/np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-9)


def facing(level,joint,slots):
    """Turned linen, a madder wool yoke and a chased bronze clasp.

    The yoke uses the same upper spine as the shoulder cloth. Its inner
    return sits inside the fitted neck even as the visitor looks aside.
    """
    pieces=[]
    steps=(80,48,24,16)[level]
    angle=np.linspace(0.,tau,steps+1)[None,:]
    c,s=np.cos(angle),np.sin(angle)

    def strip(material,x,y,z,dye):
        positions=np.stack(np.broadcast_arrays(x,y,z),axis=2)
        rows,cols=positions.shape[:2]
        along=np.gradient(positions,axis=1)
        along[:,-1]=along[:,0]=(positions[:,1]-positions[:,-2])*.5
        normal=np.cross(np.gradient(positions,axis=0),along).reshape(-1,3)
        normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),1.e-9)
        vv=np.zeros(rows*cols,dtype=POINT)
        vv['bones'][:,0]=joint
        vv['weights'][:,0]=255
        q=vv['corner']
        q['pos']=positions.reshape(-1,3)
        q['normal']=normal
        if material=='WovenBands':
            # The tablet pattern runs along V. Keep a full motif across
            # the narrow edge, including its two fine gold borders.
            v,u=np.meshgrid(np.linspace(.0,15.,cols),np.linspace(0.,1.,rows))
        else:
            u,v=np.meshgrid(np.linspace(0.,2.,cols),np.linspace(.0,.22,rows))
        q['uv']=q['detail']=np.stack([u,v],axis=-1).reshape(-1,2)
        q['rgba'][:,:3]=np.rint(np.clip(np.broadcast_to(dye,positions.shape),0.,255.)).reshape(-1,3)
        q['rgba'][:,3]=255
        # Unreal reverses source winding. The seam has two UVs.
        f=np.arange(rows*cols,dtype='<i4').reshape(rows,cols)[:-1,:-1].reshape(-1,1)
        ii=(f+np.array([0,1,cols,1,cols+1,cols],'<i4')).reshape(-1,3)
        faces=np.full((len(ii),4),slots.index(material),'<i4')
        faces[:,:3]=ii
        pieces.append((vv,faces))

    def collar(material,profile,tint):
        rx,ry,height=np.asarray(profile).T[:,:,None]*.001
        wrinkle=.0013*np.sin(11.*angle+.7)+.0009*np.sin(17.*angle)
        tone=.933+.074*np.sin(5.*angle+1.7)+.054*np.cos(17.*angle)
        shoulder=np.clip((rx-.065)/.068,0.,1.)
        lift=(.009+.044*shoulder)*s*s
        strip(material,(rx+wrinkle)*s,.024+(ry+wrinkle)*c,
              height+lift-.006*c-.0015*s,tone[:,:,None]*np.array(tint))

    collar('Homespun',[(100,85,1405),(84,77,1438),(66,65,1459),(60,61,1466),
                       (55,55,1468),(43,41,1464)],[153,117,74])
    collar('MadderWool',[(126,106,1382),(132,114,1385),(133,117,1389),
                         (121,107,1405),(103,97,1428),(84,78,1449),
                         (70,71,1456),(63,62,1454)],[65,15,8])
    collar('WovenBands',[(134,118,1389),(130,115,1394),(126,112,1399)],[234,215,187])

    # Incline the disc to follow the breast. The raised bosses and rim
    # catch oblique light even when the face is in shade.
    rings=[(.1,8.,23),(5.,7.6,38),(8.,6.4,61),(8.6,4.4,32),(9.5,5.,163),
           (11.,6.,198),(12.,3.,89),(13.,2.,31),(16.,2.7,115),(18.,3.,139),
           (19.,2.,55),(20.,4.,144),(21.,4.6,180),(22.,3.6,136),(22.5,-3.,50)]
    if level>=2:rings=rings[0:5:2]+rings[5:14:2]+[rings[-1]]
    r,d,value=np.asarray(rings).T[:,:,None]
    d=d+(1.8+.95*np.cos(angle*16.))*((r>=15.)&(r<=18.))
    warm=value[:,:,None]*np.array([1.,.61,.30])
    glass=value[:,:,None]*np.array([.09,.59,.62])
    strip('CopperThin',.001*r*s,.120+.00080*d-.00060*r*c,1.421+.00060*d+.00080*r*c,
          np.where((r<9.)[:,:,None],glass,warm))
    return pieces


def fit(payload,record):
    """Keep the skeleton and four levels. Split face triangles from hands."""
    magic,count,sections,levels=struct.unpack_from('<4i',payload)
    assert magic==115071 and count==record['bones'] and levels==len(record['lods'])==4
    assert len(record['materials'])==sections
    assert sw.digest(payload+json.dumps(record['materials']).encode())==record['hash']
    offset=16+48*count
    names=[struct.unpack_from('<32s',payload,16+48*i)[0].rstrip(b'\0') for i in range(count)]
    assert {b'neck_01',b'head',b'HeldLoaf'}<=set(names)
    slots=list(record['materials'])
    skin,=[name for name in slots if name.startswith('Portrait') and name.endswith('_Near')]
    assert 'Iris' in slots and 'Lock' in slots
    slots.append('PortraitHead_'+skin)
    output=bytearray(payload[:offset])
    struct.pack_into('<i',output,8,len(slots))
    sizes=[]
    splits=[]
    for level in range(levels):
        n,m=struct.unpack_from('<2i',payload,offset)
        assert [n,m]==record['lods'][level]
        offset+=8
        original=np.frombuffer(payload,POINT,n,offset)
        vv=original.copy()
        offset+=POINT.itemsize*n
        ff=np.frombuffer(payload,'<i4',m*4,offset).reshape(m,4).copy()
        offset+=16*m
        assert ff[:,:3].min()>=0 and ff[:,:3].max()<n
        # A wide clear band separates crown and neck from the wrists
        # in the bind pose. Reject future meshes that bridge the split.
        rows=np.flatnonzero(ff[:,3]==slots.index(skin))
        tri=ff[rows,:3]
        z=vv['corner']['pos'][tri,2]
        cap=(z>1.34).all(axis=1)
        assert cap.any() and (~cap).any() and z[~cap].max()<1.20
        ff[rows[cap],3]=sections
        wrists=np.unique(tri[~cap])
        splits.append([int(cap.sum()),int((~cap).sum())])
        tailor(vv)
        # The bottom edge of the fallback neck reaches the top of the
        # chest taper. Keep that original mesh intact down to its seam.
        fallback=np.unique(tri[cap])
        vv[fallback]=original[fallback]
        underlap(vv,ff,slots)
        assert np.array_equal(vv['bones'],original['bones']) and np.array_equal(vv['weights'],original['weights'])
        assert np.array_equal(vv['corner']['pos'][wrists],original['corner']['pos'][wrists])
        rgb=vv['corner']['rgba'][wrists,:3]
        vv['corner']['rgba'][wrists,:3]=np.rint(np.minimum(255.,rgb*[1.10,1.15,1.14]))
        vertices=[vv]
        triangles=[ff]
        for v,f in facing(level,names.index(b'spine_03'),slots):
            f[:,:3]+=n
            n+=len(v)
            vertices.append(v)
            triangles.append(f)
        vv=np.concatenate(vertices)
        ff=np.concatenate(triangles)
        assert vv['bones'].max()<count and (vv['weights'].sum(axis=1)==255).all()
        assert np.isfinite(vv['corner']['pos']).all() and np.isfinite(vv['corner']['normal']).all()
        assert set(ff[:,3])==set(range(len(slots)))
        assert ff[:,:3].min()>=0 and ff[:,:3].max()<len(vv)
        output+=struct.pack('<2i',len(vv),len(ff))+vv.tobytes()+ff.tobytes()
        sizes.append([len(vv),len(ff)])
    assert offset==len(payload)
    blob=bytes(output)
    return blob,dict(key=KEY,bones=count,lods=sizes,materials=slots,
                     hash=sw.digest(blob+json.dumps(slots).encode())),splits


def review():
    # One place and a stationary lens. Turn the character so the sides
    # and the neckline can be compared under the very same lighting.
    return [sw.stop(name,8.35,231.30,-.343,0.,yaw,pause,True,night)+[fov]
            for name,yaw,fov,pause,night in [
                ('Front',4.,27.,8.,False),('Quarter',-26.,28.,1.48,False),
                ('Profile',75.,31.,1.82,False),('Yoke',-18.,48.,1.78,False),
                ('Coat',11.,70.,1.41,False),('Mantle',166.,59.,1.32,False),
                ('ByLamp',-13.,34.,3.7,True)]]


def street():
    # Stand in the open part of the Tribunal, among the Mese shops and
    # just inside the market. The final portrait has light from the sky
    # and adjacent stone below the roof line of the Milion.
    return [sw.stop(name,x,y,z,0.,yaw,pause,True,False)+[fov]
            for name,x,y,z,yaw,fov,pause in [
                ('Court',-46.,231.30,-.343,-17.,17.8,8.),
                ('Stoa',-159.3,123.1,-.48,-25.,18.4,3.1),
                ('OpenStreet',-206.5,139.8,-.48,6.,17.,2.42),
                ('Conversation',-216.90,141.90,-.48,-11.,47.,2.7),
                ('Waist',-43.,233.4,-.343,-16.,34.5,2.36),
                ('Standing',-47.3,235.2,-.343,-12.,54.,2.72),
                ('Milion',-145.6,120.4,-.48,-9.,23.,2.55)]]


def build(world,source):
    base,=[r for r in world['people'] if r['key']=='Wayfarer']
    blob,record,splits=fit((source/'Wayfarer.person').read_bytes(),base)
    slot=record['materials'][-1]
    src=slot.removeprefix('PortraitHead_')
    recipe=world['materials'][src]
    assert world['materials'].setdefault(slot,dict(recipe))==recipe
    sw.surfaces[slot]=dict(recipe)
    sw.writebytes(sw.DATA/(KEY+'.person'),blob)
    world['trialCostume']=record
    sw.inspection('TravellerStudy',review())
    sw.inspection('TravellerStreet',street())
    return dict(costume=KEY,hash=record['hash'],bones=record['bones'],levels=record['lods'],
                headAndHandTriangles=splits)
