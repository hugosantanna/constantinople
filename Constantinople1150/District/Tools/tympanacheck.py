"""Check the exported tympana and their original plates, after world.py.

Run python Tools/tympanacheck.py from District. An optional world.json
argument supports an isolated export or Checks/Stages manifest. Pass --sight to
also check the sight lines against gallery geometry using embreex.
"""
import argparse,json,re
from pathlib import Path
import numpy as np
from stonework import ART,DATA,OUT,ROOT,TESTS,TEXTURES,VERTEX
import tympana as t

ROWS=((-1,'FathersNorth',t.NORTH),(1,'FathersSouth',t.SOUTH))
# Locations in the reference coordinates of the plates. These fingers
# lie outside the regular column division of their respective sheets.
FINGERS={
    'Theologian':[(235,170),(237,185),(246,196),(253,207),(273,242)],
    'Anthimos':[(501,175),(501,191),(515,204),(526,221)],
    'Armenia':[(226,165),(235,162),(233,184),(246,201),(258,215)]}

def read(path,record):
    with path.open('rb') as stream:
        magic,nv,nf,nm=np.fromfile(stream,'<i4',4)
        assert magic==115023 and nf==record['triangles'] and nm==len(record['materials']),path
        v=np.fromfile(stream,VERTEX,nv)
        f=np.fromfile(stream,'<i4',4*nf).reshape(-1,4)
        assert not stream.read(1) and np.array_equal(np.unique(f[:,:3]),np.arange(nv))
    for attr in ('pos','normal','uv','detail'):assert np.isfinite(v[attr]).all(),attr
    return v[f[:,:3]],f[:,3]

def landmarks(key,art,alpha):
    h,v,r=t.HEADS[key]
    samples=[(h,v-r+4),(h,v),(h,v+r-6),(h-50,300),(h+50,300),
             (h,600),(h,723),(h-50,744),(h+46,744)]+FINGERS.get(key,[])
    # Barycentric interpolation of the original UV1 triangles, including
    # the transition. Clamped triangles in the unused margin have no area.
    edges=art[:,1:]-art[:,:1]
    valid=np.abs(np.linalg.det(edges))>1.e-9
    inverse=np.linalg.inv(edges[valid])
    def sample(q):
        w=np.einsum('ij,ijk->ik',q-art[valid,0],inverse)
        w=np.column_stack((1.-w.sum(1),w))
        use=w.min(1)>=-1.e-5
        assert use.any(),(key,q)
        # Fully transparent margins can also project onto the same
        # atlas sample. Only the visible branch contributes pigment.
        return (w[use]*alpha[valid][use]).sum(1).max()
    scores=[sample(q) for q in samples]
    assert min(scores)>.9,(key,scores)
    # Test the entire unoccluded upper rim. Sampling a little on each
    # side catches a clipped nimbus, abrupt border or patch of bare gold.
    for a in np.linspace(-np.pi,0.,9):
        fade=[sample((h+(r+d)*np.cos(a),v+(r+d)*np.sin(a))) for d in (-4,0,7,11)]
        assert fade[0]>.95 and .63<fade[1]<.94 and .2<fade[2]<.53 and fade[3]<.23,(key,fade)
    return len(scores)

