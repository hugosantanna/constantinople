"""Small exterior construction primitives for the distant city study."""

from math import atan2, cos, degrees, hypot, pi, sin
import numpy as np

from mason import Frame, Piece
from landmark_sites import site
from district_land import ground_z, dry


def frame(key, name, level, yaw=0.):
    x,y = site(key)['centre']
    return Frame(Piece('Landmark_'+name,df=False),x,y,level,yaw)


def levels(p, u, v):
    """Check an actual rotated footprint against the triangulated terrain."""
    u,v = np.broadcast_arrays(u,v)
    x,y = p.x+p.c*u-p.s*v, p.y+p.s*u+p.c*v
    if not np.all(dry(x,y,margin=.65)):
        raise ValueError(f'{p.mesh.name} extends beyond dry ground')
    return (ground_z(x,y)-p.z)/p.k


def footprint(p, w, d, step=3.):
    return levels(p,*np.meshgrid(np.linspace(-w/2,w/2,max(3,int(w/step)+2)),
                                 np.linspace(-d/2,d/2,max(3,int(d/step)+2))))


def terrace(p, w, d, mat='PaleFlags', lift=.18):
    """Seat an elevated precinct into the slope and return its floor frame."""
    z = footprint(p,w,d)
    base, floor = float(z.min())-.5, float(z.max())+lift
    p.box('Rubble',0,0,base,w-.12,d-.12,floor-base-.18,c=.76)
    p.slab(mat,0,0,floor,w,d,.24,c=.87)
    return p.sub(z=floor)


def roof(p, w, d, eaves, rise, mat='Tiles', trim=.28):
    """Four-faced hip with projecting eaves and a tile ridge."""
    if d>w:
        return roof(p.sub(a=90),d,w,eaves,rise,mat,trim)
    a,b = w*.5+trim,d*.5+trim
    r = a-b*.73
    p.box('Cedar',0,0,eaves-.13,2*a,2*b,.17,c=.72)
    edge = [(-a,-b,eaves),(a,-b,eaves),(a,b,eaves),(-a,b,eaves)]
    lo,hi = (-r,0,eaves+rise),(r,0,eaves+rise)
    p.face(mat,[edge[0],edge[1],hi,lo],.88)
    p.face(mat,[edge[1],edge[2],hi],.84)
    p.face(mat,[edge[2],edge[3],lo,hi],.91)
    p.face(mat,[edge[3],edge[0],lo],.89)
    p.beam('RoofClay' if mat=='Tiles' else mat,lo,hi,.17,.19,c=.89)


def dome(p, r, spring, rise, sides=16, cover='Lead', ribs=False):
    """An independent elliptical shell. The crown has no degenerate apex."""
    angles = np.linspace(0,pi/2,7)
    profile = [(rise*sin(t),r*cos(t)) for t in angles]
    p.lathe(cover,0,0,spring,profile,n=sides,c=.92,caps=False)
    if ribs:
        for i in range(0,sides,2):
            f = p.sub(a=360*i/sides)
            for (a,x),(b,y) in zip(profile,profile[1:-1]):
                f.beam(cover,(x,0,spring+a),(y,0,spring+b),.095,.12,c=.65)
    return spring+rise


def aperture(p,x,z,w,h,mat='Glass',trim='Limestone',dark=.47):
    """Arched recessed light on a +Y-facing wall, sill height z."""
    r = w*.5
    y = z+h-r
    shape = [(x-r,z),(x+r,z)] + [(x+r*cos(i*pi/6),y+r*sin(i*pi/6)) for i in range(7)]
    # The reveal and its hood project from the wall at this viewing range.
    p.face(mat,[(a,.053,b) for a,b in reversed(shape)],dark)
    if trim:
        p.arch(trim,x,.061,y,r,.16,min(.18,w*.14),n=7,c=.84)
        p.box(trim,x,.075,z-.11,w+.39,.24,.14,c=.81)


def bays(p, span, count, base, spring, crown, depth=1.1, pillar=.91,
         mat='OldBrick', hood='PaleBrick', n=6):
    """Load-bearing arcade with daylight under the arches."""
    step = span/count
    r = (step-pillar)*.5
    assert r>0 and spring+r<crown and base<spring
    for i in range(count+1):
        x = (i-count*.5)*step
        width = pillar*.5 if i in (0,count) else pillar
        dx = (pillar*.25 if i==0 else -pillar*.25 if i==count else 0.)
        p.box(mat,x+dx,0,base,width,depth,crown-base,c=.85)
        if i==count:
            continue
        p.spandrel(mat,x+.5*step,0,spring,r,depth,crown,n=n,c=.91)
        if hood:
            p.arch(hood,x+.5*step,0,spring,r,depth+.11,.17,n=n,c=.86)
    p.slab('Limestone',0,0,crown+.17,span,depth+.24,.22,c=.82)


def span_frame(p,a,b):
    """Lay a longitudinal frame through the midpoint of an oriented chord."""
    x,y = b[0]-a[0],b[1]-a[1]
    return p.sub(a[0]+x*.5,a[1]+y*.5,0,degrees(atan2(y,x))),hypot(x,y)
