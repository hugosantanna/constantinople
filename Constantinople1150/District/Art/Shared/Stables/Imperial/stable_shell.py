"""Imperial riding stable: palette, setting out, masonry, door, floor, timber frame, roof.

Geometry control: Drawings/03-PoloCourt-Drawing.svg (100 px = 1 m). Look: 01-PoloCourt-Concept.png.
"""
import math
import bmesh
import bpy
from mathutils import Vector as V

import stable_kit as K
from stable_kit import Mesh, X, Y, Z, RNG, vary, srgb, smooth, fbm, collection, material

sc = bpy.context.scene

# ================================================================ palette
M = {}
for name, hx, kind, ro, me in [
    ('Stone_Cream_Ashlar', '#DBC69C', 'stone', .88, 0), ('Stone_Limestone_Dressed', '#DDD0B2', 'stone', .8, 0),
    ('Stone_Paver_Stall', '#A8977A', 'stone', .85, 0), ('Stone_Paver_Tack', '#B9A888', 'stone', .8, 0),
    ('Mortar_Lime_Pale', '#CDBF9F', 'mortar', .95, 0), ('Brick_Rose', '#B26E55', 'brick', .9, 0),
    ('Terracotta_Cover_Tile', '#BE6C45', 'tile', .85, 0), ('Terracotta_Pan_Tile', '#AB5D3C', 'tile', .87, 0),
    ('Wood_Chestnut_Structural', '#98663F', 'wood', .74, 0), ('Wood_Chestnut_Carved', '#A26D44', 'wood', .68, 0),
    ('Wood_Rafter', '#8F6241', 'wood', .8, 0), ('Wood_Roof_Boards', '#A57E58', 'wood', .85, 0),
    ('Wood_Stall_Rail', '#967050', 'wood', .7, 0), ('Wood_Door_Plank', '#925C36', 'wood', .66, 0),
    ('Wood_Furniture_Walnut', '#80563A', 'wood', .62, 0), ('Wood_Furniture_Pale', '#B08A5E', 'wood', .7, 0),
    ('Paint_Teal', '#1D5C57', 'smooth', .6, 0), ('Paint_Ochre', '#B98A3A', 'smooth', .65, 0),
    ('Iron_Wrought', '#34312E', 'metal', .55, .85), ('Bronze_Fittings', '#A87B3C', 'metal', .38, 1.),
    ('Brass_Gilded', '#D2A147', 'metal', .3, 1.), ('Leather_Russet', '#8A4A2E', 'leather', .5, 0),
    ('Leather_Dark', '#43261A', 'leather', .55, 0), ('Thread_Linen', '#D8C7A0', 'cloth', .9, 0),
    ('Cloth_Teal_Wool', '#1E4A4C', 'cloth', .95, 0), ('Cloth_Madder_Red', '#8E2A25', 'cloth', .95, 0),
    ('Cloth_Ochre_Trim', '#C2923F', 'cloth', .9, 0), ('Rope_Hemp', '#A88A5C', 'straw', .95, 0),
    ('Wicker_Willow', '#96703F', 'wicker', .8, 0), ('Straw_Bedding', '#C6A25C', 'straw', .9, 0),
    ('Hay_Feed', '#A69A55', 'straw', .92, 0), ('Grain_Barley', '#C9A264', 'mortar', .85, 0),
    ('Ceramic_Buff', '#B98258', 'smooth', .7, 0), ('Horsehair_Bristle', '#2E241D', 'straw', .9, 0),
    ('Water_Trough', '#33504A', 'smooth', .04, 0)]:
    M[name] = material(name, hx, kind, ro, me)
STONE, DRESS, PSTALL, PTACK, MORTAR, BRICK, COVER, PAN, WOOD, CARVED, RAFTER, BOARD, RAIL, PLANK, WALNUT, PALE, TEAL, OCHRE, \
    IRON, BRONZE, BRASS, LEATHER, LDARK, THREAD, CTEAL, CRED, COCHRE, ROPE, WICKER, STRAW, HAY, GRAIN, CERAMIC, HAIR, WATER = list(M)


def C(m, amt=.1, hue=.03):
    return vary(M[m], amt, hue)


def lerp(a, b, t):
    return tuple(p + (q - p) * t for p, q in zip(a, b))


# ================================================================ collections and collision helpers
ROOT = collection('Imperial_Stable')
COL = {n: collection(n, ROOT) for n in ('Masonry', 'Floor', 'Timber_Frame', 'Roof_Timbers', 'Roof_Tiles', 'Stalls', 'Tack_Room', 'Medallion', 'Door', 'Collision', 'Collision_Door')}
UCX_N = {}


def ucx(name, pts, coll='Collision', origin=None):
    """Convex hull proxy from points."""
    UCX_N[name] = UCX_N.get(name, 0) + 1
    o = origin or V()
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(V(p) - o)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    dead = {g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)}
    if dead:
        bmesh.ops.delete(bm, geom=list(dead), context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('UCX_%s_%02d' % (name, UCX_N[name]))
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(me.name, me)
    ob.location = o
    ob.display_type = 'WIRE'
    ob.hide_render = True
    COL[coll].objects.link(ob)
    return ob


def ubox(name, lo, hi, **k):
    return ucx(name, [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], **k)


# ================================================================ setting out
POSTS = [.20, 3.70, 7.20, 10.70, 14.20]
BAYS = [1.95, 5.45, 8.95, 12.45]
DOOR_X, SPRING, R_OPEN, R_RING, R_REB = 16.0, 1.90, .65, .83, .69
WALL_TOP = 3.50
SILL, HEAD = 2.38, 3.16
BANDS = [(.81, .99), (1.71, 1.89), (2.61, 2.79)]
E0, RISE, RUN = .70, 2.0, 4.2
TAN = RISE / RUN
SLOPE = math.atan(TAN)
CO, SI = math.cos(SLOPE), math.sin(SLOPE)
SLEN = RUN / CO
H_BOARD_T, H_RAFT_T, H_RAFT_B = -.100, -.125, -.240        # below the tile crest plane, square to the slope
TRUSS = [3.70, 7.20, 10.70, 14.20]


def crest(d):
    """Tile crest height at horizontal distance d inside the wall face."""
    return 3.80 + (d + E0) * TAN


def under(d):
    return crest(d) + H_RAFT_B / CO


# ================================================================ masonry
VENT = .27


def vents(cs):
    return [(c - VENT, c + VENT, 2.28, 3.26) for c in cs]


NONE = (0, 0)
QA, QB, EB = (.60, .33), (.30, .62), (.36, .56)             # quoin lengths along X, along Y, free wall ends
BRICK_START = {QA: (.15, .30), QB: (.30, .15), EB: (.15, .30), NONE: NONE}
REAR_V, SIDE_V = [1.95, 5.45, 8.95, 12.45, 16.0], [2.0, 5.0]
FACES = [  # name, origin, along, outward, u0, u1, start offsets (even, odd), end offsets, holes, arch centre
    ('Left_Exterior', V((0, 0, 0)), Y, -X, .40, 7, EB, QB, vents(SIDE_V), None),
    ('Left_Interior', V((.40, 0, 0)), Y, X, .40, 6.6, EB, NONE, vents(SIDE_V), None),
    ('Rear_Exterior', V((0, 7, 0)), X, Y, 0, 18, QA, QA, vents(REAR_V), None),
    ('Rear_Stalls', V((0, 6.6, 0)), X, -Y, .40, 14.0, NONE, NONE, vents(REAR_V[:4]), None),
    ('Rear_Tack', V((0, 6.6, 0)), X, -Y, 14.40, 17.6, NONE, NONE, vents(REAR_V[4:]), None),
    ('Right_Exterior', V((18, 0, 0)), Y, X, 0, 7, QB, QB, vents(SIDE_V), None),
    ('Right_Interior', V((17.6, 0, 0)), Y, -X, .40, 6.6, NONE, NONE, vents(SIDE_V), None),
    ('Partition_Stall', V((14.0, 0, 0)), Y, -X, .40, 6.6, EB, NONE, [], None),
    ('Partition_Tack', V((14.4, 0, 0)), Y, X, .40, 6.6, EB, NONE, [], None),
    ('Tack_Front_Exterior', V((0, 0, 0)), X, -Y, 14.40, 18, EB, QA, [], DOOR_X),
    ('Tack_Front_Interior', V((0, .40, 0)), X, Y, 14.40, 17.6, EB, NONE, [], DOOR_X)]
COURSES = [(-.30, .30, 0)]
for a, b, n in [(.30, .81, 2), (.99, 1.71, 3), (1.89, 2.61, 3), (2.79, WALL_TOP, 3)]:
    COURSES += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n, 0) for i in range(n)]
