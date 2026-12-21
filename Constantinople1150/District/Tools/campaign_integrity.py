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
from campaign_mesh import load,SOLID,SERVICE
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
    'palace':('PalaceEnclosure','PalaceEnclosureCollision','PalaceAvenue'),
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


def verify_audience(scene,old,actual,a,b):
    from guardians import HOST,SHELL,CENTRES,PAIRS,remaining
    # Test the whole retained mesh including its marble plinths. Only
    # the two old lion figures may be absent. No free pass for the hall.
    assert not (a['collision'] or b['collision'] or a['proxy'] or b['proxy'])
    assert old[HOST]==actual[SHELL] and HOST not in actual
    assert old['CourtOfAudienceCollision']==actual['CourtOfAudienceCollision']
    assert scene['meshes']['CourtOfAudienceCollision']['collision']
    v0,t0=load(SOURCE/(HOST+'.regia'))
    v1,t1=load(DEST/(SHELL+'.regia'))
    wanted=remaining(v0,t0,a['materials'])
    assert len(t1)==len(wanted)==len(t0)-49928
    ids,local=np.unique(wanted[:,:3].ravel(),return_inverse=True)
    assert np.array_equal(v0[ids],v1) and np.array_equal(local.ravel(),t1[:,:3].ravel())
    names=np.asarray(a['materials'])[wanted[:,3]]
    assert np.array_equal(names,np.asarray(b['materials'])[t1[:,3]])
    for key,at in zip(PAIRS,CENTRES):
        assert len(actual[key])==1 and actual[key][0][:4]==list(at)
        rec=scene['meshes'][key]
        assert not rec['collision'] and 'DullGold' not in rec['materials']
        assert {'FH_ChasedMane','FH_ChasedGilded','FH_ChasedBurnished'}<=set(rec['materials'])
        low,high=np.array(rec['bbox'])
        assert min(low)>=-1.19 and max(high)<=1.82 and low[2]>-.051
        assert low[0]>-.696 and high[0]<.696,(key,low,high)


def service_plots(scene,registry,plots):
    """Separate these attached shops from ordinary generated residential lots.

    Only the designated street and gate districts allow development in
    their reservations. Neither is a surveyed landmark. Check every other
    buffer in full and keep a margin for roofs, sills and posts.
    """
    shops=scene['harbourStreet']['plots']
    assert len(set(r['key'] for r in shops))==len(shops)==21
    shells=[Polygon(row['plan']) for row in shops]
    occupied=shp.union_all(shells)
    assert all(poly.is_valid and REGION.covers(poly) for poly in shells)
    assert abs(sum(poly.area for poly in shells)-occupied.area)<.00001
    assert not len(plots.query(occupied,predicate='intersects'))
    corridors={'sea-road','mangana-gate'}
    assert {r['id'] for r in registry if r['id'] in corridors and r['grade']=='D'}==corridors
    distances=[(Polygon(r['polygon']).distance(occupied),r['id'])
               for r in registry if r['id'] not in corridors]
    gap,name=min(distances)
    assert gap>.7,(name,gap)
    return dict(frontages=len(shells),nearest=name,margin=round(gap,4),corridors=sorted(corridors))


def verify_postern(key,current,a,b):
    """The side gate is the only cut permitted in the two enclosing walls."""
    from campaign_mesh import opening
    from mason import Frame
    assert b['proxy']==a['proxy'] and b['collision']==a['collision']
    assert a['materials']==b['materials'],key
    before,faces=load(SOURCE/(key+'.regia'))
    after,actual=load(DEST/(current+'.regia'))
    # Keep the survey box here independent of open_bay. Moving or widening
    # the aperture must fail, even if the original mesh still exists.
    expected,wanted=opening(before,faces,Frame(None,20.492,241.54,-.343,90.),1.41,.92,.92,.50,3.257)
    assert np.array_equal(expected,after) and np.array_equal(wanted,actual),current
    assert len(after)>len(before) and np.array_equal(before,after[:len(before)])
    assert 'Collision' not in key or b['proxy']


def landmarks(scene):
    base=(SOURCE/'world.json').read_bytes()
    assert hashlib.sha256(base).hexdigest()==scene['campaign']['source']
    original=json.loads(base)
    from guardians import HOST,SHELL
    actual,old=actors(scene),actors(original)
    summary={}
    for site,components in COMPONENTS.items():
        summary[site]=[]
        for key in components:
            current='FH_'+key if key in SOLID or key in SERVICE or key=='Landing' else key
            if key==HOST:current=SHELL
            assert actual[current] and old[key]==actual[current],(site,current,'placement')
            a,b=original['meshes'][key],scene['meshes'][current]
            if key in SERVICE:
                verify_postern(key,current,a,b)
            elif key in SOLID:
                # These originally scenic buildings gain a walkable body.
                # Check the actual vertices, UVs, colours, faces and slots.
                v0,t0=load(SOURCE/(key+'.regia'))
                v1,t1=load(DEST/(current+'.regia'))
                assert np.array_equal(v0,v1) and np.array_equal(t0,t1),key
                assert a['materials']==b['materials'] and b['collision'],key
            elif key==HOST:
                verify_audience(scene,old,actual,a,b)
                assert scene['meshes']['CourtOfAudienceCollision']==original['meshes']['CourtOfAudienceCollision']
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
    registry=read('LandmarkRegister')
    frontage=service_plots(scene,registry,houses)
    for r in registry:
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
    return dict(plots=len(plots),street=frontage,encroachments=0,protected=len(records),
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
    # Keep the full travel margin on every route. The working cooper's
    # mallet reaches a full-size stationary cask. Check only the rays
    # striking that exact cask against its radius instead of a walking lane.
    from quay_plan import LOTS
    from quay_trades import COOPER
    from dockhands import BARREL_Y
    station,=[i for i,r in enumerate(activity['residents']) if r['task']=='set barrel hoops']
    worker=activity['residents'][station]
    assert scene['people'][worker['model']]['key']=='DockCooper' and len(runs[station])==1
    hand=sum(map(len,runs[:station]))
    cooper=LOTS['Cooper']
    assert np.allclose(points[hand],cooper.at(*COOPER),rtol=0.,atol=.0001)
    target=np.array(cooper.at(COOPER[0],COOPER[1]+BARREL_Y))
    distances=[]
    for h in (.64,1.47):
        d,k=trace.cast((points+[0.,0.,h])[:,None,:],rays[None,:,:])
        if h==.64:
            close=np.flatnonzero(d[hand]<=.52)
            assert len(close)>0 and d[hand].min()>.4
            for ray in close:
                assert trace.names[k[hand,ray]]=='FH_QuayLowerA0Body'
                touch=points[hand]+d[hand,ray]*rays[ray]
                assert .269<np.linalg.norm((touch-target)[:2])<.281
            reach=round(float(d[hand].min()),4)
            d[hand,close]=np.inf
        i,j=np.unravel_index(d.argmin(),d.shape)
        assert d.min()>.52,(points[i],trace.names[k[i,j]],h,d.min())
        distances.append(round(float(d.min()),4))
    return dict(positions=len(positions),laneSamples=len(points)-len(positions),
                maxGradeError=round(float(error.max()),5),clearance=distances,
                caskClearance=reach,shutters=activity['summary']['shutters'])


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
