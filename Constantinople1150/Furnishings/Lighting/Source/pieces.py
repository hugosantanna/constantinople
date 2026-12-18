"""The pieces of the lighting kit.  Each builder returns a Piece whose root
empty sits at the suspension point (hanging pieces), the floor (standing
pieces) or the seat (glass lamps), with everything else parented to it."""
import bpy
import math
import random

from mathutils import Vector, Matrix

import kit as K
from kit import MeshB, X, Y, Z

MAT = {  # mesh key -> (material builder, smooth angle in degrees)
    'Bronze': (lambda: K.pbr('Bronze'), 62), 'BronzeRubbed': (lambda: K.pbr('BronzeRubbed'), 100),
    'Silver': (lambda: K.pbr('Silver'), 100), 'Iron': (lambda: K.pbr('Iron'), 100),
    'Wax': (lambda: K.pbr('Wax'), 100), 'WaxFloor': (lambda: K.pbr('Wax'), 100), 'Soot': (lambda: K.pbr('Soot'), 100),
    'Glass': (lambda: K.pbr('Glass', grime=False, glass=True), 75), 'Fill': (lambda: K.pbr('LampFill', grime=False), 60),
}


class Piece:
    def __init__(self, name, lod, hanging=True):
        self.name, self.lod, self.hanging = name, lod, hanging
        self.sfx = '' if lod == 0 else '_LOD1'
        self.coll = 'Kit' if lod == 0 else 'Kit_LOD1'
        self.root = bpy.data.objects.new(name + self.sfx, None)
        self.root.empty_display_size = 0.05
        K.collection(self.coll).objects.link(self.root)
        self.mb, self.objs, self.flames = {}, [], []
        self.lights = []       # (local position, watts) for the preview lights
        self.info = {}

    def m(self, key):
        if key not in self.mb:
            fn, ang = MAT[key]
            self.mb[key] = MeshB('%s_%s%s' % (self.name, key, self.sfx), fn(), math.radians(ang))
        return self.mb[key]

    def flame(self, mesh, M):
        ob = bpy.data.objects.new('Flame_%s_%02d%s' % (self.name, len(self.flames), self.sfx), mesh)
        K.collection(self.coll).objects.link(ob)
        ob.parent = self.root
        ob.matrix_local = M
        self.flames.append(ob)
        return ob

    def finish(self):
        for key, mb in self.mb.items():
            mb.xf = None
            if mb.f:
                self.objs.append(mb.build(parent=self.root, coll=self.coll))
        return self

    def all_objects(self):
        return [self.root] + self.objs + self.flames

    def tris(self):
        n = 0
        for o in self.objs + self.flames:
            n += sum(len(q.vertices) - 2 for q in o.data.polygons)
        return n


# ---------------------------------------------------------------- glass lamps
# Profiles in (r, z), z = 0 where the lamp rests on its ring.  'outer' runs up the
# outside, 'rim' over the lip, 'inner' down the inside.  zf: oil level (two
# variants); water: share of the filled height that is water under the oil;
# slope: dr/dz of the body at the seat (used to seat a larger or smaller lamp).
LAMPS = {
    'cone': dict(   # conical lamp with a knob stem; about 0.14 m tall
        outer=[(0, -0.103), (0.0085, -0.1012), (0.0150, -0.094), (0.0160, -0.087), (0.0122, -0.080), (0.0118, -0.072), (0.0205, -0.033),
               (0.0275, 0.0), (0.0355, 0.024), (0.0415, 0.033)],
        rim=[(0.0432, 0.0362), (0.0418, 0.0376)],
        inner=[(0.0392, 0.0325), (0.0333, 0.0235), (0.0255, 0.0), (0.0185, -0.033), (0.0098, -0.070), (0, -0.0735)],
        zf=(0.009, 0.017), water=0.50, slope=0.21, seat=0.0275, wick=11, far=(0, 3, 5, 7, 9, 10)),
    'goblet': dict(  # stemmed lamp: a cup on a solid stem with a bead; about 0.145 m tall
        outer=[(0, -0.086), (0.0062, -0.0848), (0.0108, -0.078), (0.0104, -0.071), (0.0068, -0.063), (0.0070, -0.018), (0.0105, -0.008),
               (0.0215, -0.003), (0.0275, 0.0), (0.0322, 0.009), (0.0348, 0.032), (0.0385, 0.054)],
        rim=[(0.0400, 0.0572), (0.0386, 0.0584)],
        inner=[(0.0360, 0.050), (0.0328, 0.030), (0.0300, 0.010), (0.0250, 0.0035), (0.0120, 0.0), (0, -0.0008)],
        zf=(0.033, 0.041), water=0.35, slope=0.9, seat=0.0275, wick=23, far=(0, 2, 4, 5, 8, 11, 12)),
    'cup': dict(     # bowl lamp with three loop handles
        outer=[(0, -0.040), (0.0125, -0.0393), (0.0225, -0.0345), (0.0305, -0.021), (0.0360, 0.0), (0.0405, 0.022), (0.0450, 0.036), (0.0500, 0.0438)],
        rim=[(0.0514, 0.0462), (0.0500, 0.0476)],
        inner=[(0.0470, 0.0420), (0.0424, 0.0335), (0.0382, 0.0205), (0.0338, 0.0), (0.0282, -0.0205), (0.0200, -0.0325), (0.0110, -0.0368), (0, -0.0372)],
        zf=(0.022, 0.029), water=0.40, slope=0.26, seat=0.036, wick=37, far=(0, 2, 4, 7, 8)),
}
WOB = {'cone': 0.020, 'goblet': 0.018, 'cup': 0.022}
_FLAME = {}


