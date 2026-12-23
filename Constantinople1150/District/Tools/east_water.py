"""East Gardens, First Hill. Invented irrigation works and a daylight round.

Metres, local +Y downstream. This is a separate garden on the surface.
The fixed structure and its walk proxy stay put. EastWater.cpp drives the
eight named moving pieces from their own pivots and the resident's footfall.
"""
from math import cos, sin, pi, tau
from random import Random

from mason import Frame
import stonework as sw


ORIGIN = (176.50, 386., -13.60)
BED = 3.06
# Keep the gardener outside the district's 52 cm walking margin at the spindle.
PAD = (-1.74, .10, .0)
AXLE = (-1.052, .248, 1.408)
LIFT = .2208
WHEEL = .136
STOP = 14.
WARD = 'Garden sluice'
TASK = 'open the sluice and inspect both beds'


def _disc(p,m,x,y,z,r,h,c=.90,n=10):
    p.rod(m,(x,y,z),(x,y+h,z),r,c,n,end=.84)


def _tame(p,m,x,y,z,w,d,h,b=.011):
    p.box(m,x,y,z,w,d,h,b,.80+.17*p.rng.random(),chip=.66,offset=True)


def _head(p,q):
    # Low cistern fed through a turned copper tube. The spout and its collar
    # remain exposed from the rear, including the pipe entering from below.
    q.box('Collision',0.,-.789,-.07,1.97,1.75,1.166)
    q.box('Collision',0.,-1.447,1.05,1.182,.43,.908)
    _tame(p,'Limestone',0.,-.793,-.013,2.038,1.701,.162,.018)
    _tame(p,'TideOldBrick',0.,-.793,.130,1.889,1.583,.539)
    _tame(p,'MarbleCut',0.,-.806,.641,1.952,1.606,.080)
    p.slab('GroveWetFlags',0.,-.72,.733,1.716,1.294,.055,c=.57)
    p.slab('Water',0.,-.823,.99,1.567,1.302,.211,c=(187,217,212))
    p.box('Water',0.,-.118,.737,.587,.185,.189,c=.68)
    # Shadowed wet sill behind the lower edge of the sliding gate.
    p.box('GroveWetFlags',0.,.006,.68,.623,.105,.037,c=.56)
    for s in (-1,1):
        for j in range(3):
            y=-.279-.506*j
            _tame(p,'Limestone',s*.847,y,.704,.218,.502,.349)
            _tame(p,'MarbleCut',s*.858,y,1.034,.26,.501,.075,.008)
        _tame(p,'Limestone',s*.554,-.093,.707,.527,.183,.362)
        for z in (.194,.548):
            p.box('OldBrick',s*.614,-.002,z,.571,.054,.055,.008,.76)
        for i in range(5):
            p.box('Verde',s*.941,-.202-i*.292,.361,.043,.264,.125,.005,.93)
        # Local mineral stain under the overflow.
        p.box('GreenCopper',s*.948,-1.072,.511,.104,.111,.041,.004,.73)
    _tame(p,'Limestone',0.,-1.516,.706,1.939,.213,.347)
    _tame(p,'MarbleCut',0.,-1.529,1.04,1.937,.221,.079)
    p.box('TideOldBrick',0.,-1.416,1.041,1.102,.284,.541,.012,.91)
    p.profile('TideOldBrick',[(.551*cos(a*pi/20),1.572+.369*sin(a*pi/20))
                               for a in range(21)],-1.416,.284,.94)
    p.arch('MarbleCut',0.,-1.415,1.577,.452,.33,.112,.95,23,rise=.274)
    p.arch('Giallo',0.,-1.252,1.566,.412,.034,.031,.82,24,rise=.242)
    for s in (-1,1):
        _tame(p,'Limestone',s*.469,-1.382,1.038,.166,.307,.542)
        _tame(p,'MarbleCut',s*.464,-1.366,1.498,.229,.346,.099)
    # A lobed bronze wall plate, hand-punched bosses and a projecting lip.
    _disc(p,'GreenCopper',0.,-1.28,1.424,.273,.06,.73,30)
    for i in range(12):
        a=i*tau/12
        _disc(p,'Bronze',.221*cos(a),-1.254,1.424+.221*sin(a),.055,.043,.93,9)
        _disc(p,'Giallo',.221*cos(a),-1.216,1.424+.221*sin(a),.020,.013,.87,7)
    _disc(p,'UmberBronze',0.,-1.247,1.424,.187,.069,.91,21)
    p.rod('Bronze',(0.,-1.225,1.424),(0.,-.947,1.424),.105,.83,20,end=.74)
    for y,r in ((-1.152,.101),(-1.103,.098),(-.975,.092)):
        _disc(p,'GreenCopper',0.,y,1.424,r,.036,.92,16)
    _disc(p,'Dark',0.,-.945,1.424,.059,.009,.82,16)
    p.rod('GreenCopper',(0.,-1.663,.004),(0.,-1.663,1.425),.081,.79,14)
    p.rod('Bronze',(0.,-1.663,1.425),(0.,-1.51,1.425),.082,.86,14)
    p.round('UmberBronze',0.,-1.663,1.331,.093,n=12)
    for z in (.127,.586,1.014,1.326):
        p.drum('Bronze',0.,-1.663,z,.096,.063,12,.91,b=.007)
        p.box('Iron',0.,-1.621,z+.004,.29,.062,.046,.006,.79)


