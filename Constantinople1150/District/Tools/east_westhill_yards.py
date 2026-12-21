"""Street furniture for the workshop row, press yards and sail lofts.

Markers are physical trade samples. There is no writing or quest signage.
"""
from math import atan2, ceil, cos, degrees, hypot, sin, pi, tau
from dockhands import BARREL_Y, RIM

from east_westhill_site import UPPER, PRESS, BREAD, COOPER, CLOTH
from east_westhill_houses import BY_NAME
from east_westhill_trade import coil, hanging_lamp, item, jacket, wheel, fruit


def mat(t,x,y,z,kind,w,d,angle=0.):
    f = t.sub(x,y,z,angle)
    f.face('Flatweave'+str(kind),[(-w/2,-d/2,0),(w/2,-d/2,0),
           (w/2,d/2,0),(-w/2,d/2,0)],.861,uv=[(0,0),(1,0),(1,1),(0,1)])


def panel(t,x,w,h,m,fold=9):
    """One piece of washing on the spar. Darker back visible from the stair."""
    top = [(x+w*(j/fold-.5),.083*cos(j*pi*.941),-.039*sin(pi*j/fold))
           for j in range(fold+1)]
    for end,mat in ((h-.189,m),(h-.135,'MilkCloth'),(h-.103,'Indigo'),(h,m)):
        bottom = [(a,b+.061,.037*sin(5.77*j)-end) for j,(a,b,_) in enumerate(top)]
        for a,b,c,d in zip(top,top[1:],bottom[1:],bottom):
            t.face(mat,[a,d,c,b],.648)
            t.face(mat,[b,c,d,a],.87)
        top = bottom


def former(p,q):
    """Set the ring under the existing cooper's hand, with a narrow shaft."""
    lot = BY_NAME['Hoops']
    t = p.sub(*lot.point(lot.table,2.646+BARREL_Y))
    b = q.sub(*lot.point(lot.table,2.646+BARREL_Y))
    t.drum('Wood',0,0,-.014,.182,RIM-.039,n=12,top=.107)
    t.drum('Cedar',0,0,RIM-.125,.331,.083,n=14)
    t.drum('OldDoor',0,0,RIM-.044,.221,.033,n=16)
    t.ring('DullIron',0,0,RIM-.018,.243,.018,n=18,sides=6)
    b.drum('Collision',0,0,-.006,.136,RIM-.039,n=10)
    b.drum('Collision',0,0,RIM-.125,.321,.125,n=14)
    for i in range(4):
        t.ring('Iron',.077,-.773,.021+.052*i,.249,.022,n=15,sides=5)


