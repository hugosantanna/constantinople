"""Offline checks of the planted slope after a campaign bake. Reads only."""
import json
from math import cos, radians, sin
from pathlib import Path
import sys
import numpy as np
import shapely as shp
from shapely.geometry import LineString

import district_land as land
import east_westwood as wood
import stonework as sw
from east_westwood_crowns import STOCK
from east_westwood_vines import PICKING, PLOTS
from sight import read_mesh


def check(world,read):
    """Check the baked transforms and proxy triangles, including sloped rows."""
    trees={(wood.TREES[k][0],x,y) for k,x,y,_ in wood.STANDS}
    actors=world['actors']
    registered={(r[0],*r[1:8]):r[8] for r in actors}
    clear=wood.SITE.difference(wood.KEEP)
    shp.prepare(clear)
    seen=set()
    skirts=0
    body=[]
    overhead=[]
    approach=LineString(PICKING)
    shoots=0
    matched=0
    covers={'FH_Westwood'+kind+'Spray':key for key,(kind,_,_) in STOCK.items()}
    cache={}
    for r in actors:
        name,x,y,z,yaw,u,v,h,limit,_,_=r
        if name in covers:
            key=covers[name]
            if key.endswith('Leaves'):
                assert registered[(key,*r[1:8])]<=64.
                key=key.replace('Leaves','Bark')
            assert registered[(key,*r[1:8])]==limit
            matched+=1
            continue
        tree=(name,x,y) in trees
        vine=name.startswith('FH_GeorgeVine') and wood.SITE.contains(shp.Point(x,y))
        if not (tree or vine or name.startswith('FH_Westwood')):continue
        # This one surface deliberately ties into the shoulder of the road.
        if name=='FH_WestwoodAisle':continue
        if name not in cache:cache[name]=read(name)
        vertices,faces=cache[name]
        a=radians(yaw)
        matrix=np.array([[u*cos(a),u*sin(a),0.],[-v*sin(a),v*cos(a),0.],[0.,0.,h]])
        xyz=vertices['pos']@matrix+(x,y,z)
        inside=shp.contains_xy(clear,xyz[:,0],xyz[:,1])
        assert inside.all(),(name,xyz[~inside][0])
        if tree:
            assert z<float(land.ground_z(x,y)),(name,x,y,'root above grade')
            seen.add((name,x,y))
        if vine:shoots+=1
        if name.startswith((wood.MEADOW,wood.BRUSH)):skirts+=1
        if not world['meshes'][name]['collision']:continue
        local=xyz[:,2]-land.ground_z(xyz[:,0],xyz[:,1])
        lows=local[faces[:,:3]].min(1)
        # Vertical sides can contain an edge with zero horizontal length.
        # Omit those degenerate projections before measuring the outlines.
        shape=xyz[faces[:,[0,1,2,0]],:2]
        for i in range(3):
            edge=shape[:,i:i+2]
            use=np.linalg.norm(edge[:,1]-edge[:,0],axis=1)>1.e-6
            body.extend(edge[use&(lows<2.44)])
            upper=use&(lows>=2.44)
            if upper.any():
                close=shp.distance(shp.linestrings(edge[upper]),approach)<.51
                overhead.extend(lows[upper][close])
    assert seen==trees,trees-seen
    assert shoots==sum(4*n for _,_,_,n in PLOTS),shoots
    assert skirts>0 and matched>0 and overhead
    edges=shp.multilinestrings(np.array(body))
    distances={
        'fiveWays':min(LineString(path).distance(edges) for path in wood.ROADS),
        'wallWalk':wood.SHADE_WALK.distance(edges),
        'picking':approach.distance(edges),
        'aisle':LineString(PICKING[:-1]).distance(edges),
        'headroom':min(overhead)}
    for key,required in (('fiveWays',3.15),('wallWalk',1.5),('picking',.7),
                         ('aisle',1.5),('headroom',2.5)):
        assert distances[key]>=required,(key,distances[key])
    return dict(trees=len(seen),vinePlants=shoots,grassAndThorn=skirts,fittedCrowns=matched,
                clearanceMetres={k:round(v,3) for k,v in distances.items()})


def run(scene):
    world=json.loads((scene/'world.json').read_bytes())
    def load(name):
        return read_mesh(name,scene if (scene/(name+'.regia')).exists() else sw.DATA)
    return check(world,load)


if __name__=='__main__':
    folder=Path(sys.argv[1]) if len(sys.argv)>1 else sw.OUT/'Campaign'/'Scene'
    print(json.dumps(run(folder),indent=2))
