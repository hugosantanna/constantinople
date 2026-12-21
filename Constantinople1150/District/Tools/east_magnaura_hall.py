"""Magnaura study, based on the disputed palace plan. No public Senate reuse.

The Anadendradion and lateral arcades form the approach. The earlier
four-support reading informs the hall, but the roof, colours and furniture
are conjectural. The diplomatic display is static, including the birds.
"""
from math import cos, pi, sin, tau

from east_magnaura_craft import (
    arcade, bench, border, cistern, crossing, deck, dress, garden, inlay, lantern,
    portal, ribbon, roof, roundel, support, window,
)
from palace_mason import pair

AUDIENCE=-8.22
AXIS=202.8
BATH=-13.10
ROOMS=(188.65,216.95)


def canopy(t,x,y,z,w,h,material='Samite0'):
    """A folded court textile moves back from the middle of an opening."""
    t.rod('Bronze',(x-w*.53,y,z+h+.046),(x+w*.53,y,z+h+.046),.044,n=10)
    for side in (-1,1):
        for j in range(16):
            def at(i,r):
                u=i/16.
                full=(.31+.69*abs(r-.41)**.691)*.41
                return (x+side*w*(.49-full*u),y+.085*cos(u*9*pi)+.033*sin(pi*r),
                        z+h*r+.057*cos(u*5*pi)*(1.-r))
            for k in range(8):
                pts=[at(j,k/8),at(j+1,k/8),at(j+1,(k+1)/8),at(j,(k+1)/8)]
                uv=[(j/16.,1-k/8),((j+1)/16.,1-k/8),((j+1)/16.,1-(k+1)/8),(j/16.,1-(k+1)/8)]
                m='Giallo' if j==15 else material
                t.face(m,pts,.85,uv)
                t.face(m,pts[::-1],.829,uv[::-1])
        t.box('DullGold',x+side*w*.42,y,z+h*.41,w*.15,.236,.068,.017)
        t.rod('DullGold',(x+side*w*.379,y+.096,z+h*.41),
              (x+side*w*.351,y+.17,z+h*.41-.33),.02,n=6)
        t.lathe('Giallo',x+side*w*.351,y+.17,z+h*.41-.463,[(0,.054),(.114,.021),(.14,.034)],8)


