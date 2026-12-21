"""Four grades of service streets between the Tribunal, Daphne and Magnaura.

All coordinates are absolute First Hill metres. Retain the old ground,
households, stair shafts, west boundary wall, and existing terrain meshes.
"""
from math import atan2, ceil, degrees, hypot

from palace_mason import pair, rail

HIGH=.176
LOW=-4.15
GALLERY=-7.81
WINE=-.76
STORES=-8.978
WEST=(16.,274.9,HIGH)
NORTH=(106.,246.,-8.47)
EAST=(106.,317.,-9.74)
SOUTH=(65.,355.5,LOW)

# The surface follows the existing civic plate to X77.24 / Y303. Its far
# side drops by about seven metres. No new cut into the hillside is needed.
COURT='WardEastPaving'
YARD='PaleFlags'
WALK='RegiaPatch'


def plate(p,q,x0,x1,y0,y1,z,bottom,m=COURT):
    x,y=(x0+x1)*.5,(y0+y1)*.5
    w,d=x1-x0,y1-y0
    assert w>0. and d>0. and z-bottom>.19
    p.slab(m,x,y,z,w,d,.152,c=.865)
    p.slab('PalatineBond',x,y,z-.145,w-.006,d-.006,z-bottom-.145,c=.822)
    q.slab('Collision',x,y,z,w,d,z-bottom)


def slope(p,q,x0,x1,y0,y1,nw,ne,sw,se):
    """Join the existing hills and adjacent decks using identical diagonals."""
    corners=((x0,y0,nw),(x1,y0,ne),(x1,y1,se),(x0,y1,sw))
    for a,m in [(p,WALK),(q,'Collision')]:
        for i in [1,2]:
            a.face(m,[corners[0],corners[i],corners[i+1]],.917)
        for i in range(4):
            u,v=corners[i-1],corners[i]
            a.face('PalatineBond' if p is a else m,
                   [u,(*u[:2],-11.53),(*v[:2],-11.53),v],.831)


def stair(p,q,start,end,width,steps,base,rails=True):
    """Symmetric half-treads keep either end level with its landing."""
    x,y,z=start
    u,v,h=end
    d=hypot(u-x,v-y)
    yaw=degrees(atan2(v-y,u-x))
    t,b=p.sub(x,y,z,yaw),q.sub(x,y,z,yaw)
    lo=base-z
    dz=h-z
    assert width>=6.55 and abs(dz)/steps<=.179 and d/steps>=.26
    b.profile('Collision',[(0.,lo),(d,lo),(d,dz),(0.,0.)],0.,width)
    for i in range(steps+1):
        left=max(0.,(i-.5)*d/steps)
        right=min(d,(i+.5)*d/steps)
        mid=(left+right)*.5
        level=dz*i/steps
        t.box('PalatineBond',mid,0.,lo,right-left,width-.027,level-lo-.112,c=.814)
        t.slab('PalatineVein',mid,0.,level,right-left,width,.135,.008,c=p.rng.uniform(.756,.946))
    if not rails:return
    for sign in (-1.,1.):
        edge=(width*.5-.117)*sign
        b.profile('Collision',[(0.,-.08),(d,dz-.08),(d,dz+1.031),(0.,1.031)],edge,.212)
        for k,m,w,r in [(.082,'Limestone',.214,.138),(1.017,'PalaceOak',.124,.116)]:
            t.beam(m,(0.,edge,k),(d,edge,dz+k),w,r,c=.861)
        count=ceil(d/2.29)
        for i in range(count+1):
            f=i/count
            t.box('Cedar',f*d,edge,dz*f-.127,.133,.154,1.153,.011,c=.816,grain=3)
            t.drum('Bronze',f*d,edge,dz*f+.858,.101,.086,8,c=.83)


