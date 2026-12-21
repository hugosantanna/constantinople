"""Fired pan roofs, timber shutters and woven shades on the service slope.

Each bay has an open workroom and a private store or dwelling behind it.
The local Y axis points out of the shop. Shopkeeper and visitor stations
share the table datum used by the furnishing pass.
"""
from typing import NamedTuple
from math import cos,sin,pi
from house import hipped_roof
from east_westhill_site import UPPER, PRESS, BREAD, COOPER, CLOTH


class Stall(NamedTuple):
    name: str
    at: tuple
    width: float
    depth: float
    height: float
    hand: int
    plaster: str
    tile: str
    canvas: str

    def point(self,x=0.,y=0.,z=0.):
        a,b,c,yaw = self.at
        return ((a+y,b-x,c+z) if yaw==-90. else (a+x,b+y,c+z))

    @property
    def table(self):
        return -self.hand*(self.width/2.-2.114)

    @property
    def aisle(self):
        return self.hand*.722

    @property
    def rear(self):
        return -self.depth*.6


# The offset at each party wall is deliberate. One short lane runs between
# the two connected lengths of the upper row and out to the open grass.
BAYS = dict(Upper=[
    Stall('Reins',(-104.72,491.86,UPPER,-90.),9.32, 7.92,6.25, 1,'AshWash','MarlTiles','Cardinal'),
    Stall('Wheel',(-104.24,500.70,UPPER,-90.),8.34, 8.39,3.87,-1,'ShellWash','RussetTiles',''),
    Stall('Beam', (-104.91,509.81,UPPER,-90.),9.84, 7.72,5.93,-1,'BuffWash','WeatheredTiles','Flax'),
    Stall('Oven', (-104.11,521.70,UPPER,-90.),8.39, 8.53,3.74, 1,'OldBrick','UmberTiles','Saffron'),
    Stall('Loom', (-104.66,530.65,UPPER,-90.),9.48, 7.97,6.77,-1,'EarthGreen','RoseTiles','MilkCloth'),
    Stall('Table',(-104.33,539.60,UPPER,-90.),8.39, 8.31,5.94, 1,'ShellWash','Tiles','Indigo'),
    Stall('Hoops',(-104.71,548.50,UPPER,-90.),9.38, 7.92,3.98, 1,'OliveWash','MarlTiles',''),
], Middle=[
    Stall('Press',(-71.39,531.87,PRESS,0.),8.17,8.17,4.34,-1,'PaleBrick','WeatheredTiles',''),
    Stall('Oil',  (-63.16,532.25,PRESS,0.),8.26,8.53,6.92, 1,'ShellWash','RussetTiles','Saffron'),
    Stall('Fruit',(-48.67,532.37,BREAD,0.),7.77,8.74,3.71, 1,'OliveWash','Tiles','Flax'),
    Stall('Pots', (-40.81,531.87,BREAD,0.),7.92,8.23,6.21,-1,'PinkWash','MarlTiles','MilkCloth'),
], Lower=[
    Stall('Coils', (-88.99,610.47,COOPER,0.),10.23,8.89,6.52, 1,'BuffWash','UmberTiles','Cardinal'),
    Stall('Canvas',(-72.15,610.61,CLOTH,0.),8.64,9.26,6.39, 1,'ShellWash','WeatheredTiles','Flax'),
    Stall('Dye',   (-63.13,610.13,CLOTH,0.),9.36,8.76,4.48,-1,'PaleBrick','RoseTiles','Indigo'),
    Stall('Pitch', (-53.52,610.78,CLOTH,0.),9.83,9.42,6.77,-1,'AshWash','RussetTiles','Saffron'),
])
BY_NAME = {b.name:b for row in BAYS.values() for b in row}


def shutter(t,width,height,open_leaf=0,board='Shutter'):
    """Windows in shadow with swung shutters and a heavy, projecting sill."""
    t.box('Blackware',0,.014,0,width,.054,height,c=.473)
    t.slab('Limestone',0,.068,.015,width+.31,.317,.13,c=.854)
    t.box('Cedar',0,.056,height,width+.253,.156,.117,c=.733,grain=1)
    for side in (-1,1):
        x = width*side/2
        t.box('Cedar',x,.067,-.01,.085,.132,height+.041,c=.821,grain=3)
        if open_leaf in (side,2):
            leaf = t.sub(x,.135,a=side*18.)
            arm = side*.245*width
            t.box('Wood',x*.391,.052,.06,.041,.045,height-.092,c=.632)
            t.box('OldDoor',x*.514,.057,.548,width*.486,.043,.071,c=.736)
        else:
            leaf = t.sub(x,.141)
            arm = -side*.245*width
        leaf.box(board,arm,0,.029,.478*width,.054,height-.052,c=t.rng.uniform(.65,.973),grain=3)
        for z in (.163,height-.228):
            leaf.box('OldDoor',arm,.028,z,.441*width,.027,.078,c=.811,grain=1)


