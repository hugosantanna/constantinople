"""Substructures beneath St George, east of the garden reservoir.

X east, Y south. The central pier belongs to the lower church support only.
The conjectural stair, oil cups and vault door are for the resident's walk.
"""
from math import cos, sin, sqrt, pi, tau
from itertools import product

from mason import unit
from monastery_craft import (solid, floor, stairs, arch_bay, barrel, column,
                              pendant, hoop, star, tube, STONE, WALL, BRICK, TIMBER)
from monastery_site import (pair, frame, finish, at, lamp, point, UPPER, COURT,
                            CISTERN, CRYPT, SOUTH, BEARING)

ENTRY = (-16., 22., 0.)
STEP = (-2.55, -9.68, CRYPT)
RETURN = (-2.55, -.8, CRYPT)
DESCENT = (ENTRY,(-16.,27.4,-2.5),(-16.,28.75,-2.5),(-16.,34.15,-5.),
           (-16.,35.5,-5.),(-16.,40.9,SOUTH),(-16.,41.3,SOUTH))
LOWER = (DESCENT[-1],(-13.86,41.26,SOUTH),(-9.3,40.2,SOUTH),(0.,40.,SOUTH),
         (0.,34.,SOUTH),(-2.56,31.3,SOUTH),(-2.55,19.65,SOUTH),
         (-2.55,15.45,CRYPT),(-2.55,8.1,CRYPT),RETURN,STEP)
WATER_WALK = ((-58.,9.,UPPER),(-60.,9.,UPPER),(-66.4,9.,-.625),(-67.92,9.,-.625),
              (-74.32,9.,CISTERN),(COURT-7.,9.,CISTERN),(COURT-7.,0.,CISTERN),
              (COURT+10.,0.,CISTERN))
COLD='GroveVaultAshlar02'
WET='GroveWetFlags'
LINING='FG_Cistern'


def sail(p,w,d,z,h,material=BRICK,n=12):
    """The intrados of a dome on a rectangle, trimmed by four vertical planes."""
    def sample(i,j):
        x=2.*i/n-1.
        y=2.*j/n-1.
        r=sqrt(max(0.,1.-(x*x+y*y)*.5))
        return ((w*.5*x,d*.5*y,z+r*h),
                unit((-h*x/w,-h*y/d,-r)),(.5*x*w/2.8,.5*y*d/2.8))
    grid=[[sample(i,j) for j in range(n+1)]for i in range(n+1)]
    for i,j in product(range(n),repeat=2):
        # Four triangular ends resolve the change in curvature near the springs.
        a,b,c,e=grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]
        for tri in ((a,b,c),(a,c,e)):
            pts,norms,uv=zip(*tri)
            p.face(material,pts,.895,uv,norms)


def lip(p,x,y,w,z,depth,top,m=BRICK):
    p.arch(m,x,y,z,w/2.,depth,.219,rise=top,n=18,c=.791)
    p.arch('TideLimestone',x,y,z,w/2.+.22,depth+.025,.076,rise=top+.22,c=.84)


def side(piece,x,y,angle,width,z=0.,height=2.73,mat=WALL):
    """Recessed lamp shelf. The cup hangs clear of the flame."""
    p=piece.sub(x,y,z,angle)
    p.box(mat,0.,.021,height-1.237,.846,.175,.957,c=.816)
    p.arch(BRICK,0.,.032,height-.28,.29,.188,.134,n=12)
    p.box('GroveSoot',0.,.115,height-1.042,.404,.024,.715,c=.65)
    p.slab('TideLimestone',0.,.195,height-.99,.558,.496,.096,.013,c=.851)
    p.beam('Iron',(0.,.015,height-1.42),(0.,.368,height-1.02),.033)
    at(p,'LampDish',0,.298,height-.983,scale=.836,limit=56.)
    lamp(p,0,.491,height-.756,lumens=int(width),radius=438,temperature=2180)