def top(p,q):
    # The top of the buried vault reaches Z -2.99. Stop foundations at
    # -2.55 throughout its full footprint and continue the surface above.
    plate(p,q,16.,33.84,246.,325.,HIGH,-2.55)
    plate(p,q,33.84,40.,246.,325.,HIGH,-4.43)
    plate(p,q,40.,53.4,246.,313.37,HIGH,-7.18)
    plate(p,q,53.4,77.35,246.,303.6,HIGH,-9.37)
    plate(p,q,77.35,94.87,246.,256.46,HIGH,-9.37)
    plate(p,q,77.35,88.49,263.94,303.6,HIGH,-9.37)
    # An actual portico below the fruit terrace, with a second walkable level.
    plate(p,q,88.49,94.87,263.94,303.6,HIGH,-.472)
    for x0,x1 in ((16.,23.28),(30.72,33.84),(33.84,40.)):
        plate(p,q,x0,x1,325.,328.6,HIGH,-2.55 if x1<=33.84 else -4.7)
    stair(p,q,(27.,325.,HIGH),(27.,328.6,WINE),7.44,6,-2.55)
    plate(p,q,16.,33.84,328.6,337.79,WINE,-2.55,YARD)
    plate(p,q,16.,33.84,337.79,355.5,WINE,-6.81,YARD)
    plate(p,q,33.84,40.,328.6,355.5,WINE,-7.53,YARD)
    plate(p,q,40.,53.4,320.63,355.5,WINE,-8.26,YARD)
    stair(p,q,(40.,317.,HIGH),(53.4,317.,LOW),7.26,27,-7.011)
    # The southern flight faces the port. Long landing halfway down.
    mid=.5*(HIGH+LOW)
    stair(p,q,(65.,303.6,HIGH),(65.,307.784,mid),7.56,13,-9.37)
    plate(p,q,61.22,68.78,307.784,309.186,mid,-9.37,YARD)
    for x in (61.337,68.663):
        rail(p,q,x,307.784,x,309.186,mid)
    stair(p,q,(65.,309.186,mid),(65.,313.37,LOW),7.56,13,-9.37)
    plate(p,q,53.4,61.22,303.6,313.37,LOW,-9.37,YARD)
    plate(p,q,68.78,88.49,303.6,313.37,LOW,-9.37,YARD)
    plate(p,q,53.4,78.55,313.37,355.5,LOW,-10.64,YARD)
    # The paired cut uses a half-open triangle edge. Catch vertical traces
    # on the shared line with a low second course beneath the threshold.
    p.slab('PalatineVein',65.,355.5,LOW-.003,6.042,.086,.204)
    q.slab('Collision',65.,355.5,LOW-.003,6.042,.086,.204)
    # Raised herb garden to the west and a gallery to the east.
    for x0,x1 in ((16.244,77.31),(77.31,94.649)):
        rail(p,q,x0,246.274,x1,246.274,HIGH,h=1.162)
    rail(p,q,94.612,253.74,94.612,256.336,HIGH)
    rail(p,q,94.612,264.073,94.612,303.349,HIGH)
    for x0,x1 in ((40.25,61.241),(68.762,94.77)):
        rail(p,q,x0,303.337,x1,303.337,HIGH)
    rail(p,q,53.158,303.47,53.158,313.32,HIGH)
    rail(p,q,53.131,320.672,53.131,355.287,WINE)
    rail(p,q,16.23,355.223,53.113,355.223,WINE)
    rail(p,q,39.736,320.74,39.736,328.45,HIGH)
    rail(p,q,16.27,328.367,23.284,328.367,HIGH)
    rail(p,q,30.714,328.367,39.64,328.367,HIGH)
    rail(p,q,42.69,320.858,53.06,320.858,WINE)
    # The parapets along the eye of the stair have a 6.86 m clear opening.
    rail(p,q,77.426,256.158,94.682,256.158,HIGH)
    rail(p,q,77.426,264.238,94.682,264.238,HIGH)


