"""The great landing stair, flanking marble animals and west service gate."""
import stonework as sw
from mason import Frame
from marmara_site import STAIRS, GALLERY, QUAY, TERRACE, station
from palace_mason import floor, flight, frame, lantern, shaft
from palatine_dress import frieze, dress
from house import hipped_roof


def beasts(p,q):
    """Stone variants of our workshop's reclining cat, facing the ship."""
    import guardians as g

    class Carving(sw.Piece):
        def slot(self, mat):
            tone = {g.MANE:'Proconnesian',g.UMBRA:'SlabGrey', g.ONYX:'Black',
                    'RedSmalt':'SlabGrey'}
            return super().slot(tone.get(mat, 'PalatineVein'))

    statue=Carving('FH_BoukoleonLion',df=False)
    g.lion(Frame(statue,k=1.67),1)
    statue.save(auto=False)
    for s in (-1,1):
        x = 7.43*s
        t=p.sub(x,3.69,QUAY)
        for z,w,d,h,m in ((-.045,2.56,4.61,.327,'PalatineBlock'),(.28,2.38,4.46,.123,'Verde'),
                          (.382,2.22,4.32,.763,'PalatineVein'),(1.129,2.45,4.54,.194,'Proconnesian')):
            t.box(m,0,0,z,w,d,h,.031,c=.88,chip=.61)
        frieze(t,0,2.164,.61,2.16,.331)
        for a in (-90.,90.):
            frieze(t.sub(a=a),0,1.11,.62,4.22,.312)
        q.box('Collision',x,3.69,QUAY,2.39,4.47,1.32)
        q.box('Collision',x,3.71,QUAY+1.298,1.54,3.72,1.59)
        q.box('Collision',x,4.65,QUAY+2.82,1.34,1.91,1.1)
        t.instance('FH_BoukoleonLion',0,0,1.322,a=6.4*s)


