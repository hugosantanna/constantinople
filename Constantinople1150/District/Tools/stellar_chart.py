"""Place the measured stars on two area-preserving hemisphere charts.

Leave a narrow border around both limbs and plot sources twice across
their join. The shader samples at most one chart in any direction.
"""
from math import sqrt

import numpy as np
from sky_atlas import HEMISPHERE, RADIUS


def positions(stars):
    for x,y,z,mag,bv in stars:
        # Compress the brightness range so naked-eye figures survive the
        # moving camera and city lights. The bright cores are slightly wider.
        brightness = min(1., .84*10**(-.193*mag))
        heat = min(1.,max(0., (bv+.28)/1.96))
        chroma = np.interp(heat,[0.,.42,1.],[.639,1.,1.]), \
                 np.interp(heat,[0.,.42,1.],[.779,.959,.606]), \
                 np.interp(heat,[0.,.42,1.],[1.,.887,.358])
        rgb = np.array(chroma)*brightness
        width = .00114+.00081*brightness
        for side in (1,-1):
            # Invert q.xy = dir.xy / sqrt(1 + abs(dir.z)). At the equator
            # continue far enough past the circle to include the whole star.
            if side*z < -.014:
                continue
            centre = HEMISPHERE*(.5 if side==1 else 1.5)
            step = RADIUS/sqrt(1.+side*z)
            yield (x,y,z), centre+x*step, HEMISPHERE*.5+y*step, centre, width, rgb


def chart(stars):
    field = np.zeros((HEMISPHERE,2*HEMISPHERE,3),dtype='u1')
    for (x,y,z),u,v,centre,width,rgb in positions(stars):
        side = 1 if centre<HEMISPHERE else -1
        i,j = round(u),round(v)
        r = 12
        a = (np.arange(i-r,i+r)+.5-centre)[None,:]/RADIUS
        b = (np.arange(j-r,j+r)+.5-HEMISPHERE*.5)[:,None]/RADIUS
        w = 1.-a*a-b*b
        cosine = (a*x+b*y)*np.sqrt(1.+w)+side*w*z
        d2 = np.maximum(0.,2.-2.*cosine)
        core = np.exp(-.5*d2/width**2)
        skirt = .067*np.exp(-.092*d2/width**2)
        base = field[j-r:j+r,i-r:i+r]
        total = base + (255.*(core+skirt))[:,:,None]*rgb
        base[:] = np.rint(np.minimum(255.,total))
    return field
