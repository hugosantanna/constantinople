"""Stone flights and retained footways across steep patches of the relief.

The surface gradient can be transverse to the road. Measure both components
before choosing a tread. The gravel below the work remains as the substrate.
Both surfaces are visual only.
"""
import numpy as np
import shapely as shp
from shapely.strtree import STRtree

import district_land as land
from mason import Frame, Piece


def stations(line, width, polygon):
    # Nominal width allows wear to remain visible on either shoulder.
    d = np.linspace(0.,line.length,max(3,int(np.ceil(line.length/.081))+1))
    xy = shp.get_coordinates(shp.line_interpolate_point(line,d))
    # A centred bearing rounds a kink without pinching the inner tread.
    i = np.arange(len(d))
    tangent = xy[np.minimum(i+11,len(d)-1)]-xy[np.maximum(i-11,0)]
    n = tangent[:,::-1]*[-1.,1.]
    n /= np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None])
    n *= min(1.44,.358*width)
    all_xy = np.stack((xy+n,xy-n,xy),axis=1)
    h = land.ground_z(*all_xy.transpose(2,0,1))
    points = np.concatenate((all_xy,h[:,:,None]),axis=2)
    fits = np.all(shp.contains(polygon,shp.points(all_xy)),axis=1)
    return d,points,fits


def kerb(p, quad, side, height):
    """Short coping stones inside one edge, with an open joint at each end."""
    left,right,r,l = np.asarray(quad)
    if side:
        left,right,r,l = r,l,left,right
    def span(a,b):
        direction = (b-a)/np.linalg.norm(b-a)
        return a+.019*direction,a+.193*direction
    a,b = span(left,right)
    d,c = span(l,r)
    a,b,c,d = (a+.034*(d-a),b+.034*(c-b),c+.034*(b-c),d+.034*(a-d))
    edge = np.array([a,b,c,d])
    cap = edge+[0.,0.,height]
    p.face('Limestone',cap,.746)
    for i in range(4):
        p.face('Blocks',[edge[i-1],edge[i],cap[i],cap[i-1]],.699)


def vertical(p,a,b,c,d,material):
    p.face(material,[a,b,c,d],.807)


def contour(points,d,lo,hi,polygon):
    """Turn an end riser towards a real contour, preserving the centre line."""
    result = points.copy()
    section = result[lo:hi+1]
    centres = section[:,2,:2]
    n = section[:,0,:2]-centres
    tangent = n[:,::-1]*[1.,-1.]
    # Search both banks at the two ends. A flight crossing a diagonal
    # hillside often needs oblique risers to meet the lane without a lip.
    angles = np.linspace(-1.,1.,101)
    use = []
    for i in (0,-1):
        orient = np.cos(angles)[:,None]*n[i]+np.sin(angles)[:,None]*tangent[i]
        xy = centres[i]+orient[:,None,:]*np.array([1.,-1.])[None,:,None]
        z = land.ground_z(*xy.transpose(2,0,1))
        miss = abs(z-section[i,2,2]).max(axis=1)
        within = np.all(shp.contains(polygon,shp.points(xy)),axis=1)
        score = miss+abs(angles)*.009+10.*(~within)
        use.append(angles[score.argmin()])
    frac = (d[lo:hi+1]-d[lo])/(d[hi]-d[lo])
    theta = ((1.-frac)*use[0]+frac*use[1])[:,None]
    shift = n*np.cos(theta)+tangent*np.sin(theta)
    section[:,0,:2] = centres+shift
    section[:,1,:2] = centres-shift
    section[:,:2,2] = land.ground_z(*section[:,:2,:2].transpose(2,0,1))
    return result


