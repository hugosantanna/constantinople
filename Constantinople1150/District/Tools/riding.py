"""Bake the two playable routes and Wayfarer transitions into First Hill only."""
import struct
import numpy as np
import stonework as sw
import riding_art as art
import riding_path as paths
import rider_pose
from monastery_site import BEARING
from mangana_home import site,DOOR,FLOOR
from shore_pack import append

FILE='FH_Riding.regia'
VERSION=115084


def bake(world,source):
    rig=rider_pose.Traveller(source/'Wayfarer.person')
    inbound,trial=paths.courses(world)
    stable=world['monastery']['stable']['stall']
    door=site().pt(DOOR,3.24,FLOOR+.014)
    count=61
    data=bytearray(struct.pack('<4i3f',VERSION,len(rig.names),len(rig.indices),count,
                               rider_pose.MOUNT_SECONDS,rider_pose.BOARD_OFFSET*100,paths.MOUNT*100))
    data.extend(struct.pack('<7f',*[x*100 for x in stable],BEARING-90.,*[x*100 for x in door]))
    for route in (inbound,trial):
        data.extend(struct.pack('<i',len(route)))
        data.extend((route*100).astype('<f4').tobytes())
    for i in rig.indices:
        data.extend(struct.pack('<i32s',i,rig.names[i].encode('ascii')))
    left,right=[rider_pose.frames(rig,side,count) for side in (1,-1)]
    assert np.allclose(left[-1],right[-1],atol=.0001)
    for keys in (left,right):
        assert np.isfinite(keys).all()
        assert np.max(np.abs(np.linalg.norm(keys[:,:,:4],axis=-1)-1.))<.0001
        data.extend(keys.astype('<f4').tobytes())
    return data,dict(approach=paths.metres(inbound),trial=paths.metres(trial),mount=paths.MOUNT,
                     stall=stable,door=door,keys=count,joints=len(rig.indices))


def install(world,source):
    if 'FH_FishDriver' not in world.get('fishing',{}).get('models',{}):
        return dict(enabled=False)
    data,meta=bake(world,source)
    record=append(world,art.KEY,art.model)
    sw.writebytes(sw.DATA/FILE,data)
    record.update(file=FILE,sha256=sw.digest(data),**meta)
    world['riding']=record
    return record
