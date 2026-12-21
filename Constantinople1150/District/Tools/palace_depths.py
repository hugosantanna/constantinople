"""The buried court. An invented playable layer, not an excavated shrine.

The masonry stays under the campaign surface. Room 4 opens on a gallery,
room 2 on a narrow service stair behind the rising grille. Either entrance
can be retraced on foot. Coordinates are First Hill metres.
"""
from math import sqrt
import stonework as sw
from palace_mason import pair, floor, lantern, rail, frame
from palace_vaults import LEVEL as UPPER, PORT, ROOMS, barrel

DEEP = -17.86
RISE = UPPER-DEEP
FLIGHT, LANDING, COUNT = 5.42, 1.47, 16
RUN = 3*FLIGHT+2*LANDING
EAST = (29.74, 330.-RUN, 0.)
WEST = (-4.9, 314., 90.)
GATE = (-2.18, 314., DEEP)
assert abs(RUN-19.2)<.00001 and abs(RISE-8.46)<.00001


def stair(p,q,root,width,inside=False):
    """Three flights of dressed limestone over an uninterrupted walking slope."""
    x,y,yaw=root
    t,b=p.sub(x,y,0,yaw),q.sub(x,y,0,yaw)
    dy,dz=FLIGHT/COUNT,RISE/(COUNT*3)
    for i in range(3):
        start,z=i*(FLIGHT+LANDING),i*RISE/3
        a,c=t.sub(0,start,z),b.sub(0,start,z)
        section=[(0,-z-.28),(FLIGHT,-z-.28),(FLIGHT,RISE/3),(0,0)]
        c.sub(a=90).profile('Collision',section,0,width)
        for k in range(COUNT):
            h=(k+.5)*dz
            a.box('Blocks',0,(k+.5)*dy,-z-.21,width-.018,dy+.003,z+h+.086,c=.763)
            a.slab('Limestone',0,(k+.5)*dy,h,width,dy+.004,.145,.012,
                   c=a.rng.uniform(.685,.91),chip=.64,offset=True)
            if k in (0,COUNT-1):
                a.box('Giallo',0,k*dy-.004,h-.075,width-.037,.021,.032,c=.793)
        if i<2:
            top=z+RISE/3
            floor(t,b,-width/2,width/2,start+FLIGHT,start+FLIGHT+LANDING,
                  z=top,material='MarbleCut',base=-.31)
            t.slab('Verde',0,start+FLIGHT+LANDING*.5,top+.009,width-.012,.12,.03)
        if inside:
            # Each stone soffit follows the ramp, leaving the threshold level.
            end=FLIGHT+(LANDING if i<2 else .28)
            h=RISE/3
            soffit=[(0,3.41),(FLIGHT,h+3.41),(end,h+3.41),(end,h+3.91),
                    (FLIGHT,h+3.91),(0,3.91)]
            for r,m in ((a,'OldBrick'),(c,'Collision')):
                r.sub(a=90).profile(m,soffit,0,width+.33)
            for j in range(3):
                u=(j+.5)*FLIGHT/3
                a.arch('PaleBrick',0,u,2.61+u*h/FLIGHT,width*.5,.265,.234,n=13,rise=.732)
            lantern(a,.0,FLIGHT*.5,3.41+h*.5,.39,.72,'Hood',133)
        else:
            # A stone stringer under a bronze handrail. The infill prevents
            # slipping under the stairs or dropping from the upper balcony.
            r=width*.5
            side=[(0,-z-.27),(FLIGHT,-z-.27),(FLIGHT,RISE/3+.38),(0,.38)]
            a.sub(a=90).profile('OldBrick',side,r,.335)
            c.sub(a=90).profile('Collision',side[:-2]+[(FLIGHT,RISE/3+1.04),(0,1.04)],r,.346)
            a.beam('Giallo',(-r,0,.374),(-r,FLIGHT,RISE/3+.374),.39,.104)
            a.rod('Bronze',(-r,0,1.04),(-r,FLIGHT,RISE/3+1.04),.048,n=9)
            for j in range(9):
                u=j*FLIGHT/8
                h=j*RISE/24
                a.drum('GreenCopper',-r,u,h+.365,.061,.712,10)
                a.ring('Gilt',-r,u,h+.927,.068,.019,n=12)
            if i<2:
                h=RISE/3
                a.box('OldBrick',-r,FLIGHT+LANDING*.5,-z-.271,.338,LANDING,z+h+.65,c=.71)
                c.box('Collision',-r,FLIGHT+LANDING*.5,-z-.27,.346,LANDING,z+h+1.31)
                a.beam('Giallo',(-r,FLIGHT,h+.377),(-r,FLIGHT+LANDING,h+.377),.39,.104)
                a.rod('Bronze',(-r,FLIGHT,h+1.04),(-r,FLIGHT+LANDING,h+1.04),.048)
                a.drum('Bronze',-r,FLIGHT+LANDING*.5,h+.372,.126,.713,10)


