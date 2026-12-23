"""Maintenance along the sea wall. Invented work sites adjoining the quay.

A narrow paved lane runs through all three shops. Keep every piece of
equipment between the wall and the pair of inset stripes that mark the
through road. See the First Hill plans in EastShore.md.
"""
from math import pi,sin,cos,tau
from boukoleon_supplies import box,table,shade,coil,cask,sheet,bale
from east_seawall import Reach, YARD, HIT, STONE, CAP, OAK
from palace_mason import lantern
import marmara_site as site

CEDAR='TideCedar'
ROPE='Hawser01'
TAR='OakTar'
IRON='DullIron'


def scaffold(p,q):
    """Repairs to the outer skin of the bastion, without blocking the steps."""
    for x in (-4.16,-1.387,1.387,4.16):
        for y in (-.978,.978):
            h=5.37+p.rng.uniform(.051,.253)
            p.drum(TAR,x,y,-.123,.102,h,10,c=.812)
            q.drum(HIT,x,y,-.05,.106,h,8)
            p.box(STONE,x,y,.0,.386,.367,.247,.027,c=.757,chip=.73)
            for z in (2.33,4.664):
                p.drum(ROPE,x,y,z-.086,.117,.177,12,c=.84)
                p.ring(ROPE,x,y,z,.123,.026,12,6,c=.816)
        for z in (2.27,4.603):
            p.box(CEDAR,x,0,z-.137,.168,2.551,.169,.013,c=.761,grain=2)
    for z in (2.27,4.603):
        for y in (-.978,.978):
            p.rod(OAK,(-4.479,y,z),(4.477,y,z),.097,c=.758,n=9)
        for j in range(8):
            if j<3 and z>3:continue
            p.box(CEDAR,(j%3)*.057,(j-3.5)*.258,z+.068,8.741-j%4*.073,.254,
                  .092,.009,c=.781+.042*(j%3),grain=1)
        q.box(HIT,0,0,z-.078,8.701,2.229,.242)
        p.rod(TAR,(-4.29,-1.013,z-1.654),(-1.284,-1.013,z-.133),.072,n=9)
        p.rod(TAR,(1.256,-1.013,z-.133),(4.299,-1.013,z-1.637),.072,n=9)
    for x in (-2.746,2.746):
        q.box(HIT,x,-.982,.567,2.847,.213,1.764)
    for y in (-1.017,1.017):
        p.rod(OAK,(-4.291,y,5.281),(4.292,y,5.281),.064,n=9)
    # The line passes over a sheave. A dressed block waits in its sling.
    p.box(TAR,1.387,-.737,5.214,.181,4.018,.223,.011,c=.841,grain=2)
    p.beam(TAR,(1.387,-1.04,3.815),(1.387,-2.396,5.246),.152,c=.814)
    p.rod(IRON,(1.246,-2.426,5.137),(1.526,-2.426,5.137),.133,n=16)
    for y in (-2.578,-2.275):
        p.rod(ROPE,(1.385,y,5.126),(1.385,y,1.402),.022,n=8)
    p.box(STONE,1.389,-2.411,.313,1.343,.732,.644,.046,c=.861,chip=.943)
    for x in (.967,1.809):
        for s in (-1,1):
            b=(x,-2.411+s*.393,.312)
            p.rod(ROPE,(1.385,-2.423,1.406),b,.023,n=7)
        p.rod(ROPE,(x,-2.804,.313),(x,-2.018,.313),.024,n=7)
    q.box(HIT,1.389,-2.419,.033,1.353,.803,1.372)
    coil(p,-3.63,-1.616,.016,.391,3,67.)
    for i in range(3):
        p.box(STONE,-2.932,-.167,2.425+i*.194,.631,.581,.186,.021,c=.92,chip=.714)
    for x in (-2.933,-2.145):
        p.box(CEDAR,x,0.,.121,.171,1.628,.158,.008,c=.688)
    p.box(STONE,-2.527,0.,.274,1.289,.871,.386,.04,c=.825,chip=.88)
    q.box(HIT,-2.527,0.,0.,1.306,1.634,.678)