def service_stair():
    p,q=pair('ConduitSteps')
    # The upper stairs descend west. Leave an opening into the long aisle.
    for start,level in ((-66.4,-.625),(-74.32,CISTERN)):
        stairs(p.sub(start,9.,level,-90.),q.sub(start,9.,level,-90.),3.4,2.725,6.4,16,'TideSteps')
    floor(p,q,WET,-67.16,9.,-.625,1.52,3.4)
    floor(p,q,WET,-76.13,9.,CISTERN,3.62,3.4)
    floor(p,q,WET,COURT-7.,6.275,CISTERN,3.496,2.11)
    solid(p,q,LINING,-78.113,9.,CISTERN,.536,4.26,5.33)
    solid(p,q,BRICK,-68.92,10.97,CISTERN,18.08,.54,5.33)
    for u,a in ((-77.99,COURT-8.748),(COURT-5.252,-59.891)):
        solid(p,q,BRICK,(u+a)/2,7.02,CISTERN,a-u,.56,5.33)
    for x in (COURT-8.972,COURT-5.028):
        solid(p,q,WALL,x,6.268,CISTERN,.448,2.371,5.33)
    barrel(p.sub(COURT-7.,6.395,CISTERN),3.496,2.48,2.35,1.019)
    side(p,-72.7,7.31,0.,100.,CISTERN,3.73)
    side(p,-77.825,8.83,-90.,81.,CISTERN,2.8)
    finish(p,q)


def reservoir():
    p,q=pair('CourtReservoir')
    # The axial walk is a narrow ledge between two pools. The cross ledge
    # is offset from the impost columns to give a continuous inspection route.
    a,b=p.sub(COURT,0.,CISTERN),q.sub(COURT,0.,CISTERN)
    floor(a,b,LINING,0.,0.,-.061,24.5,10.5,.29,.82)
    for side_y in (-1.,1.):
        for lo,hi in ((-12.25,-7.986),(-6.014,12.25)):
            a.slab('GroveRainPool',(lo+hi)*.5,side_y*3.035,-.032,hi-lo,4.442,.02,c=.91)
    a.slab(WET,0,0,.003,24.5,1.712,.093,.01,c=.812)
    for y in (-3.05,3.05):
        a.slab(WET,-7.,y,.002,2.,4.405,.093,.008,c=.89)
    b.slab('Collision',0.,0.,0.,24.5,10.5,.085)
    for x in (-12.617,12.617):
        solid(a,b,LINING,x,0.,0.,.734,11.48,5.186)
    for y in (-5.58,5.58):
        for l,r in ([(-12.25,12.25)] if y<0 else [(-12.25,-8.748),(-5.252,12.25)]):
            solid(a,b,LINING,(l+r)*.5,y,0.,r-l,.66,5.186)
            for z in (1.035,1.176,2.951):
                a.box('TideMossFace',(l+r)*.5,y*.938,z,r-l,.042,.067,c=.621)
    arch_bay(a.sub(-7,5.58),b.sub(-7,5.58),3.496,.66,2.354,5.18,rise=1.051)
    for i in range(6):
        for y in (-1.75,1.75):
            x=(i-2.5)*3.5
            column(a,b,x,y,0.,2.69,.226,cap='Impost',colour=.745)
            a.slab('TideLimestone',x,y,.08,.764,.764,.144,.019,c=.83)
            a.ring('GroveVerdigris',x,y,.446,.234,.017,n=14)
    vault=frame('Sail')
    sail(vault,3.504,3.504,0.,2.19)
    for ang in (0,90):lip(vault.sub(a=ang),0.,-1.75,3.296,-.015,.298,1.431)
    vault.mesh.save(False)
    for i in range(7):
        for j in range(3):
            at(a,'FH_GeorgeSail',(i-3)*3.5,(j-1)*3.5,2.69)
    for x in (-10.5,-3.5,3.5,10.5):
        a.box(BRICK,x,5.211,1.111,.429,.131,1.552)
        for sign in (-1,1):
            side(a,x,sign*5.24,180 if sign>0 else 0,89. if sign>0 else 62.)
    for x in (-8.75,1.75,8.75):
        pendant(a,x,-.56,2.616,4.33,.779,91,456)
    # Supply pipe and a covered draw-hole with iron throat.
    for x,y in ((-8.75,-3.5),(8.75,3.5)):
        a.lathe('GroveVerdigris',x,y,4.,[(0.,.294),(.109,.297),(.178,.231),(.906,.226)],n=20)
        a.ring('Bronze',x,y,4.066,.296,.018)
        a.drum('Dark',x,y,3.991,.254,.019)
        for j in (-1,0,1):
            a.rod('Iron',(x+j*.111,y-.218,3.989),(x+j*.111,y+.218,3.989),.014,n=7)
    finish(p,q)
    service_stair()
    return dict(columns=12,sails=21,bays=[7,3],walk=[point(*v)for v in WATER_WALK])


