"""CPU checks for the civic overlays. Run in a fresh Python process."""
import argparse
from collections import Counter
import json
from math import ceil, pi
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
import shapely as sp

import stonework as st
from landmark_sites import reservations, site


MARKERS = {'constantine':'Landmark_Constantine','theodosius':'Landmark_Taurus',
           'bous':None,'arcadius':'Landmark_Arcadius'}


def isolated(stage):
    """Copy only the three standing markers. No writes to any existing scene."""
    source = json.loads(stage.read_text('utf8'))
    art = stage.parents[2]/'Art'/'Scene'
    st.surfaces.update(source['surfaces'])
    for row in source['actors']:
        key = row[0]
        if key not in MARKERS.values():
            continue
        st.chunks.append(row)
        st.mesh_records[key] = source['meshes'][key]
        copyfile(art/(key+'.regia'),st.DATA/(key+'.regia'))
    import forum_squares
    forum_squares.build()
    world = dict(meshes=st.mesh_records,actors=st.chunks,materials=st.surfaces)
    st.emit(st.OUT/'ForumStage.json',world)
    return world


def strip(points,width,loop):
    """Sample the actual closing segment as well as lines between waypoints."""
    pts = np.asarray(points)
    assert np.ptp(pts[:,2])<.00001
    if loop:
        assert len(pts)>=3 and not np.allclose(pts[0],pts[-1])
        pts = np.vstack((pts,pts[0]))
    rays = []
    for a,b in zip(pts,pts[1:]):
        d = b-a
        length = np.linalg.norm(d)
        assert length>.08
        side = np.array([-d[1],d[0],0.])/length
        positions = np.linspace(a,b,ceil(length/.181)+1)
        rays.append((positions[:,None]+side*np.linspace(-width/2,width/2,7)[None,:,None]).reshape(-1,3))
    return np.vstack(rays)


