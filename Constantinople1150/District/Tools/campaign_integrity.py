"""Independent acceptance checks for the First Hill overlay.

Presence of a protected plot and presence of architecture are different
observations. Never upgrade the historical grade from a geometry check.
"""
from collections import defaultdict
import hashlib
import json

import numpy as np
import shapely as shp
from shapely.geometry import Point,Polygon

from campaign import DEST,SOURCE
from campaign_area import REGION,AREA
from campaign_mesh import load,SOLID
from campaign_plan import read

# The legacy register also describes archaeological areas whose surviving
# architecture is partial or underground. The keys here name actual meshes.
COMPONENTS={
    'sophia':('GreatDome','Naos_Floor','Naos_Arches','DomeTransitions','BemaFloor'),
    'augustaion':('AugustaionGround','ImperialStairs'),
    'atrium':('AtriumFlags','AtriumSupport'),
    'milion':('Milion','Milion_Body'),
    'chalke':('Chalke','ChalkePiers','ChalkeCollision'),
    'imperial-court':('CourtsOfPalace','CourtOfAudience'),
    'regia':('Regia_Kerb',),
    'senate':('GreatSenate','CouncilChamber','SixColumns'),
    'palace':('PalaceEnclosure','PalaceAvenue'),
    'zeuxippos':('ZeuxipposWest','BathPavement'),
    'basilica':('BasilicaApron',),
    'sea-road':('CisternGarden',),
    'mangana-gate':('ShoreStructures','Landing'),
    'eirene':('Landmark_Eirene',),
    'hippodrome':('Landmark_Hippodrome','Landmark_Carceres','Landmark_Spina','Landmark_Sphendone'),
}

def actors(manifest):
    by_name=defaultdict(list)
    for key,*transform in manifest['actors']:
        by_name[key].append(transform)
    return by_name


def landmarks(scene):
    base=(SOURCE/'world.json').read_bytes()
    assert hashlib.sha256(base).hexdigest()==scene['campaign']['source']
    original=json.loads(base)
    actual,old=actors(scene),actors(original)
    summary={}
    for site,components in COMPONENTS.items():
        summary[site]=[]
        for key in components:
            current='FH_'+key if key in SOLID or key=='Landing' else key
            assert actual[current] and old[key]==actual[current],(site,current,'placement')
            a,b=original['meshes'][key],scene['meshes'][current]
            if key in SOLID:
                # These originally scenic buildings gain a walkable body.
                # Check the actual vertices, UVs, colours, faces and slots.
                v0,t0=load(SOURCE/(key+'.regia'))
                v1,t1=load(DEST/(current+'.regia'))
                assert np.array_equal(v0,v1) and np.array_equal(t0,t1),key
                assert a['materials']==b['materials'] and b['collision'],key
            elif key!='Landing':
                assert a==b,(site,current,'master replaced')
            summary[site].append(current)
    for name in [k for k in old if k.startswith('GroveCrypt')]:
        assert actual[name]==old[name] and scene['meshes'][name]==original['meshes'][name],name
    assert not any('GroveGardenWall' in key for key in actual.keys()|scene['meshes'].keys())
    assert not any(key.startswith('Prospect') for key in actual)
    plots=read('Campaign/Courts')['plots']
    houses=shp.STRtree([Polygon(h['plan']) for h in plots])
    records=[]
    for r in read('LandmarkRegister'):
        poly=Polygon(r['polygon'])
        if not REGION.intersects(poly):
            continue
        overlap=houses.query(poly,predicate='intersects')
        assert not len(overlap),(r['name'],overlap)
        name=r['id']
        records.append(dict(id=name,name=r['name'],grade=r['grade'],centre=r['centre'],
                            fraction=round(REGION.intersection(poly).area/poly.area,6),
                            fullyInside=REGION.covers(poly),centreInside=REGION.covers(Point(r['centre'])),
                            source=r['source'],registry=r['representation'],
                            checkedComponents=summary.get(name,[])))
    assert set(COMPONENTS)<={r['id'] for r in records}
    assert REGION.area==AREA==scene['campaign']['area']
    assert REGION.equals(Polygon(scene['campaign']['boundary']))
    return dict(plots=len(plots),encroachments=0,protected=len(records),
                inside=sum(r['fullyInside'] for r in records),
                anchors=sum(r['centreInside'] for r in records),
                verifiedComponents=sum(len(c)for c in summary.values()),records=records)


def pedestrians(scene):
    from campaign_life import sample
    from campaign_lanes import garden_lanes
    from district_land import ground_z
    from sight import Probe
    activity=read('Campaign/Activity')
    runs=[sample([pt[:3] for pt in r['points']],.23) for r in activity['residents']]
    positions=np.vstack(runs)
    lanes=[]
    for width,way in garden_lanes():
        xy=sample(way,.16)
        lanes.append(np.c_[xy,ground_z(*xy.T)])
    points=np.vstack([positions,*lanes])
    trace=Probe(False,manifest=scene,folder=DEST)
    down,_=trace.cast(points+[0.,0.,.68],[0.,0.,-1.])
    error=np.abs(.68-down)
    assert error.max()<.095,('grade',error.max(),points[error.argmax()])
    angles=np.arange(18)*np.pi/9.
    rays=np.c_[np.cos(angles),np.sin(angles),np.zeros_like(angles)]
    distances=[]
    for h in (.64,1.47):
        d,k=trace.cast((points+[0.,0.,h])[:,None,:],rays[None,:,:])
        i,j=np.unravel_index(d.argmin(),d.shape)
        assert d.min()>.52,(points[i],trace.names[k[i,j]],h,d.min())
        distances.append(round(float(d.min()),4))
    return dict(positions=len(positions),laneSamples=len(points)-len(positions),
                maxGradeError=round(float(error.max()),5),clearance=distances,
                shutters=activity['summary']['shutters'])


def check():
    path=DEST/'world.json'
    data=path.read_bytes()
    scene=json.loads(data)
    result=dict(hash=hashlib.sha256(data).hexdigest(),
                heritage=landmarks(scene),traffic=pedestrians(scene))
    assert data==path.read_bytes(),'The campaign changed during inspection'
    (DEST.parent/'Integrity.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),'utf8')
    print('First Hill:',{k:v for k,v in result['heritage'].items() if k!='records'})
    print('Traffic:',result['traffic'])

if __name__=='__main__':
    check()