def lining(tri,area,key,side,j):
    gold=np.array(t.GOLD)
    xyz=tri['pos'].astype('f8')
    x=-side*xyz[:,:,0]-(j-3)*t.PITCH
    z=xyz[:,:,2]-t.level(key)
    assert np.max(abs(x))<t.R+.00001 and np.min(z)>-.00001,key
    assert np.max(abs(side*xyz[:,:,1]-(t.SIDE-t.FACE+t.depth(key))))<.00001,key
    # Projected area, including the ink, must equal one single recess.
    assert abs(area.sum()-t.arch(t.R).area)<.00001,key
    art=tri['detail'].astype('f8')
    ink=art[:,:,1]<0.
    assert (ink==ink[:,:1]).all(),key
    marked=ink[:,0]
    assert marked.any()==(key!='Unidentified'),key
    assert np.all(art[marked,:,1]==-1.) and np.all(tri['rgba'][marked]==[*gold,255]),key
    assert abs(area[marked].sum()-t.inscription(key).area)<.000003,key
    # K reveals the same gold under every letter and the blue dado under
    # the robe. An ordinary material split through a letter would show up.
    assert np.all(tri['rgba'][z>.59,:3]==gold),key
    assert np.any(np.all(tri['rgba'][z<.48,:3]==t.NAVY,axis=1)),key
    art=art[~marked]
    assert (art>0.).all() and (art<1.).all(),key
    alpha=tri['rgba'][~marked,:,3]/255.
    assert alpha.min()==0. and alpha.max()==1. and np.sum((alpha>0.)&(alpha<1.))>100,key
    sheet,index=t.SHEETS[key]
    art*=np.array([260*len(t.ATLASES[sheet]),780.])
    # The clamp has a different trace above and below each raised arm.
    # Check vertices and interpolated centres against both neighbours.
    active=alpha.mean(1)>.04
    u,v=art[active].mean(1).T
    assert np.all(u-t.split(sheet,index,v)>2.) and np.all(t.split(sheet,index+1,v)-u>2.),key
    u,v=art[alpha>0.].T
    assert np.all(u-t.split(sheet,index,v)>1.99) and np.all(t.split(sheet,index+1,v)-u>1.99),key
    h,d,r=t.HEADS[key]
    assert np.max(abs(h+x[~marked][alpha>0.]/.00289-u))<.001,key
    expected=755.-(z[~marked][alpha>0.]-.070)*(755.-d+r)/(t.SPRING+t.R-.112)
    assert np.max(abs(v-expected))<.001,key
    return landmarks(key,art,alpha)

def row(directory,world,side,name,keys):
    record=world['meshes'][name]
    materials=record['materials']
    assert materials==['GoldVault',t.BAND,*['Panel_'+k for k in keys]],name
    assert sum(actor[0]==name for actor in world['actors'])==1,name
    xyz0,xyz1=np.array(record['bbox'])
    assert np.allclose(xyz0,[-t.HALF,side*t.SIDE-t.FACE,t.LOW])
    assert np.allclose(xyz1,[ t.HALF,side*t.SIDE+t.FACE,t.HIGH])
    tri,ids=read(directory/(name+'.regia'),record)
    xyz=tri['pos'].astype('f8')
    delta=xyz[:,1:]-xyz[:,:1]
    normal=np.cross(delta[:,1],delta[:,0])
    size=np.linalg.norm(normal,axis=1)
    assert size.min()>1.e-8 and np.allclose(np.linalg.norm(tri['normal'],axis=2),1.)
    assert (np.einsum('ij,ikj->ik',normal,tri['normal'])/size[:,None]).min()>.99
    # Float rounding in sub-mm² engraving slivers affects the determinant.
    # Verify nonzero UVs everywhere, physical scale from 1 mm² upwards.
    uv=tri['uv'].astype('f8')*world['materials']['GoldVault']['metres']
    density=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))/size
    assert density.min()>0. and np.max(abs(density[size>=2.e-6]-1.))<.1,name
    assert (ids==0).sum()==10,name
    front=ids==1
    assert abs(normal[front,1].sum()*.5*-side+7*t.arch(t.R).area-2*t.HALF*(t.HIGH-t.LOW))<.00006,name
    for color in [t.NAVY,t.RED,t.PURPLE,t.TURQUOISE,t.SILVER]:
        assert np.any(np.all(tri['rgba'][front,0,:3]==color,axis=1)),(name,color)
    probes=0
    for j,key in enumerate(keys):
        use=ids==(j+2)
        probes+=lining(tri[use],size[use]*.5,key,side,j)
    print(name,len(ids),'triangles, 7 recesses,',probes,'portrait landmarks')

def sources(world,textures):
    materials=world['materials']
    # Check historical order separately from the exporter's definitions.
    assert t.NORTH==('Younger','Methodios','Thaumaturge','Chrysostom','Theophorus','Cyril','Athanasius')
    assert t.SOUTH==('Unidentified','Anthimos','Basil','Theologian','Dionysios','Nicholas','Armenia')
    assert len(t.SHEETS)==14 and set(t.SHEETS)==set(t.NORTH+t.SOUTH)
    for atlas,order in [('NorthWitnesses',(1,4,5)),('Patriarchs',(2,3,8)),('Alexandrians',(6,7)),
                        ('SouthWitnesses',(10,11,12)),('SouthernBishops',(13,14,9))]:
        assert t.ATLASES[atlas]==tuple((t.NORTH+t.SOUTH)[i-1] for i in order),atlas
    for plate,keys in t.ATLASES.items():
        source='Panel_'+plate+'_C'
        assert (ART/'Original'/(plate+'.png')).read_bytes()==(textures/(source+'.png')).read_bytes(),plate
        for key in keys:assert materials['Panel_'+key]==dict(materials['GoldVault'],mosaic=source),key
    source=(ROOT/'Source'/'Regia'/'DistrictMode.cpp').read_text('utf8')
    block=re.search(r'\bInferred\s*=\s*\{([^}]*)\}',source)
    assert block,'Missing inferred panel list'
    inferred=set(re.findall(r'MI_Panel_(\w+)',block[1]))
    keep={'Younger','Chrysostom','Theophorus'}
    assert set(t.SHEETS)-inferred==keep and set(t.LEGENDS)==set(t.SHEETS)-{'Unidentified'}
    print('5 unchanged plates, 13 inscriptions, 11 optional figures, 3 retained')

