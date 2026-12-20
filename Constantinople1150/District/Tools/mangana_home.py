"""A fictional Vines Lane household in the First Hill overlay. All units are metres."""
from math import dist

import stonework as sw
from house import hardware, hipped_roof
from mason import Frame

CENTRE = (238.6864566, -52.5850988)
FLOOR = .16
UP = 3.2
EAVES = 6.32
DOOR = 2.34
LANDING = -2.54
FOOT = 2.16
RUN = FOOT-LANDING
STAIR_Y = -2.08
START = (1.48, .2, UP)
BED = (3.44, 1.49, UP)
CHEST = (1.05, 2.42, UP)


def site(lots):
    # Fail on a moved or renumbered street. Never take the next free plot.
    homes=[h for h in lots if dist((h.x,h.y),CENTRE)<.01]
    if len(homes)!=1:
        raise ValueError('Re-survey the Vines Lane house')
    h=homes[0]
    if not (h.ward=='Cypress' and h.front and h.kind==5 and h.levels==2
            and abs(h.w*9.-9.48)<.02 and abs(h.d*7.-6.46)<.02):
        raise ValueError('Unexpected house frontage')
    return h


def clear_sill(h,actor):
    if actor[0] not in ('GroveGrass','GroveBramble','GroveRush','GroveFern'):
        return False
    p=h.frame()
    x,y=actor[1]-h.x,actor[2]-h.y
    return abs(p.c*x+p.s*y-DOOR)<1.38 and 3.2<p.c*y-p.s*x<5.24


def block(p,q,m,x,y,z,w,d,h):
    p.box(m,x,y,z,w,d,h,c=.97)
    q.box('Collision',x,y,z,w,d,h)


def wall(p,q,w,openings,plaster,height):
    """The facing and the proxy use the same reveals, including the stair windows."""
    left=-w*.5
    for x,width,sill,head in openings:
        edge=x-width*.5
        block(p,q,plaster,(left+edge)*.5,0,0,edge-left,.32,height)
        if sill:
            block(p,q,plaster,x,0,0,width,.32,sill)
            p.slab('Limestone',x,0,sill+.019,width+.203,.53,.113,.011,c=.86)
            for side in (-1,1):
                p.box('Cedar',x+side*(width*.5-.022),0,sill,.067,.329,head-sill,.005,c=.77,grain=3)
                p.rod('Iron',(x+side*width*.281,.035,sill),(x+side*width*.281,.035,head),.014,n=8)
            p.rod('Iron',(x-width*.5,.028,sill+.318),(x+width*.5,.028,sill+.318),.015)
            p.box('PeelWood',x,-.171,head-.03,width+.229,.105,.126,.009,c=.84,grain=1)
        block(p,q,plaster,x,0,head,width,.32,height-head)
        p.box('Cedar',x,.162,head-.027,width+.29,.16,.143,.009,c=.85,grain=1)
        left=x+width*.5
    block(p,q,plaster,(left+w*.5)*.5,0,0,w*.5-left,.32,height)
    for z,m,h in ((.04,'Cedar',.142),(height-.19,'Wood',.19)):
        if not z>.1 and any(a[2]==0 for a in openings):
            continue
        p.box(m,0,0,z,w,.385,h,.008,c=.74,grain=1)
    for x,_,sill,z in openings:
        if sill:
            sw.lamp(p.pt(x,-.32,(sill+z)*.5),'ShopDay',43,356,5980)


def shell(p,q):
    block(p,q,'Rubble',0,0,-1.78,9.48,6.46,1.59)
    p.slab('PaleFlags',0,0,0,9.47,6.45,.19,.011,c=.84)
    q.slab('Collision',0,0,0,9.47,6.45,.2)
    p.box('Limestone',0,0,-.276,9.53,6.51,.118,.013,c=.74)
    for upper in (False,True):
        z=UP if upper else 0.
        facades=[
            (0.,3.06,0.,9.44, [(-2.77,1.22,.81,2.33),(-.42,1.22,.81,2.33),(2.,1.08,.92,2.33)]
             if upper else [(-2.433,.846,1.062,2.184),(0.,.846,1.062,2.184),(DOOR,1.86,0.,2.503)]),
            (0.,-3.06,180.,9.44, [(-2.86,1.07,1.11,2.29),(.45,1.03,1.11,2.29)] if upper else []),
            (-4.56,0.,90.,5.8,[(1.83,.96,.96,2.22)] if upper else []),
            (4.56,0.,-90.,5.8,[(1.72,1.14,1.13,2.24)] if upper else [(-1.22,1.31,1.,2.26)])]
        for x,y,yaw,w,holes in facades:
            f=p.sub(x,y,z,yaw)
            wall(f,q.sub(x,y,z,yaw),w,holes,'WardEastPlaster' if upper else 'Cream',
                 EAVES-UP if upper else UP)
            for side in (-1,1):
                f.box('Wood',side*(w*.5-.117),.158,.0,.157,.153,3.12,.012,c=.83,grain=3)
            if upper:
                for i in range(1,round(w/.65)):
                    f.box('Cedar',w*(i/round(w/.65)-.5),.197,-.247,.117,.399,.168,.007,c=.65,grain=2)
        # Exposed uprights above the shop front.
        if upper:
            for x in (-3.92,-1.62,.79,3.31):
                p.box('Cedar',x,3.228,z,.118,.137,3.07,.008,c=.75,grain=3)
            for x in (-2.77,-.42,2.):
                for s in (-1,1):
                    p.beam('Wood',(x+s*.459,3.237,UP+.727),(x,3.237,UP+.143),.086,.087,c=.74)
        else:
            for x in (-3.72,-1.23,1.063,3.68):
                p.box('Cedar',x,3.228,.01,.163,.128,3.09,.011,c=.79,grain=3)
                p.box('Limestone',x,3.242,-.096,.251,.237,.481,.014,c=.79)
    hipped_roof(p,9.44,6.44,EAVES,.493,.412,detail=2)
    q.slab('Collision',0,0,EAVES+.132,10.4,7.37,.164)
    for j in range(8):
        p.box('Wood',-4.13+1.18*j,0.,EAVES-.211,.159,6.148,.201,.01,c=.78,grain=2)
    # Open leaves sit just outside the path of the traveller.
    for s in (-1,1):
        x=DOOR+s*.937
        p.box('Cedar',x,3.103,0,.105,.417,2.52,.008,c=.68,grain=3)
        a=p.sub(x,3.349,.069,90.-s*11.)
        hardware(a,.424,0,0,.847,2.371,'PeelWood')
        a.instance('RingPull',.703,.045,1.068,limit=30.)
        q.sub(x,3.349,0.,90.-s*11.).box('Collision',.424,0,0,.86,.122,2.45)
    p.slab('Bedrock',DOOR,3.241,.014,2.19,.824,.217,.012,c=.97)
    q.slab('Collision',DOOR,3.241,.014,2.19,.824,.217)
    p.slab('Limestone',DOOR,3.908,-.067,2.327,.589,.205,.019,c=.85)
    q.slab('Collision',DOOR,3.908,-.067,2.327,.589,.205)


