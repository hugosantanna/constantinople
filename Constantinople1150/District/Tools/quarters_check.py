"""Compare the quarter survey to independently loaded scene and mesh data."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree
import shapely as shp
from shapely.strtree import STRtree

import district_land as land
from joins import record
import landmark_sites
from quarters_plan import existing, placed_bounds, protected
from stonework import DATA, OUT, TESTS


def check(value, message):
    if not np.all(value):
        raise ValueError(message)


def check_roofs(lots, meshes, folder):
    groups = {}
    for q in lots:
        if q['levels']:
            groups.setdefault(q['model'],[]).append(q)
    peaks = []
    for model, rows in groups.items():
        v,f = record((folder/(model+'.regia')).read_bytes())
        material = rows[0]['finishes'][2]
        slot = meshes[model]['materials'].index(material)
        roof = v['pos'][f[f[:,3]==slot,:3].ravel()]
        points = np.asarray([q['eaves']+q['ridge'] for q in rows])
        poses = np.asarray([q['pose'] for q in rows])
        dx,dy,dz = (points-poses[:,None,:3]).transpose(2,0,1)
        angle = np.radians(poses[:,3:4])
        c,s = np.cos(angle),np.sin(angle)
        local = np.stack(((dx*c+dy*s)/poses[:,4:5],(dy*c-dx*s)/poses[:,5:6],dz),axis=2)
        error,_ = cKDTree(roof).query(local)
        check(error<.0001,'Roof survey misses tiled surface in '+model)
        peaks.append(float(error.max()))
    houses = [q for q in lots if q['levels']]
    door = np.array([q['door'] for q in houses])
    diff = door[:,2]-land.ground_z(*door.T[:2])
    check(abs(diff-.026)<.001,'Threshold detached from grade')
    print('Worst eave or ridge error (mm)',round(1000*max(peaks),4))
    print('Roof types',dict(Counter(q['roof'] for q in houses)))
    print('Clay',dict(Counter(q['finishes'][2] for q in houses)))


def check_lanes(streets, footprints, folder):
    v,f = record((folder/'QuarterLanes.regia').read_bytes())
    points = v['pos'].astype(float)
    check(land.dry(*points.T[:2],1.5),'Wet road')
    triangles = points[f[:,:3]]
    a,b,c = triangles.transpose(1,0,2)
    areas = np.cross(c-a,b-a)[:,2]*.5
    check(areas>0.,'Road wound backwards')
    expected = shp.area(footprints).sum()
    check(abs(areas.sum()-expected) < expected*.00001,'Lost road surface')
    centres = triangles.mean(axis=1)
    dz = centres[:,2]-land.ground_z(*centres.T[:2])
    check((dz>.012)&(dz<.08),'Road below ground or floating')
    routes = [shp.LineString(path) for q in streets for path in q['paths']]
    print('Street sections',len(footprints),'axis metres',round(sum(shp.length(routes)),1),
          'surface m²',round(float(areas.sum()),1),'clearance mm',np.round([dz.min()*1e3,dz.max()*1e3],2))


def check_links(lots, streets, envelopes, lanes):
    ids = np.array([i for i,q in enumerate(lots) if q.get('access')],dtype=int)
    if not len(ids):
        return
    access = [lots[i]['access'] for i in ids]
    points = np.asarray([a['path'] for a in access])
    sections = np.array([a['section'] for a in access])
    door = np.asarray([lots[i]['door'][:2] for i in ids])
    face = np.asarray([lots[i]['facing'] for i in ids])
    delta = points[:,2]-door
    facing = face-door
    check(np.linalg.norm(points[:,0]-door,axis=1)<.0001,'Entry misses threshold')
    check((delta*facing).sum(axis=1)>0.,'Entry behind door')
    check(abs(delta[:,0]*facing[:,1]-delta[:,1]*facing[:,0])<.001,'Entry turns across front')
    check([streets[s]['street']==a['street'] for s,a in zip(sections,access)],'Wrong street number')
    check(shp.contains(lanes[sections],shp.points(points[:,2])),'Entry misses street')
    i,j = STRtree(envelopes).query(shp.linestrings(points),predicate='intersects')
    check(ids[i]==j,'Entry crosses another lot')
    print('Direct threshold links',len(ids))


def check_stone(streets, lanes, meshes, folder):
    surfaces,owners = [],[]
    rises,terminals = [],[]
    for i,r in enumerate(streets):
        for run in r.get('stone',[]):
            panels = np.asarray(run['treads'])
            owners.extend([i]*len(panels))
            surfaces.extend(panels)
            terminals.extend([panels[0,:2].mean(axis=0),panels[-1,2:].mean(axis=0)])
            if run['kind']=='flight':
                check(np.ptp(panels[:,:,2],axis=1)<.0001,'Tread out of level')
                joint = np.linalg.norm(panels[:-1,3,:2]-panels[1:,0,:2],axis=1)<.001
                rises.extend(abs(np.diff(panels[:,0,2]))[joint])
    if not surfaces:
        check('QuarterSteps' not in meshes,'Unrecorded steps')
        return
    v,f = record((folder/'QuarterSteps.regia').read_bytes())
    slots = meshes['QuarterSteps']['materials']
    tops = np.isin(f[:,3],[i for i,k in enumerate(slots) if k in ('Steps','Flags')])
    tiled = v['pos'][f[tops,:3].ravel()]
    panels = np.array(surfaces)
    error,_ = cKDTree(tiled).query(panels)
    check(error<.001,'Missing stone tread in surface mesh')
    points = panels.mean(axis=1)
    z = land.ground_z(*points.T[:2])
    check(points[:,2]-z>.031,'Buried step')
    shapes = shp.polygons(panels[:,:,:2])
    check(shp.contains(lanes[owners],shapes),'Stair outside protected route')
    a,b = STRtree(shapes).query(shapes,predicate='intersects')
    i,j = a[a<b],b[a<b]
    check(shp.area(shp.intersection(shapes[i],shapes[j]))<1.e-5,'Overlapping stone flags')
    x,y,z = np.asarray(terminals).T
    lips = z-land.ground_z(x,y)-.027
    check((lips>0.)&(lips<.20),'Excessive change in level at terminal edge')
    print('Stone treads and flags',len(shapes),'largest single rise in mm',round(max(rises,default=0)*1000),
          'largest terminal difference in mm',round(max(lips)*1000))


def check_yards(rows, props, meshes, lots, envelopes, lanes, stops):
    check(Counter((q['model'],*q['pose'],q['limit']) for q in rows)==Counter(tuple(r[:9]) for r in props),
          'Missing or extra outdoor group')
    if not rows:
        return np.array([],dtype=object)
    owners = {(q['block'],q['seed']) for q in lots if q['levels']}
    check(all(tuple(r['source']) in owners for r in rows),'Outdoor group has no house')
    check(len({(*r['source'],r['position']) for r in rows})==len(rows),'Duplicate yard assignment')
    check(all(r[8]>0. and r[9] for r in props),'Missing scenery cutoff')
    by_pose = {tuple(q['pose']): q for q in rows}
    corners = np.asarray([by_pose[tuple(r[1:8])]['envelope'] for r in props])
    objects = shp.polygons(corners)
    _,real = placed_bounds(props,meshes)
    check(shp.contains(objects,real),'Furnishing extends beyond tested footprint')
    check(land.dry(*corners.transpose(2,0,1),1.99),'Wet furnishing')
    i,j = STRtree(objects).query(objects,predicate='dwithin',distance=.175)
    check(i==j,'Outdoor groups overlap')
    links = shp.linestrings([[q['door'][:2],q.get('access',{}).get('path',[q['facing']])[-1]]
                             for q in lots if q['levels']])
    for group,distance,label in ((envelopes,.13,'envelope'),(lanes,.16,'street'),
                                 (links,.82,'door'),([shp.Point(s[1:3]) for s in stops],1.86,'camera')):
        check(not STRtree(group).query(objects,predicate='dwithin',distance=distance).size,
              'Outdoor group obstructs '+label)
    print('Exterior sets',dict(Counter(q['kind'] for q in rows)),
          'placed triangles',sum(meshes[r[0]]['triangles'] for r in props))
    return objects


def audit(world, survey, folder):
    lots, streets = survey['lots'],survey['streets']
    meshes = world['meshes']
    actors = [r for r in world['actors'] if r[0].startswith('Quarter')]
    props = [r for r in world['actors'] if r[0].startswith('YardSet')]
    check(not any(meshes[r[0]]['collision'] for r in actors+props),'Scenery has collision')
    check(len(actors)+len(props)==survey['stats']['instances'],'Actor count')
    by_pose = {tuple(q['pose']): q for q in lots}
    check(len(by_pose)==len(lots),'Coincident pivots')
    check(len({(q['block'],q['seed']) for q in lots})==len(lots),'Repeated lot key')
    details = [r for r in actors if r[0].startswith('QuarterJoinery')]
    models = [r for r in actors if r[0] not in ('QuarterLanes','QuarterSteps')
              and not r[0].startswith('QuarterJoinery')]
    check(Counter((q['model'],*q['pose']) for q in lots)==Counter(tuple(r[:8]) for r in models),
          'Lot and actual actor transform mismatch')
    check(Counter(tuple(r[1:8]) for r in details)==Counter(tuple(r[1:8]) for r in models
                                                        if r[0].startswith('QuarterHome')),
          'Missing or duplicate trim')
    check(all(r[8]==130. for r in details) and not any(r[8] for r in models),'Distance culling')
    for group in (models,details):
        _,bounds = placed_bounds(group,meshes)
        envelopes = shp.polygons([by_pose[tuple(r[1:8])]['envelope'] for r in group])
        check(shp.contains(envelopes,bounds),'Model or fitting overhangs lot')
    corners = np.asarray([q['envelope'] for q in lots])
    check(land.dry(*corners.transpose(2,0,1),1.99),'Wet lot')
    envelopes = shp.polygons(corners)
    lanes = np.array([shp.Polygon(r['footprint'][0],r['footprint'][1:]) for r in streets])
    check(shp.is_valid(lanes),'Invalid street polygon')
    tree = STRtree(envelopes)
    i,j = tree.query(envelopes,predicate='dwithin',distance=.139)
    check(i==j,'Lot footprints overlap')
    check(not tree.query(lanes,predicate='intersects').size,'Street through lot')
    stops = json.loads((TESTS/'QuarterFlight.json').read_text('utf8'))['stops']
    objects = check_yards(survey.get('furnishings',[]),props,meshes,lots,envelopes,lanes,stops)
    old = [r for r in world['actors'] if not r[0].startswith(('Quarter','YardSet','Ambience'))]
    fixed = protected()
    shp.prepare(fixed)
    sites = landmark_sites.reservations()
    reserved = STRtree([shp.Polygon(s['polygon']) for s in sites])
    for group in (envelopes,lanes,objects):
        a,b = reserved.query(group,predicate='dwithin',distance=.90)
        check(not len(a),'Entered protected area '+str([sites[j]['id'] for j in b[:10]]))
        check(~shp.intersects(fixed,group),'Conflict with original district')
    remains = existing(old,meshes,fixed)
    check(not STRtree(remains).query(np.r_[envelopes,lanes,objects],predicate='intersects').size,
          'Conflict with visible older model bounds')
    check_roofs(lots,meshes,folder)
    check_lanes(streets,lanes,folder)
    check_links(lots,streets,envelopes,lanes)
    check_stone(streets,lanes,meshes,folder)
    check(len(stops)==16 and len(set(s[0] for s in stops))==16 and all(s[7] and 40<=s[9]<=90 for s in stops),'Flight contract')
    low = [shp.Point(r[1:3]) for r in stops if r[0] in ('Joinery','CisternLane','StreetBend','WestOfCourse')]
    check(shp.distance(low,lanes[STRtree(lanes).nearest(low)])<.10,'Camera outside lane')
    print('Protected sites',len(sites),'flight stops',len(stops),
          'zones',dict(Counter(q['zone'] for q in lots if q['levels'])))
    print('Survey and scene aligned',survey['stats'])


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('--manifest',type=Path,default=DATA/'world.json')
    cli.add_argument('--survey',type=Path,default=OUT/'Quarters.json')
    options = cli.parse_args()
    audit(json.loads(options.manifest.read_text('utf8')),
          json.loads(options.survey.read_text('utf8')),DATA)
