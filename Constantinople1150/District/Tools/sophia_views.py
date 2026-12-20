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
