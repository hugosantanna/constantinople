"""A fountain court with a curved walk facing the three exedrae of the hall.

The court is an explorable 1150 interpretation of an earlier ceremony site.
An open rear passage, a damaged parapet and storage provide quieter views.
"""
from math import cos, pi, radians, sin, tan
import stonework as sw
from mason import Frame
from house import hipped_roof, drape
from palatine_dress import dress, frieze
from palace_mason import pair, rail, floor, shaft, frame, lantern, garden, foliage
from first_hill_garden import overgrown, pot, vine
from east_fabric import deck, travel, exedra, coping, bed, cornice
from east_spouts import pinecone
import east_spouts_lion

Z=-8.25
HALL=(37.,484.)
CENTRE=(65.,484.)


def rosette(p,x,y,z,r,n=12):
    t=p.sub(x,y,z)
    for radius,level,m in ((1.,.009,'Proconnesian'),(.955,.018,'Verde'),(.837,.026,'PalatineVein'),
                           (.65,.032,'RedMarble'),(.57,.042,'Pavonazzetto'),(.239,.051,'Porphyry')):
        t.drum(m,0,0,level-.036,r*radius,.042,n*4,c=.889)
    for i in range(n):
        f=t.sub(a=360.*i/n)
        f.drum('Porphyry',0,.899*r,.021,.044*r,.009,10)
        f.drum('Giallo',0,.736*r,.029,.077*r,.011,12)
        f.drum('Verde',0,.406*r,.042,.309*r/n*5.5,.018,16,c=.805)
        f.drum('Proconnesian',0,.406*r,.054,.238*r/n*5.5,.008,16,c=.892)


def conch(t,b,side):
    # A loose brick shell around a finer facing. The continuous arched
    # opening is clear. Simplify the curve only on the outside of the proxy.
    inner,outer=4.115,4.853
    for i in range(12):
        angle=(i+.5)*15.
        s=t.sub(a=angle-90.)
        g=b.sub(a=angle-90.)
        w=2.*inner*tan(pi/24.)
        s.box('PalatineBond',0,(outer+inner)*.5,-.094,w+.216,.749,7.226,c=.875)
        g.box('Collision',0,(outer+inner)*.5,-.094,w+.123,.738,7.549)
        s.box('Verde' if i%3 else 'Porphyry',0,inner-.033,.369,w-.002,.068,3.35,.011,c=.838)
        for z,h,m in ((.022,.364,'PalatineVein'),(3.676,.206,'Pavonazzetto'),
                      (3.882,.186,'PalaceBraid'),(6.512,.215,'Proconnesian')):
            s.box(m,0,inner-.047,z,w+.006,.161,h,.008,c=.852)
        s.box('PalatineVein',0,inner-.094,.701,w*.722,.063,2.676,.013,c=.921)
        s.box('RedMarble' if i%3 else 'Cipollino',0,inner-.119,.819,w*.555,.084,2.439,
              .012,c=.831)
        if i in (2,4,7,9):
            s.box('CloudGlass',0,inner-.056,4.437,.594,.203,1.873,c=.843)
            for x in (-.33,0,.33):
                s.box('PalatineVein',x,inner-.121,4.395,.082,.098,1.981,.009,c=.79)
            s.box('Bronze',0,inner-.151,5.348,.673,.049,.063,c=.84)
            s.box('Dark',0,outer,4.409,.611,.075,1.883,c=.754)
            for x in (-.323,.323):
                s.box('Limestone',x,outer+.044,4.396,.098,.136,1.964,.009)
            s.box('PalatineVein',0,outer+.083,4.356,.887,.162,.122,.011)
        elif i==6 and side!=1:
            vine(s,0,outer+.019,0,scale=1.193)
    for m,r,h,w,a in [('PalatineVein',4.97,6.819,.367,1.),
                      ('Verde',4.946,7.194,.114,1.),
                      ('PalatineVein',5.061,7.306,.327,1.)]:
        t.lathe(m,0,0,h,[(0,4.003),(0,r),(w,r),(w,4.003)],32,c=.879,caps=False,span=180.)
    # The two nested half shells use opposite winding, gold to the soffit.
    arc=[(sin(pi*j/32.),cos(pi*j/32.)) for j in range(17)]
    t.lathe('GoldVault',0,0,6.685,[(v*3.437,u*4.095) for v,u in reversed(arc)],32,
            c=.784,caps=False,span=180.)
    t.lathe('UmberTiles',0,0,7.574,[(v*3.136,u*4.947) for v,u in arc],32,
            caps=False,span=180.)
    b.lathe('Collision',0,0,7.4,[(v*3.32,u*4.839) for v,u in arc[::2]],16,
            caps=False,span=180.)
    t.arch('Proconnesian',0,-.117,6.657,4.035,.513,.511,n=29,rise=3.458)
    t.voussoirs('Giallo',0,-.45,6.665,4.098,.198,.374,27,'Pavonazzetto',4,rise=3.445)
    t.spandrel('PalatineBond',0,0,6.662,4.002,.479,11.15,n=24,rise=3.435)
    b.spandrel('Collision',0,0,6.664,4.007,.482,11.17,n=15,rise=3.43)
    if side==0:
        # A niche off the hall still holds a marble dais, with a seat and footstool.
        t.drum('Porphyry',0,1.495,.01,2.264,.163,28,c=.861)
        b.drum('Collision',0,1.495,0,2.264,.171,24)
        coping(t,b,0,2.78,.185,2.74,.747)
        t.box('PalaceDiaper',0,2.752,.674,1.899,.638,.147,.062,c=.862)
        t.box('Verde',0,3.098,.169,2.856,.181,1.368,.025,c=.846)
        b.box('Collision',0,3.098,.152,2.915,.192,1.431)
        t.box('PalaceBraid',0,3.092,1.528,2.893,.244,.118,.018,c=.81)
        t.box('Cedar',0,1.968,.174,1.045,.512,.231,.034,c=.781)
        for s in (-1,1):
            t.drum('Giallo',s*1.275,3.083,1.603,.122,.21,12)
            t.round('PalaceSilver',s*1.275,3.072,1.756,.125)
    else:
        coping(t,b,0,2.944,.017,3.611,.743)
        for s in (-1,1):pot(t,s*2.416,2.314,.012,'iris',yaw=side*33.,scale=1.339)
    for s in (-1,1):
        lantern(t,s*2.562,1.808,8.95,2.502,1.342,power=227,reach=876)