for a, b in BANDS:
    COURSES += [(a + (b - a) * i / 3, a + (b - a) * (i + 1) / 3, 1) for i in range(3)]
COURSES.sort()
DS, DB = .009, .030                                       # mortar plane behind stone, behind brick courses
BRICK_IN = .018                                           # recess of brick face


def minus_rects(r, holes):
    out = [r]
    for h in holes:
        nxt = []
        for a, b, c, d in out:
            if b <= h[0] or a >= h[1] or d <= h[2] or c >= h[3]:
                nxt.append((a, b, c, d))
                continue
            if a < h[0]:
                nxt.append((a, h[0], c, d))
            if b > h[1]:
                nxt.append((h[1], b, c, d))
            aa, bb = max(a, h[0]), min(b, h[1])
            if c < h[2]:
                nxt.append((aa, bb, c, h[2]))
            if d > h[3]:
                nxt.append((aa, bb, h[3], d))
        out = nxt
    return out


def minus_arch(r, cx, R):
    """Rectangle minus the arched opening, as polygons. The arch splits at its centre line."""
    a, b, c, d = r
    if cx is None or b <= cx - R or a >= cx + R or c >= SPRING + R - .004:
        return [[(a, c), (b, c), (b, d), (a, d)]]
    if a < cx < b:
        return minus_arch((a, cx, c, d), cx, R) + minus_arch((cx, b, c, d), cx, R)
    s = 1 if b <= cx else -1                              # mirror the right half on to the left
    a0, b0 = (a, b) if s == 1 else (2 * cx - b, 2 * cx - a)

    def edge(z):
        w = R if z <= SPRING else 0 if z >= SPRING + R else math.sqrt(R * R - (z - SPRING) ** 2)
        return min(b0, cx - w)
    zlo = c
    if edge(c) <= a0:
        if edge(d) <= a0:
            return []
        lo, hi = c, d
        for _ in range(40):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if edge(m) <= a0 else (lo, m)
        zlo = hi
    n = max(5, int((d - zlo) / .035)) if d > SPRING and edge(zlo) < b0 else 1
    zs = [zlo + (d - zlo) * i / n for i in range(n + 1)]
    poly = [(a0, d)] + ([(a0, zlo)] if edge(zlo) > a0 + 1e-4 else []) + [(edge(z), z) for z in zs]
    out = []
    for p in poly:
        if not out or math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) > .002:
            out.append(p)
    q = []
    for i, p in enumerate(out):                           # drop collinear repeats along the straight edge
        a1, b1 = out[i - 1], out[(i + 1) % len(out)]
        if abs((p[0] - a1[0]) * (b1[1] - p[1]) - (p[1] - a1[1]) * (b1[0] - p[0])) > 1e-7:
            q.append(p)
    if s == -1:
        q = [(2 * cx - x, z) for x, z in q]
    return [q] if len(q) > 2 and K.area(q) > 1e-5 else []


def stone_tint(z):
    c = C(STONE, .11, .035)
    r = RNG.random()
    if r < .10:
        c = lerp(c, srgb('#BFA47C'), .55)                 # warmer beds
    elif r < .18:
        c = lerp(c, srgb('#B9B09C'), .5)                  # greyer beds
    if z < .29:
        c = lerp(c, srgb('#A28E6E'), .22)                 # base course, heel and splash zone
    return c


def brick_tint():
    c = C(BRICK, .16, .05)
    r = RNG.random()
    return lerp(c, srgb('#C98A6C'), .5) if r < .15 else lerp(c, srgb('#7E4236'), .45) if r < .25 else c


def lay_faces():
    for name, o, eu, en, u0, u1, so, eo, holes, arch in FACES:
        m = Mesh('Masonry_' + name, COL['Masonry'])
        last = []
        for ci, (z0, z1, isb) in enumerate(COURSES):
            par = ci % 2
            j = .006 if isb else .005
            a = u0 + (BRICK_START[so] if isb else so)[par]
            b = u1 - (BRICK_START[eo] if isb else eo)[par]
            cuts, u = [a], a
            while u < b - 1e-6:
                w = RNG.uniform(.265, .315) if isb else (RNG.uniform(.70, .92) if ci == 0 else RNG.uniform(.44, .82))
                if not isb:
                    for _ in range(8):
                        if all(abs(u + w - q) > .10 for q in last):
                            break
                        w = RNG.uniform(.44, .86)
                u += w
                if b - u < (.12 if isb else .30):
                    u = b
                cuts.append(min(u, b))
            last = cuts[1:-1]
            hs = [(h[0] - .003, h[1] + .003, h[2] - .003, h[3] + .003) for h in holes]
            for a_, b_ in zip(cuts, cuts[1:]):
                col = brick_tint() if isb else stone_tint(z0)
                rec = BRICK_IN + RNG.uniform(-.002, .003) if isb else RNG.uniform(.0, .0045)
                for r in minus_rects((a_ + j / 2, b_ - j / 2, z0 + j / 2, z1 - j / 2), hs):
                    for poly in minus_arch(r, arch, R_RING + .004):
                        wd = max(p[0] for p in poly) - min(p[0] for p in poly)
                        ht = max(p[1] for p in poly) - min(p[1] for p in poly)
                        if min(wd, ht) < (.008 if arch else .022) or K.area(poly) < (.0002 if arch else .0006):
                            continue
                        if not isb and len(poly) == 4:
                            poly = [(p + RNG.uniform(-.0022, .0022), q + RNG.uniform(-.0022, .0022)) for p, q in poly]
                        m.prism(poly, (o - en * rec, eu, Z, en), -.034, 0, BRICK if isb else STONE, col, ch=.003 if isb else RNG.uniform(.005, .009), back=False)
        m.done()


def corner_blocks():
    m = Mesh('Masonry_Quoins', COL['Masonry'])
    for ci, (z0, z1, isb) in enumerate(COURSES):
        p = ci % 2
        for cx, cy, sx, sy in ((0, 7, 1, -1), (18, 7, -1, -1), (18, 0, -1, 1)):
            if isb:
                lx, ly = BRICK_START[QA][p] - .003, BRICK_START[QB][p] - .003
                g, q, mat, col, ch = BRICK_IN, .003, BRICK, brick_tint(), .003
            else:
                lx, ly = QA[p] - .0025, QB[p] - .0025
                g, q, mat, col, ch = .001, .0025, STONE, stone_tint(z0), .009
            a, i = (cx + sx * g, cy + sy * g, z0 + q), (cx + sx * lx, cy + sy * ly, z1 - q)
            m.box(tuple(map(min, a, i)), tuple(map(max, a, i)), mat, col, ch=ch, along=0)
        # free wall ends behind the end posts, and the jamb block beside post five
        L = (BRICK_START[EB] if isb else EB)[p] - .0025
        r, q, mat = (BRICK_IN, .003, BRICK) if isb else (.001, .0025, STONE)
        for lo, hi in (((r, .40 + r, z0 + q), (.40 - r, .40 + L, z1 - q)), ((14.0 + r, .40 + r, z0 + q), (14.40 - r, .40 + L, z1 - q)),
                       ((14.40 + r, r, z0 + q), (14.40 + L, .40 - r, z1 - q))):
            m.box(lo, hi, mat, brick_tint() if isb else stone_tint(z0), ch=.003 if isb else .009, along=0)
    m.done()


