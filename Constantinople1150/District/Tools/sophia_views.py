"""Repeatable inspections of the church envelope, in metres.

The camera positions are the optical centres used for the mesh comparisons.
The two portals remain closed, with an uninterrupted walk between them.
"""
from stonework import inspection, stop


def inspections():
    # The test must actually arrive by the guide shortcut before walking.
    inspection('SophiaEntry',[
        stop('Narthex',-45.099,0.,0.,0.,0.,2.4),
        stop('Inside',-33.821,0.,0.,11.,0.,1.8,False)])
    inspection('EastPorches',[
        stop('Nicholas',45.155,-29.892,.022,11,-90,1.9),
        stop('NorthCourt',45.155,-26.384,.008,19,-90,1.6,False),
        stop('NorthShelter',53.331,-26.384,.007,6,180,1.7,False),
        stop('NorthApse',53.331,-3.728,.007,23,167,1.6,False),
        stop('SouthApse',53.331,3.784,.007,23,-167,1.6,False),
        stop('SouthShelter',53.331,26.384,.007,6,180,1.7,False),
        stop('SouthCourt',45.186,26.384,.008,19,90,1.6,False),
        stop('HolyWell',45.186,29.892,.022,11,90,1.9,False)])

    # Optical centres. Both seam studies look along the same line,
    # from the nave floor and from just inside the spring of the dome.
    # The review camera adds 1.699 m to each saved route position.
    poses=[
        ('NaveSpring',0,0,1.62,69.60404,1.6049,10.0),
        ('SealClose',14.61551,0.4095,40.94383,69.60404,1.6049,10.0),
        ('Clerestory',9.0,-27.0,33.0,6.1904,102.52881,67),
        ('CornerRoof',32.5,-25.0,29.0,-24.0516,142.43141,85),
        ('EastLower',33.0,-26.0,5.27,1.24121,0.0,84),
        ('EastArch',51.8,-25.98,18.46,1.03691,-179.91358,70),
        ('Chapel',40.0,-22.13,4.43,3.3551,-90.0,78),
        ('PierVault',14.75,-20.24,16.88,14.34456,-90.0,69),
        ('AisleRim',6.76,36.68,5.89,26.57927,-68.10181,76),
        ('WestScreen',-52.0,0.0,11.1,-14.70655,0.0,85),
        ('WestEnd',-52.0,27.18,10.96,-3.15484,0.0,77),
        ('WestReturn',-36.0,4.11,31.89,-28.18793,106.73977,62),
        ('WestTurret',-32.5,8.49,30.8,-22.57028,156.27932,54),
        ('WestCap',-46.0,-10.5,34.5,-23.72067,15.4016,63),
        ('PierReverse',14.75,-27.0,17.14,0.0,90.0,75.0),
        ('WestInside',-44.0,-25.76,11.27,-4.0373,-158.53235,77.0),
        ('ArchEaves',43.1,16.42,23.69,-6.93843,-175.03026,81.0),
        ('NorthEaves',26.0,-40.0,22.81,-15.24841,78.69007,77.0),
        ('HolyWellCourt',43.22,22.14,3.537,11.14107,76.85888,90.0),
        # Revisit the three original roof reports in RoofFlight.
        ('WestArches',-68.8455,18.8027,17.4716,-14.851,-45.5812,82.),
        ('EastEaves',50.2032,-42.5641,29.9957,-11.5144,135.469,82.),
        ('EasternCap',46.0417,-1.0423,45.8381,-10.4627,167.5897,82.),
    ]
    inspection('SophiaRoof',[stop(label,x,y,round(z-1.699,5),pitch,yaw,1.35)+[fov]
                             for label,x,y,z,pitch,yaw,fov in poses])

    # Saved route coordinates, already offset down by the camera height.
    details=[
        ('MosaicEnd',28.4855,-9.5725,21.35848,30.36633,6.99241,42),
        ('AxialArch',28.86193,-9.05285,20.85083,69.34786,13.77996,42),
        ('LeadCorner',39.62022,31.55167,21.04297,56.06676,-112.65285,42),
        ('PierRim',-10.0929,-22.87001,6.23256,21.11997,170.02633,42),
        ('MosaicSide',28.49379,-9.60825,21.3589,30.34253,6.39777,42),
        ('AislePlinth',-3.30905,33.64761,-1.05417,-19.6153,75.37359,42),
        ('Medallion',25.072,-25.89,20.7,23.68073,-.94532,36),
        ('MedallionSide',24.12,-26.03,19.222,34.83476,3.7186,65),
    ]
    inspection('SophiaTrim',[stop(label,x,y,z,pitch,yaw,1.35)+[fov]
                             for label,x,y,z,pitch,yaw,fov in details])


