"""The shops on the first two inclines. All dimensions are metres.

Give each occupant a readable trade before the visitor reaches the counter.
The hanging objects, goods and activities belong to the same workplace.
"""
from math import pi, sin, cos
import stonework as sw
from monastery_front_work import (WOOD,CLOTH,bench,vessel,bowl,scales,lamp,
                                  hanging,herb,cask,sheet,loop)
from shore_fishing_gear import basket,net,fish,cork
from wharf import coil
from shorework import bale

SAILS=(('Flax','Mulberry'),('MilkCloth','Indigo'),('Flax','Ivy'),
       (CLOTH,'MilkCloth'),('MilkCloth','Saffron'),('Indigo','Flax'))
BOLTS=('Mulberry','Indigo','MilkCloth','Saffron','Ivy',CLOTH)
COOPER=(-.303,-.884)


def suncloth(p,q,w,k):
    """A slung striped canvas with hem, loops and a slightly uneven fall."""
    main,line=SAILS[k]
    height=2.86 if k!=2 else 2.91
    width=min(w-.364,4.396)
    length=1.455+.09*(k%4)
    def at(u,v):
        curve=sin(pi*u)
        return ((u-.5)*width,.04+length*v,
                height-v*(.35+(.121+.041*cos(7.*k))*curve)
                -.172*sin(pi*v)-.023*cos(22.*pi*u+.087*v)*curve)
    for end in (0.,1.):
        x,y,z=at(end,1.)
        p.box(WOOD,x,.093,height-.915,.122,.179,1.021,.014,.73,grain=3)
        p.beam('Cedar',(x,.021,height-.093),(x,y+.099,z-.082),.104,.13,.816)
        p.beam('Cedar',(x,.109,height-.842),(x,y*.74,z+.001),.086,.089,.741)
        for h in (-.062,-.74):
            q.rod('Iron',(x,.17,height+h),(x,.212,height+h),.016,.759,8)
    p.rod(WOOD,(-width*.5-.17,length+.017,height-.376),
          (width*.5+.17,length+.017,height-.376),.034,.806)
    count=(13,11,19,17,11,16)[k]
    for i in range(count):
        l,r=i/count,(i+1)/count
        colour=line if (i in (1,count-2) or (k not in (1,3) and i%4==2)) else main
        for j in range(6):
            a,b=j/6.,(j+1)/6.
            sheet(p,colour,[at(l,a),at(r,a),at(r,b),at(l,b)],.876+.063*sin(19*i+k),
                  [(l*5.4,a*2.3),(r*5.4,a*2.3),(r*5.4,b*2.3),(l*5.4,b*2.3)])
        def hem(t):
            x,y,z=at(l+t/count,1.)
            return x,y+.008+.02*sin(t*pi),z-.079-(.097 if k%2 else .037)*sin(t*pi)
        for j in range(4):
            a,b=j*.25,(j+1)*.25
            sheet(p,colour,[at(l+a/count,1.),at(l+b/count,1.),hem(b),hem(a)],.824)
            q.rod('Flax',hem(a),hem(b),.006,c=.79,n=5)
        if i%3==0:
            x,y,z=at(l,1.)
            q.rod('Rope',(x,y,z),(x,y,height-.376),.007,c=.617,n=6)


def hanging_net(q,w,h):
    def point(u,v):
        bow=sin(pi*u)
        return ((u-.5)*w,.071*bow+.148*bow*sin(pi*v)+.041*sin(19*u+v),
                -h*v-.171*bow+.043*sin(7.*u+2.*v)*v)
    net(q,point,26,13,.0051,.0112,.82)
    for i in range(9):cork(q,point((i+.3)/9,0.))
    for s in (-1.,1.):
        q.rod('Iron',(s*w*.5,-.36,0.),(s*w*.5,.072,0.),.021,c=.68,n=6)