def piece(p, points, d, lo, hi, stairs, polygon):
    if stairs:
        points = contour(points,d,lo,hi,polygon)
    levels = points[:,:,2].max(axis=1)
    # Start at the lower foot of a flight so the transition to the gravel
    # is a short riser at both ends, regardless of the road's direction.
    first,last,step = (hi,lo,-1) if levels[hi]<levels[lo] else (lo,hi,1)
    cuts = [first]
    for i in range(first+step,last,step):
        j = cuts[-1]
        change = abs(levels[i]-levels[j])
        target = .096 if j==first else .127
        if (stairs and change>=target) or abs(d[i]-d[j]) >= (.92 if stairs else .47):
            if abs(d[last]-d[i])>.204:
                cuts.append(i)
    cuts.append(last)
    cuts.sort()
    exposed = points[lo:hi,0,2].mean() > points[lo:hi,1,2].mean()
    treads = []
    previous = None
    def bank(i):
        # Retain a flat section across the bank and ease both edges into
        # the transverse grade of the existing path over the last few flags.
        t = min(1.,min(d[i]-d[lo],d[hi]-d[i])/4.2)
        blend = t*t*(3.-2.*t)
        z = points[i,:2,2]*(1.-blend)+levels[i]*blend
        return z+.084+max(0.,points[i,2,2]-z.mean())
    for k,(i,j) in enumerate(zip(cuts,cuts[1:])):
        top = levels[i:j+1].max()+.058
        a,b = points[i,:2].copy()
        r,l = points[j,:2].copy()
        skirt = [tuple(v-[0.,0.,.19]) for v in (a,b,l,r)]
        a[2],b[2] = (top,top) if stairs else bank(i)
        r[2],l[2] = (top,top) if stairs else bank(j)
        quad = [tuple(v) for v in (a,b,l,r)]
        shape = shp.Polygon([(x,y) for x,y,z in quad])
        if not shape.is_valid or not polygon.contains(shape):
            # A very sharp turn can clip the verge. Leave that one bay in
            # gravel and terminate the two flights with a vertical return.
            if previous:
                c,d0 = previous
                vertical(p,skirt[1],skirt[0],d0,c,'Blocks')
            previous = None
            continue
        p.face('Steps' if stairs else 'Flags',quad,.77+.044*((k*11)%5))
        kerb(p,quad,exposed,.131 if stairs else .194)
        if stairs:
            kerb(p,quad,not exposed,.107)
        a,b,l,r = quad
        vertical(p,skirt[1],skirt[2],l,b,'Blocks')
        vertical(p,skirt[3],skirt[0],a,r,'Blocks')
        if previous is None:
            vertical(p,skirt[0],skirt[1],b,a,'Blocks')
        else:
            c,d0 = previous
            delta = a[2]-d0[2]
            if delta>.0001:
                vertical(p,d0,c,b,a,'Bedrock')
            elif delta<-.0001:
                vertical(p,b,a,d0,c,'Bedrock')
        previous = (l,r)
        treads.append(quad)
    if previous:
        vertical(p,skirt[2],skirt[3],r,l,'Blocks')
    if not treads:
        return None
    return dict(kind='flight' if stairs else 'shelf',treads=treads)


def build(areas, streets, steep):
    if not len(steep):
        return
    index = STRtree(areas).nearest(shp.points(steep))
    p = Frame(Piece('QuarterSteps',df=False))
    for i in sorted(set(index)):
        shape = areas[i]
        shp.prepare(shape)
        route = streets[i]
        danger = shp.points(steep[index==i])
        for coords in route['paths']:
            line = shp.LineString(coords)
            if line.length<2.:
                continue
            d,pts,fits = stations(line,route['width'],shape)
            nearest = shp.line_locate_point(line,danger)
            offsets = np.abs(d[:,None]-nearest[None,:]).min(axis=1)
            runs = np.flatnonzero(np.diff(np.r_[False,fits & (offsets<3.),False])).reshape(-1,2)
            for lo,end in runs:
                hi = end-1
                if d[hi]-d[lo]<1.6:
                    continue
                slope = np.diff(pts[lo:end,2,2])/np.diff(d[lo:end])
                flight = np.percentile(abs(slope),72)>.196
                work = piece(p,pts,d,lo,hi,flight,shape)
                if work:
                    route.setdefault('stone',[]).append(work)
    if p.mesh.P:
        p.mesh.save()
