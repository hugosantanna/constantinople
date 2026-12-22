"""Tools and timber for the dyers, porters and imperial boat crews.

These are freestanding work stations and stored gear. All dimensions are
design values. Use a real base beneath long cloth, poles and pots. A bench
has its own narrow proxy, independent of the art, at the height of the top.
"""
from math import cos, sin, pi, tau
from street_goods import (BONE, INDIGO, LAUREL, OCHRE, RUBIA, WELD, WINE,
                          bolt, bowl, coil, jug, reed_basket, skeins, textile)


def line(f,points,diam=.018,mat='Rope',tint=.86):
    for a,b in zip(points,points[1:]):
        f.rod(mat,a,b,diam*.5,n=6,c=tint)


def timber(f,b,top,hx,hy,tread='Wood'):
    """Solid workbench, seat at z=top."""
    for s in (-1,1):
        for t in (-1,1):
            f.box(tread,s*(hx-.087),t*(hy-.082),-.22,.108,.112,top+.143,.009,c=.847,grain=3)
        f.box(tread,s*(hx-.087),0,top-.136,.133,hy*2-.06,.099,.012,c=.752,grain=2)
        f.box(tread,0,s*(hy-.076),top-.193,hx*2-.091,.096,.137,.009,c=.747,grain=1)
        f.box(tread,0,s*(hy-.076),top*.28,hx*2-.131,.063,.088,.007,c=.608,grain=1)
    for i in range(4):
        f.box('Cedar',0,(i-1.5)*hy*.5,top-.066,hx*2,hy*.5-.005,.066,.007,
              c=.78+f.rng.uniform(-.1,.12),grain=1,chip=.34,offset=True)
    b.box('Collision',0,0,-.186,hx*2,hy*2,top+.186)
    return f.sub(z=top)


def dye_rack(f,b):
    # Two forked posts. A low slatted draining shelf holds the run-off trays.
    for s in (-1,1):
        x=s*1.396
        f.box('Bedrock',x,0,-.212,.402,.472,.506,.031,c=.86,chip=.54)
        f.box('Wood',x,0,.227,.132,.143,2.259,.015,c=.814,grain=3)
        f.beam('Cedar',(x,0,1.843),(x*.646,0,2.302),.084,.101,c=.746)
        for y in (-.481,.481):
            f.beam('Wood',(x,0,.852),(x,y,-.154),.084,.113,c=.6)
        for z in (2.18,2.215,2.254):
            f.ring('Rope',x,0,z,.106,.016,10,5)
        b.box('Collision',x,0,-.192,.374,.472,.467)
    f.rod('Wood',(-1.62,.062,2.295),(1.62,.062,2.295),.061,n=12,c=.81)
    for i in range(5):
        f.box('Wood',0,(i-2)*.14,.325,2.74,.126,.062,.007,c=.824,grain=1)
    for s in (-1,1):
        f.box('Wood',s*1.261,0,.241,.088,.759,.096,.009,c=.815,grain=2)
    b.box('Collision',0,0,-.192,2.875,.654,.579)
    b.box('Collision',0,.048,.38,2.943,.17,1.985)
    # Crooked lengths, different hems and warps. Fabric falls over the pole.
    for i,(x,width,length,colour) in enumerate(((-.91,.612,1.516,1),
                         (-.252,.59,1.716,0),(.372,.538,1.361,2),(.935,.462,1.632,4))):
        textile(f.sub(x,.126,2.355),width,length,colour,True)
        f.rod('Wood',(x-.13,-.018,2.4),(x-.13,.057,2.287),.013,n=6)
    for x in (-.841,-.378,.287):
        bowl(f.sub(x,.001,.387,k=1.43),INDIGO if x<0 else LAUREL)
    reed_basket(f.sub(.866,.009,.387),.229,.18)