def door(t,hand):
    t.box('OldDoor',0,.038,.075,1.194,.12,2.11,c=.994,grain=3)
    t.box('Rubble',0,.048,2.21,1.766,.382,.239,c=.891)
    t.box('Limestone',0,.114,.002,1.66,.534,.095,.012,c=.822)
    for x in (-.69,.69):
        t.box('Blocks',x,.107,.032,.197,.223,2.19,c=.877)
        t.box('Limestone',x,.069,.004,.275,.398,.249,.012,c=.834)
    for x in (-.284,.284):
        t.box('Cedar',x,.102,.071,.037,.031,2.13,c=.655,grain=3)
    for z in (.312,1.862):
        t.box('DullIron',.353*hand,.117,z,.59,.056,.062,c=.79)
    t.box('Iron',-.373*hand,.118,.931,.149,.066,.163,c=.827)
    t.rod('Bronze',(-.373*hand,.142,1.026),(-.373*hand,.209,1.026),.032,n=7)
    pull = [(.071*cos(i*pi/4)-.373*hand,.209,.964+.071*sin(i*pi/4)) for i in range(9)]
    for a,b in zip(pull,pull[1:]):
        t.beam('Bronze',a,b,.021)


def loft(t,b,lot):
    w,d,h = lot.width,lot.depth,lot.height
    tall = h>5.
    # Top of the workshop always has an actual soffit.
    t.box('FloorBoard',0,-d/2,3.185,w-.031,d, .177,c=.694)
    t.box(lot.plaster,0,-d/2,3.36,w,d,h-3.36,c=.928,offset=True)
    b.box('Collision',0,-d/2,3.185,w,d,h-3.176)
    t.box('Wood',0,-d/2,3.195,w+.034,d+.178,.203,c=.784,grain=1)
    t.box('Cedar',0,-d/2,h-.201,w+.046,d+.263,.208,c=.882,grain=1)
    for j in range(5):
        x = w*(j-2)*.239
        t.box('Cedar',x,-d*.295,3.024,.114,d*.621,.169,c=.779,grain=2)
    if tall:
        # Different numbers of panes and a different shutter rhythm on
        # each exposure, especially the rear view from the arena.
        count = 3 if w>8.72 else 2
        for k,face in enumerate((t,t.sub(0,-d,a=180.))):
            for j in range(count):
                centre = ((j+.5)/count-.5)*w
                style = (0,0,0,1,-1,2)[face.rng.randrange(6)]
                shutter(face.sub(centre,0,4.118),1.113,min(h-4.642,1.487),style,
                        'OakRed' if lot.name in ('Reins','Oil') else 'Shutter')
            for j in range(count+1):
                x = ((j/count)-.5)*(w-.215)
                face.box('Cedar',x,.034,3.386,.12,.121,h-3.451,c=.783,grain=3)
            face.box('Cedar',0,.014,3.758,w,.116,.087,c=.81,grain=1)
    else:
        t.box('PaleBrick',0,.032,h-.357,w,.104,.113,c=.867)
    # Hip tiles meet at the party wall. The shopfront and rear eave
    # project further so heads of rafters actually carry their load.
    over = .378
    hipped_roof(t.sub(0,-d/2),w-2*over,d,h,over,.376 if tall else .449,
                .331 if lot.hand<0 else .441,lot.tile,proxy=b.sub(0,-d/2))
    for j in range(9):
        x = w*(j-4)*.107
        t.box('Wood',x,.154,h-.141,.116,.439,.162,c=.724,grain=2)