def display(t,b,lot):
    """Street-facing fittings keep the stall recognisable from oblique views."""
    s,w,name = lot.hand,lot.width,lot.name
    end = -s*(w*.5-.485)
    frame = t.sub(end,.071)
    if name in ('Reins','Oven','Press','Pots','Oil'):
        frame.box('Cedar',-.164*s,.028,2.693,.481,.181,.212,c=.798,grain=1)
        frame.box('Wood',-.173*s,.036,2.211,.467,.171,.164,c=.826,grain=1)
        frame.box('Cedar',0,.78,2.742,.088,1.651,.105,c=.788,grain=2)
        frame.beam('Wood',(0,.082,2.269),(0,.771,2.776),.079,.093,c=.867)
        g = frame.sub(0,1.287,2.741,-90)
        if name=='Reins':
            jacket(g,0,0,-.021,.983)
        elif name in ('Pots','Oil','Press'):
            for j in range(3):
                a = -pi/3+j*tau/3
                g.rod('Flax',(.191*cos(a),.191*sin(a),-.704),(0,0,0.),.017,n=5)
            g.drum('Wood',0,0,-.726,.226,.039,n=11)
            item(g,'Amphora_Round' if name=='Pots' else 'Jug',0,0,-.69,k=1.128)
        elif name=='Oven':
            g.rod('Rope',(0,0,0),(0,0,-.721),.021,n=6)
            for i in (-1,0,1):
                g.rod('StrawTips',(.041*i,0,-.321),(.144*i,0,-.811),.037,n=6,end=1.72)
            g.box('RedCord',0,0,-.585,.286,.161,.057)
    if name in ('Coils','Loom','Table','Dye','Canvas','Reins','Oil'):
        mat(t,s*.609,-2.087,.020,ord(name[0])%4,2.082,2.349,s*3.7)
    if name in ('Loom','Canvas','Table','Dye','Coils'):
        # Rolls of cloth or work aprons at the outside corner.
        u = t.sub(end,1.398,2.343,90.)
        u.box('Wood',0,0,.011,2.703,.127,.095,grain=1)
        t.box('Wood',end-s*.151,.094,2.307,.482,.118,.162,c=.867)
        if lot.height>5:
            t.box('Cedar',end-s*.041,2.719,2.315,.209,.223,.164,c=.849)
        else:
            t.box('Cedar',end-s*.041,2.395,2.315,.209,.223,.164,c=.849)
        for j in (-1,0,1):
            panel(u,.693*j,.591,1.372+.193*j,('Flax',lot.canvas,'Mulberry')[j+1],7)
        b.box('Collision',end,1.367,1.026,.127,1.984,1.322)
    if name in ('Fruit','Pots','Press','Oil'):
        # Overflow stock on a lower, stepped table beside the main board.
        f = t.sub(end+.428*s,1.816,0.,-90.*s)
        b.sub(end+.428*s,1.816,0.,-90.*s).box('Collision',0,0,0,1.346,.591,.705)
        f.box('OldDoor',0,0,0,1.333,.586,.452,c=.812)
        f.slab('Wood',0,-.153,.637,1.369,.317,.244,c=.834,grain=1)
        for i in (-1,0,1):
            if name=='Fruit':
                item(f,'Melon',i*.383,-.112,.637,23.*i,k=.931)
                item(f,'Melon',i*.383,.184,.455,61.*i,k=.813)
            elif name=='Pots':
                item(f,'Jug',i*.431,-.163,.637,73*i,k=1.161)
                item(f,'Bowl',i*.431,.153,.456,23*i,k=1.203)
            else:
                item(f,'Amphora_Round',i*.422,-.112,.637,53*i,k=.943)
                item(f,'Cup',i*.413,.136,.452,19*i,k=1.537)
    if name in ('Reins','Oven','Oil','Canvas','Beam','Pitch'):
        # Two tied bales in the shade beside the doorway.
        x = s*(w/2-.689)
        for j in range(2):
            item(t,'Sack',x,.874+j*.533,.004,16.-31.*j,k=1.23-.105*j)
        b.box('Collision',x,1.125,0.,.567,1.04,.769)
    if name=='Fruit':
        t.instance('OpenCrate',1.544,1.508,.003,90.,limit=34.)
        t.slab('Wood',1.544,1.508,.498,.544,.666,.045,c=.84)
        fruit(t,1.544,1.51,.495,'Apples')
        b.box('Collision',1.544,1.508,0.,.526,.696,.461)
    if name in ('Wheel','Pitch','Coils','Hoops'):
        # Spare timber by the side wall in the unlocked workroom.
        for j in range(5):
            x = s*(w/2-.588-j*.188)
            t.beam('Wood' if j%2 else 'Cedar',(x,-1.786,0.),(x+.07,-1.051,1.736+.067*j),
                   .141,.119,c=.744)
        b.box('Collision',s*(w/2-.952),-1.407,.012,.962,.615,1.79)
    if name=='Wheel':
        # Chocks under the detached wheel on the sunny side.
        for k in (-1,1):
            t.box('Wood',w/2-.584+k*.079,1.179+.261*k,0.,.41,.158,.123,c=.711)
    if name in ('Fruit','Wheel','Table','Coils','Dye'):
        u = s*(w/2-.383)
        t.instance('LeafBed3',u,.573,.305,lot.width*64.,k=1.371,limit=41.)
        t.instance('LeafBed0',u,.573,.305,lot.width*117.,k=1.189,limit=35.)


def stock(t,b,x,y,angle=0.,k=1.):
    """Tied bundles of spare poplar over transverse skids."""
    f = t.sub(x,y,0,angle,k)
    for s in (-1,1):
        f.box('Wood',s,0,0,.225,1.04,.129,c=.776,grain=2)
        f.box('Cedar',s,0,1.049,.184,.873,.128,c=.754,grain=2)
    for j in range(7):
        f.box('Cedar' if j%3 else 'Wood',.054*cos(j*2),.055*sin(j*3),.129+j*.133,
              2.695+.049*j,.788,.129,c=f.rng.uniform(.689,.869),grain=1)
    for u in (-.934,1.03):
        for v in (-.486,.486):
            f.rod('Hawser01',(u,v,.041),(u,v,1.191),.022,n=5)
        f.rod('Hawser01',(u,-.486,1.177),(u,.486,1.177),.022,n=5)
    b.sub(x,y,0,angle,k).box('Collision',0,0,0,2.995,.916,1.188)


