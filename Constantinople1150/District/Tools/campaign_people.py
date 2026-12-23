"""Keep complete routes on this side of the cut. Preserve local schedules."""
import hashlib
import struct

import numpy as np
from shapely import contains_xy

import stonework as sw
from campaign_area import REGION


def residents(source,world,additional,watch):
    raw=(source/'Visits.regiapath').read_bytes()
    tag,n=struct.unpack_from('<2i',raw)
    if tag!=115081 or n!=world['population']:
        raise ValueError('Recheck the resident format and schedules before cutting this city')
    index={}
    rows=[]
    i=8
    for visit in range(n):
        count=struct.unpack_from('<i',raw,i+12)[0]
        end=i+44+20*count
        xy=np.frombuffer(raw,'<f4',5*count,i+44).reshape(-1,5)[:,:2]*.01
        if contains_xy(REGION,*xy.T).all():
            index[visit]=len(rows)
            rows.append(raw[i:end])
        i=end
    # Remap scheduled houses without changing their task or survey data.
    homes=struct.unpack_from('<i',raw,i)[0]
    schedule=bytearray(raw[i:])
    pos=4
    for _ in range(homes):
        old,seed,duty,marks,size=struct.unpack_from('<5i',schedule,pos)
        struct.pack_into('<i',schedule,pos,index[old])
        pos+=20+size+12*marks
    world['watch']=[index[v] for v in world['watch'] if v in index]
    # Validate equipment against the actual file format read by
    # APassers::EquipTorches. Some jobs bypass the activity report.
    assert len(watch)==len(set(watch))
    for i in watch:
        assert 0<=i<len(additional),i
        model,expression,flags,stops=struct.unpack_from('<4i',additional[i])
        assert not flags&3 and expression==0 and stops>=2,(i,model,expression,flags,stops)
        world['watch'].append(len(rows)+i)
    rows.extend(additional)
    world['population']=len(rows)
    payload=struct.pack('<ii',tag,len(rows))+b''.join(rows)+schedule
    sw.writebytes(sw.DATA/'Visits.regiapath',payload)
    return dict(kept=len(index),homes=homes,additional=len(additional),removed=n-len(index),
                sha256=hashlib.sha256(payload).hexdigest())


def scenery(source,world):
    from fig_routes import key,redirected,circuits
    changes=circuits()
    meta=world['scenicPopulation']
    raw=(source/meta['file']).read_bytes()
    tag,n=struct.unpack_from('<ii',raw)
    if tag!=115091 or hashlib.sha256(raw).hexdigest()!=meta['sha256']:
        raise ValueError('Invalid or out of date street routes')
    rows=[]
    i=8
    total=night=0
    inner=REGION.buffer(-2.)
    for _ in range(n):
        points,count,zone,speed,yaw=struct.unpack_from('<3i2f',raw,i)
        end=i+20+12*points+20*count
        coords=np.frombuffer(raw,'<f4',points*3,i+20).reshape(-1,3)*.01
        if contains_xy(inner,*coords[:,:2].T).all():
            row=raw[i:end]
            name=key(coords)
            if name:
                line=changes.pop(name)
                assert contains_xy(inner,*np.asarray(line)[:,:2].T).all()
                row=redirected(row,name,line)
            rows.append(row)
            total+=count
            night+=sum(struct.unpack_from('<i',raw,j+4)[0]&1 for j in range(end-20*count,end,20))
        i=end
    assert i==len(raw) and rows
    if changes:
        raise ValueError('Review new scenic circuit boundaries near Mangana: '+str(sorted(changes)))
    payload=struct.pack('<ii',tag,len(rows))+b''.join(rows)
    sw.writebytes(sw.DATA/meta['file'],payload)
    world['scenicPopulation']=dict(meta,sha256=hashlib.sha256(payload).hexdigest(),
                                   count=total,night=night)
    return dict(circuits=len(rows),day=total,night=night)
