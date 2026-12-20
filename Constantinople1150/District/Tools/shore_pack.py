"""Add a single pack animal to the First Hill fisherman's costume library."""
import json
import struct
import numpy as np
import stonework as sw
import ensemble
import shore_fishing
import shore_pack_art as art

KEY='FH_PackDonkey'


def library(folder):
    if folder.resolve()==(sw.ART/'Scene').resolve():
        raise ValueError('The pack animal belongs to the campaign overlay')
    animal=art.model()
    bind=animal.bind
    src=list(animal.source())
    data=bytearray(struct.pack('<4i',115071,len(bind),len(src),4))
    for i,(name,p) in enumerate(bind.items()):
        data+=struct.pack('<32si3f',name.encode('ascii'),0 if i else -1,*p)
    # Preserve all lead rings on the low-poly variants. A reducer may
    # otherwise weld the last cut to a neighbour and drop the hand joint.
    assert src[-1][0]==art.LINE
    _,line,strip=ensemble.packed(src[-1:])
    strip[:,3]=len(src)-1
    counts=[]
    for level in range(4):
        mats,v,f=ensemble.packed(src[:-1],level)
        mats.append(art.LINE)
        triangles=np.concatenate((f,strip+np.array([len(v)]*3+[0],dtype='i')))
        verts=np.concatenate((v,line))
        if not level:
            # Reuse identical corners of adjacent stitches, cord and links.
            # UV seams, skin weights and tangent discontinuities stay split.
            _,take,remap=np.unique(verts.view('V60'),return_index=True,return_inverse=True)
            verts=verts[take]
            triangles[:,:3]=remap[triangles[:,:3]]
        counts.append([len(verts),len(triangles)])
        data+=struct.pack('<2i',*counts[-1])+verts.tobytes()+triangles.tobytes()
    code=sw.digest(bytes(data)+json.dumps(mats).encode())
    sw.writebytes(folder/(KEY+'.person'),data)
    rec=dict(key=KEY,hash=code,materials=mats,lods=counts,bones=len(bind))
    # APassers deserializes three resident clips before Lane households.
    # Supply two rest keys for each. FishPackMotion solves the live poses
    # from the path, the slopes and the hand, independently of clip time.
    rest=np.zeros((len(bind),7),dtype='<f4')
    rest[:,3]=1
    rest[:,4:]=list(bind.values())
    track=struct.pack('<if',2,1.)+2*rest.tobytes()
    return rec,struct.pack('<if',len(bind),104.)+3*track


def install(world):
    """Call after shore_fishing.install(). No driver means no asset or remap."""
    result=world.get('fishing',{})
    if 'FH_FishDriver' not in result.get('models',{}):
        return dict(enabled=False)
    people=world['people']
    if any(m['key']==KEY for m in people):
        raise ValueError('Pack already in the campaign library')
    if world['motions']!='FH_Fishing.regiaanim':
        raise ValueError('Install the fishing crew first')
    path=sw.DATA/world['motions']
    raw=path.read_bytes()
    first,split=shore_fishing.cast_boundary(raw,people)
    assert first==result['firstHousehold'] and sw.digest(raw)==result['motionSha256']
    rec,track=library(sw.DATA)
    result['visitsSha256']=shore_fishing.remap(sw.DATA,world,lambda i:i+(i>=first))
    people.insert(first,rec)
    merged=b''.join((struct.pack('<3i',115078,len(people),first+1),
                     memoryview(raw)[12:split],track,memoryview(raw)[split:]))
    sw.writebytes(path,merged)
    result.update(firstHousehold=first+1,motionSha256=sw.digest(merged))
    for name in rec['materials']:
        world['materials'].setdefault(name,sw.surfaces[name])
    info=dict(enabled=True,model=first,driver=result['models']['FH_FishDriver'],
              key=KEY,bones=rec['bones'],lods=rec['lods'],hash=rec['hash'])
    world['pack']=info
    return info