def anadendradion(p,q):
    deck(p,q,127,172.75,190.54,215.06,0.,bottom=-6.07,mat='RegiaPaving')
    # A long shallow transverse passage reaches the older guard approaches.
    crossing(p,q,(106.,AXIS,.75),(127.,AXIS,0),6.2,mat='RegiaPaving')
    for sign in (-1,1):
        y=AXIS+sign*12.056
        border(p,q,(127.21,y),(168.12,y),0.,1.08,.358)
        border(p,q,(127.21,AXIS+sign*3.02),(127.21,y),0.,1.03)
        for k in range(29):
            p.slab('PalatineVein',127.76+1.54*k,AXIS+sign*2.305,.008,1.531,.522,.061,c=.843)
        p.slab('Porphyry',149.83,AXIS+sign*2.039,.009,45.56,.136,.049)
        # The two existing ranges behind these stoa walls remain untouched.
        t,b=p.sub(0,AXIS+sign*8.86),q.sub(0,AXIS+sign*8.86)
        axes=[130.+i*4.273 for i in range(10)]
        peak=arcade(t,b,axes,3.507,.255,.477,1.294,.61,stone='Verde')
        roof(t,b,(axes[0]+axes[-1])/2,sign*1.52,axes[-1]-axes[0]+.652,3.48,peak,'RoseTiles',.38,.282)
        for i,u in enumerate(axes):
            t.box('PalatineBond',u,sign*2.94,0,.469,.474,peak,c=.874)
            t.box('PalatineVein',u,sign*2.94,peak-.272,.641,.594,.266,.025)
            b.box('Collision',u,sign*2.94,0,.468,.477,peak)
            if i%3==1:
                bench(t,b,u,sign*2.321,w=2.512)
            if i in (2,6):
                lantern(t,u+1.987,sign*1.285,peak-.067,1.047,.94,'Hood',152)
        # Cypress pairs shade two low basins. The central carpet stays clear.
        for i,x in enumerate((133.32,141.46,157.08,165.304)):
            garden(p,q,x,AXIS+sign*5.909,1.42,
                   'GroveCypressLean' if i%2 else 'GroveCypressFork',scale=.613+(i%3)*.044,num=i+sign*5)
        cistern(p,q,149.72,AXIS+sign*5.83,1.638)
    for x in (132.,149.72,165.22):
        inlay(p,x,AXIS,1.675,n=10)
    # Vestibule and a shallow, open-fronted porch before the three doors.
    t,b=p.sub(127.87,AXIS,0,90),q.sub(127.87,AXIS,0,90)
    portal(t,b,7.835,6.018,3.996,4.614,.986,'PalatineBond',1.346,True)
    roof(t,b,0,0,8.398,2.16,6.063,'BurntTiles',.56)
    for sign in (-1,1):
        t.box('PalatineVein',0,.488*sign,5.847,8.124,.277,.343,.019)
        ribbon(t,-3.893,3.893,.634*sign,5.693,.365,side=sign)
    axes=[-9.75,-3.25,3.25,9.75]
    t,b=p.sub(170.644,AXIS,0,90),q.sub(170.644,AXIS,0,90)
    top=arcade(t,b,axes,5.08,.399,.83,1.525,.953,'Porphyry',True)
    roof(t,b,0,-1.76,20.777,4.028,top,'BurntTiles',.556,.451)
    ribbon(t,-10.064,10.064,.424,top-.509)
    for x in (-6.51,0.,6.51):
        lantern(t,x,-1.484,top-.228,2.072,1.209,'Hood',219)