def _timbers(p,q):
    # The spindle and the rack turn completely inside the fixed body.
    q.box('Collision',0.,-.03,.689,1.788,.429,1.084)
    q.box('Collision',-1.006,.216,.948,.402,.736,.806)
    q.box('Collision',.0,.389,-.013,1.112,.647,.808)
    for s in (-1,1):
        x=s*.557
        p.box('PalaceOak',x,-.042,.704,.196,.211,1.211,.012,.95,chip=.43,grain=3)
        p.box('Bronze',x,.064,.754,.146,.065,1.136,.008,.73)
        p.box('Iron',s*.432,.046,.721,.058,.105,.695,.007,.84)
        p.box('PalaceOak',x,.176,1.253,.242,.329,.11,.008,.84,grain=2)
        p.box('PalaceOak',x,.215,1.484,.208,.272,.095,.011,.93,grain=2)
        for z in (.741,.807,1.701,1.838):
            p.box('Iron',x,-.037,z,.206,.229,.053,.006,.88)
            _disc(p,'Bronze',x,.076,z+.027,.017,.015,.84,7)
        for z in (1.336,1.537):
            p.box('UmberBronze',x,.351,z-.045,.211,.055,.063,.007,.86)
            for off in (-.065,.065):
                _disc(p,'Iron',x+off,.374,z-.013,.014,.016,.94,7)
        # Each brace bears on a corbel from the cistern rim.
        p.box('MarbleCut',s*.719,-1.212,1.041,.488,.234,.075,.011,.97)
        p.box('Iron',x,-1.188,1.109,.137,.196,.065,.007,.83)
        p.beam('PalaceOak',(x,-1.21,1.135),(x,-.06,1.756),.108,.113,.79)
        for y in (-1.25,-1.12):
            p.drum('Bronze',x,y,1.164,.018,.024,8,.86)
        p.box('UmberBronze',x,-.042,1.893,.212,.219,.073,.013,.89)
        # Bronze bearing blocks bridge the journals.
        p.rod('Bronze',(x-.087,AXLE[1],AXLE[2]),(x+.087,AXLE[1],AXLE[2]),.098,.89,14)
    p.box('PalaceOak',.0,-.08,1.738,1.522,.125,.157,.01,.86,grain=1)
    p.box('DullGold',.0,-.009,1.777,1.017,.019,.013,c=.62)
    # The split feeder hides the pipe foot. Its two exits remain open.
    _tame(p,'TideOldBrick',0.,.331,.012,.933,.721,.506)
    _tame(p,'MarbleCut',0.,.412,.488,1.134,.696,.092)
    for s in (-1,1):
        p.box('Limestone',s*.452,.354,.557,.143,.687,.195,.012,.936)
        p.box('Verde',s*.451,.354,.739,.134,.668,.024,.005,.88)
    p.slab('GroveWetFlags',0.,.372,.592,.775,.599,.029,c=.62)
    p.box('Bronze',0.,.047,.696,.675,.086,.036,.006,.82)
    # Almost flush. The same ground remains walkable with the board down.
    x,y,_=PAD
    p.box('Iron',x,y,-.009,1.03,.862,.023,.004,.68)
    for s in (-1,1):
        p.box('Bronze',x,y+s*.408,.008,1.015,.038,.026,.004,.72)
    p.box('Iron',-1.068,y,.006,.414,.126,.068,.007,.74)
    p.rod('Bronze',(-1.155,y,.048),(-1.155,y,1.021),.022,.82,9)
    p.box('Iron',-1.02,y,.087,.372,.088,.103,.012,.81)
    for z in (.21,.865):
        p.box('Iron',-1.001,y-.053,z,.371,.056,.068,.006,.76)
        p.box('Bronze',-.884,.032,z-.014,.129,.117,.096,.006,.86)
        p.drum('UmberBronze',-1.155,y,z-.018,.044,.102,9,.94)
    # The treadle bears against the underside of the rim through a sprung shoe.
    p.rod('Bronze',(-1.155,y,1.015),(-1.052,AXLE[1],1.037),.033,.75,9)
    p.box('Iron',-1.052,AXLE[1],1.031,.122,.176,.042,.006,.83)
    p.box('UmberBronze',-1.052,AXLE[1],1.064,.095,.132,.019,.004,.88)


