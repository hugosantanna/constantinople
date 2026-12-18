"""Pack one self-contained set of city buffers for file:// and offline use.
No browser networking or local file permissions required beyond loading scripts.
"""
from geography import *
from relief import pack, X0,Z0,STEP,FAR_X,FAR_Z,FAR_STEP
from base64 import b64encode
from collections import defaultdict
import gzip
import struct
def encode(data,compress=True):
    if compress:data=gzip.compress(data,compresslevel=6,mtime=0)
    return b64encode(data).decode('ascii')
def assemble():
    bundle={}
    for name in ['grain','stone','ground']:
        bundle[name]=encode((OUT/(name+'.jpg')).read_bytes(),False)
    bundle['scale']=json.loads((BUILD/'repeat.json').read_text())
    bundle['grids']=[]
    for layer,x,z,step in [('relief',X0,Z0,STEP),('horizon',FAR_X,FAR_Z,FAR_STEP)]:
        h=pack(np.load(BUILD/(layer+'.npy')))
        # Row delta coding improves compression of the height field.
        delta=h.copy();delta[:,1:]-=h[:,:-1]
        bundle['grids'].append([x,z,step,h.shape[0],encode(delta.tobytes())])
    obj=json.loads((BUILD/'objects.json').read_text(encoding='utf8'))
    batch=defaultdict(list)
    for family,shape,lod,inst in obj['draws']:
        batch[shape,lod].extend(inst)
    groups=[];raw=[]
    for (shape,lod),items in sorted(batch.items()):
        # Position floats, scale floats, clockwise yaw and packed surface key.
        array=np.asarray(items,dtype='f')
        packed=np.empty((len(items),8),dtype='<f4')
        packed[:,:7]=array[:,:7]
        packed[:,6]*=pi/180
        packed.view('<u4')[:,7]=array[:,7].astype('<u4') | (array[:,8].astype('<u4')<<24)
        # Spatial sort for faster distance culling.
        order=np.lexsort((packed[:,0]//112,packed[:,2]//112))
        raw.append(packed[order].tobytes())
        groups.append([shape,lod,len(items)])
    payload=dict(shapes=obj['shapes'],groups=groups,surfaces=obj['surfaces'])
    bundle['geometry']=encode(json.dumps(payload,separators=(',',':')).encode())
    bundle['transforms']=encode(b''.join(raw))
    path=OUT/'world.js'
    tmp=BUILD/'world.tmp'
    tmp.write_text("window.CITY_DATA="+json.dumps(bundle,separators=(',',':'))+';\n',encoding='ascii')
    tmp.replace(path)
    print('instance batches',len(groups),'bundle',round(path.stat().st_size/1e6,2),'MB')
if __name__=='__main__':assemble()
