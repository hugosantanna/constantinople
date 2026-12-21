"""First Hill visits to the Nineteen Couches. See Docs/EastBanquet.md.

The west door is one interval ahead of the service hatch. The old street
outside the hatch continues unaltered. All route coordinates are in metres.
"""
from palace_banquet import X, Y, LEVEL, SERVING, WEST_DOOR


def _point(x, y, z=0.):
    return round(X+x, 4), round(Y+y, 4), round(LEVEL+z, 4)


def _path(*pts):
    return [_point(*p) for p in pts]


def walks():
    """Two-way door checks, a table visit, the high place and the hatch."""
    front = _path((0., -4.1), (0., 1.91), (0., 6.))
    service = _path((-18.185, WEST_DOOR), (-12., WEST_DOOR),
                    (-6.1, WEST_DOOR), (-6.1, SERVING), (-10.11, SERVING),
                    (-11.85, SERVING+.486))
    # Stay on the lower pavement until the first riser. A short flight
    # up to the principal table preserves the old 231 mm difference.
    return dict(
        BanquetThreshold=front+front[-2::-1],
        BanquetPublic=front+_path((-6.36, 6.), (-9.02, 6.), (-6.36, 6.),
            (0., 8.83), (0., 24.), (0., 42.), (0., 60.), (0., 72.94),
            (0., 76.45), (0., 77., .106), (0., 77.53, .231), (0., 78.037, .231)),
        BanquetService=service+service[-2::-1])


CAMERAS = {
    'BanquetEntry': (_point(0., -3.83, 1.68), _point(0., 26., 3.14), 71),
    'BanquetTables': (_point(5.55, 10.39, 1.71), _point(-7.84, 28.7, 3.13), 84),
    'BanquetWine': (_point(-8.962, 5.16, 1.41), _point(-11.52, 6.05, .87), 58),
    'BanquetHoist': (_point(-1.731, 67.516, 1.713), _point(.18, 79.59, 5.164), 81),
    'BanquetServiceDoor': (_point(-18.665, WEST_DOOR-.37, 1.67),
                           _point(-9., WEST_DOOR+.18, 1.7), 74),
}


def programme(post, go):
    """Fictional preparations. Keep loads, waiting places and test walks apart."""
    room = 'Nineteen Couches'
    post(room, 'receive dishes at the west hatch', 'Cook',
         *_point(-12.412, SERVING-.419), 178.)
    post(room, 'inspect the purple carriers', 'Steward',
         *_point(-3.94, 74.61), 86.)
    post(room, 'brush the spare banquet bay', 'YardSweep',
         *_point(-8.93, 41.364), -27., work=True)
    go(room, 'carry wine between the tables', 'FH_WineCarrier',
       _path((9.319, 59.88), (6.78, 59.88), (6.78, 33.), (9.3, 33.)))
    go(room, 'lay linen at the front tables', 'Attendant',
       _path((9.37, 6.32), (6.385, 6.32), (6.385, 14.78), (9.357, 14.78)))
    go(room, 'keep the banquet lamps', 'Clerk',
       _path((4.43, 68.35), (4.43, 47.), (4.43, 29.61)), lamp=True)
