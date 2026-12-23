"""Bake /Game/OldCity/FirstHill as an overlay on a complete district bake.

Inputs stay read-only. Only new geometry and rewritten route data live in
Checks/Campaign/Scene. Unchanged meshes are resolved from Art/Scene at import.
"""
from pathlib import Path
import collections
import hashlib
import json
import math

import numpy as np
import shapely
from shapely.geometry import Point, Polygon, box
import stonework as sw
from mason import Frame
from campaign_area import RIM, REGION, AREA, arena
from campaign_mesh import BATCHES, SOLID, rebuild
from campaign_people import residents, scenery

SOURCE=sw.ROOT/'Art'/'Scene'
DEST=sw.OUT/'Campaign'/'Scene'

def footprint(row,rec):
    name,x,y,z,yaw,sx,sy,sz,*_=row
    lo,hi=rec['bbox']
    if yaw==0.:
        return box(x+sx*lo[0],y+sy*lo[1],x+sx*hi[0],y+sy*hi[1])
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw))
    return Polygon([(x+c*u*sx-s*v*sy,y+s*u*sx+c*v*sy)
                    for u,v in ((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))])

def instances(world):
    from monastery_site import replace_plot
    source=world['meshes']
    remap={}
    keep=[]
    # Grouped meshes can have a zero pivot even when all their vertices
    # are several kilometres away. Use the transformed bounds at the rim.
    offsets=np.asarray([a[1:3] for a in world['actors']])
    centre=shapely.contains_xy(REGION,*offsets.T)
    safe=shapely.contains_xy(REGION.buffer(-32.),*offsets.T)
    radius={name:math.hypot(*[max(abs(a),abs(b)) for a,b in zip(*rec['bbox'])][:2])
            for name,rec in source.items()}
    for row,inside,deep in zip(world['actors'],centre,safe):
        key=row[0]
        # The original burial terrace lives in the full city. In First Hill
        # only the neighbouring stairways and short garden returns need rails.
        if key in ('GroveGardenWall','GroveGardenWallBody') or replace_plot(row):
            continue
        if key in BATCHES or key in SOLID:
            assert row[1:8]==[0,0,0,0,1,1,1],key
            if key not in remap:
                remap[key]=rebuild(SOURCE,key,source[key])
            name=remap[key]
            if name:
                keep.append([name,*row[1:]])
            continue
        reach=radius[key]*max(abs(row[5]),abs(row[6]))
        if not inside and reach<32.:
            continue
        if not deep or reach>=32.:
            bound=footprint(row,source[key])
            if not REGION.intersects(bound) or (not inside and not REGION.covers(bound.centroid)):
                continue
            if key.startswith(('Quarter','Ambience','YardSet')) and not REGION.covers(bound):
                continue
        keep.append(row)
    world['actors']=keep
    world['lights']=[r for r in world['lights'] if REGION.contains(Point(*r[:2]))]
    world['wares']['places']=[v for v in world['wares']['places'] if REGION.contains(Point(*v['at'][:2]))]
    # Preserve the independent prop and fracture library plus torch mesh.
    from campaign_life import STALLS
    dynamic={'PineBrand','JetDrop','YardSetCypress'}
    dynamic.update(k for groups in STALLS.values() for k in groups if not k.startswith('FH_'))
    for rec in world['wares']['types'].values():
        dynamic.add(rec['mesh'])
        dynamic.update(m['mesh'] for m in rec.get('pieces',[]))
    needed=dynamic | {row[0] for row in keep}
    world['meshes']={k:v for k,v in source.items() if k in needed}
    return remap

def blockers(world):
    # House shells in the full-city study have no collision. Use their
    # authored footprint, penetrating below foundations on uneven land.
    data=json.loads((sw.OUT/'Quarters.json').read_text('utf8'))
    frame=Frame(sw.Piece('FH_Houses','Proxy'))
    visible={(a[0],round(a[1],3),round(a[2],3)) for a in world['actors'] if a[0].startswith('Quarter')}
    count=collections.Counter()
    for lot in data['lots']:
        x,y,z,a,*_=lot['pose']
        if not lot['levels'] or (lot['model'],round(x,3),round(y,3)) not in visible:
            continue
        points=np.asarray(lot['footprint'])[:,:2]
        l=math.dist(points[0],points[1])
        w=math.dist(points[1],points[2])
        centre=points.mean(axis=0)
        yaw=math.degrees(math.atan2(*(points[1]-points[0])[::-1]))
        height=min(p[2] for p in lot['eaves'])-z
        frame.sub(*centre,z-2.4,yaw).box('Collision',0,0,0,l,w,height+2.4)
        count[lot['zone']]+=1
    frame.mesh.save()
    rail=Frame(sw.Piece('FH_Limit','Proxy'))
    for a,b in zip(RIM,RIM[1:]+RIM[:1]):
        x,y=np.mean([a,b],axis=0)
        yaw=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
        rail.sub(x,y,-65.,yaw).box('Collision',0,.19,0,math.dist(a,b)+.40,.4,225.)
    rail.mesh.save()
    return dict(count)

