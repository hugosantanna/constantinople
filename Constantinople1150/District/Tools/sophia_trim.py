"""Check visible joints in Hagia Sophia after the mesh join pass.

Samples mark the centres of the 100 overlapping pairs seen from interior
and roof cameras in cd7d111. These are district coordinates, in metres.
The signed axis is the direction towards the viewer. Test all matching
faces, including those behind the first one hit by a visibility ray.
"""
from collections import Counter,defaultdict

import numpy as np
import shapely

import joins
import sight
import vaultlights


SAMPLES={
    ('Aisle_WindowWall', 'Bay_Pier', 'Bay_Wall', '+Z'):(
        (-3.02837, 34.72311, 0.2487),
        (3.02837, -34.72311, 0.2487),
        (1.67163, 34.72467, 0.2487),
        (-1.67163, -34.72467, 0.2487),
        (3.02704, 34.72422, 0.2487),
        (-3.02704, -34.72422, 0.2487),
        (-1.67539, 34.72597, 0.2487),
        (1.67539, -34.72597, 0.2487),
    ),
    ('Axial0', 'BlueSmalt', 'RedSmalt', '-Z'):(
        (29.49604, -9.44856, 23.654),
        (29.42317, 9.50213, 23.654),
    ),
    ('Axial0', 'BlueSmalt', 'Smalt', '-Z'):(
        (18.12908, 15.3837, 23.654),
        (29.26613, -8.95372, 23.654),
        (29.22667, 8.97641, 23.654),
        (18.16847, -15.36087, 23.654),
        (18.24132, 15.30903, 23.654),
        (29.33844, 8.9021, 23.654),
        (18.04823, -15.42051, 23.654),
        (29.14535, -9.01359, 23.654),
    ),
    ('Axial0', 'GoldVault', 'RedSmalt', '-Z'):(
        (29.50581, -9.49477, 23.654),
    ),
    ('Axial180', 'BlueSmalt', 'RedSmalt', '-Z'):(
        (-29.49604, 9.44856, 23.654),
        (-29.42317, -9.50213, 23.654),
    ),
    ('Axial180', 'BlueSmalt', 'Smalt', '-Z'):(
        (-18.12908, -15.3837, 23.654),
        (-29.26613, 8.95372, 23.654),
        (-29.22667, -8.97641, 23.654),
        (-18.16847, 15.36087, 23.654),
        (-18.24132, -15.30903, 23.654),
        (-29.33844, -8.9021, 23.654),
        (-18.04823, 15.42051, 23.654),
        (-29.14535, 9.01359, 23.654),
    ),
    ('Axial180', 'GoldVault', 'RedSmalt', '-Z'):(
        (-29.50581, 9.49477, 23.654),
    ),
    ('CrownEN', 'Lead', 'OldBrick', '-Z'):(
        (39.36652, -21.05622, 23.721),
        (39.36381, -30.97957, 23.721),
        (39.38099, -30.92861, 23.721),
    ),
    ('CrownES', 'Lead', 'OldBrick', '-Z'):(
        (39.36652, 30.94378, 23.721),
        (39.36381, 21.02043, 23.721),
        (39.38099, 21.07139, 23.721),
    ),
    ('CrownHall0', 'Lead', 'OldBrick', '-Z'):(
        (2.9862, 36.09761, 23.51),
        (-3.00141, 36.11186, 23.51),
    ),
    ('CrownHall180', 'Lead', 'OldBrick', '-Z'):(
        (-2.9862, -36.09761, 23.51),
        (3.00141, -36.11186, 23.51),
    ),
    ('OuterBayEastNorth', 'BlueSmalt', 'RedSmalt', '+X'):(
        (27.73009, -25.77131, 22.94609),
        (27.73009, -25.85529, 22.95259),
    ),
    ('OuterBayEastNorth', 'BlueSmalt', 'RedSmalt', '+Y'):(
        (26.95831, -25.13891, 22.94609),
        (27.04229, -25.13891, 22.95259),
    ),
    ('OuterBayEastNorth', 'BlueSmalt', 'RedSmalt', '-X'):(
        (26.32591, -25.91069, 22.94609),
        (26.32591, -25.82671, 22.95259),
    ),
    ('OuterBayEastNorth', 'BlueSmalt', 'RedSmalt', '-Y'):(
        (27.09769, -26.54309, 22.94609),
        (27.01371, -26.54309, 22.95259),
    ),
    ('OuterBayEastSouth', 'BlueSmalt', 'RedSmalt', '+X'):(
        (27.73009, 25.91069, 22.94609),
        (27.73009, 25.82671, 22.95259),
    ),
    ('OuterBayEastSouth', 'BlueSmalt', 'RedSmalt', '+Y'):(
        (26.95831, 26.54309, 22.94609),
        (27.04229, 26.54309, 22.95259),
    ),
    ('OuterBayEastSouth', 'BlueSmalt', 'RedSmalt', '-X'):(
        (26.32591, 25.77131, 22.94609),
        (26.32591, 25.85529, 22.95259),
    ),
    ('OuterBayEastSouth', 'BlueSmalt', 'RedSmalt', '-Y'):(
        (27.09769, 25.13891, 22.94609),
        (27.01371, 25.13891, 22.95259),
    ),
    ('OuterBayWestNorth', 'BlueSmalt', 'RedSmalt', '+X'):(
        (-26.32591, -25.77131, 22.94609),
        (-26.32591, -25.85529, 22.95259),
    ),
    ('OuterBayWestNorth', 'BlueSmalt', 'RedSmalt', '+Y'):(
        (-27.09769, -25.13891, 22.94609),
        (-27.01371, -25.13891, 22.95259),
    ),
    ('OuterBayWestNorth', 'BlueSmalt', 'RedSmalt', '-X'):(
        (-27.73009, -25.91069, 22.94609),
        (-27.73009, -25.82671, 22.95259),
    ),
    ('OuterBayWestNorth', 'BlueSmalt', 'RedSmalt', '-Y'):(
        (-26.95831, -26.54309, 22.94609),
        (-27.04229, -26.54309, 22.95259),
    ),
    ('OuterBayWestSouth', 'BlueSmalt', 'RedSmalt', '+X'):(
        (-26.32591, 25.91069, 22.94609),
        (-26.32591, 25.82671, 22.95259),
    ),
    ('OuterBayWestSouth', 'BlueSmalt', 'RedSmalt', '+Y'):(
        (-27.09769, 26.54309, 22.94609),
        (-27.01371, 26.54309, 22.95259),
    ),
    ('OuterBayWestSouth', 'BlueSmalt', 'RedSmalt', '-X'):(
        (-27.73009, 25.77131, 22.94609),
        (-27.73009, 25.85529, 22.95259),
    ),
    ('OuterBayWestSouth', 'BlueSmalt', 'RedSmalt', '-Y'):(
        (-26.95831, 25.13891, 22.94609),
        (-27.04229, 25.13891, 22.95259),
    ),
    ('PierPassageEN', 'End_EndArchBand', 'End_EndGold', '+X'):(
        (-11.177, 22.67937, 8.35674),
        (-11.177, 29.03308, 8.3473),
        (-11.177, 22.7167, 8.52927),
        (-11.177, 28.99835, 8.51875),
        (19.011, -28.99825, 8.53053),
        (19.011, -29.03764, 8.36246),
        (-11.177, 22.75505, 8.68607),
    ),
    ('PierPassageEN', 'End_EndArchBand', 'End_EndGold', '-X'):(
        (11.177, -22.67937, 8.35674),
        (11.177, -29.03308, 8.3473),
        (11.177, -22.7167, 8.52927),
        (11.177, -28.99835, 8.51875),
        (-19.011, 28.99825, 8.53053),
        (-19.011, 29.03764, 8.36246),
        (11.177, -22.75505, 8.68607),
    ),
    ('PierPassageES', 'End_EndArchBand', 'End_EndGold', '+X'):(
        (-11.177, -22.67937, 8.35674),
        (-11.177, -29.03308, 8.3473),
        (-11.177, -22.7167, 8.52927),
        (-11.177, -28.99835, 8.51875),
        (19.011, 28.99825, 8.53053),
        (19.011, 29.03764, 8.36246),
        (-11.177, -22.75505, 8.68607),
    ),
    ('PierPassageES', 'End_EndArchBand', 'End_EndGold', '-X'):(
        (11.177, 22.67937, 8.35674),
        (11.177, 29.03308, 8.3473),
        (11.177, 22.7167, 8.52927),
        (11.177, 28.99835, 8.51875),
        (-19.011, -28.99825, 8.53053),
        (-19.011, -29.03764, 8.36246),
        (11.177, 22.75505, 8.68607),
    ),
}


