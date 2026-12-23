"""The working Tribunal, postern, and messenger's desk.

An income office and a route for petitions are interpretations. The old
district floor meets the passage near the end of the garden at -0.343 m.
"""
from math import pi, cos, sin

import stonework as sw
from palace_mason import pair, floor, frame, shaft, lantern, wall, tiles, garden, rail, flight
from house import hipped_roof
from courtcloth import hanging
from palatine_dress import dress, frieze

COURT=-.34


def postern(p,q):
    # Bridge the lip where the existing UpperTerrace pavement ends. The
    # west office wall and garden return remain solid on either side.
    r=p.sub(20.492,241.54,0,90)
    b=q.sub(20.492,241.54,0,90)
    r.slab('Verde',0,.35,.009,2.81,1.385,.216,.008)
    b.slab('Collision',0,.35,.004,2.81,1.385,.216)
    frame(r,0,0,.004,2.526,2.994,m='PalatineVein',thick=.944)
    for sign in (-1,1):
        b.box('Collision',sign*1.412,0,-.122,.31,1.,3.29)
        r.box('Porphyry',sign*1.619,.452,.115,.28,.234,3.05,.014)
        # A leaf is permanently folded back against the inboard cheek.
        a=r.sub(sign*1.24,-1.134,.047,90*sign)
        a.box('PalaceOak',0,0,0,1.248,.105,2.789,.011,grain=3)
        a.box('PalaceDiaper',0,.061,.281,1.036,.036,2.22,.009)
        for z in (.172,1.378,2.618):
            a.box('UmberBronze',0,.08,z,1.263,.042,.096,.008)
            for x in [-.492,-.246,0,.246,.492]:
                a.round('DullGold',x,.109,z+.048,.024,n=7)
        b.box('Collision',sign*1.223,-1.115,-.015,.189,1.282,2.857)
    b.box('Collision',0,0,2.989,2.812,.968,.39)
    for sign in (-1,1):
        t=r.sub(0,0,.0,180 if sign<0 else 0.)
        t.arch('RedBrick',0,.316,3.16,1.48,.344,.374,rise=1.36)
        t.voussoirs('Giallo',0,.516,3.16,1.479,.16,.286,23,'Porphyry',3,rise=1.36)
        t.arch('MarbleCut',0,.312,3.16,1.854,.375,.106,rise=1.712)
        t.box('PalacePeacock',0,.388,3.361,1.31,.073,.759,.017)
        t.rod('Bronze',(-1.73,.441,3.25),(1.73,.441,3.25),.035)
        for side in (-1,1):
            t.rod('Bronze',(side*1.926,.36,3.05),(side*1.926,1.04,3.05),.035)
            lantern(t,side*1.926,1.,3.04,.34,.76,power=71)


