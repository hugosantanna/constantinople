"""Design datums for the new lane east of Hagia Eirene.

The church frame is in metres. West-east follows the nave. Negative Y
heads northeast towards the Bosporus. Locations here are proposals.
"""
import numpy as np
from shore_plan import reference

LEVEL = 2.16
WELL = (64., -161.)
PORTAL = (73.17, -57.8)
END = (94., -261.)


def grade(y):
    return np.clip((-y-69.)/42., 0., 1.)*LEVEL


def datum(x, y):
    # Reference height for the ground-plane survey. The unextended
    # district keeps its original zero datum and all sampled floor Zs.
    upper = np.where((x>27.) & (x<104.), grade(y), 0.)
    from grove_site import walking_reference
    street=np.where((x>100.) & (y<-232.), reference(x, y), upper)
    return walking_reference(x,y,street)