def chambers(p,q):
    # Bearing walls under the audience level leave a service suite below.
    deck(p,q,172.75,194.,181.,225.,0.,'Pavonazzetto',-8.8)
    for low,high in ((181.,190.),(216.,225.)):
        deck(p,q,194.,212.,low,high,0.,'Pavonazzetto',-8.9)
    deck(p,q,194.,212.,190.,216.,0.,'Pavonazzetto',-.51)
    # Distinct roofs over the private chambers. Three east apses share no dome.
    for d,y in enumerate(ROOMS):
        t,b=p.sub(174.24,y,0,90),q.sub(174.24,y,0,90)
        portal(t,b,8.7,5.458,w=2.28,stone='PalatineBond')
        roof(p,q,187.56,y,26.992,8.71,5.458,'RoseTiles',.411,.382)
        for i in range(6):
            pose=(176.458+i*4.46,184.3 if d==0 else 221.3,0,180 if d==0 else 0)
            t,b=p.sub(*pose),q.sub(*pose)
            # Separate side access used by the north lane and the clerks.
            if i==2:
                portal(t,b,4.46,5.46,2.841,2.197)
            else:
                window(t,b,4.46,5.46,1.44,1.945,1.798)
            dress(t,0,.27,.043,4.453,1.014,3,.933,.049,key='side')
        apse(p,q,y,3.59,4.35,5.457)
        for x in (177.221,189.,197.249):
            lantern(p,x,y,5.31,1.39,1.,'Hood',213,820)
            inlay(p,x,y,1.341,n=8,field='Verde')
        for x in (178.12,183.18,192.03,196.92):
            bench(p,q,x,y+(-3.396 if d==0 else 3.396),w=2.383)
    for y in (193.,212.6):
        for i in range(6):
            x=176.458+i*4.46
            t,b=p.sub(x,y),q.sub(x,y)
            if i in (1,4):
                portal(t,b,4.46,6.773,3.177,2.632,.589,'PalatineVein',1.15)
            else:
                t.box('DaphnePlaster',0,0,-.091,4.46,.586,6.876,offset=True)
                b.box('Collision',0,0,-.131,4.46,.584,6.91)
                for side in (-1,1):
                    t.box('Verde',0,.307*side,.236,4.439,.121,1.799,.016,c=.848)
                    t.box('Giallo',0,.354*side,.201,3.93,.081,.136,.019)
                    t.box('Pavonazzetto',0,.373*side,.449,3.838,.055,1.339,.017,c=.746,offset=True)
                    for u in (-1.92,1.92):
                        t.box('Porphyry',u,.357*side,.467,.161,.082,1.45,.015)
                    roundel(t.sub(0,.358*side,0,0 if side==1 else 180),0,0,3.639,.923,'PalacePeacock')
            window(t.sub(z=6.765),b.sub(z=6.765),4.46,4.487,.909,2.419,2.859,.672,'PalatineBond')
            for side in (-1,1):
                t.box('PalatineVein',0,.298*side,6.167,4.461,.202,.717,c=.94)
                ribbon(t,-2.23,2.23,.407*side,6.283,.421,side=side)
                t.box('Giallo',0,.36*side,6.702,4.46,.159,.093)
                t.box('PalatineBlock',0,.381*side,10.87,4.46,.211,.271)
    for j in (-1,0,1):
        x=j*19.6/3
        t,b=p.sub(174.24,AXIS+x,0,90),q.sub(174.24,AXIS+x,0,90)
        portal(t,b,19.6/3,7.753,4.313 if j==0 else 3.703,3.71 if j==0 else 2.83,
               .817,'PalatineVein',1.269,True)
        window(t.sub(z=7.749),b.sub(z=7.749),19.6/3,3.493,.441,1.9,3.841,.77)
        canopy(t,0,-.538,.114,4.384 if not j else 3.525,4.091 if not j else 3.396,'PalaceCarmine')
    apse(p,q,AXIS,5.71,9.8,11.24)
    roof(p,q,187.536,AXIS,27.297,19.68,11.25,'BurntTiles',.366,.502)
    # A private walk wraps the three apses and turns towards the lower stairs.
    border(p,q,(172.98,181.26),(211.79,181.26),0.)
    border(p,q,(211.79,181.26),(211.79,224.77),0.)
    border(p,q,(211.79,224.77),(174.1,224.77),0.)


def apse(p,q,y,r,half,h):
    centre=201.
    n=13 if r>4 else 9
    for side in (-1,1):
        gap=half-r
        p.box('PalatineBond',centre,y+side*(r+gap*.5),-.071,.663,gap,h+.073,c=.921)
        q.box('Collision',centre,y+side*(r+gap*.5),-.081,.663,gap,h+.087)
    for i in range(n):
        angle=(i+.5)*180./n-90.
        t,b=p.sub(centre,y,0,angle),q.sub(centre,y,0,angle)
        pose=(r,0,0,-90.)
        v,w=t.sub(*pose),b.sub(*pose)
        length=2*r*sin(pi/n*.5)+.047
        v.box('PalatineBond',0,0,-.079,length+.104,.588,h+.101,c=.841,offset=True)
        w.box('Collision',0,0,-.071,length+.077,.601,h+.13)
        v.box('Pavonazzetto',0,-.32,.087,length+.044,.187,2.703,.013,offset=True)
        v.box('Giallo',0,-.366,2.714,length+.115,.17,.182,.019)
        v.box('PalatineVein',0,.357,.21,length+.104,.144,.318)
        ribbon(v,-length*.5,length*.5,.302,h-.853)
        if i%2==0:
            v.box('Proconnesian',length*.38,-.364,2.883,.143,.214,h-3.114)
            v.box('PalatineBlock',length*.38,.29,.439,.329,.289,h-.729)
        if r>4.:
            v.box('PalaceCarmine',0,-.314,3.015,length-.04,.072,4.746,c=.744)
            if i in (2,4,6,8,10):
                roundel(v.sub(a=180),0,.361,5.362,.529,'PalaceEagle')
    for g in (p,q):
        g.lathe('BurntTiles' if g is p else 'Collision',centre,y,h,
                [(0,r+.503),(.177,r+.492),(.17+r*.393,.042)],n*2,a=-90,span=180,smooth=False)
    # Coped return between the half-cone and the hipped ridge.
    f=p.sub(centre,y,h,90)
    f.profile('PalatineBond',[(-r-.308,0),(r+.308,0),(0,r*.414+.271)],0,.23)
    f.box('PalatineVein',0,0,-.198,r*2+.812,.811,.213)


