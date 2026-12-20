"""Place worn street surfaces on the triangles of the original relief."""
from collections import defaultdict
from math import cos, radians, sin

import numpy as np
import shapely as shp
from shapely.strtree import STRtree

import district_land as land
import quarters_steps
from stonework import Piece, earcut, local


def subtract(areas, obstacles, earlier=False):
    """Clip each footprint against its actual neighbours, including crossings."""
    groups = defaultdict(list)
    a, b = STRtree(obstacles).query(areas, predicate='intersects')
    for i,j in zip(a,b):
        if not earlier or i > j:
            groups[i].append(j)
    out = areas.copy()
    for i, js in groups.items():
        out[i] = areas[i].difference(shp.union_all(obstacles[sorted(js)]))
    return out


def entries(lots, pieces, records, protected):
    """Extend door wear into the verge only where that house faces a lane.

    Keep the survey's main axis in the street. A spur runs outward from the
    threshold along the local normal, leaving room for an individual step.
    """
    tree = STRtree(pieces)
    plots = STRtree(shp.polygons([q.corners() for q in lots]))
    avoid = STRtree(protected)
    joins = defaultdict(list)
    paths = {}
    for lot in lots:
        if not (lot.levels and lot.near):
            continue
        x,y = door = lot.door()
        angle = radians(lot.yaw)
        c,s = cos(angle),sin(angle)
        def point(u,v):
            return x+u*c-v*s,y+u*s+v*c
        ray = shp.LineString((door,point(0.,8.5)))
        adjacent = tree.query(ray,predicate='intersects')
        if not len(adjacent):
            continue
        edge = shp.Point(door)
        length,i = min((edge.distance(ray.intersection(pieces[j])),j) for j in adjacent)
        start = .929*lot.depth/8.8
        if length < start+.23 or length > 7.:
            continue
        narrow = .51+.18*(lot.seed%13)/12.
        flare = narrow+.23+.34*((lot.seed>>8)%7)/6.
        apron = shp.Polygon([point(-narrow,start),point(narrow,start),
                             point(flare,length+.31),point(-flare,length+.31)])
        if (len(plots.query(apron,predicate='intersects')) or
                len(avoid.query(apron,predicate='intersects')) or
                len(tree.query(apron,predicate='intersects'))!=1 or
                not pieces[i].contains(shp.Point(point(0.,length+.18)))):
            continue
        joins[i].append(apron)
        paths[lot.block,lot.seed] = dict(section=int(i),street=records[i]['street'],
                                         path=(door,point(0.,start),point(0.,length+.18)))
    for i, extensions in joins.items():
        shape = shp.union_all([pieces[i],*extensions])
        if shape.geom_type != 'Polygon':
            raise ValueError('Detached step in street '+str(records[i]['street']))
        pieces[i] = shape
        records[i]['footprint'] = shape.__geo_interface__['coordinates']
    return paths


def survey(roads, lots, barriers):
    # The landmarks team owns the Mese and other category-zero corridors.
    # Keep the secondary routes across the hills and finer domestic streets
    # around the active district. Narrow the wear below the reserved width.
    records = []
    focus = shp.Point(-105., 41.)
    for index,(category,width,points) in enumerate(roads):
        if not category:
            continue
        axis = shp.LineString([local(*p) for p in points])
        if axis.length < 6. or (category == 2 and axis.distance(focus) > 870.):
            continue
        records.append((index,category,width*.788,axis))
    widths = np.array([r[2] for r in records])
    lines = np.array([r[3] for r in records])
    # The study splits a lane at the full half-width of the older street.
    # Return the narrowed wear to the other surface at T junctions.
    areas = shp.buffer(lines,widths*.5,cap_style='square',join_style='bevel')
    # Human wear meanders a little between the buildings. Apply one field
    # to the shared coordinates so meeting edges still meet.
    def soften(xy):
        x,y = xy.T
        u = .082*np.sin(.738*y-.39*x)+.057*np.cos(1.333*x+.823*y)
        v = .064*np.sin(.32*x+.815*y)+.055*np.cos(.965*y-1.45*x)
        return xy+np.column_stack((u,v))
    close = shp.distance(lines,focus)<421.
    areas[close] = shp.transform(shp.segmentize(areas[close],1.278),soften)
    # Check the entire route, including its two edges, against both banks.
    xy = shp.get_coordinates(shp.segmentize(areas,6.))
    wet = xy[~land.dry(*xy.T,3.)]
    if len(wet):
        areas = subtract(areas,shp.get_parts(shp.union_all(shp.buffer(shp.points(wet),8.))))
    avoid = shp.get_parts(shp.union_all(shp.buffer(barriers,1.,quad_segs=4)))
    areas = subtract(areas,avoid)
    envelopes = shp.polygons([q.corners() for q in lots])
    areas = subtract(areas,shp.buffer(envelopes,.21,quad_segs=2))
    areas = subtract(areas,areas,earlier=True)
    parts, ids = shp.get_parts(areas,return_index=True)
    ok = shp.area(parts) > 9.
    pieces, manifest = [], []
    for shape, i in zip(parts[ok],ids[ok]):
        index, category, width, line = records[i]
        paths = [p for p in shp.get_parts(line.intersection(shape.buffer(-.32)))
                 if p.geom_type == 'LineString' and p.length > 3.]
        if not paths:
            continue
        pieces.append(shape)
        manifest.append(dict(street=index,category=category,width=round(width,4),
                             footprint=shape.__geo_interface__['coordinates'],
                             paths=[list(p.coords) for p in paths]))
    paths = entries(lots,pieces,manifest,avoid)
    return np.array(pieces), manifest, paths


