"""Working fittings in the stores. Small wares reuse the city mesh library.

All standing places and tool tables are open to view from the principal
street. Low furniture gets an independent, simple proxy.
"""
from math import cos, pi, sin, tau
import stonework as sw


def item(t,key,x,y,z,a=0.,k=1.,reach=41.):
    t.instance('Ware_'+key,x,y,z,a,k,limit=reach)


def hoop(t,x,y,z,r,m='Wood',w=.072,d=.093,count=14):
    """A vertical hoop in the face plane, as on the tack rack and wheel."""
    pts = [(x+r*cos(i*tau/count),y,z+r*sin(i*tau/count)) for i in range(count+1)]
    for a,b in zip(pts,pts[1:]):
        t.beam(m,a,b,w,d,c=.887)


def wheel(t,b,x,y,z=0.,angle=0.,size=1.):
    """Tyre, spokes, separate nave and iron pins in profile."""
    f = t.sub(x,y,z,angle,size)
    hoop(f,0.,0.,.765,.699,'Cedar',.114,.116,20)
    hoop(f,0.,0.,.765,.763,'Iron',.038,.119,20)
    for j in range(6):
        u,v = cos(j*pi/6)*.675,sin(j*pi/6)*.675
        f.beam('Wood',(u,0,.765+v),(-u,0,.765-v),.077,.056,c=.819)
    f.rod('Cedar',(0,-.194,.765),(0,.21,.765),.162,n=12,end=.837)
    f.rod('Iron',(0,.181,.765),(0,.251,.765),.106,n=10)
    f.rod('Bronze',(0,.238,.765),(0,.303,.765),.055,n=8)
    b.sub(x,y,z,angle,size).box('Collision',0,0,0,1.354,.254,1.414)


def jacket(t,x,y,z,k=1.):
    """Paired cheek pieces, brow band and plain fittings for a bridle."""
    f = t.sub(x,y,z,k=k)
    for side in (-1,1):
        s = .183*side
        f.beam('LeatherUmber',(s*.327,0,0),(s,0,-.734),.051,.031)
        f.beam('LeatherRed',(s,0,-.726),(s*.512,0,-1.012),.034,.021)
        hoop(f,s,0,-.733,.079,'Bronze',.016,.014,8)
        f.box('Bronze',s*.831,.015,-.573,.069,.027,.04)
    f.box('LeatherRed',0.,.012,-.267,.231,.031,.057)
    f.box('LeatherRed',0.,.017,-.679,.374,.037,.069)
    f.box('LeatherUmber',0.,0.,-1.017,.218,.032,.039)
    f.rod('Wood',(0,-.132,0.),(0,.038,0.),.043,n=6)


def bench(t,b,lot):
    """The edge of every tabletop stands 0.82 m from the clerk."""
    rough = lot.name in ('Wheel','Beam','Hoops','Pitch')
    dyed = lot.canvas and lot.name not in ('Reins','Oil','Coils')
    f = t.sub(lot.table,.202)
    width = 2.06 if rough else 2.16
    top = .806 if rough else .898
    b.box('Collision',lot.table,.202,0,width,.857,top)
    for s in (-1,1):
        f.box('Cedar',s*.842,0,.009,.143,.645,top-.113,c=.768,grain=3)
        f.box('Wood',0,.322*s,top-.303,width-.206,.081,.176,c=.792,grain=1)
        f.box('Wood',.838*s,0,.082,.21,.724,.105,c=.882)
    f.box('Cedar',0,0,.183,1.816,.097,.111,c=.928)
    f.slab('Wood' if rough else 'Cedar',0,0,top,width,.857,.125,.009,c=.895,grain=1)
    if dyed:
        x = lot.hand*.248
        f.slab(lot.canvas,x,0,top+.014,1.09,.879,.021,c=.931)
        f.box(lot.canvas,x,.438,top-.454,1.09,.021,.464,c=.881)
        for z in (top-.411,top-.351):
            f.box('MilkCloth' if lot.canvas!='MilkCloth' else 'Indigo',x,.454,z,1.098,.013,.032)
    return f.sub(z=top+.008)


def hammer(t,x,y,turn):
    f = t.sub(x,y,0.,turn)
    f.box('Wood',-.043,0,.007,.473,.042,.036,c=.782,grain=1)
    f.box('IronTools',.138,0,0,.074,.169,.066,.006)


