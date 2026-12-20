"""Residential quarters after existing plots, landmarks and palace works.

The published mesh transforms, roof lines and thresholds share one source.
Survey output is for independent checks and future playable blocks. Nothing
in this stage creates a collision mesh, route for residents or spawn point.
"""
from collections import Counter
import json

import district_land as land
from mason import Frame
import quarters_models as models
import quarters_furnish as furnish
import quarters_plan as planner
import quarters_roads as lanes
from stonework import OUT, chunks, inspection, mesh_records, place, stop, writebytes


def flight(streets):
    import shapely as shp
    from shapely.ops import nearest_points

    road = shp.union_all([shp.LineString(path) for r in streets for path in r['paths']])

    def view(name,x,y,height,pitch,yaw,lens=82.):
        return stop(name,x,y,round(height-1.699,4),pitch,yaw,1.9,True)+[lens]

    def low(name,x,y,rise,pitch,yaw,lens=82.):
        if rise<3. or name=='WestOfCourse':
            # A later reserve may trim or remove a previous camera bay.
            xy = shp.Point(x,y)
            if road.distance(xy)>.49:
                x,y = nearest_points(xy,road)[1].coords[0]
        return view(name,x,y,float(land.ground_z(x,y))+rise,pitch,yaw,lens)

    views = [
        view('WestRoof',-108.69,139.57,64.35,-21.,-146.,78.),
        view('SouthGap',17.93,114.82,67.91,-14.,101.),
        view('Backs',-133.,-74.,29.5,-24.,-131.,73.),
        low('CisternLane',-254.3,-6.2,1.96,6.,-28.),
        low('Counter',-221.27,-38.91,1.65,-2.,75.,42.),
        low('Arbour',-240.7,-19.48,1.7,-3.,51.,77.),
        low('Joinery',-197.25,-62.86,1.96,9.,158.,81.),
        low('StreetBend',-270.15,17.98,2.06,5.,-146.),
        low('Hips',-231.,-5.,14.53,-18.,-103.,71.),
        view('IreneWest',-219.,-209.,59.,-18.,12.,71.),
        view('EasternHill',357.,-696.,74.,-16.,168.,69.),
        view('Terraces',330.,418.,62.,-22.,-143.,75.),
        low('WestOfCourse',-268.76,393.67,6.57,-3.,160.6,69.),
        view('SecondHill',-837.,329.,157.,-22.,-111.,68.),
        view('Orchards',-3703.,-158.,183.,-16.,-132.,63.),
        view('Peninsula',-2497.,2441.,609.,-20.,-48.,68.),
    ]
    inspection('QuarterFlight',views)
    return views


def describe(lot, actor):
    # Reuse the actual rounded actor transform sent to Unreal. A stable
    # source seed survives any later exclusion of unrelated parcels.
    name,x,y,z,yaw,sx,sy,_ = actor[:8]
    frame = Frame(None,x,y,z,yaw)

    def point(u,v,h=0.):
        return [round(w,5) for w in frame.pt(u*sx,v*sy,h)]

    def rect(a,b):
        return [point(u,v)[:2] for u,v in ((-a,-b),(a,-b),(a,b),(-a,b))]

    item = dict(block=lot.block,seed=lot.seed,zone=lot.zone,model=name,
                pose=actor[1:8],levels=lot.levels,envelope=rect(5.25,4.4))
    if lot.levels:
        k = lot.seed % 8
        base,wash,pan,form,eaves,ridge = models.style(lot.levels,k)
        base,wash=models.local.wall(lot,base,wash)
        item.update(footprint=rect(4.5,3.5),door=point(planner.DOORS[k],3.5),
                    facing=point(planner.DOORS[k],5.1)[:2],roof=form,
                    eaves=[point(*p) for p in eaves],ridge=[point(*p) for p in ridge],
                    finishes=[base,wash if lot.levels>1 else base,pan])
    return item


def build():
    lots,stats,roads,barriers,blocks = planner.plan(chunks,mesh_records,with_blocks=True)
    start = len(chunks)
    survey = []
    for q in lots:
        key = models.identifier(q)
        if key not in mesh_records:
            models.create(q)
        scale = (q.width/10.5,q.depth/8.8,1.)
        place(key,(q.x,q.y,q.z),q.yaw,scale)
        survey.append(describe(q,chunks[-1]))
        if q.levels and q.near:
            place('QuarterJoinery'+models.suffix(q),(q.x,q.y,q.z),q.yaw,scale,limit=130.)
    streets,paths = lanes.build(roads,lots,barriers)
    for row in survey:
        key = row['block'],row['seed']
        if key in paths:
            row['access'] = paths[key]
    views = flight(streets)
    upright = [*barriers,planner.foreground(planner.sites.local)]
    furniture = furnish.build(lots,blocks,streets,survey,upright,views)
    count = Counter(r[0] for r in chunks[start:])
    stats.update(homes=sum(q.levels>0 for q in lots),
                 closeHomes=sum(q.levels>0 and q.near for q in lots),
                 gardens=sum(q.levels==0 for q in lots),streetSections=len(streets),
                 entries=len(paths),instances=sum(count.values()),models=len(count),
                 furnishings=len(furniture),
                 flights=sum(work['kind']=='flight' for r in streets for work in r.get('stone',[])),
                 shelves=sum(work['kind']=='shelf' for r in streets for work in r.get('stone',[])),
                 placedTriangles=sum(mesh_records[k]['triangles']*n for k,n in count.items()))
    from quarter_identity import build as motifs
    accents=motifs(lots,blocks,streets,survey,upright,views,furniture)
    stats['accents']=len(accents)
    data = dict(metres='church',collision=False,stats=stats,lots=survey,streets=streets,
                furnishings=furniture)
    writebytes(OUT/'Quarters.json',json.dumps(data,separators=(',',':')).encode('utf8'))
    print('Residential quarters',stats,flush=True)
