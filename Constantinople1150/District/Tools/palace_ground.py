"""Daphne stairwells. Grade E passages in the First Hill campaign only."""
from mason import Frame

# World metres, (x0,y0,x1,y1). Shafts descend toward -X, then -Y.
WELLS = ((-20.4, 351.3, -4., 354.5), (-53.6, 325.6, -50.4, 342.))


def excavate(v, f, opening):
    """Clip the shared walking and visual surface beneath the masonry lips."""
    for x0,y0,x1,y1 in WELLS:
        centre = Frame(None,(x0+x1)/2,(y0+y1)/2,0.)
        depth = (y1-y0)/2
        v,f = opening(v,f,centre,(x1-x0)/2,depth,depth,6.,1.)
    return v,f