def coil(t,x,y,z,r=.248,turns=3):
    """Bundle of line wound around a hollow centre with two flax ties."""
    for j in range(turns):
        t.ring('Hawser01',x,y,z+.026+j*.046,r-.01*j,.026,n=14,sides=4,c=.816)
    for j in (-1,1):
        t.box('Flax',x+j*(r-.012),y,z-.001,.099,.039,turns*.046+.018,c=.812)


def fruit(t,x,y,z,kind):
    """Low graded baskets. Fruit is visible over the lip, including from below."""
    t.lathe('Basket',x,y,z,[(0,.161),(.112,.236),(.148,.238),(.149,.216),(.079,.192)],10)
    t.drum('LeatherUmber',x,y,z+.093,.193,.028,n=9)
    if kind=='Apples':
        # Slightly different shoulders and short stems, with the top fruit
        # resting against the ring below rather than suspended above it.
        t.drum('LeatherUmber',x,y,z+.116,.069,.049,n=8)
        for j in range(8):
            a = (j+.5)*tau/7
            u = x+.151*cos(a) if j<7 else x
            v = y+.148*sin(a) if j<7 else y
            d = z+.172 if j<7 else z+.224
            f = t.sub(u,v,d,a=44*j,k=.973+.027*(j%4))
            f.lathe(kind,0,0,-.061,[(0,.031),(.029,.054),(.081,.062),(.111,.053),
                    (.118,.024),(.101,.006)],10,c=f.rng.uniform(.826,.983))
            f.beam('Cedar',(0,0,.039),(.014,-.013,.091),.007,.009)
            if j%3==0:
                f.face('VineGreen',[(.008,0,.061),(.04,-.014,.078),(.082,.003,.067),
                                    (.039,.023,.079)],.861)
    else:
        for j in range(17):
            a = j*tau*.382
            r = .147 if j<9 else .092 if j<15 else .032
            h = .156 if j<9 else .198 if j<15 else .246
            t.round(kind,x+r*cos(a),y+r*sin(a),z+h,.047,.054,n=7,c=t.rng.uniform(.69,.99))


