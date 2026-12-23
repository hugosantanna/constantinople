"""A numerical near-side painting for Living Sky, north at the top.

The albedo uses a projected sphere, overlapping dark plains, impact blankets,
rays and much smaller terraced floors. No photographic or game assets.
The array is a linear mask. Lighting and the terminator live in the shader.
"""
from math import cos, sin, radians, sqrt

import cv2
import numpy as np
from sky_atlas import SIZE

SEED = 11500908

# Approximate placement for the large dark plains in the visible hemisphere.
# Centre longitude/latitude, sketch radii in the tangent plane and darkness.
PLAINS = (
    (-39, 17, .410, .388, .246), (-60, 26, .289, .337, .262),
    (-52, -6, .260, .206, .243), (-61, -21, .100, .196, .188),
    (-16, 33, .345, .331, .291), (-33, 45, .126, .101, .263),
    (-19, 55, .329, .070, .163), (14, 57, .335, .056, .144),
    (4, 47, .121, .070, .144), (4, 16, .115, .117, .194),
    (18, 28, .223, .204, .296), (32, 9, .252, .213, .306),
    (58, 17, .188, .124, .328), (50, -4, .208, .226, .273),
    (35, -15, .116, .110, .249), (66, -24, .148, .143, .186),
    (-17, -21, .222, .207, .275), (-39, -24, .146, .139, .302),
    (-14, -8, .153, .134, .164), (-5, 4, .148, .079, .227),
    (-32, -7, .104, .073, .202), (68, 34, .144, .114, .173),
    (82, 10, .244, .137, .164),
)

# Prominent bright ejecta. The long, broken southern fan and the shorter
# northern rays stay readable when the moon is only a few dozen pixels wide.
IMPACTS = ((-11., -43., .025, .74, .30), (-20., 10., .027, .398, .245),
           (-47., 24., .012, .23, .195), (47., -9., .014, .208, .169),
           (31., 44., .014, .232, .172), (-8., -9., .011, .130, .13))


def centre(longitude, latitude):
    lon, lat = radians(longitude), radians(latitude)
    return cos(lat)*sin(lon), sin(lat), cos(lat)*cos(lon)


def saturate(a):
    return np.clip(a, 0., 1.)


def make_fields():
    # Six octave families in physical lunar coordinates. The last octave
    # has two source texels per cell. Use the same grids for every strip.
    rng = np.random.default_rng(SEED)
    def grids(first, last):
        return tuple(rng.standard_normal(((1 << n)+4,)*2, dtype='f')
                     for n in range(first, last+1))
    return grids(3, 11), grids(4, 9), grids(4, 9)


def fractal(grids, u, v, gain):
    out = np.zeros_like(u, dtype='f')
    weight = 1.
    for grid in grids:
        k = .5*(len(grid)-4)
        out += weight*cv2.remap(grid, (u+1)*k+1, (v+1)*k+1, cv2.INTER_CUBIC,
                                borderMode=cv2.BORDER_REFLECT_101)
        weight *= gain
    return out


def bedrock(x,y,grids):
    # Foreshorten the margins. The irregular shorelines mix several scales
    # of displacement with gradual variations in elevation and colour.
    z = np.sqrt(saturate(1.-x*x-y*y))
    x0, y0 = x-.118*z, y+.079*z
    rough = fractal(grids[0], x0, y0, .86)
    a = fractal(grids[1], x0, y0, .78)
    b = fractal(grids[2], x0, y0, .72)
    u = x+.017*a+.005*rough
    v = y+.015*b-.005*rough
    dark = np.zeros_like(x)
    for lon,lat,rx,ry,tone in PLAINS:
        cx,cy,cz = centre(lon,lat)
        # Compress radial distances towards the limb.
        dx,dy = u-cx, v-cy
        metric = (dx/rx)**2+(dy/ry)**2
        metric += ((dx*cx+dy*cy)/max(.021,cz*sqrt(rx*ry)))**2
        sea = saturate(2.27-metric*1.92)
        dark = np.maximum(dark,tone*sea*(.965+.035*sea))
    high = saturate(1.-3.12*dark)
    surface = .613 + (.016+.019*high)*rough + .014*a + .008*b - dark
    surface += .042*high*high + .026*np.maximum(0.,1.-np.abs(rough-.4))*high
    # Rays radiate from a few young craters and break up over the relief.
    for lon,lat,r,extent,intensity in IMPACTS:
        cx,cy,cz = centre(lon,lat)
        dx,dy = x-cx, y-cy
        distance = np.sqrt(dx*dx+dy*dy+(z-cz)**2)
        az = np.arctan2(dy,dx)
        # Integer harmonics keep both sides of atan2 continuous.
        phase = az+.009*a+.004*rough
        filaments = saturate(.51*np.cos(phase*16.)+.34*np.sin(phase*38.+.5)
                              +.33*np.sin(phase*67.+.87*lon)+.23*np.sin(phase*132.))
        tail = saturate(1.-distance/extent)
        spread = .086*tail**3 + intensity*tail*filaments**2
        surface += spread*saturate(.81+rough*.21+b*.113)
        surface += .22*np.exp(-.33*(distance/r)**2)
    return surface


