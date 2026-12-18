"""Repeatable observations for city-review.html. Keep all ground coordinates
in a snapshot so changes to developer walkthroughs do not move the evidence.
The elevated poses are for Blender or the explicit photo camera only.
"""
from stills import dist,line,write
out=dist/'Saved'/'DistrictReview'
ground="""
Passage Front
Terrace Dome
Garden Quarter
Clerks Dome
WalkEast Treasury
Exchange Stalls Wagon
Beyond WestEnd
Headway Start
Square Mese
Ambulatory Stair
Horizon Marmara
Terrace Foot
SideWalk West Narrow BackStreet
Awnings Druggist8Front Silversmith1Front
Work Cloth2Work Druggist8Work
Clerks Water Return
WalkEast Apse
Ambulatory Well
Square Imperial Shaft
Enter WalkUp
Exchange Houses
Clerks Hagia
"""
extra=[
 ('AtriumStreet',-124.,0.,.014,6.,0.),
 ('NorthEnd',-123.,-54.,-.059,0.,-90.),
 ('SouthWall',-20.,59.2,-.06,9.,90.),
 ('NorthApse',58.,-36.,-.043,12.,141.),
 ('EastFoot',62.,-8.,.005,3.,29.),
 ('Carriageway',-192.,134.5,-.46,6.,163.85),
 ('ShopRoofs',-202.,141.,-.46,14.,-102.),
 ('Approach',-141.,119.65,-.46,6.,163.85),
 ('DistantWest',-234.,146.8,-.46,5.,163.85),
 ('Kerb',-124.,2.25,.014,-14.,-94.),
 ('SouthAisles',27.,42.,-.02,29.,-139.),
 ('NarthexAbove',-87.,.15,-.06,23.,0.),
 ('MarketEvening',-171.,128.,-.46,4.,-38.)
]
fly=[
 ('SouthEast',102.,92.,80.,-21.,-137.,55.),
 ('NorthWest',-119.,-112.,94.,-23.,45.,55.),
 ('TowardsAtrium',-6.,152.,76.,-18.,-90.,58.),
 ('Apse',108.,17.,50.,-13.,188.,62.),
 ('Axial',-128.,0.,49.,-12.,0.,55.),
 ('Aisles',-20.,-83.,48.,-16.,82.,54.),
 ('WestPlots',-227.,17.,56.,-27.,-3.,63.),
 ('GreatStreet',-205.,236.,79.,-31.,-97.,74.),
 ('North',-68.,-185.,69.,-24.,95.,72.),
 ('End',-299.,218.,55.,-30.,-49.,70.),
 ('Augustaion',-155.,224.,98.,-31.,-51.,61.),
 ('Overview',211.,233.,186.,-25.,-152.,68.)]
if __name__=='__main__':
    folder=dist/'Checks/61_Doors/Sources'
    if not folder.is_dir():folder=out
    poses=line(folder,ground)
    poses.extend([[name,x,y,z,pitch,yaw,2.67,True,name.endswith('Evening')] for name,x,y,z,pitch,yaw in extra])
    write(out,'Audit',poses)
    write(out,'Plates',[[name,x,y,z,pitch,yaw,2.67,True,False,lens] for name,x,y,z,pitch,yaw,lens in fly])