def dishes(t,lot):
    k = lot.name
    if k in ('Wheel','Hoops','Pitch','Beam'):
        hammer(t,-.454,-.141,19.)
        t.box('IronTools',.208,-.136,0,.502,.066,.032)
        if k=='Hoops':
            for i in range(2):
                t.ring('Iron',.652,.041,.042+i*.046,.181,.024,n=12,sides=4)
        elif k=='Pitch':
            item(t,'CookingPot',.61,.12,0,k=1.39)
            t.drum('Coal',.61,.12,.191,.101,.029,10)
        else:
            for i in range(3):
                t.sub(.219,.143,.034*i,a=i*.887).box('Cedar',0,0,.008,1.138,.163,.031,grain=1)
        return
    if k=='Reins':
        t.box('LeatherRed',-.364,.054,0.,.933,.587,.041)
        for j in range(3):
            t.box('LeatherUmber',-.353,.221-j*.127,.033,.913,.063,.017)
            t.box('Bronze',-.702,.217-j*.128,.047,.064,.082,.023)
        item(t,'Mortar',.681,.098,0,k=1.447)
        item(t,'Pestle',.444,-.153,0,26.,1.61)
    elif k in ('Oven','Table'):
        for i in range(2 if k=='Table' else 5):
            item(t,'BreadLoaf',-.793+i%3*.365,-.135+.34*(i//3),0,19.*i,1.225)
        if k=='Table':
            item(t,'CookingPot',.037,.065,0,k=1.67)
            item(t,'Bowl',.469,.16,0,k=1.29)
        else:
            t.box('PeelWood',.534,-.109,.0,.072,.512,.038)
        item(t,'Jug',.776,-.036,0,26.,1.146)
    elif k in ('Loom','Canvas','Dye'):
        for j in range(3):
            item(t,'SilkBolt',-.355,.207-.193*j,.007,(-1)**j*2.,1.187)
        for i,m in enumerate(('Indigo','Cardinal','Saffron')):
            t.drum('Cedar',.434+i*.171,.114,0.,.041,.264,n=6)
            t.drum(m,.434+i*.171,.114,.033,.068,.181,n=8)
        t.box('Wood',.641,-.109,0,.617,.044,.038)
    elif k in ('Oil','Press'):
        item(t,'Amphora_Round',-.744,-.095,0,17.,1.157)
        item(t,'Balance',.324,.108,0.,9.,1.661)
        item(t,'Cup',-.387,.147,0.,k=1.321)
        for j in range(3):
            item(t,'Weight_Bronze',.194*j-.044,-.167,.001,17.,2.48-.493*j)
    elif k=='Fruit':
        fruit(t,-.641,.011,0.,'Apples')
        fruit(t,-.062,-.043,0.,'Grape')
        for j in range(3):
            item(t,'Melon',.427+.319*(j%2),.17-.353*(j//2),.002,4+j*12)
    elif k=='Pots':
        for j,ware in enumerate(('CookingPot','Amphora_Round','Jug','Bowl')):
            item(t,ware,-.742+j*.481,.046-.225*(j%2),.002,36.*j,1.24)
        for j in range(3):
            item(t,'Cup',.373+j*.209,.141,.001,8+j*12,1.526)
    elif k=='Coils':
        coil(t,-.564,.015,.001)
        coil(t,.036,.015,.001,.172,4)
        hammer(t,.718,.011,-29.)
    else:
        raise KeyError(k)


def charcoal(t,b,x,y,hearth):
    """A brick cooking fire with a blackened niche and tiled warming shelf."""
    f = t.sub(x,y)
    f.box('OldBrick',0,0,0.,2.353,1.736,.744,c=.806)
    f.slab('HearthFlag',0,0,.794,2.511,1.861,.136,.012,c=.816)
    f.box('HearthDark',0,-.258,.765,2.139,1.096,1.938,c=.831)
    f.box('PaleBrick',0,-.011,2.013,2.242,1.252,1.18,c=.733)
    for s in (-1,1):
        f.box('OldBrick',.863*s,.406,.789,.462,.826,.772,c=.675)
    f.spandrel('OldBrick',0,.383,1.517,.637,.689,2.064,n=10,rise=.451)
    f.arch('ArchBrick',0,.646,1.477,.648,.269,.158,n=12,rise=.448)
    f.box('HearthDark',0,.476,.791,1.363,.446,.046,c=.434)
    for i in range(5):
        f.box('Char',(i-2)*.207,.529,.819,.147,.269,.074,c=.784)
    if hearth:
        for j in range(4):
            f.box('HotCinder',-.317+j*.202,.524,.823,.092,.204,.066)
        item(f,'RoastingPan',-.231,.663,.887,8.,1.364)
        sw.lamp(f.pt(0,.921,1.084),'Oil',116,396,1770)
    else:
        item(f,'CookingPot',0,.548,.872,k=1.6)
    b.box('Collision',x,y,0,2.427,1.773,3.143)


def screw_press(t,b,x,y):
    """Recessed bed, pegged timber frame and lever over a stave basket."""
    f = t.sub(x,y)
    f.box('Blocks',0,0,0,2.293,1.641,.434,c=.72)
    f.slab('Limestone',0,0,.508,2.359,1.767,.16,.019,c=.851)
    f.lathe('Cedar',0,0,.5,[(0,.505),(.067,.544),(.741,.581),(.746,.522),(.587,.49)],14,c=.861)
    for i in range(2):
        f.drum('DullIron',0,0,.648+.354*i,.587,.076,n=14)
        x0 = -1.+2.*i
        f.box('Wood',x0,0,.48,.228,.364,2.194,c=.812,grain=3)
        f.beam('Cedar',(x0,.519,.491),(x0,0,1.336),.104,.164)
    f.box('Wood',0,0,2.171,2.475,.462,.368,c=.766,grain=1)
    f.drum('Wood',0,0,1.177,.467,.179,n=12)
    f.drum('Cedar',0,0,1.344,.099,1.511,n=9)
    for j in range(5):
        f.drum('Cedar',0,0,1.614+j*.105,.125,.057,n=8,c=.684,top=.102)
    f.box('Cedar',0,0,1.447,1.711,.081,.113)
    f.box('Iron',0,0,1.394,.334,.257,.192)
    b.box('Collision',x,y,0,2.26,1.63,2.611)


def dye_vat(t,b,x,y):
    f = t.sub(x,y)
    f.drum('OldBrick',0,0,0,.975,.587,n=14)
    f.lathe('RainCopper',0,0,.541,[(0,.731),(.227,.862),(.461,.862),
            (.513,.919),(.524,.831),(.223,.767)],16)
    f.drum('Indigo',0,0,.86,.816,.021,16)
    f.rod('Wood',(-.51,-.16,.862),(.71,.232,1.851),.052,n=7)
    f.beam('Cardinal',(.045,.377,1.337),(-.254,.414,.852),.362,.044,c=.842)
    b.drum('Collision',x,y,0,.947,1.073,n=12)


def rack(t,b,x,y,kind):
    """Open shelves and projecting shelf pins against the inner wall."""
    f = t.sub(x,y)
    b.box('Collision',x,y,0.,2.469,.653,2.093)
    for u in (-1.17,1.17):
        f.box('Cedar',u,0,0,.104,.573,2.132,c=.823,grain=3)
    for z in (.123,.869,1.552):
        f.slab('Cedar',0,0,z,2.536,.664,.067,c=.842,grain=1)
    if kind in ('Canvas','Dye','Loom'):
        for z in (.123,.869):
            for i in (-1,1):
                item(f,'SilkBolt',i*.545,.162,z,0,1.158)
                item(f,'SilkBolt',i*.545,-.126,z,2.,1.116)
                item(f,'SilkBolt',i*.545,.021,z+.153,0,1.116)
        for j,m in enumerate(('Saffron','MilkCloth','Flax','Indigo')):
            f.rod(m,(j*.622-.881,-.273,1.671),(j*.622-.881,.278,1.671),.118,n=9)
    elif kind in ('Pots','Oil','Press','Pitch'):
        for j,m in enumerate(('Jug','Amphora_Round','CookingPot','Amphora_Round','Bowl')):
            item(f,m,-.908+j*.436,.076,.123,j*47.,1.272)
        for i in range(4):
            item(f,'CookingPot' if kind=='Pots' else 'Jug',-.893+i*.574,.039,.869,i*53.,1.386)
        for u in (-.824,-.417,.776):
            item(f,'Cup',u,-.007,1.552,k=1.74)
            f.drum('Glaze',u,0,1.681,.092,.104,n=9,top=.117)
    elif kind in ('Beam','Wheel','Reins','Hoops','Coils'):
        for i,z in enumerate((.123,.869,1.552)):
            for j in range(3+i):
                bar = 1.67+.035*j-.028*i
                f.box('Cedar' if j%2 else 'Wood',-.087*j+.132,.024,z+j*.079,
                      bar,.326,.079,c=f.rng.uniform(.61,.929),grain=1)
    else:
        for u in (-.556,.614):
            item(f,'Basket_Shallow',u,0,.123)
            item(f,'Jug',u,0,.869,k=1.62)
            for j in range(3):
                item(f,'BreadLoaf',u+(j-1)*.319,0,1.554,16.*j,1.101)


def store(t,b,lot):
    """A hand tool or unfinished piece stays by each workbench."""
    s,side,wall = lot.hand,lot.width/2,lot.rear
    k = lot.name
    x = -s*(side-1.868)
    y = wall+1.219
    rack(t,b,s*(side-1.834),wall+.469,k)
    if k=='Wheel':
        wheel(t,b,x,wall+1.015,.016,-12.,1.232)
        wheel(t,b,x-1.257,wall+.696,.019,18.,.746)
        # A second wheel waits for its tyre on the public side of the bay.
        wheel(t,b,side-.579,1.183,0.,-73.,.89)
    elif k=='Reins':
        t.box('Wood',x,wall+.086,2.375,2.863,.177,.14,c=.829)
        for j in (-1,0,1):
            jacket(t,x+j*.876,wall+.218,2.361,1.201 if j else 1.473)
        item(t,'Stool',x-.419,wall+.805,.016,29.,1.21)
        b.box('Collision',x-.419,wall+.805,0.,.374,.372,.481)
    elif k in ('Hoops','Coils'):
        for i in range(3):
            u = x-.865+i*.852
            item(t,'Barrel',u,wall+.633,.014,a=i*36,k=1.412)
            b.box('Collision',u,wall+.633,0.,.58,.574,.91)
            hoop(t,u,wall+.151,1.814,.364,'DullIron' if k=='Hoops' else 'Hawser01',.046,.069)
            t.box('Wood',u,wall+.136,2.131,.082,.277,.073)
        if k=='Coils':
            coil(t,x-.865,wall+.633,.902,r=.26,turns=4)
    elif k in ('Oven','Table'):
        charcoal(t,b,x,y-.095,k=='Oven')
        # Above the fireplace the masonry throat clears the rear slope.
        top = lot.height+lot.depth*.208+.229
        t.box('OldBrick',x,y-.092,lot.height-.1,.774,.784,top-lot.height+.1,c=.792)
        t.box('Blocks',x,y-.092,top-.194,.946,.943,.112,c=.798)
        t.box('Ash',x,y-.092,top-.003,.586,.604,.012,c=.462)
        b.box('Collision',x,y-.092,lot.height-.133,.772,.789,top-lot.height+.133)
    elif k=='Loom':
        t.instance('FrameLoom0',x,y+.136,.016,0.,.946,limit=62.)
        b.box('Collision',x,y+.136,0.,1.621,2.234,2.037)
    elif k=='Press':
        screw_press(t,b,x,y)
    elif k=='Dye':
        dye_vat(t,b,x,y)
    elif k in ('Oil','Pots'):
        for j in range(4):
            u = x+(j-1.5)*.623
            item(t,'Amphora_Tall' if k=='Oil' else 'Amphora_Round',
                 u,wall+.675,.015,j*17.,1.525+.063*j)
        b.box('Collision',x,wall+.675,0.,2.383,.494,1.07 if k=='Oil' else .628)
        for u in (x-.531,x+.538):
            t.box('Wood',u,wall+.346,.031,.084,.098,2.43,c=.772)
        t.box('Wood',x,wall+.346,1.482,2.334,.457,.084,c=.846,grain=1)
        for j in range(5):
            t.lathe('Glaze',x+(j-2)*.416,wall+.339,1.562,
                    [(0.,.063),(.093,.144),(.182,.163),(.189,.144),(.081,.11)],9)
    elif k=='Canvas':
        for j,m in enumerate(('Indigo','Linen','Flax','MilkCloth','Cardinal')):
            pos = x+(j-2)*.406
            t.drum('Cedar',pos,wall+.593,0.,.046,2.31,n=6)
            t.drum(m,pos,wall+.584,.213,.174,1.819-(j%2)*.192,n=10)
        t.box('Wood',x,wall+.831,.661,2.137,.088,.121)
        b.box('Collision',x,wall+.556,0.,2.116,.492,2.132)
    elif k in ('Beam','Pitch'):
        for j in range(4):
            t.sub(x,wall+.661,.025+j*.166,a=4-j*2).box(
                'Wood' if j%2 else 'Cedar',0,0,0.,2.368,.531,.16,c=.831,grain=1)
        b.box('Collision',x,wall+.66,.016,2.33,.574,.628)
        t.drum('Wood',x+.151,wall+1.526,.01,.369,.607,n=12)
        hammer(t.sub(z=.626),x+.12,wall+1.47,52)
        b.drum('Collision',x+.151,wall+1.526,0.,.372,.633,n=9)
    elif k=='Fruit':
        for j in range(3):
            item(t,'Sack',x+(j-1)*.696,wall+.942,.016,j*31.,1.237)
        b.box('Collision',x,wall+.942,0.,2.018,.592,.827)
    else:
        raise KeyError(k)


def hanging_lamp(t,x,y,h,power=109):
    """Top ring and support are both located from the same hook."""
    t.instance('ShopLamp',x,y,h-.663,k=.912,limit=64.)
    t.rod('DullIron',(x,y,h-.287),(x,y,h+.051),.017,n=6)
    sw.lamp(t.pt(x,y,h-.517),'Oil',power,535,2240)


def fit(t,b,lot):
    counter = bench(t,b,lot)
    dishes(counter,lot)
    store(t,b,lot)
    if lot.name in ('Reins','Beam','Loom','Table','Oil','Fruit','Coils','Dye','Pitch'):
        hanging_lamp(t,lot.table,-1.271,3.153)
    if lot.name in ('Wheel','Table','Fruit','Coils','Dye'):
        # The mark just outside a private door is by the hinge side.
        u = lot.hand*(lot.width/2-.383)
        t.instance('HerbPot0',u,.573,.002,lot.table*39.,1.08,limit=38.)
        b.drum('Collision',u,.573,0.,.178,.28,n=7)