def pennant(q,x,trade):
    """Trade marks made from hanging wares. No floating lettering."""
    p=q.sub(x,.066,2.955)
    p.box(WOOD,0.,.022,-.333,.139,.143,.52,.011,c=.753,grain=3)
    p.beam('Cedar',(0.,0.,.038),(0.,1.134,.038),.103,.087,c=.782)
    p.beam(WOOD,(0.,.118,-.266),(0.,.483,.019),.081,.089,c=.734)
    for y in (.61,.993):
        p.rod('Iron',(0.,y,-.011),(0.,y,-.166),.011,n=7)
    a=p.sub(0.,.802,-.164,90.)
    a.box('OldDoor',0.,0.,-.417,.762,.083,.424,.014,.85,grain=1)
    for d in (-1.,1.):
        g=a.sub(0.,d*.046,-.207,0 if d>0 else 180.)
        for z in (-.187,.178):
            g.box('Bronze',0.,.004,z,.714,.018,.016,c=.84)
        for s in (-1.,1.):
            g.rod('Iron',(.348*s,0.,-.092),(.348*s,.016,-.092),.015,n=7)
        if trade in ('net','salt'):
            g.profile('CreamSlip',[(-.299,.093),(-.129,.032),(.011,.094),(.188,.086),
                      (.307,.0),(.15,-.085),(-.041,-.078),(-.129,-.029),(-.298,-.104),
                      (-.24,0.)],.013,.037,.93)
            g.rod('Char',(.212,.035,.026),(.212,.048,.026),.017,n=9)
        elif trade in ('loom','sails','wool','wind'):
            g.profile('Saffron',[(-.267,0.),(-.139,.071),(.156,.071),(.269,0.),
                                 (.156,-.071),(-.139,-.071)],.011,.024,.946)
            for j in range(-3,4):
                g.box('MilkCloth',.035*j,.037,-.08,.027,.022,.16,.004,.961)
        elif trade in ('bread','rope','oil'):
            for j in range(3):
                x=.124*(j-1)
                for side in (-1,1):
                    g.rod('Saffron',(x,.013,-.141),(x+side*.071,.019,.123),.016,.93,8)
        else:
            g.profile('CreamSlip',[(-.082,-.131),(-.159,.002),(-.136,.068),
                     (-.064,.093),(-.092,.136),(.092,.136),(.064,.093),
                     (.136,.068),(.159,.002),(.082,-.131)],.012,.039,.88)
            g.box('Bronze',0.,.037,-.026,.277,.022,.032,c=.95)


def bolt(p,material,width=.823):
    a,b=-width*.5,width*.5
    p.rod(material,(a,0.,.098),(b,0.,.098),.097,.877,14)
    for x in (a,b):
        p.rod('Flax',(x*.982,0.,.098),(x*1.009,0.,.098),.075,.832,14)
        p.rod('Cedar',(x,0.,.098),(x*1.044,0.,.098),.029,.738,9)
        p.rod('Rope',(x*.62-.012,0.,.098),(x*.62+.012,0.,.098),.105,.814,12)


def tablet(g):
    for z in (-.039,-.001):
        g.box('Cedar',0.,0.,z,.321,.246,.019,.004,c=.841,grain=1)
        g.box('UmberBronze',0.,0.,z+.015,.287,.219,.005,c=.587)
    for x in (-.089,.091):
        g.box('LeatherUmber',x,-.123,-.039,.041,.012,.076,c=.779)
    g.box('Cedar',0.,0.,.037,.327,.246,.011,.002,c=.838,grain=1)
    g.box('RedCord',0.,0.,-.043,.015,.251,.094,.004,c=.761)


def writing_table(p,q):
    """Bound tablets beside a half-open roll and a set of weights."""
    for i in range(2):
        tablet(q.sub(.978,-.062,.048+i*.088,14.-17.*i))
    g=q.sub(.21,.061,.018,-6.)
    g.box('Flax',0.,0.,.0,.54,.307,.015,.004,c=.827)
    for sign in (-1.,1.):
        g.rod('Flax',(sign*.262,-.177,.035),(sign*.262,.176,.035),.041,.773,12)
        g.rod('Cedar',(sign*.262,-.207,.035),(sign*.262,.207,.035),.015,.729,9)
    for col in (-1.,1.):
        for j in range(8):
            g.box('Char',.104*col,.109-j*.028,.016,.149+.037*cos(j*14.91),.004,.002,c=.783)
    g.rod(WOOD,(-.178,-.139,.018),(.101,.052,.02),.006,.731,6)
    g.drum('UmberBronze',.398,.041,-.018,.056,.093,n=9,top=.036)
    for i in range(3):
        q.drum('Bronze',-.547+.127*i,.098,.003,.034+.008*i,.032+.013*i,n=9,b=.004)
    q.box('Cedar',-.424,.101,0.,.436,.167,.014,.002,c=.867,grain=1)
    q.drum('RedCord',1.362,.13,0.,.043,.079,11,c=.721)
    p.rod('Cedar',(1.362,.13,.077),(1.362,.13,.19),.014,n=8)