def register_desk(p,q):
    t=p.sub(15.52,230.17,0,90)
    t.box('PalaceOak',0,0,.828,2.202,.877,.09,.022,grain=1)
    t.box('PalaceOak',0,.311,.55,2.04,.092,.299,.015)
    t.box('DullGold',0,.362,.59,1.812,.017,.014)
    for s in (-1,1):
        t.box('OakTar',s*.868,0,.103,.139,.771,.74,.027)
        t.box('Bronze',s*.868,0,.04,.241,.78,.09,.014)
    q.box('Collision',15.52,230.17,0,.90,2.184,.918)
    for i in range(2):
        t.box('LeatherUmber',-.724,.062,.92+i*.072,.385,.50,.074,.013,c=.79)
        t.box('Vellum',-.724,.065,.927+i*.072,.379,.481,.049)
    for i in range(6):
        a=t.sub(.51+(i%3)*.142,.021,.983+(i//3)*.119,3.6*i)
        a.rod('Vellum',(0,-.203,0),(0,.191,0),.065,n=11)
        a.rod('RedMarble',(0,-.021,0),(0,.016,0),.071,n=11)
        a.round('Lead',0,-.028,.063,.023,n=7)
    t.box('Vellum',-.091,.01,.921,.49,.353,.015)
    for j in range(8):
        t.box('OakTar',-.088+.02*(j%3),.12-j*.033,.937,.28+.04*(j%3),.003,.001)
    t.drum('Bronze',.257,-.164,.916,.063,.101,n=10,top=.05)
    t.rod('Wood',(.257,-.164,.988),(.183,-.22,1.304),.007)
    t.rod('Ivory',(.196,-.211,1.24),(.162,-.26,1.42),.022,n=7,end=.16)


def office(p,q):
    # The weight of the desk canopy rests on a painted brick screen and
    # two columns. The open side looks down the messenger lane.
    wall(p,q,18.36,230.16,8.5,.48,4.849,a=90,m='PalatineBond')
    for s in (-1,1):
        y=230.16+s*3.67
        shaft(p,q,12.37,y,0,4.22,.232,'Cipollino')
        p.box('PalaceOak',15.36,y,4.199,6.44,.316,.405,.013,grain=1)
        for xx in [12.5,17.97]:
            p.beam('OakTar',(xx,y,3.421),(xx+(.863 if xx<16 else -.863),y,4.24),.146)
    p.box('PalaceOak',12.37,230.16,4.223,.392,8.471,.359,.014,grain=2)
    p.box('PalaceBraid',12.14,230.16,4.265,.09,8.342,.281,.006)
    p.box('Cedar',15.19,230.16,4.551,6.531,8.7,.261,grain=1)
    hipped_roof(p.sub(15.19,230.16,a=90.),8.78,6.71,4.71,.42,.395,.42,'UmberTiles')
    lantern(p,15.08,230.39,4.567,1.231,1.1,'Rails',122)
    for j in range(3):
        p.box('OakTar',18.065,227.44+2.755*j,.499,.262,1.854,2.78,.024)
        for k in range(8):
            p.box('Cedar',17.925,227.44+2.755*j,.626+.316*k,.31,1.819,.051,.008,c=.8)
            for i in range(-2,3):
                if (i+3*k+j)%7<2:continue
                p.box(('OakBlue','OakRed','PalaceOak')[(i+k)%3],17.918,227.44+2.755*j+i*.335,.688+.316*k,.256,.311,.243,.008,c=.85)
                p.box('Bronze',17.775,227.44+2.755*j+i*.335,.773+.316*k,.036,.056,.042,.003)
        q.box('Collision',17.942,227.44+2.755*j,0,.393,1.864,3.31)
    register_desk(p,q)


def vestibule():
    with pair('TribunalPostern',COURT) as (p,q):
        floor(p,q,-6,20.236,224,244.49,material='RegiaPaving')
        postern(p,q)
        tiles(p,-5.98,12.23,229.37,233.29,2.02,1.3,.008)
        tiles(p,6.62,19.54,239.95,243.31,2.15,1.64,.009)
        tiles(p,6.62,10.08,233.3,239.94,1.7,1.10,.01)
        # Dark and light path edges carry the turn around the raised bed.
        for a,b in ((-6,12.17),):
            p.slab('Verde',(a+b)/2,229.34,.012,b-a,.123,.075)
            p.slab('Verde',(a+6.57)/2,233.314,.012,6.57-a,.13,.075)
        for xx in (6.55,10.147):
            p.slab('Verde',xx,236.62,.012,.113,6.74,.052)
        for y in (239.89,243.37):
            p.slab('Verde',14.84 if y<240 else 13.08,y,.012,9.32 if y<240 else 13.07,.12,.07)
        office(p,q)
        wall(p,q,7.03,224.24,26.02,.53,3.73,m='PalatineBond')
        dress(p,7.03,224.505,.47,25.98,.74,key='north office')
        dress(p,7.03,224.552,.01,25.98,.302,1,1.14,.035,'north foot',.73)
        frieze(p,7.03,224.505,3.09,25.96)
        for y in (244.24,):
            wall(p,q,7.13,y,25.91,.47,1.84,m='PalatineBond')
            t=p.sub(7.13,y,a=180)
            dress(t,0,.235,.47,25.88,.688,key='office garden')
            dress(t,0,.282,.01,25.88,.302,1,1.14,.035,'garden foot',.73)
            frieze(t,0,.235,1.247,25.87,.313)
        for x,y,r,tr,num in [(1.,237.55,1.747,'Fig',1),(4.34,228.014,1.03,'GroveCypressLean',2),
                             (-2.74,226.12,1.36,'Fig',3),(12.25,237.37,1.18,'GroveCypressHigh',4)]:
            garden(p,q,x,y,r,tr,scale=1.05 if tr=='Fig' else .91,num=num)
        for x in (-3.65,3.49):
            p.box('Limestone',x,242.76,.065,2.7,.64,.396,.037)
            q.box('Collision',x,242.76,-.09,2.7,.64,.56)
            p.box('Cipollino',x,242.76,.452,2.78,.69,.08,.021)
        # A second, translucent high-level marker faces the court.
        for y in (227.22,235.4):
            shaft(p,q,-6.029,y,0,5.46,.348,'Porphyry')
        p.box('Proconnesian',-6.03,231.31,5.436,1.007,9.227,.442,.037)
        p.box('Verde',-6.03,231.31,5.849,1.21,9.56,.179,.019)
        p.box('RoseTiles',-6.03,231.31,6.03,1.307,9.76,.19,.024)
        for s in (-1,1):
            hanging(p.sub(-6.,231.31,a=90.),s*2.023,0,5.41,3.81,5.33,1,s,5,seed=74+s)


def basin(p,q):
    t=p.sub(-46,222)
    p.drum('Pavonazzetto',-46,222,-.02,4.78,.052,n=24)
    for r,m in ((4.67,'Verde'),(3.91,'Porphyry')):
        t.ring(m,0,0,.018,r,.042,n=48)
    t.drum('Proconnesian',0,0,.027,3.6,.145,n=16,b=.021)
    t.drum('Verde',0,0,.165,3.232,.141,n=16)
    t.drum('GroveRainPool',0,0,.281,3.1,.153,n=24)
    for j in range(16):
        a=t.sub(a=22.5*j)
        a.box('PalatineVein',0,3.091,.249,1.291,.27,.321,.019,c=.93)
        a.box('Giallo',0,3.091,.566,1.33,.32,.084,.014)
        a.box('RedMarble',0,3.231,.329,.841,.023,.15,.012,c=.786)
    q.drum('Collision',-46,222,0,3.59,.63,n=16)
    t.lathe('Porphyry',0,0,.341,[(0,.671),(.242,.687),(.27,.503),(.652,.33),(.779,.314),(1.138,1.19),(1.26,1.253),(1.412,1.263),(1.411,1.19),(1.161,.099)],32)
    t.drum('Water',0,0,1.715,1.181,.021,n=32)
    t.ring('Gilt',0,0,1.731,1.231,.048,n=32)
    for i in range(6):
        a=t.sub(a=60*i)
        a.rod('Bronze',(0,1.06,1.549),(0,1.44,1.614),.092,n=10)
        for j in range(8):
            def spot(k):return (0,1.44+.104*k,1.614-.0187*k*k)
            a.rod('Water',spot(j),spot(j+1),.025,n=6)
        a.ring('Water',0,2.258,.435,.154,.012,n=14)
    t.lathe('DullGold',0,0,1.69,[(0,.226),(.24,.25),(.334,.134),(.552,.314),(.757,.255),(.882,.151),(.987,.048)],20)
    q.drum('Collision',-46,222,.5,1.25,1.31,n=14)


def square():
    with pair('Tribunal',COURT) as (p,q):
        floor(p,q,-94,-6,197.,251.,material='RegiaPaving',base=-.76)
        # Continuously worn processional strips across a rougher square.
        tiles(p,-77.99,-6.,229.36,233.24,2.41,1.32)
        tiles(p,-51.,-41.,233.24,249.473,1.62,1.558)
        tiles(p,-94.,-77.991,220.286,223.73,1.51,1.155)
        for y in (229.24,233.36):
            for x,w in [(-64.5,27),(-23.5,35)] if y>231 else [(-42,72)]:
                p.slab('Verde',x,y,.019,w,.224,.077,c=.812)
        for x in (-51.136,-40.864):
            p.slab('Porphyry',x,241.42,.017,.223,16.142,.09,c=.832)
        for x in (-73,-31):
            tiles(p,x-2.6,x+2.6,233.56,249.451,1.32,1.81,.009,'Proconnesian')
        for y in (217.12,226.66,235.61,245.96):
            p.slab('Giallo',-75.17,y,.019,5.34,.158,.089,c=.807)
        basin(p,q)
        # Both sides of the gate show the full height of the stone reveals.
        for y,d in ((213.06,26.58),(242.65,14.2)):
            wall(p,q,-7.63,y,d,1.013,5.8,a=90.,m='PalatineBond')
            for yaw in (-90.,90.):
                face=p.sub(-7.63,y,a=yaw)
                dress(face,0,.5065,.471,d-.038,1.398,4,key='Tribunal')
                dress(face,0,.5535,.01,d-.038,.302,1,1.14,.035,'Tribunal foot',.73)
                frieze(face,0,.5065,5.17,d-.09)
            # Continue the courses around the two exposed ends beside the curtains.
            inward=1 if y<231.31 else -1
            reveal=p.sub(-7.63,y+inward*d*.5,a=0 if inward>0 else 180)
            dress(reveal,0,0,.471,1.01,1.398,4,key='Tribunal return')
            dress(reveal,0,.047,.01,1.084,.302,1,1.14,.035,'return foot',.73)
            frieze(reveal,0,0,5.17,.99)
        # A foot entry on the Hippodrome side uses the old unbuilt lane.
        for start,end in [(197.,219.71),(224.28,249.5)]:
            rail(p,q,-93.64,start,-93.64,end,h=1.11,base=-.86)
        flight(p,q,-94.985,222,-.29,-90,4.67,.986,.29,2)
        for y in (218.1,226.1,237.4):
            garden(p,q,-12.38,y,1.74,'Fig',scale=1.22,num=int(y))
        # A low receiving trough at the end of the daily water errand.
        p.box('Limestone',-52.46,247.25,0.,1.84,.66,.47,.03)
        q.box('Collision',-52.46,247.25,-.08,1.88,.67,.618)
        for side in (-1,1):
            p.box('Verde',-52.46,247.25+side*.297,.467,1.86,.073,.132,.009)
            p.box('Verde',-52.46+side*.89,247.25,.467,.074,.528,.132,.009)
        p.slab('GroveRainPool',-52.46,247.25,.565,1.742,.54,.091)


def build(world):
    vestibule()
    square()
    return dict(level=COURT,portal=[20.492,241.54,-.343],westGate=[-94,222,COURT],
                fountain=[-46,222,COURT],desk=[15.52,230.17,COURT])