def canopy(t,b,lot):
    """Joined canvas strips sag between the wall plate and the outside rail."""
    w = lot.width-2.562
    hand = lot.hand
    shade = lot.canvas
    projection = 2.76 if lot.height>5 else 2.392
    t = t.sub(-hand*.94)
    b = b.sub(-hand*.94)
    if not shade:
        # A shorter rigid timber hood keeps the hot or dusty bays open.
        t.beam('FloorBoard',(0,.018,3.28),(0,1.32,2.84),w,.142,c=.845)
        for x in (-w*.451,w*.451):
            t.beam('Wood',(x,0,2.235),(x,1.094,2.842),.112,.149,c=.811)
        b.sub(a=90).profile('Collision',[(0,3.186),(1.32,2.76),(1.32,2.923),(0,3.358)],0.,w)
        return
    t.box('Cedar',0,projection,2.471,w+.268,.128,.131,c=.782,grain=1)
    t.box('Wood',0,.129,3.281,w+.163,.219,.159,c=.801,grain=1)
    for side in (-1,1):
        x = side*(w/2-.064)
        t.box('Limestone',x,projection,0,.256,.254,.24,.017,c=.837)
        t.box('WardMarmaraTimber',x,projection,.216,.121,.132,2.32,c=.811,grain=3)
        b.box('Collision',x,projection,0,.2,.202,2.58)
        t.box('Cedar',x,projection,2.369,.211,.215,.119,c=.752)
        t.beam('Cedar',(x,projection,1.959),(x-side*.626,projection,2.492),.094,.087,c=.775)
        t.beam('Cedar',(x,.147,3.295),(x,projection,2.528),.072,.061,c=.781)
        t.rod('Rope',(x,projection,2.303),(x,projection,2.366),.081,n=6)
    b.sub(a=90.).profile('Collision',[(0,3.253),(projection,2.412),
                                     (projection,2.641),(0,3.393)],0,w)
    edge = 'Flax' if shade!='Flax' else 'MilkCloth'
    dye = 'Saffron' if shade=='MilkCloth' else shade

    def point(j,k):
        f = j/12
        g = k/5
        y = .087+g*(projection-.061)
        z = 3.39-.755*g-.064*sin(g*pi)-.032*sin(f*pi)-.007*cos(j*pi)
        return (w*(f-.5),y,z)
    for j in range(12):
        m = edge if j in (1,10) or (j in (4,7) and lot.hand>0) else shade
        for k in range(5):
            corners = [point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1)]
            t.face(m,corners,.872)
            t.face(m,corners[::-1],.609)
        a,c = point(j,5),point(j+1,5)
        for depth,mat in ((.159,m),(.038,dye),(.047,edge)):
            u,v = [(x,y+.015,z-depth) for x,y,z in (a,c)]
            t.face(mat,[c,v,u,a],.72)
            t.face(mat,[a,u,v,c],.928)
            a,c = u,v


# Exposed ends only. The other gables abut a shop wall.
ENDS = dict(Reins=(1,), Beam=(-1,), Oven=(1,), Hoops=(-1,),
            Press=(-1,), Oil=(1,), Fruit=(-1,), Pots=(1,),
            Coils=(-1,1), Canvas=(-1,), Pitch=(1,))


def gallery(t,b,lot):
    """A short timber drying gallery on brackets, with a rug over the rail."""
    width = lot.width*.713
    side = lot.hand
    t = t.sub(x=side*.261)
    b = b.sub(x=side*.261)
    t.slab('FloorBoard',0,.441,3.672,width,.948,.121,c=.824)
    t.box('Cedar',0,.879,3.482,width+.193,.121,.173,c=.849,grain=1)
    b.box('Collision',0,.437,3.547,width,.948,.132)
    for i in range(5):
        x = (i-2.)*(width-.193)*.25
        t.box('Cedar',x,.858,3.575,.126,.133,.983,c=.877,grain=3)
        t.beam('Wood',(x,.079,3.198),(x,.816,3.532),.161,.115,c=.811)
    for s in (-1,1):
        t.box('Wood',width*.49*s,.448,4.417,.135,.912,.119,c=.825)
        t.box('Wood',width*.49*s,.448,3.923,.094,.911,.074,c=.797)
        b.box('Collision',width*.49*s,.452,3.659,.113,.871,.861)
    for z in (3.761,4.408):
        t.box('Wood',0,.862,z,width,.126,.126,c=.927,grain=1)
    b.box('Collision',0,.837,3.636,width,.117,.889)
    for i in range(16):
        x = (i/16.-.5)*(width-.192)
        t.beam('OldDoor',(x,.855,3.82),(x+width/17,.855,4.438),.055,.046,c=.839)
    if lot.name in ('Canvas','Oil','Loom'):
        rug = 'Flatweave'+str((ord(lot.name[-1])+1)%5)
        u = side*.582
        t.face(rug,[(u-.903,.968,3.436),(u-.905,.941,4.555),
                    (u+.867,.949,4.55),(u+.902,.989,3.447)],.923,
               uv=[(0,1),(0,0),(1,0),(1,1)])
        t.box('Flax',u,.885,4.526,1.788,.165,.033,c=.861)
    else:
        for i in range(3):
            x = .565*i-1.373
            t.instance('HerbPot0',x,.486,3.671,49*i,.889,limit=44.)
            t.instance('LeafBed1',x,.486,3.93,124*i,1.262,limit=59.)


