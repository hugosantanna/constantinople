"""Verify the Galata construction drawings, including their shared boundaries.

With --baked, repeat the terrain and scenery survey in a temporary folder.
Run from District with the Tools folder on PYTHONPATH after a full city bake.
"""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
import shapely as shp

BASE=Path(__file__).resolve().parent.parent
PORT=BASE/'Harbour'
WOOD=BASE/'Woodland'
FARM=BASE/'SpringLane'


def read(path):
    return json.loads(path.read_bytes())


def table(path):
    return np.loadtxt(path,delimiter=',',skiprows=1)


def design():
    controls=read(PORT/'BankFootprints.json')
    report=read(PORT/'Checks.json')
    approach=table(WOOD/'Coppice.csv')
    descent=table(WOOD/'RidgeRoad.csv')
    lane=table(PORT/'PackLane.csv')
    basis=read(FARM/'Dimensions.json')['basis']
    point=np.asarray(basis['front_left_bank'])+[basis['plot'][0]*.5,0.]
    assert np.allclose(point,approach[-1,1:3],rtol=0,atol=.0001)
    # The approach samples straddle the fork. Check its position and
    # height by interpolation, allowing for the chord across the bend.
    fork=read(WOOD/'Checks.json')['junction_station_m']
    join=np.array([np.interp(fork,approach[:,0],approach[:,c]) for c in (1,2,3)])
    assert np.linalg.norm(join-descent[0,1:4])<.02
    assert np.isclose(np.linalg.norm(descent[0,1:3]-point),31.5)
    assert np.array_equal(lane[0],descent[-1,1:4])
    assert abs(descent[-1,4]-report['tie_grade_pct'])<.0002
    length=np.linalg.norm(np.diff(lane[:,:2],axis=0),axis=1).sum()
    assert abs(length-report['centre_m'])<.02
    assert (PORT/'evidence/RidgeRoad.csv').read_bytes()==(WOOD/'RidgeRoad.csv').read_bytes()
    with (WOOD/'Planting.csv').open() as plants:
        rows=list(csv.DictReader(plants))
    species=Counter(r['kind'] for r in rows)
    assert species==read(WOOD/'Checks.json')['tree_count']
    assert len({r['id'] for r in rows})==len(rows)==1432
    # Check orientation and sweep of the 2.60 by 1.50 m mounted envelope
    # in bank coordinates, independently of the harbour drawing code.
    turn=table(PORT/'HorseTurn.csv')
    yaw=np.radians(controls['yaw']+turn[:,3])
    co,si=np.cos(yaw),np.sin(yaw)
    hull=np.array([[1.3,.75],[1.3,-.75],[-1.3,-.75],[-1.3,.75]])
    feet=shp.polygons(hull@np.array([[co,si],[-si,co]]).transpose(2,0,1)+turn[:,None,4:6])
    path=shp.Polygon(controls['pack'])
    court=path|shp.Polygon(controls['turn'])
    margin=shp.distance(court.boundary,feet).min()
    assert len(feet)==541 and shp.contains(court,feet).all() and margin>.80
    roofs=shp.union_all([shp.Polygon(p) for k in ('main_roofs','extra_roofs')
                         for p in controls[k].values()])
    assert roofs.distance(shp.Polygon(controls['preserve_fort']))>77.
    assert abs(roofs.distance(path)-report['road_edge_to_eave_m'])<.001
    assert roofs.distance(path)>.64 and roofs.distance(shp.Polygon(controls['stair']))>.51
    check_bearings(controls)
    print(f"{len(rows)} planting centres. Final ride {length:.2f} m. "
          f"{len(feet)} turning positions, minimum plan margin {margin:.3f} m.")