def balance(p,q,x):
    r=p.sub(x,.096)
    r.box(WOOD,-.613,0.,.01,.064,.076,1.01,.007,c=.813,grain=3)
    r.box(WOOD,-.27,0.,1.011,.836,.088,.066,.012,c=.857,grain=1)
    r.beam(WOOD,(-.61,0.,.779),(-.352,0.,1.031),.049,.072,.733)
    scales(q.sub(x,.096,1.029))


def stave_rack(p,q):
    # Spares belong to the barrel maker. Iron hoops hang from pegs.
    # The low boards stand against two horizontal rails behind the worker.
    for z in (.424,1.019,2.24):
        p.box(WOOD,0.,-1.846,z,3.89,.146,.109,.01,c=.707,grain=1)
        for x in (-1.73,1.73):
            q.rod('Iron',(x,-1.77,z+.044),(x,-1.748,z+.044),.016,n=6)
    for j in range(6):
        x=-1.511+.587*j
        size=.218+.023*(j%3)
        q.rod('Iron',(x,-1.794,2.301),(x,-1.591,2.336),.014,n=7)
        for i in range(1+j%3):
            loop(q,'Iron' if j%3 else WOOD,(x,-1.716+i*.037,2.318-size+.009*i),
                 size,size,.014,22,6)
    for side in (-1,1):
        for j in range(7):
            x=side*(.863+.127*j)
            top=1.354+.162*cos(j*7.64+side)
            q.beam('Cedar' if j%3 else 'Pine',(x,-1.529,.011),
                   (x+side*.14,-1.732,top),.11,.054,.69+.135*sin(j+4*side))
        q.rod('Rope',(side*.808,-1.568,.663),(side*1.727,-1.56,.672),.022,n=6)
        p.box(WOOD,side*1.31,-1.576,.036,1.054,.112,.108,.012,c=.76)
    # Pegged drawknife between the two bundles of staves.
    q.box('Iron',-.066,-1.726,1.106,.638,.033,.051,.006,c=.63)
    for x in (-.387,.255):
        q.rod('Cedar',(x,-1.698,1.06),(x,-1.723,1.281),.026,.77,9)
        q.rod('Iron',(x,-1.81,1.031),(x,-1.664,1.045),.015,n=7)


def shop_back(p,q,trade,half):
    span=2*half+.19
    # Use short boards and stone returns. The stall front and lintel frame
    # the light on the merchant rather than an oversized smooth back plane.
    board='Cedar' if trade in ('tally','net','sails','rope') else WOOD
    if trade in ('clay','spices','bread'):
        p.box('PaleBrick' if trade=='bread' else 'Battered',0.,-1.94,0.,span+.88,.121,3.05,c=.627)
    else:
        for i in range(21):
            x=(i-10)*(span+.846)/21.
            p.box(board,x,-1.96,0.,(span+.846)/21.-.003,.092,3.07,.004,
                  c=.528+.114*cos(i*17.44),grain=3)
    if trade=='cooper':
        stave_rack(p,q)
        return
    for s in (-1.,1.):
        p.box(WOOD,s*(half-.101),-1.83,0.,.114,.163,2.942,.007,c=.764,grain=3)
    if trade=='net':
        # A net drying from a batten. The basket and weights are at counter
        # height. All the hanging fish clear the seller and the closing blind.
        p.box(WOOD,0.,-1.705,2.353,span,.085,.089,.009,c=.773,grain=1)
        hanging_net(q.sub(-.878,-1.708,2.357),1.357,1.117)
        for j in range(5):
            x=.271+.254*j
            y=-1.622-.018*(j%2)
            q.rod('Rope',(x,y,2.366),(x,y,2.263),.009,n=5)
            fish(q.sub(x,y,2.265,21.*j),.463+.047*sin(j),hang=True,dry=True)
        p.box('Pine',0.,-1.687,.899,span,.439,.073,.009,c=.77,grain=1)
        basket(q.sub(1.112,-1.703,.973,k=.867),'fish',True)
        for j in range(3):coil(q,-1.137,-1.648,.99+.046*j,.157,4,38.*j)
        return
    from bread import loaf
    levels=(.913,1.627,2.27) if trade not in ('rope','tally') else (.886,1.218,2.216)
    for j,h in enumerate(levels):
        p.box(WOOD,0.,-1.728,h-.067,span,.429,.067,.009,c=.734+.039*(j%2),grain=1)
        for side in (-1,1):
            x=side*(half-.358)
            p.beam('Cedar',(x,-1.861,h-.284),(x,-1.564,h-.082),.048,.052,c=.705)
        for n in range(6):
            if n in ((j+1)%6,(j+2)%6) and j==1:continue
            x=(n-2.5)*.532+.046*sin(n+3*j)
            g=q.sub(x,-1.684,h,5.*sin(j+2*n))
            number=j*6+n
            if trade in ('sails','dye'):
                bolt(g,BOLTS[(j+n)%6],.417)
                if number%3==0:bolt(g.sub(z=.193),BOLTS[(number+1)%6],.431)
            elif trade=='rope':
                for a in range(1+number%3):
                    coil(q,x,-1.682,h+.023+.041*a,.147,4,26.*(a+j))
            elif trade=='tally':
                if number%4==1:continue
                if number%3==0:tablet(g.sub(z=.047,a=2*n))
                else:
                    for a in range(3):
                        yy=0. if a==2 else (.061-.122*a)
                        zz=.154 if a==2 else .051
                        g.rod('Flax',(-.192,yy,zz),(.192,yy,zz),.05,.721,10)
                        g.rod('RedCord',(-.013,yy,zz),(.011,yy,zz),.056,.71,10)
            elif trade=='bread':
                if j==1 or n in (1,3):loaf(g.sub(k=.841,a=number*17.),number%4)
                elif number%3==0:basket(g.sub(k=.507),None)
            elif trade=='spices' and j==2:
                if n%2==0:vessel(g.sub(k=1.077),'CreamSlip',handles=2)
            elif (number%3==2 and trade=='clay') or (j==0 and trade=='spices'):
                for level in range(2+n%4):
                    bowl(g.sub(z=.045*level),'CreamSlip' if n%2 else 'Ware_Clay')
            else:
                vessel(g.sub(a=n*16.,k=.839+.229*cos(n+2*j)),
                       'Ware_Clay' if n%3 else 'CreamSlip',handles=1+j%2)


