"""Read the game geometry and check the surface, vertex coverage and UVs."""
from stonework import DATA,VERTEX
from pathlib import Path
import numpy as np
import json,sys

def mesh(key,source,record):
    file=DATA/(key+'.regia')
    header,nv,nf,nm=np.fromfile(file,dtype='<i4',count=4)
    assert header==115023 and len(record['materials'])==nm
    points=np.fromfile(file,dtype=VERTEX,offset=16,count=nv)
    faces=np.fromfile(file,dtype='<i4',offset=16+nv*VERTEX.itemsize).reshape((-1,4))
    assert len(faces)==nf
    selected=faces[faces[:,3]==record['materials'].index(source),:3]
    return points[np.unique(selected)],points[selected]

def audit(key,source,record,materials):
    mat='Panel_'+source
    recipe=materials[mat].copy()
    assert recipe.pop('mosaic')==mat+'_C'
    assert recipe==materials['GoldVault'],(key,recipe)
    v,tri=mesh(key,mat,record)
    x,y,z=v['pos'].astype('f8').T
    d={'ImperialWall':lambda:x+38.35+.5*1.781+.151,
       'SouthPorch':lambda:y-35.126+4.272-.575,
       'Chalke':lambda:y-138.07+12.071+.5*1.547,
       'Sanctuary':lambda:(np.sqrt(((x-38.019)**2+y*y)/7.276**2+((z-23.651)/7.391)**2)-1.)*7.391,
       'GreatDome':lambda:(np.sqrt((x*x+y*y)/16.037**2+((z-44.831)/10.709)**2)-1.)*16.037}
    deviation=np.max(np.abs(d[key]()))*1000.
    tint=v['rgba'][:,3]
    blended=np.count_nonzero((tint>0)&(tint<255))
    assert min(tint)==0 and max(tint)==255 and blended>=120,(key,blended)
    assert (v['detail']>0).all() and (v['detail']<1).all()
    # Verify winding, near-unit normals, and a nonsingular physical UV
    # everywhere including the pole. The binary format uses reversed indices.
    l=np.linalg.norm(v['normal'],axis=1)
    assert max(abs(l-1))<1.e-5
    dx=tri['pos'][:,1:,:]-tri['pos'][:,:1,:]
    area=np.cross(dx[:,1],dx[:,0])
    norm=np.linalg.norm(area,axis=1)
    cosine=np.sum(area*tri['normal'][:,0],axis=1)/norm
    uv=tri['uv'].astype('f8')*materials[mat]['metres']
    deriv=uv[:,1:,:]-uv[:,:1,:]
    density=np.abs(np.linalg.det(deriv))/norm
    assert min(cosine)>.989 and min(density)>.975 and max(density)<1.68
    # Coincident corners share identical projected pigment and tint.
    points=np.round(v['pos'].astype('f8')*1e4).astype('i4')
    _,first,indices=np.unique(points,axis=0,return_index=True,return_inverse=True)
    reference=v[first[indices.ravel()]]
    for channel in ('uv','rgba','detail','normal'):
        assert np.allclose(v[channel],reference[channel],atol=1.e-4),(key,channel)
    assert deviation<.025,(key,deviation)
    print(f'{key}  {source}  {len(tri)} faces  {blended} blended corners  {deviation:.5f} mm max vertex error  UV area {min(density):.3f}-{max(density):.3f}')

def run(path):
    d=json.loads(path.read_text('utf8'))
    materials=d.get('materials') or d['surfaces']
    for key,source in [('ImperialWall','RoyalLunette'),('SouthPorch','Vestibule'),('Chalke','Chalkites'),('Sanctuary','Apse'),('GreatDome','RoyalLunette')]:
        audit(key,source,d['meshes'][key],materials)

if __name__=='__main__':
    run(Path(sys.argv[1]) if len(sys.argv)>1 else DATA/'world.json')
