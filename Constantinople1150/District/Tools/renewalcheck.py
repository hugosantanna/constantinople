"""Check the finished geometry of the reported piers, arches and mosaics.
Run after world.py. Does not require screenshots, Blender or the engine.
"""
import json
from math import hypot
from collections import Counter
import numpy as np
from stonework import DATA,TESTS,VERTEX
from inlaycheck import mesh

def read(world,name):
    info=world['meshes'][name]
    path=DATA/(name+'.regia')
    magic,nv,nf,nm=np.fromfile(path,'<i4',4)
    assert magic==115023 and nf==info['triangles'] and nm==len(info['materials']),name
    v=np.fromfile(path,VERTEX,nv,offset=16)
    f=np.fromfile(path,'<i4',4*nf,offset=16+nv*VERTEX.itemsize).reshape(-1,4)
    assert np.isfinite(v['pos']).all() and len(f)==nf
    return v,f,np.array(info['materials'])

def uprights(w):
    # Verify each capital, including the two faces unseen in the first report.
    posts=[a for a in w['actors'] if a[0].startswith('SquarePost')]
    assert len(posts)==8
    for key in {a[0] for a in posts}:
        v,t,m=read(w,key)
        g=v['pos'][np.unique(t[np.isin(m[t[:,3]],['Gilt','Porphyry']),:3])]
        margins=[]
        for axis in [0,1]:
            for side in [-1,1]:
                p=g[(g[:,axis]*side)>.5]
                assert len(p)>80
                assert p[:,2].min()>6.818 and p[:,2].max()<7.287
                assert (p[:,axis]*side).min()>.563
                assert np.max(abs(p[:,1-axis]))<.196
                margins.extend([p[:,2].min()-6.778,7.327-p[:,2].max()])
        print(key,'minimum accent clearance',round(min(margins)*1000,2),'mm')
    # Check the curved lower arcade and seven-chord gallery at both ends.
    for quadrant in ['EN','ES','WN','WS']:
        v,t,m=read(w,'Hemicycle_'+quadrant)
        coords=v['pos'][t[:,:3]]
        norm=np.cross(coords[:,2]-coords[:,0],coords[:,1]-coords[:,0])
        assert np.all(np.linalg.norm(norm,axis=1)>0)
        assert np.min((norm*v['normal'][t[:,0]]).sum(1))>=-1.e-6
    # Follow each arcade from corner to corner. The two end piers of
    # the western arcade are shared with the transverse north and south.
    from precinct import ROWX,ENDX,PITCH,COURT_Y
    court=[a for a in w['actors'] if a[0].startswith(('CourtLight','CourtVeins'))]
    used=set()
    for wall in range(3):
        bays=15 if wall==2 else 12
        for j in range(bays+1):
            if wall==2:x,y=ROWX,COURT_Y*(1.-2.*j/bays)
            else:x,y=ROWX+j*PITCH,COURT_Y*(1 if wall else -1)
            ids=[i for i,a in enumerate(court) if hypot(a[1]-x,a[2]-y)<.01]
            assert len(ids)==int(j%3!=0),(wall,j,ids)
            used.update(ids)
    assert len(used)==26
    print('Checked',len(posts),'square posts, four exedras and',len(used),'round atrium columns')

