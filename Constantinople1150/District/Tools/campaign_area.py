"""The First Hill campaign cut. Metres in the existing district frame.

The perimeter is a production choice, not a historical boundary. It keeps the
original city coordinates for the voyage landing, church and Hippodrome.
"""
from math import cos, radians, sin
from shapely.geometry import Polygon

RIM = ((-330, -30), (30, -520), (175, -645), (305, -645), (540, -520), (580, -135), (460, 485),
       (360, 670), (235, 740), (-20, 870), (-80, 870), (-195, 740), (-270, 650), (-330, 200))
REGION = Polygon(RIM)
AREA = 1_011_850  # Preserve Mangana and add 31,850 m² around the palace harbour.
assert REGION.is_valid and REGION.equals(REGION.convex_hull) and REGION.area == AREA

def north(x, y, *_):
    c, s = cos(radians(33.5)), sin(radians(33.5))
    return c*x - s*y, s*x + c*y

def arena(radius=None):
    """Plan of the original model, including its half-round southern return."""
    from landmark_arena import START, BEND, OUTER, geography
    from landmark_sites import site
    x, y = site('hippodrome')['centre']
    a = radians(geography().hip_angle-33.5)
    r = OUTER if radius is None else radius
    def pos(u, v):
        return x + u*cos(a)-v*sin(a), y + u*sin(a)+v*cos(a)
    angles = [radians(t) for t in range(-90, 91, 3)]
    return [pos(START, -r)] + [pos(BEND+r*cos(t), r*sin(t)) for t in angles] + [pos(START, r)]