def cores():
    """Lime core and joint faces, stepped behind the brick bands."""
    m = Mesh('Masonry_Joints_Core', COL['Masonry'])
    zones, z = [], -.30
    for a, b in BANDS:
        zones += [(z, a, DS), (a, b, DB)]
        z = b
    zones.append((z, WALL_TOP - .004, DS))
    walls = [  # origin on the exterior face, along, inward, u0, u1, holes, arch, exposed ends
        (V((0, 0, 0)), Y, X, .40, 7, vents(SIDE_V), None, (1, 1)), (V((0, 7, 0)), X, -Y, .368, 17.632, vents(REAR_V), None, (0, 0)),
        (V((18, 0, 0)), Y, -X, 0, 7, vents(SIDE_V), None, (1, 1)), (V((14.0, 0, 0)), Y, X, .40, 6.8, [], None, (1, 0)),
        (V((0, 0, 0)), X, Y, 14.40, 17.632, [], DOOR_X, (1, 0))]
    for i, (o, eu, en, u0, u1, holes, arch, ends) in enumerate(walls):
        for z0, z1, d in zones:
            z0, z1 = z0 - .0008 * i, z1 - .0008 * i       # no coincident ledges where cores meet
            for r in minus_rects((u0 + (d + .002) * ends[0], u1 - (d + .002) * ends[1], z0, z1), holes):
                for poly in minus_arch(r, arch, R_RING - .004):
                    m.prism(poly, (o, eu, Z, en), d, .40 - d, MORTAR, C(MORTAR, .03), back=True)
    m.done()


def vent_frames():
    """Dressed reveals, 0.34 x 0.78 outside, splayed to 0.47 x 0.90 inside."""
    m = Mesh('Masonry_Vent_Reveals', COL['Masonry'])
    walls = [(V((0, 0, 0)), Y, X, SIDE_V), (V((18, 0, 0)), Y, -X, SIDE_V), (V((0, 7, 0)), X, -Y, REAR_V)]
    for o, eu, en, cs in walls:
        for c in cs:
            fr = (o + eu * c, en, Z, eu)
            m.prism([(-.030, 2.283), (.396, 2.283), (.396, 2.315), (.0, SILL), (-.030, SILL - .008)], fr, -VENT, VENT, DRESS, C(DRESS, .06), ch=.004)
            m.prism([(-.028, 3.257), (-.028, 3.187), (0, HEAD), (.396, 3.215), (.396, 3.257)], fr, -VENT, VENT, DRESS, C(DRESS, .06), ch=.004)
            for s in (-1, 1):
                m.prism([(s * .17, .002), (s * .266, .002), (s * .266, .398), (s * .236, .398)], (o + eu * c, eu, en, Z), 2.30, 3.24, DRESS, C(DRESS, .07))
    m.done()


# ================================================================ doorway and leaf
PIV = V((15.317, .425, 0))                              # pin line just clear of the inner wall face
HINGES = (.40, 1.84)
LEAF_R = .680


def door_surround():
    m = Mesh('Masonry_Door_Arch', COL['Masonry'])

    def ring_pt(t, r, y):                                 # t runs up the left jamb, round the arch, down the right jamb
        if t < 0:
            return V((DOOR_X - r, y, SPRING + t))
        if t > math.pi:
            return V((DOOR_X + r, y, SPRING - (t - math.pi)))
        return V((DOOR_X - r * math.cos(t), y, SPRING + r * math.sin(t)))

    def stone(t0, t1, mat, col, g, n):
        prof = [(R_OPEN + g, .012), (R_OPEN + .012 + g, -.014 + g), (R_RING - .010 - g, -.014 + g), (R_RING - g, -.004 + g), (R_RING - g, .398 - g), (R_REB + g, .398 - g), (R_REB + g, .282 - g), (R_OPEN + g, .282 - g)]
        m.loft([[ring_pt(t0 + (t1 - t0) * i / n, r, y) for r, y in prof] for i in range(n + 1)], mat, col, (Z, X, Y))
    zs = [-.30, .38, .76, 1.14, 1.52, 1.90]
    for a, b in zip(zs, zs[1:]):
        for t0, t1 in ((a - SPRING, b - SPRING), (math.pi + SPRING - b, math.pi + SPRING - a)):
            stone(t0 + .002, t1 - .002, DRESS, stone_tint(a) if a < 0 else C(DRESS, .07), 0, 1)
    for i in range(11):
        stone(math.pi * i / 11 + .003, math.pi * (i + 1) / 11 - .003, DRESS, C(DRESS, .08), 0, 4)
    stone(-2.19, 0, MORTAR, M[MORTAR], .006, 1)
    stone(0, math.pi, MORTAR, M[MORTAR], .006, 40)
    stone(math.pi, math.pi + 2.19, MORTAR, M[MORTAR], .006, 1)
    m.box((DOOR_X - R_OPEN + .002, .004, -.30), (DOOR_X + R_OPEN - .002, .396, 0), DRESS, lerp(C(DRESS, .04), srgb('#9C8A6C'), .35), ch=.006, along=0)
    # lime packing over the crown, behind the cut bricks
    for y0, y1 in ((.020, .034), (.366, .380)):
        m.box((DOOR_X - .26, y0, 2.70), (DOOR_X + .26, y1, 2.795), MORTAR, M[MORTAR], ch=.001, along=0)
    m.done()
    p = Mesh('Door_Pintles_Static', COL['Masonry'])       # pins stay with the jamb when the leaf swings
    for z in HINGES:
        p.tube([(PIV.x, PIV.y, z - .10), (PIV.x, PIV.y, z + .055)], .011, IRON, M[IRON], 10)
        p.box((PIV.x - .135, .394, z - .115), (PIV.x - .045, .406, z - .035), IRON, M[IRON], ch=.002)
        p.beam((PIV.x - .075, .409, z - .075), (PIV.x + .004, PIV.y, z - .075), .016, .030, IRON, M[IRON], ch=.003)
        for dx in (-.115, -.065):
            p.boss((PIV.x + dx, .405, z - .055 - .4 * (dx + .115)), Y, .011, .008, IRON, M[IRON], 8)
    p.done()


