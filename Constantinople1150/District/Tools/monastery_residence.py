"""Housing behind the north arcade and a refectory beside the vines.

The two ranges use one construction kit but different wall heights, doors,
ceilings, roof pitches, lights and interior finishes. No occupied rooms
are shells. All raised floors, openings and roofs use the same dimensions
for art and for collision. Distances in metres. Local outside is +Y.
"""
from house import hipped_roof
from monastery_craft import BRICK, STONE, TIMBER, WALL, arch_bay, pendant, solid
from monastery_fronts import lattice, shutter
from monastery_site import pair, frame, at, finish, point
from monastery_rooms import (CELLS, PITCH, SLEEP, PIN, DOOR, TABLE, RANGE, HALL,
                            PARTITION, cell, site)

WASH = 'FG_Wash'
OAK = 'Cedar'
FACE = .38
HEAD = 3.39
PLATE = 5.16


def jambs(p, x, w, top, mat, radius):
    for s in (-1, 1):
        c = x+s*(w*.5+.054)
        p.box(mat, c, .016, .017, .108, .139, top, .009, .81, grain=3)
        p.box(STONE, c, .024, .009, .142, .184, .211, .011, .866)
        p.box(STONE, c, .025, top-.089, .155, .159, .093, .009)
    if not radius:
        p.box(mat, x, .018, top, w+.34, .169, .147, .014, .827, grain=1)


def panel(p, q, x0, x1, top, cuts, mat=WASH, depth=FACE, dado=False):
    """Face at y=0. Split at actual reveals. Carry bands to the opening."""
    def pier(a, b, z, h):
        if h < .001:
            return
        assert b-a > .035, (a,b)
        mid = (a+b)*.5
        solid(p, q, mat, mid, -depth*.5, z, b-a, depth, h)
        if z > .01:
            return
        for face in (-depth, 0.):
            p.box(WALL, mid, face, -.018, b-a, .051, .337, .007, .91)
            p.box('TideLimestone', mid, face, .304, b-a, .069, .077, .006, .947)
        if dado and h >= 1.:
            p.box('FG_Brick', mid, -.003, .404, b-a, .038, .174, .004, .86)

    last = x0
    for x, w, sill, spring, rise in cuts:
        left, right = x-.5*w, x+.5*w
        pier(last, left, 0., top)
        pier(left, right, 0., sill)
        if rise:
            arch_bay(p.sub(x, -depth*.5), q.sub(x, -depth*.5),
                     w, depth, spring, top, rise, mat, .132, (1,-1), BRICK)
        else:
            pier(left, right, spring, top-spring)
        jambs(p, x, w, spring, STONE if rise else TIMBER, rise)
        s = p.sub(x)
        if sill:
            # A through opening with a lattice, rather than a dark decal.
            for side in (-1, 1):
                s.box(TIMBER, side*(w*.5-.036), -.17, sill, .069, .108,
                      spring-sill, .008, .78, grain=3)
            s.box('TideLimestone', 0., -depth*.5, sill-.054,
                  w+.259, depth+.218, .117, .01)
            for z in (sill+.045, spring-.081):
                s.box(OAK, 0., -.163, z, w, .088, .079, .006, .77, grain=1)
            if rise:
                for j in (-2,-1,0,1,2):
                    dx = j*w/6.
                    s.drum('Iron', dx, -.115, spring-.054, .012,
                           rise*(1.-(dx/(w*.5))**2)**.5+.06, n=7)
                for j in (-1,0,1):
                    s.drum(TIMBER, j*w*.231, -.14, sill+.06, .024, spring-sill-.065, n=8)
            else:
                lattice(s.sub(y=-.05, z=sill+.058), w-.089, spring-sill-.119)
            q.box('Collision', x, -depth*.5, sill-.01, w, depth, spring+rise-sill+.02)
        else:
            s.slab('TideLimestone', 0., -depth*.5, .022, w+.103, depth+.298,
                   .049, .007, c=.84)
        last = right
    pier(last, x1, 0., top)


def band(p, x0, x1, z, y):
    """A hand-painted braid framed by two narrow red fillets."""
    w = (x1-x0)/1.44
    p.face('FG_Braid', [(x0,y,z), (x0,y,z+.24), (x1,y,z+.24), (x1,y,z)],
           .98, [(0,1), (0,0), (w,0), (w,1)])
    for h in (-.026,.24):
        p.box(BRICK, (x0+x1)*.5, y-.01, z+h, x1-x0, .046, .026, .004, .871)


def eaves(p, w, depth, top, n):
    for i in range(n+1):
        x = (i/n-.5)*(w-.12)
        # Extend the ends past the wall face but stop short of the tiles.
        p.box(TIMBER, x, 0., top-.183, .158, depth+.558, .217, .014, .83, grain=2)
        for s in (-1,1):
            p.box(OAK, x, s*(depth*.5+.129), top-.231, .173, .239,
                  .085, .012, .856, grain=2)
    for s in (-1,1):
        p.box(TIMBER, 0., depth*.5*s, top-.279, w+.226, .206, .134,
              .011, .76, grain=1)