def planter(t,b,x,y,tree=0,angle=0.,size=1.):
    """Terrace cutout with a planted fig, capped for sitting."""
    f = t.sub(x,y,0,angle)
    f.drum('Rubble',0,0,0.,1.221,.468,n=12,c=.896)
    f.drum('OldBrick',0,0,.297,1.241,.156,n=12,c=.897)
    f.drum('Limestone',0,0,.462,1.326,.126,n=12,c=.817)
    f.drum('ClayLoam',0,0,.571,.955,.024,n=12,c=.617)
    f.instance('FH_WestGardenFig'+str(tree),0,0,.516,a=37.,k=size,limit=157.)
    for j in (0,2,5,11):
        a = j*tau/12
        f.instance('LeafBed'+str(j%3),.764*cos(a),.764*sin(a),.568,30*j,k=1.501,limit=43.)
    b.drum('Collision',x,y,0,1.303,.58,n=12)
    b.drum('Collision',x,y,0,.296*size,3.56*size,n=8)


def cistern(t,b):
    """Shallow stone drinking trough with a small bronze spout."""
    t = t.sub(-94.255,499.11,0.,90.)
    b = b.sub(-94.255,499.11,0.,90.)
    t.box('Rubble',0,0,0.,4.391,1.573,.397,c=.74)
    for s in (-1,1):
        t.box('Limestone',0,.655*s,.362,4.394,.278,.467,.021,c=.786)
        t.box('Blocks',2.039*s,0,.337,.314,1.116,.493,.018,c=.801)
    t.slab('GroveRainPool',0,0,.716,3.821,1.092,.089,c=.817)
    t.box('Blocks',0,-.813,.339,1.157,.561,1.708,.036,c=.812)
    t.box('Limestone',0,-.812,1.947,1.311,.693,.201,.023,c=.842)
    t.rod('Bronze',(0,-.617,1.452),(0,-.173,1.451),.084,n=10,end=.711)
    t.rod('Bronze',(0,-.191,1.482),(0,-.191,1.314),.066,n=9,end=1.2)
    t.rod('GroveRainPool',(0,-.191,1.322),(0,-.191,.704),.022,n=6,end=.681)
    for r in (.098,.184,.258):
        t.ring('GroveRainPool',0,-.193,.718,r,.007,n=14,sides=4,c=.949)
    item(t,'Bucket',-1.246,.616,.822,k=1.175)
    b.box('Collision',0,0,0,4.379,1.588,.839)
    b.box('Collision',0,-.813,.339,1.157,.561,1.749)


def reed_house(t,b,length):
    """A light sunny pergola. Woven reed mats only cover alternate beams."""
    h = 3.147
    n = ceil(length/2.83)
    for side in (-1,1):
        y = 1.518*side
        for j in range(n+1):
            x = (j/n-.5)*length
            t.box('Blocks',x,y,0.,.357,.358,.389,.021,c=.844)
            t.box('WardMarmaraTimber',x,y,.368,.181,.183,h-.386,c=.847,grain=3)
            t.box('Cedar',x,y,2.711,.249,.242,.159,c=.846)
            t.box('Bronze',x,y,2.634,.194,.203,.074)
            b.box('Collision',x,y,0,.264,.253,h)
            t.beam('Cedar',(x,y,2.27),(x,y-.687*side,3.047),.097,.149,c=.811)
        t.box('Wood',0,y,h-.238,length+.502,.176,.209,c=.886,grain=1)
    for i in range(13):
        x = (i/12.-.5)*(length+.279)
        t.box('Cedar',x,0,h-.064,.142,3.671,.177,c=.824,grain=2)
    for i in range(3):
        x = (i-1)*(length+.276)/3
        width = (length+.181)/3
        t.box('Basket',x,0,h+.113,width-.025,3.426,.049,c=.87,grain=2)
        for j in (-1,1):
            t.box('Hawser01',x+j*width*.417,0,h+.141,.034,3.512,.035,c=.786,grain=2)
    b.box('Collision',0,0,h-.171,length+.338,3.594,.33)
    hanging_lamp(t,0.,0.,h-.021,power=136)