def lower(p,q):
    # Six metres of uninterrupted pavement through the narrows at the
    # retained tree, between the portico and the Magnaura working sheds.
    plate(p,q,94.87,100.61,246.,249.3205,GALLERY,-10.337,WALK)
    plate(p,q,94.87,100.61,249.3205,255.91,GALLERY,-10.337,WALK)
    slope(p,q,100.61,106.045,242.6795,249.3205,GALLERY,-8.47551,GALLERY,-8.47551)
    slope(p,q,100.61,106.,249.3205,255.91,GALLERY,-8.47,GALLERY,GALLERY)
    plate(p,q,94.87,101.921,255.91,264.33,GALLERY,-10.337,WALK)
    plate(p,q,94.87,106.,264.33,303.6,GALLERY,-10.61,WALK)
    plate(p,q,88.49,94.87,263.94,303.6,GALLERY,-10.337,YARD)
    stair(p,q,(77.35,260.2,HIGH),(85.136,260.2,-3.817),7.48,24,-10.32)
    plate(p,q,85.136,87.084,256.46,263.94,-3.817,-10.32,WALK)
    stair(p,q,(87.084,260.2,-3.817),(94.87,260.2,GALLERY),7.48,24,-10.32)
    # The old wall behind this stair carries the upper road parapet.
    rail(p,q,101.687,256.062,101.687,264.19,GALLERY)
    rail(p,q,105.731,264.401,105.731,303.57,GALLERY)
    lip=[(100.61,-7.893),(105.94,-8.534),(105.94,-7.638),(100.61,-6.99)]
    p.profile('PalatineBond',lip,242.777,.183)
    q.profile('Collision',lip,242.777,.183)
    p.beam('PalatineVein',(100.621,242.807,-6.97),(105.911,242.807,-7.607),.199,.119)
    # South end of the cool gallery and the wine delivery passage.
    slope(p,q,88.49,99.78,303.6,313.37,GALLERY,GALLERY,STORES,STORES)
    slope(p,q,99.78,106.,303.6,313.37,GALLERY,GALLERY,STORES,-9.74)
    stair(p,q,(78.55,317.,LOW),(94.87,317.,STORES),7.26,29,-10.711)
    plate(p,q,94.87,99.78,313.37,320.63,STORES,-10.711,WALK)
    slope(p,q,99.78,106.045,313.7055,320.2945,STORES,-9.74551,STORES,-9.74551)
    for y,v in ((313.37,313.7055),(320.2945,320.63)):
        slope(p,q,99.78,106.,y,v,STORES,-9.74,STORES,-9.74)
    # A sheltered cask store under the return of the terrace. The two
    # store lanes meet on the lower apron, clear of the port workers.
    plate(p,q,78.55,94.87,320.63,340.06,-8.113,-11.22,WALK)
    slope(p,q,94.87,99.78,320.63,325.82,STORES,STORES,-8.113,-8.113)
    slope(p,q,99.78,106.,320.63,325.82,STORES,-9.74,-8.113,-8.113)
    plate(p,q,94.87,106.,325.82,328.93,-8.113,-11.31,WALK)
    stair(p,q,(99.617,328.93,-8.113),(99.617,340.06,LOW),7.334,24,-11.33)
    for x0,x1 in ((94.87,95.95),(103.284,106.)):
        plate(p,q,x0,x1,328.93,340.06,-8.113,-11.33,WALK)
    plate(p,q,78.55,106.,340.06,355.50,LOW,-11.31,YARD)
    rail(p,q,88.23,303.84,88.23,313.26,LOW)
    rail(p,q,78.291,320.711,78.291,340.271,LOW)
    rail(p,q,78.591,340.32,95.949,340.32,LOW)
    rail(p,q,103.296,340.32,105.679,340.32,LOW)
    rail(p,q,105.717,340.38,105.717,355.19,LOW)


def build():
    with pair('KitchenTerraces') as (p,q):
        top(p,q)
    with pair('KitchenLanes') as (p,q):
        lower(p,q)
