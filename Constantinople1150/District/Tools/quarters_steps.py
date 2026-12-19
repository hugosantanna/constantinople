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


def piece(p, points, d, lo, hi, stairs, polygon):
    levels = points[:,:,2].max(axis=1)
    # Keep treads roughly a palm below the next. A transverse bank instead
    # supports a narrow flagstone shelf whose two edges run at equal height.
    cuts = [lo]
    for i in range(lo+1,hi):
        j = cuts[-1]
        change = abs(levels[i]-levels[j])
        if (stairs and change>=.127) or d[i]-d[j] >= .92:
            if d[hi]-d[i]>.204:
                cuts.append(i)
    cuts.append(hi)
    exposed = points[lo:hi,0,2].mean() > points[lo:hi,1,2].mean()
    treads = []
    previous = None
    for k,(i,j) in enumerate(zip(cuts,cuts[1:])):
        top = levels[i:j+1].max()+.066
        lower = top if stairs else levels[i]+.085
        upper = top if stairs else levels[j]+.085
        # For a bend over a saddle keep the flags above the highest point.
        if not stairs:
            extra = np.max(levels[i:j+1]+.058-np.linspace(lower,upper,j-i+1))
            lower += max(0.,extra)
            upper += max(0.,extra)
        a,b = points[i,:2].copy()
        r,l = points[j,:2].copy()
        skirt = [tuple(v-[0.,0.,.19]) for v in (a,b,l,r)]
        a[2]=b[2]=lower
        l[2]=r[2]=upper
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
            delta = lower-d0[2]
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
