"""Walking fabric of the East gardens slope, dimensions in district metres.

Keep the three terrace edges aligned and the four household streets draped
on their *original* terrain. The transverse roads turn once on the slope.
No change to the panorama, the survey, its homes or their approaches.
"""
from math import ceil, hypot, radians, tan

import stonework as sw
from district_land import ground_z
from east_fabric import deck
from east_magnaura_craft import crossing
from palace_mason import pair

MAGNAURA=(236.,317.,-18.30)
FRUIT=(216.,364.,-13.60)
WALK=(216.,437.,-13.60)
MARKET=-20.28
PERGOLA=-20.93
BASKETS=-22.37
THYME=-23.47
LAUREL=-23.80
MID=-16.92
# Existing centre, paved width, angle followed westward out of the houses,
# start of the last draped section and the terminal stair tread.
HEADS=(
    ((293.421,304.490,-25.362),4.2,-166.,283.65,-24.460),
    ((300.934,356.480,-26.739),2.6,-167.,276.65,-24.817),
    ((291.062,399.506,-26.639),3.3,-165.,271.95,-25.158),
    ((264.641,451.447,-26.060),3.9,-171.,254.6,-25.165),
)
A,B,C,D=tuple(pt[1]+(u-pt[0])*tan(radians(a)) for pt,_,a,u,_ in HEADS)
FOOT=447.36


def lane(i):
    end,w,angle,u,_=HEADS[i]
    line=[(u,(A,B,C,D)[i]),end[:2]]
    if i==3:
        line.insert(0,(u,FOOT))
    return w,line


def at(i,x):
    end,_,a,_,_=HEADS[i]
    return x,end[1]+(x-end[0])*tan(radians(a))


ALLEY=(at(0,287.377),(287.564,309.654),(285.954,318.8),(285.326,329.3),
       (286.99,342.484),at(1,287.338),(286.01,365.455),(282.356,376.24),
       (282.45,381.4),at(2,281.2))


def draped(points):
    out=[]
    for (x,y),(u,v) in zip(points,points[1:]):
        n=max(1,ceil(hypot(u-x,v-y)/3.18))
        for i in range(n):
            a=x+(u-x)*i/n
            b=y+(v-y)*i/n
            out.append((a,b,float(ground_z(a,b))+.042))
    return [*out,(*points[-1],float(ground_z(*points[-1]))+.042)]


def paving():
    """Use the same half-grid and diagonal split as the adjacent lanes."""
    from shapely.geometry import box, LineString
    from shapely.ops import unary_union
    from east_households_lanes import drape, Lanes
    import east_households_plan as hp
    houses=Lanes(*hp.survey())
    blocks=[]
    for i in range(4):
        w,line=lane(i)
        x,y=line[0]
        # Extend past the stair line before clipping, leaving no wedge.
        threshold=box(216.,y,269.,468.) if i==3 else box(x,285.,304.,422.)
        if i<3:
            line=[(x-3.,y-3.*tan(radians(HEADS[i][2]))),*line]
        path=LineString(line).buffer(w*.5,quad_segs=4)
        blocks.append(path.intersection(threshold))
    path=LineString(ALLEY).buffer(1.631,quad_segs=4)
    # Three service doors tie directly into the natural hillside alley.
    for u,v,a,b in ((284.2,318.8,285.954,1.828),(284.2,329.3,285.326,1.851),
                    (280.395,381.4,282.45,1.836)):
        path=path.union(box(u,v-b,a+.08,v+b))
    for x,y,width in ((288.653,323.669,1.339),(289.79,340.241,1.117),(287.9,376.129,1.592)):
        path=path.union(box(285.43 if y<360. else 282.141,y-width,x,y+width))
    blocks.append(path)
    road=unary_union(blocks)
    frontage=unary_union(houses.plots)
    assert frontage.distance(road)>.21,'Check a change to the hillside road heads'
    road=road.difference(houses.walkable)
    wear=road.intersection(road.boundary.buffer(.089,quad_segs=2))
    mesh=sw.Piece('FH_SlopeLanes','Solid',cast=False,df=False)
    drape(mesh,'WardEastPaving',road.difference(wear),.847)
    drape(mesh,'Setts',wear,.765)
    mesh.save()
    return round(road.area,2)


def street(i):
    """Surface visits downstream of a protected stair ending."""
    _,line=lane(i)
    r=[(*line[0],HEADS[i][-1])]
    for (x,y),(u,v) in zip(line,line[1:]):
        n=max(2,ceil(hypot(u-x,v-y)/2.8))
        for j in range(1,n+1):
            a=x+(u-x)*j/n
            b=y+(v-y)*j/n
            r.append((a,b,float(ground_z(a,b))+.042))
    r[-1]=HEADS[i][0]
    return r


def sill(p,q,gate,w):
    x,y,z=gate
    t,b=p.sub(x,y,z),q.sub(x,y,z)
    t.slab('Verde',.173,0,.012,.262,w,.086,.008)
    t.slab('Giallo',.187,0,.014,.045,w-.106,.032)
    b.slab('Collision',.119,0,0,.315,w,.156)