def great_room(p,q):
    for x in (181.724,193.756):
        for sign in (-1,1):
            y=AXIS+5.417*sign
            support(p,q,x,y,8.065,.625,'Porphyry',True)
            p.box('PalatineVein',x,y,8.032,1.914,1.914,.347,.04)
            p.box('Verde',x,y,8.363,2.039,2.039,.294,.023)
            p.box('Proconnesian',x,y,8.628,1.381,1.381,2.535)
        p.box('PalaceOak',x,AXIS,8.501,1.018,19.688,.68,.031,grain=2)
        for s in (-1,1):
            t=p.sub(x,AXIS,0,90)
            ribbon(t,-9.723,9.723,s*.523,8.692,.36,side=s)
    for sign in (-1,1):
        y=AXIS+sign*5.417
        p.box('PalaceOak',187.62,y,8.431,26.912,.776,.812,.025,grain=1)
        ribbon(p,174.423,200.814,y-.398*sign,8.658,.36,side=-sign)
    # A deep timber grid catches warm light from the clerestory.
    for i in range(10):
        x=175.702+i*2.648
        p.box('PalaceOak',x,AXIS,10.713,.207,19.242,.486,.018)
        for j in range(7):
            y=AXIS+(j-3)*2.708
            p.slab('Cedar',x+1.327,y,11.209,2.584,2.623,.152,c=.745)
            p.box('Giallo',x+1.327,y,10.966,1.879,1.881,.097,.012,c=.634)
            p.box('PalaceDiaper',x+1.327,y,10.936,1.706,1.704,.063,c=.682)
            p.drum('DullGold',x+1.327,y,10.854,.319,.153,8)
    for i in range(8):
        p.box('PalaceOak',187.612,AXIS+(i-3.5)*2.708,10.697,26.496,.191,.526,.011)
    inlay(p,187.74,AXIS,4.267,n=16)
    for sign in (-1,1):
        for y,width,m in ((4.57,.184,'Giallo'),(4.81,.253,'Verde'),(8.101,.221,'Porphyry')):
            p.slab(m,187.649,AXIS+y*sign,.008,26.542,width,.038,c=.883)
        for x in (178.138,187.731,197.181):
            lantern(p,x,AXIS+sign*5.417,8.412,3.275,1.107,'Hood',290,994)
    for x in (181.724,193.756):
        # Lamps flank the reception line, leaving the view to the raised seat.
        for sign in (-1,1):
            lantern(p,x,AXIS+sign*2.736,8.421,2.024,1.061,'Flask',340,1088)


