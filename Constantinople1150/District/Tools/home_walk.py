"""Track an unbroken trip from bed to the vault door and back to the loft."""
import stonework as sw
from campaign_walk import walk
from monastery_site import point
from monastery_lane import LANE
from monastery_wing import ENTRY
from monastery_vaults import DESCENT, LOWER
from mangana_home import START, FLOOR, STEPS, UP, DOOR, FOOT, LANDING, STAIR_Y


def interior():
    return [('Loft',*START),('Runner',-3.413,-.496,UP),
            ('Landing',-3.413,STAIR_Y,UP),('Head',LANDING,STAIR_Y,UP),
            ('Foot',FOOT,STAIR_Y,0.),('Turn',3.254,STAIR_Y,0.),
            ('Shop',3.254,.024,0.),('Company',DOOR,1.271,0.),
            ('Door',DOOR,3.24,.014),*[(f'Step{i}',DOOR,y,z) for i,(y,z) in enumerate(STEPS)]]


def journey(p):
    route=[(key,*p.pt(x,y,z)) for key,x,y,z in interior()]
    route.append(('Apron',*p.pt(DOOR,5.417,-FLOOR)))
    route.extend((key,*point(x,y)) for key,x,y in LANE)
    for label,x,y in (('Vintners',-34.,49.),('EastWalk',-34.,17.4)):
        route.append((label,*point(x,y)))
    # Share the turn and porch with AbbeyDescent. The diagonal to the
    # top step would clip the west jamb of the new south wing.
    assert ENTRY[-1] == DESCENT[0]
    route.extend((key,*point(*xyz)) for key,xyz in
                 zip(('Orchard','Stair','Porch'),ENTRY[:-1],strict=True))
    route.extend((f'Flight{i}',*point(*xyz)) for i,xyz in enumerate(DESCENT))
    route.extend((f'Vault{i}',*point(*xyz)) for i,xyz in enumerate(LOWER[1:]))
    return route+[(f'Back{key}',*pos) for key,*pos in route[-2::-1]]


def checks(p):
    route=journey(p)
    walk('HomeWalk',route)
    walk('HomeDusk',route,True)
    views=[]
    for name,x,y,z,yaw,pitch,fov,night in (
            ('Start',*START,157.,-7.,83,False),
            ('Room',-2.848,-.106,UP,17.,-9.,80,False),
            ('Bed',.095,.148,UP,28.,-12.,69,False),
            ('Flight',-3.451,STAIR_Y,UP,5.,-29.,88,False),
            ('Stairs',3.629,-1.916,0.,178.,22.,91,False),
            ('Bakery',2.949,1.833,0.,194.,-8.,86,False),
            ('Counter',1.694,2.369,0.,221.,-9.,67,False),
            ('Oven',-1.238,1.922,0.,215.,-18.,77,False),
            ('Exchange',1.831,.672,0.,180.,-11.,59,False),
            ('Street',5.64,10.514,None,245.,11.,80,False),
            ('Open',2.23,6.286,None,264.,5.,82,False),
            ('Evening',.27,8.77,None,280.,6.,79,True),
            ('ByFire',2.917,2.062,0.,200.,-11.,78,True),
            ('Rest',-2.748,-.264,UP,19.,-10.,83,True)):
        a,b,c=p.pt(x,y,z or 0.)
        if z is None:
            c=p.pt(x,y,-FLOOR)[2]
        views.append(sw.stop(name,a,b,c,pitch,p.a+yaw,2.7,True,night)+[fov])
    sw.inspection('HomeViews',views)
    sw.inspection('HomeShoulder',[v for v in views if v[0] in ('Start','Flight','Bakery','Street','Rest')])
