"""Small gear shared by the Mangana quay, household and porter rigs.
Local metres. The fish profile is hand drawn here, including its forked tail.
"""
from math import cos,sin,tau,pi,hypot
from itertools import pairwise
import stonework as sw
from mason import unit,cross,plus,minus,times
from monastery_craft import tube


def materials():
    # Independent wet surfaces for silver skin and purple bloom, with no
    # dependencies on a texture or actor outside the city asset set.
    sw.finish('FH_Bloom',0x643b74,.38,both=True)
    sw.finish('FH_VineLeaf',0x668341,.68,both=True)
    sw.finish('FH_Cured',0xbf9963,.55,both=True)
    sw.finish('FH_Twine',0x89724c,.88,both=True)
    sw.finish('FH_Gill',0x8e4031,.51,both=True)
    sw.finish('FH_Brine',0xe2dcd0,.64)
    for k in ('Basket','Rope','Cedar','Mackerel','SilverFish','FishEye','Lead',
              'Ware_Wicker','FH_Bloom','FH_VineLeaf','FH_Twine','FH_Gill',
              'Earthenware','GroveLinenLight','RedCord','OakRed','FH_Brine'):
        sw.surfaces['Held'+k]=dict(sw.surfaces[k],person=True)


def fish(f,length=.32,roll=0.,hang=False,dry=False,detail=True):
    """Nose at -.5, tail tips at +.5. Tail of a hung fish points up.
    Positive roll presents the left flank. At 90 degrees it lies on its side.
    """
    a=roll*pi/180
    bright='FH_Cured' if dry else 'SilverFish'
    def axis(x,y,z):
        b,c=y*cos(a)-z*sin(a),z*cos(a)+y*sin(a)
        return (-c,b,x) if hang else (x,b,c)
    def pt(x,y,z):
        return times(axis(x,y,z),length)
    def skin(m,pts,c):
        f.face(m,[pt(*p) for p in pts],c)
    # Stations run through snout, gill plate, shoulders and caudal peduncle.
    rows=[(-.5,.008,.009,-.017),(-.453,.042,.044,-.002),
          (-.382,.065,.082,.003),(-.285,.079,.099,.007),(-.142,.085,.102,.009),
          (.034,.074,.092,.011),(.188,.046,.065,.004),(.304,.021,.035,.001),
          (.361,.015,.019,.0),(.39,.012,.018,.0)]
    n=12
    rings=[]
    for x,r,h,z in rows:
        rings.append([(x,r*cos(tau*j/n),z+h*sin(tau*j/n)) for j in range(n)])
    for i,(start,end) in enumerate(pairwise(rings)):
        for j in range(n):
            k=(j+1)%n
            color='Mackerel' if j in range(1,5) else bright
            points=[start[j],start[k],end[k],end[j]]
            normals=[unit(axis(-.23 if i<3 else .13,cos(tau*b/n),.82*sin(tau*b/n)))
                     for b in (j,k,k,j)]
            f.face(color,[pt(*p) for p in points],.9 if i>0 else .64,normal=normals)
    for ring in (rings[0][::-1],rings[-1]):
        for i in range(1,n-1):
            skin('Mackerel',[ring[0],ring[i],ring[i+1]],.64)
    # Fins have distinct lobe silhouettes and a translucent-looking silver ray.
    for side in (-1,1):
        skin('Mackerel',[(.342,0,0),(.504,.01,side*.117),(.429,0,0)],.93)
        skin(bright,[(.347,-.001,side*.002),(.497,.009,side*.11),
                     (.459,.008,side*.072)],.46)
        if side>0:
            skin('Mackerel',[(-.222,0,.098),(-.122,.004,.167),(-.039,0,.097)],.92)
        skin('Mackerel',[(-.293,.077*side,-.011),(-.133,.101*side,-.061),(-.207,.083*side,-.007)],.86)
        if detail:
            if side>0:
                skin('Mackerel',[(.114,0,.072),(.176,.003,.111),(.204,0,.049)],.81)
            # The iridescent eye and dark pupil stand proud on either side.
            for r,y,m in ((.024,.06,bright),(.017,.07,'FishEye')):
                x0,y0,z0=pt(-.392,y*side,.014)
                f.round(m,x0,y0,z0-r*length,r*length,n=8,c=.96)
            for m,points,r in (
                ('FH_Gill',[(-.295,.066*side,.061),(-.318,.081*side,.002),
                             (-.313,.061*side,-.056)],.006),
                ('FishEye',[(-.498,.009*side,-.014),(-.457,.041*side,-.016)],.004)):
                tube(f,m,[pt(*p) for p in points],r*length,5)
            for j in range(6):
                x=-.212+j*.062
                h=.097-.021*(j/5)**2
                r=.081-.032*(j/5)**2
                skin('Mackerel',[(x,r*.83*side,h*.67),(x+.012,r*1.08*side,.002),
                                 (x+.04,r*.9*side,h*.52)],.43)