def door():
    m = Mesh('Door_Leaf', COL['Door'])

    def ez(x):
        return SPRING + math.sqrt(max(0, LEAF_R ** 2 - x * x))
    xs = [-LEAF_R, -.48, -.32, -.16, 0, .16, .32, .48, LEAF_R]
    fr = (V((DOOR_X, 0, 0)), X, Z, Y)
    for a, b in zip(xs, xs[1:]):
        a_, b_ = a + .0001, b - .0001                      # tight joints, the chamfers make the V groove
        n = 10 if abs(a) > .47 or abs(b) > .47 else 4
        top = []
        for i in range(n + 1):
            x = b_ + (a_ - b_) * (1 - math.cos(math.pi * i / n)) / 2
            top.append((x, ez(x)))
        m.prism([(a_, .012), (b_, .012)] + top, fr, .287, .335, PLANK, C(PLANK, .13, .04), ch=.0035, axes=(Z, X, Y))
    for z, w in ((.40, .15), (1.12, .13), (1.84, .15)):
        m.box((DOOR_X - .60, .3345, z - w / 2), (DOOR_X + .60, .3615, z + w / 2), PLANK, C(PLANK, .1), ch=.006)
    # exterior straps: tapered, spear end, eight bronze studs a row as drawn
    f = (V((DOOR_X, 0, 0)), X, Z, -Y)
    for z in HINGES:
        m.prism([(-.638, z - .034), (-.30, z - .026), (-.13, z - .019), (-.105, z - .036), (-.055, z), (-.105, z + .036), (-.13, z + .019), (-.30, z + .026), (-.638, z + .034)], f, -.289, -.281, IRON, M[IRON], ch=.002)
        for i in range(8):
            m.boss((DOOR_X - .56 + .16 * i, .2875 if i > 3 else .2815, z), -Y, .017, .012, BRONZE, C(BRONZE, .06), 10)
        m.box((PIV.x + .026, .3605, z - .024), (DOOR_X + .15, .3665, z + .024), IRON, M[IRON], ch=.002)
        m.beam((PIV.x + .034, .3635, z), (PIV.x + .012, PIV.y - .008, z), .008, .030, IRON, M[IRON], ch=.002)      # cranked eye
        for dz in (-.009, 0, .009):
            m.ring((PIV.x, PIV.y, z + dz), Z, .0175, .0060, IRON, M[IRON], 14, 6)
        for q in (-.52, -.30, -.08, .10):
            m.boss((DOOR_X + q, .3665, z), Y, .011, .007, IRON, M[IRON], 8)
    for i in range(8):                                     # third stud row from the painting
        if i != 6:
            m.boss((DOOR_X - .56 + .16 * i, .2875, 1.12), -Y, .017, .012, BRONZE, C(BRONZE, .06), 10)
    c = V((DOOR_X + .42, .287, 1.10))                      # bronze ring pull
    m.boss(c, -Y, .046, .012, BRONZE, C(BRONZE, .03), rosette=8)
    m.boss(c + V((0, -.010, 0)), -Y, .014, .022, BRONZE, M[BRONZE], 10)
    m.ring(c + V((0, -.026, -.052)), V((0, 1, .10)), .056, .0075, BRONZE, C(BRONZE, .04), 28, 8)
    m.prism([(.388, .86), (.452, .86), (.458, .94), (.42, .965), (.382, .94)], f, -.289, -.283, IRON, M[IRON], ch=.0015)
    m.box((DOOR_X + .414, .2815, .885), (DOOR_X + .426, .2835, .925), LDARK, (.004, .003, .002), ch=.0005)
    # inside: wooden slide bolt and pull
    for a in (.20, .43):
        m.box((DOOR_X + a, .334, .975), (DOOR_X + a + .07, .385, 1.035), PLANK, C(PLANK), ch=.004)
    m.box((DOOR_X + .16, .346, .989), (DOOR_X + .62, .372, 1.021), PALE, C(PALE), ch=.004)
    m.boss((DOOR_X + .35, .371, 1.005), Y, .015, .03, PALE, M[PALE])
    m.boss((DOOR_X + .55, .334, 1.31), Y, .016, .014, IRON, M[IRON])
    m.ring((DOOR_X + .55, .345, 1.27), Y, .045, .006, IRON, M[IRON], 20, 6)
    ob = m.done(origin=PIV)
    ob['pivot_m'] = tuple(PIV)
    ob['swing'] = 'Rotate +Z (counter-clockwise from above). 0 closed, 95 to 105 degrees open into the tack room. Left jamb hinge.'
    pts = [(DOOR_X + LEAF_R * math.cos(t), y, SPRING + LEAF_R * math.sin(t)) for t in [math.pi * i / 10 for i in range(11)] for y in (.287, .366)]
    pts += [(DOOR_X + s * LEAF_R, y, .012) for s in (-1, 1) for y in (.287, .366)]
    ucx('Door_Leaf', pts, 'Collision_Door', PIV)


# ================================================================ medallion
def medallion():
    c = V((DOOR_X, 0, 3.07))
    m = Mesh('Medallion_Disc', COL['Medallion'])
    m.lathe(c + Y * .012, [(.240, 0), (.240, .030), (.236, .036), (.226, .038), (.218, .034), (.214, .024), (.206, .021), (0, .021)], DRESS, C(DRESS, .02), 56, -Y)
    m.lathe(c + Y * -.005, [(.2055, 0), (.2055, .0065), (.12, .0055), (0, .0050)], TEAL, M[TEAL], 48, -Y)
    m.ring(c + Y * -.013, Y, .2075, .0062, BRASS, M[BRASS], 56, 8)
    for i in range(40):
        t = 2 * math.pi * i / 40
        m.boss(c + V((.2275 * math.cos(t), -.0245, .2275 * math.sin(t))), -Y, .0062, .0055, BRASS, C(BRASS, .05), 6)
    m.done()
    # raised horse head, facing left as drawn
    out = [(-15.9, -1.6), (-16.4, .5), (-15.2, 2.5), (-12.7, 4.7), (-10.1, 7.6), (-8.2, 10.3), (-7.0, 12.4), (-6.9, 14.6), (-5.6, 17.2), (-4.2, 15.2),
           (-3.5, 13.6), (-1.9, 15.8), (-.9, 13.4), (2.6, 12.6), (6.6, 10.2), (9.8, 6.4), (11.9, 1.4), (12.9, -4), (13.1, -9.4),
           (11.2, -12.4), (6.4, -14.9), (.6, -15.9), (-5.2, -14.9), (-7.4, -13.2), (-5.4, -10), (-3.9, -6.6), (-3.6, -3.4), (-4.4, -1.2), (-6.4, -.6), (-8.7, -1.9), (-11.2, -3.9), (-13.3, -4.9), (-15.0, -4.2), (-15.3, -2.9)]
    k = .0093
    cu = bpy.data.curves.new('horse', 'CURVE')
    cu.dimensions, cu.fill_mode, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = '2D', 'BOTH', .004, .0055, 3, -.0045
    sp = cu.splines.new('POLY')
    P = smooth([(a, b, 0) for a, b in out], 4, True)
    sp.points.add(len(P) - 1)
    for q, p in zip(sp.points, P):
        q.co = (p.x * k, p.y * k, 0, 1)
    sp.use_cyclic_u = True
    tmp = bpy.data.objects.new('tmp', cu)
    sc.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    h = Mesh('Medallion_Horse', COL['Medallion'], 40)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    h.add([c + V((v.co.x, -.015 - v.co.z, v.co.y)) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], BRASS, M[BRASS], (X, Z, Y))
    bm.free()
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(cu)
    bpy.data.meshes.remove(me)

    def at(a, b, d=0.):
        return c + V((a * k, -.016 - d, b * k))

    def bump(a, b, ra, rb, dep, rot=0):
        rr = []
        for f in (1, .88, .76, .64, .5, .34, .18, .02):
            d = (1 - f * f) ** 1.6
            rr.append([at(a + math.cos(rot) * ra * f * math.cos(t) - math.sin(rot) * rb * f * math.sin(t), b + math.sin(rot) * ra * f * math.cos(t) + math.cos(rot) * rb * f * math.sin(t), (.0062 if f < 1 else .0045) + dep * d) for t in [2 * math.pi * i / 18 for i in range(18)]])
        h.loft(rr, BRASS, M[BRASS], (X, Z, Y))
    bump(-6.2, 3.4, 4.6, 3.9, .0060, .6)                  # cheek
    bump(-12.6, -.4, 2.6, 2.2, .0035, .75)                # muzzle
    bump(5.2, -3.5, 5.8, 8.8, .0050, .12)                 # neck
    bump(-8.4, 7.6, 1.25, .8, .0045, .75)                 # brow
    h.boss(at(-8.2, 7.2, .0085), -Y, .0045, .003, TEAL, (.01, .012, .012), 8)
    h.boss(at(-14.5, .4, .0065), -Y, .0032, .0012, TEAL, (.01, .012, .012), 8)
    crest_ = [(-1.2, 13.6), (1.6, 12.9), (4.2, 11.8), (6.4, 10.2), (8.3, 8.1), (9.8, 5.7), (11, 3), (11.9, 0), (12.5, -3.2)]
    for i, (a0, b0) in enumerate(crest_):                  # combed mane locks
        t = i / 8
        pts = smooth([at(a0, b0, .006), at(a0 - 1.6 - t, b0 - 1.9, .0095), at(a0 - 1.9 - t * 1.5, b0 - 4.4, .009), at(a0 - .9 - t, b0 - 6.6, .006)], 4)
        h.tube(pts, .0042, BRASS, C(BRASS, .05), 6, scale=[1 - .72 * j / (len(pts) - 1) for j in range(len(pts))])
    for q in ([(-3.6, 12.2), (-4.0, 7.5), (-3.2, 2.8), (-4.6, -.6)], [(-11.8, 4.9), (-10.8, 1.8), (-10.3, -2.8)], [(-10.9, 2), (-7.6, 3), (-3.6, 4.8)]):
        h.tube(smooth([at(a, b, .0105) for a, b in q], 4), .0022, BRASS, C(BRASS, .04), 6)
    h.done()


