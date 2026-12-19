"""Four open-air civic studies on the Mese and its southern branch.

Call build after landmark_models.build and before housing. Coordinates in
ForumSquares.json are metres in the church frame. Courses close from their
last point back to their first. The loop and each stall position are checked
for clearance. They are animation guides for scenery, not a navigable level.
"""
from math import cos, radians, sin, tau

from forum_squares_site import Square
from forum_squares_paving import court, octagon, roundel
from forum_squares_masonry import arcade, collar, exedra, portico, remnant
from forum_squares_trade import market, planting, rail, trough
from stonework import OUT, emit, inspection


def constantine():
    q = Square('constantine',-29.,'Constantine')
    roundel(q)
    for side in (-1,1):
        for i in range(-9,10):
            a = i*6.64+90*side
            p = q.stone.sub(a=a).sub(48.14,0,a=90.)
            portico(q,p,f'bay{side:+d}_{i:+d}',i+side)
        for i in range(-10,11):
            a = i*6.64+90*side
            collar(q,q.stone.sub(a=a).sub(43.55,0,a=90.),f'collar{side:+d}_{i:+d}',i)
    for i,a in enumerate((-132,-121,-111,-62,-52,62,73,116,127)):
        market(q,36.2*cos(radians(a)),36.2*sin(radians(a)),a+90,
               'linen'+str(i),[2,1,3,0,4,1,0,2,4][i],.018)
    for i,a in enumerate((-88.,92.)):
        p = q.stone.sub(a=a).sub(35.62,0,.018,a=90.)
        exedra(q,p,'curve'+str(i))
    for n,r in enumerate((19.81,27.21)):
        q.course('circle'+str(n),[(r*cos(i*tau/32),r*sin(i*tau/32))
                                   for i in range(32)],2.68,z=.018)
    q.view('ForumRing',(68.,-22.,59.),(0.,0.,5.8),81.)
    q.view('RingSteps',(26.,-11.,1.87),(0.,-8.,5.4),82.)
    q.view('UnderPortico',(-2.6,-46.,1.91),(-6.,-32.,2.5),83.)
    return q


def theodosius():
    q = Square('theodosius',-22.5,'Taurus')
    court(q,octagon(-84.,-52.,84.,52.,7.))
    remnant(q,q.stone.sub(-77.,-30.2),'westSouth',(4.75,5.86,2.41,1.49))
    remnant(q,q.stone.sub(-76.,36.6),'westNorth',(1.18,1.69,3.52,1.72))
    arcade(q,q.stone.sub(-33.,-44.7),'traders',[.12,.74,1.,1.,1.,1.,.17,.32,1.,1.])
    arcade(q,q.stone.sub(32.,-44.7),'lintels',[1.,1.,1.,.17,.29,.64,1.,1.,1.,1.,1.,.36,1.],
           'EarthGreen')
    arcade(q,q.stone.sub(-39.,44.1,a=180.),'steps',[.25,1.,1.,1.,.65,.117,.53])
    arcade(q,q.stone.sub(28.,44.3,a=180.),'merchants',[.29,.74,1.,1.,1.,1.,1.,.34,.89,.13],
           'EarthGreen')
    arcade(q,q.stone.sub(78.6,-30.9,a=90.),'sideReturn',[.32,1.,1.,.16])
    arcade(q,q.stone.sub(78.6,29.5,a=90.),'sideBays',[.176,1.,1.,1.,.74])
    for i,(x,y,a) in enumerate([(-58,-32,0),(-19,36,180),(-6,-37.7,0),(68,38,180),(67.3,-29.33,0)]):
        planting(q,x,y,a,'shade'+str(i),i in (0,2,3))
    for i,x in enumerate((-18,-11,-4,8,15,22,47,54,61)):
        market(q,x,-31.+1.1*sin(i),-4.+i%3*3.,'north'+str(i),(i+2)%5)
    for i,x in enumerate((-12,-5,2,29,36,43,54)):
        market(q,x,29.+1.31*cos(i),179.+i%3*2.,'south'+str(i),i%4)
    trough(q,q.stone.sub(70.,21.,a=92.),'trough')
    exedra(q,q.stone.sub(-4.,-44.7),'rest')
    exedra(q,q.stone.sub(-2.77,43.12,a=180.),'stones')
    rail(q,q.stone.sub(14.,28.5,a=182.),'hitch')
    rail(q,q.stone.sub(35.,-33.,a=-1.),'tethers')
    q.course('column',[(-70.,-12.),(-61.,-17.),(-45.,-17.),(-35.,-11.),
                      (-35.,15.),(-40.,22.),(-62.,22.),(-71.,17.)],3.1)
    q.course('markets',[(-24.,-9.),(-15.,-19.),(51.,-22.),(65.,-18.),(72.,-7.),
                        (60.,16.),(43.,20.),(-8.,20.),(-24.,12.)],3.2)
    q.course('pavement',[(-11.,-3.),(-5.,-10.),(35.,-11.),(48.,-8.),(52.,1.),
                         (44.,10.),(9.,12.),(-6.,7.)],2.4)
    q.view('Taurus',(93.,54.,79.),(-11.,0.,6.6),81.)
    q.view('BrokenGate',(-64.,-21.,1.9),(-74.,-30.,3.03),78.)
    q.view('TaurusMarket',(32.,-22.,1.84),(9.,-31.,2.13),80.)
    return q


