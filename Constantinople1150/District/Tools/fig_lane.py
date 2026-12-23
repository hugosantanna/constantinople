"""A secondary lane from the bakehouse. First Hill only."""
import stonework as sw
from fig_plan import BEND,LAND,FOOT,SIDE,DROP,SPURS,CROSS,UPHILL,HOUSES,TREES,ground
from monastery_site import point


def walks():
    def stop(name,xy):
        return name,*xy,ground(*xy)
    through=[('Court'+str(i),*point(*xy)) for i,xy in enumerate(BEND)]
    through.extend([('Lip',*point(LAND,SIDE)),('Foot',*point(FOOT,SIDE,-DROP+.056)),
                    stop('Trees',SPURS[-1][1]),stop('Lower',SPURS[-1][2]),
                    stop('Turn',(261.46,-385.28)),stop('Grapes',(258.29,-384.12)),
                    stop('Under',(257.55,-383.24)),stop('Vine',(257.48,-379.39))])
    through.extend(stop('Cross'+str(i),xy) for i,xy in enumerate(reversed(CROSS[6:])))
    through.extend(stop('Climb'+str(i),xy) for i,xy in enumerate(reversed(UPHILL[:7])))
    # Climb into the fruit loggia, then out to the old terminal lane.
    f=HOUSES[5].frame()
    x,y=f.pt(0.,1.243,0.)[:2]
    loggia=[stop('Well',(240.09,-374.41)),stop('Olives',(240.21,-377.82)),
            stop('Fruit',(243.65,-379.386)),stop('Apron',(245.83,-380.15)),
            stop('Step',(x,y)),('Sill',*f.pt(0.,-.051,0.)),('Worktop',*f.pt(0.,-.98,0.)),
            ('Doorway',*f.pt(0.,.0,0.)),stop('Down',(x,y))]
    loggia.extend(stop('Lane'+str(i),xy) for i,xy in enumerate(reversed(CROSS[:7])))
    return dict(FigWalk=through,CellarWalk=loggia)


def views():
    yield ('FromTheBakery',*point(-103.15,99.94),1.5,145.,76.)
    yield ('ShortCut',*point(-119.67,97.79),-2.,145.,81.)
    yield ('TheHill',*point(-126.42,97.8),-1.,151.,71.)
    for key,x,y,pitch,yaw,fov in (
            ('TheVines',261.71,-387.14,6.,131.,74.),
            ('AtTheTable',257.87,-384.53,-1.6,103.,83.),
            ('TheWell',252.51,-377.46,6.,168.,82.),
            ('TheBay',246.98,-375.92,9.,-98.,75.),
            ('Uphill',239.61,-390.81,8.,104.,84.),
            ('Water',244.08,-377.68,5.,124.,83.),
            ('TheStair',261.31,-389.64,8.,-31.,72.),
            ('CrossLane',220.19,-382.43,3.,-2.,76.)):
        yield (key,x,y,ground(x,y),pitch,yaw,fov)
    # These stops drive a walking pawn. Use the actual flagstone level
    # of the turn, not the terrain or a camera suspended above it.
    from monastery_lane import sections
    a,b=sections()[2]
    yield ('TheTurn',*point(*[(u+v)*.5 for u,v in zip(a,b)]),6.,-150.,77.)


def review():
    from campaign_walk import walk
    for name,route in walks().items():
        walk(name,route)
    for tour,dusk in (('FigViews',False),('FigDusk',True)):
        sw.inspection(tour,[sw.stop(label,x,y,z,pitch,yaw,2.8,True,dusk)+[fov]
                           for label,x,y,z,pitch,yaw,fov in views()])


def build(street):
    import fig_cellars as houses
    import fig_market as market
    from fig_paths import orchard,beds
    from quay_street import keep,kit
    plots=[]
    for i in range(0,len(HOUSES),2):
        parts=kit('FH_FigHouse'+str(i//2))
        for h in HOUSES[i:i+2]:
            plots.append(houses.build(*parts,h))
        keep(*parts)
    parts=kit('FH_FigGarden')
    orchard(*parts)
    beds(*parts)
    keep(*parts)
    parts=kit('FH_FigTrellis')
    market.well(*parts)
    market.vines(*parts)
    keep(*parts)
    review()
    return dict(plots=plots,visits=market.cast(street),trees=len(TREES))