def depth_pairs(vertices,faces,slots,points,normal):
    """Intersect short segments normal to a once-occupied patch."""
    axis='XYZ'.index(normal[-1])
    tri=vertices[faces[:,:3]]
    # Unreal's index order is reversed relative to the surface normal.
    n=np.cross(tri[:,2]-tri[:,0],tri[:,1]-tri[:,0])
    size=np.linalg.norm(n,axis=1)
    facing=(1. if normal[0]=='+' else -1.)*n[:,axis]
    use=(size>1.e-9)&(facing>size*.999998)
    tri=tri[use]
    slot=faces[use,3]
    low,high=tri.min(1),tri.max(1)
    ray=np.eye(3)[axis]
    for p in np.asarray(points):
        # The returned trim is set back by millimetres. Restrict the
        # comparison to the same joint on the same side of the member.
        indices=np.flatnonzero(((low<=p+.055)&(high>=p-.055)).all(axis=1))
        layers=[[],[]]
        for i in indices:
            a,b,c=tri[i]
            u,v,d=np.linalg.solve(np.column_stack((a-b,a-c,ray)),a-p)
            if min(u,v,1.-u-v)>=-1.e-5 and abs(d)<=.055:
                layers[int(slot[i]==slots[1])].append(d)
        yield layers


def conch_bearings(world,lights,folder=sight.DATA):
    """Check the two faces and full silhouette of the 35 curved grilles."""
    stone=[]
    for row in world['actors']:
        name=row[0]
        if joins.source_mesh(name) not in ('Axial0','Axial180','Sanctuary'):continue
        v,f=sight.read_mesh(name,folder)
        slot=np.array(world['meshes'][name]['materials'])[f[:,3]]
        use=np.isin(slot,('Proconnesian','MarbleCut'))
        tri=joins.posed(row,v['pos'][f[use,:3]].astype(float))
        stone.append((tri,slot[use]))
    assert stone,'Missing conch frames'
    faces,slots=map(np.concatenate,zip(*stone))
    errors=[]
    total=Counter()
    for base,d,u,width,height in lights:
        kind='Axial' if base[2]>30. else 'Apse' if base[0]>38. else 'Corner'
        _,_,_,depth,rows,cols=vaultlights.FORM[kind]
        r=width*.5
        h=height-r
        # Work in grille coordinates. The single-sided glass is 4 mm
        # outside the front of the frame, parallel to both broad faces.
        near=(np.abs(faces[:,0,2]-(base[2]+.5*height))<.5*height+.10)
        local=(faces[near]-base)@np.array([u,[0.,0.,1.],-d]).T
        low,high=local.min(1),local.max(1)
        keep=((low>[-r-.020,-.01,-.006])&(high<[r+.020,height+.020,depth+.025])).all(1)
        tri=local[keep]
        marble=slots[near][keep]=='MarbleCut'
        polys=shapely.polygons(tri[:,:,:2])
        # Compare broad faces throughout the frame. A first-hit
        # ray from the nave or roof can miss a coplanar second surface.
        flat=np.ptp(tri[:,:,2],axis=1)<.000035
        cut=np.flatnonzero(flat&marble)
        frame=np.flatnonzero(flat&~marble)
        assert len(cut) and len(frame),('Lost grille facing',base)
        i,j=shapely.STRtree(polys[frame]).query(polys[cut])
        a,b=cut[i],frame[j]
        depths=tri[:,:,2].mean(1)
        gap=np.abs(depths[a]-depths[b])
        area=shapely.area(shapely.intersection(polys[a],polys[b]))
        # Use a millimetre of depth clearance wherever the two types of
        # marble cover more than 0.05 square millimetres of the same area.
        bad=(gap<.001)&(area>.05e-6)
        total['screens']+=1
        if bad.any():
            tie=round(float(gap[bad].min()*1000),3)
            errors.append(('depth tie',base.round(3).tolist(),tie,int(bad.sum())))
        # The very last millimetre of a bevel can leave a short tip.
        # Allow 25 microns for rounding the exported coordinates. Each
        # patch crosses the meeting line, including both sides of the bar.
        # Keep full precision here. Snapping to a grid can open false
        # gaps between adjacent triangles at the springing of the arch.
        solid=shapely.union_all(polys[shapely.area(polys)>5.e-12])
        inner=r-.071

        def bearing(label,x0,z0,x1,z1):
            a,b=sorted((x0,x1))
            pad=.000025
            patch=shapely.box(a+pad,z0+pad,b-pad,z1-pad)
            gap=shapely.area(shapely.difference(patch,solid))
            total[label]+=1
            if gap>.05e-6:errors.append((label,base.round(3).tolist(),round(x0,3),round(gap*1.e6,3)))

        for sign in (-1,1):
            bearing('foot',sign*(r-.077),0.,sign*r,.134)
            bearing('spring',sign*(r-.074),h-.053,sign*(r-.002),h+.042)
            for z in np.linspace(h/rows,h,rows):
                bearing('row',sign*(inner-.024),z-.024,sign*(inner+.017),z+.024)
            for rise in (inner/3,inner*2/3):
                x=sign*np.sqrt(inner**2-rise**2)
                bearing('crossbar',x-.028,h+rise-.024,x+.028,h+rise+.024)
        for x in np.linspace(-inner,inner,cols+1)[1:-1]:
            z=h+np.sqrt(inner**2-x*x)
            bearing('post',x-.024,z-.009,x+.024,z+.038)
            bearing('base',x-.024,.031,x+.024,.098)
    assert total==Counter(screens=35,foot=70,spring=70,row=300,crossbar=140,post=115,base=115),total
    assert not errors,('Conch frame contacts',Counter(e[0] for e in errors),errors[:4])
    print('35 conch grilles checked on both faces and at 810 bearings.')