def glass(w):
    k='Panel_Hexapterygon'
    recipe=w['materials'][k].copy()
    assert recipe.pop('mosaic')==k+'_C'
    assert recipe==w['materials']['GoldVault']
    v,f=mesh('DomeTransitions',k,w['meshes']['DomeTransitions'])
    d=v['pos'].astype('f8')-[0.,0.,23.654]
    error=np.max(np.abs(np.linalg.norm(d,axis=1)-15.71*2**.5))
    a=v['rgba'][:,3]
    assert error<.000004 and np.all((v['detail']>0.)&(v['detail']<1.))
    margin=15.71-np.max(np.abs(d[a>0,:2]))
    assert margin>.28 and min(a)==0 and max(a)==255
    counts=Counter((int(x>0),int(y>0)) for x,y,z in d[a>0])
    assert len(counts)==4 and min(counts.values())==max(counts.values())
    xyz=f['pos'].astype('f8')
    n=np.cross(xyz[:,2]-xyz[:,0],xyz[:,1]-xyz[:,0])
    size=np.linalg.norm(n,axis=1)
    assert min(size)>1.e-8
    facing=(n*f['normal'][:,0]).sum(1)/size
    # The narrow top course runs behind the cornice whose lowest
    # ledge begins at 39.118 m. Check the visible and buried edges.
    assert min(facing)>0 and min(facing[xyz[:,:,2].min(1)<39.118])>.99
    print('Four winged figures, margin %.1f mm and surface deviation %.5f mm'%(margin*1000,error*1000))

def curve(w):
    # Mesh-space tests. The two imported end bays are also placed at a
    # half-turn. Use the inward edge of their uncut mosaic as the datum.
    fs=[]
    for side in ('South','North'):
        v,t,m=read(w,'Aisle_End'+side)
        pts=v['pos'][t[m[t[:,3]]=='End_EndArchBand',:3]].reshape(-1,3)
        fs.append(float(np.min(abs(pts[:,1]))))
    assert np.max(np.abs(np.array(fs)-20.342))<1.e-4
    gaps=[]
    for quadrant in ['EN','ES','WN','WS']:
        v,t,m=read(w,'Hemicycle_'+quadrant)
        face=v['pos'][t[np.isin(m[t[:,3]],['Naos_Soffit','Naos_AisleFace','Naos_Spandrel']),:3]].reshape(-1,3)
        assert 10.5<=face[:,2].min()<=10.52
        assert len(face)>110000
        gap=min(fs)-max(abs(face[:,1]))
        assert .45<gap<.48,(quadrant,gap)
        gaps.append(round(gap*1000,1))
        # Check the full trim too. A wider coping cannot cut the arch band.
        a=np.abs(v['pos'])
        here=(a[:,0]>20.4)&(a[:,0]<30.)&(a[:,2]>10.5)&(a[:,2]<12.54)
        assert min(fs)-np.max(a[here,1])>.43
    print('Clearance to aisle mosaic EN ES WN WS (mm)',gaps)

def stone(w):
    # Section into each shaft. The atlas names for the original central
    # nave and side bay identify their authored verde antico sheets.
    for prefix,n,key,z in [('AisleThessaly',8,'Verde',4.),('AisleJasper',4,'Verde',4.),
            ('GalleryMint',28,'Verde',3.),('GalleryPlain',12,'Verde',3.),
            ('GalleryAisle',24,'Proconnesian',3.),('ExedraRed',8,'Porphyry',4.),
            ('Aisle_Column_',8,'Bay_Shafts',4.),('Naos_Column_',8,'Naos_Shafts',4.)]:
        names=[a[0] for a in w['actors'] if a[0].startswith(prefix)]
        assert len(names)==n,(prefix,n,names)
        for k in set(names):
            v,t,m=read(w,k)
            h=v['pos'][t[:,:3],2]
            cut=(h.min(1)<z)&(h.max(1)>=z)
            assert key in set(m[t[cut,3]]),(k,m)
            if k=='ExedraRed':
                shaft=v['pos'][t[m[t[:,3]]==key,:3]].reshape(-1,3)
                assert .958<np.ptp(shaft[:,0])<.98
                assert abs(float(v['pos'][:,2].max())-10.51)<.0001
    print('Checked shaft materials at both levels and porphyry abacus height')

