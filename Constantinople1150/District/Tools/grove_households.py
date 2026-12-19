"""Small household work areas, inside the reserved porch rectangles.

All frontages are invented. Local +Y points into the street. Each piece
stays to the side of the door, its swing and the resident's walk home.
"""
from math import cos, pi, sin
from random import Random

from mason import Frame, Piece
from quarters_yards import jar, pannier


TIMBER = 'WardManganaTimber'
CLOTH = 'WardManganaCloth'
DYES = ((126, 165, 163), (130, 111, 140), (196, 175, 131),
        (150, 178, 134), (173, 114, 96), (91, 113, 139))


def bench(p, solid, length, h):
    for side in (-1, 1):
        for rear in (-1, 1):
            x = side*(length*.5-.153)
            p.box(TIMBER, x, .17*rear, -.04, .092, .094, h-.016, .008, .71, grain=3)
        p.box(TIMBER, 0, .177*side, h-.175, length-.17, .068, .122, .009, .65, grain=1)
    for j in range(3):
        p.slab(TIMBER, 0, (j-1)*.178, h, length, .174, .071, .008, c=.78-.051*j, grain=1)
    solid.box('Collision', 0, 0, -.055, length, .536, h+.055)


def pitcher(p, finish='Pottery'):
    p.lathe(finish, 0., 0., 0., [(0., .084), (.041, .102), (.171, .157),
            (.243, .14), (.295, .084), (.39, .057), (.432, .073),
            (.432, .052), (.381, .047)], 14, caps=False)
    p.drum('Dark', 0, 0, .369, .046, .013, c=.38)
    for a, b in (([.06,.372],[.182,.334]), ([.182,.334],[.195,.254]), ([.195,.254],[.135,.19])):
        p.rod(finish, (a[0],0,a[1]), (b[0],0,b[1]), .017, n=7)


def firewood(p, solid, rng):
    for i in (-1, 1):
        p.box(TIMBER, .76*i, 0., -.075, .083, .411, .898, .009, .77, grain=3)
    p.box(TIMBER, 0., 0., 0., 1.452, .397, .087, .007, .72)
    for j in range(5):
        for i in range(9-j):
            x = (i-4+j*.5)*.149
            z = .151 + j*.129
            front = rng.uniform(.219,.327)
            r = rng.uniform(.059,.076)
            p.rod('GroveOakBark', (x,-.201,z), (x,front,z), r, n=8, c=rng.uniform(.56,.84))
            p.rod('Cedar', (x,front-.001,z), (x,front+.004,z), r*.88, n=8, c=rng.uniform(.69,.94))
    solid.box('Collision', 0, 0, -.067, 1.59, .48, .805)


def drying(p, index):
    # A bowed cord, a narrow linen and a second piece folded back over it.
    for x in (-1.13, 1.13):
        p.rod(TIMBER, (x,-.32,0.), (x,.18,.063), .036)
    def cord(t):
        return (t*2.26-1.13, .16, .063-.092*4.*t*(1.-t))
    for j in range(12):
        p.rod('Rope', cord(j/12.), cord((j+1)/12.), .011, n=5)
    for start, width, drop, tone in ((.067,.31,.664,(209,200,174)),
                                      (.481,.46,.888,DYES[index%len(DYES)])):
        def fold(t, v):
            x,y,z = cord(start+width*t)
            return x, y+.028+.035*cos(9.*pi*t+v*.66)+.046*v*v, z+.012-drop*v+.026*sin(2.*pi*t)*v
        for j in range(18):
            a, b = j/18., (j+1)/18.
            for u,v in ((0.,.331),(.331,.667),(.667,.88),(.88,.921),(.921,1.)):
                stripe = u==.88
                p.face('Flax' if stripe else CLOTH, [fold(a,u),fold(b,u),fold(b,v),fold(a,v)],
                       (.79 if index%2 else .58) if stripe else tone, uv=[(a,u),(b,u),(b,v),(a,v)])
        for t in (0.1,.91):
            x,y,z = fold(t,0.)
            p.box('Walnut',x,y,z-.07,.031,.095,.101,.004,.89)


def household(p, solid, index):
    rng = Random(5123+index)
    s = 1. if index%3 != 1 else -1.
    x = s*(2.66+.18*(index%4))
    y = .686
    table = p.sub(x,y)
    body = solid.sub(x,y)
    job = (0,1,2,3,1,4,0,2,3,4,2,0,4,3,1,0)[index]
    if job == 0:
        bench(table,body,1.76,.514)
        pannier(table.sub(-.53,0,.571,k=.76),True)
        pitcher(table.sub(.522,.046,.514,a=-17.,k=.88))
    elif job == 1:
        firewood(table,body,rng)
    elif job == 2:
        bench(table,body,2.06,.714)
        for i, color in enumerate(('Amphora','Pottery','GroveClay','Pottery')):
            pitcher(table.sub(-.787+.497*i, rng.uniform(-.063,.077),.714,
                              rng.uniform(-100.,100.),k=.773+.09*i),color)
        body.box('Collision',0.,.025,.70,1.982,.292,.407)
    elif job == 3:
        for i, k in enumerate((.84,1.13,.695)):
            jar(table.sub((i-1)*.61, .089 if i==1 else 0., .026,
                          48.-i*51.,k=k),'Amphora' if i else 'GroveClay')
            body.drum('Collision',(i-1)*.61,.089 if i==1 else 0.,-.065,.249*k,.756*k+.065,n=8)
    else:
        bench(table,body,1.64,.487)
        for i in range(4):
            table.box(CLOTH,-.321,.0,.487+i*.061,.685-.012*i,.424,.061,.022,DYES[(index+i)%6])
        table.lathe('Basket',.47,0,.487,[(0.,.112),(.069,.187),(.252,.224),(.261,.202),(.046,.071)],12)
    if index in (1,3,6,7,9,11,12,14):
        drying(p.sub(-s*2.764,.522,2.176),index)
    if index%3:
        p2 = p.sub(-s*3.223,.65,.02,(index*53)%180)
        pannier(p2,index%2==1)
        solid.drum('Collision',-s*3.223,.65,-.046,.27,.418,n=9)


def build(homes, origin):
    front = Frame(Piece('GroveHouseholds',df=False))
    proxy = Frame(Piece('GroveHouseholdsWalk','Proxy'))
    for i, h in enumerate(homes):
        household(front.sub(h.x,h.y,a=h.yaw),proxy.sub(h.x,h.y,a=h.yaw),i)
    for part in (front,proxy):
        part.mesh.save(at=origin)