def porch(p, q):
    # The same tie beams carry the passage, keeping a single roof ridge.
    for i in range(-3,5):
        x = (i-.5)*PITCH
        a = p.sub(x, 1.816)
        a.box('TideLimestone', 0., 0., .002, .461, .467, .187, .024)
        a.lathe(STONE, 0., 0., .181,
                [(0.,.209),(.051,.213),(.078,.174),(.256,.168),(.286,.19),(.334,.186)], 16)
        a.box(TIMBER, 0., 0., .51, .231, .237, HEAD-.77, .018, .841, grain=3)
        q.box('Collision', x, 1.816, .001, .362, .362, HEAD)
        for z in (.563, 2.31, 2.93):
            a.box('Iron', 0., 0., z, .243, .251, .045, .004, .679)
            for s in (-1,1):
                a.rod('Iron', (0.,.099*s,z+.022), (0.,.147*s,z+.022), .017, n=7)
        a.beam(OAK, (0.,0.,2.37), (0.,-.795,HEAD-.19), .148, .121, c=.81)
        for s in (-1,1):
            if -3 < i+s*.5 < 4:
                a.beam(TIMBER, (0.,0.,2.43), (s*.71,0.,HEAD-.18), .152, .143, c=.86)
        a.box(OAK, 0., 0., HEAD-.342, .464, .259, .121, .011, .867, grain=1)
    for x in (-7.6, 0., 7.6):
        pendant(p, x, 1.489, 2.388, HEAD-.13, .883, 132, 447)


def cell_leaf():
    """The established household latch dimensions with six simple vertical planks."""
    from monastery_front_work import loop
    leaf = frame('CellLeaf', df=False, nanite=False)
    leaf.box('Char', .62, -.022, .043, 1.217, .018, 2.19, c=.71)
    for i in range(6):
        leaf.box(TIMBER, (i+.5)*1.24/6, 0., .03, 1.24/6-.003,
                 .053, 2.23, .005, (164+7*(i%3),157+9*(i%3),135+7*(i%3)), grain=3, offset=True)
    for h in (.394,1.814):
        leaf.box(OAK, .62, -.05, h-.069, 1.174, .049, .138, .009, .737, grain=1)
        leaf.profile('Iron', [(.012,h-.046),(.571,h-.018),(.66,h-.049),
                     (.792,h),(.66,h+.049),(.571,h+.018),(.012,h+.046)], .035, .019, .77)
        leaf.rod('Iron', (.02,.019,h-.084), (.02,.019,h+.084), .024, n=9)
        for x in (.17,.38,.656):
            leaf.rod('UmberBronze', (x,.041,h), (x,.06,h), .017, n=8, end=.76)
    leaf.beam(TIMBER, (.154,-.047,.459), (1.065,-.047,1.75), .054, .099, c=.828)
    for side in (-1,1):
        a = leaf.sub(1.027, 0., 1.138, 0 if side==1 else 180)
        a.box('Iron',0.,.033,-.098,.128,.024,.212,.008,.69)
        a.rod('Bronze',(0.,.024,0.), (0.,.089,0.), .027, n=10)
        loop(a,'Bronze',(0.,.079,-.075),.06,.075,.011)
    return leaf.mesh.save(auto=False)


def housing():
    a,b = pair('Cells')
    p,q = site(CELLS, a, b)
    lo,back,hi,_ = RANGE
    width = hi-lo
    door = cell_leaf()
    for i in range(-3,4):
        x = PITCH*i
        g,t = p.sub(x),q.sub(x)
        # The common book room remains open, including after curfew.
        if i:
            panel(g,t,-PITCH/2,PITCH/2,HEAD,[
                (DOOR,1.326,0.,2.31,0.),(.98,.777,1.14,2.29,0.)])
            for s in (-1,1):
                g.box('Iron',DOOR+s*.664,.041,1.087,.06,.047,.192,.006)
            for s in (-1,1):
                shutter(g.sub(.98,0.,1.14), .777, 1.15, s, 144+((7*i+3*s)%21),
                        (106,156,149) if i%2 else (141,111,85))
            at(g,door,*PIN,static=False,style='CellLatch')
        else:
            panel(g,t,-PITCH/2,PITCH/2,HEAD,[(0.,2.12,0.,2.251,.665)],WALL)
        panel(g.sub(0.,back,0.,180),t.sub(0.,back,0.,180),-PITCH/2,PITCH/2,
              HEAD,[(.31 if i else 0.,1.14 if i else 1.69,1.17,2.393,0.)],WALL)
        if i<3:
            solid(g,t,WASH,PITCH/2,(back)*.5,0.,.204,-back-2*FACE,HEAD)
        if i:
            for y in (-FACE,0.):
                g.box(TIMBER,0.,y,2.895,PITCH,.092,.132,.009,.79,grain=1)
        # Plank surfaces stop under the jambs. The doors are hung above
        # the sill with eight millimetres to spare at the outward swing.
        for j in range(16):
            u=PITCH*((j+.5)/16-.5)
            g.slab(TIMBER,u,back*.5,.019,PITCH/16-.002,-back-2*FACE+.014,.031,
                   .003,c=(157+7*(j%4),166+9*(j%3),161+6*(j%5)),grain=2,offset=True)
            for v in (-.562,-4.774):
                g.drum('Iron',u,v,.018,.009,.003,n=6)
        t.slab('Collision',0.,back*.5,.019,PITCH,-back-2*FACE,.044)
    for s in (-1,1):
        solid(p,q,WALL,s*(hi-.155),back*.5,0.,.31,-back-2*FACE,HEAD)
        p.box(STONE,s*hi,back*.5,.071,.155,-back+.12,.218,.008,.826)
    for l,r in ((lo,-PITCH/2),(PITCH/2,hi)):
        band(p,l,r,2.631,.01)
    porch(p,q)
    eaves(p.sub(y=-1.752),width,7.136,HEAD,28)
    hipped_roof(p.sub(y=-1.752),width,7.136,HEAD,.336,.363,tiles='WeatheredPans',
                detail=2,proxy=q.sub(y=-1.752))
    finish(a,b)
    return [point(*cell(i).pt(DOOR,0.,0.)) for i in SLEEP]