# ================================================================ floor
def paving(m, x0, x1, y0, y1, mat, wx, ly):
    x, r = x0, 0
    while x < x1 - .01:
        w = min(RNG.uniform(*wx), x1 - x)
        if x1 - x - w < .16:
            w = x1 - x
        y = y0
        while y < y1 - .01:
            L = min(RNG.uniform(*ly) * (.6 if y == y0 and r % 2 else 1), y1 - y)
            if y1 - y - L < .2:
                L = y1 - y
            g = .004
            m.prism([(x + g, y + g), (x + w - g, y + g), (x + w - g, y + L - g), (x + g, y + L - g)], (V((0, 0, -RNG.uniform(0, .004))), X, Y, Z), -.05, 0, mat, C(mat, .13, .03), ch=.006, back=False)
            y += L
        x += w
        r += 1


def floors():
    m = Mesh('Floor_Stalls', COL['Floor'])
    m.box((.37, .39, -.24), (14.03, 6.63, -.011), MORTAR, lerp(M[MORTAR], srgb('#8C7B5E'), .6), ch=0.0001)
    paving(m, .40, 14.0, .40, 6.6, PSTALL, (.36, .46), (.5, .85))
    m.done()
    m = Mesh('Floor_Front_Sill', COL['Floor'])
    for a, b in zip(POSTS, POSTS[1:]):
        x0, x1 = a + .20, b - .20
        cuts = [x0, x0 + 1.02 + RNG.uniform(-.12, .12), x0 + 2.08 + RNG.uniform(-.12, .12), x1]
        for p, q in zip(cuts, cuts[1:]):
            m.box((p + .002, .002, -.30), (q - .002, .398, -.0005), DRESS, lerp(C(DRESS, .07), srgb('#94836A'), .4), ch=.008, along=0)
    m.done()
    m = Mesh('Floor_Tack', COL['Floor'])
    m.box((14.38, .39, -.24), (17.62, 6.63, -.011), MORTAR, lerp(M[MORTAR], srgb('#8C7B5E'), .4), ch=0.0001)
    paving(m, 14.40, 17.60, .40, 6.60, PTACK, (.42, .58), (.55, .85))
    m.done()
    ubox('Floor', (0, 0, -.30), (18, 7, 0))


def bedding():
    m = Mesh('Straw_Bedding_Mat', COL['Floor'])
    s = Mesh('Straw_Loose_Stems', COL['Floor'])
    tint = lerp(M[STRAW], srgb('#8F6F3C'), .45)
    for b, cx in enumerate(BAYS):
        heavy = (1., .55, 1., .6)[b]
        nx, ny = 34, 54
        x0, y0 = cx - 1.53, .95

        def top(x, y):
            e = max(0, min((x - x0) / .35, (x0 + 3.06 - x) / .35, (y - y0) / .9, (6.62 - y) / .2, 1))
            return min(.026, -.016 + heavy * (.036 * e * (.62 + .9 * fbm(x, y, 1.9, b * 7.3)) + .008 * fbm(x, y, 11, 3)))

        def gp(i, j):
            x, y = x0 + 3.06 * i / nx, y0 + 5.62 * j / ny
            return x, y, top(x, y)
        m.grid(gp, nx, ny, STRAW, tint)
        for _ in range(int(2100 * (.6 + .4 * heavy))):
            x, y = RNG.uniform(cx - 1.5, cx + 1.5), .42 + 6.1 * RNG.random() ** .8
            L, a = RNG.uniform(.07, .24), RNG.uniform(0, math.pi)
            dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
            if x - abs(dx) < x0 - .02 or x + abs(dx) > x0 + 3.08 or y + abs(dy) > 6.58:
                continue
            w = RNG.uniform(.0022, .0042)
            ox, oy = -math.sin(a) * w, math.cos(a) * w
            cv = RNG.uniform(-.02, .02)
            vs = []
            for px, py, e in ((x - dx, y - dy, RNG.uniform(0, .012)), (x - math.sin(a) * cv, y + math.cos(a) * cv, RNG.uniform(.002, .008)), (x + dx, y + dy, RNG.uniform(0, .016))):
                h = max(.0015, top(px, py) + .002) + e
                vs += [V((px - ox, py - oy, h)), V((px, py, h + w * .9)), V((px + ox, py + oy, h))]
            s.add(vs, [(0, 3, 4, 1), (1, 4, 5, 2), (3, 6, 7, 4), (4, 7, 8, 5)], STRAW, vary(lerp(M[STRAW], srgb('#E2C789'), RNG.random() * .7), .18), (V((dx, dy, 0)).normalized(), V((-dy, dx, 0)).normalized(), Z), ref=V((x, y, -1)))
    m.done()
    s.done()


# ================================================================ front frame: posts, capitals, head beam
def bez(a, b, c, t):
    return a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t