def _fill_profile(kind, level, grow=0.0):
    """Profile of what is in the glass with a v coordinate for each point:
    [(r, z, v_fill, v_glow)]; the last point is the surface at the wall."""
    sp = LAMPS[kind]
    up = sp['inner'][::-1]
    zb, zf = up[0][1], sp['zf'][level]
    zt = zb + sp['water'] * (zf - zb)

    def r_at(z):
        for (r0, z0), (r1, z1) in zip(up, up[1:]):
            if z <= z1 or (r1, z1) == up[-1]:
                t = (z - z0) / (z1 - z0) if z1 != z0 else 0
                return max(0.0, r0 + (r1 - r0) * min(max(t, 0), 1) - 0.0009 + grow)
        return 0.0
    mid = [z for (r, z) in up[1:] if zb + 0.004 < z < zf - 0.004 and abs(z - zt) > 0.004] if kind == 'cup' else []
    zs = sorted(set([zb + 0.0012] + mid + [zt - 0.0016, zt + 0.0016, zf]))
    pts = [(0.0, zb + 0.0005 - grow, 0.02, 0.0)]
    for z in zs:
        if z < zt:
            vf = 0.04 + 0.37 * (z - zb) / (zt - zb)
            vg = 0.43 * (z - zb) / (zt - zb)
        else:
            vf = 0.55 + 0.21 * (z - zt) / (zf - zt)
            vg = 0.50 + 0.32 * (z - zt) / (zf - zt)
        pts.append((r_at(z), z + (grow if z == zf else 0.0), vf, vg))
    return pts


def _wick_pos(kind, level):
    """Where the cork float lies on the oil: off centre, fixed per variant."""
    sp = LAMPS[kind]
    rr = random.Random(sp['wick'] + level)
    rs = _fill_profile(kind, level)[-1][0]
    a, d = rr.uniform(0, 6.283), rr.uniform(0.1, 0.45) * rs
    return d * math.cos(a), d * math.sin(a), sp['zf'][level]


def flame_teardrop(mb, base, lod, scale=1.0, lean=(0.0015, 0.0008)):
    """Flame, base to tip, mapped to the left half of Flame_Emissive."""
    prof = [(0.0, 0.0), (0.0040, 0.0035), (0.0058, 0.0095), (0.0046, 0.018), (0.0022, 0.028), (0.0, 0.037)]
    if lod:
        prof = [(0.0, 0.0), (0.0056, 0.008), (0.0034, 0.022), (0.0, 0.037)]
    prof = [(r * scale, z * scale) for r, z in prof]
    h = prof[-1][1]
    mb.lathe([(r, base[2] + z) for r, z in prof], 5 if lod == 0 else 3, c=(base[0], base[1]),
             bend=lambda z: (lean[0] * ((z - base[2]) / h) ** 2 * scale * 3, lean[1] * ((z - base[2]) / h) ** 2 * scale * 3),
             vseg=[(prof[k][1] / h, prof[k + 1][1] / h) for k in range(len(prof) - 1)], uspan=0.40, u0=0.05)


def flame_mesh(kind, level, lod, segs=6):
    """Shared mesh of one lit lamp: the flame and the glowing oil and water."""
    key = (kind, level, lod, segs)
    if key in _FLAME:
        return _FLAME[key]
    mb = MeshB('FlameMesh_%s%d_%d%s' % (kind, level, segs, '_LOD1' if lod else ''), K.flame_material(), math.radians(75))
    if kind == 'candle':
        flame_teardrop(mb, (0, 0, 0), lod, scale=1.75)
    else:
        fp = _fill_profile(kind, level, grow=0.00045)
        prof = [(r, z) for (r, z, vf, vg) in fp] + [(0.0, fp[-1][1])]
        vseg = [(fp[k][3], fp[k + 1][3]) for k in range(len(fp) - 1)] + [(0.86, 1.0)]
        mb.lathe(prof, segs, wob=WOB[kind], seed=7, vseg=vseg, uspan=0.40, u0=0.55)
        wx, wy, zf = _wick_pos(kind, level)
        flame_teardrop(mb, (wx, wy, zf + 0.0085), lod)
    ob = mb.build(coll='Kit')
    me = ob.data
    bpy.data.objects.remove(ob)
    me.use_fake_user = True
    _FLAME[key] = me
    return me