def _blade(p):
    for j in range(5):
        x=(j-2)*.163
        p.box('PalaceOak',x,.017,0.,.162,.082,.473,.005,.92,chip=.38,grain=3)
    for z in (.025,.386):
        p.box('Iron',0.,.065,z,.833,.042,.065,.007,.93)
        for x in (-.343,-.203,.203,.343):
            _disc(p,'Bronze',x,.083,z+.033,.019,.015,.77,7)
    p.box('UmberBronze',0.,.063,.228,.136,.062,.907,.007,.90)
    p.box('Iron',0.,.058,.171,.177,.065,.142,.011,.83)
    _disc(p,'Bronze',0.,.088,.241,.055,.036,.94,12)
    _disc(p,'GreenCopper',0.,.123,.241,.028,.015,.88,8)
    for i in range(9):
        z=.414+tau*WHEEL/12.*i
        p.box('Bronze',0.,.107,z,.127,.047,.034,.004,.86)
    p.box('Bronze',0.,.064,1.118,.161,.074,.058,.006,.79)


def _spindle(p):
    # A pinned timber shaft runs in the bearings. The pinion climbs the rack.
    p.rod('PalaceOak',(-.071,0.,0.),(1.914,0.,0.),.066,.91,17)
    for x in (-.07,.154,.332,.709,1.395,1.79,1.885):
        p.rod('Bronze',(x,0.,0.),(x+.048,0.,0.),.077,.92,12)
    x=-AXLE[0]
    p.rod('Iron',(x-.064,0.,0.),(x+.064,0.,0.),.115,.82,17)
    # Profile each tapered tooth in the plane of rotation to keep the
    # faces parallel to the shaft, including the two almost upright teeth.
    gear=p.sub(x,a=90.)
    for i in range(12):
        a=(i+.168)*tau/12.
        gear.profile('Bronze',[(r*cos(a)-w*sin(a),r*sin(a)+w*cos(a))
                               for r,w in ((.106,-.014),(.147,-.010),(.147,.010),(.106,.014))],
                     0.,.113,.88)
    # The stepped wheel rim and through handles are deliberately asymmetric.
    f=p.sub(a=90.)
    for r,width,thick,finish in ((.266,.055,.071,'PalaceOak'),(.311,.016,.079,'UmberBronze'),
                                (.275,.015,.087,'Bronze')):
        for a in (0.,180.):
            f.arch(finish,0.,0.,0.,r,thick,width,.93,16,start=a)
    for j in range(8):
        a=j*tau/8.
        y,z=cos(a),sin(a)
        p.beam('PalaceOak',(0.,.038*y,.038*z),(0.,.281*y,.281*z),.046,.049,.88)
        p.rod('Bronze',(-.058,.303*y,.303*z),(.046,.303*y,.303*z),.019,.91,8)
    p.rod('GreenCopper',(-.129,0.,0.),(.068,0.,0.),.102,.83,18)
    p.rod('Bronze',(-.145,0.,0.),(-.109,0.,0.),.072,.90,12)
    p.rod('Iron',(-.168,-.29,0.),(-.021,-.29,0.),.03,.95,10)
    p.rod('Walnut',(-.162,-.29,0.),(-.066,-.29,0.),.043,.92,12)


def _board(p):
    for i in range(5):
        y=(i-2)*.144
        p.box('PalaceOak',0.,y,.004,.923,.14,.038,.005,.874,grain=1)
    for s in (-1,1):
        p.box('Bronze',s*.381,0.,.035,.067,.736,.015,.004,.82)
        for y in (-.29,0.,.29):
            p.drum('UmberBronze',s*.383,y,.046,.016,.009,7,.80)
    # Reach the original plunger after moving the board three centimetres west.
    p.box('Iron',.498,0.,.009,.189,.15,.033,.004,.86)