def build():
    path=SOURCE/'world.json'
    stamp=hashlib.sha256(path.read_bytes()).hexdigest()
    world=json.loads(path.read_text('utf8'))
    assert REGION.contains(Polygon(arena()))
    assert not sw.chunks and not sw.mesh_records
    sw.DATA=DEST
    DEST.mkdir(parents=True,exist_ok=True)
    sw.surfaces.update(world['materials'])
    report=dict(area=AREA,outline=RIM,base=stamp,original=len(world['actors']))
    from hill_finish import register as surfaces
    report['pathSurfaces']=surfaces(world)
    from mangana_finishes import register as abbey_materials
    report['abbeyFinishes']=abbey_materials(world)
    report['remap']=instances(world)
    import east_households
    report['eastThresholds']=east_households.prepare(world)
    report['houseBlocks']=blockers(world)
    from campaign_streets import streets
    extra,watch=streets(world)
    import upper_palace
    report['upperPalace']=upper_palace.build(world,SOURCE.parent/'Sound')
    from campaign_walk import build as routes
    routes()
    from metal_stock import register as metals
    report['metalFinishes']=metals(world)
    from campaign_rooms import interiors
    interiors(world)
    report['residents']=residents(SOURCE,world,extra,watch)
    report['scenery']=scenery(SOURCE,world)
    import shore_fishing
    report['fishing']=shore_fishing.install(world,SOURCE)
    # Keep the two donkey models adjacent to the household suffix.
    import stable_horses
    report['stallHorses']=stable_horses.install(world)
    import riding
    report['riding']=riding.install(world,SOURCE)
    import traveller_trial
    report['traveller']=traveller_trial.build(world,SOURCE)
    import shore_pack
    report['pack']=shore_pack.install(world)
    report['residents']['sha256']=report['fishing']['visitsSha256']
    from guardians import hall
    report['guardians']=hall(world,SOURCE)
    from civic_relief import fittings,finishes
    import justinian_rider
    report['justinian']=justinian_rider.build(world,SOURCE)
    report['fittings']=fittings(world)
    import first_hill_garden, first_hill_horizon, west_coast
    report['garden']=first_hill_garden.build(world)
    report['horizon']=first_hill_horizon.build(world)
    report['westCoast']=west_coast.build(world)
    import stable_parts
    report['stables']=stable_parts.build(world)
    world['actors'].extend(sw.chunks)
    world['meshes'].update(sw.mesh_records)
    from house_surfaces import dress
    report['houseFinishes']=dress(world)
    from first_hill_fronts import build as street_fronts
    report['streetFronts']=street_fronts(world)
    from first_hill_yards import build as workyards
    report['workyards']=workyards(world)
    from historic_masonry import register as masonry
    overrides=world['surfaceOverrides']=masonry(world)
    report['wallFinishes']=dict(models=len(overrides),slots=sum(map(len,overrides.values())))
    report['civicFinishes']=finishes(world)
    from street_patina import install as road_wear
    report['streetWear']=road_wear(world)
    from western_doors import doors
    changes,report['westLeaves']=doors(world)
    sw.emit(DEST.parent/'WestLeaves.json',changes)
    from relief_walk import views
    views()
    world['lights'].extend(sw.lights)
    world['campaign']=dict(area=AREA,boundary=RIM,source=stamp)
    report.update(actors=len(world['actors']),meshes=len(world['meshes']),lights=len(world['lights']))
    for k in ('Landmark_Hippodrome','Landmark_Carceres','Landmark_Sphendone','Landmark_Spina'):
        assert world['meshes']['FH_'+k]['collision']
    assert all(a[0] in world['meshes'] for a in world['actors'])
    from surface_policy import check_architecture
    check_architecture(world['meshes'],world['materials'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==stamp
    from campaign_guide import build as guide
    guide(world)
    from street_review import views as street_views
    street_views()
    from stable_views import views as stable_views
    sw.inspection('StableStudies',stable_views())
    sw.emit(DEST/'world.json',world)
    sw.emit(DEST.parent/'Cut.json',report)
    print(json.dumps(report,ensure_ascii=False,indent=1))

if __name__=='__main__':
    build()