def lamp(p, kind, M, seed=0, lit=True, level=0, filled=True, fine=False):
    """Add one glass lamp to piece p at matrix M (seat at the local origin)."""
    lod = p.lod
    sp = LAMPS[kind]
    rr = random.Random(seed)
    segs = (16 if fine else 8) if lod == 0 else 6       # fine: a lamp that is seen close
    fsegs = (8 if fine else 6) if lod == 0 else 5
    gl = p.m('Glass')
    gl.xf = M
    zf = sp['zf'][level]
    inner = [q for q in sp['inner'] if q[1] > zf - 0.003] if filled else sp['inner']        # below the oil the inside wall cannot be seen
    if filled:
        (ra, za), (rb, zb_) = sp['inner'][len(inner) - 1], sp['inner'][len(inner)]
        t = (za - (zf - 0.003)) / (za - zb_)
        inner = inner + [(ra + (rb - ra) * t, zf - 0.003)]
    prof = sp['outer'] + sp['rim'] + (inner if lod == 0 else [])
    if lod:
        prof = [prof[i] for i in sp['far']]            # outside only, thinned
    zlo, zhi = prof[0][1], max(z for r, z in prof)
    vs = [(z - zlo) / (zhi - zlo) for r, z in prof]
    gl.lathe(prof, segs, wob=WOB[kind], zwob=0.0014, seed=7, vseg=list(zip(vs, vs[1:])), uspan=2, u0=rr.random())
    if kind == 'cup':
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.4
            c, s = math.cos(a), math.sin(a)
            hp = [(0.0492, 0.0425), (0.0560, 0.0400), (0.0600, 0.0300), (0.0560, 0.0180), (0.0420, 0.0200)]
            if lod:
                hp = [hp[0], hp[2], hp[4]]
            gl.tube([(r * c, r * s, z) for r, z in hp], 0.0024, sides=4 if lod == 0 else 3, uv=(0, 0.3, 0.55, 0.85))
    gl.xf = None
    if not filled:
        return
    fl = p.m('Fill')
    fl.xf = M
    fp = _fill_profile(kind, level)
    fprof = [(r, z) for (r, z, vf, vg) in fp] + [(0.0, fp[-1][1])]
    fl.lathe(fprof, fsegs, wob=WOB[kind], seed=7, vseg=[(fp[k][2], fp[k + 1][2]) for k in range(len(fp) - 1)] + [(0.80, 0.85)], uspan=1)
    wx, wy, zf = _wick_pos(kind, level)
    if lod:
        fl.xf = None
        if lit:
            p.flame(flame_mesh(kind, level, lod, fsegs), M)
        return
    fl.lathe([(0.0066, zf - 0.0006), (0.0066, zf + 0.0026), (0.0, zf + 0.0028)], 5 if lod == 0 else 4, c=(wx, wy), vseg=[(0.90, 0.90), (0.90, 0.915)], uspan=1)
    fl.tube([(wx, wy, zf + 0.002), (wx + 0.0006, wy, zf + 0.0065), (wx + 0.0018, wy + 0.0005, zf + 0.0105)], 0.0013, sides=3, uv=(0, 1, 0.96, 0.99))
    fl.xf = None
    if lit:
        p.flame(flame_mesh(kind, level, lod, fsegs), M)


def seat_matrix(kind, pos, rr, tilt=0.05, scale=(0.94, 1.05)):
    """Each lamp sits a little askew, turned at random and blown to its own size."""
    s = rr.uniform(*scale)
    lift = LAMPS[kind]['seat'] * (s - 1) / LAMPS[kind]['slope']
    M = Matrix.Translation(Vector(pos) + Vector((0, 0, lift)))
    M = M @ Matrix.Rotation(rr.uniform(0, 6.283), 4, 'Z') @ Matrix.Rotation(rr.uniform(-tilt, tilt), 4, 'X') @ Matrix.Rotation(rr.uniform(-tilt, tilt), 4, 'Y')
    return M @ Matrix.Scale(s, 4)


def glass_lamp(kind, name, lod):
    p = Piece(name, lod, hanging=False)
    lamp(p, kind, Matrix.Identity(4), seed=5, lit=True, level=1, fine=True)
    p.lights = [((0.02, -0.03, LAMPS[kind]['zf'][1] + 0.16), 1.2)]
    return p.finish()