def approaches(p,q):
    # The fracture in room four. Carry its wall aperture across the throat.
    x4=ROOMS[4].east
    floor(p,q,x4,-2.,330.84,333.16,RISE,'Blocks',RISE-.53)
    x=(x4-2.)*.5
    f,b=p.sub(x,332.,RISE,-90),q.sub(x,332.,RISE,-90)
    barrel(f,b,PORT,-2.-x4-.624)
    lantern(f,0.,0.,3.34,.512,.74,'Hood',113)
    # The west passage emerges alongside the dial at room two.
    x2=ROOMS[2].east
    top=WEST[0]-RUN
    floor(p,q,x2,top,312.43,315.57,RISE,'Blocks',RISE-.51)
    floor(p,q,WEST[0],-2.,312.43,315.57,0,'DaphnePaving')
    for side in (-1,1):
        for body,mat in ((p,'Blocks'),(q,'Collision')):
            body.box(mat,(x2-2.)*.5,314.+side*1.833,-.36,-2.-x2,.535,RISE+4.772)
    for left,right,z in ((x2,top,RISE),(WEST[0],-2.,0.)):
        for body,mat in ((p,'Rubble'),(q,'Collision')):
            body.box(mat,(left+right)*.5,314.,z+3.406,right-left+.078,3.526,.553)
    p.sub(top-1.22,314.,RISE,90).arch('PaleBrick',0,0,2.71,1.56,.29,.227,rise=.648)
    lantern(p,x2+1.28,314.,RISE+3.406,.413,.76,'Flask',87,reach=458)
    stair(p,q,WEST,3.14,True)
    stair(p,q,EAST,4.12)


def shell(p,q):
    floor(p,q,-2.,31.8,299.4,334.6,material='DaphnePaving')
    for body,m in ((p,'Bedrock'),(q,'Collision')):
        body.box(m,32.271,317.,-.65,.942,36.621,15.397)
        for y in (298.989,335.011):
            body.box(m,14.9,y,-.665,33.904,.822,15.404)
        # Keep both portals open. A stair joins the lower slot behind a
        # full-height wall. The moving ironwork never intersects the ramp.
        for a,b in ((299.,312.47),(315.53,330.84),(333.16,335.)):
            body.box(m,-2.345,(a+b)/2,-.65,.69,b-a,15.39)
        body.box(m,-2.345,314.,3.14,.69,3.06,11.59)
        body.box(m,-2.345,332.,-.65,.69,PORT,RISE+.641)
        body.box(m,-2.345,332.,RISE+2.711,.69,PORT,3.506)
        body.slab(m,14.9,317.,14.87,34.76,35.92,.46)
    frame(p,-2.275,314.,0,3.07,3.142,90,'Blocks','GreenCopper',.834)
    frame(p,-2.274,332.,RISE,PORT,2.711,90,'Blocks','OldBrick',.84)
    # A later brick barrel under the surviving embankment. Wide ribs mark
    # the Roman work against the irregular bedrock and earlier entablature.
    p.arch('OldBrick',14.9,317.,11.63,16.955,35.33,.385,.647,n=57,rise=2.61)
    for i,y in enumerate((300.68,306.6,312.52,318.44,324.36,330.28,334.003)):
        p.voussoirs('ArchBrick',14.9,y,11.583,16.73,.582,.388,43,'Blocks',5,.737,rise=2.32)
        p.arch('OldBrick',14.9,y,11.551,16.732,.501,.345,.678,n=43,rise=2.327)
        for side in (-1,1):
            x=14.9+16.676*side
            p.box('PaleBrick',x,y,11.205,.758,.894,.409,.037,c=.719)
            p.box('Blocks',x,y,10.78,.627,.749,.458,.022,c=.612)
            # Piers along the open eastern stair are built into the flank.
            if side<0 and 311.9<y<316.:continue
            if side<0 and y>329.:
                start=RISE
            elif side>0 and 310.8<=y<331.:
                start=RISE*min(1.,(y-310.)/RUN)
            else:start=0.
            p.box('Rubble',x,y,start-.48,.537,.649,11.382-start,.019,c=.668)
            q.box('Collision',x,y,start-.49,.55,.675,11.4-start)
            for h in (1.1,3.5,6.3,9.5):
                if h>start+.103:p.box('OldBrick',x,y,h,.612,.722,.183,.011,c=.82)
    # Drifting seams, dark mineral bands and wet roots along the exposed cut.
    for i in range(33):
        x=-1.392+i*1.006
        r=p.rng.uniform(.317,.604)
        h=p.rng.uniform(2.814,10.413)
        f=p.sub(x,299.485,-.23,p.rng.uniform(-18.,18.))
        f.drum('Bedrock',0,0,0,r,h,7,top=r*.61,smooth=False)
        f.drum('Blocks',0,0,h*.33,r*1.019,.136,7,top=r*.89,smooth=False,c=.62)
        if i%3==1:
            f.rod('GreenRush',(.05,.055,h-.17),(.153,r+.052,h*.54),.049,end=.42)
            f.rod('GreenRush',(.153,r+.052,h*.54),(-.397,r+.115,h*.307),.022,end=.36)
    q.box('Collision',14.9,299.803,-.186,33.74,.818,10.462)
    for i in range(5):
        x=1.795+6.412*i
        p.slab('GroveRainPool',x,301.186,.007,5.721,1.63,.038,c=.688)
        for y in (300.324,302.064):
            p.box('MarbleCut',x,y,-.031,5.864,.13,.137,.013,c=.647)
        for s in (-1,1):
            p.box('MarbleCut',x+s*2.901,301.186,-.026,.125,1.668,.133,.012,c=.663)
        p.box('GreenCopper',x,300.108,.393,.478,.43,.332,.037,c=.712)
        p.rod('Black',(x,300.29,.517),(x,300.345,.517),.101,n=12)
        for j in range(3):
            p.ring('Water',x,300.79,.021,.122+j*.096,.009,n=22)


