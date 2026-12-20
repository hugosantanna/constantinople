"""Justinian's reservoir. Original mesh profiles, spolia and brick vaults.

Square bays and corbelled surrounds are constructed at full scale. One small
set of shaft meshes supplies every row. Repeated bays are drawn by RegiaRow.
"""
from math import cos, sin, sqrt, pi, tau, radians
from random import Random
import stonework as sw
from mason import Frame
from basilica_site import SITE, STEP, HEADS, EYE, WATER


def column(key,stone,leaves=False,joint=0.,special=''):
    p=Frame(sw.Piece(key,df=False))
    p.box('GrovePaleStone',0,0,0,1.371,1.371,.263,.019,c=.64,chip=1.)
    a=.214
    if special=='mask':
        p.box('GrovePaleStone',0,0,.236,1.33,1.32,1.366,.045,c=.76,chip=1.23)
        p.box('GrovePaleStone',0,0,1.593,1.357,1.357,.172,.021,c=.86)
        a=1.745
    p.lathe(stone,0,0,a,[(0,.614),(.131,.614),(.167,.571),(.225,.591),(.269,.542),
            (.305,.471),(.399,.424),(.427,.444),(.458,.444),(.486,.422)],26,.71)
    # The darker stone at the waterline is localized to the reservoir.
    start=a+.46
    p.lathe(stone,0,0,0,[(start,.424),(start+.121,.421),(.93 if a<1. else start+.253,.418)],
            32,.58,caps=False)
    lo=.928 if a<1. else start+.25
    p.lathe(stone,0,0,0,[(lo,.418),(2.64,.412),(6.8,.386),(7.893,.369),
            (8.007,.392),(8.073,.387),(8.107,.431),(8.164,.432)],32,.91,caps=False,phase=.37,warp=.006)
    if joint:
        p.drum('Mortar',0,0,joint,.409,.027,26,c=.58)
        p.ring(stone,0,0,joint+.061,.403,.024,24)
    if special=='eye':
        # Relief knots with concentric ribs. A shallow V tapers the upper end.
        for row in range(11):
            for j in range(7):
                f=p.sub(z=1.31+.593*row,a=(j+.5*(row%2))*360./7)
                radius=.419-.0041*row
                for r in (1.,.72,.48):
                    def knot(t):
                        u=.148*sin(t)*(.91-.46*cos(t))*r
                        return (sqrt(radius**2-u*u)+.018+.012*(1.-r),u,.247*cos(t)*r)
                    for i in range(15):
                        f.rod('Cipollino',knot(tau*i/15),knot(tau*(i+1)/15),.0151,n=5,c=.9)
                f.round('Verde',radius+.019,0,-.088,.046,.121,n=9,c=.92)
    if leaves:
        p.lathe(stone,0,0,8.13,[(0,.427),(.11,.45),(.407,.466),(.58,.523),(.709,.595)],24,.79)
        for j in range(8):
            f=p.sub(z=8.18,a=j*45.)
            for h,s in ((0.,1.),(.239,.815)):
                b=f.sub(z=h,a=22.5 if h else 0)
                for t in (-1.,1.):
                    # A rolled leaf splits at its spine, with recessed lateral cuts.
                    for n in range(4):
                        z=n*.077*s
                        tip=(.48+.039*n,t*(.122-.007*n)*s,z+.083*s)
                        a=(.449+.041*n,0.,z)
                        c=(.489+.036*n,0.,z+.108*s)
                        b.face(stone,[a,tip,c] if t>0 else [c,tip,a],c=.96)
                    b.rod(stone,(.449,0,.03),(.62,t*.064,.326*s),.024,.9,6)
                b.round(stone,.608,0,.271*s,.068,.11,n=8,c=.88)
            f.rod(stone,(.494,0,.309),(.62,0,.611),.071,.9,8)
            f.rod(stone,(.628,-.073,.591),(.628,.073,.591),.11,.94,12)
        p.box(stone,0,0,8.818,1.313,1.313,.173,.037,c=.852,chip=.61)
    else:
        p.lathe(stone,0,0,8.144,[(0,.48),(.083,.494),(.173,.529),(.189,.58)],22,.87)
        p.box(stone,0,0,8.308,.964,.964,.126,.015,c=.844)
        for j in range(4):
            f=p.sub(a=90*j)
            f.face(stone,[(-.469,-.47,8.402),(.469,-.47,8.402),
                         (.643,-.643,8.878),(-.643,-.643,8.878)],c=.87)
        p.box(stone,0,0,8.84,1.34,1.34,.16,.022,c=.89,chip=.73)
    return p.mesh.save(False)


