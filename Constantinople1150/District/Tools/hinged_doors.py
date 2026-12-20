"""Moving leaves in the First Hill overlay. Local +X runs from pin to latch."""
import stonework as sw
from house import hardware
from mason import Frame
from monastery_craft import hoop


SHOP_HALF = .937
SHOP_Y = 3.349
SHOP_HEIGHT = 2.371


def shop_leaf(right):
    """Keep the brace, straps, bosses and pulls on the same moving actor."""
    name = 'FH_Bakehouse' + ('Right' if right else 'Left')
    leaf = Frame(sw.Piece(name, df=False, nanite=False))
    # Meet on the centre seam with room for the thickness of the boards.
    hardware(leaf, SHOP_HALF*.5, 0., 0., SHOP_HALF-.003, SHOP_HEIGHT, 'PeelWood')
    for z in (.386, 1.985):
        leaf.drum('Iron', 0., 0., z-.093, .029, .186, n=12)
        leaf.box('Iron', .066, .048, z-.0215, .132, .019, .043, c=.69)
    for side in (-1, 1):
        g = leaf.sub(.732, 0., 1.068, 180 if side<0 else 0)
        g.rod('Bronze', (0., .036, 0.), (0., .049, 0.), .066, n=12)
        g.rod('Iron', (0., .049, 0.), (0., .101, 0.), .026, n=12)
        hoop(g, 'Bronze', 0., .085, -.065, .065, .011, n=24, minor=7)
    if right:
        # Mirror only the art. The engine always sees a positive unit scale
        # and local X out from the pin, with the iron straps facing the lane.
        leaf.mesh.flush()
        for vertices, faces in leaf.mesh.batches:
            for field in ('pos', 'normal'):
                vertices[field][:, 1] *= -1
            faces[:, [1, 2]] = faces[:, [2, 1]]
    return leaf.mesh.save(False)


def bakehouse(p, centre):
    """Install in the original open pose. Jambs remain part of the house."""
    for side in (-1, 1):
        x = centre + side*SHOP_HALF
        p.box('Cedar', x, 3.103, 0., .105, .417, 2.52, .008, c=.68, grain=3)
        p.instance(shop_leaf(side>0), x, SHOP_Y, .069, a=90.-side*11.,
                   static=False, style='BakeRight' if side>0 else 'BakeLeft')