def tree(p,q,x,y,side):
    """An original stationary allusion to the bird display described in the tenth century."""
    t=p.sub(x,y,0,90)
    t.lathe('Verde',0,0,.002,[(0,.506),(.132,.562),(.193,.426),(.496,.344),(.603,.469)],12)
    q.drum('Collision',x,y,.003,.561,3.506,10)
    t.lathe('DullGold',0,0,.578,[(0,.271),(.297,.208),(.494,.112),(1.211,.101),(2.551,.061),
                               (3.206,.037)],12)
    for i in range(6):
        a=t.sub(z=.945+.331*i,a=side*(i*137.506+25.))
        w=1.109-i*.087
        a.rod('DullGold',(0,0,0),(w*.633,0,.497),.058,end=.036,n=9)
        a.rod('DullGold',(w*.633,0,.497),(w,0,.772),.037,end=.021,n=9)
        for j in (-1,1):
            a.rod('Giallo',(w*.59,0,.496),(w*.721,j*.211,.831),.027,end=.013)
            a.round('DullGold',w*.721,j*.211,.831,.067,.213,n=7)
        f=a.sub(w,0,.814,91.)
        f.round('Giallo',0,0,.072,.132,.179,n=11)
        f.round('DullGold',0,.091,.191,.084,.146,n=10)
        f.rod('Bronze',(0,.14,.205),(0,.24,.183),.036,n=6,end=.002)
        for s in (-1,1):
            f.rod('DullGold',(s*.083,-.024,.124),(s*.047,-.24,.059),.067,n=8,end=.021)
            f.round('Black',s*.067,.123,.215,.015,.024,n=6)


def seat(p,q):
    # A dark timber ciborium standing in the apse, with loose curtains.
    t,b=p.sub(202.047,AXIS,0,90),q.sub(202.047,AXIS,0,90)
    t.slab('Porphyry',0,0,.566,6.354,5.803,.603,.015,c=.966)
    t.slab('Giallo',0,0,.589,6.264,5.759,.062)
    b.slab('Collision',0,0,.589,6.354,5.803,.624)
    crossing(t,b,(0,4.67,0),(0,2.894,.589),3.619,4,False,'Proconnesian',heel=-.227)
    for s in (-1,1):
        tree(p,q,198.657,AXIS+s*3.835,s)
        bench(p,q,191.35,AXIS+s*8.175,w=2.765)
        for y in (-1.86,1.75):
            support(t.sub(z=.58),b.sub(z=.58),s*2.112,y,4.248,.189,'Verde',True)
        t.box('Giallo',s*2.111,0,4.784,.406,4.548,.332,.012)
    for y in (-2.02,2.016):
        t.box('PalaceOak',0,y,4.753,4.789,.519,.433,.014)
        ribbon(t,-2.31,2.31,y+.267,4.785,.36)
    roof(t,b,0,0,4.698,4.43,5.161,'BurntTiles',.49,.243)
    canopy(t,0,-1.784,.655,4.174,3.965,'Samite2')
    t.box('PalaceOak',0,-.967,.597,1.833,.246,2.712,.048,grain=3)
    t.box('PalaceCarmine',0,-.813,1.13,1.509,.127,1.962,.036)
    t.box('Giallo',0,-.168,1.012,1.737,1.411,.29,.048)
    t.box('Samite0',0,-.127,1.245,1.697,1.412,.221,.078)
    b.box('Collision',0,-.27,.584,1.914,1.687,2.687)
    roundel(t,0,-.728,2.535,.419,'PalaceEagle')
    for s in (-1,1):
        for y in (-.8,.51):
            t.box('DullGold',s*.837,y,.55,.127,.141,1.398,.016)
            t.round('Ivory',s*.837,y,1.968,.098,.134)
        t.box('DullGold',s*.837,-.135,1.807,.189,1.373,.113,.028)
        t.rod('Giallo',(s*.849,-.77,1.935),(s*.849,-.77,3.257),.056)
    for x in (-1.228,1.228):
        lantern(t,x,1.749,4.701,1.091,.849,'Flask',196,741)


def build():
    with pair('MagnauraGarden',AUDIENCE) as (p,q):
        anadendradion(p,q)
        deck(p,q,168.72,172.75,215.06,225.,0.,bottom=-6.11,mat='RegiaPaving')
        border(p,q,(168.92,214.88),(168.92,224.9),0.)
    with pair('MagnauraHall',AUDIENCE) as (p,q):
        chambers(p,q)
        great_room(p,q)
    with pair('MagnauraAudience',AUDIENCE) as (p,q):
        seat(p,q)
