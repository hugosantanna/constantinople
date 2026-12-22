"""Independent topology, UV and in-game fit checks. Run with district Python."""
from collections import Counter
from pathlib import Path
import re

import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

from shape import build, sockets, HEEL


def check_code():
    source=Path(__file__).resolve().parents[2]/'Source'/'Regia'
    if not source.is_dir():
        return
    forge=(source/'YardForge.cpp').read_text('utf-8')
    header=(source/'YardForge.h').read_text('utf-8')
    pose=(source/'YardPose.cpp').read_text('utf-8')
    assert re.search(r'if\(Id=="longsword"\)return 105\.2;',forge), 'Review tip socket'
    assert 'TwoHandSpacing=25.5;' in header and 'AxisZ()*(YardForge::TwoHandSpacing+P.Spread)' in pose
    assert 'P.Spread=Blade?0.' in pose and 'At("Grip_L",-TwoHandSpacing)' in forge, 'Review trailing hand'
    assert '/Game/Arms/Rosette/SM_Rosette_Regia.SM_Rosette_Regia' in forge
    assert 'Path="/Game/Arms/Rosette"' in (source.parents[1]/'Config/DefaultGame.ini').read_text('utf-8')
    assert '33.9 mm wrapped handle' in pose, 'Review finger poses'


def check_part(p):
    pts=np.array(p.vertices)*1000.
    assert np.isfinite(pts).all()
    edges=Counter((u,v) for poly in p.faces for u,v in zip(poly,poly[1:]+poly[:1]))
    assert all(edges[a,b]==edges[b,a]==1 and a!=b for a,b in edges), p.name
    assert len(pts)-len(edges)//2+len(p.faces)==2, p.name
    assert set(i for e in edges for i in e)==set(range(len(pts)))
    tri=np.array([(f[0],f[k],f[k+1]) for f in p.faces for k in range(1,len(f)-1)])
    a,b,c=pts[tri].transpose(1,0,2)
    assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1.e-5, p.name
    assert np.einsum('ij,ij',a,np.cross(b,c)).sum()>0., 'Inverted '+p.name
    for f,uv in zip(p.faces,p.uv):
        assert len(f)==len(uv)
        yield Polygon(uv)


def check_model(variant,lod):
    parts=build(variant,lod)
    blade,guard,grip,pommel=[np.array(p.vertices)*1000. for p in parts]
    polys=[uv for p in parts for uv in check_part(p)]
    area=sum(uv.area for uv in polys)
    assert all(uv.is_valid and uv.area>1.e-10 for uv in polys)
    islands=unary_union(polys)
    assert abs(islands.area-area)<1.e-9, (variant,lod,'overlapping UVs',area-islands.area)
    assert min(islands.bounds)>0 and max(islands.bounds)<1
    assert np.allclose(blade[blade[:,2].argmax()],(0,0,1052))
    for z in np.unique(blade[:,2])[:-1]:
        section=blade[(blade[:,2]==z) & (blade[:,0]>0.)]
        assert np.all(np.diff(section[:,1])>0.), ('Folded blade',z)
    assert np.isclose(np.ptp(guard[:,1]),275.3)
    assert 54<guard[:,2].min()<60
    assert np.isclose(pommel[:,2].min(),HEEL[variant]-30.5)
    assert np.isclose(np.ptp(pommel[:,1]),61.)
    assert grip[:,2].max()>guard[:,2].min() and grip[:,2].min()<pommel[:,2].max()
    assert blade[:,2].min()<guard[:,2].max()
    # Check widths across the actual palm contact intervals on the two sides.
    for hand in ('Grip_R','Grip_L'):
        pos=sockets(variant)[hand][2]*1000.
        assert grip[:,2].min()<pos<grip[:,2].max()
        rows=np.unique(grip[:,2])
        for d in (0,1):
            radii=[grip[grip[:,2]==z,d].max() for z in rows]
            if variant=='Regia':
                at=np.interp(np.linspace(pos-45.,pos+45.,91),rows,radii)
                assert 15.7<at.min() and at.max()<18.2,(variant,lod,hand,at.min(),at.max())
                assert abs(np.interp(pos,rows,radii)-16.95)<.7
    n=sum(len(f)-2 for p in parts for f in p.faces)
    assert 0<n<(15000,5500,1900)[lod]
    print(f'PASS {variant} LOD{lod}  {n} triangles, four closed solids, {area:.1%} UV use, no overlap')


if __name__=='__main__':
    check_code()
    for version in HEEL:
        for level in range(3):
            check_model(version,level)
