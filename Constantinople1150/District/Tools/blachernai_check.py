"""Isolated CPU preflight. Run python -B blachernai_check.py in District/Tools.

Uses the materials and planning ledgers from a district bake. Outputs are caught
in memory. joincheck, if already built, runs in a private temporary directory.
No publishing, import, external requests or changes to shared art/check files.
"""
import json
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from embreex.mesh_construction import TriangleMesh
from embreex.rtcore_scene import EmbreeScene
import numpy as np
from shapely.geometry import LineString, MultiPoint, Point, Polygon
from shapely.ops import unary_union
from shapely import STRtree

import blachernai_wall as wall
import blachernai_works as works
import blachernai_yard as yard
import district_land
import joins
import landmark_sites
import stonework as sw


def generate():
    files = {}
    if sw.chunks or sw.mesh_records:
        raise RuntimeError('Run in a fresh Python process')
    materials = json.loads((sw.DATA/'world.json').read_text('utf8'))['materials']
    sw.surfaces.update(materials)
    with patch.object(sw,'writebytes',lambda key,data: files.__setitem__(key.name,data)):
        works.build()
    stops = json.loads(files['WallFlight.json'])['stops']
    assert len(stops) == len(works.VIEWS) == len({p[0] for p in stops})
    for p,(name,eye,aim,fov) in zip(stops,works.VIEWS):
        np.testing.assert_allclose([p[1],p[2],p[3]+1.699], works.world(*eye),atol=1e-6)
        assert p[0] == name and p[7] and p[-1] == fov
        assert p[3] >= district_land.ground_z(*p[1:3])
    shapes, hulls = {}, {}
    for row in sw.chunks:
        name = row[0]
        record = sw.mesh_records[name]
        assert not record['collision']
        assert all(m in materials and materials[m].get('opacity',1.) >= 1.
                   for m in record['materials']), name
        v,tri = joins.record(files[name+'.regia'])
        pts = joins.posed(row,v['pos'])
        assert district_land.dry(pts[:,0],pts[:,1]).all(),name
        hulls[name] = MultiPoint(pts[:,:2]).convex_hull
        # Keep rays near the origin to avoid ~4.5 km of float32 roundoff.
        shapes[name] = np.ascontiguousarray((pts-wall.ORIGIN)[tri[:,:3][:,::-1]],dtype='f')
    print(len(shapes),'actors,',sum(len(t) for t in shapes.values()),'triangles,',
          len(stops),'camera stops')
    return files,shapes,hulls


def chart(hulls):
    geo = landmark_sites.geography()
    site = Polygon(landmark_sites.site('blachernae-wall')['polygon'])
    area = unary_union(list(hulls.values()))
    assert site.covers(area)
    # These two buffers necessarily intersect near their common T99 anchor.
    for other in landmark_sites.reservations():
        if other['id'] not in ('blachernae-wall','land-wall'):
            assert area.disjoint(Polygon(other['polygon'])), other['id']
    def axis(points):
        return LineString([landmark_sites.local(*p) for p in points])
    distances = dict(wall_margin=area.distance(site.exterior),
                     land_axis=area.distance(axis(geo.landwall)),
                     water_bridge=area.distance(axis(geo.water_bridge)),
                     next_tower=area.distance(Point(landmark_sites.local(*geo.blach[4]))))
    # The project gazetteer and the KU inventory pin different loci on each
    # surviving tower. Both pins should land inside our illustrative footprint.
    pins = [(28.9396717,41.0345797),(28.9393491,41.0347417),(28.9389997,41.0349257)]
    for (index,x,_),pin in zip(wall.TOWERS,pins):
        shape = Polygon([(wall.ORIGIN[0]+x+u,wall.ORIGIN[1]+v)
                         for u,v in wall.trace(index)[0].p])
        assert shape.covers(Point(landmark_sites.local(*geo.blach[index])))
        assert shape.covers(Point(landmark_sites.local(*geo.xy(*pin))))
    ledger = json.loads((sw.OUT/'Quarters.json').read_text('utf8'))
    for key in ('lots','furnishings','streets'):
        entries = ledger[key]
        if key == 'streets':
            shapes = [Polygon(p['footprint'][0],p['footprint'][1:]).buffer(0) for p in entries]
        else:
            shapes = [Polygon(p['envelope']) for p in entries]
        nearest = STRtree(shapes).nearest(area)
        distances[key] = area.distance(shapes[nearest])
    forums = sw.OUT/'ForumSquares.json'
    if forums.exists():
        squares = json.loads(forums.read_text('utf8'))['squares']
        distances['squares'] = min(area.distance(Polygon(s['reserve'])) for s in squares)
    assert min(distances.values()) > 0. and distances['land_axis'] > 12., distances
    print('Clearances in metres', {key:round(v,3) for key,v in distances.items()})


