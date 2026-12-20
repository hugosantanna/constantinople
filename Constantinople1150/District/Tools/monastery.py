"""Compose St George in the First Hill cut. The full city is left intact."""
import stonework as sw
from campaign_walk import walk
from monastery_site import point, BEARING, facts
import monastery_craft as craft
import monastery_church as church
import monastery_lane as lane
import monastery_court as court
import monastery_vine as vineyard
import monastery_wine as wine
import monastery_garden as garden
import monastery_wing as wing
import monastery_terraces as terraces
import monastery_vaults as vaults
import monastery_rooms as life
import stable_yard as stable


def views(name,rows,night=False):
    sw.inspection(name,[sw.stop(label,*point(x,y,z),pitch,BEARING+yaw,2.7,True,night)+[fov]
                        for label,x,y,z,yaw,pitch,fov in rows])


def tour(name,path,night=False):
    walk(name,[(f'{name}{i}',*point(*pt)) for i,pt in enumerate(path)],night)


def review():
    views('StableViews',stable.VIEWS)
    views('StableDusk',stable.VIEWS[1:6],True)
    tour('StableWalk',stable.WALK)
    views('LifeOutside',life.OVERVIEW)
    views('LifeNight',life.OVERVIEW[1::2],True)
    views('LifeInside',life.INSIDE)
    views('LifeDusk',life.DUSK,True)
    tour('CellWalk',life.cell_walk())
    tour('MealWalk',life.TABLE_WALK)
    views('GeorgeViews',church.VIEWS)
    views('WingViews',wing.VIEWS)
    views('WingDusk',wing.VIEWS[1:7],True)
    views('VigilViews',(
        ('Latch',-100.65,71.6,0.,-52.,-3.,84.),
        ('Wall',-88.32,59.84,0.,0.,1.,78.),
        ('Gate',-43.93,59.71,0.,2.,1.,88.),
        ('Upper',10.477,40.53,0.,185.,-2.,81.)),True)
    views('GeorgeDusk',church.VIEWS[2:6],True)
    views('AbbeyViews',(
        ('Overlook',-103.,-48.,40.,29.,-22.,77.),
        ('Sea',46.,-24.,19.,155.,-8.,74.),
        ('Baker',-102.,99.,0.,96.,2.,78.),
        ('Steps',-101.,103.,0.,-95.,4.,80.),
        ('Turn',-97.,64.,0.,-26.,6.,83.),
        ('Outside',-47.,59.58,0.,-8.,5.,81.),
        ('Porters',-34.,59.88,0.,-90.,10.,85.),
        ('South',-34.,26.,0.,-41.,12.,83.),
        ('Court',-27.,-5.,0.,12.,25.,77.)))
    views('GardenViews',(
        ('AlongRill',-58.,-10.71,2.10,177.,-9.,88.),
        ('Orchard',-81.9,-15.12,2.10,19.,3.,81.),
        ('Figs',-78.,.04,2.10,-31.,-7.,91.),
        ('Conduit',-45.61,7.351,0.,174.,-4.,69.),
        ('Walk',-34.,54.67,0.,-90.,4.,83.)))
    views('VaultViews',(
        ('Stair',-16.,21.2,0.,90.,-23.,83.),
        ('Lower',-10.,40.31,-7.5,-16.,7.,88.),
        ('CrossVault',0.,37.31,-7.5,-100.,16.,85.),
        ('Pier',-2.55,4.,-6.,-65.,12.,89.),
        ('Door',-2.55,-6.91,-6.,-90.,1.,81.),
        ('Tank',-75.34,8.21,-3.35,-51.,6.,78.)))
    views('HarvestViews',(
        ('Chancel',-23.,3.,0.,196.,15.,69.),
        ('Marble',-34.06,-.26,0.,6.,-13.,74.),
        ('Vines',-57.2,26.19,0.,125.,-9.,75.),
        ('Harvest',-55.,43.55,0.,90.,11.,78.),
        ('Grading',-48.96,49.6,0.,13.,-19.,83.),
        ('Tread',-51.37,50.7,0.,37.,-12.,79.),
        ('Mill',-55.,48.66,0.,105.,8.,89.),
        ('Grip',-58.68,51.26,0.,90.,-5.,78.),
        ('Casks',-63.39,52.02,0.,-124.,-4.,89.)))
    sw.inspection('GeorgeEntry',[
        sw.stop('Forecourt',*point(*church.WALK[0]),8.,BEARING,2.4),
        sw.stop('WestDoor',*point(*church.WALK[1]),5.,BEARING,1.8,False)])
    tour('GeorgeWalk',court.COURT_WALK+church.WALK[1:])
    tour('VintageCycle',vineyard.AISLE+wine.PICK_UP[1:])
    tour('PressWalk',wine.PROCESS)
    tour('CourtEvening',court.COURT_WALK,True)
    tour('GardenTank',vaults.WATER_WALK)
    tour('GardenWalk',garden.GARDEN_WALK)
    tour('SouthRange',wing.WALK)
    tour('AbbeyDescent',wing.ENTRY+vaults.DESCENT[1:]+vaults.LOWER[1:])
    tour('AbbeyLane',[tuple((a+b)*.5 for a,b in zip(u,v)) for u,v in lane.sections()]
         +[(-113.125,112.12,0.),(-102.,112.12,0.)]+[(x,y,0.) for _,x,y in lane.LANE])


def build(world,street):
    craft.register()
    record=facts()
    record.update(terraces=terraces.build(),vaults=vaults.build(),
                  church=church.build(world),lane=lane.build())
    record['court']=court.build()
    record['vines']=vineyard.rows(world)
    record['press']=wine.build()
    record['garden']=garden.build(street)
    record['southWing']=wing.build()
    path=[(*point(x,y,z),wait) for x,y,z,wait in vineyard.PICK]
    street.add('Mangana','harvest','FH_VineCarrier',path+path[-2:0:-1],sun=True,clearance=.41)
    from city_cast import role,FRUIT
    role(street.visits,FRUIT)
    import monastery_people
    record['community']=monastery_people.build(street)
    import monastery_residence as rooms
    import monastery_cells as cells
    import monastery_meal as meal
    import monastery_weave as cloth
    import monastery_brothers as brothers
    cloth.register(world)
    record['cells']=rooms.housing()
    record['table']=rooms.refectory()
    cells.build()
    record['table'].update(meal.build())
    record['brothers']=brothers.add(street)
    record['stable']=stable.build(world)
    review()
    return record