def bous():
    # The turning branch defines this smaller work court. The independent
    # stream reservation eats into the low valley on its western side.
    q = Square('bous',-50.)
    court(q,octagon(-31.,-25.,41.,24.,8.))
    arcade(q,q.stone.sub(-4.,-19.78),'workshop',[.193,1.,1.,1.,1.,.377],'EarthGreen')
    planting(q,-21.,-18.3,2.,'orchard')
    planting(q,32.,-17.5,11.,'pair',True)
    planting(q,19.,19.,178.,'fig')
    exedra(q,q.stone.sub(-12.,19.8,a=180.),'bank',5)
    trough(q,q.stone.sub(31.,15.7,a=174.),'watering')
    for i,(x,y) in enumerate([(-21.,16.),(-3.,16.6),(3.,17.4),(9.,17.),(13.,-18.),(20.,-17.)]):
        market(q,x,y,(180. if y>0 else 0.)-6.+i*1.7,'shelter'+str(i),i%5)
    q.course('valley',[(-23.,-3.),(-18.,-9.),(20.,-10.),(32.,-6.),(35.,.7),
                       (27.,8.6),(-9.,10.),(-22.,5.)],2.2)
    q.course('exchange',[(-10.,-3.),(12.,-4.),(18.,-.5),(13.,4.),(-4.,4.),(-12.,2.)],2.)
    q.view('BousCourt',(46.,28.,41.),(3.,0.,2.),81.)
    q.view('ValleyTrade',(21.,7.,1.88),(2.,15.,1.77),76.)
    return q


def arcadius():
    q = Square('arcadius',-50.5,'Arcadius')
    court(q,octagon(-47.,-39.,47.,39.,9.))
    arcade(q,q.stone.sub(-21.,-32.6),'shelter',[.334,.914,1.,1.,1.,1.,.35,.117])
    arcade(q,q.stone.sub(17.,32.1,a=180.),'stumps',[.134,.79,1.,1.,1.,.366,.184])
    exedra(q,q.stone.sub(20.,-30.),'curve',9)
    exedra(q,q.stone.sub(-16.,32.3,a=180.),'wall')
    for i,(x,y) in enumerate([(-38.,-19.),(4.,-29.),(37.,-22.),(-30.,31.),(38.,24.)]):
        planting(q,x,y,7.*i,'grove'+str(i),i in (1,2,3))
    for i,(x,y,a) in enumerate([(-21.,-22.,-3.),(-12.,-22.,1.),(24.,22.,178.),(31.,23.,189.)]):
        market(q,x,y,a,'bench'+str(i),[2,1,0,2][i])
    trough(q,q.stone.sub(-3.,31.,a=181.),'basin')
    q.course('shaft',[(-18.,-8.),(-11.,-15.),(10.,-17.),(19.,-9.),(20.,9.),
                      (11.,17.),(-12.,17.),(-19.,11.)],2.41)
    q.course('approach',[(27.,-9.),(35.,-13.),(41.,-8.),(42.,8.),
                         (34.,14.),(28.,11.)],2.11)
    q.view('ArcadiusHill',(59.,39.,52.),(-4.,0.,8.),82.)
    q.view('Xerolophos',(-31.,-11.,1.96),(-12.,-17.,2.83),79.)
    return q


def build():
    results = []
    views = []
    for make in (constantine,theodosius,bous,arcadius):
        q = make()
        results.append(q.save())
        views.extend(q.views)
    inspection('ForumFlight',views)
    emit(OUT/'ForumSquares.json',dict(frame='church',units='m',collision=False,squares=results))