def dye_bench(f,b):
    # A narrow stand to lay hanks out behind the finishing table.
    a=timber(f,b,.886,.99,.435)
    for s in (-1,1):
        x=.879*s
        f.box('Wood',x,-.34,.878,.084,.092,1.121,.008,c=.71,grain=3)
        f.rod('Rope',(x,-.35,1.841),(x,-.33,1.962),.067,n=8,c=.72)
    f.rod('Cedar',(-1.034,-.296,1.905),(1.034,-.296,1.905),.023,n=9)
    skeins(f.sub(-.351,-.296,1.905),[WINE,RUBIA,WELD,OCHRE,BONE])
    skeins(f.sub(.533,-.296,1.905),[INDIGO,LAUREL,INDIGO])
    b.box('Collision',0,-.324,.886,1.82,.097,1.075)
    textile(a.sub(.54,.435),.736,.47,0)
    for i,col in enumerate((WINE,RUBIA,WELD)):
        bolt(a.sub(.341+.19*i,.163,.008),col,.376)
    bowl(a.sub(-.188,.188,k=1.36),INDIGO)
    for x,k in ((-.758,1.4),(-.48,.879)):
        jug(a.sub(y=-.163),x,k,'Ware_ClayPale' if k<1. else 'Pottery')
    f.rod('Wood',(-.49,.154,.913),(.02,.296,.964),.018,n=7)


def skein_table(f,b):
    table=timber(f,b,.759,1.16,.385)
    textile(table.sub(.582,.385),.805,.491,5)
    for i,col in enumerate((OCHRE,WINE,WELD,BONE,INDIGO)):
        bolt(table.sub(-.99+i*.195,-.046),col,.47)
        if i<4:
            bolt(table.sub(-.89+i*.195,-.026,.12),col,.463)
    reed_basket(table.sub(.59,.025,.009),.244,.183)
    coil(table.sub(.592,.025,.075),.155,3,'Mulberry')


def crate(f,w,d,h):
    for s in (-1,1):
        for t in (-1,1):
            f.box('Wood',s*(w*.5-.036),t*(d*.5-.037),0,.058,.059,h,.006,c=.73,grain=3)
        for i in range(3):
            f.box('Cedar',s*(w*.5-.015),0,h*i/3+.008,.024,d-.016,h/3-.017,.003,c=.789,grain=2)
            f.box('Wood',0,s*(d*.5-.014),h*i/3+.008,w-.015,.024,h/3-.017,.003,c=.808,grain=1)
    for i in range(4):
        f.box('Wood',(i-1.5)*w/4,0,h-.043,w/4-.01,d-.072,.043,.002,c=.745,grain=2)
    for s in (-1,1):
        f.box('Cedar',s*w*.31,0,h,.089,d,.034,.004,c=.648,grain=2)
        for t in (-1,1):
            f.drum('Iron',s*w*.31,t*(d*.5-.027),h+.034,.009,.005,7,c=.76)


def basket_stack(f,b):
    crate(f.sub(x=-.372,z=-.031),.763,.585,.487)
    coil(f.sub(x=-.372,z=.490),.169,4,'Basket')
    b.box('Collision',-.372,0,-.076,.74,.586,.607)
    for i in range(3):
        q=f.sub(.382,0,.093*i-.031,a=32+i*11,k=1.53)
        reed_basket(q,.209,.235)
    b.drum('Collision',.382,0,-.069,.305,.574,n=10)


def cord_frame(f,b):
    """A line repair trestle with fish-net mesh, wood floats and a spare hank."""
    for x in (-1.406,1.406):
        f.box('Wood',x,0,-.085,.12,.126,1.662,.012,c=.756,grain=3)
        for s in (-1,1):
            f.beam('Wood',(x,s*.443,-.04),(x,0,.791),.091,.08,c=.692)
        for z in (1.422,1.478):
            f.ring('Rope',x,0,z,.088,.017,9,6)
        b.box('Collision',x,0,-.055,.183,.762,.837)
    f.rod('Cedar',(-1.6,0,1.5),(1.6,0,1.5),.044,n=10)
    # A catenary-like sag in a loosely tensioned fishing net. Side cords tie
    # back into the posts. The bottom weights gather towards the midpoint.
    def net(i,j):
        u=i/32
        x=1.385*(2*u-1)
        return (x,.009+.084*sin(3.4*u+1.16*j/11)*sin(pi*u),
                1.39-.94*j/11-(.287-.11*j/11)*sin(u*pi)+.024*sin(41*u)*j/11)
    line(f,[net(i,0) for i in range(33)],.024)
    line(f,[net(i,11) for i in range(33)],.014)
    for i in range(0,33,4):
        x,y,z=net(i,0)
        line(f,[(x,-.048,1.497),(x,-.005,1.551),(x,.049,1.487),(x,y,z)],.013,'Flax')
        f.round('Wood',x,y,z-.04,.043,.082,9,c=.975)
        x,y,z=net(i,11)
        f.round('Lead',x,y,z-.063,.031,.08,7,c=.84)
    for j in range(11):
        for i in range(32):
            a,c=(i,i+1) if (i+j)%2 else (i+1,i)
            f.rod('Flax',net(a,j),net(c,j+1),.0051,n=4,c=.695)
    for s in (-1,1):
        line(f,[(s*1.402,0,.298),net(16+16*s,11)],.018)
    coil(f.sub(-1.093,.347,-.019),.158,5,'Basket')
    b.box('Collision',0,0,.18,2.88,.137,1.37)