def _fork(p,q):
    # Support the two spans on paired piers, with a shallow open channel
    # running over them. The leading edge has two slots for the runnels.
    q.box('Collision',0.,.957,-.029,6.697,.573,.716)
    for s in (-1,1):
        for x in (.257,1.803,3.037):
            _tame(p,'Limestone',x*s,.965,-.012,.542,.619,.115)
            _tame(p,'TideOldBrick',x*s,.965,.082,.429,.511,.293)
            _tame(p,'Limestone',x*s,.965,.357,.508,.557,.082)
        for x in (1.02,2.42):
            p.spandrel('OldBrick',s*x,.967,.196,.605,.367,.412,n=13,rise=.181)
            p.arch('PaleBrick',s*x,.966,.195,.594,.4,.067,.74,13,rise=.178)
        # End the lip just over the bed so the falling water clears its coping.
        for j in range(4):
            x=s*(j+.5)*.822
            _tame(p,'MarbleCut',x,.964,.423,.821,.542,.122)
            if j<3:
                _tame(p,'Limestone',x,1.186,.53,.819,.089,.144)
        _tame(p,'Limestone',s*2.661,1.186,.531,.391,.089,.143)
        for j in range(3):
            _tame(p,'Limestone',s*(.538+(j+.5)*.923),.733,.514,.921,.102,.179)
        _tame(p,'Limestone',s*3.281,.956,.428,.123,.559,.267)
        p.box('UmberBronze',s*BED,1.212,.533,.396,.251,.042,.006,.79)
        for side in (-1,1):
            p.box('GreenCopper',s*BED+side*.172,1.212,.569,.044,.249,.106,.007,.76)
    p.slab('GroveWetFlags',0.,.959,.551,6.454,.367,.021,c=.65)
    p.drum('GreenCopper',0.,1.05,.544,.084,.108,10,.78,top=.057)


def _beds(p,q):
    for sign in (-1,1):
        a=p.sub(sign*BED)
        q.box('Collision',sign*BED,2.63,-.036,2.162,2.752,.462)
        a.box('TideOldBrick',0.,2.633,-.036,2.126,2.708,.311,.015,.83,chip=.60)
        for x in (-.997,.997):
            _tame(a,'OldBrick',x,2.631,.24,.158,2.714,.164)
            for i in range(5):
                _tame(a,'Limestone',x,1.544+i*.546,.386,.177,.54,.084,.008)
        for side in (-1,1):
            # Narrow side beds are fed by the open channel between them.
            x=.527*side
            a.box('ClayLoam',x,2.650,.217,.775,2.361,.157,.023,.571,chip=.89,offset=True)
            for i in range(7):
                y=1.517+i*.368
                a.box('RustClay',x, y,.348,.661,.158,.039,.013,.68,chip=.77)
            for i in range(4):
                y=1.700+.604*i
                _tame(a,'Pottery',side*.168,y,.264,.079,.556,.151,.008)
                if i<3:
                    a.box('GroveWetFlags',side*.233,y+.298,.301,.333,.048,.021,c=.55)
            _tame(a,'OldBrick',x,1.366,.246,.764,.176,.152,.011)
            _tame(a,'Limestone',x,1.366,.378,.772,.178,.086,.011)
            for i in range(3):
                _tame(a,'TideOldBrick',.6*side,3.901,i*.114,.704,.187,.114)
            # Thin reused facing stone and darker, repaired corner blocks.
            _tame(a,'PaleBrick',.552*side,3.903,.269,.799,.183,.116,.009)
            _tame(a,'MarbleCut',.552*side,3.906,.365,.803,.207,.093,.012)
        a.slab('GroveWetFlags',.0,2.571,.301,.36,2.597,.063,c=.47)
        _tame(a,'Limestone',0.,3.872,.115,.322,.211,.298,.018)
        for i in range(6):
            a.rod('UmberBronze',(-.155,3.61+.034*i,.35),(.155,3.61+.034*i,.35),.008,.73,6)
        for j in range(11):
            _disc(a,'Iron',.108*(j-5),3.998,.313,.011,.015,.82,6)


