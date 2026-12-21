"""A low tiled ridge over an open span of king-post timber trusses.

The reference section D–02 fixes the tie at 9.2 m and ridge at 12.2 m.
Window and truss spacing, timber sizes and roof finishes are interpretation.
"""
from math import cos, sin, pi, hypot


WEST,EAST,EAVE=-9.638,9.186,8.657
WIDTH=EAST-WEST
PITCH=.348
RIDGE=12.094
SOFFIT=11.939


def _height(y):
    return RIDGE-abs(y)*PITCH


def _tile_end(f, x):
    """The first tile of each run is actually hollow at the eaves."""
    tip=EAVE+f.rng.uniform(.018,.049)
    b=tip-.425
    tint=f.rng.uniform(.69,.99)

    def arc(j,y,r):
        a=pi*j/6
        return x+cos(a)*r,y,_height(y)+sin(a)*r-.026

    for i in range(6):
        # Outer surface, interior of the hollow rib, visible lip.
        a,d=arc(i,tip,.082),arc(i+1,tip,.082)
        u,v=arc(i,tip,.059),arc(i+1,tip,.059)
        f.face('RoofClay',[d,arc(i+1,b,.069),arc(i,b,.069),a],tint)
        f.face('RoofClay',[u,arc(i,b,.052),arc(i+1,b,.052),v],.418)
        f.face('RoofClay',[u,v,d,a],tint)


def _cover(p,q):
    # Local Y always runs downhill. Register the final three-dimensional
    # covers with the half-tile phase and twelve ribs of the pan texture.
    for side in (-1,1):
        f=p.sub(a=0 if side>0 else 180)
        x0,x1=(WEST,EAST) if side>0 else (-EAST,-WEST)
        e=_height(EAVE)
        top=[(x0,0,RIDGE),(x1,0,RIDGE),(x1,EAVE,e),(x0,EAVE,e)]
        low=[(x,y,z-(RIDGE-SOFFIT)) for x,y,z in top]
        depth=hypot(EAVE,RIDGE-e)
        a=.5/12
        f.face('PanCovers',top,.89,[(a,0),(a+4.5,0),(a+4.5,depth/4.2),(a,depth/4.2)])
        f.face('Cedar',low[::-1],.715,[(depth/.48,0),(depth/.48,WIDTH/1.81),
                                        (0,WIDTH/1.81),(0,0)])
        for j in (1,2,3):
            k=(j+1)%4
            f.face('Wood',[low[j],low[k],top[k],top[j]],.66)
        f.box('PalaceOak',(x0+x1)*.5,EAVE-.034,e-.207,WIDTH-.048,.087,.16,c=.88,grain=1)
        f.box('RoofClay',(x0+x1)*.5,EAVE,e-.046,WIDTH-.057,.036,.045,c=.82)
        for i in range(54):
            _tile_end(f,x0+WIDTH*(i+.5)/54)
        # Long purlins notched above the individual rafter pairs.
        for j in range(1,9):
            y=j*.934
            f.box('Cedar',(x0+x1)*.5,y,SOFFIT-PITCH*y-.138,
                  WIDTH-.19,.139,.149,c=f.rng.uniform(.74,.92),grain=1,offset=True)

    for i in range(40):
        x=WEST+WIDTH*(i+.5)/40.
        f=p.sub(x,0,12.026,90)
        section=[(.174*cos(pi*j/9),.174*sin(pi*j/9)) for j in range(10)]
        section+=[(-.174,-.026),(.174,-.026)]
        f.profile('RoofClay',section,0,WIDTH/40.-.003,c=f.rng.uniform(.77,.99))
    # Make the slopes solid for loose objects from the court and cameras
    # above, without putting a flat invisible surface across the rafters.
    g=q.sub((WEST+EAST)*.5,0,0,90)
    for s in (-1,1):
        h=_height(EAVE)
        g.profile('Collision',[(0,RIDGE),(s*EAVE,h),(s*EAVE,h-.153),
                               (0,SOFFIT)],0,WIDTH)


def _truss(p,x):
    f=p.sub(x,0)
    f.box('PalaceOak',0,0,9.031,.327,15.238,.338,.011,c=.87,grain=2,offset=True)
    f.box('Cedar',0,0,9.287,.276,.265,2.579,.011,c=.978,grain=3,offset=True)
    for s in (-1,1):
        f.beam('PalaceOak',(0,0,11.715),(0,s*7.714,9.025),.283+.005*s,.259,c=.846)
        f.beam('Cedar',(0,0,9.345),(0,s*3.67,10.406),.192+.004*s,.197,c=.92)
        f.beam('Cedar',(0,s*3.67,9.319),(0,s*3.67,10.466),.202,.219,c=.72)
        f.beam('Cedar',(0,s*3.67,9.344),(0,s*5.78,9.665),.141,.168,c=.77)
        # Ends of the tie bear on stepped consoles between the windows.
        f.box('Pavonazzetto',0,s*7.692,8.588,.441,.363,.221,.019,c=.822)
        f.box('MarbleCut',0,s*7.633,8.793,.511,.528,.253,.017,c=.901)
        f.beam('PalaceOak',(0,s*7.663,8.376),(0,s*6.87,9.10),.165,.166,c=.781)
    for y in (-6.96,-3.67,0.,3.67,6.96):
        f.box('UmberBronze',0,y,9.006,.358,.097,.386,c=.52)
        for s in (-1,1):
            f.rod('Bronze',(s*.168,y,9.21),(s*.199,y,9.21),.026,c=.67,n=7,end=.79)


def roof(p,q):
    # The gallery owns the east wall up to 9.20 m. Its tie continues
    # under a set-back gable. Only the roof cover crosses the joint.
    for x,d in ((-9.,.535),(8.727,.444)):
        f=p.sub(x,0,0,90)
        c=q.sub(x,0,0,90)
        section=[(-8.039,9.193),(0,11.991),(8.039,9.193)]
        f.profile('Limestone',section,0,d,c=.94)
        c.profile('Collision',section,0,d)
        # Recess the outer side inside the masonry. The timber stands
        # proud on the interior only, clear of the plane of each gable.
        offset=.096 if x>0 else -.096
        for sign in (-1,1):
            f.beam('Cedar',(0,offset,11.812),(sign*7.866,offset,9.077),d+.124,.156,c=.91)
    p.box('PalaceOak',-.073,0,11.626,17.611,.285,.235,.008,c=.815,grain=1)
    for j in range(-12,13):
        x=j*.625
        if j%4==0:
            _truss(p,x)
        else:
            for s in (-1,1):
                p.beam('Cedar',(x,0,11.79),(x,s*7.94,9.033),.116,.118,
                       c=p.rng.uniform(.612,.893),uvseed=p.rng.random())
    for x in (-8.338,8.338):
        for s in (-1,1):
            p.beam('Cedar',(x,0,11.754),(x,s*7.94,9.0),.151,.164,c=.769)
    _cover(p,q)