def stair_hall():
    p,q=pair('Descent')
    for i,(end,z) in enumerate(((27.4,-2.5),(34.15,-5.),(40.9,SOUTH))):
        stairs(p.sub(-16.,end,z,180),q.sub(-16.,end,z,180),3.6,2.50,5.40,15,'TideSteps')
        if i<2:floor(p,q,'TideSteps',-16.,end+.675,z,3.6,1.35,.32)
    floor(p,q,'TideSteps',-16.,21.70,0.,3.60,.60)
    floor(p,q,WET,-16.,41.70,SOUTH,3.60,1.60,.26)
    # Do not trap the walker in the stair aperture. Continue the bottom landing
    # under the last five treads on the east side only after the pitch ends.
    floor(p,q,WET,-13.204,40.5,SOUTH,1.992,4.18)
    solid(p,q,COLD,-18.112,31.55,SOUTH,.624,22.05,7.48)
    solid(p,q,COLD,-13.89,29.466,SOUTH,.62,17.952,7.48)
    solid(p,q,COLD,-16.,42.83,SOUTH,4.77,.66,7.44)
    solid(p,q,COLD,-14.,40.47,SOUTH+3.84,.4,4.082,3.52)
    barrel(p.sub(-13.174,40.47,SOUTH,90),4.086,2.44,2.109,1.66)
    for j,(y,z) in enumerate(((25.,-1.36),(31.1,-3.57),(38.18,-6.14),(41.49,SOUTH))):
        side(p,-17.798,y,-90,94.,z,2.6)
    for x in (-17.682,-14.318):
        s=1 if x<-16. else -1
        for y,z in ((22.,0.),(28.75,-2.5),(35.5,-5.)):
            p.rod('Iron',(x,y,z+.976),(x,y+5.4,z-1.524),.032,n=10)
            for j in (0,5,10,15):
                h=z+.976-j/6.
                p.rod('Bronze',(x-.141*s,y+j*.36,h-.191),(x,y+j*.36,h),.018,n=6)
            if y<35.:p.rod('Iron',(x,y+5.4,z-1.524),(x,y+6.75,z-1.524),.032,n=10)
    finish(p,q)

def split_wall(p,q,l,r,centre,thickness,span,spring,top,rise,m=COLD):
    """A connecting aperture through a pier or wall, centred at (centre,0)."""
    for u,v in ((l,centre-span*.5),(centre+span*.5,r)):
        if v>u+.001:solid(p,q,m,(u+v)*.5,0.,0.,v-u,thickness,top,c=.89)
    arch_bay(p.sub(centre),q.sub(centre),span,thickness,spring,top,rise,m=BRICK,
             sides=(-1,1),trim='TideLimestone')