class Scene:
    def __init__(self,triangles):
        self.scene = EmbreeScene()
        self.data = np.ascontiguousarray(triangles,dtype='f')
        self.mesh = TriangleMesh(self.scene,self.data)

    def depth(self,origin,direction):
        origins,dirs = np.broadcast_arrays(np.asarray(origin,'f'),np.asarray(direction,'f'))
        dirs = dirs.reshape(-1,3)
        rays = dirs/np.linalg.norm(dirs,axis=1)[:,None]
        out = self.scene.run(origins.reshape(-1,3).copy(),rays,output=1)
        return np.where(out['primID'] < 0,np.inf,out['tfar'])


def supports(shapes):
    # Sample inside actual load-bearing surfaces and just above the relief.
    # A downward ray must leave each footing below its ground intercept.
    def test(key,xy):
        scene = Scene(shapes['Blachernai'+key])
        points = np.array([(x,y,wall.ground(x,y)+.031) for x,y in xy])
        z = scene.depth(points,[0,0,-1])
        assert np.isfinite(z).all() and z.min() > .031, (key,z)
        return len(xy)
    count = 0
    for idx,x,_ in wall.TOWERS:
        count += test('BT%02d'%idx,[(x+u,v) for u,v in
                                     ((-5.,-6.),(5.,-6.),(0.,4.7),(-3.,2.),(3.,2.))])
    for idx,sign in ((1,1),(2,-1)):
        count += test('BW%02d'%idx,[(sign*x,-4.562) for x in (7.,10.,15.,20.,25.,27.)])
    count += test('Decks',[(x,y) for x in yard.LEGS for y in (-2.703,.04)])
    count += test('Loading',[(x,y) for x in (7.937,9.416,10.872,12.291,13.746)
                             for y in (2.047,3.832,5.82)])
    print('Foundation and bearing points below terrain',count)


def cast(scene):
    cameras = {name:np.array(eye) for name,eye,aim,fov in works.VIEWS}
    view = dict(strike='WallDresser',check='WallLine',lift='WallHoist',observe='WallLanding')
    angles = np.arange(64)*2*np.pi/64
    radial = np.column_stack([np.cos(angles),np.sin(angles),np.zeros_like(angles)])
    for label,act,x,y,z,yaw in works.WORKERS:
        foot = np.array([x,y,z])-wall.ORIGIN
        a = np.radians(yaw)
        def point(u,v,h):
            return foot+[u*np.cos(a)-v*np.sin(a),u*np.sin(a)+v*np.cos(a),h]
        heels = [point(i,j,.1) for i in (-.064,0,.09) for j in (-.103,.103)]
        np.testing.assert_allclose(scene.depth(heels,[0,0,-1]),.1,atol=.001)
        levels = (.14,.21,.35,.48,.576,.67,.8,1.1,1.28,1.59,1.77)
        clearance = min(scene.depth(point(0,0,h),radial).min() for h in levels)
        assert clearance > .285 and scene.depth(point(0,0,.08),[0,0,1])[0] > 1.83,label
        eye = cameras[view[act]]
        targets = [point(0,0,1.59),point(0,-.13,1.41),point(0,.13,1.41),point(0,0,1.1)]
        if act == 'strike':
            np.testing.assert_allclose(scene.depth(point(.50,0,.94),[0,0,-1]),.14,atol=.001)
            targets.append(point(.50,0,.80))
        if act == 'lift':
            for side in (-.11,.11):
                for h in (.89,1.15,1.37):
                    d = scene.depth(point(.28,side,h),point(1.,0,0)-foot)[0]
                    assert abs(d-.124)<.004,(label,d)
                targets.append(point(.42,side,1.15))
        delta = np.asarray(targets)-eye
        assert (scene.depth(eye,delta) > np.linalg.norm(delta,axis=1)-.04).all(),label
        print(label,'heel support and sightline clear, radial clearance',round(float(clearance),3))