def display(p,q,trade,w):
    from bread import loaf
    if trade=='net':
        basket(q.sub(-.891,0.),'fish',True)
        for i in range(5):
            fish(q.sub(-.357+.265*i,-.036,.052,-68.),.382,91.,detail=i%2==0)
        coil(q,1.062,0.,.021,r=.176,turns=4,yaw=46.)
        for i in range(3):
            fish(q.sub(-1.374+.199*i,.271,1.318,35.),.349,hang=True,dry=True)
        q.rod('Rope',(-1.513,.271,1.315),(-.846,.271,1.315),.009,n=5)
        for x in (-1.5,-.852):
            q.rod('Rope',(x,.271,1.315),(x,-.093,1.706),.009,n=5)
    elif trade=='bread':
        for i in range(6):
            loaf(q.sub((i-2.5)*.385,.02*cos(4*i),0.,i*17),i%4)
        basket(q.sub(1.363,.024,k=.76),None)
        hanging(q.sub(-.953,.351,.012),.842,.57,'Flax','Ivy',.38,pattern='check')
    elif trade=='rope':
        for i in range(5):
            coil(q,(i-2)*.523,0.,.012,r=.157+.031*(i%3),turns=4+i%2,yaw=i*26.)
        for j in range(9):
            p.rod('Rope',(-1.532+.141*j,.213,.018),(-1.547+.141*j,.42,-.441+.079*sin(j)),.014,c=.621,n=6)
    elif trade in ('sails','dye'):
        for i in range(3):
            for j in range(2):
                bolt(q.sub((i-1)*.953,(j-.5)*.232),BOLTS[2*i+j],.853)
            bolt(q.sub((i-1)*.953,0.,.19),BOLTS[2*i+1],.803)
        hanging(q.sub(.795,.389,.014),.978,.676,'Indigo','Flax',1.35,pattern='check')
    elif trade=='tally':
        writing_table(p,q)
        balance(p,q,-.921)
    elif trade=='spices':
        for j in range(7):
            x=-1.383+.384*j
            y=.176 if j<4 else -.164
            g=q.sub(x,y,k=1.17+.084*cos(4*j))
            bowl(g,'Ware_Clay' if j%2 else 'CreamSlip')
            g.drum(('Saffron','Mulberry','Wheaten','Ivy')[j%4],0,0,.086,.103,.066,n=16,top=.013)
        balance(p,q,.934)
        vessel(q.sub(1.441,-.037,k=1.233))
    else:
        for j in range(7):
            x=-1.362+.435*j
            if j%3==1:
                for h in range(3):
                    bowl(q.sub(x,.03,h*.042,k=1.17),'CreamSlip' if h%2 else 'Ware_Clay')
            else:
                vessel(q.sub(x,-.03,.0,47.*j,k=1.+.373*sin(j)),handles=j%2+1)