def gorgon(key,side):
    # Sculpt directly into a block face. This is a new relief in the round,
    # never an image projected onto the marble. Local X and Z rotate as a pair.
    p=Frame(sw.Piece(key,df=False))
    stone='GrovePaleStone'
    def pt(x,z,r):
        a,b=(z,-x) if side else (-x,-z)
        return (a,.618+r,1.026+b)
    def braid(path,r,c=1.):
        for i,(a,b) in enumerate(zip(path,path[1:])):
            p.rod(stone,pt(*a),pt(*b),r*(1.-.36*i/len(path)),c=c,n=9)
    # Forehead, cheeks and chin with displacement for the paired orbits.
    def face(a,t):
        x=.463*cos(a)*sin(t)*(.96+.14*cos(t))
        z=.548*cos(t)
        d=.324*sin(a)*sin(t)
        d-=.084*sum(pow(2.71828,-((x-s*.191)**2/.009+(z-.077)**2/.006)) for s in (-1.,1.))
        return pt(x,z,d+.024)
    for i in range(36):
        for j in range(20):
            a,b=pi*i/36,pi*(i+1)/36
            c,d=pi*j/20,pi*(j+1)/20
            quad=[face(a,c),face(b,c),face(b,d),face(a,d)]
            if not j:quad.pop(1)
            if j==19:quad.pop()
            p.face(stone,quad[::-1],c=.87)
    for s in (-1,1):
        braid([(s*.025,.173,.315),(s*.147,.21,.357),(s*.249,.201,.323),
               (s*.357,.148,.24)],.048,.976)
        eye=[(s*.075,.077,.322),(s*.159,.12,.32),(s*.23,.116,.313),
             (s*.31,.088,.259),(s*.209,.039,.312),(s*.15,.044,.331),(s*.075,.077,.322)]
        braid(eye,.019,.93)
        p.round(stone,*pt(s*.184,.011,.271),.067,.137,n=14,c=.73)
        p.rod(stone,pt(s*.186,.076,.285),pt(s*.186,.076,.344),.027,.42,12)
        braid([(0,.162,.303),(s*.043,.05,.366),(s*.05,-.091,.404),
               (s*.101,-.122,.34),(s*.074,-.156,.317)],.048,.971)
        braid([(0,-.25,.298),(s*.05,-.243,.304),(s*.132,-.267,.249)],.031,.9)
        braid([(0,-.301,.289),(s*.071,-.293,.269),(s*.132,-.267,.249)],.032,.891)
        for j in range(5):
            braid([(s*(.026+.092*j),.417-.012*j*j,.212),
                   (s*(.084+.108*j),.546-.031*j*j,.259),
                   (s*(.166+.093*j),.599-.046*j*j,.219),
                   (s*(.218+.082*j),.508-.044*j*j,.32),
                   (s*(.248+.068*j),.399-.053*j*j,.314)],.088,.82+.035*(j%3))
        for j in range(4):
            braid([(s*(.37+.041*j),.261,.145),(s*(.537+.012*j),.071,.202),
                   (s*(.424+.041*j),-.103-.022*j,.248),
                   (s*(.463+.037*j),-.291-.04*j,.23),
                   (s*(.35+.008*j),-.46-.026*j,.199),
                   (s*(.172+.06*j),-.497-.029*j,.149)],.069,.798+.033*j)
    return p.mesh.save(False)