def basket(f,loaded='fish',light=False):
    """Wicker vessel with radial stakes and rolled handles. Base at Z=0."""
    shell=[(.0,.15),(.024,.164),(.152,.205),(.198,.212),(.206,.205),(.19,.197),(.028,.142)]
    f.lathe('Ware_Wicker',0,0,0,shell,24,c=.89)
    for i in range(16):
        a=tau*i/16
        tube(f,'Basket',[(r*cos(a),r*sin(a),z) for z,r in shell[1:4]],
             .0049,5,.55+.183*sin(i*9.1))
    for z,r,t in ((.012,.159,.009),(.047,.172,.004),(.146,.204,.004),
                  (.181,.209,.006),(.202,.21,.009)):
        f.ring('Basket',0.,0.,z,r,t,n=24,sides=5,c=.86)
    for side in (-1,1):
        tube(f,'Rope',[(side*x,y,z) for x,y,z in
             ((.184,-.09,.157),(.207,-.088,.213),(.226,-.069,.246),
              (.233,-.044,.254),(.233,.044,.254),(.226,.069,.246),
              (.207,.088,.213),(.184,.09,.157))],.0115,7,.89)
        for j in range(-3,4):
            f.rod('Basket',(.233*side,.012*j-.004,.254),
                  (.233*side,.012*j+.004,.254),.0132,n=7,c=.72)
    if loaded:cargo(f,loaded,light)


def cargo(f,loaded,light=False):
    if loaded=='fish':
        f.drum('Mackerel',0.,0.,.139,.19,.025,20,c=.57)
        for i,(x,y,z,a,l) in enumerate(((0.,-.123,.172,177,.281),
                (.015,.124,.172,-2,.261),(.016,-.038,.178,7,.366),
                (-.019,.046,.18,193,.33),(-.035,-.013,.211,74,.365),
                (.053,-.03,.224,-71,.33),(-.122,.033,.208,-84,.278))):
            fish(f.sub(x,y,z,a),l,(-86 if i%2 else 77)+3*(i%3),detail=i>=4 and not light)
    elif loaded=='grapes':
        grapes(f)
    elif loaded=='wine':
        # A small travelling jar secured with packing fibre in the creel.
        f.drum('FH_Twine',0.,0.,.101,.191,.066,19,c=.768)
        f.lathe('Earthenware',0,0,.048,[(0.,.068),(.124,.174),(.223,.179),(.344,.139),
               (.396,.076),(.459,.077),(.463,.094),(.488,.093)],26,c=.871)
        for z,r in ((.249,.183),(.262,.181),(.394,.13),(.469,.087)):
            f.ring('OakRed',0,0,z,r,.006,n=26,sides=5)
        for s in (-1,1):
            tube(f,'Earthenware',[(x*s,0,z) for x,z in
                ((.081,.494),(.156,.459),(.183,.398),(.156,.372))],.012,7,.778)
        f.lathe('GroveLinenLight',0,0,.468,[(0.,.116),(.036,.094),(.068,.105),(.083,.014)],21)
        f.ring('RedCord',0,0,.503,.097,.006,n=21)
        f.rod('RedCord',(0,.094,.503),(.032,.143,.378),.005,n=6)
        f.round('OakRed',.032,.151,.373,.028,n=8)
    elif loaded=='goods':
        # Wrapped dry goods and twisted cords on the return from the skiff.
        f.drum('FH_Twine',0.,0.,.06,.187,.104,n=20,c=.662)
        for i in range(3):
            k=f.sub(a=120*i)
            k.lathe('GroveLinenLight',.0,.092,.128,[(0.,.056),(.072,.091),(.173,.073),
                    (.199,.032),(.221,.047),(.232,.018)],16,c=.764+.066*i)
            k.ring('FH_Twine',0.,.092,.32,.049,.009,n=15,sides=5)