def stair(p,q):
    # Three upper floor slabs leave an uninterrupted stairwell. No full-floor
    # collider through the void. One continuous walk slope under 17 oak treads.
    for x0,x1,y0,y1 in [(-4.42,4.42,-1.26,2.928),(-4.42,LANDING,-2.93,-1.26),(FOOT,4.42,-2.93,-1.26)]:
        x,y=(x0+x1)*.5,(y0+y1)*.5
        q.slab('Collision',x,y,UP,x1-x0,y1-y0,.197)
        p.slab('Wood',x,y,UP-.049,x1-x0,y1-y0,.145,c=.7,grain=1)
        n=round((y1-y0)/.213)
        for j in range(n):
            d=(y1-y0)/n
            p.slab('PeelWood',x,y0+d*(j+.5),UP,x1-x0,d-.002,.053,.002,
                   c=p.rng.uniform(.59,.82),grain=1,offset=True)
        for j in range(round((x1-x0)/.82)):
            p.box('Cedar',x0+.362+j*.82,y,UP-.337,.127,y1-y0,.15,.007,c=.714,grain=2)
    q.profile('Collision',[(FOOT,0.),(LANDING,UP),(LANDING,-.057),(FOOT,-.057)],STAIR_Y,1.66)
    p.profile('Wood',[(FOOT,0.),(LANDING,UP),(LANDING,-.021)],STAIR_Y,1.586,c=.74)
    for j in range(17):
        run=RUN/17
        x=FOOT-run*(j+.5)
        z=UP*(j+1)/17
        p.slab('Cedar',x,STAIR_Y,z,run+.025,1.646,.069,.006,c=.86,grain=2)
        p.box('Wood',x+.43*run,STAIR_Y,z-.223,.044,1.63,.165,.004,c=.82,grain=2)
        p.rod('PeelWood',(x+.52*run,-2.885,z-.023),(x+.52*run,-1.276,z-.023),.019,c=.734)
    for y in (-2.834,-1.312):
        p.beam('Wood',(FOOT,y,-.059),(LANDING,y,UP-.059),.129,.177,c=.69)
        p.beam('Cedar',(FOOT,y,.882),(LANDING,y,UP+.882),.102,.103,c=.84)
        for j in range(9):
            x=FOOT-RUN*j/8.
            p.box('Wood',x,y,UP*j/8-.047,.096,.097,.948,.007,c=.78,grain=3)
    for x,y,a,width in ((LANDING,-1.205,0.,RUN),(FOOT,-1.205,-90.,1.696)):
        rail=p.sub(x,y,UP,a)
        q.sub(x,y,UP,a).box('Collision',width*.5,0,-.07,width,.13,1.033)
        for z in (.083,.896):
            rail.box('Cedar',width*.5,0,z,width+.072,.129,.104,.009,c=.79,grain=1)
        n=round(width/.274)
        for i in range(n+1):
            rail.box('Wood',i*width/n,0,0,.073,.079,.954,.006,c=.71,grain=3)
            rail.drum('Bronze',i*width/n,0,.799,.061,.046,n=9,c=.711)
    # A solid cheek separates the work space from the lower flight.
    q.box('Collision',-.19,-1.305,.0,RUN,.117,UP)
    p.profile('Cedar',[(FOOT,0.),(LANDING,UP),(LANDING,0.)],-1.294,.124,c=.704)


def build(home,street):
    p=home.frame(sw.Piece('FH_ManganaHome')).sub(z=FLOOR)
    q=home.frame(sw.Piece('FH_ManganaHomeBody','Proxy')).sub(z=FLOOR)
    shell(p,q)
    stair(p,q)
    p.mesh.save()
    from home_shop import fit
    r=home.frame(sw.Piece('FH_ManganaFittings',df=False)).sub(z=FLOOR)
    friends=fit(r,q,street)
    r.mesh.save()
    q.mesh.save()
    data=dict(id='ManganaHome',floor=p.pt(0,0,0),yaw=p.a,spawn=p.pt(*START),look=p.a+157,
              chest=p.pt(*CHEST),bed=p.pt(*BED),exit=p.pt(DOOR,3.24,.014),friends=friends)
    sw.emit(sw.OUT/'Campaign'/'ManganaHome.json',data)
    from home_walk import checks
    checks(p)