def dinner(p,q):
    """An outdoor meal in progress opposite the hearth."""
    t,b = p.sub(-95.032,522.649,0.,90.),q.sub(-95.032,522.649,0.,90.)
    reed_house(t,b,7.82)
    t.slab('Cedar',0,0,.785,4.777,.907,.099,.012,c=.824,grain=1)
    for s in (-1,1):
        t.box('Wood',1.876*s,0,.002,.221,.839,.692,c=.782,grain=3)
        for x in (-1.274,1.186):
            item(t,'Bench',x,1.028*s,0.,a=s*1.3,k=1.133)
            b.box('Collision',x,1.031*s,0.,1.699,.324,.526)
    b.box('Collision',0,0,0.,4.759,.921,.792)
    t.box('Wood',0,0,.171,3.996,.191,.114,c=.743,grain=1)
    t.slab('Flax',.448,0,.795,1.311,.917,.032)
    t.box('Flax',.448,.468,.403,1.31,.028,.388)
    for j,m in enumerate(('Jug','Cup','CookingPot','Bowl','BreadLoaf','BreadLoaf','Jug','Cup')):
        item(t,m,-1.943+j*.541,.132*cos(j*3.115),.793,11*j,k=1.243+.132*(j%3))
    item(t,'Stool',2.791,-.078,0.,34.,1.184)
    b.drum('Collision',2.791,-.078,0,.211,.513,n=8)
    mat(t,-2.113,.22,.016,3,1.869,2.681,3.961)


def mill(p,q):
    """Stone crushing bed with one heavy runner on its horizontal pin."""
    t,b = p.sub(-69.675,545.876,0.,-11.),q.sub(-69.675,545.876,0.,-11.)
    reed_house(t,b,7.39)
    t.drum('Rubble',0,0,0.,1.227,.491,n=16)
    t.drum('Limestone',0,0,.483,1.278,.179,n=16)
    t.drum('Blocks',0,0,.664,1.123,.059,n=14,c=.836)
    t.ring('Limestone',0,0,.728,1.139,.076,n=18,sides=6,c=.825)
    t.rod('Blocks',(-.229,0,1.348),(.214,0,1.348),.635,n=18)
    t.rod('Wood',(-1.76,0,1.348),(1.781,0,1.348),.105,n=10)
    for s in (-1,1):
        t.box('Wood',1.423*s,0,.017,.224,.276,1.652,c=.886,grain=3)
        t.box('Iron',1.423*s,0,1.198,.247,.302,.284)
        t.rod('Iron',(s*.221,0,1.348),(s*.287,0,1.348),.151,n=9)
    b.drum('Collision',0,0,0.,1.271,.811,n=14)
    b.box('Collision',0,0,.681,.451,1.231,1.296)
    b.box('Collision',0,0,0.,3.392,.352,1.533)
    for x,y in ((2.318,.088),(2.923,.418),(2.962,-.418)):
        item(t,'Sack',x,y,0.,x*161.,1.428)
        b.box('Collision',x,y,0.,.537,.618,.918)


def sail(t,b):
    """A wide stitched length hung for inspection above a trestle."""
    t,b = t.sub(-58.616,622.181,0.,179.),b.sub(-58.616,622.181,0.,179.)
    for s in (-1,1):
        x = 4.17*s
        t.box('Rubble',x,0,0,.476,.477,.428,c=.827)
        t.box('Cedar',x,0,.42,.197,.207,4.189,c=.814,grain=3)
        t.box('DullIron',x,0,.694,.221,.228,.149)
        b.box('Collision',x,0,0,.279,.26,4.52)
        for j in (-1,1):
            t.beam('Wood',(x,j*.969,.102),(x,0,1.264),.114,.126,c=.851)
        for j in range(5):
            t.rod('Hawser01',(x,0,4.056+j*.047),(x+.167*s,.116,4.116+j*.047),.023,n=6)
    t.rod('Cedar',(-4.51,0,4.186),(4.51,0,4.186),.106,n=10)
    # A shallow belly catches the light, a patched selvage marks the edge.
    def point(j,k):
        v = k/7
        u = j/14
        bow = sin(u*pi)
        return ((u-.5)*(7.413-.268*v),.135+.42*bow*sin(v*pi)+.054*cos(j*pi)*v,
                3.998-v*2.474-.274*bow*(1-v)-.057*sin(3.26*j)*v)
    for j in range(15):
        x,y,z = point(j,0)
        t.rod('Rope',(x,.018,4.239),(x,y,z-.038),.019,n=6)
    for j in range(14):
        for k in range(7):
            mat = 'MilkCloth' if j%3 else 'Flax'
            if k==5 or j in (0,13):
                mat='Cardinal'
            if j in (5,6) and k==2:
                mat='Saffron'
            corners = [point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1)]
            t.face(mat,corners,.895)
            t.face(mat,corners[::-1],.766)
            if k<5 and j:
                t.beam('Flax',point(j,k),point(j,k+1),.024)
    t.box('Wood',0,.076,.017,6.887,.847,.622,c=.829)
    t.slab('WardMarmaraTimber',0,.081,.72,7.211,1.024,.113,c=.869,grain=1)
    b.box('Collision',0,.121,0.,7.201,.996,.731)
    b.box('Collision',0,.178,1.571,7.391,.202,2.64)
    for j in range(3):
        coil(t,-2.569+.706*j,.112,.728,.269,4)
        t.rod('Flax',(1.278-.096*j,-.172+j*.256,.831),
              (3.12,.0+j*.124,.831),.089,n=8)


