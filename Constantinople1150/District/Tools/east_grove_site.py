"""District metres for the wild court. The slope is the city's original mesh.

Short stairs change levels. On the western loop there is no substitute
landscape collider. Ground marks, roots and tread ends follow the same
diagonal that district_land uses for the existing peninsula.
"""
from functools import lru_cache
import numpy as np
import district_land as land
from palace_mason import pair
from east_fabric import deck, travel, keep

BLOCK='PalatineBlock'
BOND='PalatineBond'
VEIN='PalatineVein'
VINE='PalatineVine'
FOSSIL='GroveFossil'
WORN='GroveWetFlags'
HIT='Collision'
WHITE='Proconnesian'
GREEN='Verde'
RED='RedMarble'
DARK='Black'
OAK='PalaceOak'
SIDES=(-1,1)
DAPHNE=-.76
ARCADE=-1.54
BOWER=-3.22
PERISTYLE=-4.15
FIG=-4.80
SHADE=-6.31
LOWER=-7.26
SIGMA=-8.25
SOUTH=-9.40
POOL=-3.416

GATES=((-12.5,372.,DAPHNE),(25.,410.,PERISTYLE),(22.,504.,SIGMA),(0.,511.5,SOUTH))


@lru_cache(maxsize=4096)
def ground(x,y):
    return float(land.interpolate(land.peninsula_grid(),np.asarray(x),np.asarray(y)))


def earth(x,y):
    """Bury the toe two centimetres so the ramp and first nosing meet native grade."""
    return (x,y,round(ground(x,y)-.022,4))


# x0,x1,y0,y1,level,finish. Gaps are derived from LINKS below.
PADS={
    'Daphne':(-23.,-2.,372.,382.,DAPHNE,'PaleFlags'),
    'Arcade':(-69.5,-39.,401.,421.,ARCADE,WORN),
    'Bower':(-25.,-5.,394.,418.,BOWER,'PaleFlags'),
    'Peristyle':(1.5,25.,402.,418.,PERISTYLE,'PaleFlags'),
    'Fig':(-22.,-5.,433.,446.5,FIG,WORN),
    'Spring':(-67.,-43.,450.,469.,POOL,WORN),
    'Shade':(-19.,-2.,464.,476.,SHADE,'RegiaPaving'),
    'Lower':(6.,21.8,465.,480.,LOWER,'PaleFlags'),
    'Sigma':(-4.95,22.,490.,500.25,SIGMA,'PaleFlags'),
    'SigmaEast':(3.8,22.,500.25,511.5,SIGMA,'PaleFlags'),
    'South':(-3.45,3.8,507.25,511.5,SOUTH,'TidePaleFlags')
}

# begin pad / edge, destination pad / edge, constant axis, width, optional
# free end at terrain. All thresholds are shared by geometry and navigation.
LINKS={
    'descent':('Daphne','s','Bower','n',-12.5,4.42,None),
    'daphneWest':('Daphne','w',None,None,377.,3.82,-36.),
    'daphneEast':('Daphne','e',None,None,377.,3.91,13.),
    'salvage':('Arcade','e','Bower','w',409.5,4.92,None),
    'verge':('Arcade','w',None,None,409.5,3.8,-73.5),
    'upperwood':('Arcade','n',None,None,-54.,3.71,394.),
    'lowerwood':('Arcade','s',None,None,-60.,3.86,430.),
    'mosaics':('Bower','e','Peristyle','w',410.,6.19,None),
    'northbank':('Peristyle','n',None,None,17.,3.68,389.),
    'southbank':('Peristyle','s',None,None,10.,3.96,431.),
    'figStair':('Bower','s','Fig','n',-13.,4.65,None),
    'figWest':('Fig','w',None,None,440.,3.76,-29.),
    'figEast':('Fig','e',None,None,440.,3.91,7.),
    'slope':('Fig','s','Shade','n',-13.,4.76,None),
    'springWest':('Spring','w',None,None,462.,4.02,-71.),
    'springNorth':('Spring','n',None,None,-52.,3.78,446.),
    'springSouth':('Spring','s',None,None,-53.,3.99,477.),
    'springEast':('Spring','e',None,None,462.,4.25,-34.),
    'shadeWest':('Shade','w',None,None,470.,3.85,-27.),
    'crossing':('Shade','e','Lower','w',471.,4.721,None),
    'lowerReturn':('Lower','n',None,None,13.,3.76,455.),
    'lowerStair':('Lower','s','Sigma','n',9.,5.23,None),
    'lowPocket':('Lower','s',None,None,16.346,3.171,486.412),
    'trough':('Sigma','w',None,None,495.,3.7,-11.),
    'steps':('Sigma','s','South','n',0.,5.827,None)
}


