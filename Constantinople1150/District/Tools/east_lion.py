"""The lion and bull near the western end of the imperial landing.

The encounter is from Anna Komnene. The pair of supports and the slab
follow a much later witness. See Docs/EastLion.md for the uncertainty.
"""
import stonework as sw
from mason import Frame
import marmara_site as sea
from east_lion_cut import Carving
from east_lion_forms import ox, lion


NAME = 'FH_EastHarbourGroup'
BODY = NAME+'Body'
# The east end of the slab clears the west service portal from WestGate.
POINT = (-69.85, 7.89, sea.QUAY)
ORIGIN = sea.world(*POINT)
HEIGHT = 2.677
OFFSET = (.204, -.124)
SUPPORT = 1.239
BOTTOM = 2.265
CAP = (4.46, 2.124)


def foot(f, g):
    # A shallow Attic moulding with an uninscribed abacus. Keep all
    # surfaces pale and maintain a clear span between the two shafts.
    f.box('Proconnesian', 0., 0., -.023, .987, .987, .156, .016, chip=.46)
    f.lathe('PalatineVein', 0., 0., .129,
            [(0., .46), (.039, .459), (.061, .426), (.088, .428),
             (.129, .395), (.154, .368), (.182, .373), (.201, .393),
             (.219, .397), (.248, .369), (.259, .333)], 28, c=.896)
    f.lathe('Proconnesian', 0., 0., .378,
            [(0., .351), (.048, .343), (.071, .318), (.32, .314),
             (.649, .305), (1.081, .289), (1.453, .269), (1.493, .291),
             (1.529, .293)], 28, c=.884)
    f.lathe('PalatineVein', 0., 0., 1.897,
            [(0., .291), (.032, .336), (.074, .339), (.092, .321),
             (.136, .364), (.182, .413), (.212, .439), (.249, .448)], 28, c=.855)
    f.ring('MarbleCut', 0., 0., .361, .368, .018, 28, 7, c=.861)
    f.ring('MarbleCut', 0., 0., 1.862, .293, .021, 28, 7, c=.861)
    f.box('Proconnesian', 0., 0., 2.141, .963, .963, .132, .017, chip=.44)
    g.box('Collision', 0., 0., -.027, .988, .988, .191)
    g.drum('Collision', 0., 0., .148, .435, .245, 14, top=.349)
    g.drum('Collision', 0., 0., .379, .329, 1.617, 14, top=.305)
    g.box('Collision', 0., 0., 1.997, .962, .962, .281)


def mounting(p, q):
    for sign in (-1., 1.):
        foot(p.sub(x=SUPPORT*sign), q.sub(x=SUPPORT*sign))
    p.box('Proconnesian', 0., 0., BOTTOM, 4.296, 2.03, .104, .017, c=.863, chip=.51)
    p.box('PalatineVein', 0., 0., BOTTOM+.097, *CAP, .252, .023, c=.852, chip=.47)
    p.slab('Proconnesian', 0., 0., HEIGHT, 4.423, 2.106, .073, .014, c=.822, chip=.67)
    q.slab('Collision', 0., 0., HEIGHT, *CAP, HEIGHT-BOTTOM)
    # Broad volumes only at the sculpture. The two legs and the open
    # span beneath the slab have their own independent collision.
    a = q.sub(*OFFSET, HEIGHT)
    a.box('Collision', -.215, .063, -.033, 3.788, 1.27, .319)
    a.box('Collision', -.252, .122, .212, 2.551, 1.131, 1.208)
    a.box('Collision', -.221, .174, 1.326, 1.921, 1.289, .682)
    a.box('Collision', 1.07, -.136, .961, .889, .727, .841)


def build(world):
    """Add one local monument and its proxy, leaving the existing quay intact."""
    if NAME in world['meshes'] or NAME in sw.mesh_records:
        raise ValueError('Only one harbour combat group belongs on the landing')
    p, q = Frame(sw.Piece(NAME)), Frame(sw.Piece(BODY, 'Proxy'))
    art = Carving(p.mesh, HEIGHT, offset=OFFSET)
    ox(art)
    lion(art)
    art.recesses()
    mounting(p, q)
    for frame in (p, q):
        frame.mesh.save(at=ORIGIN, yaw=sea.ANGLE)
    return dict(model=NAME, harbour=POINT, origin=ORIGIN, slab=HEIGHT,
                triangles=sw.mesh_records[NAME]['triangles'], supports=2)