def post(i, cx):
    cy, n = .20, i + 1
    f = Mesh('Post_%d_Stone_Foot' % n, COL['Timber_Frame'])
    f.box((cx - .194, cy - .194, -.30), (cx + .194, cy + .194, .372), DRESS, stone_tint(.0), ch=.012, along=0)
    f.box((cx - .20, cy - .20, .376), (cx + .20, cy + .20, .44), DRESS, C(DRESS, .05), ch=.014, along=0)
    f.done()
    m = Mesh('Post_%d_Shaft_Capital' % n, COL['Timber_Frame'], 28)
    zs = [(.438, .004), (.60, .004), (.70, .030), (1.1, .030), (1.55, .030), (2.0, .030), (2.45, .030), (2.60, .030), (2.70, .004), (2.84, .004)]
    rings = []                                             # squared shaft with stopped chamfers
    for k, (z, c) in enumerate(zs):
        h = .14
        j = 0 if k in (0, len(zs) - 1) else .0022
        a, b = RNG.uniform(-j, j), RNG.uniform(-j, j)
        rings.append([V((cx + p + a, cy + q + b, z)) for p, q in ((-h + c, -h), (h - c, -h), (h, -h + c), (h, h - c), (h - c, h), (-h + c, h), (-h, h - c), (-h, -h + c))])
    m.loft(rings, WOOD, C(WOOD, .08), (Z, X, Y))
    for z0, z1, g, mat in ((2.795, 2.815, .172, CARVED), (2.815, 2.872, .180, TEAL), (2.872, 2.892, .172, CARVED)):
        m.box((cx - g, cy - g, z0), (cx + g, cy + g, z1), mat, C(mat, .05), ch=.007, along=0)
    # fluted flaring impost
    nf, sf, per, levels = 8, 4, 6, 15
    rings = []
    for lv in range(levels):
        t = lv / (levels - 1)
        z, w, d = bez(2.888, 3.03, 3.205, t), bez(.160, .172, .462, t), bez(.155, .165, .228, t)
        e = math.sin(min(1, max(0, (t - .03) / .16)) * min(1, max(0, (.97 - t) / .10)) * math.pi / 2)
        am = (.011 + .013 * t) * e

        def fl(k):
            k = max(0, k - 1)
            return 0 if k % per == 0 else am * math.sqrt(max(0, 1 - (2 * (k % per) / per - 1) ** 2))
        F, S = [[-1] + [-.92 + 1.84 * k / (q * per) for k in range(q * per + 1)] for q in (nf, sf)]
        R = [V((cx + u * w, cy - d + fl(k), z)) for k, u in enumerate(F)]
        R += [V((cx + w - fl(k) * .8, cy + u * d, z)) for k, u in enumerate(S)]
        R += [V((cx - u * w, cy + d - fl(k), z)) for k, u in enumerate(F)]
        R += [V((cx - w + fl(k) * .8, cy - u * d, z)) for k, u in enumerate(S)]
        rings.append(R)
    m.loft(rings, CARVED, C(CARVED, .06), (Z, X, Y))
    # moulded abacus, 0.98 along the head beam
    prof = [(3.196, .455, .222), (3.200, .468, .234), (3.212, .472, .238), (3.222, .468, .234), (3.226, .484, .242), (3.254, .490, .246), (3.2595, .486, .242)]
    m.loft([[V((cx + a * p, cy + b * q, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, p, q in prof], CARVED, C(CARVED, .06), (X, Y, Z))
    for s in (-1, 1):                                      # bronze boss front and back, iron pins at neck and foot
        m.boss((cx, cy + s * (bez(.155, .165, .228, .55) - .012), 3.045), Y * s, .040, .030, BRONZE, C(BRONZE, .04), rosette=8)
        for q, z in ((-.055, 2.75), (.055, 2.75), (0, .52)):
            m.boss((cx + q, cy + s * .139, z), Y * s, .013, .010, IRON, M[IRON], 8)
    m.done()
    ubox('Post_Foot', (cx - .20, 0, -.30), (cx + .20, .40, .44))
    ubox('Post_Shaft', (cx - .14, .06, .44), (cx + .14, .34, 2.80))
    ucx('Post_Capital', [(cx + a * w, cy + b * d, z) for a in (-1, 1) for b in (-1, 1) for w, d, z in ((.18, .18, 2.795), (.49, .245, 3.18), (.49, .245, 3.26))])


def head_beam():
    m = Mesh('Head_Beam', COL['Timber_Frame'])
    ends = [0.0, 3.70, 7.20, 10.70, 14.415]
    for a, b in zip(ends, ends[1:]):
        m.beam((a + .0015, .20, 3.38), (b - .0015, .20, 3.38), .30, .239, WOOD, C(WOOD, .07), ch=.016, segs=5, jit=.0018)
        # carved lower fascia bead on the drawn line at Z 3.30
        m.beam((a + .012, .049, 3.302), (min(b, 14.39) - .012, .049, 3.302), .014, .016, CARVED, C(CARVED, .05), ch=.005)
    for cx in POSTS:
        for q in (-.09, .09):
            for y, n in ((.050, -Y), (.350, Y)):
                m.boss((cx + q, y, 3.415), n, .017, .013, IRON, M[IRON], 8)
    # tongues that engage the end posts with the walls behind
    for lo, hi in (((.10, .335, .441), (.30, .405, 2.79)), ((14.10, .335, .441), (14.30, .405, 2.79)), ((14.335, .10, .441), (14.405, .30, 2.79))):
        m.box(lo, hi, WOOD, C(WOOD), ch=.004)
    m.done()
    ubox('Head_Beam', (0, .05, 3.26), (14.4, .35, 3.70))


# ================================================================ roof timbers
CORNERS = ((0, 0, 1, 1), (18, 0, -1, 1), (0, 7, 1, -1), (18, 7, -1, -1))


def ring_beams():
    m = Mesh('Ring_Beam_And_Rafter_Plate', COL['Roof_Timbers'])
    g = .0915
    xs = [.05] + [q for t in TRUSS for q in (t - g, t + g)] + [17.95]
    for a, b in zip(xs[::2], xs[1::2]):                    # between the transverse ties
        for y in (.20, 6.80):
            m.beam((a, y, 3.60), (b, y, 3.60), .26 if y < 1 else .30, .206, WOOD, C(WOOD, .08), ch=.010, segs=3, jit=.0015)
    for x in (.20, 17.80):
        m.beam((x, .335, 3.60), (x, 6.645, 3.60), .30, .206, WOOD, C(WOOD, .08), ch=.010, segs=4, jit=.0015)
    # rafter plate, upper face cut to the roof slope, mitred at the corners
    r2 = math.sqrt(.5)
    y0, y1 = .08, .32
    prof = [(y0, 3.698), (y1, 3.698), (y1, under(y1) + .001), (y0, under(y0) + .001)]
    for o, eu, en, L in ((V((0, 0, 0)), X, Y, 18), (V((18, 0, 0)), Y, -X, 7), (V((18, 7, 0)), -X, -Y, 18), (V((0, 7, 0)), -Y, X, 7)):
        n = max(2, int(L / 3.5))
        for i in range(n):
            vs = [o + eu * u + en * d + Z * z for u in (L * i / n, L * (i + 1) / n) for d, z in prof]
            vs, fs = K.oriented(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], sum(vs, V()) / 8)
            if i == 0:
                vs, fs = K.clip_poly(vs, fs, o, (eu - en) * r2)
            if i == n - 1:
                vs, fs = K.clip_poly(vs, fs, o + eu * L, (-eu - en) * r2)
            m.add(vs, fs, WOOD, C(WOOD, .08), (eu, en, Z), orient=False)
    for cx, cy, sx, sy in CORNERS:                         # dragon ties lock the hip corners
        m.beam((cx + sx * 1.42, cy + sy * .24, 3.60), (cx + sx * .24, cy + sy * 1.42, 3.60), .12, .14, WOOD, C(WOOD), ch=.008)
    m.done()


def trusses():
    for i, x in enumerate(TRUSS):
        m = Mesh('Truss_%d' % (i + 1), COL['Roof_Timbers'])
        m.beam((x, -.07, 3.60), (x, 7.07, 3.60), .18, .206, WOOD, C(WOOD, .06), ch=.012, segs=6, jit=.002)
        m.beam((x, 3.5, 3.478), (x, 3.5, 5.36), .20, .20, WOOD, C(WOOD, .06), up=Y, ch=.012, segs=4, jit=.0015)
        for s in (1, -1):
            def P(d, h):
                return V((x, 3.5 + s * (d - 3.5), crest(d) + h / CO))
            m.beam(P(.37, -.296), P(3.41, -.296), .15, .12, WOOD, C(WOOD, .07), up=V((0, -s * SI, CO)), ch=.009, segs=3, jit=.0015)
            m.beam((x, 3.5 - s * .085, 3.78), (x, 3.5 - s * 1.80, 4.61), .12, .13, WOOD, C(WOOD, .07), ch=.008, segs=2, jit=.0015)
        for sx in (-1, 1):                                 # forged strap holding king post to tie, with pins
            m.box((x + sx * .1035 - .004, 3.474, 3.47), (x + sx * .1035 + .004, 3.526, 4.02), IRON, M[IRON], ch=.0015)
            for z in (3.60, 3.76, 3.96):
                m.boss((x + sx * .1075, 3.5, z), X * sx, .013, .010, IRON, M[IRON], 8)
            for y in (.52, 6.48):
                m.boss((x + sx * .090, y, 3.60), X * sx, .012, .010, IRON, M[IRON], 8)
            for y in (1.77, 5.23):
                m.boss((x + sx * .0745, y, crest(1.77) - .33), X * sx, .012, .010, IRON, M[IRON], 8)
        m.box((x - .1075, 3.474, 3.466), (x + .1075, 3.526, 3.474), IRON, M[IRON], ch=.0015)
        if i == 3:                                         # boarded gable closes the tack room roof space
            y = .42
            while y < 6.55:
                w = min(RNG.uniform(.20, .27), 6.58 - y)
                d0, d1 = min(y, 7 - y), min(y + w, 7 - y - w)
                poly = [(y + .001, 3.69), (y + w - .001, 3.69), (y + w - .001, under(d1) + .03), (y + .001, under(d0) + .03)]
                if y < 3.5 < y + w:
                    poly.insert(3, (3.5, under(3.5) + .03))
                m.prism(poly, (V((x, 0, 0)), Y, Z, X), .101, .126, BOARD, C(BOARD, .14), ch=.003, axes=(Z, Y, X))
                y += w
        m.done()
        ubox('Truss_Tie', (x - .09, 0, 3.50), (x + .09, 7, 3.70))
        ubox('Truss_King', (x - .10, 3.4, 3.70), (x + .10, 3.6, 5.33))


SLOPES = {  # corner, along eave, inward, eave length
    'Front': (V((-.7, -.7, 3.8)), X, Y, 19.4), 'Right': (V((18.7, -.7, 3.8)), Y, -X, 8.4),
    'Rear': (V((18.7, 7.7, 3.8)), -X, -Y, 19.4), 'Left': (V((-.7, 7.7, 3.8)), -Y, X, 8.4)}


def slope_frame(k):
    o, eu, ed, L = SLOPES[k]
    es, n = ed * CO + Z * SI, -ed * SI + Z * CO
    r2 = math.sqrt(.5)
    return o, eu, es, n, L, [(o, (eu - ed) * r2), (o + eu * L, (-eu - ed) * r2)]


def rafters_boards():
    for k in SLOPES:
        o, eu, es, n, L, clip = slope_frame(k)

        def at(u, s, h):
            return o + eu * u + es * s + n * h
        m = Mesh('Rafters_' + k, COL['Roof_Timbers'])
        hm, hd = (H_RAFT_T + H_RAFT_B) / 2, H_RAFT_T - H_RAFT_B
        cnt = round(L / .40)
        us = [L * (i + .5) / cnt for i in range(cnt)]
        for u in us:
            m.beam(at(u, .075, hm), at(u, SLEN + .02, hm), .10, hd, RAFTER, C(RAFTER, .13, .04), up=n, ch=.007, segs=3, jit=.0025, clip=clip)
        u0 = 2.47                                          # purlins at the strut heads
        cuts = [u0 - .05, L - u0 + .05]
        if L > 10:
            ts = TRUSS if k == 'Front' else [18 - t for t in reversed(TRUSS)]
            cuts = cuts[:1] + [q for t in ts for q in (t + .7 - .074, t + .7 + .074)] + cuts[1:]
        for a, b in zip(cuts[::2], cuts[1::2]):
            m.beam(at(a, u0 / CO, -.296), at(b, u0 / CO, -.296), .13, .118, RAFTER, C(RAFTER, .1), up=n, ch=.009, segs=2, jit=.0015, clip=clip)
        m.done()
        b = Mesh('Roof_Boards_' + k, COL['Roof_Timbers'])
        s, row = .055, 0
        while s < SLEN - .03:
            w = min(RNG.uniform(.17, .23), SLEN - .015 - s)
            joints = [0.] + [us[i] for i in range(4 + row % 3 * 3, cnt - 3, 9)] + [L]
            for p, q in zip(joints, joints[1:]):
                hb = (H_BOARD_T + H_RAFT_T) / 2 + RNG.uniform(-.0015, .0015)
                b.beam(at(p + .001, s + w / 2, hb), at(q - .001, s + w / 2, hb), w - .004, .024, BOARD, C(BOARD, .15, .04), up=n, ch=.003, clip=clip)
            s += w
            row += 1
        b.beam(at(.05, .062, -.094), at(L - .05, .062, -.094), .035, .030, BOARD, C(BOARD), up=n, ch=.004, clip=clip)     # tilting fillet
        b.done()
    m = Mesh('Hip_And_Ridge_Timbers', COL['Roof_Timbers'])
    for cx, cy, sx, sy in CORNERS:
        def P(d):
            return V((cx + sx * d, cy + sy * d, crest(d) - .294))
        dr = (P(3.5) - P(0)).normalized()
        side = dr.cross(Z).normalized()
        m.beam(P(-.60), P(3.47), .14, .245, WOOD, C(WOOD, .07), up=side.cross(dr), ch=.010, segs=5, jit=.0015)
    for a, b in ((3.42, 7.2), (7.2, 10.7), (10.7, 14.58)):
        m.beam((a + .001, 3.5, 5.425), (b - .001, 3.5, 5.425), .15, .20, WOOD, C(WOOD, .07), ch=.010, segs=3, jit=.0015)
    m.done()


# ================================================================ roof tiles
def tile_tint(mat):
    c = C(mat, .17, .06)
    r = RNG.random()
    if r < .13:
        return lerp(c, srgb('#D9A078'), .5)
    if r < .24:
        return lerp(c, srgb('#84493A'), .5)
    if r < .29:
        return lerp(c, srgb('#B9A68C'), .4)
    return c


def strips(k, seg):
    fs = []
    for i in range(seg):
        fs += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 2 * k + i + 1, i + 1, i), (3 * k + i, 3 * k + i + 1, 2 * k + i + 1, 2 * k + i)]
    return fs