def spinner(p,q):
    """Three strand rests, long untwisted fibres and a wooden winding reel."""
    for x in (-9.29,-.106,9.29):
        for s in (-1,1):
            p.beam(CEDAR,(x,s*.537,.018),(x,s*.072,1.245),.086,c=.8)
        p.box(TAR,x,0.,1.162,.163,1.09,.149,.009,c=.81)
        p.box(CEDAR,x,0.,.0,.239,1.24,.093,.01,c=.829)
        for j in (-1,0,1):
            p.drum(OAK,x,j*.302,1.277,.048,.232,9,c=.922)
    q.box(HIT,0.,0.,-.03,18.871,1.121,1.507)
    for j in (-1,0,1):
        for x0,x1 in ((-9.29,-.106),(-.106,9.29)):
            def guide(i):
                f=i/11.
                return x0+(x1-x0)*f,j*.302+.078,1.385-(.111+j*.031)*sin(pi*f)
            for i in range(11):
                p.rod(ROPE,guide(i),guide(i+1),.017,n=6)
    for s in (-1,1):
        x=10.64+s*.49
        p.box(CEDAR,x,0.,0.,.136,1.061,.144,.009,c=.748)
        p.box(CEDAR,x,0.,0.,.161,.203,1.058,.008,c=.81,grain=3)
        for i in range(16):
            def tip(n,r=.52):
                return x-.17*s,r*cos(tau*n/16),.952+r*sin(tau*n/16)
            p.beam(OAK,tip(i),tip(i+1),.052,c=.809)
            if not i%4:p.beam(CEDAR,tip(i),tip(i,0.),.044,c=.84)
    p.rod(TAR,(9.831,0.,.953),(11.504,0.,.953),.084,n=10)
    p.rod(ROPE,(10.351,0.,.953),(10.942,0.,.953),.342,n=18,c=.768)
    q.box(HIT,10.633,0.,0.,1.331,1.081,1.478)
    coil(p,9.691,-.907,.009,.283,4,136.)


def canopy(p,q):
    """Sun-faded sail flaked out on the wall side of a rigging loft."""
    for x in (-6.12,-2.04,2.04,6.12):
        for s in (-1,1):
            y=s*1.91
            h=3.426+s*.379
            p.box(TAR,x,y,0.,.163,.173,h,.011,c=.781,grain=3)
            q.box(HIT,x,y,.019,.176,.182,h)
            p.box(STONE,x,y,0.,.338,.369,.319,.02,c=.794)
            for a in (.33,h-.51,h-.27):
                p.box(IRON,x,y,a,.189,.198,.071,.006,c=.823)
        p.beam(CEDAR,(x,-2.183,2.831),(x,2.199,3.696),.151,c=.796)
    for j in (-1,1):
        p.box(TAR,0.,j*1.913,3.234+j*.38,12.876,.173,.142,.011,grain=1,c=.848)
    def cloth(x,y):
        return (x-18)*.353,(y-5)*.448,3.467+(y-5)*.087-.281*sin(pi*y/10.)+cos(x*pi*.5)*.064
    for x in range(36):
        mat='Indigo' if x in (0,2,11,12,23,24,33,35) else 'OiledCloth'
        for y in range(10):
            pts=[cloth(a,b) for a,b in ((x,y),(x+1,y),(x+1,y+1),(x,y+1))]
            sheet(p,mat,pts,.851,[(0,0),(.35,0),(.35,.46),(0,.46)])
        a,b=cloth(x,0),cloth(x+1,0)
        sheet(p,mat,[a,b,(b[0],b[1],b[2]-.196),(a[0],a[1],a[2]-.196)],.761)
    table(p,q,0.,.054,3.253,1.137,.859)
    for x in (-.967,.016,1.038):
        p.rod('OiledCloth',(x,-.243,1.007),(x,.562,1.007),.144,n=14,c=.944)
        for j in (-1,1):
            p.rod('ReefBand',(x,j*.24,1.007),(x,j*.24+.064,1.007),.151,n=14,c=.83)
    for j in range(3):
        bale(p,q,-4.447+j*.926,.556,k=j+1)
    box(p,q,3.779,1.03,w=1.22,h=.795)
    box(p,q,5.112,1.03,w=1.274,h=.622)
    coil(p,3.828,1.042,.804,.264,3,90.)
    lantern(p,-2.04,-1.077,3.034,.428,.642,power=93,reach=435)