def limits(name,side,axis):
    x0,x1,y0,y1,z,_=PADS[name]
    if side in ('w','e'):
        return (x0 if side=='w' else x1,axis,z)
    return (axis,y0 if side=='n' else y1,z)


@lru_cache(None)
def endpoints(key):
    a,side,b,edge,u,_,v=LINKS[key]
    start=limits(a,side,u)
    if b:end=limits(b,edge,u)
    else:end=earth(u,v) if side in ('n','s') else earth(v,u)
    return start,end


def flight_points(key):
    """Use the same landings as the physical stair, without emitting geometry."""
    a,b=endpoints(key)
    points=travel(None,None,a,b,LINKS[key][5],base=min(a[2],b[2])-.51)
    return tuple(tuple(pt) for pt in points)


def overlaps(x,y,margin=0.):
    for x0,x1,y0,y1,*_ in PADS.values():
        if x0-margin<x<x1+margin and y0-margin<y<y1+margin:return True
    for key,row in LINKS.items():
        a,b=endpoints(key)
        r=row[5]*.5
        if min(a[0],b[0])-r-margin<x<max(a[0],b[0])+r+margin and (
                min(a[1],b[1])-r-margin<y<max(a[1],b[1])+r+margin):return True
    return False


def _bottom(x0,x1,y0,y1,z):
    # End support just under existing ground. No change to the base terrain.
    return min(z-.476,min(ground(x,y) for x in (x0,x1) for y in (y0,y1))-.326)


def foundations():
    gaps={k:{h:[] for h in 'nsew'} for k in PADS}
    gaps['Daphne']['n']=[(-12.5,4.47)]
    gaps['Peristyle']['e']=[(410.,6.24)]
    gaps['SigmaEast']['e']=[(504.,5.27)]
    gaps['South']['s']=[(0.,5.277)]
    # One broad continuous elbow around the south garden descent.
    gaps['SigmaEast']['n']=None
    gaps['Sigma']['s']=[(12.9,18.2)]
    for a,edge,b,side,axis,w,_ in LINKS.values():
        gaps[a][edge].append((axis,w+.238))
        if b:gaps[b][side].append((axis,w+.238))
    with pair('GroveSteps') as (p,q):
        for k,(x0,x1,y0,y1,z,m) in PADS.items():
            base=_bottom(x0,x1,y0,y1,z)
            deck(p,q,x0,x1,y0,y1,z,base,m,n=None,s=None,e=None,w=None,faces='')
            # The coping stones project past the ends of their wall run.
            # Return them into the next wall, staying inside our own plot.
            a,b,c,d=x0+.272,x1-.272,y0+.272,y1-.272
            runs={'n':(a,c,b,c),'s':(a,d,b,d),'w':(a,c,a,d),'e':(b,c,b,d)}
            for side,openings in gaps[k].items():
                if openings is not None:keep(p,q,*runs[side],z,openings,.958)
        for k,row in LINKS.items():
            a,b=endpoints(k)
            r=row[5]*.5
            base=_bottom(min(a[0],b[0])-r,max(a[0],b[0])+r,
                         min(a[1],b[1])-r,max(a[1],b[1])+r,min(a[2],b[2]))
            finish=BLOCK if row[2] is None else VEIN
            points=travel(p,q,a,b,row[5],finish,base=base)
            if not np.allclose(points,flight_points(k)):raise ValueError('stair profile '+k)
