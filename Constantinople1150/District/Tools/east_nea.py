"""Nea Ekklesia on the eastern garden terrace. See Docs/EastNea.md.

The pin is the middle of the naos. Local X is geographic east, local Y
south. All four neighbourhood landings meet the same absolute elevation.
"""
from math import hypot, atan2, degrees
from palace_mason import pair

from east_nea_order import PIN, AZIMUTH, GRADE, location
import east_nea_church as church
import east_nea_roofs as roofs
import east_nea_court as court
import east_nea_water as water
import east_nea_sanctuary as sanctuary
import east_nea_images as images
from east_nea_porticoes import FIRST, LAST, LEVEL, STAIR


GATES=((127.,514.),(166.,473.),(199.,492.),(157.,546.))


def _edge(p,q,start,end,gate):
    """Wall and coping just inside a district edge. Local +Y is inward."""
    dx,dy=end[0]-start[0],end[1]-start[1]
    width=hypot(dx,dy)
    yaw=degrees(atan2(dy,dx))
    f=p.sub(*start,a=yaw)
    c=q.sub(*start,a=yaw)
    xg=hypot(gate[0]-start[0],gate[1]-start[1])
    # Blind relieving arches articulate the stone revetment below the walk.
    # The ground rises at the north-west corner. No opening onto the drop.
    count=round(width/5.96)
    bay=(width-1.04)/count
    for i in range(count):
        x=.52+(i+.5)*bay
        r=bay*.375
        f.box('PalatineBlock',x,.387,-12.5,bay-.008,.404,12.263,c=.778)
        f.arch('PalatineVein',x,.184,-3.457,r,.163,.218,n=14,c=.845)
        f.arch('OldBrick',x,.134,-3.457,r+.222,.162,.241,n=14,c=.829)
        f.box('Limestone',x,.195,-3.609,2*r,.121,.161,c=.757)
        for s in (-1,1):
            f.box('PalatineBond',x+s*(r+.197),.229,-12.49,.409,.382,9.036,c=.852)
            f.box('PalatineVein',x+s*(r+.191),.193,-3.572,.582,.358,.201,.015,c=.858)
    for x in (.332,width-.332):
        f.box('PalatineBond',x,.351,-12.503,.647,.661,12.257,c=.841)
    f.box('PalatineVein',width*.5,.175,-.524,width-.042,.336,.276,.019,c=.872)
    for left,right in ((.011,xg-2.826),(xg+2.826,width-.011)):
        mid=(left+right)*.5
        span=right-left
        f.box('PalatineBlock',mid,.291,-.015,span,.529,.319,.023,c=.881)
        f.box('PalatineVine',mid,.287,.288,span,.381,.358,c=.894,
              offset=(-left/1.44,(GRADE+.646)/.36))
        f.box('PalatineVein',mid,.287,.633,span,.496,.088,.014,c=.825)
        f.box('PalatineVein',mid,.277,1.073,span,.48,.137,.023,c=.927)
        c.box('Collision',mid,.282,-.047,span,.56,1.241)
        n=round(span/1.774)
        for j in range(n):
            x=left+(j+.5)*span/n
            f.box('Verde',x,.287,.692,.149,.292,.404,.011,c=.842)
            f.box('Giallo',x,.287,1.017,.206,.342,.06,.008,c=.906)
            for s in (-1,1):
                f.beam('PalatineVein',(x,.294,1.094),(x+s*.756,.294,.697),
                       .119,.111,c=.877)
        post=right-.28 if left<1. else left+.28
        f.box('PalatineBlock',post,.294,-.014,.556,.572,1.273,.024,c=.951)
        f.box('Verde',post,.294,1.207,.531,.531,.159,.014,c=.928)
        f.box('PalatineVein',post,.298,1.339,.565,.559,.127,.021,c=.906)