def upper_order(w):
    """Check the baked dimensions, abaci, parapets and the end-to-end
    continuity of the side and curved galleries. The western double order
    is separate and uses its own (older) dimensions.
    """
    from exedra import EX,EY,ER,ex_pos
    from transept import edge
    from mason import Frame
    from gallery_order import TURN,DEPTH,BEARING
    from math import sin,cos,tan,dist
    specs={'GalleryMint':(12,13.95,20.86),'GalleryMintTurn':(16,13.91,20.50),
           'GalleryPlainTurn':(8,13.91,20.50)}
    by_position={}
    for key,(count,base,top) in specs.items():
        rows=[a for a in w['actors'] if a[0]==key]
        assert len(rows)==count,(key,len(rows))
        v,indices,m=read(w,key)
        points=v['pos'].astype('f8')
        assert abs(points[:,2].min())<1.e-5
        assert abs(points[:,2].max()+base-top)<1.e-5
        assert set(['Verde','Proconnesian','Bronze','MarbleCut'])<=set(m)
        shaft=points[indices[m[indices[:,3]]=='Verde',:3]].reshape(-1,3)
        assert abs(np.hypot(shaft[:,0],shaft[:,1]).max()-.353)<1.e-5
        abacus=points[abs(points[:,2]+base-top)<1.e-5,:2]
        if key.endswith('Turn'):
            r=ER*sin(TURN)
            for d in (-DEPTH,DEPTH):
                x=BEARING*(1.-d*tan(TURN)/r)
                for side in (-1,1):
                    end=[side*x*cos(TURN),d/cos(TURN)+x*sin(TURN)]
                    assert np.linalg.norm(abacus-end,axis=1).min()<1.e-5
        for _,x,y,z,a,*scales in rows:
            assert abs(z-base)<1.e-5 and scales[:3]==[1.,1.,1.]
            pos=tuple(np.round((x,y),4))
            assert pos not in by_position
            by_position[pos]=key
    assert len(by_position)==36 and sum(a[0]=='GalleryPlain' for a in w['actors'])==4
    def check(key,curved,frames):
        v,f,m=read(w,key)
        xyz=v['pos'].astype('f8')
        n=v['normal'].astype('f8')
        height=20.5 if curved else 20.86
        base=13.91 if curved else 13.95
        end=22.694 if curved else 22.611
        keep=(xyz[:,2]>base-.01)&(xyz[:,2]<end+.01)
        xy=xyz[keep,:2]
        for a,wid,left,right in frames:
            # Pull out the actual nave-facing triangles. The cladding has
            # to cover every spandrel, with no backing faces or overlaps.
            centre=np.array([a.x,a.y])
            A=np.array([a.c,a.s])
            B=np.array([-a.s,a.c])
            approx=xy-centre
            region=(np.abs(approx@A)<wid*.5+.04)&(np.abs(approx@B)<.7)
            local=np.flatnonzero(keep)[region]
            localpts=xyz[local]
            q=localpts[:,:2]-centre
            x=q@A;y=q@B;z=localpts[:,2]
            # Ties, slab and the impost over the opening.
            assert np.any((abs(z-(base+1.2))<1.e-4)&(abs(y)<.138))
            assert np.any((abs(z-base)<1.e-4)&(abs(y)<.68))
            assert np.any((abs(z-(height-.105))<.031)&(abs(y)<.031))
            scale=1.-DEPTH*2.*tan(TURN)/wid if curved else 1.
            q=(abs(y-DEPTH)<.0001)&(abs(x)<wid*.5*scale+.00011)
            q&=(z>height-.0001)&(z<end+.0001)&((n[local,:2]@B)>.999)
            mask=np.zeros(len(xyz),dtype=bool)
            mask[local[q]]=True
            ids=f[mask[f[:,0]]&mask[f[:,1]]&mask[f[:,2]]]
            mats=set(m[ids[:,3]])
            assert {'Verde','Porphyry','RedMarble','Proconnesian'}<=mats and 'GoldVault' not in mats,(key,a.x,mats)
            p=xyz[ids[:,:3]]
            area=np.cross(p[:,2]-p[:,0],p[:,1]-p[:,0])[:,:2]@B
            assert min(area)>0
            r=(right-left)*.5
            rise=.84+.15*(r-.623) if curved else r*.983
            target=scale*(wid*(end-height)-16*r*rise*sin(np.pi/32.))
            assert abs(area.sum()*.5-target)<.00091,(key,area.sum()*.5,target)
    for side in (1,-1):
        nodes=[-11.2,-8.125,-4.875,-1.625,1.625,4.875,8.125,11.2]
        frames=[]
        for j,(x0,x1) in enumerate(zip(nodes,nodes[1:])):
            if j<6:assert by_position[(x1,side*17.35)]=='GalleryMint'
            wid=x1-x0
            a=Frame(None,-.5*(x0+x1)*side,side*17.35,0.,180 if side==1 else 0.)
            frames.append((a,wid,-wid*.5+(.134 if j==0 else BEARING),
                           wid*.5-(.134 if j==6 else BEARING)))
        check('SouthernGalleries'+('0' if side==1 else '180'),False,frames)
        for sx in (-1,1):
            nodes=[ex_pos(sx,side,i/7.) for i in range(8)]
            frames=[]
            for j,(u,v) in enumerate(zip(nodes,nodes[1:])):
                if j<6:
                    pt=np.round(np.round(v[:2],5),4)
                    assert by_position[tuple(pt)].endswith('Turn')
                a=edge(Frame(None),u,v,(sx*EX,side*EY,0))
                wid=dist(u,v)
                trim=[BEARING,BEARING]
                if j in (0,6):
                    stop=u if j==0 else v
                    trim[int(dist(stop,a.pt(.5*wid,0,0))<.001)]=1.014 if j==0 else 1.009
                frames.append((a,wid,-wid*.5+trim[0],wid*.5-trim[1]))
            check('Hemicycle_'+('E' if sx>0 else 'W')+('S' if side>0 else 'N'),True,frames)
    print('36 gallery columns and 42 inlaid arches. Straight 6.91 m on 3.25 m centres, curved 6.59 m.')