def bay():
    p=Frame(sw.Piece('FH_BasilicaSail',df=False))
    # The square brick courses step inward above the arches. Rippled mortar
    # bands catch the light without flattening all 377 bays into a barrel.
    h=STEP/2
    def crown(x,y):
        return 8.92+sqrt(max(.036,3.433**2-x*x-y*y))*.924
    for j in range(4):
        f=p.sub(a=90*j)
        # Half of each arch is in this bay. Its mate is in the next bay.
        f.spandrel('OldBrick',0,-h+.162,8.93,1.92,.326,11.487,20,.821,rise=1.934)
        f.voussoirs('ArchBrick',0,-h+.217,8.965,1.903,.491,.348,
                     n=23,accent='PaleBrick',every=8,c=.913,rise=1.893,gap=.009)
        f.box('OldBrick',-2.16,-h+.161,8.961,.48,.322,2.528,c=.81)
        f.box('OldBrick',2.16,-h+.161,8.961,.48,.322,2.528,c=.81)
        for i in range(19):
            a,b=h*i/19,h*(i+1)/19
            n=max(2,2*i)
            for k in range(n):
                l,r=2*k/n-1,2*(k+1)/n-1
                uv=[(a*l,-a),(a*r,-a),(b*r,-b),(b*l,-b)]
                if i==0:uv.pop(1)
                f.face('OldBrick',[(x,y,crown(x,y))for x,y in uv],p.rng.uniform(.79,.94))
                if i%2 and i<17:
                    f.face('Mortar',[(x,y,crown(x,y)-.006)for x,y in
                          ((a*l,-a),(a*r,-a),((a+.019)*r,-a-.019),((a+.019)*l,-a-.019))],.653)
    return p.mesh.save(False)


def build_hall():
    columns=[column('FH_BasilicaShaft'+str(i),m,i<2,h)for i,(m,h) in enumerate((
        ('Proconnesian',0.),('MarbleCut',3.91),('GrovePaleStone',0.),
        ('Proconnesian',4.55),('Pavonazzetto',0.),('Limestone',0.),('MarbleCut',0.)))]
    mask=column('FH_BasilicaSpolium','Proconnesian',True,special='mask')
    eye=column('FH_BasilicaKnot','Cipollino',special='eye')
    heads=[gorgon('FH_BasilicaGorgon'+str(i),i==1)for i in range(2)]
    sail=bay()
    rng=Random(5271150)
    frame=SITE.sub(mesh=sw.Piece('FH_BasilicaShell'))
    body=SITE.sub(mesh=sw.Piece('FH_BasilicaBody','Proxy'))
    points=[(round((i-13.5)*STEP,1),round((j-5.5)*STEP,1))for i in range(28)for j in range(12)]
    ornate=set(rng.sample([pt for pt in points if pt!=EYE and (*pt,0) not in HEADS],96))
    for x,y in points:
        name=eye if (x,y)==EYE else mask if (x,y,0) in HEADS else (
            rng.choice(columns[:2]) if (x,y) in ornate else rng.choice(columns[2:]))
        frame.instance(name,x,y,0.,90*rng.randrange(4))
        body.drum('Collision',x,y,0,.425,8.971,12)
    for i,pos in enumerate(HEADS):
        frame.instance(heads[i],*pos)
        body.box('Collision',pos[0],pos[1],0,1.41,1.88,1.79)
    for i in range(-14,15):
        for j in range(-6,7):
            frame.instance(sail,i*STEP,j*STEP,0.,90.*rng.randrange(4))
    frame.slab('Mortar',0.,0.,0.,140.,63.,.85,c=.634)
    body.slab('Collision',0.,0.,0.,140.,63.,.36)
    frame.box('OldBrick',0.,0.,12.068,142.,66.,.84,c=.577)
    body.box('Collision',0.,0.,11.918,142.,66.,.5)
    for k in range(4):
        f,b=frame.sub(a=90*k),body.sub(a=90*k)
        w,d=(139.2,31.2) if k%2==0 else (62.4,69.6)
        b.box('Collision',0.,d+2.4,0.,w+1.,4.8,12.)
        f.box('TideOldBrick',0.,d+2.4,-.39,w+1.,4.8,12.71,c=.774)
        f.box('TideMortar',0.,d+.013,.015,w,.085,2.82,c=.694)
        for z in (2.81,6.89,9.03):
            f.box('RedBrick',0,d-.011,z,w,.098,.12,c=.728)
        bevel=f.sub(w*.5-1.36,d-1.36,0,-45.)
        bevel.box('TideOldBrick',0.,.39,-.2,4.022,.8,12.62,c=.764)
        b.sub(w*.5-1.36,d-1.36,0,-45.).box('Collision',0.,.39,0,4.,.8,12.)
    frame.mesh.save()
    body.mesh.save()
    return dict(columns=len(points),corinthian=len(ornate)+len(HEADS),grid=[28,12],
                pitch=STEP,internalDimensions=[139.2,62.4],bays=29*13)