def along(p,q,x,y,craft):
    craft(p.sub(x,y),q.sub(x,y))


def fittings(p,q,key):
    """Two very different neighbours at the ends of the formal landing."""
    if key==(0,0):
        along(p,q,9.38,-3.847,scaffold)
        for j in range(3):
            x=15.518+j*1.63
            p.box(STONE,x,-3.08,0.,1.49,1.158,.657,.048,c=.768+.045*j,chip=.913)
            q.box(HIT,x,-3.08,-.012,1.507,1.177,.668)
        coil(p,34.18,-6.228,.006,.359,4,156.)
    if key==(1,0):
        # A sheltered workbench, sailcloth, stores under inspection.
        along(p,q,48.5,-4.717,canopy)
        for j in range(4):
            cask(p,p,q,34.383+j*.799,-3.232,1.112-.056*(j%3),j==2)
        table(p,q,58.783,-3.073,3.47,d=.883)
        for i in range(7):
            x=57.57+i*.393
            p.drum(OAK,x,-3.164,.811,.107,.218,10,c=.729)
            p.drum(ROPE,x,-3.164,.912,.098,.158+.011*(i%3),12,c=.799)
        coil(p,59.972,-2.918,.82,.19,3,13.)
        box(p,q,38.927,-3.282,w=1.426,h=.677)
    if key==(1,1):
        along(p,q,29.8,-4.032,spinner)
        shade(p.sub(11.618,-2.252,a=180.),q.sub(11.618,-2.252,a=180.),'WardMarmaraCloth')
        table(p,q,11.653,-3.944,3.209,d=.784)
        coil(p,10.88,-3.89,.822,.363,4,27.)
        coil(p,12.418,-3.845,.822,.292,4,43.)
        for i in range(6):
            bale(p,q,53.917+(i%3)*1.011,-3.164-i//3*.977,k=i)
        cask(p,p,q,52.865,-3.338,1.132,True)
        cask(p,p,q,56.901,-3.684,.936,False)
    if key==(1,2):
        along(p,q,14.311,-4.747,canopy)
        for j in range(4):box(p,q,54.1+j*1.176,-3.453,h=.533+j*.064)
        for j in range(2):bale(p,q,55.076+j*1.078,-3.489,.662+.062*j,k=3-j)
    if key==(1,3):
        along(p,q,39.82,-3.714,scaffold)
        for k in range(11):
            p.box(CEDAR,31.+k*.057,-3.172,k*.085,4.899,.659,.083,.01,
                  c=.762+.129*(k%2),grain=1)
        q.box(HIT,31.314,-3.172,0.,5.617,.692,.925)


def build(world):
    with site.station('WallRepairs') as (p,q):
        for i,n in enumerate((1,4)):
            for j in range(n):
                a=Reach(i,j)
                fittings(p.sub(*a.a,YARD,a.angle),q.sub(*a.a,YARD,a.angle),a.key)
    return dict(ropewalk=Reach(1,1).at(29.8,-4.032,YARD),frames=2,lofts=2)


def walks():
    w,a,b,c,d=(Reach(*k) for k in ((0,0),(1,0),(1,1),(1,2),(1,3)))
    return {
        'MasonApproach':[site.world(-118.456,5.28,YARD),w.at(42.,-7.46,YARD),
                         w.at(18.2,-7.46,YARD),w.at(9.4,-7.46,YARD),w.at(9.4,-5.13,YARD)],
        'SailLoft':[a.at(11.367,-8.083,YARD),a.at(32.15,-8.083,YARD),a.at(48.5,-8.083,YARD),
                    a.at(48.5,-5.874,YARD),a.at(48.5,-7.832,YARD),a.at(59.383,-7.832,YARD),
                    a.at(59.383,-4.687,YARD)],
        'Ropewalk':[a.at(59.383,-7.832,YARD),a.at(a.size-2.326,-7.53,YARD),
                    b.at(2.343,-7.53,YARD),b.at(12.351,-7.53,YARD),b.at(17.228,-5.472,YARD),
                    b.at(28.474,-5.472,YARD),b.at(42.124,-5.472,YARD),b.at(52.74,-8.689,YARD),
                    b.at(65.61,-8.689,YARD),c.at(2.601,-8.563,YARD),c.at(18.718,-8.563,YARD),
                    c.at(39.13,-8.563,YARD),c.at(49.79,-8.563,YARD),c.at(49.79,-3.843,YARD)],
        'ReturnToScaffold':[c.at(50.35,-8.489,YARD),c.at(62.783,-8.464,YARD),
                            d.at(2.89,-8.454,YARD),d.at(29.331,-8.454,YARD),
                            d.at(39.82,-8.454,YARD),d.at(39.82,-5.429,YARD)]
    }


def programme(post,go):
    ward='Seawall workshops'
    w,a,b,c,d=(Reach(*k) for k in ((0,0),(1,0),(1,1),(1,2),(1,3)))
    def at(segment,x,y):return segment.at(x,y,YARD)
    def hand(segment,x,y,task,rig,yaw=90.,**kw):
        post(ward,task,rig,*at(segment,x,y),site.ANGLE+segment.angle+yaw,**kw)
    def carry(segment,pts,task,rig,**kw):
        go(ward,task,rig,[at(segment,x,y) for x,y in pts],**kw)
    hand(w,16.62,-4.39,'dress a replacement coping','Latomos',work=True)
    hand(w,7.21,-6.144,'price the hoist repair','CrewSurveyor')
    carry(w,[(14.9,-5.862),(15.91,-6.248),(29.85,-6.243)],'bring wedges to the sea wall','CrewSetter')
    hand(a,45.196,-5.275,'inspect the new sails','Dyer',24.)
    hand(a,51.861,-4.971,'count cloth for the guard boats','Clerk',144.,talk=True)
    hand(a,50.644,-4.139,'discuss a loose seam','Spinner',-34.)
    hand(a,58.219,-4.184,'weigh the rigging cord','Steward')
    carry(a,[(36.61,-5.08),(39.882,-6.121),(41.041,-6.79)],'carry oil to the loft','BalePorter')
    carry(a,[(17.18,-10.554),(40.65,-10.554),(58.51,-10.554)],'close the sail loft','Wayfarer',lamp=True)
    hand(b,11.958,-4.94,'measure a new hawser','DockCooper',work=True)
    hand(b,41.722,-3.121,'tend the reel','CrewSetter',-144.)
    hand(b,19.714,-3.874,'hold the running ends','Spinner',-6.)
    carry(b,[(46.378,-4.86),(51.477,-4.81),(56.153,-5.26)],'stack the hemp bales','BalePorter')
    carry(b,[(55.89,-10.421),(28.883,-10.422),(13.289,-10.418)],'patrol the rope yard','GardenGuard',watch=True)
    hand(c,11.117,-5.241,'write a sail receipt','CourierClerk',13.)
    carry(c,[(19.994,-10.109),(33.513,-10.232),(47.692,-10.219)],'take sailcloth towards the port','BalePorter')
    hand(d,42.551,-5.909,'inspect a stone sling','CrewForeman',122.)
    carry(d,[(30.006,-5.258),(33.658,-6.389),(35.323,-7.282)],'choose timber for the staging','CrewSurveyor')


def framed(index,origin,focus,fov):
    a=Reach(*index)
    return a.at(*origin),a.at(*focus),fov


CAMERAS={
    'WesternHoist':framed((0,0),(14.379,-9.924,5.114),(9.698,-3.972,6.155),87),
    'RiggingLoft':framed((1,0),(39.718,-8.503,5.161),(49.224,-4.726,4.964),77),
    'RiggingBench':framed((1,0),(47.073,-6.464,5.038),(48.968,-4.649,4.728),76),
    'Ropemaker':framed((1,1),(43.151,-6.48,5.022),(38.021,-3.591,4.612),68),
    'StoneYard':framed((1,3),(34.177,-9.685,5.128),(40.211,-4.344,6.004),78)
}