def _terrace():
    with pair('EastNeaTerrace',GRADE) as (p,q):
        p.slab('PaleFlags',163.,509.5,0.,72.,73.,.267,c=.922)
        p.slab('PalatineBond',163.,509.5,-.23,70.98,71.98,12.27,c=.806)
        q.slab('Collision',163.,509.5,0.,72.,73.,12.5)
        corners=((127.,546.),(127.,473.),(199.,473.),(199.,546.))
        for i in range(4):
            _edge(p,q,corners[i],corners[(i+1)%4],GATES[i])


def build(world):
    _terrace()
    images.register()
    church.structure()
    roofs.build()
    sanctuary.build()
    court.build()
    water.build()
    return dict(centre=(*PIN,GRADE),yaw=AZIMUTH,gateWidth=5.652,
                gates=[(*g,GRADE) for g in GATES],domes=5,
                axis=[location(x,0.) for x in (-30.,-25.,-19.3,-13.,-9.22,0.,3.)],
                fountains=[location(-19.3,y,.72) for y in (-5.,5.)],
                garden=location(18.,0.),screen=location(4.78,0.,.268))



def walks():
    """Paths in absolute metres. Each landing meets an open perimeter walk."""
    def lane(*points):
        return [(*point,GRADE) for point in points]

    def nave(*points):
        return [location(*point) for point in points]

    # Start three centimetres inside the shared edge. The district checks
    # also include these four joins from the adjacent landings.
    west,north,east,south=((x+dx,y+dy) for (x,y),(dx,dy) in zip(
        GATES,((.03,0.),(0.,.03),(-.03,0.),(0.,-.03))))
    return dict(
        NeaWest=lane(west,(133.1,514.),(135.4,522.77))+nave(
            (-30.,0.),(-24.,0.),(-19.3,0.),(-15.134,0.),(-10.,0.),(0.,0.),(2.67,0.)),
        NeaNorth=lane(north,(166.,476.55),(166.,479.21)),
        NeaEast=lane(east,(194.6,492.),(188.98,498.8))+nave((23.65,0.),(15.79,0.)),
        NeaSouth=lane(south,(157.,542.5)),
        NeaPerimeter=lane((130.56,476.55),(195.79,476.55),(195.79,542.5),
                          (130.56,542.5),(130.56,476.55)),
        NeaOrchard=lane((130.56,491.03),(145.45,491.03),(166.,491.03),(166.,476.55)),
        NeaCrossing=nave((0.,-14.76),(0.,-11.54),(0.,0.),(0.,11.52),(0.,16.52)),
        # Stop short of the attendant's station beside the raised pavement.
        NeaBema=nave((0.,0.),(3.55,0.),(3.84,0.,.134),(4.211,0.,.268),(5.045,0.,.268)),
        # Approach the north candle stand beside the attendant. The centre
        # of this bay is the daytime candle-tending post.
        NeaNorthAisle=nave((-14.,-6.84),(8.12,-7.78)),
        NeaSouthAisle=nave((-14.,6.84),(8.12,6.84)),
        NeaSaints=nave((-24.,-11.54),(18.,-11.54)),
        NeaLowerPortico=nave((-24.,11.42),(-14.45,11.42),(-13.4,10.716),
                             (-12.12,10.426),(-1.4,10.426),(0.,11.52),(18.,11.6)),
        NeaSeaGallery=nave((-15.2,11.45),(-13.53,STAIR),(FIRST,STAIR),(LAST,STAIR,LEVEL),
                           (-1.52,STAIR,LEVEL),(-1.33,11.62,LEVEL),(18.,11.62,LEVEL)),
        NeaUpperPortico=nave((-1.52,STAIR,LEVEL),(-1.85,10.319,LEVEL),(-12.1,10.319,LEVEL),
                             (-13.77,10.716,LEVEL),(-14.51,11.42,LEVEL),(-24.3,11.42,LEVEL)),
        NeaGarden=nave((12.01,-11.54),(12.01,-7.4),(13.28,-5.36),(13.28,5.36),
                       (12.01,7.4),(12.01,11.5)),
        NeaFigWalk=nave((22.61,-11.54),(22.61,0.),(22.61,11.5)))
