"""Sky index for analytical stars. No painted points or texture-sized halos.

The top half indexes equal-area cells on the two hemispheres. Each cell
points into the records in the bottom half. A bright double or a cluster
keeps every member. Overlap makes both cell boundaries and the equator
invisible as the sky turns. Each encoded direction has 16 bits per axis.
"""
from collections import defaultdict
from math import floor, sqrt

import numpy as np
from sky_atlas import HEMISPHERE, RADIUS


def positions(stars):
    for x,y,z,mag,bv in stars:
        # A guard band wider than the largest projected point spread keeps
        # the same world-space light available to pixels in adjacent cells.
        for side in (1,-1):
            if side*z < -.025:
                continue
            centre=HEMISPHERE*(.5 if side==1 else 1.5)
            step=RADIUS/sqrt(1.+side*z)
            yield (x,y,z),centre+x*step,HEMISPHERE*.5+y*step,centre,mag,bv


def chart(stars):
    width=2*HEMISPHERE
    cells=defaultdict(list)
    pad=.020*RADIUS
    for xyz,u,v,centre,mag,bv in positions(stars):
        direction=np.rint((np.array(xyz)+1.)*32767.5).astype(int)
        # Preserve a range of luminance while keeping dim members visible.
        flux=round(255.*min(1.,.78*10**(-.241*mag)))
        tint=round(255.*max(.004,min(1.,(bv+.28)/1.96)))
        high=(*(direction>>8),flux)
        low=(*(direction&255),tint)
        for i in range(floor(u-pad),floor(u+pad)+1):
            for j in range(floor(v-pad),floor(v+pad)+1):
                assert 0<=i<width and 0<=j<HEMISPHERE
                cells[i,j].append((high,low))
    table=np.zeros((width,width,4),'u1')
    table[:,:,3]=255
    x,y=0,HEMISPHERE
    for (i,j),items in sorted(cells.items()):
        assert len(items)<=5
        if x+2*len(items)>width:
            x,y=0,y+1
        assert y<width
        table[j,i,:3]=x,y,len(items)
        for high,low in items:
            table[y,x]=high
            table[y,x+1]=low
            x+=2
    return table