def grapes(f):
    # Dark fruit in the pile, individual berries with bloom on exposed bunches.
    f.drum('FH_Bloom',0,0,.151,.19,.036,24,c=.51)
    f.round('FH_Bloom',0,0,.164,.183,.105,n=16,c=.64)
    for i in range(11):
        a=tau*i/7
        x,y=(.139*cos(a),.139*sin(a)) if i<7 else ((.048,.044),(-.052,-.036),(.053,-.054),(-.051,.056))[i-7]
        b=f.sub(x,y,.207 if i<7 else .252,a*180/pi+31)
        for j in range(18):
            q=j*2.39996+i*.34
            r=.049*((j+.5)/18.)**.5
            z=.033-.023*(j/18)+.004*sin(q*3)
            b.round('FH_Bloom',r*cos(q),1.37*r*sin(q),z-.012,.014+.001*sin(j),.029,
                    n=6,c=(177+int(62*sin(q)),142+int(26*sin(i)),231,255))
        b.rod('Cedar',(.0,.041,.038),(.012,.071,.057),.0038,n=5,c=.47)
        if i in (0,2,3,5,6,8):
            leaf=b.sub(.012,.071,.057,148.)
            edge=[(.0,.0),(.032,-.008),(.035,.006),(.064,.007),(.053,.025),
                  (.073,.047),(.049,.046),(.046,.065),(.025,.045),(.009,.051)]
            for s,t in pairwise(edge+[edge[0]]):
                leaf.face('FH_VineLeaf',[(.034,.025,.007),(*s,-.53*s[1]),(*t,-.53*t[1])],.83)

def net(f,point,cols,rows,r=.0027,rope=.008,shade=.74):
    """Continuous diamond mesh with taper and belly supplied by the loft."""
    for step in (-1,1):
        for i in range(-rows,cols+rows+1,2):
            path=[point((i+step*j)/cols,j/rows) for j in range(rows+1) if 0<=i+step*j<=cols]
            if len(path)>1:
                tube(f,'FH_Twine',path,r,4,shade+.08*cos(i*.67))
    for start in (0.,1.):
        tube(f,'Rope',[point(start,j/rows) for j in range(rows+1)],r*1.78,5,shade)
        tube(f,'Rope',[point(i/cols,start) for i in range(cols+1)],rope,6,shade)


def cork(f,p):
    x,y,z=p
    f.rod('Cedar',(x-.041,y,z),(x+.041,y,z),.022,n=10,c=.84)
    for s in (-1,1):
        f.rod('Cedar',(x+s*.041,y,z),(x+s*.055,y,z),.021,n=10,c=.88,end=.56)
        f.rod('Rope',(x+s*.031,y,z),(x+s*.037,y,z),.024,n=9,c=.56)


def sinker(f,p):
    x,y,z=p
    f.rod('Lead',(x-.024,y,z),(x+.024,y,z),.014,n=7,c=.82)
    f.rod('Lead',(x-.018,y,z),(x+.018,y,z),.016,n=7,c=.71)


def working_net(f):
    # Across the hands and down to the spar. In a neutral rest net both
    # grip bones can be translated separately, retaining the entire edge.
    def edge(u,v):
        belly=sin(pi*u)
        return (.72*(u-.5),.504+.215*v+.018*belly*sin(pi*v),
                1.259-.31*v-.048*belly*(1-v))
    net(f,edge,12,6,.0034,.0097)
    for u in (.25,.75):
        cork(f,edge(u,0.))


def lead(f):
    # The continuation to the animal begins 60 mm behind the grip centre.
    tube(f,'Rope',[(.0,-.06,.0),(.0,.053,.0),(.0,.075,-.013),
         (.004,.087,-.054),(.008,.08,-.122),(.012,.068,-.221),
         (.02,.076,-.295),(.035,.112,-.34),(.044,.149,-.315),
         (.039,.143,-.241),(.028,.111,-.154),(.012,.092,-.087)],.0088,7,.91)
    for j in range(4):
        f.drum('Rope',.012,.089,-.103+j*.009,.015,.007,n=8,c=.736)


def shuttle(f):
    # Netting needle with two arms, a closed pointed end and wound thread.
    for side in (-1,1):
        f.beam('Cedar',(-.103,side*.014,0),(.073,side*.014,0),.009,.007,c=.75)
        f.beam('Cedar',(.073,side*.014,0),(.117,0.,0),.009,.007,c=.81)
    f.box('Cedar',-.046,0,-.004,.016,.026,.008,.002,c=.7)
    f.box('Cedar',.012,0,-.003,.106,.005,.006,.002,c=.79)
    f.rod('Rope',(-.075,.0,.0),(.05,.0,.0),.011,n=8,c=.79)
    for j in range(12):
        f.box('FH_Twine',-.074+.0072*j,0.,-.013,.006,.04,.026,.002,c=.84)