def close_reviews():
    """Optional route folders for PackagedTest. Leave the standard routes alone."""
    from stonework import OUT,emit

    def write(group,key,points):
        dest=OUT/'Sophia'/group
        dest.mkdir(exist_ok=True,parents=True)
        emit(dest/(key+'.json'),dict(stops=points))

    # Same camera convention as SophiaTrim, in route order. The two first
    # positions are optical reflections across the apse centre line.
    details=[
        ('SouthCornice',34.3322,3.9952,21.6222,-6.8575,41.1195,2.1,82.0),
        ('NorthCornice',34.3322,-3.9952,21.6222,-6.8575,-41.1195,2.1,82.0),
        ('CloseApse',35.75,5.72,21.493,-4.60955,35.97992,1.87,58),
        ('RimHigh',33.94,2.44,22.215,-9.15854,53.37342,1.87,48),
        ('RimLow',33.94,-2.44,19.585,15.20086,-53.37342,1.87,48),
        ('CrownApse',32,0,20.234,12.83267,0.0,1.87,85),
        ('ApseWall',30.3676,-3.3231,19.8316,16.5347,56.5816,2.1,82.0),
        ('GoldNorth',10.0,-12.0,30.301,7.04744,-76.53641,1.87,24),
        ('GoldSouth',10.0,12.0,30.301,7.04744,76.53641,1.87,24),
        ('NaveNorth',5.5402,-7.4977,31.4263,1.6446,-36.1216,2.1,82.0),
        ('Baptistery',-14.6302,53.4787,10.0767,-31.119,-135.5333,2.1,82.0),
        ('ApseFlashing',-18.32,50.803,5.251,4.44357,180.0,1.87,75),
        ('FontInsideEast',-27.88,50.803,4.051,16.22483,0.00921,1.86,61),
        ('WestFromCourt',-43.19,52.75,7.471,-17.75956,-16.68304,1.87,74),
        ('FontInsideWest',-31.75,50.903,4.781,9.64156,-179.83409,1.86,63),
        ('WestTwin',-41.12,54.6,5.511,1.15504,8.03571,1.87,56),
        ('FontInsideNorth',-29.18,49.6,4.795,5.91774,-90.01308,1.86,55),
        ('DoubleScreen',-29.182,46.73,5.501,0.47027,-90.0,1.87,47),
        ('NorthOblique',-34.6,37.887,7.131,-15.40781,19.7717,1.87,81),
        ('CourtRoof',-31,37.941,8.351,-40.92202,47.82583,1.87,84),
        ('NorthFromFloor',-29.182,53.47,0.0,28.81511,-90.0,1.87,67),
        ('PorchBarrel',-29.22,41.831,0.0,87.94346,-71.70722,1.87,87),
    ]
    write('Details','SophiaRoof',[stop(label,x,y,z,pitch,yaw,wait)+[fov]
                                  for label,x,y,z,pitch,yaw,wait,fov in details])

    # A second approach from the narrow court between the two buildings.
    # The first twelve views inspect the screen and the barrel vault.
    # The last four turn to the shared capitals on the south elevation.
    court=[
        ('ScreenFar',-29.182,36.068,1.578,-3.354253,90.0,1.94,False,110),
        ('ScreenCourt',-29.182,36.423,0.405,18.16011,90.0,1.94,False,94),
        ('ScreenWestArch',-34.371,36.284,2.053,6.669031,91.027283,1.94,False,65),
        ('ScreenEastArch',-23.924,36.185,2.214,4.505257,90.0,1.94,False,58),
        ('ScreenReturn',-23.898,41.335,0.431,63.287085,-92.320198,1.94,False,89),
        ('ScreenVault',-29.424,42.459,0.0,57.62178,-68.715058,1.94,False,110),
        ('ScreenHigh',-28.372,42.393,0.572,47.255198,-106.293207,1.94,False,104),
        ('ScreenStreet',-31.672,36.256,0.0,17.825642,53.530397,1.94,False,95),
        ('ScreenReveal',-34.262,41.704,0.0,62.248479,5.380507,1.94,False,94),
        ('ScreenLantern',-31.927,41.787,1.52,26.91822,-1.464385,1.94,False,77),
        ('ScreenEvening',-29.182,36.423,0.405,18.16011,90.0,1.94,True,94),
        ('ScreenNight',-29.424,42.459,0.0,57.62178,-68.715058,1.94,True,110),
        ('ArchSouth',-29.182,61.853,6.443,-12.304839,-90.0,1.94,False,76),
        ('ArchLight',-27.903,60.592,6.468,-6.132278,-93.984836,1.94,False,55),
        ('ArchStone',-27.855,59.312,6.752,-1.894241,-90.0,1.94,False,48),
        ('ArchGrazing',-26.135,59.028,6.907,-5.774519,-160.086492,1.94,False,41),
    ]
    write('Court','SophiaRoof',[stop(label,x,y,z,pitch,yaw,wait,night=night)+[fov]
                                for label,x,y,z,pitch,yaw,wait,night,fov in court])

    # Inspect the two faces of the high marble grilles. The first
    # two sill close-ups differ by 3.7 mm along the frame.
    grilles=[
        ('HighContext',32.603179,0.0,31.946999,-4.953269,180.0,2.0,54),
        ('HighLower',31.244179,-0.1,31.182999,-5.395195,175.735278,1.65,59),
        ('HighFoot0',30.475179,-0.375,31.024999,-14.322967,-163.909183,1.2,23),
        ('HighFoot1',30.475179,-0.3787,31.024999,-14.346417,-164.251918,1.2,23),
        ('HighFoot4',30.475179,-0.3898,31.024999,-14.414218,-165.28701,1.2,23),
        ('HighCrown',30.765179,0.179,32.300998,6.865439,-168.268876,1.5,59),
        ('HighRightEnd',30.345179,-0.244895,32.165998,19.670468,-163.253198,1.65,29),
        ('CornerHead',29.117475,-21.556196,24.292001,12.21118,120.0,2.0,60),
        ('CornerRightEnd',28.49327,-20.991665,24.423,19.670468,136.746803,1.65,29),
        ('CornerInnerEnd',27.968492,-20.048724,24.372,18.26609,-73.250546,1.55,21),
        ('CornerFoot0',28.457215,-21.162593,23.218,-14.203119,137.741075,1.2,23),
        ('CornerInside',27.844478,-19.881301,23.369,-18.734326,-79.144796,1.5,29),
        ('ApsePillar',44.7495,-0.203667,25.012722,17.076833,-160.8293,1.55,27),
        ('ApseOtherPillar',43.5595,-0.126667,24.925722,20.283442,-21.952069,1.55,19),
        ('ApseFace0',44.5995,0.091,25.033666,14.999601,-166.70143,1.16,25),
        ('ApseFace2',44.5995,0.08,25.033666,15.086425,-168.261429,1.16,25),
        ('ApseFace4',44.5995,0.069,25.033666,15.163322,-169.839277,1.16,25),
        ('ApseCrown',45.0765,0.179,25.121999,6.865439,-168.268876,1.5,59),
    ]
    write('Grilles','SophiaRoof',[stop(label,x,y,z,pitch,yaw,wait)+[fov]
                                  for label,x,y,z,pitch,yaw,wait,fov in grilles])

    # Walk up to each lower east window from inside. Only the initial
    # placement warps. Each subsequent stop uses normal walking collision.
    for sign,side in [(-1,'North'),(1,'South')]:
        points=[]
        def add(tag,x,offset,pitch,yaw=0,fov=75):
            y=round(sign*(25.8895+offset),5)
            points.append(stop(side+tag,x,y,-.006,pitch,sign*yaw,1.42,not points)+[fov])
        add('IntoLight',21.,0,11.)
        add('Gallery',30.,0,47.)
        add('AisleWall',32.65,0,24.,fov=88)
        add('NearSill',36.7,0,47.,fov=86)
        add('SideView',36.7,-3.852,33.,51.,87)
        for j in range(-2,3):
            add('Light'+str(3+j),36.7,1.926*j,56.,0,82)
        add('Returns',36.7,3.852,34.,-51.,87)
        add('Back',36.7,0,5.,180.,84)
        add('HighLight',29.,0,37.)
        write(side,'EastPorches',points)


if __name__=='__main__':
    close_reviews()