def gallery(p,q):
    floor(p,q,-2.,31.8,330.,334.6,z=RISE,material='PaleFlags',base=RISE-.811)
    # The roof over this path is a real suspended crossing. Keep the lower
    # passages accessible under its six openings.
    for i in range(7):
        x=-1.21+5.36*i
        f=p.sub(x,330.76)
        f.box('Blocks',0,0,-.29,1.58,1.558,1.212,.049,c=.735)
        f.box('OldBrick',0,0,.902,1.321,1.33,4.669,.032,c=.8)
        f.box('Limestone',0,0,5.505,1.621,1.608,.271,.028,c=.73)
        q.box('Collision',x,330.76,-.28,1.563,1.58,6.086)
        if i==6:break
        f.spandrel('OldBrick',2.68,0,5.657,2.016,1.283,7.773,n=19,rise=1.618)
        f.voussoirs('ArchBrick',2.68,0,5.658,1.96,1.394,.25,21,'PaleBrick',3,rise=1.579)
        q.box('Collision',x+2.68,330.76,5.721,5.37,1.32,2.013)
    rail(p,q,-1.95,330.188,27.682,330.188,z=RISE,h=1.007)
    for i in range(9):
        x=-.84+i*3.39
        p.box('OldBrick',x,334.41,RISE-.088,.741,.453,3.26,.025,c=.722)
        p.box('Limestone',x,334.387,RISE+3.093,.807,.527,.42,.021,c=.783)
        q.box('Collision',x,334.38,RISE-.23,.77,.507,3.822)
    def vault(x):
        return 11.63+2.61*sqrt(1.-((x-14.9)/16.955)**2)
    for x in (2.92,12.16,26.15):
        lantern(p,x,332.23,vault(x),1.713,.94,'Hood',245)
    lantern(p,19.28,332.23,vault(19.28),2.41,.71,'Flask',127,reach=518)
    # A pendant beyond the last pediment gives the bowl rims a warm
    # highlight before the first torch is lit. Keep the stone rings clear.
    x,y=19.1,309.13
    lantern(p,x,y,vault(x),vault(x)-3.426,1.21,'Flask',229,reach=618)
    for x,y,power in ((29.14,321.357,311),(28.82,309.934,295),
                      (22.922,314.184,267),(.38,313.746,244)):
        lantern(p,x,y,vault(x),2.314,.89,'Flask',power)
    for x,y,z,power in [(28.69,311.65,2.51,232),(29.02,321.36,6.77,261),
                         (25.74,315.322,3.77,347),(-.313,314.026,2.376,222)]:
        sw.lamp(p.pt(x,y,z),'Oil',power,756,2560)
    # A cool bounce on the water cut is visible before the descent.
    for x in (5.37,16.3,26.72):
        sw.lamp(p.pt(x,301.78,2.129),'SkyFill',298,891,7200)


def build(world):
    with pair('VaultedCourt',DEEP) as (p,q):
        shell(p,q)
        gallery(p,q)
    with pair('SanctuaryFlights',DEEP) as (p,q):
        approaches(p,q)
    return dict(level=DEEP,gallery=UPPER,run=RUN,steps=3*COUNT,
                lowerGate=GATE,stairFeet=[EAST[:2],WEST[:2]])
