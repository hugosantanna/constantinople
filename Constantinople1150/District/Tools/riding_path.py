"""Two mounted courses in the original First Hill coordinate system.

Numbers in this file are metres. Carry the control points and elevations
from the baked scene into the level. The game samples the actual pavement
for the feet, including short kerb transitions near the ramp.
"""
from math import hypot
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from campaign_walk import LAP
from coastwalk import at
from landmark_arena import LEVEL
import monastery_site as abbey
from shore_plan import ROAD

MOUNT=6.02
SPACING=.21


def approach(world):
    pier=[at(*p) for p in [('Pier',19.84,41.54),('Mount',20.3,33.8),('Jetty',20.4,25.386),
          ('Dock',6.777,23.866),('Foot',6.777,20.834),('Ramp',6.777,8.883),
          ('Top',0.,5.991),('Postern',0.,0.,.024),('Court',0.,-9.343)]]
    pier.extend(('Road%02d'%i,x,y,z-.012) for i,(x,y,z) in enumerate(reversed(ROAD[8:])))
    bay=abbey.quay_bay()
    a,b=ROAD[7:9]
    corner=4.15
    slope=(b[2]-a[2])/(b[0]-a[0])
    # Turn *across* the carriageway, rounding the uphill rail before the
    # diagonal causeway. Following the walking route makes a hairpin here.
    pier.append(('Fork',*bay.pt(0.,corner,-slope*bay.s*corner)))
    landing=world['monastery']['lane']['landing']
    pier.extend(('Ramp%02d'%i,*v) for i,v in enumerate(landing[2:]))
    pier.extend((k,*abbey.point(x,y)) for k,x,y in [
        ('TopRamp',-112.,112.2),('Front',-102.,111.9),('House',-102.,103.66)])
    return pier


def arena():
    # Stop short of the northern arch. The existing walking survey goes
    # on through the opening, where a rider would have to duck.
    end=next(i for i,row in enumerate(LAP) if row[0]=='GateLane')
    assert LAP[end+1][0]=='ThroughArch' and LAP[0][0]=='WestTrack'
    return [(key,x,y,LEVEL) for key,x,y in LAP[:end+1]]


def sample(marks,cut,limit,step=SPACING):
    points=np.array([item[1:] for item in marks])
    chain=[points[:1]]
    t=np.linspace(0.,1.,73)[:,None]
    for a,b,c in zip(points,points[1:],points[2:]):
        left,right=np.linalg.norm(b-a),np.linalg.norm(c-b)
        radius=min(limit,left*cut,right*cut)
        start=b+(a-b)*(radius/left)
        end=b+(c-b)*(radius/right)
        chain.append((1.-t)**2*start+2.*t*(1.-t)*b+t*t*end)
    line=np.vstack([*chain,points[-1:]])
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(line[:,:2],axis=0),axis=1))]
    assert np.all(np.diff(arc)>0.)
    dist=np.linspace(0.,arc[-1],int(np.ceil(arc[-1]/step))+1)
    return np.stack([np.interp(dist,arc,col) for col in line.T],axis=1)


# Arc from pier, offset to traveller's left (metres). Leave the middle
# of the road to the wine carrier. Use the clear side of the handcart at
# the postern and finish beside the bakery, off the through traffic line.
LANE=(
    (0.,0.),(2.,-.12),(4.9,-.46),(8.,-.47),(11.4,-.4),(15.,-.05),(18.,0.),(39.,0.),
    (48.,-.81),(54.,-.97),(57.4,-.854),(63.,-1.51),(116.,-1.58),(161.,-1.54),
    (188.,-2.077),(192.,-1.83),(196.,-.89),(199.,-.93),(202.,-1.035),(226.,-1.35),
    (231.,-1.35),(234.,-1.17),(237.2,-.22),(239.,-.23),(242.,.279),(245.,1.23),
    (248.,1.38),(251.,1.38))


def riding_lane(path):
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(path[:,:2],axis=0),axis=1))]
    ahead=np.gradient(path,axis=0)
    ahead[:,2]=0.
    ahead/=np.linalg.norm(ahead,axis=1)[:,None]
    left=np.cross(ahead,[0.,0.,1.])
    du=PchipInterpolator(*np.asarray(LANE).T)(arc)
    lane=path+gaussian_filter1d(left*du[:,None],6.,axis=0,mode='nearest')
    rounded=gaussian_filter1d(lane[:,:2],3.24,axis=0,mode='nearest')
    weight=np.clip(np.minimum(arc,arc[-1]-arc)-.5,0.,1.)
    lane[:,:2]+=(rounded-lane[:,:2])*weight[:,None]
    return lane


def courses(world):
    return riding_lane(sample(approach(world),.49,5.6)),sample(arena(),.44,8.)


def metres(path):
    return sum(hypot(x,y) for x,y,z in np.diff(path,axis=0))