def sextet():
    # The hall is divided longitudinally. Its six baldachins sit below the
    # main garden. A single central passage lets the visitor cross the spine.
    a,b=pair('SixBays')
    p=a.sub(0,37.25,SOUTH)
    q=b.sub(0,37.25,SOUTH)
    floor(p,q,WET,0.,0.,0.,24.45,12.,.307,.771)
    solid(p,q,COLD,12.576,0.,0.,.702,12.78,7.19)
    solid(p,q,WALL,0,6.367,0.,25.86,.734,7.19)
    split_wall(p.sub(-12.626,0.,0.,90.),q.sub(-12.626,0.,0.,90.),
               -6.,6.,3.35,.802,3.39,2.1,7.19,1.327)
    split_wall(p.sub(0,-6.39),q.sub(0,-6.39),-12.94,12.94,-2.55,.78,3.5,2.09,7.19,1.546)
    split_wall(p,q,-12.225,12.225,0.,1.136,3.43,2.174,7.19,1.51)
    for sign in (-1.,1.):
        for i in (-1.,0.,1.):
            x=i*8.15
            t=p.sub(x,sign*3.284)
            sail(t,8.157,5.439,2.637,4.157,WALL,18)
            for e in (-1,1):
                lip(t,0.,e*2.5,7.715,2.61,.437,2.918)
            for j in range(5):
                # Toothed brick key at the edge of the impost band.
                t.box('TideOldBrick',j*1.103-2.21,sign*2.685,2.498,.947,.121,.132,.017,c=.79)
            pendant(t,.6,sign*.437,2.858,6.717,.948,67 if i else 126,553)
            side(p,x,sign*5.963,180 if sign>0 else 0,93.)
        for x in (-4.075,4.075):
            for y in (.703,5.77):
                solid(p,q,WALL,x,sign*y,.0,.914,.917,3.47,.023,c=.819)
                p.slab('TideLimestone',x,y*sign,2.702,1.139,1.094,.186,.016,c=.865)
                p.slab('TideLimestone',x,y*sign,.39,1.02,1.07,.476,.021,c=.62)
            t=p.sub(x,sign*3.284,0.,90)
            t.spandrel(WALL,0.,0.,2.61,2.219,.86,6.95,18,c=.76,rise=2.815)
            for side_x in (-1.,1.):
                g=t.sub(0.,side_x*.453,0.,0 if side_x>0 else 180)
                g.voussoirs(BRICK,0.,0.,2.606,2.179,.147,.32,17,'TideLimestone',
                             every=5,c=.82,rise=2.762)
    # The outside bays bear discarded timber braces and scored stones.
    for x,y,ang in ((9.26,-3.88,23.),(7.73,1.571,105.),(-10.24,-4.682,-13.)):
        g=p.sub(x,y,0.,ang)
        q.sub(x,y,0.,ang).box('Collision',0,0,0,2.25,1.37,.812)
        for i in range(9):
            g.box(TIMBER,0.,(i%3-1)*.31,i//3*.201,2.2-abs(i-3)*.05,.271,.193,.013,c=.68,grain=1)
        for j in (-1,1):
            g.box('TideRubble',j*.648,.251,.604,.636,.738,.322,.048,c=.798)
            g.box(BRICK,j*.752,.265,.921,.47,.526,.136,.024,c=.866)
    finish(a,b)


def gallery():
    a,b=pair('SouthPassage')
    p=a.sub(-2.55,0.,SOUTH)
    q=b.sub(-2.55,0.,SOUTH)
    floor(p,q,WET,0.,25.45,0.,3.5,11.6,.258)
    stairs(p.sub(0,19.65,0.,180.),q.sub(0,19.65,0.,180.),3.5,1.5,4.2,10,'TideSteps')
    floor(p,q,WET,0.,13.717,1.5,3.5,3.466,.249)
    for sx in (-1.,1.):
        solid(p,q,COLD,sx*2.209,21.594,0.,.918,19.3,5.876,c=.87)
    barrel(p.sub(0.,21.625),3.52,19.25,3.609,1.82,m=WALL)
    for i in range(6):
        y=12.607+i*3.41
        for sign in (-1.,1.):
            p.box(BRICK,sign*1.702,y,0.,.247,.498,3.635,.017,c=.896)
            p.slab('TideLimestone',sign*1.668,y,3.642,.302,.587,.214,.019,c=.812)
            p.slab('TideLimestone',sign*1.668,y,.379,.304,.608,.467,.023,c=.741)
        p.voussoirs(BRICK,0.,y,3.601,1.545,.441,.248,n=17,accent='TidePaleBrick',every=4,rise=1.659)
        if i<5:
            x=1 if i%2 else -1
            side(p,x*1.75,y+1.756,90*x,72. if i!=2 else 46.,
                 max(0.,min(1.5,(19.65-y-1.756)/2.8)),2.61)
    for s in (-1,1):
        p.rod('GroveVerdigris',(s*1.483,19.565,.326),(s*1.483,31.204,.326),.068,n=10)
        for j in range(9):
            p.box('Iron',s*1.612,20.074+j*1.302,.296,.314,.064,.16,.012)
    finish(a,b)


def threshold(p,q):
    """Relief of the bell-shaped weight on the closed, optional arena door."""
    p.box('TideOldDoor',0.,.015,0.,2.173,.193,2.476,.024,c=.756)
    q.box('Collision',0.,.015,0.,2.173,.193,2.476)
    for s in (-1,1):
        t=p.sub(s*.541,.108)
        for i in range(5):
            t.box(TIMBER,(i-2)*.205,.019,.064,.2,.076,2.352,.009,c=.64+.061*(i%3),grain=3)
        for h in (.169,.501,1.952,2.275):
            t.box('Iron',0,.06,h,1.037,.047,.107,.008)
            for j in range(4):t.round('Bronze',.292*j-.438,.084,h+.031,.026,.046,n=8)
        p.box('TideLimestone',s*1.242,.028,0.,.311,.407,2.486,.021,c=.81)
        p.slab(STONE,s*1.242,.064,2.5,.381,.455,.154,.022,c=.827)
        hoop(t,'GroveVerdigris',0,.11,1.236,.404,.028,.94,28,7)
        t.drum('Bronze',0.,.121,1.269,.188,.093,n=17,top=.099)
        t.lathe('Bronze',0,.123,1.075,[(0,.19),(.058,.19),(.113,.131),(.233,.107),(.305,.048)],n=21)
        t.round('Gilt',0,.145,1.024,.052,n=9)
        t.rod('Iron',(-.234,.091,1.416),(.234,.091,1.416),.034,n=8)
        hoop(t,'Bronze',-s*.322,.174,.841,.098,.015,n=17)
    p.box('GroveSoot',0.,0.,2.472,2.171,.154,1.137,c=.69)
    p.arch(COLD,0.,.188,2.501,1.086,.34,.339)
    p.voussoirs(BRICK,0.,.343,2.503,1.089,.131,.339,n=17,accent='TideLimestone',every=3)
    star(p,0.,.13,2.947,.295,m='GroveVerdigris')
    p.box('Iron',0,.164,.051,.048,.096,2.4)
    p.slab('GroveQuoin',0,.071,.054,2.662,.827,.096,.013,c=.889)
    pendant(p,-1.405,.509,1.794,3.285,.811,99,363)
    pendant(p,1.405,.509,1.794,3.285,.811,87,363)


def support():
    # Four vaults above the central 10 m square with an extra cross-shaped
    # pier absent at church level. Each arm continues into paired chambers.
    a,b=pair('UnderChurch')
    p=a.sub(z=CRYPT)
    q=b.sub(z=CRYPT)
    floor(p,q,'GroveWetFlags',0,0.,0.,21.25,24.,.387,.863)
    for w,d in ((1.71,.927),(.927,1.71)):
        solid(p,q,WALL,0.,0.,0.,w,d,5.7,c=.864)
        p.slab('TideLimestone',0.,0.,2.577,w+.192,d+.158,.207,.018,c=.799)
        p.slab(COLD,0.,0.,.381,w+.171,d+.141,.381,.038,c=.714)
    for sx,sy in product((-1,1),repeat=2):
        g=p.sub(2.923*sx,2.923*sy)
        sail(g,4.167,4.167,2.467,2.298)
        for ang in range(0,360,90):
            lip(g.sub(a=ang),0,1.998,4.,2.409,.232,1.603)
        solid(p,q,WALL,sx*4.716,sy*4.73,0.,1.214,1.244,5.7,c=.801)
        p.slab('TideLimestone',sx*4.716,sy*4.73,2.547,1.389,1.474,.195,.018,c=.76)
    p.box(WALL,0,0,2.553,1.764,1.764,3.09,c=.79)
    for angle,span in ((0,7.),(90,5.62),(180,5.52),(270,5.62)):
        t=p.sub(a=angle)
        k=q.sub(a=angle)
        solid(t,k,WALL,0.,5.373,0.,1.602,2.18,5.628,.046,c=.837)
        solid(t,k,WALL,0.,5.1+span*.5,0.,.98,span-.2,5.7,c=.82)
        for s in (-1.,1.):
            # The central shell bears on the side chambers through arches.
            arch_bay(t.sub(s*2.55,5.11),k.sub(s*2.55,5.11),3.502,1.185,
                     2.248,5.648,1.046,trim='TideLimestone')
            if angle<180:
                arch_bay(t.sub(s*2.55,0),k.sub(s*2.55,0),3.562,1.706,
                         2.548,5.65,1.543,trim='TideLimestone')
            barrel(t.sub(s*2.55,5.+span*.5),3.75,span,2.364,1.476)
            if angle!=0 or s>0:
                stop=5.+span
                solid(t,k,COLD,s*2.625,stop+.149,0.,4.249,.466,5.663,c=.858)
                if angle!=180:side(t,s*2.57,stop-.106,180,73.)
            solid(t,k,WALL,s*4.952,5.0+span*.5,0.,1.312,span,5.666,c=.837)
            if s>0:pendant(t,s*2.467,3.187,2.445,4.246,.786,87,467)
        # Four octagonal corner compartments. The rubble core is solid.
        corner=t.sub(7.948,7.938)
        hull=k.sub(7.948,7.938)
        for n in range(8):
            h=corner.sub(a=45*n)
            c=hull.sub(a=45*n)
            solid(h,c,BRICK,0,2.384,0.,1.98,.442,5.61,c=.72)
        corner.lathe(WALL,0.,0.,2.323,
               [(2.145*sin(.5*pi*i/14),max(.015,2.367*cos(.5*pi*i/14))) for i in range(14,-1,-1)],
               n=8,a=22.5,c=.74,caps=False)
    split_wall(p.sub(0,11.859),q.sub(0,11.859),-5.,4.8,-2.55,.574,3.5,2.146,5.66,1.147)
    threshold(p.sub(STEP[0],-10.37),q.sub(STEP[0],-10.37))
    finish(a,b)


def build():
    tank=reservoir()
    stair_hall()
    sextet()
    gallery()
    support()
    return dict(tank=tank,level=CRYPT,lower=SOUTH,
                stair=point(*ENTRY),approach=point(*RETURN),door=point(*STEP),yaw=BEARING-90,
                walk=[point(*v)for v in DESCENT+LOWER[1:]])