def check(world,folder=sight.DATA):
    """A depth tie below 35 microns risks unstable material order."""
    seen=defaultdict(set)
    grouped=defaultdict(list)
    for key in SAMPLES:
        grouped[key[0]].append(key)
    problems=[]
    for row in world['actors']:
        name=row[0]
        source=joins.source_mesh(name)
        if source not in grouped:continue
        v,f=sight.read_mesh(name,folder)
        vertices=joins.posed(row,v['pos'].astype(float))
        table=world['meshes'][name]['materials']
        for key in grouped[source]:
            _,left,right,normal=key
            slots=table.index(left),table.index(right)
            faces=f[(f[:,3]==slots[0])|(f[:,3]==slots[1])]
            for p,(a,b) in zip(SAMPLES[key],depth_pairs(vertices,faces,slots,SAMPLES[key],normal),strict=True):
                if a or b:seen[key].add(p)
                if any(abs(d-e)<.000035 for d in a for e in b):
                    problems.append((name,left,right,p))
    missing=[(key,p) for key,ps in SAMPLES.items() for p in ps if p not in seen[key]]
    total=sum(map(len,SAMPLES.values()))
    assert not missing,('Lost reference surfaces at Hagia Sophia',missing[:6])
    assert not problems,('Coincident trim on Hagia Sophia',len(problems),problems[:6])
    print(f'{total} visible trim locations checked on the joined meshes.')