def _leaf(p,rng,x,y,z,a,length,h,w,m,light):
    # A raised rib makes the leaf read under low light from either side.
    along=(cos(a),sin(a))
    def at(t,width,height):
        return (x+length*t*along[0]-width*along[1],y+length*t*along[1]+width*along[0],z+height)
    root=at(.0,0.,.0)
    mid=at(.32,0.,h*.69)
    tip=at(1.,-.32*w,h*(.36+rng.random()*.62))
    high=at(.69,0.,h)
    for side in (-1,1):
        b=at(.31,w*.78*side,h*.645)
        c=at(.68,w*side,h*.92)
        tint=light*(.85 if side<0 else 1.)
        p.face(m,[root,mid,b][::side],tint)
        p.face(m,[mid,high,c,b][::side],tint)
        p.face(m,[high,tip,c][::side],tint)


def _flower(p,rng,x,y,z,h,colour):
    a=rng.random()*tau
    top=(x+.047*cos(a),y+.047*sin(a),z+h)
    p.rod('GreenRush',(x,y,z),top,.0045,.80,4,end=.59)
    x,y,z=top
    for i in range(6):
        theta=a+i*tau/6
        r=.037 if i%2 else .048
        dx,dy=cos(theta)*r,sin(theta)*r
        rise=rng.uniform(.011,.031)
        p.face('WhiteSilk',[top,(x+.65*dx+.36*dy,y+.65*dy-.36*dx,z+.022),
                            (x+dx,y+dy,z+rise),(x+.65*dx-.36*dy,y+.65*dy+.36*dx,z+.018)],colour)
    p.drum('DullGold',x,y,z,.012,.021,5,1.,top=.008)


def _plants(p):
    # Broad low greens to the east, narrow blue and white flowering
    # clumps to the west. Preserve an unobstructed view down each furrow.
    r=Random(824593)
    for sign in (-1,1):
        for side in (-1,1):
            for row in range(6):
                for col in range(2):
                    x=sign*BED+side*(.383+.34*col)+r.uniform(-.042,.042)
                    y=1.704+row*.379+.082*(col-.5)+r.uniform(-.041,.041)
                    z=.371
                    a=r.random()*tau
                    for i in range(12):
                        u=i/12.
                        high=(.234 if sign<0 else .162)+.095*u
                        _leaf(p,r,x,y,z,a+2.40*i,(.218-.116*u)*r.uniform(.78,1.24),
                              high*r.uniform(.83,1.43),r.uniform(.014,.026) if sign<0 else r.uniform(.041,.068),
                              'VineGreen' if i%3 else 'MossTip',r.uniform(.66,1.))
                    if sign<0 or (row+col)%3==1:
                        flower=(148,146,252) if sign<0 and (row+col)%3 else (248,240,216)
                        for k in range(2 if sign<0 else 1):
                            _flower(p,r,x+.048*k,y-.044*k,z,r.uniform(.396,.595),flower)


def _ribbon(p,line,light=1.,seed=.0):
    """An opaque shallow ribbon, cambered across the stream. Local Y flows."""
    previous=None
    for j,(y,z,w) in enumerate(line):
        row=[]
        for i,u in enumerate((-1.,-.65,-.23,.23,.65,1.)):
            crest=.004*sin(2.51*i+.77*j+seed)
            row.append((u*w,y,z+.007*(1-u*u)+crest))
        if previous:
            for i in range(5):
                tint=light*(.896+.09*cos(j*1.59+i+seed))
                p.face('Water',[previous[i],previous[i+1],row[i+1],row[i]],tint)
        previous=row


def _feed(p):
    # Gravity arcs from the bronze lip into the upper basin. A second broad
    # sheet emerges under the raised board and parts around the splitter.
    for dx in (-.019,.016):
        points=[(dx+.007*sin(i*1.1),-.937+.39*i/8,1.418-.47*(i/8)**2) for i in range(9)]
        for i,(a,b) in enumerate(zip(points,points[1:])):
            p.rod('Water',a,b,.041-i*.002,.95,9)
    p.ring('Water',0.,-.553,.995,.151,.009,21,5,.94)
    p.ring('Pearl',0.,-.560,.998,.093,.005,21,4,.74)
    _ribbon(p,[(-.047,.751,.274),(.041,.751,.274),(.129,.744,.267),(.207,.717,.254),
               (.277,.671,.247),(.329,.616,.226),(.482,.620,.306),
               (.686,.618,.339),(.882,.610,.301),(1.077,.614,.232)])
    for i in range(13):
        x=.196*sin(i*2.31)
        y=.351+.034*cos(i*2.70)
        p.rod('Pearl',(x,y,.623),(x+.014,y+.029,.647+.028*sin(i)),.006,.63,4)