def visibility(world,study):
    from sight import Probe
    cast=Probe(bounds=([-12,-19,21],[12,19,27]),manifest=world,
               filter=lambda name,_:name.startswith(('SouthernGalleries','LightWall','Fathers'))).cast
    nave=Probe(bounds=([-11,-18,1],[11,18,27]),manifest=world)
    for side,name,keys in ROWS:
        points=np.array([(-side*((j-3)*t.PITCH+x),side*(t.SIDE-t.FACE+t.depth(key)),t.level(key)+z)
                         for j,key in enumerate(keys) for x in np.linspace(-.196,.196,23)
                         for z in (.060,.070,.093,.121,.497,.911,1.325,1.842)])
        for eye in [(0.,0.,1.699),(0.,-side*17.75,15.28)]:
            dist,_=cast(eye,points-eye)
            assert np.all(abs(dist-1.)<.0001),(name,eye,points[abs(dist-1.)>=.0001][:3])
        # Include the ambo, lamps and all other fixed fittings between
        # the visitor and the panels for the player-height detail views.
        xx,zz=np.meshgrid(np.linspace(-.65,.65,37),np.linspace(.07,2.18,51))
        for j,key in enumerate(keys):
            stop=study[key]
            eye=np.array([*stop[1:3],1.699])
            panel=np.stack((-side*((j-3)*t.PITCH+xx),
                            np.full_like(xx,side*(t.SIDE-t.FACE+t.depth(key))),
                            t.level(key)+zz),axis=-1)
            d,i=nave.cast(eye,panel-eye)
            blocked=(d<.9999)&(nave.names[i]!=name)
            assert not blocked.any(),(name,key,eye,np.unique(nave.names[i[blocked]]))
            centre=panel[zz.shape[0]//2,xx.shape[1]//2]-eye
            angles=np.degrees([np.arctan2(centre[2],np.linalg.norm(centre[:2])),
                               np.arctan2(centre[1],centre[0])])
            assert np.max(np.abs(angles-stop[4:6]))<.25,(key,angles,stop[4:6])
        print(name,2*len(points),'rays past the cornice,',len(keys)*xx.size,'past the furnishings')

def run(path,sight=False):
    path=Path(path).resolve()
    world=json.loads(path.read_text('utf8'))
    full=path.parent in (DATA.resolve(),(OUT/'Stages').resolve())
    if 'materials' not in world:world['materials']=world['surfaces']
    sources(world,TEXTURES if full else path.parent/'Textures')
    for args in ROWS:row(DATA if full else path.parent,world,*args)
    stops=json.loads(((TESTS if full else path.parent)/'BishopFlight.json').read_text('utf8'))['stops']
    assert {'North','South','Letters','Anonymous','Reveal','Shoes','AcrossNorth','AcrossSouth'}<={s[0] for s in stops}
    assert len(set(s[0] for s in stops))==len(stops) and all(s[7] and 10<=s[9]<=110 for s in stops)
    print('504 samples across the halo edges,',len(stops),'BishopFlight views')
    if full:
        floor=json.loads((TESTS/'BishopStudy.json').read_text('utf8'))['stops']
        study={s[0]:s for s in floor}
        assert len(study)==len(floor) and set(study)=={'North','South',*t.NORTH,*t.SOUTH}
        assert all(s[3]==0 and s[7] and 10<=s[9]<=110 for s in floor)
        print(len(study),'BishopStudy views on the nave floor')
    if sight:
        if not full:raise ValueError('--sight requires the full world or a post-gallery stage')
        for name in ('SouthernGalleries0','SouthernGalleries180','LightWall'):assert name in world['meshes'],name
        visibility(world,study)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path,nargs='?',default=DATA/'world.json')
    p.add_argument('--sight',action='store_true')
    args=p.parse_args()
    run(args.path,args.sight)