def stairs(p,q):
    # Treads are real on the visual assembly, smooth on the movement body.
    for j,(v,z,length,rise,n) in enumerate(STAIRS):
        flight(p,q,0,-v,z,180.,10.,length,rise,n,'PalatineVein',base=-5.05)
        back = STAIRS[j+1][0] if j+1<len(STAIRS) else 52.
        floor(p,q,-5.,5.,-back,-v-length,z+rise,'Pavonazzetto',-5.05)
        for s in (-1,1):
            x=s*4.897
            for h,r,m in ((.48,.084,'PalatineBlock'),(.56,.041,'Giallo'),
                          (.94,.118,'Verde'),(1.06,.079,'PalatineVein')):
                a=(x,-v,z+h)
                b=(x,-v-length,z+h+rise)
                p.beam(m,a,b,.22,r)
                if j in (0,1,3):
                    p.beam(m,b,(x,-back,z+h+rise),.22,r)
            for i in range(1,n,2):
                h=rise*i/n
                p.drum('Proconnesian',x,-v-i*length/n,z+h+.487,.1,.46,9,top=.061)
            for y,h in ((-v,z),(-v-length,z+rise)):
                p.box('PalatineVein',x,y,h-.04,.394,.39,1.17,.019)
                p.drum('Giallo',x,y,h+1.096,.218,.135,8,top=.125)
                p.round('Verde',x,y,h+1.295,.137,n=12)
    # The cross passage at 11 m is open to the long seaward galleries.
    for side in (-1,1):
        x=side*7.5
        p.box('PalatineBond',x,-12.6,GALLERY-.19,5,25.2,9.07,c=.83)
        q.box('Collision',x,-12.6,GALLERY-.19,5,25.2,9.07)
        for v,h in ((7.2,4.6),(16.2,7.8),(35.,13.5)):
            p.box('Proconnesian',side*4.987,-v-.9,h-.016,.052,1.798,2.296,c=.88)
            for z,d,m in ((2.1,.069,'Verde'),(2.27,.124,'Giallo')):
                p.box(m,side*4.954,-v-.9,h+z-d/2,.122,1.812,d,c=.84)
        # Hide the stair seam and the squared returns with a sloping dado.
        p.box('PalatineBond',side*5.39,-12.6,1.36,.775,25.2,9.65,c=.774)
        # Revetted returns, graduated to follow each rest.
        for v,z,length,rise,n in STAIRS:
            rev=p.sub(x=side*4.987,y=-v,z=z,a=side*90.)
            rev.box('Proconnesian',-side*length*.5,0,0,length,.041,rise+2.22,c=.829)
            for m,d,h in (('Verde',.026,2.1),('Giallo',.035,2.27)):
                rev.beam(m,(0,d,h),(-side*length,d,h+rise),.069,.124)
        # A face of the upper retaining wall encloses the last two flights.
        p.box('PalatineVein',side*5.18,-36,12.21,.42,12,3.787,c=.8)
    # Cross-vaults and ceiling lights above each flight.
    for v,z in ((1.22,8.23),(8.49,10.27),(17.26,12.58),(24.74,13.72)):
        p.arch('PalatineVein',0,-v,z,4.956,.63,.47,n=34,rise=3.65)
        p.voussoirs('PalatineBlock',0,-v+.319,z,4.955,.112,.44,n=25,
                    accent='Proconnesian',rise=3.65)
        for s in (-1,1):
            h=max(1.25,z-5.99)
            p.box('PalatineVein',s*4.935,-v,h,.226,.59,z-h,.023,c=.91)
            p.box('Giallo',s*4.857,-v,z-.186,.329,.75,.203,.016,c=.93)
        lantern(p,0,-v,z+3.713,1.41,1.17,power=205,reach=853)
    for i,y in enumerate((0,4.8,11.,19.8)):
        end=(4.8,11.,19.8,25.2)[i]
        spring=(8.62,10.67,13.02,14.1)[i]
        p.arch('GoldVault',0,-(y+end)*.5,spring,5.,end-y,.36,n=28,rise=3.65,c=.677)
        p.spandrel('PalatineBond',0,-y-.077,spring,5,.159,19.97,n=28,rise=3.65)
        q.spandrel('Collision',0,-y-.077,spring,5,.159,19.97,n=14,rise=3.65)
    # At the first arch and on the upper hall use a continuous timber lid.
    p.slab('Cedar',0,-15,20.11,20,30,.241,c=.731)
    p.spandrel('PalatineBond',0,-25.007,14.11,5.,.38,19.932,n=28,rise=3.66)
    for side in (-1,1):
        p.box('PalatineVein',side*7.51,-29.51,16.06,5.,.972,3.821,c=.89)
        q.box('Collision',side*7.51,-29.51,16.06,5.,.972,3.821)
    p.spandrel('PalatineBond',0,-29.54,16.129,5.,.89,19.94,n=28,rise=3.)
    p.voussoirs('PalatineVein',0,-29.079,16.13,4.997,.23,.421,27,
                accent='Cipollino',rise=3.)
    lantern(p,0.,-27.511,19.883,2.454,1.357,power=257,reach=929)
    q.slab('Collision',0,-15,20.11,20,30,.228)
    for y in range(1,30,2):
        p.box('PalaceOak',0,-y,19.48,19.62,.281,.44,.02,grain=1)
    for s in (-1,1):
        for y in (-14.72,-21.,-25.08,-29.64):
            shaft(p,q,s*9.52,y,11.,8.49,.389,'Verde')
    hipped_roof(p.sub(0,-15,a=90.),30.,20.,20.08,.39,.31,tiles='UmberTiles',
                proxy=q.sub(0,-15,a=90.))