def upper(p,q):
    # The gallery’s eastern sill meets a shaded landing at the same Z.
    deck(p,q,236.,243.4,312.58,321.42,-18.30,m='PaleFlags',
         w=((317.,6.82),),s=((239.8,6.64),),e=((317.,6.38),),faces='NSE')
    sill(p,q,MAGNAURA,5.83)
    crossing(p,q,(243.4,317.,-18.3),(250.55,317.,MARKET),6.24,12,True)
    crossing(p,q,(239.8,321.42,-18.3),(239.8,328.8,MARKET),6.36,12,True)
    deck(p,q,250.55,274.55,286.55,334.8,MARKET,m='PaleFlags',
         w=((302.04,4.92),(317.,6.45),(331.8,6.)),e=((A,4.96),),
         s=((255.4,5.64),))
    deck(p,q,236.772,246.94,286.78,308.36,-19.66,m='Setts',e=((302.04,4.92),))
    crossing(p,q,(246.94,302.04,-19.66),(250.55,302.04,MARKET),4.612,4,True)
    # Two shorter runs with a view back into the receiving room.
    crossing(p,q,(274.55,A,MARKET),(278.48,A,-22.286),4.83,12,True)
    deck(p,q,278.48,279.58,A-2.415,A+2.415,-22.286,
         e=None,w=None,faces='NS')
    crossing(p,q,(279.58,A,-22.286),(283.65,A,HEADS[0][-1]),4.83,13,True)
    deck(p,q,244.8,250.55,328.8,334.8,MARKET,m='PaleFlags',
         w=None,e=None,faces='NS')
    crossing(p,q,(255.4,334.8,MARKET),(255.4,341.8,BASKETS),5.41,13,True)


def orchard(p,q,gate):
    x,y,z=gate
    w=6.41
    deck(p,q,x,220.4,y-4.68,y+4.68,z,
         e=((y,w+.154),),w=((y,5.86),),faces='NSE')
    sill(p,q,gate,5.565)
    crossing(p,q,(220.4,y,z),(227.4,y,MID),w,20,True)
    deck(p,q,227.4,230.8,y-4.47,y+4.47,MID,
         w=((y,w+.14),),e=((y,w+.14),),n=None,s=None,faces='WE')
    crossing(p,q,(230.8,y,MID),(237.4,y,MARKET),w,20,True)


def high_walk(p,q):
    deck(p,q,236.69,244.8,328.8,349.,MARKET,
         n=((239.8,6.54),),s=((241.1,7.4),),e=((331.8,6.),))
    deck(p,q,237.4,244.8,349.,374.,MARKET,
         n=None,s=None,w=((364.,6.6),),e=((364.,5.95),),faces='EW')
    crossing(p,q,(241.1,374.,MARKET),(241.1,378.8,PERGOLA),7.4,4,True)
    deck(p,q,237.4,244.8,378.8,411.3,PERGOLA,m='PaleFlags',n=None,s=None,
         w=((394.4,13.72),),e=((C,5.784),),faces='EW')
    crossing(p,q,(241.1,411.3,PERGOLA),(241.1,416.1,MARKET),7.4,4,True)
    deck(p,q,237.4,244.8,416.1,445.2,MARKET,n=None,
         w=((437.,6.6),),e=((437.,5.967),),faces='ESW')
    deck(p,q,220.612,237.4,382.2,412.,PERGOLA,m='Setts',e=((394.4,13.72),))
    for gate in (FRUIT,WALK):
        orchard(p,q,gate)
    for y,z,k in ((364.,BASKETS,13),(C,THYME,16),(437.,LAUREL,21)):
        up=PERGOLA if y==C else MARKET
        crossing(p,q,(244.8,y,up),(251.8,y,z),5.537,k,True)


def lower(p,q):
    deck(p,q,251.8,267.,341.8,371.7,BASKETS,m='Setts',
         n=((255.4,5.64),),s=((259.,5.68),),
         w=((364.,5.82),),e=((B,3.934),(362.76,11.634)))
    crossing(p,q,(267.,B,BASKETS),(276.65,B,HEADS[1][-1]),3.71,15,True)
    deck(p,q,267.,279.58,356.943,368.577,BASKETS,m='Setts',w=None,faces='NSE')
    crossing(p,q,(259.,371.7,BASKETS),(259.,380.,THYME),5.433,7,True)
    deck(p,q,251.8,265.,380.,406.,THYME,m='WardEastPaving',
         n=((259.,5.686),),s=((255.43,5.89),),
         w=((C,5.842),),e=((C,4.37),))
    crossing(p,q,(265.,C,THYME),(271.95,C,HEADS[2][-1]),4.203,10,True)
    crossing(p,q,(255.43,406.,THYME),(255.43,427.,LAUREL),5.69,
             rails=True,mat='Setts')
    deck(p,q,251.8,258.454,427.,441.35,LAUREL,m='WardEastPaving',
         n=((255.43,5.77),),s=((254.6,4.44),),w=((437.,5.86),))
    crossing(p,q,(254.6,441.35,LAUREL),(254.6,FOOT,HEADS[3][-1]),4.243,9,True)


def build():
    with pair('SlopeSteps') as (p,q):
        upper(p,q)
        high_walk(p,q)
        lower(p,q)
    return paving()
