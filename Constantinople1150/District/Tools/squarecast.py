"""Compile the bench and running-game characters into the ordinary street format."""
import json,struct
from pathlib import Path
import numpy as np
from stonework import DATA,writebytes,digest,emit
from motion import motion
from squarefolk import CACHE,PLAYERS,SEATED,SHAPES,measures,players,seated,runner,reach,sitter,knee_fold

def encode(o,index):
    def clip(n,d,pose):
        frames=np.stack([pose(j/n).local() for j in range(n)])
        assert np.isfinite(frames).all() and np.abs(np.linalg.norm(frames[:,:,:4],axis=-1)-1).max()<.0001
        return struct.pack('<if',n,d)+frames.tobytes()
    header=struct.pack('<if',len(o.rig.H),100.*o.rig.stride)
    if index<len(SEATED):
        # Fixed, seated speakers use the ordinary idle slot. The other
        # two are valid tracks for the common rig format, never sampled.
        idle=clip(126,[7.32,6.23,6.87,7.77][index],lambda t:sitter(o,index,t))
        brief=clip(3,2.,lambda t:sitter(o,index,t))
        return header+idle+brief+brief
    j=index-len(SEATED)
    idle=clip(89,4.63,lambda t:knee_fold(o,motion(o.rig,t,'Idle',o.name)))
    tag=clip(36,.49,lambda t:reach(o,j,t))
    run=clip(48,.599,lambda t:runner(o,j,t))
    return header+idle+tag+run

def signature():
    src=Path(__file__).parent
    files=['squarefolk.py','squarecast.py','ensemble.py','tailor.py','figure.py','wardrobe.py','motion.py']
    return digest(json.dumps(SHAPES,sort_keys=True).encode()+b''.join((src/f).read_bytes() for f in files))

def prepare():
    """Write only under Checks/Square. The production join copies the
    verified assets, preserving the ordinary cast and bakery library.
    """
    import ensemble,tailor
    CACHE.mkdir(parents=True,exist_ok=True)
    measures()
    key=signature()
    old=ensemble.DATA
    normal=tailor.nap
    # The same names and textile maps are already in the adult library.
    # Avoid invoking the texture artist while baking isolated characters.
    ensemble.DATA=CACHE
    tailor.nap=lambda:None
    results=[]
    try:
        for i,name in enumerate(SEATED+PLAYERS):
            dest=CACHE/(name+'.person')
            meta=CACHE/(name+'.json')
            track=CACHE/(name+'.anim')
            info=json.loads(meta.read_text('utf8')) if meta.is_file() else {}
            if info.get('source')!=key or not dest.is_file() or not track.is_file():
                o=seated(i) if i<len(SEATED) else players(i-len(SEATED))
                assert o.name==name
                rec=ensemble.rig_mesh(o)
                blob=encode(o,i)
                writebytes(track,blob)
                info=dict(source=key,model=rec,motion=digest(blob))
                emit(meta,info)
            rec=info['model']
            assert rec['key']==name and len(rec['lods'])==4
            assert digest(dest.read_bytes()+json.dumps(rec['materials']).encode())==rec['hash'],name
            assert digest(track.read_bytes())==info['motion'],name
            results.append(rec)
    finally:
        ensemble.DATA=old
        tailor.nap=normal
    return results

def join(cast,records):
    if not records:return cast
    raw=(DATA/cast['motions']).read_bytes()
    version,n=struct.unpack_from('<ii',raw)
    assert version==115077 and n==len(cast['people'])
    for q in records:
        name=q['key']+'.person'
        writebytes(DATA/name,(CACHE/name).read_bytes())
    joined=struct.pack('<ii',version,n+len(records))+raw[8:]+b''.join(
        (CACHE/(r['key']+'.anim')).read_bytes() for r in records)
    cast['motions']='Square.regiaanim'
    writebytes(DATA/cast['motions'],joined)
    cast['people'].extend(records)
    return cast

if __name__=='__main__':
    for rec in prepare():print(rec['key'],rec['bones'],'bones',rec['lods'][0][1],'triangles')