def porter_table(f,b):
    # Sail patches, fittings and a length of spliced rope, off the road.
    table=timber(f,b,.804,1.2,.41,'TideWood')
    for s in (-1,1):
        x=1.097*s
        f.box('Wood',x,-.337,.791,.099,.11,1.259,.011,c=.758,grain=3)
        for j in range(3):
            f.ring('Rope',x,-.337,1.873+j*.026,.079,.014,9,5,c=.706)
    f.rod('TideCedar',(-1.36,-.27,1.925),(1.36,-.27,1.925),.046,n=10)
    for x,c,w,l in [(-.462,2,.913,.841),(.398,0,.719,.653)]:
        textile(f.sub(x,-.22,1.969),w,l,c,True)
    for i in range(4):
        bolt(table.sub(x=-.994+i*.197,y=.134),BONE if i%2==0 else LAUREL,.411)
    for x,s in ((.094,.132),(.57,.189)):
        coil(table.sub(x,.134),s,4)
    b.box('Collision',0,-.328,.804,2.25,.144,1.18)


def barrel(f,h=.867,r=.336):
    f.lathe('TideWood',0,0,0,[(0,.81*r),(.11*h,.884*r),(.51*h,r),(.916*h,.898*r),
                              (h,.84*r),(h,.742*r),(.955*h,.74*r)],18,c=.94,smooth=False)
    for y,t in ((.053,.853),(.232,.93),(.773,.946),(.94,.888)):
        f.drum('Iron',0,0,h*y-.021,t*r,.049,n=18,c=.61,b=.003)
    f.drum('TideCedar',0,0,h*.948,.763*r,.012,18,c=.693)


def mole(f,b):
    # Portable line, spare wooden fenders and one salt-stained cask.
    barrel(f.sub(x=-1.436,z=-.009))
    b.drum('Collision',-1.436,0,-.017,.338,.874,12)
    coil(f.sub(x=-1.437,z=.824),.175,3)
    for i in range(4):
        h=i*.148-.006
        for end in (-.796,1.195):
            f.box('Wood',end,0,h,.124,.758,.086,.011,c=.721,grain=2)
        for j in range(4):
            y=(j-1.5)*.163
            f.box('TideCedar',.24,y,.086+h,2.43+.092*cos(i+j),.141,.062,.006,c=.819,grain=1)
    for x in (-.45,.814):
        for side in (-1,1):
            u=x+.015*side
            line(f,[(u,-.35,.006),(u,-.35,.48),(u,-.303,.595),
                    (u,.296,.595),(u,.344,.551),(u,.344,.023)],.022)
    for y in (-.138,.138):
        f.rod('TideWood',(-.952,y,.706),(1.432,y,.706),.115,n=12)
        for x in (-.769,1.284):
            f.rod('Rope',(x-.045,y,.706),(x+.045,y,.706),.131,n=12,c=.81)
    for x in (-.55,1.145):
        line(f,[(x,-.312,.566),(x,-.26,.774),(x,-.154,.841),
                (x,.154,.841),(x,.262,.774),(x,.312,.563)],.025)
    b.box('Collision',.239,0,-.021,2.478,.69,.834)


def mooring(f,b):
    for x,r,k in ((-.342,.244,5),(.31,.196,4)):
        q=f.sub(x,0,0,k=1.08)
        coil(q,r,k)
        coil(q.sub(z=k*.031),r-.035,4,'Basket')
        b.drum('Collision',x,0,-.012,(r+.012)*1.08,(k+4)*.031,n=10)
    # Low laid rope only. The walking line remains far outside both coils.