def loom(p,q,b,panel=None):
    """A frame with a cloth beam, warp, heddle bars and a beater."""
    main,border,pattern,warp,stripe=panel or ('Mulberry','Flax','lozenge','Flax','Mulberry')
    x0=-1.030
    for x in (x0,-x0):
        p.box('Cedar',x,0.,0.,.116,.128,2.29,.009,c=.811,grain=3)
        p.box(WOOD,x,0.,0.,.159,1.01,.121,.011,c=.74,grain=2)
        for y in (-1.,1.):
            p.beam(WOOD,(x,.451*y,.092),(x,0.,.69),.094,.102,.68)
    for a,z in ((.19,.524),(-.132,1.15),(0.,2.145)):
        p.rod('Cedar',(-1.124,a,z),(1.124,a,z),.066,.83,11)
    p.rod(main,(-.913,.19,.524),(.913,.19,.524),.127,.91,18)
    hanging(q.sub(0.,.31,.504),1.703,.413,main,border,.537,pattern=pattern)
    for i in range(85):
        x=-.89+1.78*i/84.
        m=warp if i%7 else stripe
        y=-.075 if i%2 else .118
        q.rod(m,(x,0.,2.168),(x,y,1.15),.0057,c=.92,n=4)
        q.rod(m,(x,y,1.15),(x,.245,.62),.0057,c=.89,n=4)
    for z in (1.246,.989):
        q.box(WOOD,0.,.149,z,1.926,.058,.095,.005,.716,grain=1)
    q.profile('Cedar',[(-.328,0.),(-.243,.061),(.187,.061),(.306,0.),(.197,-.047),
                       (-.242,-.047)],.318,.047,.81)
    b.box('Collision',0.,0.,-.026,2.17,.811,2.317)


def oil_dish(p,dayroom=False):
    """Single mounting point for the cup, its visible wick and the light."""
    lamp(p)
    p.instance('EveningWick',0.,.439,-.62,k=.938,limit=48.,
               style='HouseGlow' if dayroom else 'DoorWick')
    if dayroom:
        sw.lamp(p.pt(0.,.521,-.371),'HouseLamp',52,412,2250)
    else:
        sw.lamp(p.pt(0.,.557,-.388),'DoorLamp',48,409,2260)


def domestic(p,q,b,lot,dress_room=None):
    w,d=lot.width,lot.depth
    cloth=lot.work in ('loom','wool','wind','linen')
    g=p.sub(y=-d+.739)
    s=q.sub(y=-d+.739)
    a=b.sub(y=-d+.739)
    # A neighbourhood may supply its own counter goods and loom colours.
    # The shared carpenter still sets the top, clear aisle and solid bodies.
    panel=dress_room(q,lot) if dress_room else None
    if cloth:
        loom(g,s,a,panel)
        for j in range(2):
            bolt(s.sub(-.427+.909*j,.55),BOLTS[j+lot.finish%3])
    else:
        bench(g,s,a,0.,min(2.76,w-.91),.774,.768,.063,trestle=True)
        if not dress_room:
            for m in range(5):
                x=.459*(m-2)
                vessel(s.sub(x,.192*sin(m),.774,37*m,k=1.+.34*sin(m*1.36)))
        if lot.work=='scales':
            scales(s.sub(-.33,.01,1.906))
            g.rod('Iron',(-.33,.01,1.914),(-.33,.01,3.102),.012,n=7)
    # The middle remains clear from the sill to the worker. Keep the
    # loaded shelves and their collision on the same side of the room.
    for sign in (-1.,1.):
        x=sign*(w*.5-.563)
        y=-d*.49
        if sign==-1.:
            for f,m in ((p,WOOD),(b,'Collision')):
                f.box(m,x,y,.023,.519,2.046,1.081,c=.67)
            for j in range(3):
                q.box('Cedar',x,y,1.104+j*.411,.556,2.019,.045,c=.797,grain=2)
                for n in range(5):
                    if cloth:
                        q.rod(BOLTS[(j+n)%6],(x-.251,y+.375*(n-2),1.264+.41*j),
                              (x+.251,y+.375*(n-2),1.264+.41*j),.105,.891,10)
                    elif j%2:
                        bowl(q.sub(x,y+.352*(n-2),1.149+.411*j))
                    else:
                        vessel(q.sub(x,y+.369*(n-2),1.149+.411*j,a=n*29.))
            for z in (-.9,.9):
                q.box(WOOD,x-.17,y+z,.718,.093,.096,1.566,.006,.642,grain=3)
        else:
            cask(p,q,b,x,y+.35,.861,False)
            if lot.work in ('salt','freight','scales'):
                basket(q.sub(x,y+.35,.798,k=.958),'fish' if lot.work=='salt' else 'wine',True)
            else:
                vessel(q.sub(x,y+.35,.786,a=31.))
            if cloth:
                hanging(q.sub(x+.116,y-.614,2.559,-90.),.923,1.87,'Ivy','Flax',.63)
    oil_dish(q.sub(w*.5-.305,-d*.58,2.681,90.),True)
    # A cool, limited bounce in the partly open ground-floor workplace.
    sw.lamp(p.pt(-.161,-2.277,2.291),'ShopDay',57,484,4220)