def hall(p,q):
    # Local +Y faces the water court (east in the game grid).
    t=p.sub(*HALL,a=-90.)
    b=q.sub(*HALL,a=-90.)
    rosette(t,0.,0.,.002,5.79,16)
    for i in (0.,90.,180.):
        a=t.sub(a=i+90.)
        g=b.sub(a=i+90.)
        # The back and the two ends are pierced by large conches.
        conch(a.sub(0,8.912),g.sub(0,8.912),int(i/90)-1)
        for s in (-1,1):
            a.box('PalatineBond',s*6.693,8.94,-.133,5.38,.826,11.31,c=.818)
            g.box('Collision',s*6.693,8.94,-.13,5.38,.844,11.31)
            a.box('PalatineVein',s*6.365,8.483,.009,4.357,.149,5.489,c=.84)
            a.box('Verde',s*6.372,8.382,.558,3.971,.146,4.484,.034,c=.842)
            a.box('Pavonazzetto',s*6.372,8.267,.702,3.661,.144,4.227,.023,c=.88)
            a.box('Porphyry',s*6.372,8.157,.923,3.306,.127,3.742,.031,c=.79)
            shaft(a,g,s*4.317,8.116,.018,6.613,.473,'Proconnesian')
            drape(a,s*6.71,8.071,8.995,2.589,5.846,'PalaceCarmine',1)
            a.box('PalatineVein',s*6.691,9.39,.23,5.261,.243,.362,.012,c=.853)
            for z in (3.245,6.423,9.841):
                a.box('PalatineBlock',s*6.705,9.393,z,5.332,.149,.166,.014,c=.87)
    for x in (-8.975,-2.992,2.992,8.975):
        shaft(t,b,x,8.926,0,6.619,.5,'RedMarble')
    for j in range(3):
        x=(j-1)*5.984
        t.spandrel('PalatineBond',x,8.938,6.613,2.992,.82,11.161,n=19,rise=2.728)
        b.spandrel('Collision',x,8.938,6.613,2.992,.806,11.161,n=15,rise=2.728)
        for s in (-1,1):
            t.voussoirs('PalatineVein',x,8.938+s*.457,6.614,2.991,.189,.41,
                        21,'Cipollino',4,rise=2.727)
    for j in range(4):
        f=t.sub(a=j*90.)
        for z,h,m in [(10.222,.182,'Giallo'),(10.398,.398,'PalatineVein'),(10.805,.418,'PalatineBlock')]:
            f.box(m,0.,9.131,z,19.27,1.241,h,.014,c=.813)
        frieze(f,0.,9.75,10.477,19.115,.269,.928)
        f.box('PalaceOak',0,8.455,10.486,18.226,.749,.678,.023,c=.755,grain=1)
    for i in range(7):
        for j in range(7):
            x,y=(i-3)*2.55,(j-3)*2.55
            t.box('Cedar',x,y,10.917,2.549,2.549,.287,c=.803)
            t.box('Verde',x,y,10.841,2.318,2.317,.116,c=.649)
            t.box('PalaceBraid',x,y,10.768,2.117,2.117,.104,c=.716)
            t.box('PalaceDiaper',x,y,10.714,1.979,1.979,.063,c=.768)
            t.drum('Giallo',x,y,10.668,.542,.062,14,c=.743)
            if i in (0,3,6) and j in (0,3,6):
                lantern(t,x,y,10.711,3.764,1.216,'Boughs',241,973)
    hipped_roof(t,19.78,19.78,11.127,.477,.404,tiles='UmberTiles',proxy=b)



