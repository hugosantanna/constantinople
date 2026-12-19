"""Place worn street surfaces on the triangles of the original relief."""
from collections import defaultdict

import numpy as np
import shapely as shp
from shapely.strtree import STRtree

import district_land as land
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
    areas = shp.buffer(lines,widths*.5,cap_style='flat',join_style='bevel')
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
    return np.array(pieces), manifest


def halves(xs,ys,areas):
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
        for points in ((a,b,c),(d,c,b)):
            triangles = shp.polygons(np.stack(points,axis=1))
            pieces = shp.get_parts(shp.intersection(areas[street],triangles))
            yield pieces[shp.area(pieces) > 1.e-6]


def mesh(pieces):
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
    lane.save()


def build(roads, lots, barriers):
    footprints, records = survey(roads,lots,barriers)
    parts = []
    for grid in (land.peninsula_grid,land.northern_grid,land.eastern_grid):
        x,y,_ = grid()
        parts.extend(halves(x,y,footprints))
    mesh(np.concatenate(parts))
    return records