def impact(a, cx, cy, r, strength, peak):
    """Projected rims, eroded terraces, and central peaks at native scale."""
    side = SIZE*.5
    u,v = (1.+cx)*side, (1.-cy)*side
    w = r*side
    n = int(w*1.61)+2
    x0,x1 = max(0,int(u)-n),min(SIZE,int(u)+n+1)
    y0,y1 = max(0,int(v)-n),min(SIZE,int(v)+n+1)
    dx = ((np.arange(x0,x1,dtype='f')+.5-u)/w)[None,:]
    dy = ((v-np.arange(y0,y1,dtype='f')-.5)/w)[:,None]
    # Impact rings go elliptical toward the limb.
    rho = np.sqrt(dx*dx+dy*dy+(cx*dx+cy*dy)**2/max(.032,1.-cx*cx-cy*cy))
    lip = np.exp(-54.*(rho-1.)**2)
    floor = saturate(1.36-1.52*rho*rho)
    out = lip*(.87-.31*dy+.23*dx)-floor*.54
    if w>7.:
        out += .23*np.exp(-72.*(rho-.683)**2)
        out += peak*np.exp(-29.*rho*rho)
    a[y0:y1,x0:x1] += strength*out


def landscape(strip=80):
    """Reproducible 4K linear grey. Evaluate the noise fields in small strips."""
    if strip<1:
        raise ValueError('positive band height required')
    rng = np.random.default_rng(SEED+1)
    raw = np.empty((SIZE,SIZE),dtype='f')
    grids = make_fields()
    coord = (np.arange(SIZE,dtype='f')+.5)*(2./SIZE)-1.
    for i in range(0,SIZE,strip):
        x,y = np.meshgrid(coord,-coord[i:i+strip])
        field = bedrock(x,y,grids)
        field += rng.standard_normal(field.shape,dtype='f')*.009
        raw[i:i+strip] = field
    del grids
    # Heavily cratered highlands, quieter dark plains. Separate streams
    # make the population independent of the chosen strip length.
    rng = np.random.default_rng(SEED+2)
    for size,count in ((.034,80),(.013,720),(.0054,3900),(.0021,17200)):
        for x,y,u,p,t in rng.random((count,5)):
            cx,cy = float(2*x-1),float(2*y-1)
            if cx*cx+cy*cy>.9999:
                continue
            terrain = float(raw[int((1-y)*SIZE),int(x*SIZE)])
            if terrain<.488 and p<.79:
                continue
            impact(raw,cx,cy,size*(.31+float(u)*.69),.058+.151*float(p),float(t)*.72)
    for lon,lat,r,*_ in IMPACTS:
        x,y,_ = centre(lon,lat)
        impact(raw,x,y,r,.295,.74)
    # Keep a four-texel bleed around the disk for bilinear filtering.
    out = np.empty((SIZE,SIZE),dtype=np.uint8)
    for i in range(0,SIZE,strip):
        rows = coord[i:i+strip,None]
        layer = np.rint(saturate(raw[i:i+strip])*255.)
        layer[coord[None,:]**2+rows**2>1.004**2]=0
        out[i:i+strip]=layer
    return out