def check_bearings(controls):
    farm=read(FARM/'Dimensions.json')
    bounds=shp.box(0.,0.,*farm['basis']['plot'])
    tiles=[]
    for key,angle in zip(('C1','C2','C3'),(-16.,-57.,14.)):
        house=farm['features'][key]
        assert house['yaw_deg']==angle
        tile=shp.Polygon(house['roof_polygon_XY'])
        assert bounds.contains(tile) and tile.contains(shp.Polygon(house['wall_polygon_XY']))
        assert all(tile.distance(other)>.53 for other in tiles)
        tiles.append(tile)
    site=read(PORT/'HarbourSetout.json')
    assert site['issue']==2 and len(site['buildings'])==14
    for file,digest in site['input_sha256'].items():
        assert hashlib.sha256((PORT/'evidence'/file).read_bytes()).hexdigest()==digest,file
    fixed=set()
    for row in site['buildings']:
        key=row['id']
        yaw=row['plan_cw_deg']
        if not yaw:fixed.add(key)
        else:assert 7<=abs(yaw)<=23,key
        a=np.radians(yaw+controls['yaw'])
        x,y=np.array([row['width'],row['depth']])*.5+row['overhang']
        xy=np.array([[-x,-y],[x,-y],[x,y],[-x,y]])
        xy=xy@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])+row['centre_bank']
        roof=shp.Polygon(controls['main_roofs'][key])
        assert roof.hausdorff_distance(shp.Polygon(xy))<.0001,key
    assert fixed=={'M1','B1'}
    with (PORT/'Cheeks.csv').open() as f:
        ends=list(csv.DictReader(f))
    assert len(ends)==8
    for row in ends:
        cheek=shp.box(*(float(row[k]) for k in ('min_X','end_Y','max_X','toe_Y')))
        for lane in site['streets']:
            assert min(cheek.distance(shp.Polygon(poly)) for poly in lane['polygons_xy'])>.04
    with (PORT/'DoorLandings.csv').open() as f:
        doors=list(csv.DictReader(f))
    assert len(doors)==19 and all(abs(float(r['max_level_gap']))<.001 for r in doors)
    with (PORT/'SwingChecks.csv').open() as f:
        leaves=list(csv.DictReader(f))
    assert len(leaves)==94 and all(float(r[k])>.5 for r in leaves
                                    for k in ('to_stair','to_pack','to_back_link','to_adjacent_shell'))
    print('Three rotated cottages, 14 quay modules, 19 door landings and 94 leaf schedules.')


def baked():
    with TemporaryDirectory(prefix='GalataSite-') as folder:
        scratch=Path(folder)
        # The temporary copy holds regenerated tables and the new page.
        # The baked district is read only.
        for sub in ('SpringLane','Harbour','Woodland','Site'):
            shutil.copytree(BASE/sub,scratch/sub,ignore=shutil.ignore_patterns(
                '*.png','*.svg','Galata.html','Paintings','__pycache__'))
        work=scratch/'Site'
        for name in ('grids','survey','make_plan'):
            subprocess.run([sys.executable,'-B','-X','utf8',name+'.py'],cwd=work,check=True)
        fixed=[*(PORT/'evidence').glob('*'),FARM/'Ground.csv']
        fixed.extend(WOOD/(k+'.csv') for k in ('Coppice','CrossSlopes','GroveTrees',
                                               'RidgeRoad','WoodsGround','WoodsPreserve'))
        # Files created on a different OS may use another newline sequence.
        text=lambda p:p.read_text(encoding='utf-8-sig').rstrip()
        for path in [*fixed,BASE/'Site/Galata.html']:
            assert text(work/path.name)==text(path),path
        audit=read(work/'SiteAudit.json')
        assert audit['SpringLane']['maxHeightDiff_m']<.05
        assert audit['Coppice']['gradeBaked_pct']<9.1
        assert audit['RidgeRoad']['gradeBaked_pct']<15.1
        print('Drawing grids, protected geometry and route plan match the baked city.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baked',action='store_true')
    args=parser.parse_args()
    design()
    if args.baked:
        baked()