def level_cut(points, heights, triangles, street):
    """Split terrain faces where the flat BaseGround emerges above relief."""
    h = np.stack(heights,axis=1)-land.BASE
    change = (h.min(axis=1)<0.) & (h.max(axis=1)>0.)
    ids = np.flatnonzero(change)
    extra, owners = [], []
    if not len(ids):
        return triangles,street
    xyz = np.stack(points,axis=1)
    for i in ids:
        if not np.all(land.street_base(*xyz[i].T)<=0.):
            continue
        upper,lower = [],[]
        for j in range(3):
            a,b = xyz[i,j-1],xyz[i,j]
            u,v = h[i,j-1],h[i,j]
            if u*v<0.:
                split = a+(b-a)*(u/(u-v))
                upper.append(split)
                lower.append(split)
            if v>=0.:
                upper.append(b)
            if v<=0.:
                lower.append(b)
        triangles[i] = shp.Polygon(upper)
        extra.append(shp.Polygon(lower))
        owners.append(street[i])
    if not extra:
        return triangles,street
    return np.r_[triangles,extra],np.r_[street,owners]


def halves(xs,ys,z,areas):
    """Subdivide the reference terrain around roads, leaving the rest alone."""
    x0,y0,x1,y1 = shp.total_bounds(areas)
    ix = np.flatnonzero((xs[1:]>x0)&(xs[:-1]<x1))
    iy = np.flatnonzero((ys[1:]>y0)&(ys[:-1]<y1))
    tree = STRtree(areas)
    for start in range(0,len(iy),88):
        i,j = np.meshgrid(ix,iy[start:start+88])
        i,j = i.ravel(),j.ravel()
        cells = shp.box(xs[i],ys[j],xs[i+1],ys[j+1])
        cell, street = tree.query(cells,predicate='intersects')
        if not len(cell):
            continue
        i,j = i[cell],j[cell]
        a = np.column_stack((xs[i],ys[j]))
        b = np.column_stack((xs[i+1],ys[j]))
        c = np.column_stack((xs[i],ys[j+1]))
        d = np.column_stack((xs[i+1],ys[j+1]))
        heights = z[j,i],z[j,i+1],z[j+1,i],z[j+1,i+1]
        for points,levels in (((a,b,c),heights[:3]),((d,c,b),heights[:0:-1])):
            triangles = shp.polygons(np.stack(points,axis=1))
            faces,owners = level_cut(points,levels,triangles,street)
            pieces = shp.get_parts(shp.intersection(areas[owners],faces))
            yield pieces[shp.area(pieces) > 1.e-6]


def mesh(pieces, lots=()):
    """Each cut polygon is planar. Keep bends and any interior rings."""
    rings, owners = shp.get_rings(pieces,return_index=True)
    sizes = shp.get_num_coordinates(rings)
    bounds = np.cumsum(sizes)
    xy = shp.get_coordinates(rings)
    use = np.ones(len(xy),bool)
    use[bounds-1] = False
    xy = xy[use]
    ends = np.cumsum(sizes-1,dtype='u4')
    first = np.flatnonzero(np.r_[True,owners[1:]!=owners[:-1],True])
    triangles = []
    start = 0
    for i,j in zip(first,first[1:]):
        stop = int(ends[j-1])
        indices = earcut.triangulate_float64(xy[start:stop],ends[i:j]-start)
        triangles.append(indices+start)
        start = stop
    faces = np.concatenate(triangles).reshape(-1,3)
    # Quantise once, before evaluating the height, as in Piece.raw.
    xy = xy.astype('f')
    points = np.column_stack((xy,land.ground_z(*xy.T)+.027))
    a,b,c = points[faces].transpose(1,0,2)
    cross = np.cross(b-a,c-a)
    keep = cross[:,2]>1.e-6
    faces = faces[keep]
    n = np.zeros_like(points)
    for column in faces.T:
        np.add.at(n,column,cross[keep])
    n /= np.maximum(1.e-10,np.linalg.norm(n,axis=1)[:,None])
    # Compact the clipped patches and vary the dust subtly along the slope.
    ids, reverse = np.unique(faces.ravel(),return_inverse=True)
    x,y = xy[ids].T
    dust = .747+.06*np.cos(x*.51+y*.33)+.04*np.sin(x*.187-y*.29)
    colour = np.column_stack((dust*.92,dust,dust*.96,np.ones(len(ids))))*255.
    lane = Piece('QuarterLanes',df=False,cast=False)
    lane.raw('Gravel',points[ids],n[ids],xy[ids]/2.61,reverse.reshape(-1,3),colour)
    from district_surfaces import lanes
    lanes(lane,points,faces,lots)
    lane.save()
    steep = (cross[:,2]>.02)&(np.hypot(cross[:,0],cross[:,1])>.30*cross[:,2])
    return ((a+b+c)/3.)[steep,:2]


def build(roads, lots, barriers):
    footprints, records, paths = survey(roads,lots,barriers)
    parts = []
    for grid in (land.peninsula_grid,land.northern_grid,land.eastern_grid):
        x,y,z = grid()
        parts.extend(halves(x,y,z,footprints))
    steep = mesh(np.concatenate(parts),lots)
    quarters_steps.build(footprints,records,steep)
    return records, paths