def verify(world,plan):
    from joins import posed
    from sight import Probe
    assert plan['frame']=='church' and plan['units']=='m' and plan['collision'] is False
    squares = plan['squares']
    assert len(squares)==len(MARKERS) and {s['id'] for s in squares}==set(MARKERS)
    models = [k for s in squares for k in s['meshes']]
    assert set(models)=={k for k in world['meshes'] if k.startswith('SquareStudy_')}
    assert len(set(models))==len(models)
    names = set(models)|{k for k in MARKERS.values() if k}
    rows = [r for r in world['actors'] if r[0] in names]
    assert Counter([r[0] for r in rows])==Counter(names)
    probe = Probe(manifest=world,filter=lambda k,m:k in names)
    totals = Counter()
    max_error = 0.
    def support(label,points,allowed):
        nonlocal max_error
        # The first visible face from above a person's head must be the
        # intended upward surface. No reliance on the logical lot data.
        dist,actor,normal = probe.cast(points+[0.,0.,2.168],[0.,0.,-1.],normal=True)
        err = np.abs(dist-2.168)
        good = (err<.007)&np.isin(probe.names[actor],allowed)&(normal[:,2]<0.)
        if not np.all(good):
            j = int(np.argmax(~good))
            raise ValueError(f'{label} at {points[j]} hits {probe.names[actor[j]]} error {err[j]}')
        max_error = max(max_error,float(err.max()))
        totals['verticalProbes'] += len(points)
        totals['recessedJoints'] += int((err>.001).sum())

    path = sp.union_all([sp.Polygon(r['polygon']) for r in reservations()
                          if r['id'] in ('regia','mese','golden-branch')])
    stream = sp.Polygon(site('lykos')['polygon'])
    for s in squares:
        key = s['id']
        assert s['marker']==MARKERS[key]
        reserve = sp.Polygon(site(key)['polygon'])
        surface = sp.Polygon(s['platform'][0],s['platform'][1:])
        assert reserve.contains(surface) and surface.disjoint(stream)
        assert surface.is_valid and sp.Polygon(s['reserve']).hausdorff_distance(reserve)<.00002
        for a in s.get('approaches',[]):
            apron = sp.Polygon(np.array(a)[:,:2])
            assert apron.is_valid and apron.disjoint(stream)
            assert reserve.contains(apron) and path.contains(apron)
        for row in rows:
            name = row[0]
            if name not in s['meshes']:
                continue
            meta = world['meshes'][name]
            assert not meta['collision'] and not meta['proxy'] and not meta['df']
            assert set(meta['materials'])<=set(world['materials'])
            lo,hi = np.array(meta['bbox'])
            points = np.array([[x,y,0.] for x in [lo[0],hi[0]] for y in [lo[1],hi[1]]])
            bounds = sp.convex_hull(sp.multipoints(posed(row,points)[:,:2]))
            assert reserve.contains(bounds),name
            totals['triangles'] += meta['triangles']
        obstacles = [sp.Polygon(a['polygon']) for a in s['obstacles']]
        for i,p in enumerate(obstacles):
            assert surface.contains(p) and path.disjoint(p)
            if key=='theodosius':
                assert sp.Polygon(site('theodosius-column')['polygon']).disjoint(p)
            assert all(p.intersection(other).area<.002 for other in obstacles[:i])
        block = sp.union_all(obstacles)
        lanes = []
        floors = [k for k in s['meshes'] if k.endswith('Bed')]
        assert len(floors)==1 and len(s['courses'])>=2 and s['stalls'] and s['edges']
        for c in s['courses']:
            width = c['width']
            assert width>=2. and c['loop']
            line = sp.LinearRing(np.asarray(c['points'])[:,:2])
            lane = line.buffer(width/2)
            assert line.is_simple and surface.contains(lane)
            assert block.disjoint(lane) and all(lane.disjoint(p) for p in lanes)
            lanes.append(lane)
            for way in (1,-1):
                support(c['id'],strip(c['points'][::way],width,True),floors)
            totals['closedLoops'] += 1
            totals['loopMetres'] += line.length
        for c in s['edges']:
            support(c['id'],strip(c['points'],c['depth'],False),
                    [k for k in s['meshes'] if k.endswith('Stone')])
            totals['edges'] += 1
        theta = np.arange(16)*pi/8.
        disc = np.vstack((np.zeros(3),np.stack([np.cos(theta),np.sin(theta),theta*0.],axis=1)*.53))
        patrons = []
        for c in s['stalls']:
            a = np.array(c['at'])
            pad = sp.Point(*a[:2]).buffer(.53)
            assert surface.contains(pad) and block.disjoint(pad)
            assert all(pad.disjoint(p) for p in lanes+patrons)
            patrons.append(pad)
            support(c['id'],disc+a,floors)
            distance,actor = probe.cast(a+[0.,0.,.883],[*st.angled(c['yaw']),0.])
            assert 1.07<float(distance)<1.56 and probe.names[actor].endswith('Trade'),c
            totals['stallPositions'] += 1
        totals['groups'] += len(obstacles)
    # Same camera origins and targets as the two pre-existing landmark shots.
    for eye,target in [((-541.,331.,65.),(-641.,387.,27.)),((-603.,417.,31.),(-641.,387.,35.))]:
        _,which = probe.cast(eye,np.subtract(target,eye))
        assert probe.names[which]=='Landmark_Constantine',probe.names[which]
        totals['preservedViews'] += 1
    totals['loopMetres'] = round(totals['loopMetres'],3)
    totals['maxVerticalErrorMm'] = round(max_error*1000,3)
    return dict(totals)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--stage',type=Path,help='generate a local trial from Checks/Stages/Landmarks.json')
    group.add_argument('--trial',action='store_true',help='recheck the last local trial')
    opts = parser.parse_args()
    if opts.stage or opts.trial:
        # Set the output root before importing any mesh-producing module.
        st.DATA = st.OUT = st.TESTS = st.OUT/'ForumTrial'
        st.DATA.mkdir(parents=True,exist_ok=True)
        sys.path.insert(0,str(st.ROOT/'Checks'/'libraries'))
    manifest = (isolated(opts.stage.resolve()) if opts.stage else json.loads(
        (st.DATA/('ForumStage.json' if opts.trial else 'world.json')).read_text('utf8')))
    report = verify(manifest,json.loads((st.OUT/'ForumSquares.json').read_text('utf8')))
    st.emit(st.OUT/'ForumSquaresCheck.json',report)
    print(report)