def moving_parts(shapes):
    cfg = works.HOIST
    styles = {r[-1]:r for r in sw.chunks if not r[-2]}
    assert set(styles) == {cfg['sling'],cfg['cable']}
    assert all(name == row[0] and not sw.mesh_records[name]['nanite']
               for name,row in styles.items())
    assert abs(cfg['top'][2]-cfg['base'][2]-cfg['eye']-cfg['length']) < 1.e-6
    assert cfg['length'] > cfg['travel']
    cable = shapes[cfg['cable']].reshape(-1,3)
    np.testing.assert_allclose([cable[:,2].max(),cable[:,2].min()],
                               [cfg['top'][2],cfg['base'][2]+cfg['eye']],atol=.001)
    fixed = Scene(np.concatenate([t for name,t in shapes.items() if name not in styles]))
    xyz = np.unique(shapes[cfg['sling']].reshape(-1,3),axis=0)
    low, high = xyz.min(0),xyz.max(0)
    down = fixed.depth(xyz,[0,0,-1]).min()
    up = fixed.depth(xyz,[0,0,1]).min()
    assert down > .22 and up > cfg['travel']+.75
    # Also check the whole travel box on a 2 cm grid with a small margin.
    u,v = np.mgrid[low[0]-.04:high[0]+.04:.02,low[1]-.04:high[1]+.04:.02]
    grid = np.column_stack([u.ravel(),v.ravel(),np.full(u.size, low[2]-.04)])
    assert fixed.depth(grid,[0,0,1]).min() > high[2]-low[2]+cfg['travel']+.08
    print('Sling travel',cfg['travel'],'m. Minimum downward/upward distance at rest',
          round(float(down),3),round(float(up),3))


def coplanars(files):
    exe = next((sw.OUT/'Joins').glob('joincheck-*.exe'),None)
    if not exe:
        print('No built joincheck, triangle overlap test skipped')
        return
    with tempfile.TemporaryDirectory() as private:
        folder = Path(private)
        data = folder/'Art'/'Scene'
        data.mkdir(parents=True)
        for name,blob in files.items():
            if name.endswith('.regia'):
                (data/name).write_bytes(blob)
        with (folder/'placed.txt').open('w',encoding='ascii') as stream:
            for i,row in enumerate(sw.chunks):
                print(i,*row[:8],file=stream)
        out = folder/'check.bin'
        subprocess.run([exe,folder/'placed.txt',out,'.03','.004','.0008','1'],
                       cwd=folder,check=True,capture_output=True)
        hits = np.fromfile(out,joins.MATCH)
        assert not len(hits),joins.totals(hits)
        print('No qualifying coplanar overlaps in the placed vignette')


if __name__ == '__main__':
    files, shapes, hulls = generate()
    chart(hulls)
    supports(shapes)
    cast(Scene(np.concatenate(list(shapes.values()))))
    moving_parts(shapes)
    coplanars(files)