def returns(t,lot):
    """Expose plaster, shutter openings and the footing on the free ends."""
    w,d,h = lot.width,lot.depth,lot.height
    for s in ENDS.get(lot.name,()):
        u = t.sub(s*w/2,-d/2,a=-90*s)
        u.box('Rubble',0,.031,0.,d,.101,.513,c=.781)
        u.box('OldBrick',0,.041,.496,d,.128,.206,c=.837)
        for j in (-1,1):
            u.box('Wood',j*(d*.5-.287),.036,.472,.171,.152,h-.617,c=.793,grain=3)
            shutter(u.sub(j*d*.222,0.,1.547),.835,.884,0,'OldDoor')
        if h>5.:
            for j in (-1,1):
                shutter(u.sub(j*d*.23,0.,4.168),.973,1.271,1 if j*s>0 else 0)
            u.box('OldBrick',0,.033,3.473,d,.124,.161,c=.777)
            u.box('Cedar',0,.048,3.599,d,.139,.108,c=.853,grain=1)
        # Supports for stacked strips stand clear of the public cut-through.
        if lot.name in ('Coils','Pitch','Oil','Pots','Canvas'):
            for i in (-1,1):
                u.box('Wood',1.23*i,.139,.66,.118,.227,.481,c=.762)
            for i in range(3):
                u.box('Cedar',.072*i,.163,1.114+.072*i,3.447+.143*i,.157,.068,c=.828,grain=1)


def shell(t,b,lot):
    """A real open bay beside a closed door. The full opening remains usable."""
    w,d,s,m = lot.width,lot.depth,lot.hand,lot.plaster
    depth = -lot.rear
    t.box(m,0,-(d+depth)/2,-.017,w,d-depth,3.254,c=.899,offset=True)
    b.box('Collision',0,-(d+depth)/2,-.019,w,d-depth,3.243)
    t.slab('HearthFlag',0,-depth*.5,.013,w-.25,depth,.073,c=.848)
    t.box('WardMarmaraPlaster',0,-depth+.007,.311,w-.338,.023,2.76,c=.864,offset=True)
    t.box('Rubble',0,-depth+.011,-.002,w-.18,.115,.429,c=.824)
    t.box('Cedar',0,-depth+.039,2.704,w-.152,.161,.156,c=.748,grain=1)
    t.box('Wood',0,-depth+.042,.397,w-.178,.141,.091,c=.77,grain=1)
    for j in (-1,1):
        t.box('Wood',j*w*.407,-depth+.027,.38,.149,.173,2.692,c=.762,grain=3)
    # Storage is private beyond this inner threshold.
    t.box('OldDoor',0,-depth+.079,.03,1.127,.129,2.17,c=.667,grain=3)
    t.box('Wood',0,-depth+.096,2.19,1.593,.298,.19,c=.725,grain=1)
    for x in (-.619,.619):
        t.box('Cedar',x,-depth+.098,0,.124,.194,2.299,c=.759,grain=3)
    t.box('Iron',.357,-depth+.166,.941,.293,.083,.064,c=.755)
    t.box('Limestone',0,-depth+.139,.012,1.521,.513,.106,c=.761)
    b.box('Collision',0,-depth+.06,0,1.41,.284,2.26)
    for side in (-1,1):
        x = side*(w/2-.161)
        t.box(m,x,-depth/2,-.002,.322,depth,3.216,c=.843,offset=True)
        b.box('Collision',x,-depth/2,-.015,.321,depth,3.206)
        t.box('Wood',x,.031,.129,.228,.231,3.072,c=.748,grain=3)
        t.box('Rubble',x,-depth/2,0,.39,depth,.471,c=.832)
        t.box('Cedar',x,-depth/2,.454,.402,depth,.079,c=.783,grain=2)
        t.box('Wood',x,-depth/2,2.709,.498,depth,.119,c=.712,grain=2)
        for j in (1,2):
            t.box('Cedar',x-side*.147,-depth*j/3,.453,.213,.146,2.339,c=.795,grain=3)
        t.box('Rubble',x,.053,.001,.342,.33,.42,c=.835)
    t.box(m,s*(w/2-1.258),-.153,.001,2.103,.306,3.207,c=.928,offset=True)
    b.box('Collision',s*(w/2-1.258),-.087,0,2.103,.479,3.199)
    door(t.sub(s*(w/2-1.264)),s)
    t.box('Cedar',s*(w/2-2.264),.013,.002,.201,.279,3.226,c=.819,grain=3)
    t.box('Wood',0,.025,2.895,w,.318,.307,c=.793,grain=1)
    t.box('PaleBrick',0,-d-.035,.336,w,.111,.222,c=.887)
    t.box('Rubble',0,-d+.046,-.012,w,.235,.371,c=.712)
    for x in (-.286*w,.286*w):
        shutter(t.sub(x,-d,1.413,180),.806,.851,0,'OldDoor')
    loft(t,b,lot)
    canopy(t,b,lot)
    returns(t,lot)
    if lot.name in ('Reins','Loom','Oil','Canvas','Pitch'):
        gallery(t,b,lot)
