"""Verify the Augustaion statue against the uncut city and Claude's cast."""
from hashlib import sha256
import json

import numpy as np

from campaign_mesh import load
import justinian_rider as rider
from mesh_record import matches_piece


def unchanged_pose():
    """Check the approved pose independently of the renderer and C export.

    Hash the positions from version B outside the head in workshop metres.
    The headdress changed vertex order and the artist rebaked the patina.
    Sorting XYZ records keeps the test independent of both changes.
    """
    with np.load(rider.SOURCE,allow_pickle=False) as data:
        v=data['v']
    x,y,z=v.T
    head=(z>2.33)&(x>-.228)&(x<.13)&(np.abs(y)<.22)
    other=v[~head]
    assert len(other)==154534
    positions=other[np.lexsort(other.T)].astype('<f4')
    assert sha256(positions.tobytes()).hexdigest()==(
        '4821a76780e5ebe013d1c24786c2a33755b050efa3b0c72104cd4a849be82e68')


def pose(points):
    # Resolve the game's geographic east independently from the exporter.
    angle=np.deg2rad(-33.5)
    east=np.array([np.cos(angle),np.sin(angle),0.])
    right=np.array([-east[1],east[0],0.])
    offset=points-(-56.786,104.72,36.345)
    forward,side,z=offset@east,offset@right,offset[:,2]
    assert np.isclose(z.max(),6.402007,atol=.0001)
    for front in (-1,1):
        for flank in (-1,1):
            hoof=(forward*front>.41)&(side*flank>.058)&(z<1.1)
            bottom=z[hoof].min()
            if (front,flank)==(1,-1):
                assert .72<bottom<.73     # lifted left foreleg
            else:
                assert -.031<bottom<-.028 # three hooves bedded in marble
    # Every contact point has at least half a metre of marble to the bevel.
    assert np.abs(points[z<.08,:2]-(-56.75,104.72)).max()<2.5735-.5
    # The extended right fingers lead the cross above the left-hand globe.
    fingers=(side>.42)&(forward>1.46)&(z>5.25)
    cross=(side<-.72)&(z>5.55)
    assert 5.70<z[fingers].min()<z[fingers].max()<5.84
    assert .75<forward[cross].min()<forward[cross].max()<.81
    assert 1.56<forward[fingers].max()<1.58


def verify(world,source,original,generated):
    def actors(data,key):
        return [row[1:] for row in data['actors'] if row[0]==key]
    name,old,stairs=rider.CAST,rider.STUDY,'ImperialStairs'
    assert old not in world['meshes'] and not actors(world,old)
    assert old not in world['surfaceOverrides']
    assert actors(world,name)==actors(source,old) and len(actors(world,name))==1
    assert actors(world,stairs)==actors(source,stairs) and len(actors(world,stairs))==1
    assert world['meshes'][stairs]==source['meshes'][stairs]
    assert world['meshes'][stairs]['collision'] and world['meshes'][stairs]['proxy']
    original_record=source['meshes'][old]
    mesh=world['meshes'][name]
    for flag in ('collision','proxy','nanite','cast','df'):
        assert mesh[flag]==original_record[flag]
    path=generated/(name+'.regia')
    attrs={k:v for k,v in mesh.items() if k!='hash'}
    assert matches_piece(name,attrs,path.read_bytes(),mesh['hash'])
    v,f=load(path)
    base,slots,faces=rider.column(original/(old+'.regia'),original_record)
    assert np.array_equal(v[:len(base)],base) and np.array_equal(f[:len(faces)],faces)
    assert mesh['materials']==slots+[rider.FINISH]
    assert mesh['triangles']==len(f)==len(faces)+362482
    assert (f[len(faces):,3]==len(slots)).all()
    finish=world['materials'][rider.FINISH]
    assert finish['castPatina'] and tuple(finish['color'])==rider.RANGE
    assert finish['metal']==1. and finish['rough']==.34
    assert rider.FINISH not in world['surfaceOverrides'][name]
    cast=v[len(base):]
    pos,normals,uv,ids,rgba=rider.cast()
    unchanged_pose()
    for field,values in [('pos',pos),('normal',normals),('uv',uv),('detail',uv),('rgba',rgba)]:
        assert np.isfinite(cast[field]).all()
        assert np.array_equal(cast[field],values.astype(cast[field].dtype)),field
    assert np.allclose(np.linalg.norm(cast['normal'],axis=1),1.)
    assert np.ptp(cast['rgba'][:,3])==255
    # Reproduce the importer's area rejection and clockwise winding exactly.
    ids=ids[:,::-1]
    a,b,c=(cast['pos'][i] for i in ids.T)
    area=np.cross(b-a,c-a)
    keep=np.einsum('ij,ij->i',area,area)>1e-16
    assert np.array_equal(f[len(faces):,:3]-len(base),ids[keep])
    volume=np.einsum('ij,ij->',a[keep]-rider.SOCKET,area[keep])/6./(2.37**3)
    assert np.isclose(volume,-.91473258,atol=.00001)
    t=cast['uv'][ids[keep]]
    x,y=t[:,1]-t[:,0],t[:,2]-t[:,0]
    assert np.abs(x[:,0]*y[:,1]-x[:,1]*y[:,0]).min()>1.e-17
    pose(cast['pos'])
    print('Justinian C, coin helmet, approved pose facing east, three planted hooves, original column and stairs')


if __name__=='__main__':
    from campaign import DEST, SOURCE
    def read(folder):
        return json.loads((folder/'world.json').read_text('utf8'))
    verify(read(DEST),read(SOURCE),SOURCE,DEST)