def workshop(p,q,b,lot):
    w,d=lot.width,lot.depth
    k=lot.finish
    half=min(1.83,w*.5-.835)
    if lot.work=='cooper':
        # This actor and the cask have one coordinate contract for every
        # mallet strike. The barrel replaces a section of the counter.
        from dockhands import COOPER as old
        from docklife import workshop as station
        x,y=COOPER
        station(p.sub(x-old[0],y-old[1]),b.sub(x-old[0],y-old[1]))
        cask(p,q,b,1.006,-.213,.86,True)
        cask(p,q,b,-1.22,-.149,.81,False)
        for i in range(4):
            p.ring('Iron',-.744,-.253,.031+i*.022,.211,.009,n=14,sides=5,c=.61)
    else:
        bench(p,q,b,0.,2*half+.213,.932,.814,.044,trestle=False)
        display(p.sub(y=.037,z=.932),q.sub(y=.037,z=.932),lot.work,w)
    shop_back(p,q,lot.work,half)
    if lot.work!='cooper':
        # Cover the display on the street side. At night nothing is for
        # sale and the stock stays behind the weights, within the opening.
        p.rod('Cedar',(-half-.14,.643,2.519),(half+.14,.643,2.519),.083,.79,10)
        for sign in (-1,1):
            p.beam('Iron',(half*sign,.07,2.521),(half*sign,.665,2.52),.059,.062,.78)
            p.rod('Rope',(half*sign,.644,2.467),(half*sign,.644,.936),.009,.81,6)
        p.instance('FH_Blind'+str(k%3),0.,.644,2.491,k=(half,1.,1.),
                   limit=94.,static=False,style='QuayBlind')
        p.instance('FH_BlindBar',0.,.644,2.491,k=(half,1.,1.),
                   limit=94.,static=False,style='QuayBar')
    if lot.work in ('net','bread','spices','sails','clay','tally'):
        suncloth(p,q,w,k)
    if lot.work=='net':
        hanging_net(q.sub(-w*.5+.872,.362,2.347),1.204,1.721)
    if lot.work=='rope':
        for i in range(3):
            g=q.sub(.85+.287*i,.27,2.461)
            for j in range(4):
                for n in range(24):
                    def loop(t):
                        a=pi*t/12.
                        return (.126*cos(a)+.003*j,.013*j,-.31+.343*sin(a))
                    g.rod('Rope',loop(n),loop(n+1),.007,.86,5)
            g.rod('Iron',(0.,-.271,.022),(0.,.101,.022),.016,n=6)
    if lot.work in ('sails','dye'):
        hanging(q.sub(-w*.418,.174,2.519),.817,1.813,CLOTH,'MilkCloth',.331,pattern='check')
    if lot.work in ('spices','bread','clay'):
        for n in range(3):
            herb(q.sub(-1.44+n*.29,.147,2.496,a=39*n,k=.826),hanging=True)
    sw.lamp(p.pt(-.196,-.47,2.223),'ShopDay',23,323,4070)


def furnish(p,q,b,lot,*,dress_room=None):
    if lot.opening in ('room','home'):domestic(p,q,b,lot,dress_room)
    elif lot.opening in ('counter','court'):workshop(p,q,b,lot)
    elif lot.work=='reed':
        for j in range(3):
            basket(q.sub(-.77+.83*j,.377,.036,k=1.33),None)
    if lot.work in ('sails','scales','loom','bread','tally','net','oil','salt','clay','rope'):
        pennant(q,lot.width*.5-.483,lot.work)
    if lot.work not in ('jars','reed','copper','sails','spices'):
        x=-lot.width*.5+.569
        oil_dish(q.sub(x,.041,2.705))
