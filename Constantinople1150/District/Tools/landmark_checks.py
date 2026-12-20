"""Cheap geographic checks, independent of the editor or a city bake."""
import argparse
import json
from pathlib import Path

import numpy as np
from shapely import contains_xy, points
from shapely.geometry import Point, Polygon

import landmark_sites as sites


def check():
    zones = sites.reservations()
    assert len({z['id'] for z in zones}) == len(zones)
    assert all(z['grade'] in 'ABCDE' and z['source'] for z in zones)
    for z in zones:
        assert not sites.clear(*z['centre']), z['id']
        assert not sites.clear(*z['polygon'][0]), z['id']
        assert z['id'] in sites.conflicts(z['polygon']), z['id']
    # Regress against transposed axes, sign errors and a change of origin.
    for key,xy in [('sophia',(0.,0.)), ('eirene',(-7.1,-180.)),
                   ('hippodrome',(-183.7,413.)), ('constantine',(-640.6,387.)),
                   ('george',(230.9,-616.2)), ('pantokrator',(-2295.8,2.5))]:
        assert np.linalg.norm(np.subtract(sites.site(key)['centre'],xy)) < .2, key
    geo = sites.geography()
    # Keep all ten independent review controls, even where they adjoin
    # a larger reserve. Labels or centres alone do not protect a footprint.
    for key,qid,radius in [
        ('seyh-suleyman','Q8082507',20),
        ('krisei','Q608787',34),
        ('vefa','Q246275',25),
        ('zeyrek-cistern','Q116142628',37),
        ('hirami','Q1572506',17),
        ('sancaktar','Q514563',18),
        ('gulhane-ruins','Q135429361',25),
        ('hodegon','Q3407358',35),
        ('mangana-east','Q135429377',35),
        ('mangana-cistern','Q135430023',35),
    ]:
        z=sites.site(key)
        pin=Point(sites.local(*geo.site(qid)))
        assert z['source']==qid and Polygon(z['polygon']).covers(pin.buffer(radius)), key
        assert not z['meshes'] and z['representation']=='footprint only', key
    for matrix in (geo.t,geo.m,geo.g):
        for key,pt in matrix.items():
            # The city study intentionally interpolates some stretch ends.
            if matrix is geo.m and (key<4 or key>98):continue
            if matrix is geo.g and key>107:continue
            assert not sites.clear(*sites.local(*pt)), (key,pt)
    for key in ('Q763854','Q742474','Q588892','Q139437125'):
        assert Polygon(sites.site('hippodrome')['polygon']).covers(Point(sites.local(*geo.site(key))))
    # All corners and both street endpoints lie outside the reserve here.
    # An edge still crosses the protected aqueduct.
    footprint = ((-2158,392),(-2154,392),(-2154,458),(-2158,458))
    assert all(sites.clear(x,y) for x,y in footprint)
    assert not sites.clear_polygon(footprint)
    assert not sites.clear_path(footprint[1:3])
    assert 'valens' in sites.conflicts(footprint)
    assert sites.clear(-2158,392,4) and not sites.clear(-2158,392,16)
    assert sites.clear(-400,154,6)
    print(len(zones),'protected areas, coordinate and intersection checks passed')


def check_walk(folder):
    """Check the current build against the planning layer, without re-baking."""
    with np.load(folder/'MapAll.npz') as data:
        origin = [float(data['x']),float(data['y'])]
        step = float(data['unit'])
        y,x = np.nonzero(data['reach'][4::10,4::10])
    candidates = origin + (10*np.column_stack((x,y))+4)*step
    tree = sites._grid()[1]
    covered = np.zeros(len(candidates),bool)
    covered[tree.query(points(candidates),predicate='intersects')[0]] = True
    assert covered.all(), candidates[~covered][:8]
    residents = json.loads((folder/'Neighbours.json').read_text(encoding='utf-8'))
    for r in residents:
        for p in r['xy']:
            assert not sites.clear(*p), (r['label'],p)
    print(len(candidates),'walk samples, spacing',step*10,'m and',
          len(residents),'sets of route anchors covered')