def carts(t,b,x,y,angle,size=1.):
    item(t,'HandCart',x,y,.011,angle,size,reach=63.)
    b.sub(x,y,0,angle,size).box('Collision',.377,0,0,1.959,.927,.819)


def drying_line(t,b,a,c,colors,post=False):
    """Slack cord and short dyed test lengths. Clear height stays above 2.8 m."""
    x,y,h = a
    u,v,z = c
    angle = degrees(atan2(v-y,u-x))
    span = hypot(v-y,u-x)
    f = t.sub(x,y,h,angle)
    if post:
        t.box('Blocks',u,v,0,.401,.412,.533,c=.81)
        t.box('Cedar',u,v,.494,.19,.196,z-.321,c=.774,grain=3)
        t.box('DullIron',u,v,z-.167,.225,.217,.065)
        b.box('Collision',u,v,0.,.236,.231,z+.143)
    n = 16
    cord = [(span*j/n,0.,(z-h)*j/n-.288*sin(pi*j/n)) for j in range(n+1)]
    for j,(start,end) in enumerate(zip(cord,cord[1:])):
        f.rod('Hawser01',start,end,.027,n=5)
        if j in colors:
            length,m = colors[j]
            ctr = [(u+v)*.5 for u,v in zip(start,end)]
            assert h+ctr[2]-length>2.79
            panel(f.sub(*ctr),0.,span*.045,length,m,5)


def samples(t,b,row):
    if row=='Upper':
        drying_line(t,b,(-104.43,529.147,4.86),(-93.375,531.18,4.231),
            {2:(1.256,'Flax'),3:(.968,'MilkCloth'),5:(1.164,'Indigo'),6:(.985,'Saffron'),
             9:(.817,'Cardinal'),11:(1.037,'MilkCloth'),12:(.923,'Flax')},True)
    elif row=='Lower':
        drying_line(t,b,(-63.178,610.112,4.381),(-62.783,622.253,4.14),
            {2:(.852,'Cardinal'),5:(.761,'Flax'),6:(.854,'MilkCloth'),
             9:(.819,'Indigo'),10:(1.021,'Indigo'),12:(.637,'Flax')})


def court(p,q,row):
    if row=='Upper':
        former(p,q)
        t,b = p.sub(z=UPPER),q.sub(z=UPPER)
        samples(t,b,row)
        cistern(t,b)
        planter(t,b,-95.384,490.682,0,49.,.847)
        carts(t,b,-94.748,506.556,83.,1.069)
        stock(t,b,-94.722,512.673,98.,1.18)
        dinner(t,b)
        planter(t,b,-94.976,534.73,1,73.,.799)
        wheel(t,b,-93.236,546.137,angle=79.,size=1.133)
        stock(t,b,-94.221,552.171,80.)
    elif row=='Middle':
        t,b = p.sub(z=PRESS),q.sub(z=PRESS)
        mill(t,b)
        carts(t,b,-60.868,545.628,99.,1.136)
        t,b = p.sub(z=BREAD),q.sub(z=BREAD)
        planter(t,b,-48.507,545.665,1,171.,.944)
        stock(t,b,-38.668,546.492,-79.,1.081)
    else:
        t,b = p.sub(z=COOPER),q.sub(z=COOPER)
        carts(t,b,-85.867,621.492,171.,1.171)
        stock(t,b,-93.983,621.963,10.,1.08)
        planter(t,b,-98.053,621.855,0,63.,.612)
        t,b = p.sub(z=CLOTH),q.sub(z=CLOTH)
        sail(t,b)
        samples(t,b,row)
        stock(t,b,-67.077,622.061,-7.,1.281)
        carts(t,b,-50.906,621.904,202.,1.139)
