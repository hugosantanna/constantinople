"""Independent check of packed scenic courses against level meshes and visits.

Run python Tools/scenic_check.py after world.py. This checks available space
and motion in the input data. Inspect a running build for drawing and timings.
"""
from argparse import ArgumentParser
from collections import Counter
from io import BytesIO
import json
from pathlib import Path
import struct

import numpy as np
from scipy.spatial import cKDTree
import shapely as shp

from laneaudit import decode as visits
from scenic_population import CLOTHES, DATA, FOOT, OUT, SQUARES, digest
from sight import Probe


def check(value, message):
    if not np.all(value):
        raise ValueError(message)


def decode(data, report, world):
    stream = BytesIO(data)
    def take(fmt):
        return struct.unpack('<'+fmt,stream.read(struct.calcsize('<'+fmt)))
    token,n = take('ii')
    check(token==115091 and n==len(report['routes']) and n>0,'Unexpected population header')
    groups = []
    for row in report['routes']:
        size,count,forum,speed,yaw = take('3i2f')
        check((size,count,forum)==(row['points'],row['count'],row['forum']),row['id']+' size')
        points = np.frombuffer(stream.read(size*12),'<f4').reshape(-1,3).astype(float)*.01
        people = np.asarray([take('2i3f') for _ in range(count)])
        check(np.isfinite(points).all() and np.isfinite(people).all(),row['id']+' numeric fields')
        models,flags,offset,phase,scale = people.T
        check([world['people'][int(i)]['key'] in CLOTHES for i in models],row['id']+' wrong model')
        check((scale>=.96)&(scale<=1.05)&(phase>=0.)&(phase<=1.),row['id']+' costume or phase')
        night = (flags.astype(int)&1)!=0
        check(night.sum()==row['night'],row['id']+' evening schedule')
        if size==1:
            check(forum and not night.any() and speed==0 and count==1,row['id']+' invalid stop')
            line = shp.Point(points[0])
        else:
            check((offset>=0.)&(offset<=1.)&(flags<2),row['id']+' pace or flags')
            line = shp.LinearRing(points)
            check(line.is_simple and .80<speed*.01<1.50,row['id']+' invalid circuit')
            steps = np.linalg.norm(np.roll(points,-1,axis=0)[:,:2]-points[:,:2],axis=1)
            check(steps>.0005,row['id']+' repeated point')
            gaps = np.diff(np.r_[np.sort(offset),offset.min()+1.])*line.length
            check(gaps>1.5,row['id']+' insufficient following distance')
        groups.append((row,line,points,people,night,speed*.01,yaw))
    check(not stream.read(1),'Unexpected bytes after scenic routes')
    return groups


def dense(points):
    if len(points)==1:
        return points
    motion = np.roll(points,-1,axis=0)-points
    count = np.ceil(np.linalg.norm(motion[:,:2],axis=1)/.20).astype(int)
    index = np.repeat(np.arange(len(points)),count)
    fraction = (np.arange(len(index))-(np.cumsum(count)-count)[index])/count[index]
    return points[index]+motion[index]*fraction[:,None]


def relative_motion(groups):
    # Independent position samples at different phases include turns and a
    # long absence. Each circuit's continuous arc-length gap was checked above.
    minimum = np.inf
    for time in (0.,13.,52.,691.,22357.):
        xy = []
        for row,line,points,people,night,speed,yaw in groups:
            if speed:
                direction = np.roll(points,-1,axis=0)-points
                d = np.r_[0.,np.cumsum(np.linalg.norm(direction[:,:2],axis=1))]
                u = (people[:,2]*d[-1]+speed*time)%d[-1]
                index = np.searchsorted(d[1:],u)
                xy.append(points[index]+direction[index]*((u-d[index])/(d[index+1]-d[index]))[:,None])
            else:
                xy.append(points)
        cloud = np.vstack(xy)
        distances,_ = cKDTree(cloud).query(cloud,k=2)
        minimum = min(minimum,float(distances[:,1].min()))
    check(minimum>.70,'Same-time simulated scenic occupancy conflict')
    return minimum