def refectory():
    a,b = pair('Refectory')
    p,q = site(TABLE,a,b)
    lo,left,hi,right = HALL
    w,d = hi-lo,right-left
    # Travel runs down both sides of the table. A second threshold on
    # the same side goes directly to the kitchen and the press yard.
    portal = (1.88,0.,2.39,.709)
    light = (1.24,1.326,3.06,.609)
    panel(p.sub(y=right),q.sub(y=right),lo,hi,PLATE,
          [(-7.07,*portal),(-2.37,*light),(.45,*light),(3.23,*light),
           (6.92,*portal)],WALL,dado=True)
    panel(p.sub(0,left,0,180),q.sub(0,left,0,180),lo,hi,PLATE,
          [(x,*light) for x in (-7.51,-4.67,-1.83,1.01,6.8)],WALL,dado=True)
    for s in (-1,1):
        g,t = p.sub(s*hi,0,0,-s*90),q.sub(s*hi,0,0,-s*90)
        cuts = [(0.,*portal)] if s>0 else [(1.8,1.26,1.586,3.14,.549)]
        panel(g,t,left+FACE,right-FACE,PLATE,cuts,WALL,dado=True)
        band(g,-right+FACE,right-FACE,4.029,.01)
    # An open service passage separates the kitchen hearth from the table.
    panel(p.sub(PARTITION+.13,0,0,-90),q.sub(PARTITION+.13,0,0,-90),
          left+FACE,right-FACE,PLATE,[(-1.92,1.661,0.,2.42,.54)],WASH,.26)
    for s in (-1,1):
        g = p.sub(0.,s*right,0.,0. if s==1 else 180.)
        band(g,lo,hi,4.029,.01)
        band(p.sub(0.,s*(right-FACE),0.,180 if s==1 else 0.),lo+FACE,hi-FACE,4.01,.009)
        piers = ((-9.48,-5.27,-3.856,-.946,1.845,4.958,9.481) if s>0 else
                 (-9.48,-6.09,-3.25,-.41,2.43,5.44,9.481))
        for x in piers:
            g.box(BRICK,x,.049,.077,.321,.189,4.552,.011,.838)
            for z in (.258,3.751,4.459):
                g.box(STONE,x,.067,z,.406,.233,.128,.013,.875)
    # Continuous level underfoot, no threshold steps in the two working bays.
    for l,r in ((lo+FACE,PARTITION-.13),(PARTITION+.13,hi-FACE)):
        p.slab('FG_Quarry',(l+r)*.5,0.,.019,r-l,d-2*FACE,.049,.002)
        q.slab('Collision',(l+r)*.5,0.,.019,r-l,d-2*FACE,.049)
    eaves(p,w,d,PLATE,24)
    for x in (-8.93,-5.43,-3.18,-.24,2.64,5.46,8.13):
        p.box('TideCedar',x,0.,4.553,.219,d-.482,.382,.016,.863,grain=2)
        for s in (-1,1):
            p.beam(TIMBER,(x,2.944*s,3.91),(x,2.19*s,4.641),.182,.169,c=.815)
            p.box(OAK,x,2.994*s,3.815,.218,.268,.793,.012,.821)
            p.box(STONE,x,3.011*s,3.713,.299,.345,.161,.019,.904)
    hipped_roof(p,w,d,PLATE,.461,.478,tiles='UmberPans',detail=2,proxy=q)
    for x in (-.24,5.46):
        pendant(p,x,0.,2.465,4.557,1.327,288,655)
    pendant(p,-5.43,.599,2.495,4.557,1.,195,503)
    finish(a,b)
    return dict(hall=point(*TABLE.pt(6.92,3.55,0.)), kitchen=point(*TABLE.pt(-7.07,3.55,0.)))
