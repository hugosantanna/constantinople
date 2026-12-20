"""St George's north cells and vineyard table. See Docs/StGeorge.md.

All coordinates are in the local terrace frame, in metres. The garden
path, the two arcades, vine aisle and doors on the church remain in place.
"""
from mason import Frame

PITCH = 3.8
CELLS = Frame(None, -33.4, -18.60)
TABLE = Frame(None, -74.23, 37.46, 0., -90.)
SLEEP = (-3, -2, -1, 1, 2, 3)
DOOR = -.47
PIN = (DOOR-.62, .075, 0.)
RANGE = (-3.5*PITCH, -5.32, 3.5*PITCH, 0.)
HALL = (-9.8, -3.55, 9.8, 3.55)
PARTITION = -4.2
LECTERN = (-2.835, -.754)
READER = (-3.475, LECTERN[1], .019)
MORTAR = (-7.529, -2.386)
COOK = (MORTAR[0], -1.807, .019)


def cell(j):
    return CELLS.sub(j*PITCH)


def site(frame, *pieces):
    return tuple(p.sub(frame.x, frame.y, frame.z, frame.a) for p in pieces)


def view(key, f, x, y, yaw, pitch, fov=79., z=0.):
    return (key, *f.pt(x, y, z), f.a+yaw, pitch, fov)


# Visitors approach the north walk through the intercolumniations.
# At the west, the existing stair reaches the kitchen garden.
OVERVIEW = (
    ('Precinct', -96., -63., 41., 39., -31., 69.),
    ('AfterPrayers', -34.5, -6.84, 0., -87., 2., 78.),
    ('NorthWalk', -18.44, -14.77, 0., -170., 3., 79.),
    ('FromGarden', -52.03, -12.28, 2.10, -16., -5., 77.),
    ('QuietCourt', -48.19, -15.17, 0., -9., 1., 82.),
    ('ThroughVines', -55., 32.06, 0., 168., 3., 77.),
    ('GardenStair', -75., 13.18, 2.10, 90., -3., 78.),
    ('PressYard', -66.99, 46.59, 0., -126., 7., 79.),
    ('VineWalk', -67.68, 23.67, 0., 114., 6., 77.),
)

INSIDE = (
    view('Gallery', CELLS, -14.07, 3.032, -6., 4., 75.),
    view('Laundry',cell(-2),.061,1.843,-59.,-26.,61.,-.398),
    view('Sandal',cell(2),.601,1.176,-62.,-36.,68.,-.624),
    view('GardenHerbs',cell(1),.021,3.169,-73.,-1.,89.,-.161),
    view('Hinge', cell(-1), .82, 1.914, -117., -11., 79.),
    view('Bed', cell(-1), -.758, -.883, -56., -21., 81.),
    view('Pillow', cell(-1), -.016, -2.809, -39., -34., 64., -.371),
    view('Reading', cell(-1), .318, -2.824, -126., -24., 63., -.306),
    view('PegRail', cell(2), .387, -2.759, 146., -4., 72., -.163),
    view('Chest', cell(2), -.789, -2.411, 43., -23., 73., -.259),
    view('Prayer', cell(2), .253, -2.911, 45., -2., 64.),
    view('Pitcher', cell(2), -.198, -3.024, -127., -26., 74., -.334),
    view('Workroom', cell(0), -.07, -.476, -91., -9., 86.),
    view('Folio', cell(0), .363, -3.354, -116., -31., 68., -.191),
    view('Bindings', cell(0), .211, -2.719, 156., -10., 67.),
    view('Table', TABLE, 8.867, .14, 179., -6., 82.),
    view('AtTable', TABLE, 3.781, 2.376, -139., -17., 72., -.219),
    view('Dinner', TABLE, 2.278, 1.174, -94., -37., 59., -.247),
    view('Reader', TABLE, -.918, -1.871, 157., -3., 71.),
    view('Wash', TABLE, 7.439, -.377, -56., -29., 73., -.085),
    view('Hatch', TABLE, -1.322, 1.899, 188., -7., 78.),
    view('Kitchen', TABLE, -6.98, 2.948, -89., -13., 93.),
    view('Fire', TABLE, -6.341, .926, -151., -9., 71., -.163),
    view('Herbs', TABLE, -5.828, -.764, -115., -11., 75., -.076),
    view('Larder', TABLE, -6.566, .213, -29., -8., 67., -.098),
    view('Grinding', TABLE, -5.741, -1.872, -165., -10., 48., -.166),
    view('Lesson', TABLE, -2.165, -2.211, 134., -9., 48., -.081),
    view('Tiles', TABLE, -12.41, 6.339, -41., -21., 71., 7.272),
)

DUSK = tuple(r for r in INSIDE if r[0] in
             ('Gallery','Bed','Prayer','Workroom','Table','Kitchen','Fire'))


def visit(f, points):
    return [f.pt(x,y,0.) for x,y in points]


# The axes of the open doors and the centre of the passage are deliberately
# separate. Each return crosses the actual threshold and tests its reverse.
def cell_walk():
    path = [(-34.29,-5.963,0.),(-34.29,-11.81,0.),(-34.29,-15.178,0.)]
    for i in range(-3,4):
        x = -.389 if i else .0
        path += visit(cell(i),[(x,3.422),(x,1.038),(x,-.66),(.07,-2.181),
                               (.055,-3.037),(.07,-1.919),(x,-.856),(x,1.048),(x,3.422)])
    return path+[(-18.556,-15.178,0.),(-18.556,-8.045,0.)]


TABLE_WALK = [(-55.,24.16,0.),(-55.,16.19,0.),(-68.031,16.19,0.),
              (-68.031,23.772,0.),(-74.23,24.082,0.)]+visit(TABLE,[
    (10.832,0.),(8.067,0.),(7.414,-2.033),(5.446,-2.131),(-1.73,-2.115),
    (-1.676,-1.892),(6.106,-1.897),(7.053,-1.642),(7.144,.0),
    (6.925,2.115),(-2.189,2.115),(-3.531,1.9),(-5.068,1.916),
    (-6.922,1.754),(-6.995,.432),(-6.964,-.461),(-7.028,1.395),(-7.07,3.945),
    (-7.07,5.897),(6.92,5.897),(6.92,3.978),(6.92,2.149)])