def _flutes(p):
    # Alternating raised lobes are chased out of the sloping bronze wall.
    # Their tips finish under a broad, continuous silver rim.
    for i in range(48):
        f=p.sub(a=i*7.5)
        before=None
        for r,z,w,d in ((3.278,.334,.033,.003),(3.303,.414,.118,.05),
                        (3.357,.552,.172,.083),(3.386,.645,.115,.052),
                        (3.398,.711,.011,.005)):
            slab=[(r+d*k,w*j,z) for j,k in
                  ((-1.,-.295),(-.472,.68),(0.,1.),(.472,.68),(1.,-.295))]
            if before:
                for j in range(4):
                    f.face('Bronze',[before[j],before[j+1],slab[j+1],slab[j]],
                           .841+.033*(i%3)-.068*(j%3==0))
            before=slab
        f.rod('UmberBronze',(3.392,0.,.795),(3.461,0.,.795),.036,n=8,c=.82,end=.778)


def spouts(p,q):
    """Bronze, silver and a gilt pinecone at the centre of the terrace.

    The original court footprint and the two protection volumes stay fixed.
    The paired bronze lion heads are on the straight side of the Sigma.
    See Docs/EastSpouts.md for the account and the reconstructed details.
    """
    p.drum('Pavonazzetto',0,0,.051,4.063,.112,48,c=.895)
    p.lathe('Porphyry',0,0,.132,[(0.,3.423),(.13,3.486),(.19,3.36),
            (.223,3.302),(.224,2.89),(.111,2.88)],60,caps=False,c=.883)
    p.lathe('Bronze',0,0,0,[(.299,3.31),(.335,3.294),(.43,3.318),(.572,3.371),
            (.699,3.406),(.764,3.402),(.843,3.346),(.857,3.041),
            (.718,2.994),(.237,2.898)],72,caps=False,c=.796)
    _flutes(p)
    p.ring('GreenCopper',0.,0.,.334,3.328,.039,64,6,c=.797)
    p.lathe('PalaceSilver',0,0,0,[(.683,3.382),(.707,3.449),(.858,3.446),
            (.891,3.399),(.9,3.014),(.858,2.978),(.797,2.986),(.793,3.066)],
            72,caps=False,c=.951)
    p.ring('PalaceSilver',0.,0.,.872,3.438,.034,72,6,c=.987)
    p.ring('UmberBronze',0.,0.,.889,3.093,.016,64,6,c=.832)
    p.drum('Water',0,0,.732,3.027,.045,60,c=.973)
    q.drum('Collision',0,0,.001,3.459,.838,32)
    q.drum('Collision',0,0.,.578,1.13,2.784,16)

    p.lathe('Bronze',0,0,0,[(.702,1.12),(.829,1.052),(.889,.923),
            (.994,.925),(1.069,.698),(1.255,.443),(1.412,.407),(1.462,.573),
            (1.532,.638),(1.734,1.087),(1.826,1.146),(1.884,1.072),
            (1.85,.966),(1.678,.567),(1.677,.194)],40,caps=False,c=.864)
    for h,r,m in ((.906,.938,'UmberBronze'),(1.411,.426,'GreenCopper'),
                  (1.843,1.14,'PalaceSilver')):
        p.ring(m,0.,0.,h,r,.043,40,6,c=.864)
    p.drum('Water',0.,0.,1.77,.955,.062,38,c=.95)
    p.drum('GreenCopper',0.,0.,1.668,.339,.244,22,b=.016,c=.85)
    p.ring('PalaceSilver',0.,0.,1.879,.337,.021,28,6,c=.931)
    pinecone(p,1.898,'Gilt',1.381,.777,2.367,.448,.026,holes=8,phase=22.5,
             alternate=(2.069,.284))