def portal(p,q):
    """A high arch rather than a church front. Shade it with a short hood."""
    for s in (-1,1):
        x=7.5*s
        p.box('PalatineBond',x,.48,QUAY,5.,.97,18.7,.012,c=.89)
        dress(p,x,.964,QUAY,5.,3.03,6,1.07,.12)
        q.box('Collision',x,.48,QUAY,5.,.97,18.7)
        p.box('PalatineVein',s*5.309,.587,QUAY,.63,1.26,7.24,.042,chip=.91)
        p.box('Verde',s*5.473,1.216,2.09,.118,.11,6.38,.012)
        for i in range(4):
            p.box('PalatineVein',x,1.027,5.21+i*.881,4.89,.182,.12,.012,c=.81)
        shaft(p,q,s*9.089,1.37,QUAY,12.91,.524,'Cipollino')
        p.box('PalatineVein',s*6.61,.863,8.143,3.202,1.167,.481,.028,c=.889)
    p.spandrel('PalatineBond',0,.48,8.62,5.,.959,19.83,n=36,rise=3.65)
    q.spandrel('Collision',0,.48,8.62,5.,.959,19.83,n=16,rise=3.65)
    p.voussoirs('PalatineVein',0,1.055,8.62,5.,.361,.61,29,'Giallo',6,rise=3.65)
    p.arch('Verde',0,1.077,8.62,5.613,.294,.121,n=39,rise=4.263)
    p.arch('PalatineVein',0,1.056,8.62,5.737,.241,.196,n=39,rise=4.385)
    p.box('PalatineVein',0,1.056,14.29,20.426,2.42,.503,.039,c=.94)
    frieze(p,0,2.272,14.341,20.24,.352)
    for i in range(9):
        x=(i-4)*2.08
        p.box('PalatineVein',x,1.05,14.764,1.892,.322,3.722,.023,c=.81)
        p.box('Verde',x,1.233,14.938,1.59,.089,3.361,.021,c=.777)
        p.box('Porphyry',x,1.279,15.07,1.358,.062,3.087,.021,c=.76)
        t=p.sub(x,1.327,16.569)
        for a in (-1,1):
            t.beam('PalatineVein',(a*.603,0,0),(0,0,1.42),.065,.067)
            t.beam('PalatineVein',(a*.603,0,0),(0,0,-1.42),.065,.067)
        t.box('Giallo',0,.011,-.312,.616,.106,.624,.042,c=.94)
        t.rod('PalaceBraid',(0,.03,0),(0,.091,0),.253,n=16)
    for z,d,h,m in ((18.48,1.85,.29,'PalatineVein'),(18.77,1.69,.68,'PalatineBlock'),
                    (19.41,2.01,.338,'PalatineVein'),(19.73,2.31,.281,'Giallo')):
        p.box(m,0,.43,z,20.463,d,h,.021,c=.86)
    hipped_roof(p.sub(0,1.1),20.55,2.51,19.94,.281,.42,tiles='UmberTiles',
                proxy=q.sub(0,1.1))
    beasts(p,q)


def service(p,q):
    """The broad western marble portal. A screen ends the service passage."""
    x=-66.
    floor(p,q,-68.,-64.,-30.,0.,QUAY,'TidePaleFlags',-5.12)
    p.box('PalatineBond',x,-13.5,6.4,4.,27.,4.6,c=.82)
    q.box('Collision',x,-13.5,6.4,4.,27.,4.6)
    p.box('PalatineBond',x,-28.5,QUAY,4.,3.,GALLERY-QUAY,c=.78)
    q.box('Collision',x,-28.5,QUAY,4.,3.,GALLERY-QUAY)
    p.slab('TidePaleFlags',x,-15,11.0,4,30,.139)
    q.slab('Collision',x,-15,11.,4.,30.,.19)
    for y in (-.055,-27.):
        core=p.sub(x,y)
        frame(core,0,.182,QUAY,4.,4.991,thick=.83,m='PalatineVein',inner='Porphyry')
        core.box('PalatineBlock',0,.277,6.713,5.06,.984,.844,.026,c=.85)
        frieze(core,0,.776,6.894,5.021,.472,.88)
        core.box('Proconnesian',0,.278,7.549,5.232,1.043,.134,.011,c=.9)
    for s in (-1,1):
        p.box('PalatineBond',x+2.12*s,-13.5,QUAY,.25,27.,5.01,c=.78)
        for v in (1.69,10.66,19.63):
            t=p.sub(x+1.989*s,-v-3.42,a=s*90)
            dress(t,0,0,QUAY,6.83,1.38,3,.98,.047,tint=.892)
    for i in range(4):
        y=-1.98-7.41*i
        p.arch('ArchBrick',x,y,4.83,1.897,.617,.35,rise=1.423)
        for s in (-1,1):
            p.box('PalatineVein',x+s*1.998,y,QUAY,.221,.61,3.45,.013)
        if not i%2:
            lantern(p,x,y,6.3,1.67,.94,power=209,reach=816)
    for j in range(18):
        p.box('OldDoor',x+(j-8.5)*.221,-26.943,QUAY,.215,.159,4.998,.011,
              c=p.rng.uniform(.62,.89),grain=3,offset=True)
    for z in (1.53,2.47,4.85,6.04):
        p.box('DullIron',x,-26.846,z,3.992,.062,.149,.014,c=.73)
        for j in range(12):
            p.rod('Bronze',(x+(j-5.5)*.326,-26.82,z+.071),
                  (x+(j-5.5)*.326,-26.793,z+.071),.032,n=7)
    for j in range(14):
        p.box('TideWood',x+(j-6.5)*.273,-26.694,2.344,.092,.098,2.712,.008,c=.61)
