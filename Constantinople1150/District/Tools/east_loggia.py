"""From the lower apartments to Boukoleon. All places in the same open world.

The change of axis is the central motif. Twin red-roofed loggias look
south from the palace grid. A verde runner turns towards the sea stair
across an eight-point wind rose. The little service flight at the west
meets the end of existing Marmara street 3069.
"""
from math import atan2, cos, degrees, hypot, pi, sin, tau
from random import Random

import marmara_site as sea
from east_fabric import deck, travel, bed, exedra, cornice, coping, keep
from east_orchards import stripes
from east_westwood_crowns import crowns
from first_hill_garden import pot, vine, overgrown
from palace_mason import shaft, pair, rail, floor, lantern, garden
from palatine_dress import frieze, dress
from house import hipped_roof, drape

HIGH,LOW,LAND=-12.5,-13.5,sea.SEA+sea.TERRACE
END=(-43.875,708.27,-22.73)
CUT=-52.
WEST,EAST=-12.,110.
LEFT=sea.world(0.,CUT)[0]


def back(x):
    u=(x-LEFT)/sea.C
    return u,sea.world(u,CUT)[1]


def wing(t,b,centre,n,step,marble):
    """Open, double-faced loggia with a stepped coved ceiling."""
    p=t.sub(centre,615.58)
    q=b.sub(centre,615.58)
    w=n*step
    d=10.894
    h=4.297
    upper=7.467
    for side in (-1,1):
        f=p.sub(0.,d/2*side,0.,0. if side==1 else 180.)
        body=q.sub(0.,d/2*side,0.,0. if side==1 else 180.)
        for i in range(n+1):
            x=(i-n*.5)*step
            if i in (0,n):
                f.box('PalatineBond',x,0,0,1.134,1.079,upper,.019,c=.842)
                body.box('Collision',x,0,0,1.134,1.079,upper)
                for a,z in enumerate((.021,.574,1.456,h-.712,h-.431,h-.161)):
                    f.box('PalatineVein',x,0,z,1.283,1.238,.163 if a else .408,.019,c=.871)
                vine(f,x,.59,0.,scale=1.103)
            else:
                shaft(f,body,x,0.,0.,h,.371,marble)
            if not i:continue
            x-=step/2
            r=step/2-.233
            f.spandrel('PalatineBond',x,0,h,r,.87,upper,n=19,rise=2.288)
            f.box('PalatineBond',x-r-.116,0,h,.232,.874,upper-h,c=.887)
            f.box('PalatineBond',x+r+.116,0,h,.232,.874,upper-h,c=.867)
            body.box('Collision',x,0,h,step,.925,upper-h)
            for side2 in (-1,1):
                f.voussoirs('PalatineVein',x,.454*side2,h,r,.181,.312,21,
                            'Giallo',5,rise=2.291)
                f.arch('Verde',x,.481*side2,h,r+.322,.121,.084,.829,n=25,rise=2.615)
            f.box('PalatineVein',x,.229,upper-.353,step-.012,.701,.299,.011,c=.884)
            # One narrow silk hanging between the arches. No cloth across exits.
            if i<n and i%3!=1:
                drape(f,x+step/2,.542,h-.148,.765,2.06,'Mulberry' if centre<49. else 'Indigo',1)
            if i in (2,n-1):
                overgrown(f,x-.382,.516,upper-.19,scale=.631,variant=i%3)
        frieze(f,0,.602,upper-.444,w+.24,.309)
    for s in (-1,1):
        x=w/2*s
        f=p.sub(x,0.,0.,90.*-s)
        body=q.sub(x,0.,0.,90.*-s)
        r=d*.5-.446
        f.spandrel('PalatineBond',0.,0.,3.44,r,.84,upper,n=31,rise=3.036)
        f.voussoirs('PalatineVein',0.,.391,3.44,r,.199,.42,29,'PaleBrick',4,rise=3.036)
        body.spandrel('Collision',0.,0.,3.44,r,.887,upper,n=18,rise=3.036)
        for j in (-1,1):
            g=f.sub(3.869*j,0.,5.97)
            g.rod('PalatineVein',(0,.39,0.),(0,.508,0.),.551,n=28)
            g.rod('Verde',(0,.508,0.),(0,.544,0.),.501,n=28)
            for k in range(10):
                a=tau*k/10
                g.beam('Giallo',(.109*cos(a),.563,.109*sin(a)),
                       (.462*cos(a),.563,.462*sin(a)),.076,.048)
            g.rod('Giallo',(0,.55,0.),(0,.609,0.),.216,n=18)
        frieze(f,0,.526,upper-.491,d+.227,.335)
    for level,material in ((6.966,'PalatineVein'),(7.303,'PalatineBlock')):
        p.box(material,0,0,level,w+1.288,d+1.221,.163,.017,c=.902)
    for i in range(n):
        x=(i+.5-n/2)*step
        f=p.sub(x=x)
        for j in (-1,1):
            k=f.sub(0.,j*2.698)
            k.box('PalaceOak',0,0,6.939,step-.29,5.122,.139,c=.829,grain=1)
            k.box('Cedar',0,0,6.898,step-1.091,4.294,.103,c=.87)
            for s in (-1,1):
                k.box('Giallo',2.067*s,0,6.853,.046,4.244,.049,c=.746)
                k.box('Giallo',0,2.083*s,6.853,4.179,.045,.049,c=.746)
            k.drum('Verde',0.,0.,6.82,1.566,.081,16,c=.778)
            k.drum('Giallo',0.,0.,6.79,1.308,.043,16,c=.869)
            k.drum('DaphneLaurel',0.,0.,6.77,1.219,.041,16)
        f.box('PalaceOak',-step*.5,0,6.807,.262,d,.381,.017,grain=2)
        f.box('PalaceOak',0.,0.,6.811,step,.237,.339,.014,grain=1)
        if i%2==(n//2)%2:
            lantern(f,0,0,6.842,1.578,1.215,power=302,reach=974)
        if abs(x)>5. and i%2==0:
            for s in (-1,1):
                coping(f,q.sub(x=x),0.,3.918*s,.016,3.546,.597)
                pot(f,2.143,3.913*s,0.,'rose' if s<0 else 'iris',61.*i,1.172)
        for j in (-1,1):
            f.slab('PalatineVein',0.,j*2.689,.014,step-.009,5.224,.098,c=.859)
            f.slab('Verde',0.,j*4.311,.017,step-.011,.118,.06,c=.795)
    hipped_roof(p,w+1.213,d+1.22,upper,.671,.338,tiles='UmberTiles',proxy=q)
    # Keep the loadbearing ceiling clear of the 3.35 m lamp sightline.
    q.box('Collision',0.,0.,6.797,w,d,.651)


def gallery(p,q):
    deck(p,q,-22.,47.,603.,629.,HIGH,-22.7,'TidePaleFlags',
         n=((8.,6.),),e=((615.58,6.),),s=((8.,6.),))
    deck(p,q,50.,119.,603.,629.,LOW,-27.7,'TidePaleFlags',
         n=((90.,6.),),w=((615.58,6.),),e=((615.58,5.7),),s=((90.,6.),))
    travel(p,q,(47.,615.58,HIGH),(50.,615.58,LOW),5.77,base=-22.63)
    travel(p,q,(8.,629.,HIGH),(8.,646.,LAND),5.821,base=-25.4)
    travel(p,q,(90.,629.,LOW),(90.,646.,LAND),5.821,base=-28.4)
    for x,z in ((8.,HIGH),(90.,LOW)):
        t=p.sub(z=z)
        b=q.sub(z=z)
        if x==8.:
            wing(t,b,x,9,5.81,'Cipollino')
        else:
            wing(t,b,x,7,6.17,'Verde')
        for s in (-1,1):
            u=x+13.796*s
            # Aim the swept crowns out from the columns of the west wing.
            seed=(65 if s<0 else 114) if x==8. else 88+int(x)+s
            bed(t,b,u,606.319,.0,2.565,17.13,seed,'olive',90.,True)
            bed(t,b,u,625.814,.0,2.516,16.448,75+int(x)+s,'low',90.,True)
            for j in (-1,1):
                pot(t,u+j*8.984,625.763,.0,'herbs',34.*j+s,1.419)
        stripes(t,x,606.618,6.936)
        stripes(t,x,625.13,7.013)
    # A narrow cypress fits the small east recess beside its last column.
    for x,z,i in ((41.711,HIGH,12),(56.203,LOW,14),(63.38,LOW,17),(114.508,LOW,30)):
        for j in (-1,1):
            bed(p,q,x,615.58+j*8.146,z,4.671,6.476,i+j,'high',front=True)
    # The west and east projections form a deliberate break in the skyline.
    for x,w,z in ((-8.546,26.697,HIGH),(29.007,35.914,HIGH),
                  (68.487,36.838,LOW),(105.83,25.571,LOW)):
        cornice(p,x,629.,z,w,0.,9.321,3)
    exedra(p,q,41.7,615.58,HIGH,5.84,90.,2.419,3.891)
    exedra(p,q,59.57,615.58,LOW,5.84,90.,2.419,3.891)


def wind_rose(p):
    """Stone inlay with eight winds. White wakes point to the principal stair."""
    for i,(m,r) in enumerate((('Verde',5.784),('Giallo',5.577),('Proconnesian',5.496),
                              ('Porphyry',4.901),('Cipollino',4.793),('Verde',4.26))):
        p.drum(m,0,0,-.026,r,.034+i*.001,64,c=.874)
    for j in range(16):
        f=p.sub(a=j*22.5)
        r=4.157 if j%2==0 else 2.786
        w=.644 if j%2==0 else .41
        f.face('Giallo' if j%4==0 else 'PalatineVein',
               [(-w,1.191,.016),(0.,.558,.016),(0.,r,.016)])
        f.face('Giallo' if j%2==1 else 'Porphyry',
               [(0.,.558,.016),(w,1.191,.016),(0.,r,.016)])
        for s in (-1,1):
            f.slab('Verde',s*.39,5.206,.018,.221,.194,.037,c=.852)
        f.drum('Giallo',0.,5.181,-.016,.175,.035,10,c=.861)
        f.drum('Porphyry',0.,5.181,.006,.111,.016,10,c=.873)
    for i,(m,r) in enumerate((('Giallo',1.14),('Pavonazzetto',.983),('Porphyry',.356))):
        p.drum(m,0.,0.,.01,r,.013+.002*i,36,c=.894)


def bands(p,x,y,u,v,w=3.416):
    a=degrees(atan2(x-u,v-y))
    d=hypot(v-y,u-x)
    f=p.sub((x+u)*.5,(y+v)*.5,0.,a)
    stripes(f,0.,0.,d,w)


def approach(p,q):
    """Irregular court laid out between two surveys of the same hillside."""
    outline=[(WEST,646.),(EAST,646.),(EAST,back(EAST)[1]),(WEST,back(WEST)[1])]
    p.floorpoly('PalatineVein',outline,LAND,.175,.839)
    p.floorpoly('PalatineBond',outline,LAND-.174,11.667,.897)
    q.floorpoly('Collision',outline,LAND,11.842)
    t=p.sub(z=LAND)
    b=q.sub(z=LAND)
    keep(t,b,WEST+.22,646.223,WEST+.22,back(WEST)[1]-.162,0.,((708.27,4.563),))
    rail(t,b,EAST-.227,646.124,EAST-.227,back(EAST)[1]-.145)
    keep(t,b,WEST,646.232,EAST,646.232,0.,((8.,6.),(90.,6.)))
    # Keep both existing terrace stairheads and the fig tree row free.
    with sea.station('PromenadeEdge') as (f,g):
        for i,j in ((-129.975,back(WEST)[0]),(back(EAST)[0],129.975)):
            rail(f,g,i,CUT+.218,j,CUT+.218,sea.TERRACE)
    # Coming from the court the old street is to the right. The first and
    # last treads are short. A shallow wedge follows the road to its edge.
    travel(p,q,(WEST,708.27,LAND),(-38.,708.27,-22.546),4.172,base=-27.156)
    foot=[(-44.921,710.122),(-43.005,706.128),(-38.,706.204),(-38.,710.338)]
    p.floorpoly('WardEastPaving',foot,-22.622,.588,.792)
    q.floorpoly('Collision',foot,-22.622,.588)
    p.slab('PalatineBlock',-39.92,708.27,-22.593,3.861,4.052,.288,.025,c=.839)
    cornice(p,WEST,675.649,LAND,59.147,90.,6.284,3)
    cornice(p,WEST,717.135,LAND,13.692,90.,8.379,1)
    exedra(t,b,-8.376,708.27,0.,4.228,90.,1.971,2.971)
    # The rose lies on the axis of the central stairs and on the principal
    # landward path. Enter the lower court walking south, exit south-east.
    edge=sea.world(0.,CUT)
    x=8.
    y=edge[1]-(edge[0]-x)*sea.C/(-sea.S)
    wind_rose(t.sub(x,y,0.,sea.ANGLE))
    bands(t,x,646.,x,y-5.757)
    bands(t,x-sea.S*5.767,y+sea.C*5.767,edge[0],edge[1])
    bands(t,14.238,y,52.259,y,w=3.226)
    bands(t,90.,646.,90.,653.583,w=3.219)
    # Honour the bend with paired marble lintels. The original apartment
    # grid turns here onto the oblique landing, with a clear middle aisle.
    exedra(t,b,8.,649.144,0.,6.091,0.,2.561,4.259)
    exedra(t,b,90.,649.144,0.,6.091,0.,2.561,4.259)
    for j in (-1,1):
        a=t.sub(x,y,0.,sea.ANGLE)
        c=b.sub(x,y,0.,sea.ANGLE)
        for i in range(2):
            u=j*3.308
            v=15.488+i*8.572
            shaft(a,c,u,v,0.,4.266,.303,'Verde')
            a.drum('PalatineVein',u,v,4.261,.492,.188,14,top=.369)
            if j<0:
                a.box('PalatineVein',0.,v,4.442,7.547,.782,.356,.014,c=.882)
                a.box('Verde',0.,v,4.766,7.683,.855,.131,.012,c=.821)
                a.box('PalatineVein',0.,v,4.871,7.814,.946,.151,.021,c=.875)
                for turn in (0.,180.):
                    frieze(a.sub(0.,v,0.,turn),0.,.394,4.463,7.424,.288)
                lantern(a,0.,v,4.478,.546,.896,power=194,reach=732)
        a.box('Cedar',j*3.333,19.741,5.013,.295,9.443,.236,.018,c=.729,grain=2)
        for i in range(3):
            pot(a,j*4.29,18.108+i*1.568,.0,('iris','rose','herbs')[i],i*49.+j,1.271)
    for i in range(13):
        v=16.067+.624*i
        t.sub(x,y,0.,sea.ANGLE).box('PalaceOak',0.,v,5.235,7.48,.115,.151,.009,c=.862,grain=1)
    return (x,y,LAND)


def island(t,b,x,y,r,index,king='Fig'):
    """Rounded brick pocket of grass and a central tree. Avoid a boxed lawn."""
    rng=Random(13279+index)
    p=t.sub(x,y)
    q=b.sub(x,y)
    p.drum('PalatineBond',0.,0.,-.068,r,.442,n=36,c=.767)
    p.drum('Verde',0.,0.,.225,r+.056,.094,n=36,c=.917)
    p.drum('PalatineVein',0.,0.,.336,r+.09,.136,n=36,c=.845,b=.027)
    p.drum('ClayLoam',0.,0.,.455,r-.427,.066,n=36,c=.644)
    q.drum('Collision',0.,0.,-.041,r+.076,.593,n=20)
    for i in range(24):
        a=tau*i/24.
        p.drum('Giallo',(r-.17)*cos(a),(r-.17)*sin(a),.449,.096,.028,10,c=.855)
    for i in range(4 if r>=5. else 1):
        a=120.*i
        j=r*.59 if i else 0.
        u,v=j*cos(a*pi/180.),j*sin(a*pi/180.)
        k=rng.uniform(.934,1.237)
        key=king if i==0 else ('GroveCypressLean','Fig','GroveCypressFork')[i-1]
        names=(key+'Bark',key+'Leaves') if key in ('Fig','Shade') else (key,)
        # Give the main fig space to lean away from the companion trunks.
        turn=95. if not i and r>=5. and key=='Fig' else a+index*37.
        for name in names:
            p.instance(name,u,v,.496,turn,k=k,limit=243.)
        q.drum('Collision',u,v,.406,.271*k,3.736,10)
    for j in range(round(r*r*1.89)):
        a=rng.uniform(0.,tau)
        d=rng.random()**.5*(r-.694)
        u,v=d*cos(a),d*sin(a)
        name=rng.choice(('GroveFern','GroveGrass','GroveGrass','Fern1','Herb1'))
        p.instance(name,u,v,.509,a*157.,k=rng.uniform(.831,1.757),limit=68.)
    for i in range(round(r*5.692)):
        a=i*tau/round(r*5.692)
        d=r-.766
        p.instance('Bloom'+str(index%3),d*cos(a),d*sin(a),.497,a*106.,k=2.227,limit=53.)


def lodge(p,q):
    """A small reading lodge. Its desk faces the two flanking sea galleries."""
    t=p.sub(56.,662.,LAND)
    b=q.sub(56.,662.,LAND)
    t.slab('Cipollino',0,0,.01,22.,10.49,.106,c=.861)
    h=4.087
    for side in (-1,1):
        for i in range(5):
            x=(i-2)*5.238
            shaft(t,b,x,4.667*side,0.,h,.236,'PalatineVein')
            if i<4:
                f=t.sub(x+2.619,side*4.667,0.,180. if side==-1 else 0.)
                f.arch('Verde',0,0,h,2.537,.347,.216,n=18,rise=1.129)
                f.voussoirs('PalatineVein',0,.169,h,2.513,.203,.246,19,'PaleBrick',4,rise=1.118)
                f.box('PalaceOak',0,0,5.38,5.241,.417,.243,.011,grain=1)
                if i in (0,3):
                    drape(f,1.361 if i==0 else -1.361,.126,4.515,1.498,3.619,'Indigo',1)
        for i in range(3):
            x=side*7.766
            u=-2.882+i*2.81
            t.instance(('Hydria','Jug','ReedBasket')[i],x+.26*side,u,.013,45.*i,1.182,limit=51.)
            b.box('Collision',x+.26*side,u,.0,.892,.872,.863)
        x=side*10.476
        for v in (-2.23,2.23):
            # The lower end screens still give a view out from a seated height.
            t.box('PalatineBlock',x,v,.0,.457,4.444,.783,.024,c=.876)
            t.box('PalatineVein',x,v,.726,.584,4.493,.198,.011,c=.886)
            t.box('Verde',x,v,.567,.497,4.452,.061,c=.901)
        b.box('Collision',x,0.,0.,.563,9.161,.931)
        t.box('PalaceOak',x,0.,5.349,.362,9.337,.289,.019,grain=2)
        shaft(t,b,x,0.,0.,5.367,.262,'Verde')
        # Reed writing cases, weights and order tablets on the shelf.
        f=t.sub(side*4.751,2.311)
        for i in (-1,1):
            for j in (-1,1):
                f.box('PalaceOak',i*1.227,j*.423,-.01,.086,.109,.89,.008,c=.783,grain=3)
            f.box('Cedar',i*1.227,0,.21,.084,.873,.108,.007)
        f.box('Cedar',0.,0.,.861,2.741,1.036,.098,.014,grain=1)
        b.box('Collision',side*4.751,2.311,0.,2.748,1.039,.971)
        for i in range(3):
            g=f.sub(-.954+i*.19,-.077,.997,a=i*5.-3.)
            g.rod('Ivory',(0.,-.283,0.),(0.,.284,0.),.05,n=10)
            g.rod('Cinnabar',(0.,-.029,0.),(0.,.029,0.),.058,n=10)
        f.box('Giallo',.167,0.,.952,.45,.583,.038,.009,c=.71)
        f.box('Porphyry',.167,0.,.989,.391,.519,.006,c=.478)
        f.instance('Bowl',.971,-.054,.957,k=.863,limit=43.)
        coping(t,b,4.664*side,-3.207,.0,3.562,.656)
        lantern(t,side*2.781,0.,5.603,1.378,1.046,power=219,reach=827)
        t.box('PalaceOak',side*2.781,0.,5.478,.216,9.341,.242,.017,c=.783)
    hipped_roof(t,21.72,9.713,5.621,.739,.393,tiles='Tiles',proxy=b)
    stripes(t,0.,0.,10.284,w=3.182)


def leisure(p,q):
    t=p.sub(z=LAND)
    b=q.sub(z=LAND)
    lodge(p,q)
    for i,(x,y,r,m) in enumerate((
            (-3.411,657.329,5.74,'GroveOakCrook'),(-4.524,670.441,4.124,'Shade'),
            (-3.329,690.212,5.14,'Fig'),(6.785,699.628,4.819,'GroveCypressHigh'),
            (26.627,660.153,7.096,'GroveOakCrook'),(36.144,650.857,3.296,'Fig'),
            (72.19,659.016,4.42,'GroveCypressLean'),(80.44,650.748,2.52,'Shade'),
            (99.188,649.01,1.951,'GroveCypressFork'),(37.087,682.763,3.136,'Fig'))):
        island(t,b,x,y,r,i,m)
    bed(t,b,-6.723,719.606,.0,4.018,9.08,13,'high',front=True)
    bed(t,b,3.728,714.722,.0,2.79,7.48,67,'olive',a=90.,front=True)
    for i in range(3):
        bed(t,b,49.884+i*10.882,649.624,.0,3.733,8.222,25+i,'high',a=90.,front=True)
        bed(t,b,20.342+i*8.501,671.284,.0,2.285,6.937,7+i,'low',a=90.,front=True)
        x=20.321+i*8.501
        coping(t,b,x,673.399,.0,5.614,.633)
        pot(t,x+3.182,673.37,0.,'iris',i*52.,1.336)
    for x,y in ((10.647,694.55),(36.381,675.45),(6.883,706.474)):
        pot(t,x,y,.0,'rose',x+y,1.447)
    for i in range(3):
        x=14.916+6.288*i
        bed(t,b,x,649.579,.0,2.434,5.258,15+i,'low',a=90.,front=True)


def behind(p,q):
    # These trees grow from the original hillside, with their crowns just
    # clearing the change of level. The upper and lower stairs remain open.
    from district_land import ground_z
    rng=Random(702920)
    for j,(x,y,length) in enumerate(((30.,638.,30.),(65.,637.,34.),
            (-11.,636.,22.),(101.678,638.12,13.997))):
        count=round(length/4.45)
        for i in range(count):
            u=x+length*((i+.5)/count-.5)
            v=y+rng.uniform(-4.,4.)
            z=float(ground_z(u,v))
            f=p.sub(u,v,z-.139,i*63+j*17,.921+rng.random()*.35)
            if (i+j)%3:
                f.instance('GroveCypressLean' if i%3 else 'GroveCypressHigh',limit=246.)
            else:
                f.instance('ShadeBark',limit=223.)
                f.instance('ShadeLeaves',limit=223.)
            q.drum('Collision',u,v,z-.138,.278,3.749,10)
    # Conceal the back of the stair sills from the low eastern lane.
    for i in range(4):
        overgrown(p,16.44+16.289*i,629.221,-13.843,scale=1.434,variant=i%3)


@crowns()
def build(world):
    with pair('SeaLoggias') as (p,q):gallery(p,q)
    with pair('WindRose') as (p,q):rose=approach(p,q)
    with pair('SeaReading') as (p,q):
        leisure(p,q)
        behind(p,q)
    return dict(windRose=rose,desk=[56.,662.,LAND],grades=[HIGH,LOW,LAND],
                marmara=END,stair=sea.world(0.,CUT,sea.TERRACE))