def sigma(p,q):
    p=p.sub(*CENTRE)
    q=q.sub(*CENTRE)
    rosette(p,0.,0.,.007,8.461,24)
    spouts(p,q)
    east_spouts_lion.install(p,q)
    # The two ranks follow concentric arcs. Actual intermediate bearings
    # permit every other bay to stay open between the upper and lower walk.
    r0,r1=15.9,21.4
    count=14
    for i in range(count+1):
        a=-90.+180.*i/count
        t=p.sub(a=a)
        b=q.sub(a=a)
        shaft(t,b,r0,0.,0.,5.011,.342,'PalatineVein')
        shaft(t,b,r1,0.,0.,5.011,.382,'Verde')
        t.box('PalaceOak',18.65,0.,6.965,6.561,.3,.352,.016,c=.762,grain=1)
        # Hang oil only in the deeper bays. Side view remains clear.
        if i%2==0:
            lantern(t,18.65,0.,7.018,1.062,1.002,'Flask',184,754)
        if i==count:continue
        angle=radians(90./count)
        mid=p.sub(a=a+90./count)
        solid=q.sub(a=a+90./count)
        for r in (r0,r1):
            w=2.*r*sin(angle)
            x=r*cos(angle)
            f=mid.sub(x,0,a=90.)
            g=solid.sub(x,0,a=90.)
            f.spandrel('PalatineBond',0,0,5.004,w*.5,.675,7.151,n=18,rise=1.671)
            g.spandrel('Collision',0,0,5.004,w*.5,.678,7.151,n=10,rise=1.662)
            for s in (-1,1):
                f.voussoirs('PalatineVein',0,s*.359,5.011,w*.5,.187,.304,17,
                            'Cipollino',every=5,rise=1.661)
            f.box('Proconnesian',0,0,7.036,w+.131,.977,.276,.024,c=.859)
            frieze(f,0,.49,7.008,w+.082,.251)
            if i in (1,4,9,12) and r==r1:
                coping(f,g,0,.013,.022,3.155,.714)
                pot(f,-1.737,0,.012,'rose',scale=.829)
            if i in (3,10) and r==r1:overgrown(f,0,-.553,7.328,180.,.637,i%3)
        mid.box('Cedar',18.607,0,7.174,5.65,4.921,.237,c=.762,grain=2)
    for t,m in ((p,'UmberTiles'),(q,'Collision')):
        t.lathe(m,0,0,0.,[(7.278,22.082),(7.497,22.082),(8.822,18.67),(7.502,15.2),
                          (7.285,15.2),(7.278,22.082)],56,smooth=False,caps=False,a=-90.,span=180.)
    p.ring('PalatineVein',0,0,8.811,18.67,.146,56,8,a=-90.,span=180.)
    for s in (-1,1):
        t=p.sub(0,18.659*s)
        f=t.sub(a=-90.)
        f.profile('PalatineBond',[(-3.372,7.294),(3.372,7.294),(0.,8.792)],0.,.302,c=.796)
        t.box('PalatineVein',0,0,7.16,.355,6.952,.228,.022,c=.917)
        for j in range(3):
            shaft(p,q,-4.332-j*4.332,s*r0,.011,4.987,.329,'PalatineVein')
            p.box('MarbleCut',-2.166-j*4.332,s*r0,5.012,4.358,1.014,.729,.034,c=.873)
            p.box('Giallo',-2.166-j*4.332,s*r0,5.668,4.382,1.206,.118,.022,c=.841)
        p.box('PalatineVein',-12.919,s*r0,5.784,1.461,1.464,.296,.019,c=.873)
        pot(p,-13.938,s*13.987,.011,'herbs',scale=1.126)
        # The garden bed and the new receiving trough share the old outline.
        # Its west end and both lateral edges stay where they were.
        bed(p,q,-9.956,s*10.287,.0,3.32,6.932,25+s,'olive',a=90.,front=True)
    for a in (26,64,-27,-63):
        f=p.sub(a=a)
        b=q.sub(a=a)
        pot(f,10.844,0,.0,'iris',yaw=a,scale=1.242)
        coping(f,b,11.349,1.982,.011,2.518,.667,90.)
    for side in (-1,1):
        # Leave the unroofed north and south passages uninterrupted.
        for j in range(5):
            u=-12.588+5.96*j
            p.box('Verde',u,side*6.884,.012,5.96,.208,.013,c=.898)
            p.box('Giallo',u,side*7.086,.011,5.96,.152,.016,c=.79)