def footprint(groups,sources,world):
    streets = sources['Quarters.json']['streets']
    lots = sources['Quarters.json']['lots']
    furniture = sources['Quarters.json'].get('furnishings',[])
    squares = {sq['id']:sq for sq in sources.get('ForumSquares.json',{}).get('squares',[])}
    spans,rows = [],[]
    for entry,line,xyz,people,night,speed,yaw in groups:
        name = entry['id']
        if entry['forum']:
            sq = squares[SQUARES[entry['forum']-1]]
            if speed:
                source = next(c for c in sq['courses'] if c['id']==name.rsplit('/',1)[0])
                ring = shp.LinearRing(source['points'])
                check(ring.buffer(source['width']*.5).contains(line.buffer(.37)),name+' crossed market band')
                check(abs(xyz[:,2]-source['points'][0][2]-FOOT)<.001,name+' missed market paving')
            else:
                stall = next(s for s in sq['stalls'] if s['id']==name)
                check(np.abs(xyz[0]-[0,0,FOOT]-stall['at'])<.001,name+' missing customer position')
                check(abs(yaw-stall['yaw'])<.001,name+' visitor faces away from stall')
        else:
            source = streets[entry['section']]
            poly = shp.Polygon(source['footprint'][0],source['footprint'][1:])
            check(poly.contains(line.buffer(.378)),name+' off gravel')
            for strip in source.get('stone',[]):
                check([line.distance(shp.Polygon(t))>.50 for t in strip['treads']],name+' intersects steps')
        spans.append(line)
        rows.append(dense(xyz))
    if squares:
        check(set(squares)==set(SQUARES),'Missing forum')
        for idx,name in enumerate(SQUARES,1):
            square = squares[name]
            expected = {c['id']+side for c in square['courses'] for side in ('/in','/out')}
            expected.update(s['id'] for s in square['stalls'])
            check(expected=={r[0]['id'] for r in groups if r[0]['forum']==idx},name+' incomplete')
    areas = shp.polygons([q['envelope'] for q in lots+furniture])
    check(not shp.STRtree(areas).query(spans,predicate='dwithin',distance=.37).size,
          'A resident touches a building or yard furnishing')
    a,b = shp.STRtree(spans).query(spans,predicate='dwithin',distance=.75)
    check(a==b,'Two courses are too close')
    roster = visits((DATA/'Visits.regiapath').read_bytes())
    check(len(roster)==world['population'],'Mismatch in gameplay roster')
    regular = [shp.LineString(np.vstack([q['route'][:,:2],q['route'][0,:2]]))
               if q['N']>1 else shp.Point(q['route'][0,:2]) for q in roster]
    _,gap = shp.STRtree(regular).query_nearest(spans,return_distance=True)
    check(gap>2.2,'Conflict with a playable resident')
    cloud = np.vstack(rows)
    with np.load(OUT/'MapAll.npz') as m:
        reach = m['reach']
        i,j = np.rint((cloud[:,:2]-[m['x'],m['y']])/m['unit']).astype(int).T
        inside = (i>=0)&(j>=0)&(i<reach.shape[1])&(j<reach.shape[0])
        check(not reach[j[inside],i[inside]].any(),'Course enters the playable map')
    print('Distance to closest regular course (m)',round(float(gap.min()),3))
    return cloud


def surface(world,cloud):
    # Trace actual saved paving, bed, market furniture and selected columns
    # using the same transforms as the imported level. The road masks provide
    # clearance from the rest of the city, checked separately above.
    names = {'QuarterLanes','QuarterSteps','Landmark_Constantine','Landmark_Taurus','Landmark_Arcadius'}
    probe = Probe(manifest=world,filter=lambda name,meta:name in names or name.startswith('SquareStudy_'))
    worst = 0.
    for start in range(0,len(cloud),50000):
        feet = cloud[start:start+50000]
        down,_ = probe.cast(feet+[0.,0.,.25],[0.,0.,-1.])
        delta = np.abs(down-.25-FOOT)
        if np.max(delta)>.025:
            k = np.argmax(delta)
            raise ValueError('Foot/paving discrepancy '+str((feet[k],delta[k])))
        worst = max(worst,float(delta.max()))
        head,_ = probe.cast(feet+[0.,0.,.10],[0.,0.,1.])
        check(head>1.80,'Overhead obstacle')
    print('Foot samples',len(cloud),'worst deviation from target (mm)',round(worst*1000,2))


def run(world):
    published = world['scenicPopulation']
    report = json.loads((OUT/'ScenicPopulation.json').read_bytes())
    payload = (DATA/published['file']).read_bytes()
    check(digest(payload)==report['sha256']==published['sha256'],'Stale scenic stream')
    sources = {}
    for name,expected in report['inputs'].items():
        data = (OUT/name).read_bytes()
        check(digest(data)==expected,'Stale '+name)
        sources[name] = json.loads(data)
    groups = decode(payload,report,world)
    count = sum(len(g[3]) for g in groups)
    night = sum(g[4].sum() for g in groups)
    check((count,night)==(published['count'],published['night']),'Wrong scenic count')
    check(len({g[0]['id'] for g in groups})==len(groups),'Duplicate route key')
    print('Scenic people',count,'evening',int(night),'metres',round(sum(g[1].length for g in groups),1))
    print('By site',dict(Counter(SQUARES[g[0]['forum']-1] if g[0]['forum'] else 'streets'
                                 for g in groups for _ in g[3])))
    print('Minimum sampled separation (m)',round(relative_motion(groups),3))
    surface(world,footprint(groups,sources,world))


if __name__=='__main__':
    parser = ArgumentParser()
    parser.add_argument('--world',type=Path,default=DATA/'world.json')
    run(json.loads(parser.parse_args().world.read_bytes()))
