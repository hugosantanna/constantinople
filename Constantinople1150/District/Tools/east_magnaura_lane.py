"""A less formal way between the three western doors of the precinct.

Keep the existing ShoreStructures clear to the east. The stands, work
sheds and locations of the desks are all gameplay choices.
"""
from east_magnaura_craft import (
    bench, border, cistern, crossing, deck, garden, lantern, roof, support,
)
from east_magnaura_work import coffer, handcart, office, table
from palace_mason import pair, foliage

NORTH=(116.1,161.,-6.966)
SEGMENTS=(
    (NORTH,(116.1,199.7,-7.831)),
    ((116.1,205.9,-7.831),(116.1,242.6795,-8.951)),
    ((116.1,249.3205,-8.951),(116.1,313.7055,-10.006)),
)


def path():
    stops=[a for segment in SEGMENTS for a in segment]
    stops.append((116.1,317.,-10.001))
    return stops


def frames(p,q):
    # An open western rack backs onto a solid wall. The opposite shed
    # displays washed cloth and baskets instead of a second shop front.
    z=-9.011
    deck(p,q,106.764,113.2,267.,283.21,z,'PaleFlags')
    # A three-sided curb drops with the lane. A centre landing approaches
    # each pair of supports. The lower nosings stay under 18 cm above grade.
    for y0,y1,steps in ((267.,272.502,2),(272.502,277.522,3),(277.522,283.21,3)):
        y=(y0+y1)*.5
        a,b=SEGMENTS[-1]
        base=a[2]+(b[2]-a[2])*(y-a[1])/(b[1]-a[1])+.052
        crossing(p,q,(114.717,y,base),(113.2,y,z),y1-y0,steps)
    t,b=p.sub(107.34,275.012,z,-90.),q.sub(107.34,275.012,z,-90.)
    t.box('PalatineBond',0,0,-.115,15.363,.483,3.344,c=.812)
    b.box('Collision',0,0,-.09,15.373,.49,3.32)
    for x in (-7.24,-2.46,2.46,7.24):
        support(t,b,x,4.107,3.116,.209,'PalatineBlock')
        for s in (-1,1):
            t.beam('Cedar',(x,4.107,2.419),(x+.964*s,4.107,3.176),.139,.119)
    t.box('Cedar',0,4.107,3.063,15.504,.278,.196)
    roof(t,b,0,2.047,15.177,4.637,3.242,'BurntTiles',.31,.405)
    for x in (-4.775,0.,4.775):
        lantern(t,x,2.042,3.227,.418,.755,'Hood',131)
    coffer(t,b,-5.062,.876)
    table(t,b,4.61,1.747,0,'linen')
    for i in range(6):
        x=(i-2.5)*.793
        t.instance(('OpenCrate','ReedGrain','ReedBasket')[i%3],x,1.028,.002,
                   12*i,k=1.106,limit=37.)
    b.box('Collision',0,1.031,0.,4.764,.604,.39)
    border(p,q,(107.32,267.327),(111.481,267.327),z)
    border(p,q,(107.32,282.874),(111.481,282.874),z)


def plant(p,q):
    for y0,y1,x1,z,tree in (
        (188.5,198.36,126.6,-7.771,'GroveCypressHigh'),
        (208.21,219.8,126.43,-8.077,'Fig'),
        (254.19,267.09,129.31,-9.14,'GroveCypressFork'),
        (267.09,280.31,129.31,-9.391,'Fig'),
    ):
        y=(y0+y1)*.5
        deck(p,q,119.,x1,y0,y1,z,'PaleFlags')
        garden(p,q,x1-2.625,y,1.74,tree,z,.814,int(y))
        bench(p.sub(z=z),q.sub(z=z),x1-3.141,y-3.392,0,2.316)
        border(p,q,(x1-.216,y0+.267),(x1-.216,y1-.267),z,.711)
        foliage(p,x1-1.174,y+2.72,z,7,.892,.588)
    cistern(p.sub(z=-9.391),q.sub(z=-9.391),122.489,275.266,1.218)


def build():
    with pair('MagnauraBackLane') as (p,q):
        for a,b in SEGMENTS:
            crossing(p,q,a,b,5.8,mat='Setts')
        deck(p,q,119.,129.617,168.5,188.5,-7.406,'PaleFlags')
        office(p,q,120.515,178.571,-7.406,90.,15.368,7.261,26)
        deck(p,q,119.,130.,220.473,238.44,-8.549,'Setts')
        office(p,q,120.33,229.223,-8.549,90.,14.72,8.031,24)
        deck(p,q,119.,124.866,285.571,307.614,-9.739,'Setts')
        handcart(p,q,121.291,289.481,-9.739,91.)
        for y in (295.411,305.022):
            garden(p,q,122.318,y,1.413,'Fig' if y<300 else 'GroveCypressLean',-9.739,.699,int(y))
        bench(p.sub(z=-9.739),q.sub(z=-9.739),122.886,299.967,90.,3.634)
        frames(p,q)
        plant(p,q)