def check_models():
    """Test the art by itself, never mutate a combined district bake."""
    from landmark_models import VIEWS, build
    from district_land import ground_z
    from stonework import DATA, TESTS, chunks, mesh_records
    from sight import Probe, read_mesh
    from landmark_arena import gate

    scene = DATA/'world.json'
    if scene.exists():
        # In a combined bake the world already contains these pieces.
        data = json.loads(scene.read_text(encoding='utf8'))
        manifest = dict(actors=[row for row in data['actors'] if row[0].startswith('Landmark_')],
                        meshes={n:r for n,r in data['meshes'].items() if n.startswith('Landmark_')})
        materials = data['materials']
        assert manifest['actors'], 'Use a combined scene with the landmark stage included'
    else:
        # Without a world file, only write stand-alone generated art in
        # the caller's development worktree. No editor or UE import.
        build()
        manifest = dict(actors=chunks,meshes=mesh_records)
        materials = None
    records = manifest['meshes']
    owner = {name:z for z in sites.reservations() for name in z['meshes']}
    assert set(records)==set(owner), set(records)^set(owner)
    assert len(manifest['actors'])==len(records)
    for row in manifest['actors']:
        name = row[0]
        assert row[1:8]==[0.,0.,0.,0.,1.,1.,1.], name
        r = records[name]
        assert not r['collision'] and not r['proxy'] and r['triangles']>0
        if materials is not None:
            assert set(r['materials']) <= set(materials), name
        v,faces = read_mesh(name)
        for field in ('pos','normal','uv'):
            assert np.all(np.isfinite(v[field])), name
        assert faces.shape==(r['triangles'],4), name
        assert faces[:,3].max()<len(r['materials']), name
        assert abs(np.linalg.norm(v['normal'],axis=1)-1.).max()<.005, name
        shape = Polygon(owner[name]['polygon']).buffer(.002)
        assert contains_xy(shape,*v['pos'][:,:2].T).all(), name

    # A walkable addition can later use the same floor and arch extent.
    # These rays test only the architecture, never the physics capsules.
    probe = Probe(manifest=manifest)
    g = gate()
    yaw = np.deg2rad(g['yaw'])
    axis = np.array([np.cos(yaw),np.sin(yaw),0.])
    side = np.array([-axis[1],axis[0],0.])
    u,v = np.meshgrid(np.linspace(-2.27,2.27,69),np.linspace(.01,5.03,51))
    starts = np.asarray(g['centre'])-8*axis+u[...,None]*side+v[...,None]*[0.,0.,1.]
    assert np.all(probe.cast(starts,axis)[0]>16.), 'North bay obstructed'
    u,v = np.meshgrid(np.linspace(-7.59,11.,124),np.linspace(-2.27,2.27,17))
    eyes = np.asarray(g['centre'])+u[...,None]*axis+v[...,None]*side+[0,0,1.68]
    floors,_ = probe.cast(eyes,[0.,0.,-1.])
    assert np.max(abs(floors-1.68))<.01, 'Check the sill and course junction'
    route = json.loads((TESTS/'LandmarkFlight.json').read_text(encoding='utf8'))['stops']
    assert len(route)==len(VIEWS)==len(set(row[0] for row in route))
    for stop,(name,eye,focus,lens) in zip(route,VIEWS):
        assert stop[0]==name and stop[7] and stop[9]==lens
        assert np.allclose(np.add(stop[1:4],[0.,0.,1.699]),eye)
        assert eye[2]>ground_z(*eye[:2])+1.69, name
    print(len(records),'scenic meshes,',sum(r['triangles'] for r in records.values()),
          'triangles,',len(route),'air views,',len(starts.reshape(-1,3)),
          'gate rays and',floors.size,'floor probes passed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--walk', type=Path, help='Checks folder of a district bake')
    parser.add_argument('--models', action='store_true', help='Check new meshes and the starting gate')
    args = parser.parse_args()
    check()
    if args.walk:
        check_walk(args.walk)
    if args.models:
        check_models()