def build(world):
    with pair('SigmaHill') as (p,q):
        deck(p,q,22.,106.,457.5,511.5,Z,-17.9,'PaleFlags',n=((76.,6.),),s=None,
             w=((504.,5.),),e=((468.,5.),))
        deck(p,q,22.,87.,511.5,525.,Z,-18.986,'PaleFlags',n=None,w=((517.,5.),),
             e=(),faces='ESW')
        deck(p,q,93.,106.,511.5,525.,Z,-19.611,'PaleFlags',n=None,e=((514.,6.),),
             faces='ESW')
        deck(p,q,-6.,17.5,511.5,525.,-9.4,-16.76,'TidePaleFlags',
             s=((8.,6.),),e=((517.,5.),),n=((.0,5.),))
        # A careful cut in the northwest corner allows the older street to
        # climb towards the semicircle without taking away its parapet.
        travel(p,q,(76.,446.,-4.15),(76.,457.5,Z),6.,base=-14.)
        travel(p,q,(90.,511.5,Z),(90.,525.,-13.5),5.67,base=-18.98)
        travel(p,q,(17.5,517.,-9.4),(22.,517.,Z),4.884,base=-15.5)
        travel(p,q,(106.,514.,Z),(127.,514.,-15.),5.56,base=-22.5)
        exedra(p,q,102.87,514.,Z,5.656,-90.,2.574,3.851)
        cornice(p,106.,489.834,Z,38.094,-90.,9.7)
    with pair('ThreeExedrae',Z) as (p,q):
        hall(p,q)
    with pair('HalfMoon',Z) as (p,q):
        sigma(p,q)
        for i in range(3):
            x=37.+17.67*i
            bed(p,q,x,518.25,0.,5.007,12.336,8+i,'high',a=90.)
        for i in range(2):
            bed(p,q,99.25,481.13+i*18.241,0.,7.18,13.327,67+i,'olive',front=True)
            bed(p,q,34.066+19.97*i,463.027,0.,5.19,15.78,12+i,'high',a=90.)
        garden(p,q,94.526,461.735,1.634,'GroveCypressFork',0.,.931,0)
        garden(p,q,102.338,461.735,1.794,'Fig',0.,1.221,3)
        for j in range(6):
            garden(p,q,31.222+6.071*j,508.699,1.27,'YardSetCypress' if j%2 else 'Fig',
                   0.,1.019,j)
    return dict(datum=Z,fountain=list(CENTRE),hall=list(HALL),bays=14)