def arch_tile(m, at, L, r0, r1, z0, z1, th, mat, col, axes, clip=(), seg=7, full=False):
    """Tapered half-round tile. at(u,s,h). r0,z0 at the open lower end, r1,z1 at the tucked upper end."""
    vs, dep = [], 1. if full else .16
    A = [math.pi * i / seg for i in range(seg + 1)]
    for r, z, s in ((r0, z0, 0), (r1, z1, L), (r0 - th, z0, 0), (r0 - th + (r1 - r0) * dep, z0 + (z1 - z0) * dep, L * dep)):
        vs += [at(-r * math.cos(a), s, z + r * math.sin(a)) for a in A]
    k, fs = seg + 1, strips(seg + 1, seg)
    if full:                                               # bed edges, seen from below at the eave
        fs += [(0, k, 3 * k, 2 * k), (k + seg, seg, 2 * k + seg, 3 * k + seg)]
    a, b, c = vs[seg // 2], vs[seg // 2 + 1], vs[k + seg // 2 + 1]
    if (b - a).cross(c - a).dot(a - at(0, L / 2, (z0 + z1) / 2)) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    for p in clip:
        vs, fs = K.clip_poly(vs, fs, *p)
    m.add(vs, fs, mat, col, axes, orient=False)


def pan_tile(m, at, L, w, z0, z1, th, mat, col, axes, clip, full):
    seg, sag, vs = 6, .040, []
    xs = [-w + 2 * w * i / seg for i in range(seg + 1)]
    for s, z, t in ((0, z0, th), (L, z1, th), (0, z0, 0), (L if full else .05, z1 if full else z0, 0)):
        vs += [at(x, s, z + sag * (x / w) ** 2 + t) for x in xs]
    k, fs = seg + 1, strips(seg + 1, seg)
    if full:
        fs += [(0, k, 3 * k, 2 * k), (k + seg, seg, 2 * k + seg, 3 * k + seg)]
    if (vs[1] - vs[0]).cross(vs[k] - vs[0]).dot(axes[2]) < 0:
        fs = [tuple(reversed(f)) for f in fs]
    for p in clip:
        vs, fs = K.clip_poly(vs, fs, *p)
    m.add(vs, fs, mat, col, axes, orient=False)


ROWS, LAP = 13, .072
EXPO = (SLEN - .012) / ROWS


def tiles():
    TL = EXPO + LAP
    for k in SLOPES:
        o, eu, es, n, L, clip = slope_frame(k)
        top = (o + es * (SLEN - .012), -es)
        cm, pm = Mesh('Tiles_Cover_' + k, COL['Roof_Tiles'], 50), Mesh('Tiles_Pan_' + k, COL['Roof_Tiles'], 50)
        cols = round(L / .259)
        p = L / cols
        for r in range(ROWS):
            s0 = r * EXPO
            for q in range(2 * cols + 1):
                u, kind = q * p / 2, q % 2
                if min(u, L - u) + .13 < s0 * CO - .02:
                    continue
                ju, ja = RNG.uniform(-.004, .004), RNG.uniform(-.012, .012)
                js = RNG.uniform(-.006, .006) if r else RNG.uniform(0, .004)
                jh = RNG.uniform(-.002, .002) - .0025

                def at(a, s, h):
                    return o + eu * (u + ju + a + ja * s) + es * (s0 + js + s) + n * (h + jh)
                cl = [] if min(u, L - u) - .14 > (s0 + TL) * CO else list(clip)
                if r == ROWS - 1:
                    cl.append(top)
                if kind:
                    pan_tile(pm, at, TL, .115, -.088, -.102, .013, PAN, tile_tint(PAN), (es, eu, n), cl, r == 0)
                    continue
                arch_tile(cm, at, TL, .084, .070, -.084, -.094, .014, COVER, tile_tint(COVER), (es, eu, n), cl, 7, r == 0)
                if r == 0 and .1 < u < L - .1:             # pale mortar plug in the eave covers
                    pts = [at(-.069 * math.cos(math.pi * i / 6), .028, -.084 + .069 * math.sin(math.pi * i / 6)) for i in range(7)]
                    cm.add(pts, [tuple(range(7))], MORTAR, C(MORTAR, .12), (eu, n, es), ref=at(0, .2, -.06))
        cm.done()
        pm.done()
    m = Mesh('Tiles_Ridge_And_Hips', COL['Roof_Tiles'], 50)

    def run(p0, p1, r):
        d = p1 - p0
        Lt = d.length
        d.normalize()
        side = d.cross(Z).normalized()
        up = side.cross(d)
        cnt = round(Lt / .36)
        ex = Lt / cnt
        bed = [(-.108, -.02), (.108, -.02), (.102, .02), (.085, .045), (.045, .085), (0, .097), (-.045, .085), (-.085, .045), (-.102, .02)]
        m.loft([[p0 + d * s + side * a + up * (b - r) for a, b in bed] for s in (.03, Lt - .01)], MORTAR, C(MORTAR, .05), (d, side, up))
        for i in range(cnt):
            j, ja = RNG.uniform(-.004, .004), RNG.uniform(-.01, .01)

            def at(a, s, h):
                return p0 + d * (ex * i + s) + side * (a + j + ja * s) + up * h
            arch_tile(m, at, ex + (.06 if i < cnt - 1 else 0), r, r - .014, -r, -r - .007, .016, COVER, tile_tint(COVER), (d, side, up), (), 9, i == 0)
    run(V((3.50, 3.5, 5.80)), V((14.50, 3.5, 5.80)), .122)
    for cx, cy, sx, sy in CORNERS:
        def P(d):
            return V((cx + sx * d, cy + sy * d, crest(d) + .012))
        run(P(-.63), P(3.43), .118)
        e = P(-.63)
        dr = (P(3) - e).normalized()
        sd = dr.cross(Z).normalized()
        u_ = sd.cross(dr)
        m.add([e + dr * .03 + sd * (.100 * math.cos(math.pi * i / 8)) + u_ * (-.118 + .100 * math.sin(math.pi * i / 8)) for i in range(9)], [tuple(range(9))], MORTAR, C(MORTAR), (sd, u_, dr), ref=e + dr)
    for x in (3.5, 14.5):                                  # bedded knot where ridge and hips meet
        m.lathe((x, 3.5, 5.62), [(.160, 0), (.160, .08), (.148, .125), (.11, .158), (.06, .173), (0, .178)], COVER, C(COVER), 18)
    m.done()
    for k in SLOPES:
        o, eu, es, n, L, clip = slope_frame(k)
        ucx('Roof_' + k, [p + n * h for p in (o, o + eu * L, o + eu * (L - RUN) + es * SLEN, o + eu * RUN + es * SLEN) for h in (0, -.24)])


# ================================================================ wall collision
def wall_collision():
    def wall(name, o, eu, en, u0, u1, holes):
        for a, b, c, d in minus_rects((u0, u1, -.30, 3.70), holes):
            ucx(name, [o + eu * u + en * w + Z * z for u in (a, b) for w in (0, .40) for z in (c, d)])

    def vs(cs):
        return [(c - .17, c + .17, SILL, HEAD) for c in cs]
    wall('Wall_Left', V((0, 0, 0)), Y, X, .40, 6.6, vs(SIDE_V))
    wall('Wall_Rear', V((0, 7, 0)), X, -Y, 0, 18, vs(REAR_V))
    wall('Wall_Right', V((18, 0, 0)), Y, -X, 0, 6.6, vs(SIDE_V))
    wall('Wall_Partition', V((14, 0, 0)), Y, X, .40, 6.6, [])
    T = SPRING + R_RING
    # the doorway proxy follows the stop (R 0.65) and the wider rebate behind it (R 0.695)
    T = SPRING + R_RING
    for y0, y1, R in ((0, .282, R_OPEN), (.282, .40, .695)):
        for a, b, c, d in minus_rects((14.40, 17.6, -.30, 3.70), [(DOOR_X - R, DOOR_X + R, -1, T)]):
            ubox('Wall_Tack_Front', (a, y0, c), (b, y1, d))
        A = [math.pi * i / 12 for i in range(13)]
        for p, q in zip(A, A[1:]):
            a, b = [(DOOR_X + R * math.cos(t), SPRING + R * math.sin(t)) for t in (p, q)]
            ucx('Door_Arch', [(x, y, z) for y in (y0, y1) for x, z in (a, b, (a[0], T), (b[0], T))])


def build():
    for f in (lay_faces, corner_blocks, cores, vent_frames, door_surround, door, medallion, floors, bedding):
        f()
    for i, x in enumerate(POSTS):
        post(i, x)
    for f in (head_beam, ring_beams, trusses, rafters_boards, tiles, wall_collision):
        f()