def relic(w):
    rows=[a for a in w['actors'] if a[0]=='DoubleArmRelic']
    assert len(rows)==1 and np.allclose(rows[0][1:5],[33.931,0.,1.685,90.])
    v,t,m=read(w,'DoubleArmRelic')
    # The exposed wood inside the double bezel is physically modelled.
    q=v['pos'][t[m[t[:,3]]=='Cedar',:3]]
    q=q[(q[:,:,1]>.027).all(1)]
    def width(height):
        row=q[(q[:,:,2].min(1)<=height)&(q[:,:,2].max(1)>=height)]
        points=[]
        for tri in row:
            for a,b in zip(tri,tri[[1,2,0]]):
                if (a[2]>height)!=(b[2]>height):
                    points.append(a[0]+(height-a[2])*(b[0]-a[0])/(b[2]-a[2]))
        return np.ptp(points)
    assert np.allclose([width(z) for z in (.19,.243,.275,.321,.368)],
                       [.024,.182,.024,.128,.024],atol=1.e-4)
    assert not w['meshes']['DoubleArmRelic']['collision']
    print('One double-barred relic, 128 mm upper arm, 182 mm lower arm')

def views():
    stops=json.loads((TESTS/'RenewalFlight.json').read_text('utf8'))['stops']
    assert all(s[7] and 9<=len(s)<=10 and (len(s)<10 or 20<=s[9]<=110) for s in stops)
    assert len(stops)==len(set(s[0] for s in stops))
    assert {'Relic','Feast','Crimson','Skew','WhitePier','Wine','Wings','Fountain','Walk','BayNorth','BaySouth','Hitch','Peg','Palm','Globe'}<={s[0] for s in stops}
    print(len(stops),'repeatable inspection views')

if __name__=='__main__':
    w=json.loads((DATA/'world.json').read_text('utf8'))
    uprights(w)
    glass(w)
    curve(w)
    stone(w)
    upper_order(w)
    relic(w)
    views()