# ---------------------------------------------------------------- suspension of the polykandela
def lug_ring(mb, d, MP, i, lod):
    """The ring that passes through hole i of a plate and round its edge.
    Returns the point under the top of the ring where a chain ends."""
    (x, y), (ox, oy) = d['lugs'][i], d['lug_out'][i]
    r, bar = d['lug_ring']
    out = (MP.to_3x3() @ Vector((ox, oy, 0))).normalized()
    c = MP @ Vector((x + ox * d['lug_off'], y + oy * d['lug_off'], 0.001))
    K.ring_link(mb, c, out.cross(Z), r, bar, lod)
    return c + Vector((0, 0, r - bar / 2))


def suspension(p, d, MP0, rise, seed, spacer_sets):
    """From the origin down: a ring, a short forged iron chain, an S-link, the
    pierced suspension plate, a gathering ring and one chain to each lug of
    the plate.  MP0 is the plate matrix without its height.  Returns the
    plate matrix."""
    lod = p.lod
    rr = random.Random(seed)
    iron, rub, br = p.m('Iron'), p.m('BronzeRubbed'), p.m('Bronze')
    K.ring_link(iron, (0, 0, -0.034), Y, 0.030, 0.009, lod, sides=5, squash=1.08)
    z = -0.034 - 0.030 * 1.08 + 0.0045
    n = K.hang_chain(iron, (0, 0, z), (0, 0, z - 0.232), 'large', seed=seed, lod=lod, ref=X, roll0=0.0, jitter=0.5)
    z -= 0.232
    yaw_s = 0.0 if (n - 1) % 2 == 0 else math.pi / 2
    seat = K.s_link(iron, (0, 0, z), size=0.085, d=0.0078, lod=lod, yaw=yaw_s)
    yaw_w = yaw_s + math.pi / 2
    cz = seat.z - 0.090
    br.plate('wheel', lod, Matrix.Translation((0, 0, cz)) @ Matrix.Rotation(yaw_w, 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
    rg, bar = 0.030, 0.0068
    axis = Matrix.Rotation(yaw_w, 3, 'Z') @ X          # the gathering ring passes through the lower eye
    zr = cz - 0.090 + bar / 2 - rg * 1.1
    K.ring_link(rub, (0, 0, zr), axis, rg, bar, lod, squash=1.1)
    side = axis.cross(Z).normalized()
    zp = zr - rg * 1.1 - rise
    MP = Matrix.Translation((0, 0, zp)) @ MP0
    ends = [lug_ring(rub, d, MP, i, lod) for i in range(len(d['lugs']))]
    order = sorted(range(len(ends)), key=lambda i: ends[i].dot(side))
    for slot, i in enumerate(order):                    # the chains sit side by side along the bottom of the ring
        t = (slot - (len(order) - 1) / 2) * 0.0085
        top = Vector((0, 0, zr)) + side * t + Vector((0, 0, -math.sqrt((rg * 1.1) ** 2 - t * t) + bar / 2))
        K.hang_chain(rub, top, ends[i], 'medium', seed=seed * 10 + i, lod=lod, twist=rr.uniform(-0.09, 0.09),
                     bow=(rr.uniform(-0.006, 0.006), rr.uniform(-0.006, 0.006), 0), spacers=spacer_sets[i % len(spacer_sets)], spacer_mb=br)
    return MP


def polykandelon(name, design, lod, seed, rise, kinds, missing, unlit, spacer_sets):
    p = Piece(name, lod)
    rr = random.Random(seed)
    d = K.design(design)
    MP0 = Matrix.Rotation(math.radians(rr.uniform(0.6, 1.3)), 4, Vector((math.cos(seed), math.sin(seed), 0)))
    MP = suspension(p, d, MP0, rise, seed, spacer_sets)
    p.m('Bronze').plate(design, lod, MP, buckle=0.0035, seed=seed)
    top = d['t'] / 2 + 0.0022
    n = 0
    for i, (x, y) in enumerate(d['lamps']):
        kind = kinds(i)
        M = MP @ seat_matrix(kind, (x, y, top), rr)
        level = rr.choice((0, 1))
        if i in missing:
            continue
        lamp(p, kind, M, seed=seed * 100 + i, lit=i not in unlit, level=level)
        n += 1
    zp = MP.translation.z
    p.info = dict(lamps=n, lit=len(p.flames), plate_z=zp)
    R = max(math.hypot(x, y) for x, y in d['lamps'])
    p.lights = [((0.03, 0.02, zp + 0.46), 30.0)]
    return p.finish()


def polykandelon_disc(lod):
    """Round polykandelon, 1.0 m, 25 holes: one lamp is missing and two are out."""
    return polykandelon('Polykandelon_Disc', 'disc', lod, seed=3, rise=0.92,
                        kinds=lambda i: 'goblet' if 0 < i <= 8 else 'cone', missing=(14,), unlit=(5, 19),
                        spacer_sets=[(0.30, 0.62), (0.44, 0.76), (0.22, 0.55)])


def polykandelon_cross(lod):
    """Cross polykandelon, 1.14 m, 21 holes: one lamp is missing and two are out."""
    return polykandelon('Polykandelon_Cross', 'cross', lod, seed=8, rise=0.80,
                        kinds=lambda i: 'cone' if i % 5 in (1, 2) or i == 0 else 'goblet', missing=(9,), unlit=(3, 17),
                        spacer_sets=[(0.50,), (0.34, 0.70), (0.58,), (0.40,)])


# ---------------------------------------------------------------- single lamps
def lamp_silver_dish(lod):
    """A silver pan 'like a balance pan' on three twisted chains with a glass
    cup of oil in the middle (Paul the Silentiary), 0.34 m across."""
    p = Piece('Lamp_SilverDish', lod)
    rr = random.Random(21)
    sv = p.m('Silver')
    K.ring_link(sv, (0, 0, -0.016), Y, 0.014, 0.0045, lod)
    seat = K.s_link(sv, (0, 0, -0.030 + 0.00225), size=0.05, d=0.0042, lod=lod, yaw=math.pi / 2)
    zr = seat.z + 0.002 - 0.012
    K.ring_link(sv, (0, 0, zr), Y, 0.012, 0.004, lod)
    g = Vector((0, 0, zr - 0.012 + 0.002))
    z0 = g.z - 0.50                                     # rim of the pan
    MB = Matrix.Translation((0, 0, z0)) @ Matrix.Rotation(math.radians(1.6), 4, 'X')
    sv.xf = MB
    prof = [(0.0372, -0.0585), (0.060, -0.0575), (0.085, -0.052), (0.110, -0.043), (0.135, -0.030), (0.156, -0.013), (0.168, -0.001),
            (0.1725, 0.0025), (0.1705, 0.0060), (0.1655, 0.0048),
            (0.154, -0.009), (0.134, -0.026), (0.110, -0.039), (0.085, -0.048), (0.060, -0.0535), (0.048, -0.0545),
            (0.0445, -0.046), (0.0415, -0.0425), (0.0372, -0.0445), (0.0372, -0.0585)]
    if lod:
        prof = [q for i, q in enumerate(prof) if i not in (2, 4, 8, 11, 13, 16)]
    sv.lathe(prof, 42 if lod == 0 else 14, wob=0.010, zwob=0.004, seed=4, lobes=(14, 0.010, 0.056, 0.160) if lod == 0 else None)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        lug = Vector((0.169 * math.cos(a), 0.169 * math.sin(a), 0.0115))
        sv.xf = MB
        K.ring_link(sv, lug, Vector((-math.sin(a), math.cos(a), 0)), 0.0085, 0.0036, lod, sides=3)
        sv.xf = None
        K.hang_chain(sv, g + X * (0.006 * (k - 1)), MB @ (lug + Vector((0, 0, 0.0085 - 0.0018))), 'twist', seed=30 + k, lod=lod,
                     twist=rr.uniform(-0.25, 0.25), bow=(rr.uniform(-0.004, 0.004), rr.uniform(-0.004, 0.004), 0))
    M = MB @ seat_matrix('cup', (0, 0, -0.0425), rr, tilt=0.03, scale=(1.0, 1.0))
    lamp(p, 'cup', M, seed=44, lit=True, level=1, fine=True)
    p.info = dict(lamps=1, lit=1, plate_z=z0)
    p.lights = [((0.02, -0.02, z0 + 0.16), 2.4)]
    return p.finish()


def lamp_glass_single(lod):
    """One conical glass lamp in a bronze ring holder on three fine chains."""
    p = Piece('Lamp_GlassSingle', lod)
    rr = random.Random(55)
    rub, br = p.m('BronzeRubbed'), p.m('Bronze')
    K.ring_link(rub, (0, 0, -0.0115), Y, 0.010, 0.0034, lod)
    seat = K.s_link(rub, (0, 0, -0.0215 + 0.0017), size=0.036, d=0.0032, lod=lod, yaw=math.pi / 2)
    zr = seat.z + 0.0015 - 0.009
    K.ring_link(rub, (0, 0, zr), Y, 0.009, 0.003, lod)
    g = Vector((0, 0, zr - 0.009 + 0.0015))
    zp = g.z - 0.30
    d = K.design('holder')
    MP = Matrix.Translation((0, 0, zp)) @ Matrix.Rotation(math.radians(1.5), 4, 'Y')
    br.plate('holder', lod, MP)
    for i in range(3):
        end = lug_ring(rub, d, MP, i, lod)
        K.hang_chain(rub, g + X * (0.004 * (i - 1)), end, 'rod', seed=60 + i, lod=lod, twist=rr.uniform(0.2, 0.9),
                     bow=(rr.uniform(-0.003, 0.003), rr.uniform(-0.003, 0.003), 0))
    M = MP @ seat_matrix('cone', (0, 0, d['t'] / 2 + 0.0015), rr, tilt=0.03, scale=(1.0, 1.0))
    lamp(p, 'cone', M, seed=66, lit=True, level=1, fine=True)
    p.info = dict(lamps=1, lit=1, plate_z=zp)
    p.lights = [((0.02, -0.02, zp + 0.20), 1.8)]
    return p.finish()


# ---------------------------------------------------------------- standing candelabrum
def candelabrum(lod):
    """Standing bronze candelabrum after Met 56.15.2 (1.37 m), enlarged to
    1.56 m to the tip of the pricket: domed tripod foot on paws, baluster
    stem, drip pan, pricket with a burnt-down beeswax candle."""
    p = Piece('Candelabrum_Standing', lod, hanging=False)
    rr = random.Random(77)
    br, rub, wax, soot = p.m('Bronze'), p.m('BronzeRubbed'), p.m('Wax'), p.m('Soot')

    def bend(z):                                        # the stem has taken a slight bow and lean
        t = z / 1.4
        return (0.006 * t + 0.004 * math.sin(math.pi * t), -0.004 * t * t)
    low = [(0.070, 0.050), (0.088, 0.045), (0.104, 0.044), (0.109, 0.050), (0.105, 0.057), (0.097, 0.061), (0.090, 0.080), (0.070, 0.102), (0.044, 0.117),
           (0.028, 0.124), (0.023, 0.134), (0.030, 0.142), (0.036, 0.158), (0.031, 0.174), (0.018, 0.186), (0.016, 0.198), (0.027, 0.210),
           (0.031, 0.224), (0.024, 0.238), (0.0175, 0.246), (0.0205, 0.252), (0.0175, 0.258)]
    stem = [(0.0175, 0.258), (0.0172, 0.38), (0.0168, 0.50), (0.0165, 0.62), (0.0162, 0.735), (0.021, 0.742), (0.034, 0.756), (0.0375, 0.772),
            (0.033, 0.788), (0.020, 0.800), (0.0160, 0.808), (0.0188, 0.814), (0.0158, 0.820), (0.0155, 0.94), (0.0151, 1.06), (0.0146, 1.19),
            (0.019, 1.196), (0.028, 1.208), (0.030, 1.222), (0.024, 1.236), (0.014, 1.246), (0.013, 1.262)]
    pan = [(0.013, 1.262), (0.030, 1.272), (0.090, 1.282), (0.128, 1.290), (0.136, 1.296), (0.1395, 1.302), (0.1375, 1.3075), (0.132, 1.305),
           (0.124, 1.296), (0.085, 1.290), (0.034, 1.288)]
    top = [(0.034, 1.288), (0.032, 1.293), (0.031, 1.325), (0.034, 1.329), (0.030, 1.334), (0.020, 1.340), (0.017, 1.352), (0.023, 1.362),
           (0.024, 1.374), (0.016, 1.386), (0.009, 1.392)]
    if lod:
        low = low[1::2] + [low[-1]]
        stem = [q for i, q in enumerate(stem) if i in (0, 2, 4, 6, 7, 8, 10, 13, 15, 17, 18, 20, 21)]
        pan = [q for i, q in enumerate(pan) if i not in (1, 4, 6)]
        top = top[::2]
    br.lathe(low, 20 if lod == 0 else 8, wob=0.012, seed=1, bend=bend)
    br.lathe(stem, 12 if lod == 0 else 6, wob=0.012, seed=2, bend=bend)
    rub.lathe(pan, 26 if lod == 0 else 10, wob=0.012, zwob=0.0045, seed=3, bend=bend)
    br.lathe(top, 10 if lod == 0 else 5, wob=0.015, seed=4, bend=bend)
    bx, by = bend(1.40)
    p.m('Iron').tube([(bx, by, 1.385), (bx + 0.001, by, 1.47), (bx + 0.0035, by + 0.001, 1.56)], 0.0075, sides=4, rf=lambda t: 1.0 - 0.85 * t)
    # three legs on paws, none quite alike
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.35 + rr.uniform(-0.07, 0.07)
        c, s = math.cos(a), math.sin(a)
        reach = 0.128 + rr.uniform(-0.004, 0.006)
        path = [(0.078, 0.066), (0.100, 0.060), (0.116, 0.046), (reach - 0.004, 0.030), (reach, 0.018)]
        if lod:
            path = [path[0], path[2], path[4]]
        br.tube([(r * c, r * s, z) for r, z in path], 0.0125, sides=6 if lod == 0 else 4, rf=lambda t: 1.15 - 0.25 * math.sin(math.pi * t), n0=(0, 0, 1))
        br.xf = Matrix.Translation(((reach + 0.006) * c, (reach + 0.006) * s, 0.0125)) @ Matrix.Rotation(a, 4, 'Z')
        br.ball((0, 0, 0), 0.0185, segs=8 if lod == 0 else 5, rings=5 if lod == 0 else 3, squash=(1.25, 1.0, 0.68))
        if lod == 0:
            for j in (-1, 0, 1):
                br.ball((0.019, 0.0105 * j, -0.004), 0.0075, segs=5, rings=3, squash=(1.3, 0.9, 0.9))
        br.xf = None
    # the candle: beeswax, burnt down to a stub, its top melted into a cup
    cb = bend(1.45)
    cb = (cb[0] + 0.002, cb[1] - 0.001)
    cand = [(0.031, 1.368), (0.027, 1.380), (0.0232, 1.398), (0.0226, 1.47), (0.0220, 1.545), (0.0228, 1.560), (0.0205, 1.562), (0.013, 1.553), (0.0, 1.551)]
    wax.lathe(cand, 14 if lod == 0 else 6, c=cb, wob=0.025, zwob=0.004, seed=9)
    soot.tube([(cb[0], cb[1], 1.550), (cb[0] + 0.0008, cb[1], 1.558), (cb[0] + 0.0028, cb[1] + 0.001, 1.565)], 0.0014, sides=3)
    # wax heaped in the pan round the candle
    heap = [(0.086, 1.2905), (0.079, 1.2945), (0.056, 1.2965), (0.039, 1.300), (0.031, 1.306), (0.0275, 1.330), (0.0250, 1.372), (0.020, 1.376)]
    if lod:
        heap = heap[::2] + [heap[-1]]
    wax.lathe(heap, 22 if lod == 0 else 8, c=bend(1.30), wob=0.10, zwob=0.002, seed=12, rag=0.045 if lod == 0 else 0.0)

    def bead(x, y, z, r, long=2.2):                     # a run of wax that stopped: a drop drawn out downward
        wax.ball((x, y, z), r, segs=6 if lod == 0 else 4, rings=4 if lod == 0 else 3, squash=(1.0, 1.0, long))
    for k in range(7 if lod == 0 else 3):               # runs on the candle
        a = rr.uniform(0, 6.283)
        z = rr.uniform(1.42, 1.545)
        r = rr.uniform(0.0035, 0.0055)
        bead(cb[0] + 0.0215 * math.cos(a), cb[1] + 0.0215 * math.sin(a), z, r, rr.uniform(2.5, 5.0))
        if lod == 0:
            bead(cb[0] + 0.0222 * math.cos(a + 0.03), cb[1] + 0.0222 * math.sin(a + 0.03), z - r * 3.2, r * 0.8, 1.2)
    pb = bend(1.30)
    for k in range(5 if lod == 0 else 2):               # wax that ran over the rim of the pan and hangs from it
        a = rr.uniform(0, 6.283)
        ln = rr.uniform(0.008, 0.022)
        c, s = math.cos(a), math.sin(a)
        bead(pb[0] + 0.136 * c, pb[1] + 0.136 * s, 1.3065, 0.007, 0.5)
        bead(pb[0] + 0.1405 * c, pb[1] + 0.1405 * s, 1.300 - ln, 0.0048, ln / 0.0048)
    for k in range(3 if lod == 0 else 1):               # long runs down the stem
        a = rr.uniform(0, 6.283)
        z1 = rr.uniform(0.90, 1.08)
        pts = []
        for i in range(7):
            z = 1.250 - (1.250 - z1) * i / 6
            b = bend(z)
            pts.append((b[0] + 0.0160 * math.cos(a + 0.12 * math.sin(i)), b[1] + 0.0160 * math.sin(a + 0.12 * math.sin(i)), z))
        wax.tube(pts, 0.0034, sides=5 if lod == 0 else 3, rf=lambda t: 0.5 + 0.5 * min(1.0, 4 * t, 5 * (1 - t) + 0.2), cap=False)
        bead(pts[-1][0], pts[-1][1], z1 + 0.002, 0.0048, 1.8)
    for k in range(5 if lod == 0 else 2):               # splashes on the foot
        a = rr.uniform(0, 6.283)
        r0 = rr.uniform(0.05, 0.088)
        zz = 0.061 + (0.117 - 0.061) * (0.097 - r0) / (0.097 - 0.044)
        wax.ball((r0 * math.cos(a), r0 * math.sin(a), zz + 0.001), rr.uniform(0.006, 0.012), segs=6, rings=3, squash=(1.2, 1.0, 0.3))
    # apron of spilt wax on the floor (its own object, so a scene can leave it out)
    wf = p.m('WaxFloor')
    wf.lathe([(0.20, 0.0005), (0.185, 0.0035), (0.12, 0.0045), (0.05, 0.004), (0.0, 0.004)], 24 if lod == 0 else 8, c=(0.03, -0.02), wob=0.14, seed=31, zwob=0.001, rag=0.06 if lod == 0 else 0.0)
    for k in range(9 if lod == 0 else 3):
        a, r0 = rr.uniform(0, 6.283), rr.uniform(0.04, 0.26)
        wf.ball((0.03 + r0 * math.cos(a), -0.02 + r0 * math.sin(a), 0.002), rr.uniform(0.008, 0.02), segs=6, rings=3, squash=(1.0, rr.uniform(0.7, 1.2), 0.25))
    p.flame(flame_mesh('candle', 0, lod), Matrix.Translation((cb[0] + 0.0028, cb[1] + 0.001, 1.563)))
    p.info = dict(lamps=1, lit=1, plate_z=1.30)
    p.lights = [((cb[0] + 0.03, cb[1] - 0.05, 1.70), 3.0)]
    return p.finish()


# ---------------------------------------------------------------- chain kit
def chain_sample(name, kind, key, lod):
    """A straight metre of chain from the origin down, with an even number of
    links and no accumulated twist, so copies join end to end along a spline."""
    p = Piece(name, lod)
    n = K.hang_chain(p.m(key), (0, 0, 0), (0, 0, -1.0), kind, seed=5, lod=lod, even=True, roll0=0.0, ref=X)
    p.info = dict(links=n)
    return p.finish()


def hook_piece(name, key, size, d, lod):
    p = Piece(name, lod)
    K.hook(p.m(key), (0, 0, 0), size=size, d=d, lod=lod)
    return p.finish()


def slink_piece(name, key, size, d, lod):
    p = Piece(name, lod)
    K.s_link(p.m(key), (0, 0, -d), size=size, d=d, lod=lod)
    return p.finish()


def roundel_piece(lod):
    p = Piece('Suspension_Roundel', lod)
    p.m('Bronze').plate('wheel', lod, Matrix.Translation((0, 0, -0.090)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    return p.finish()


def spacer_piece(lod):
    p = Piece('Chain_SpacerDisc', lod)
    p.m('Bronze').plate('spacer', lod, Matrix.Translation((0, 0, -0.0257)) @ Matrix.Rotation(math.radians(90), 4, 'X'))
    return p.finish()


BUILDERS = [  # (name, builder, triangle budget at LOD0 or None)
    ('Polykandelon_Disc', polykandelon_disc, 25000),
    ('Polykandelon_Cross', polykandelon_cross, 25000),
    ('Lamp_SilverDish', lamp_silver_dish, 6000),
    ('Lamp_GlassSingle', lamp_glass_single, 6000),
    ('Candelabrum_Standing', candelabrum, 8000),
    ('Lamp_Glass_Conical', lambda lod: glass_lamp('cone', 'Lamp_Glass_Conical', lod), None),
    ('Lamp_Glass_Goblet', lambda lod: glass_lamp('goblet', 'Lamp_Glass_Goblet', lod), None),
    ('Lamp_Glass_HandledCup', lambda lod: glass_lamp('cup', 'Lamp_Glass_HandledCup', lod), None),
    ('Chain_Large_1m', lambda lod: chain_sample('Chain_Large_1m', 'large', 'Iron', lod), None),
    ('Chain_Medium_1m', lambda lod: chain_sample('Chain_Medium_1m', 'medium', 'BronzeRubbed', lod), None),
    ('Chain_Small_1m', lambda lod: chain_sample('Chain_Small_1m', 'small', 'BronzeRubbed', lod), None),
    ('Chain_Twisted_1m', lambda lod: chain_sample('Chain_Twisted_1m', 'twist', 'Silver', lod), None),
    ('Chain_Rod_1m', lambda lod: chain_sample('Chain_Rod_1m', 'rod', 'BronzeRubbed', lod), None),
    ('Hook_Large', lambda lod: hook_piece('Hook_Large', 'Iron', 0.16, 0.012, lod), None),
    ('Hook_Small', lambda lod: hook_piece('Hook_Small', 'BronzeRubbed', 0.06, 0.0045, lod), None),
    ('SLink_Large', lambda lod: slink_piece('SLink_Large', 'Iron', 0.085, 0.0078, lod), None),
    ('SLink_Small', lambda lod: slink_piece('SLink_Small', 'BronzeRubbed', 0.036, 0.0032, lod), None),
    ('Suspension_Roundel', roundel_piece, None),
    ('Chain_SpacerDisc', spacer_piece, None),
]