def _branches(p):
    for s in (-1,1):
        f=p.sub(.0,.958,.0,-90.*s)
        _ribbon(f,[(.01+i*.181,.609-.00152*i,.171) for i in range(19)],seed=1.2*s)


def _spills(p):
    for s in (-1,1):
        f=p.sub(s*BED)
        _ribbon(f,[(-.253,.584,.13),(-.067,.583,.126),(.034,.584,.121),
                   (.116,.569,.108),(.193,.508,.097),(.252,.419,.087),
                   (.302,.349,.086),(.312,.321,.082)],seed=s*2.)
        for i in range(7):
            x=.079*sin(i*2.)
            y=.343+.021*cos(i*3.)
            f.rod('Pearl',(x,y,.337),(x-.01,y+.021,.375+.031*sin(i)),.005,.77,4)


def _rills(p):
    for s in (-1,1):
        f=p.sub(s*BED)
        _ribbon(f,[(i*.173,.331+.003*cos(i*1.6),.122) for i in range(14)],seed=s)


def _glints(p):
    for s in (-1,1):
        for j in range(3):
            x=s*BED+.061*sin(1.82*j+s)
            p.ring('Pearl',x,.073*j,.341,.019+.008*j,.002,10,4,.61)


# Each pivot is in the fixed station's frame. Spills and rills start at the
# two mouths, so their local Y extension cannot move the source upstream.
MOTION=(
    ('EastBlade',   (0.,0.,.716), _blade),
    ('EastSpindle', AXLE, _spindle),
    ('EastBoard',   PAD, _board),
    ('EastFeed',    (0.,0.,0.), _feed),
    ('EastBranches',(0.,0.,0.), _branches),
    ('EastSpills',  (0.,1.31,0.), _spills),
    ('EastRills',   (0.,1.50,0.), _rills),
    ('EastGlints',  (0.,1.68,0.), _glints),
)


def fixed(p,q):
    _head(p,q)
    _timbers(p,q)
    _fork(p,q)
    _beds(p,q)


def round_points():
    """Wait at the sluice and inspect each bed from the open south side."""
    route=[(*PAD[:2],STOP),(-5.20,.10,0.),(-5.20,4.95,0.),
           (-BED,4.95,0.),(-BED,4.57,5.6),(-BED,4.95,0.),
           (BED,4.95,0.),(BED,4.57,7.3),(BED,4.95,0.),
           (5.20,4.95,0.),(5.20,-2.80,0.),(0.,-2.80,0.),
           (0.,-2.34,4.1),(0.,-2.80,0.),(-5.20,-2.80,0.),(-5.20,.10,0.)]
    x,y,z=ORIGIN
    return [(x+a,y+b,z,t) for a,b,t in route]


def write_walk():
    # Let the visitor stay a step clear of the worker on the footboard.
    x,y,z=ORIGIN
    phases=(('Footboard',2.),('Handwheel',2.8),('Running',4.),('Drained',9.),('Latched',2.))
    sw.inspection('SluiceWalk',[sw.stop(label,x-2.52,y-.42,z,-12.,24.5,pause,
                                        i==0,label=='Latched')
                                for i,(label,pause) in enumerate(phases)])


def build(world,street):
    """One ordinary garden worker, one fixed proxy and eight movable parts."""
    write_walk()
    p=Frame(sw.Piece('FH_EastWater'),*ORIGIN)
    q=Frame(sw.Piece('FH_EastWaterBody','Proxy'),*ORIGIN)
    fixed(p,q)
    p.mesh.save()
    q.mesh.save()
    greens=Frame(sw.Piece('FH_EastHerbs',df=False,nanite=False))
    _plants(greens)
    greens.mesh.save(False)
    sw.place(greens.mesh.name,ORIGIN,limit=74.)
    for i,(tag,pivot,make) in enumerate(MOTION):
        part=Frame(sw.Piece('FH_'+tag,cast=i<3,df=False,nanite=False))
        make(part)
        part.mesh.save(False)
        sw.place(part.mesh.name,p.pt(*pivot),static=False,style=tag)
    route=round_points()
    model=street.models['Gardener']
    assert world['people'][model]['key']=='Gardener'
    street.visits.add(model,route,facing=0.,sun=True,pace=.938,rest=.284,stride=.102,
                      scale=.997,delay=STOP,clearance=.18)
    street.records.append(dict(ward=WARD,task=TASK,model=model,rig='Gardener',points=route,
                               day=True,torch=False,clearance=.18))
    return dict(anchor=ORIGIN,board=route[0][:3],round=route,parts=[tag for tag,_,_ in MOTION])
