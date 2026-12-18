"""Build the ground-level south nave arcade of Hagia Sophia, c. 1150.

Run headless:
    blender -b --factory-startup -P build_arcade.py -- [--render a,b,c,d,e,f,g,h]
            [--res 1600 1000] [--samples 64] [--no-export] [--cam x y z tx ty tz lens]

Reads the textures written by make_textures.py from ../Textures, builds
every mesh from the numbers in layout.py, bakes the Grime vertex colours,
saves ../NaveArcade.blend, exports ../NaveArcade.glb and
../NaveArcade.collision.glb, writes ../NaveArcade.placement.json and
../Preview/build_log.txt, and renders EEVEE previews into ../Preview.
Everything is deterministic (fixed seeds).
"""
import bpy
import bmesh
import json
import math
import os
import random
import sys

from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import layout as L  # noqa: E402
import blib as B  # noqa: E402
from blib import MeshB, pbr, plain, log, smooth, vnoise, box_uv, tile, chipped_block, X, Y, Z, EXPORT  # noqa: E402

ROOT = os.path.dirname(HERE)
PREVIEW = os.environ.get('NAVE_PREVIEW') or os.path.join(ROOT, 'Preview')
DR = B.DETAIL_REPEAT
LOGLINES = []


def note(*a):
    log(*a)
    LOGLINES.append(' '.join(str(x) for x in a))


def mat_white():
    return pbr('MarbleWhite', detail=(2.0 / DR, 2.0 / DR, 1024, 1024))


# ---------------------------------------------------------------- floor
def build_floor():
    """Every pavement slab as its own bevelled, slightly tilted and dished tile."""
    ext_x, ext_y = L.FX1 - L.FX0, L.FY1 - L.FY0
    mat = pbr('Floor', extend='EXTEND', detail=(ext_x / 2 / DR, ext_y * 2 / DR, 4096, 4096))
    mb = MeshB('Floor', mat)
    uvc = lambda x, y, cx: L.uv_floor(min(x, -1e-6) if cx < 0 else max(x, 0.0), y)
    for sg in (-1, 1):
        a, b = (L.FX0, 0.0) if sg < 0 else (0.0, L.FX1)
        q = [(a, L.FY0, -0.012), (b, L.FY0, -0.012), (b, L.FY1, -0.012), (a, L.FY1, -0.012)]
        mb.face(q, [uvc(p[0], p[1], sg) for p in q], Z)
    for s in L.floor_slabs():
        cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2
        zf = lambda x, y, s=s, cx=cx, cy=cy: s['tx'] * (x - cx) + s['ty'] * (y - cy) - 0.004 * L.walk_wear(x, y)
        B.slab(mb, s['x0'], s['x1'], s['y0'], s['y1'], s['dz'], -0.012, 0.009, 0.0022, uvc, 0.6, zf, cuts=(0.0,))
    mb.build()
    # plain paving running on into the nave and the aisle (context, so that no view ends in a void)
    cb = MeshB('Context_FloorBeyond', mat_white())
    r = random.Random(77)
    for (y0, y1) in ((-10.6, L.FY0), (L.FY1, 6.6)):
        y = y0
        while y < y1 - 1e-6:
            w = min(1.22, y1 - y)
            x = L.FX0 - r.uniform(0, 2)
            while x < L.FX1:
                ln = r.uniform(2.4, 3.3)
                a, b = max(x, L.FX0), min(x + ln, L.FX1)
                x += ln
                if b - a < 0.1:
                    continue
                B.slab(cb, a, b, y, y + w, r.uniform(-0.003, 0.002), -0.012, 0.008, 0.0022, lambda px, py, cx: (px / 2.0 + y * 0.37, py / 2.0), 1.2)
            y += w
    cb.build()


# ---------------------------------------------------------------- columns
def base_profile(k):
    """(r, z) of the white Attic base above the plinth: one large torus
    1.45 across, a shallow hollow, a thin fillet and a tall plain neck band
    (KNOWN form from a photograph, CONJECTURE sizes)."""
    p = [(0.742, L.PLINTH_H), (0.742, L.PLINTH_H + 0.012)]
    zc, rc, rad = 0.500, 0.612, 0.113
    for i in range(13):                                # the torus
        a = -math.pi / 2 + math.pi * i / 12
        p.append((rc + rad * math.cos(a), zc + rad * 1.02 * math.sin(a)))
    p += [(0.640, 0.622), (0.640, 0.640)]
    for i in range(1, 8):                              # the hollow
        a = math.pi * i / 8
        p.append((0.640 - 0.012 * (i / 8) - 0.030 * math.sin(a), 0.640 + 0.095 * i / 8))
    p += [(0.636, 0.742)]
    for i in range(1, 6):                              # small roll
        a = -math.pi / 2 + math.pi * i / 6
        p.append((0.622 + 0.020 * math.cos(a), 0.764 + 0.022 * math.sin(a)))
    rn = L.shaft_r(L.SHAFT_Z0, k) + 0.045
    p += [(rn + 0.004, 0.790), (rn, 0.80), (rn - 0.004, 1.03), (rn + 0.012, 1.045), (rn + 0.012, L.BASE_TOP - 0.004), (rn - 0.02, L.BASE_TOP)]
    return p


def collar(br, c, z0, h, r, beads):
    """Bronze collar of three stacked mouldings (KNOWN)."""
    pr = [(r - 0.004, z0), (r + 0.026, z0 + 0.006)]
    for i in range(3):
        a, b = z0 + h * (0.04 + 0.31 * i), z0 + h * (0.04 + 0.31 * i + 0.28)
        m = (a + b) / 2
        out = 0.040 if i == 1 else 0.032
        pr += [(r + 0.016, a), (r + out * 0.8, a + (m - a) * 0.35), (r + out, m), (r + out * 0.8, b - (b - m) * 0.35), (r + 0.016, b)]
    pr += [(r + 0.022, z0 + h - 0.006), (r - 0.004, z0 + h)]
    br.lathe(pr, 56, c, lambda u, k: (u * 11, pr[k][1] * 3.2))
    if beads:
        # the top and bottom mouldings are edged with a row of small studs
        for zz in (z0 + h * 0.18, z0 + h * 0.80):
            n = 44
            for i in range(n):
                a = 2 * math.pi * (i + 0.5) / n
                rr = r + 0.033
                cen = Vector((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), zz))
                out = Vector((math.cos(a), math.sin(a), 0))
                tg = Vector((-math.sin(a), math.cos(a), 0))
                tip = cen + out * 0.012
                ring = [cen + tg * 0.011, cen + Z * 0.011, cen - tg * 0.011, cen - Z * 0.011]
                for j in range(4):
                    br.face([ring[j], ring[(j + 1) % 4], tip], [(0.1, 0.1), (0.14, 0.1), (0.12, 0.14)], out)


def build_column(k, hmap):
    cx = L.COL_X[k]
    name = 'Column_' + L.COL_NAMES[k]
    white = mat_white()
    rx, ry, dz, yaw = L.LEAN[k]
    # The capital stays plumb under the wall.  The shaft hangs from the foot
    # of the capital with its own lean; the base stands where the shaft foot lands.
    pivot = Vector((cx, 0.0, L.CAP_Z0))
    R = Matrix.Rotation(ry, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')
    shift = R @ Vector((0, 0, -(L.CAP_Z0 - L.BASE_TOP)))
    foot = Vector((cx + shift.x, shift.y, dz))
    # ---- base: chipped plinth and Attic mouldings
    base = MeshB(name + '_Base', white, smooth_angle=math.radians(35))
    hp = L.PLINTH_W / 2
    chipped_block(base, (-hp, -hp, 0.0), (hp, hp, L.PLINTH_H), 0.022, seed=40 + k, chips=11, rad=(0.05, 0.15), depth=(0.016, 0.045))
    prof = base_profile(k)
    rr = random.Random(310 + k)
    dents = [(rr.uniform(0, 2 * math.pi), rr.uniform(0.40, 0.62), rr.uniform(0.05, 0.11), rr.uniform(0.010, 0.022)) for _ in range(7)]
    segs = 64
    run = [0.0]
    for (a, b) in zip(prof[:-1], prof[1:]):
        run.append(run[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def bp(i, j):
        r_, z_ = prof[j]
        a = 2 * math.pi * i / segs
        r_ *= 1 + 0.003 * vnoise(z_ * 40, k * 3.1, a * 2)
        for (da, dzz, rad, dep) in dents:                  # knocks in the torus
            ang = (a - da + math.pi) % (2 * math.pi) - math.pi
            d = math.hypot(ang * 0.7, z_ - dzz)
            if d < rad:
                r_ -= dep * (1 - d / rad) ** 0.8
        return Vector((r_ * math.cos(a), r_ * math.sin(a), z_))
    for j in range(len(prof) - 1):
        for i in range(segs):
            q = [bp(i, j), bp(i + 1, j), bp(i + 1, j + 1), bp(i, j + 1)]
            uv = [(u * 4.2 / 2, run[jj] / 2 + 0.31 * k) for (u, jj) in ((i / segs, j), ((i + 1) / segs, j), ((i + 1) / segs, j + 1), (i / segs, j + 1))]
            mid = (q[0] + q[2]) / 2
            dr_, dz_ = prof[j + 1][0] - prof[j][0], prof[j + 1][1] - prof[j][1]
            nrm = Vector((mid.x, mid.y, 0)).normalized() * dz_ + Z * (-dr_)
            if nrm.length < 1e-9:
                nrm = Z
            base.face(q, uv, nrm)
    bo = base.build()
    bo['grime'] = 1.3
    bo['film'] = 0.34
    bo.location = foot
    bo.rotation_euler = (rx * 0.15, ry * 0.15, yaw)
    # ---- shaft, collars and later band hang from an empty that carries the lean
    root = bpy.data.objects.new(name, None)
    B.collection('Arcade').objects.link(root)
    EXPORT.append(root)
    c = (cx, 0.0)
    sh = MeshB(name + '_Shaft', pbr('Shafts', detail=(2 * math.pi * 0.52 * 4 / DR, (L.SH_Z1 - L.SH_Z0) / DR, 9000, 4500)), smooth_angle=math.radians(60))
    rings = 34
    z0, z1 = L.BASE_TOP + 0.01, L.SHAFT_Z1
    prof2 = [(L.shaft_r(max(z, L.SHAFT_Z0), k), z) for z in (z0 + (z1 - z0) * i / rings for i in range(rings + 1))]
    sh.lathe(prof2, 64, c, lambda u, j: ((k + u) / 4, (prof2[j][1] - L.SH_Z0) / (L.SH_Z1 - L.SH_Z0)))
    sh.build(root)
    br = MeshB(name + '_Collars', pbr('Bronze'), smooth_angle=math.radians(40))
    collar(br, c, L.COLLAR_LO[0] - 0.004, L.COLLAR_LO[1] - L.COLLAR_LO[0] + 0.004, L.shaft_r(L.SHAFT_Z0, k), False)
    rt = L.shaft_r(L.COLLAR_HI[0], k)
    collar(br, c, L.COLLAR_HI[0], 0.30, rt, True)
    # the square lock on the nave side that covers the joint (KNOWN), 0.20 x 0.25
    br.box((cx - 0.10, -rt - 0.062, L.COLLAR_HI[0] + 0.025), (cx + 0.10, -rt + 0.02, L.COLLAR_HI[0] + 0.275), 0.6, 0.014)
    br.box((cx - 0.065, -rt - 0.074, L.COLLAR_HI[0] + 0.06), (cx + 0.065, -rt - 0.05, L.COLLAR_HI[0] + 0.24), 0.6, 0.008)
    if k == L.BANDED_COLUMN:
        zb = L.BAND_Z
        r_ = L.shaft_r(zb, k) - 0.002
        br.lathe([(r_, zb), (r_ + 0.013, zb + 0.004), (r_ + 0.013, zb + 0.096), (r_, zb + 0.10)], 56, c, lambda u, j: (u * 6, j * 0.1))
        br.box((cx + r_ + 0.006, -0.035, zb + 0.012), (cx + r_ + 0.05, 0.035, zb + 0.088), 0.6, 0.006)
    br.build(root)
    root.location = pivot + Vector((0, 0, dz * 0.5))
    root.rotation_euler = R.to_euler()
    for ch in root.children:
        ch.location = -pivot
    # ---- capital: plumb, built into the wall above
    build_capital(k, cx, hmap)


def build_capital(k, cx, hmap):
    """Bowl, abacus and carving displaced from Capital_Height; Ionic scrolls
    and their leaf-covered bolsters as real geometry at the corners."""
    name = 'Column_' + L.COL_NAMES[k]
    cap = MeshB(name + '_Capital', pbr('Capital'), smooth_angle=math.radians(180))
    uo = 0.5 if k % 2 else 0.0                      # every other capital is turned half round
    na, nv = 232, 74
    hgt = L.CAP_Z1 - L.CAP_Z0
    # rows are spent where the carving is: fewer on the plain fillet
    vs = [0.0]
    for j in range(nv):
        v = vs[-1]
        vs.append(v + (1.0 if v < 0.955 else 2.2))
    vs = [v / vs[-1] for v in vs]

    def surf(u, v):
        f = u * 4
        x0, y0 = L.cap_plan(f, v)
        xa, ya = L.cap_plan(f - 0.004, v)
        xb, yb = L.cap_plan(f + 0.004, v)
        tx, ty = xb - xa, yb - ya
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = ty / ln, -tx / ln
        d = L.CAP_H_LO + B.sample(hmap, u + uo, v, wrap_u=True) * L.CAP_H_RANGE
        return Vector((cx + x0 + nx * d, y0 + ny * d, L.CAP_Z0 + hgt * v))
    P = [[surf(i / na, vs[j]) for j in range(nv + 1)] for i in range(na)]
    for i in range(na):
        i2 = (i + 1) % na
        for j in range(nv):
            q = [P[i][j], P[i2][j], P[i2][j + 1], P[i][j + 1]]
            uv = [(i / na + uo, vs[j]), ((i + 1) / na + uo, vs[j]), ((i + 1) / na + uo, vs[j + 1]), (i / na + uo, vs[j + 1])]
            m = (q[0] + q[2]) / 2
            cap.face(q, uv, Vector((m.x - cx, m.y, 0)))
    co = cap.build()
    co['grime'] = 0.45
    # ---- scrolls and bolsters
    vm = MeshB(name + '_Volutes', pbr('Volute'), smooth_angle=math.radians(50))
    rnd = random.Random(7300 + k)
    chip_at = (rnd.choice([-1, 1]), rnd.choice([-1, 1]))            # which scroll has lost its lower outer part
    for sx in (-1, 1):
        C = Vector((cx + sx * L.VOL_X, 0, L.VOL_Z))
        droop = rnd.uniform(-0.04, 0.04)
        cut_n = (Vector((sx * 0.7, chip_at[1] * 0.35, -0.62))).normalized()
        cut_d = L.VOL_R * 0.50
        chipped = sx == chip_at[0]

        def fix(p, uv, sx=sx, C=C, cut_n=cut_n, cut_d=cut_d, chipped=chipped):
            if chipped:
                cc = C + Y * (chip_at[1] * L.VOL_Y)
                over = (p - cc).dot(cut_n) - cut_d
                if over > 0:
                    p = p - cut_n * (over - 0.005 * vnoise(p.x * 50, p.y * 50, p.z * 50))
                    uv = (0.12 + 0.1 * (p.x % 0.1), 0.12 + 0.1 * (p.z % 0.1))      # plain broken stone
            return p, uv
        # bolster: a waisted roll along Y
        nt, ns = 30, 22
        ring = []
        for i in range(nt + 1):
            t = -1 + 2 * i / nt
            rr = L.bolster_r(t) * (1 + 0.02 * vnoise(t * 3, k, sx))
            row = []
            for j in range(ns + 1):
                a = 2 * math.pi * j / ns
                p = C + Y * (t * (L.VOL_Y - 0.004)) + (X * (sx * math.cos(a + droop)) + Z * math.sin(a + droop)) * rr
                row.append(fix(p, (0.5 + 0.5 * j / ns, (t + 1) / 2)))
            ring.append(row)
        for i in range(nt):
            for j in range(ns):
                q = [ring[i][j], ring[i + 1][j], ring[i + 1][j + 1], ring[i][j + 1]]
                m = (q[0][0] + q[2][0]) / 2
                vm.face([v[0] for v in q], [v[1] for v in q], Vector((m.x - C.x, 0, m.z - C.z)))
        # the two scroll faces, cut with a spiral channel of two and a half turns
        for sy in (-1, 1):
            nr, ng = 14, 44
            Rv = L.VOL_R * rnd.uniform(0.97, 1.03)
            grid = []
            for i in range(nr + 1):
                rf = i / nr
                row = []
                for j in range(ng + 1):
                    th = 2 * math.pi * j / ng
                    rel = L.scroll_relief(rf, th)
                    dep = 0.024 * (1 - rel) + 0.010 * smooth(0.90, 1.0, rf) - (0.008 if rf < 0.15 else 0.0)
                    a_, b_ = rf * Rv * math.cos(th + droop), rf * Rv * math.sin(th + droop)
                    p = C + X * (sx * a_) + Z * b_ + Y * (sy * (L.VOL_Y - dep))
                    row.append(fix(p, (0.25 + 0.25 * rf * math.cos(th) / 1.06, 0.75 + 0.25 * rf * math.sin(th) / 1.06)))
                grid.append(row)
            for i in range(nr):
                for j in range(ng):
                    q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                    if i == 0:
                        q = q[1:]
                    vm.face([v[0] for v in q], [v[1] for v in q], Y * sy)
    vo = vm.build()
    vo['grime'] = 0.6


# ---------------------------------------------------------------- the arcade wall
def arch_points(arch, n, off=0.0):
    """Points along an arch (from the -X springing over the crown), offset
    outward by `off` along the normal, with the unit normals and arc lengths."""
    xc, a, b = arch
    pts, nrm, arc = [], [], [0.0]
    for i in range(n + 1):
        th = math.pi * (1 - i / n)
        nv = Vector((math.cos(th) / a, math.sin(th) / b)).normalized()
        p = (xc + a * math.cos(th) + nv.x * off, L.SPRING + b * math.sin(th) + nv.y * off)
        if i:
            arc.append(arc[-1] + math.hypot(p[0] - pts[-1][0], p[1] - pts[-1][1]))
        pts.append(p)
        nrm.append(nv)
    return pts, nrm, arc


# archivolt section: (distance out from the opening edge, how far it stands in front of the wall face)
ARCHIVOLT_SEC = [(0.000, -0.030), (0.003, -0.012), (0.012, 0.004), (0.028, 0.012), (0.044, 0.008), (0.054, 0.001),
                 (0.060, 0.008), (0.292, 0.008), (0.300, 0.000)]


def x_breaks(dx):
    """Grid lines along the wall: even spacing plus the kinks of the extrados and X = 0."""
    n = round(2 * L.PIER_X / dx)
    xs = [-L.PIER_X + 2 * L.PIER_X * i / n for i in range(n + 1)]
    kinks = [0.0]
    for (xc, a, b) in L.ARCHES:
        t = (a + L.ARCHIVOLT) * math.sqrt(max(0.0, 1 - (L.ARCHIVOLT / (b + L.ARCHIVOLT)) ** 2))
        kinks += [xc - t, xc + t]
    for kx in kinks:
        if abs(kx) >= L.PIER_X:
            continue
        j = min(range(len(xs)), key=lambda i: abs(xs[i] - kx))
        if 0 < j < len(xs) - 1:
            xs[j] = kx
    return xs


def build_wall(shm):
    """The arcade wall above the capitals: carved nave face displaced from
    Spandrel_Height, archivolts, soffit casings, the plain aisle face."""
    # ---- nave face: the carved field
    mb = MeshB('Wall_NaveFace', pbr('Spandrel', extend='EXTEND'), smooth_angle=math.radians(180))
    xs = x_breaks(0.036)
    nz = 46
    ymul = 1.0

    def P(x, t):
        z0 = L.extrados(x)
        z = z0 + (L.SPANDREL_Z1 - z0) * t
        d = 0.0
        if 0 < t < 1:
            u = (x + L.PIER_X) / (2 * L.PIER_X)
            v = (z - L.SP_Z0) / (L.SP_Z1 - L.SP_Z0)
            d = (-0.030 + B.sample(shm, u, v) * 0.040) * ymul
        return Vector((x, -L.HT - d, z))
    cols = [[P(x, j / nz) for j in range(nz + 1)] for x in xs]
    for i in range(len(xs) - 1):
        cxm = (xs[i] + xs[i + 1]) / 2
        uvf = lambda p, cxm=cxm: L.uv_spandrel(min(p.x, -1e-6) if cxm < 0 else max(p.x, 0.0), p.z)
        for j in range(nz):
            q = [cols[i][j], cols[i + 1][j], cols[i + 1][j + 1], cols[i][j + 1]]
            mb.face(q, [uvf(p) for p in q], -Y)
    wo = mb.build()
    wo['grime'] = 0.35
    # ---- archivolts on both faces, level runs over the capitals
    av = MeshB('Wall_Archivolts', pbr('Spandrel', extend='EXTEND'), smooth_angle=math.radians(50))
    aa = MeshB('Wall_AisleArchivolts', pbr('AisleFace', extend='EXTEND'), smooth_angle=math.radians(50))
    n = 56
    for arch in L.ARCHES:
        rows = [arch_points(arch, n, d)[0] for d, _ in ARCHIVOLT_SEC]
        for i in range(n):
            cxm = (rows[0][i][0] + rows[0][i + 1][0]) / 2
            for s in range(len(ARCHIVOLT_SEC) - 1):
                (pa, pb) = ARCHIVOLT_SEC[s][1], ARCHIVOLT_SEC[s + 1][1]
                q2 = [rows[s][i], rows[s][i + 1], rows[s + 1][i + 1], rows[s + 1][i]]
                pr = [pa, pa, pb, pb]
                for (m_, sgn, uvfun) in ((av, -1, lambda x, z, cxm=cxm: L.uv_spandrel(min(x, -1e-6) if cxm < 0 else max(x, 0.0), z)), (aa, 1, L.uv_aisle)):
                    pts = [Vector((p[0], sgn * (L.HT + d), p[1])) for p, d in zip(q2, pr)]
                    m_.face(pts, [uvfun(p[0], p[1]) for p in q2], Y * sgn + Vector((0, 0, -0.3 if s < 2 else 0)))
    # level runs: the flat of the band between two arches, over each capital
    for k, cx in enumerate(L.COL_X):
        left, right = L.ARCHES[k], L.ARCHES[k + 1]
        steps = 6
        for sgn, m_, uvfun in ((-1, av, None), (1, aa, L.uv_aisle)):
            prev = None
            for j in range(steps + 1):
                z = L.SPRING + L.ARCHIVOLT * j / steps
                dz = z - L.SPRING
                xl = left[0] + (left[1] + L.ARCHIVOLT) * math.sqrt(max(0.0, 1 - (dz / (left[2] + L.ARCHIVOLT)) ** 2))
                xr = right[0] - (right[1] + L.ARCHIVOLT) * math.sqrt(max(0.0, 1 - (dz / (right[2] + L.ARCHIVOLT)) ** 2))
                cur = (xl, xr, z)
                if prev:
                    for (xa0, xa1, xb0, xb1) in ((prev[0], cx, cur[0], cx), (cx, prev[1], cx, cur[1])):
                        q2 = [(xa0, prev[2]), (xa1, prev[2]), (xb1, cur[2]), (xb0, cur[2])]
                        cxm = (xa0 + xa1) / 2
                        uf = uvfun or (lambda x, z, cxm=cxm: L.uv_spandrel(min(x, -1e-6) if cxm < 0 else max(x, 0.0), z))
                        m_.face([Vector((p[0], sgn * (L.HT + 0.0), p[1])) for p in q2], [uf(p[0], p[1]) for p in q2], Y * sgn)
                prev = cur
    ao = av.build(); ao['grime'] = 0.4
    aa.build()
    # ---- soffits: marble casing in five bands, the two carved ones stepped back
    sf = MeshB('Wall_Soffits', pbr('Soffit', extend='EXTEND'), smooth_angle=math.radians(40))
    bw = L.WALL_T / 5
    sec = []
    for b in range(5):
        y0 = -L.HT + b * bw
        if b in (1, 3):
            sec += [(y0 + 0.003, 0.0), (y0 + 0.033, 0.0), (y0 + 0.041, 0.013), (y0 + bw - 0.041, 0.013), (y0 + bw - 0.033, 0.0), (y0 + bw - 0.003, 0.0)]
        else:
            sec += [(max(y0 + 0.003, -L.HT + 0.030), 0.0), (min(y0 + bw - 0.003, L.HT - 0.030), 0.0)]
        if b < 4:
            sec.append((y0 + bw, 0.004))
    for ai, arch in enumerate(L.ARCHES):
        pts, nrm, arc = arch_points(arch, n)
        flip = ai % 2 == 1
        for i in range(n):
            for s in range(len(sec) - 1):
                (ya, da), (yb, db) = sec[s], sec[s + 1]
                q = []
                for (ii, yy, dd) in ((i, ya, da), (i + 1, ya, da), (i + 1, yb, db), (i, yb, db)):
                    # slabs do not sit perfectly flush: each of the seven has its own millimetre or two
                    slabk = min(6, int((arc[i] + arc[i + 1]) / 2 / arc[-1] * 7))
                    lift = 0.002 * vnoise(slabk * 2.1 + ai, int((yy + L.HT - 0.01) / bw) * 1.7)
                    p = Vector((pts[ii][0] + nrm[ii].x * (dd + lift), yy, pts[ii][1] + nrm[ii].y * (dd + lift)))
                    u = arc[ii] / arc[-1]
                    q.append((p, ((1 - u) if flip else u, (yy + L.HT) / L.WALL_T)))
                m = nrm[i] + nrm[i + 1]
                sf.face([v[0] for v in q], [v[1] for v in q], Vector((-m.x, 0, -m.y)))
    so = sf.build(); so['grime'] = 0.5
    # ---- aisle face: plain sheeting (CONJECTURE)
    af = MeshB('Wall_AisleFace', pbr('AisleFace', extend='EXTEND'))
    xs2 = x_breaks(0.22)
    nz2 = 5
    for i in range(len(xs2) - 1):
        for j in range(nz2):
            q = []
            for (x, t) in ((xs2[i], j / nz2), (xs2[i + 1], j / nz2), (xs2[i + 1], (j + 1) / nz2), (xs2[i], (j + 1) / nz2)):
                z0 = L.extrados(x)
                q.append(Vector((x, L.HT, z0 + (L.AF_Z1 - z0) * t)))
            af.face(q, [L.uv_aisle(p.x, p.z) for p in q], Y)
    # the string course as a real projection
    z0, z1 = L.CORNICE_Z0, L.AISLE_FACE_Z1
    prof = [(0.0, z0), (0.035, z0 + 0.01), (0.055, z0 + 0.05), (0.06, z0 + 0.10), (0.05, z1 - 0.01), (0.0, z1)]
    for i in range(len(xs2) - 1):
        for (a, b) in zip(prof[:-1], prof[1:]):
            q = [Vector((xs2[i], L.HT + a[0], a[1])), Vector((xs2[i + 1], L.HT + a[0], a[1])), Vector((xs2[i + 1], L.HT + b[0], b[1])), Vector((xs2[i], L.HT + b[0], b[1]))]
            af.face(q, [L.uv_aisle(p.x, p.z) for p in q], Y + Z * (0.5 if b[0] < a[0] else -0.5 if b[0] > a[0] else 0))
    af.build()
    # ---- top of the wall: the gallery floor edge
    gf = MeshB('Wall_GalleryFloor', mat_white())
    for i in range(16):
        a, b = -L.PIER_X + 2 * L.PIER_X * i / 16, -L.PIER_X + 2 * L.PIER_X * (i + 1) / 16
        q = [(a, -L.HT, L.GALLERY_Z), (b, -L.HT, L.GALLERY_Z), (b, L.HT, L.GALLERY_Z), (a, L.HT, L.GALLERY_Z)]
        gf.face(q, [(p[0] / 2, p[1] / 2) for p in q], Z)
        q = [(a, L.HT, L.AF_Z1), (b, L.HT, L.AF_Z1), (b, L.HT, L.GALLERY_Z), (a, L.HT, L.GALLERY_Z)]
        gf.face(q, [(p[0] / 2, p[2] / 2) for p in q], Y)
    gf.build()['film'] = 0.3


# ---------------------------------------------------------------- cornice
def build_cornice():
    """First cornice: one simple slanting profile (KNOWN) swept along the
    arcade and round the pier stubs, real modillions under it, a chipped lip."""
    mat = pbr('Cornice')
    vs, dev = L.cornice_v()
    prof = L.CORNICE_PROFILE
    rnd = random.Random(1345)
    # plan path of the wall face the cornice runs along, nave side on the left of travel (-X to +X)
    path = [(-L.PIER_END_X, L.PIER_NAVE_Y), (-L.PIER_X, L.PIER_NAVE_Y), (-L.PIER_X, -L.HT), (L.PIER_X, -L.HT), (L.PIER_X, L.PIER_NAVE_Y), (L.PIER_END_X, L.PIER_NAVE_Y)]
    objs = [MeshB('Context_PierCornice', mat, smooth_angle=math.radians(40)), MeshB('Cornice', mat, smooth_angle=math.radians(40))]

    def outward(a, b):
        d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        return Vector((d.y, -d.x, 0))               # to the right of travel = toward the nave (-Y) on the main run

    def station(i, t):
        """Plan point and outward direction (mitred at the corners) at fraction t of segment i."""
        a, b = path[i], path[i + 1]
        n = outward(a, b)
        p = Vector((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 0))
        return p, n
    run0 = 0.0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        ln = math.hypot(b[0] - a[0], b[1] - a[1])
        n = outward(a, b)
        mb = objs[1] if i == 2 else objs[0]
        nseg = max(1, round(ln / 0.10))
        # mitre: at each end the section is sheared along the bisector with the neighbouring segment
        dvec = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized()
        m0 = outward(path[i - 1], path[i]).dot(dvec) if i > 0 else 0.0
        m1 = outward(path[i + 1], path[i + 2]).dot(dvec) if i < len(path) - 2 else 0.0
        rows = []
        for k in range(nseg + 1):
            t = k / nseg
            row = []
            for pi, (o, z) in enumerate(prof):
                along = t * ln + (m0 * o if k == 0 else 0.0) + (m1 * o if k == nseg else 0.0)
                row.append(Vector((a[0], a[1], 0)) + dvec * along + n * o + Z * z)
            rows.append(row)
        # knocks along the lip
        if i == 2:
            for _ in range(11):
                kk = rnd.randrange(2, nseg - 2)
                dep = rnd.uniform(0.012, 0.035)
                for pi in (15, 16):
                    rows[kk][pi] = rows[kk][pi] - n * dep + Z * (0.012 if pi == 15 else -0.015)
                    for dk in (-1, 1):
                        rows[kk + dk][pi] = rows[kk + dk][pi] - n * dep * 0.3
        for k in range(nseg):
            for pi in range(len(prof) - 1):
                q = [rows[k][pi], rows[k + 1][pi], rows[k + 1][pi + 1], rows[k][pi + 1]]
                u0, u1 = (run0 + ln * k / nseg) / L.CORNICE_REPEAT, (run0 + ln * (k + 1) / nseg) / L.CORNICE_REPEAT
                do, dz = prof[pi + 1][0] - prof[pi][0], prof[pi + 1][1] - prof[pi][1]
                fn = n * dz - Z * do
                if fn.length < 1e-9:
                    fn = Z
                mb.face(q, [(u0, vs[pi]), (u1, vs[pi]), (u1, vs[pi + 1]), (u0, vs[pi + 1])], fn)
        # modillions on the straight runs
        if i in (0, 2, 4):
            count = int(round(ln / L.MOD_PITCH))
            for mi in range(count):
                s = (mi + 0.5) * L.MOD_PITCH
                if s < 0.25 and i != 2 or ln - s < 0.25 and i != 2:
                    continue
                broken = (i == 2 and rnd.random() < 0.09)
                modillion(mb, Vector((a[0], a[1], 0)) + Vector((b[0] - a[0], b[1] - a[1], 0)).normalized() * s,
                          Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(), n, (run0 + s) / L.CORNICE_REPEAT, vs, broken, rnd)
        run0 += ln if i != 2 else 0.0
        if i == 1:
            run0 = 0.0                                  # the main run starts a repeat at the pier face
    for mb in objs:
        o = mb.build()
        o['grime'] = 0.6


def modillion(mb, p, d, n, u, vs, broken, rnd):
    """One bracket under the cornice: a block with an S-curved front."""
    front = [(0.046, 12.512), (0.105, 12.522), (0.168, 12.566), (0.212, 12.634), (0.236, 12.712), (0.262, 12.786), (0.270, 12.832)]
    (o0, z0), (o1, z1) = L.CORNICE_PROFILE[4], L.CORNICE_PROFILE[5]
    hw = L.MOD_W / 2
    start = 3 if broken else 0
    du = hw / L.CORNICE_REPEAT

    def back(z):
        return o0 + (o1 - o0) * (z - z0) / (z1 - z0)
    for side in (-1, 1):
        prev = None
        for j in range(start, len(front)):
            o, z = front[j]
            t = (z - z0) / (z1 - z0)
            vv = vs[4] + (vs[5] - vs[4]) * min(1, max(0, t))
            cur = (p + d * (side * hw) + n * o + Z * z, p + d * (side * hw) + n * (back(z) - 0.004) + Z * z, vv)
            if prev:
                mb.face([prev[1], prev[0], cur[0], cur[1]], [(u + side * du, prev[2])] * 2 + [(u + side * du, cur[2])] * 2, d * side)
            prev = cur
    for j in range(start, len(front) - 1):
        (oa, za), (ob, zb) = front[j], front[j + 1]
        ta, tb = (za - z0) / (z1 - z0), (zb - z0) / (z1 - z0)
        va, vb = vs[4] + (vs[5] - vs[4]) * ta, vs[4] + (vs[5] - vs[4]) * tb
        q = [p - d * hw + n * oa + Z * za, p + d * hw + n * oa + Z * za, p + d * hw + n * ob + Z * zb, p - d * hw + n * ob + Z * zb]
        mb.face(q, [(u - du, va), (u + du, va), (u + du, vb), (u - du, vb)], n * (zb - za) - Z * (ob - oa))
    if broken:
        o, z = front[start]
        q = [p - d * hw + n * o + Z * z, p + d * hw + n * o + Z * z, p + d * hw + n * back(z) + Z * (z + 0.02), p - d * hw + n * back(z) + Z * (z + 0.02)]
        mb.face(q, [(u - du, vs[16]), (u + du, vs[16]), (u + du, vs[17]), (u - du, vs[17])], -Z)


# ---------------------------------------------------------------- context
def build_piers():
    """Stubs of the two main piers with their revetment (context)."""
    Wd = L.PIER_DEV
    w = L.PIER_END_X - L.PIER_X
    depth = L.PIER_AISLE_Y - L.PIER_NAVE_Y
    slabs = L.pier_slabs()
    for sg, nm in ((1, 'W'), (-1, 'E')):
        pm = MeshB('Context_Pier_%s' % nm, pbr('Pier', extend='EXTEND', detail=(Wd / DR, L.PIER_H / DR, 2048, 4096)))
        faces = [  # (u0, u1, origin, U, N)
            (0.0, w, Vector((sg * L.PIER_END_X, L.PIER_AISLE_Y, 0)), Vector((-sg, 0, 0)), Y),
            (w, w + depth, Vector((sg * L.PIER_X, L.PIER_AISLE_Y, 0)), -Y, Vector((-sg, 0, 0))),
            (w + depth, w + depth + w, Vector((sg * L.PIER_X, L.PIER_NAVE_Y, 0)), Vector((sg, 0, 0)), -Y)]
        for (u0, u1, O, U, N) in faces:
            uvf = lambda a_, b_, u0=u0: ((a_ + u0) / Wd, b_ / L.PIER_H)
            ln = u1 - u0
            q = [O + N * -0.03, O + U * ln + N * -0.03, O + U * ln + N * -0.03 + Z * L.PIER_H, O + N * -0.03 + Z * L.PIER_H]
            pm.face(q, [uvf(0, 0), uvf(ln, 0), uvf(ln, L.PIER_H), uvf(0, L.PIER_H)], N)
            for s in slabs:
                a0, a1 = max(s['x0'] - u0, 0.0), min(s['x1'] - u0, ln)
                if a1 - a0 < 0.02:
                    continue
                xf = None
                if s['state'] == 'slipped':
                    cz = (s['z0'] + s['z1']) / 2
                    xf = lambda p, a, b, cz=cz, N=N: p + Z * -0.014 + N * (0.010 * (1 - (b - cz) / 1.5))
                bev = 0.012 if s['kind'] in ('plinth', 'band', 'respond_base', 'respond_cap') else 0.006
                tile(pm, O, U, Z, N, a0, a1, s['z0'], s['z1'], s['proud'], -0.03, bev, 0.0013, uvf, 0.8, xf)
        pm.build()
        # the pier above the cornice: plain sheeting up past the gallery parapet (context)
        up = MeshB('Context_PierUpper_%s' % nm, pbr('Pier', extend='EXTEND'))
        zt = L.PARAPET_Z + 0.25
        for (u0, u1, O, U, N) in faces:
            ln = u1 - u0
            q = [O + Z * L.PIER_H, O + U * ln + Z * L.PIER_H, O + U * ln + Z * zt, O + Z * zt]
            up.face(q, [((u0) / Wd, 2.1 / L.PIER_H), ((u0 + ln) / Wd, 2.1 / L.PIER_H), ((u0 + ln) / Wd, (2.1 + zt - L.PIER_H) / L.PIER_H), (u0 / Wd, (2.1 + zt - L.PIER_H) / L.PIER_H)], N)
        up.build()


def build_gallery():
    """Context above the cornice: stylobate, plain parapet slabs between the
    stubs of the six gallery columns (KNOWN heights; plain fronts are a simplification)."""
    white = mat_white()
    st = MeshB('Context_GalleryStylobate', white, smooth_angle=math.radians(35))
    n = 8
    for i in range(n):
        a, b = -L.PIER_X + 2 * L.PIER_X * i / n, -L.PIER_X + 2 * L.PIER_X * (i + 1) / n
        st.box((a + 0.002, -0.66, L.GALLERY_Z), (b - 0.002, 0.66, L.STYLOBATE_Z), 2.0, 0.02)
    st.build()['film'] = 0.3
    pp = MeshB('Context_GalleryParapet', white, smooth_angle=math.radians(35))
    edges = [-L.PIER_X] + L.GALLERY_COLS + [L.PIER_X]
    for a, b in zip(edges[:-1], edges[1:]):
        a2 = a + (0.36 if a > -L.PIER_X else 0.0)
        b2 = b - (0.36 if b < L.PIER_X else 0.0)
        pp.box((a2, -0.37, L.STYLOBATE_Z), (b2, -0.25, L.PARAPET_Z), 2.0, 0.015)
        pp.box((a2 - 0.0, -0.40, L.PARAPET_Z - 0.11), (b2 + 0.0, -0.22, L.PARAPET_Z), 2.0, 0.012)      # a plain coping roll
    pp.build()['film'] = 0.28
    gc = MeshB('Context_GalleryColumns', pbr('Shafts'), smooth_angle=math.radians(60))
    gb = MeshB('Context_GalleryColumnBases', white, smooth_angle=math.radians(40))
    for i, x in enumerate(L.GALLERY_COLS):
        gb.box((x - 0.46, -0.46, L.STYLOBATE_Z), (x + 0.46, 0.46, L.STYLOBATE_Z + 0.16), 2.0, 0.015)
        pr = [(0.44, L.STYLOBATE_Z + 0.16)] + [(0.40 + 0.045 * math.cos(a), L.STYLOBATE_Z + 0.215 + 0.05 * math.sin(a)) for a in (-1.57, -0.8, 0, 0.8, 1.57)] + [(0.37, L.STYLOBATE_Z + 0.29), (0.36, L.STYLOBATE_Z + 0.40)]
        gb.lathe(pr, 28, (x, 0.0), lambda u, k: (u * 1.2, k * 0.05))
        zt = L.PARAPET_Z + 0.25
        gc.lathe([(0.34, L.STYLOBATE_Z + 0.40), (0.335, zt)], 28, (x, 0.0), lambda u, k, i=i: (((i % 4) + u) / 4, 0.25 + 0.12 * k))
    gb.build(); gc.build()


# ---------------------------------------------------------------- iron and lamps
def build_ties():
    """Forged iron tie bars 0.105 square through the capitals (KNOWN), with
    stubs toward the aisle from the two middle columns (KNOWN plan)."""
    mb = MeshB('TieBars', pbr('Iron'), smooth_angle=math.radians(50))
    h = L.TIE_W / 2

    def bar(p0, p1, sag, seed):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        ln = d.length
        ax = d.normalized()
        side = Z.cross(ax)
        n = max(2, round(ln / 0.30))
        ring = []
        for k in range(n + 1):
            t = k / n
            c = p0 + d * t - Z * sag * 4 * t * (1 - t) + side * 0.006 * vnoise(t * 9, seed)
            tw = 0.07 * vnoise(t * 3.0, seed + 5.0)
            hh = h * (1 + 0.07 * vnoise(t * 14, seed + 9.0))
            cs = [(-hh, -hh), (hh, -hh), (hh, hh), (-hh, hh)]
            ring.append([c + side * (a_ * math.cos(tw) - b_ * math.sin(tw)) + Z * (a_ * math.sin(tw) + b_ * math.cos(tw)) for a_, b_ in cs])
        for k in range(n):
            cen = (ring[k][0] + ring[k][2] + ring[k + 1][0] + ring[k + 1][2]) / 4
            for j in range(4):
                q = [ring[k][j], ring[k][(j + 1) % 4], ring[k + 1][(j + 1) % 4], ring[k + 1][j]]
                u0, u1 = ln * k / n / 0.6, ln * (k + 1) / n / 0.6
                mb.face(q, [(u0, j * 0.17), (u0, (j + 1) * 0.17), (u1, (j + 1) * 0.17), (u1, j * 0.17)], (q[0] + q[2]) / 2 - cen)
    stops = [-L.PIER_X - 0.05] + L.COL_X + [L.PIER_X + 0.05]
    sags = [0.020, 0.034, 0.045, 0.030, 0.024]
    for i, (a, b) in enumerate(zip(stops[:-1], stops[1:])):
        bar((a, 0.0, L.TIE_Z), (b, 0.0, L.TIE_Z), sags[i], i)
    for i, cx in enumerate((L.COL_X[1], L.COL_X[2])):
        bar((cx, 0.0, L.TIE_Z - 0.11), (cx + 0.01, 2.0, L.TIE_Z - 0.16), 0.006, 9 + i)
    # forged eyes on the bars from which the lamps hang
    for i, (xc, a, b) in enumerate(L.ARCHES):
        z = L.TIE_Z - sags[i]
        pr = [(0.020, z - 0.14), (0.034, z - 0.12), (0.034, z - 0.09), (0.016, z - 0.07), (0.016, z - 0.05)]
        mb.lathe(pr, 8, (xc, 0.0), lambda u, k: (u * 0.3, k * 0.05))
        mb.box((xc - 0.03, -0.065, z - 0.065), (xc + 0.03, 0.065, z + 0.065), 0.6, 0.008)
    mb.build()
    return sags


def build_lamps(sags):
    """One hanging lamp in each opening (KNOWN for 563): a silver dish like
    the pan of a balance with a glass cup of oil, on twisted chains, each at
    its own height."""
    glass = plain('LampGlass', (0.60, 0.74, 0.62), rough=0.10, transmission=0.85)
    flame = plain('LampFlame', (1.0, 0.52, 0.15), rough=0.5, emit=16.0)
    rnd = random.Random(563)
    for i, (xc, a, b) in enumerate(L.ARCHES):
        zb = L.LAMP_Z[i]
        top = Vector((xc, 0.0, L.TIE_Z - sags[i] - 0.13))
        # built hanging straight below the origin `top`, then swung a degree or two
        sv = MeshB('Lamp_%d_Dish' % (i + 1), pbr('Silver'), smooth_angle=math.radians(40))
        ch = MeshB('Lamp_%d_Chains' % (i + 1), pbr('Bronze'), smooth_angle=math.radians(60))
        gl = MeshB('Lamp_%d_Glass' % (i + 1), glass, smooth_angle=math.radians(50))
        fl = MeshB('Lamp_%d_Flame' % (i + 1), flame, smooth_angle=math.radians(60))
        R = 0.25
        o = (0.0, 0.0)
        dz = zb - top.z                                   # rim of the dish, relative
        # dish: a shallow pan with a rolled rim and a boss under the middle; dented
        pr = [(0.0, dz - 0.085), (0.04, dz - 0.088), (0.10, dz - 0.080), (0.17, dz - 0.058), (0.225, dz - 0.022), (R, dz), (R + 0.012, dz + 0.004), (R + 0.012, dz + 0.012),
              (R, dz + 0.014), (0.222, dz - 0.012), (0.17, dz - 0.046), (0.10, dz - 0.068), (0.055, dz - 0.074), (0.055, dz - 0.050), (0.0, dz - 0.050)]
        dent = (rnd.uniform(0, 6.28), rnd.uniform(0.008, 0.02))
        segs = 40
        for j in range(len(pr) - 1):
            for s in range(segs):
                q = []
                for (ss, jj) in ((s, j), (s + 1, j), (s + 1, j + 1), (s, j + 1)):
                    aa = 2 * math.pi * ss / segs
                    rr, zz = pr[jj]
                    dd = dent[1] * max(0.0, math.cos(aa - dent[0])) ** 6 * (rr / R) ** 2
                    q.append((Vector(((rr - dd) * math.cos(aa), (rr - dd) * math.sin(aa), zz + 0.004 * math.sin(2 * aa + i) * (rr / R))), (0.5 + rr * 1.6 * math.cos(aa) + (0.37 if jj > 7 else 0), 0.5 + rr * 1.6 * math.sin(aa))))
                am = 2 * math.pi * (s + 0.5) / segs
                drr, dzz = pr[j + 1][0] - pr[j][0], pr[j + 1][1] - pr[j][1]
                nn = Vector((math.cos(am), math.sin(am), 0)) * dzz - Z * drr
                if nn.length < 1e-9:
                    nn = Z
                sv.face([v[0] for v in q], [v[1] for v in q], nn)
        hub = Vector((0, 0, dz + 0.62))
        hp = [(0.0, hub.z - 0.045), (0.030, hub.z - 0.02), (0.042, hub.z + 0.015), (0.018, hub.z + 0.05), (0.0, hub.z + 0.06)]
        sv.lathe(hp, 12, o, lambda u, k: (u * 0.4, k * 0.05))
        for j in range(3):
            aa = 2 * math.pi * j / 3 + 0.4 + i
            B.twist_rod(ch, (R * math.cos(aa), R * math.sin(aa), dz + 0.012), hub + Vector((0.02 * math.cos(aa), 0.02 * math.sin(aa), 0)), 0.0055, 14.0, sag=-0.012)
            ch.lathe([(0.012, dz + 0.004), (0.020, dz + 0.016), (0.010, dz + 0.03)], 6, (R * math.cos(aa), R * math.sin(aa)), lambda u, k: (u * 0.2, k * 0.05))
        B.twist_rod(ch, hub + Z * 0.055, (0, 0, 0), 0.0075, 9.0, seg=0.03)
        # glass cup of oil with a floating wick
        gp = [(0.014, dz - 0.050), (0.030, dz - 0.040), (0.046, dz + 0.01), (0.058, dz + 0.075), (0.066, dz + 0.10), (0.060, dz + 0.10), (0.050, dz + 0.06), (0.040, dz + 0.0)]
        gl.lathe(gp, 14, o, lambda u, k: (u, k * 0.1))
        f0 = dz + 0.075
        fl.lathe([(0.0, f0), (0.010, f0 + 0.008), (0.013, f0 + 0.022), (0.006, f0 + 0.045), (0.0, f0 + 0.062)], 6, o, lambda u, k: (u, k * 0.2))
        sway = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0, 6.28))
        for m_ in (sv, ch, gl, fl):
            ob = m_.build()
            ob.location = top
            ob.rotation_euler = sway


def build_figure():
    """Placeholder person, 1.70 m, for scale; a separate object so it can be hidden."""
    mb = MeshB('ScaleFigure_1m70', plain('PlaceholderCloth', (0.16, 0.11, 0.10), rough=0.9), smooth_angle=math.radians(60))
    c = (0.0, 0.0)
    robe = [(0.0, 0.0), (0.26, 0.0), (0.27, 0.05), (0.23, 0.5), (0.21, 0.95), (0.24, 1.18), (0.25, 1.34), (0.18, 1.43), (0.065, 1.47), (0.06, 1.50)]
    mb.lathe(robe, 14, c, lambda u, k: (u, k * 0.1))
    head = [(0.0, 1.47)] + [(0.105 * math.sin(math.pi * k / 8), 1.595 - 0.105 * math.cos(math.pi * k / 8)) for k in range(1, 8)] + [(0.0, 1.70)]
    mb.lathe(head, 12, c, lambda u, k: (u, k * 0.1))
    ob = mb.build()
    ob.location = (-3.55, -1.75, 0.0)
    ob.rotation_euler = (0, 0, 0.5)


# ---------------------------------------------------------------- collision
def build_collision():
    """Simple proxies in the same frame, exported to their own GLB."""
    mat = plain('Collision', (0.2, 0.8, 0.3), rough=1.0)
    objs = []

    def boxo(name, lo, hi):
        mb = MeshB(name, mat, coll='Collision', export=False)
        mb.box(lo, hi)
        objs.append(mb.build())
    boxo('UCX_NaveArcade_Floor', (L.FX0, L.FY0, -0.20), (L.FX1, L.FY1, 0.0))
    for k, cx in enumerate(L.COL_X):
        mb = MeshB('UCX_NaveArcade_Column_%s' % L.COL_NAMES[k], mat, coll='Collision', export=False)
        r = 0.62
        mb.lathe([(r, 0.0), (r, L.CAP_Z0)], 12, (cx, 0.0), lambda u, j: (u, j))
        mb.lathe([(0.0, 0.0), (r, 0.0)], 12, (cx, 0.0), lambda u, j: (u, j))
        mb.lathe([(r, L.CAP_Z0), (0.0, L.CAP_Z0)], 12, (cx, 0.0), lambda u, j: (u, j))
        objs.append(mb.build())
        boxo('UCX_NaveArcade_Plinth_%s' % L.COL_NAMES[k], (cx - 0.86, -0.90, 0.0), (cx + 0.86, 0.86, L.PLINTH_H))
        boxo('UCX_NaveArcade_Capital_%s' % L.COL_NAMES[k], (cx - 0.89, -0.89, L.CAP_Z0), (cx + 0.89, 0.89, L.CAP_Z1))
    for sg, nm in ((1, 'W'), (-1, 'E')):
        boxo('UCX_NaveArcade_Pier_%s' % nm, (min(sg * L.PIER_X, sg * L.PIER_END_X), L.PIER_NAVE_Y, 0.0), (max(sg * L.PIER_X, sg * L.PIER_END_X), L.PIER_AISLE_Y, L.PARAPET_Z))
    boxo('UCX_NaveArcade_WallAboveArches', (-L.PIER_X, -L.HT, L.CROWN), (L.PIER_X, L.HT, L.GALLERY_Z))
    boxo('UCX_NaveArcade_Cornice', (-L.PIER_X, -L.HT - L.CORNICE_OUT, L.CORNICE_Z0 + 0.4), (L.PIER_X, -L.HT, L.GALLERY_Z))
    boxo('UCX_NaveArcade_Parapet', (-L.PIER_X, -0.66, L.GALLERY_Z), (L.PIER_X, 0.66, L.PARAPET_Z))
    return objs


# ---------------------------------------------------------------- preview scene
CAMERAS = {
    'a': ('A_along_the_arcade', (-10.6, -5.5, 1.70), (2.0, -0.4, 5.3), 20),
    'b': ('B_square_on_middle_arch', (0.0, -9.0, 1.70), (0.0, -0.85, 4.9), 16),
    'c': ('C_up_at_capital_and_soffit', (1.75, -2.55, 1.70), (2.3, -0.35, 10.35), 29),
    'd': ('D_base_collar_and_floor', (-0.45, -2.05, 1.70), (-2.30, -0.25, 0.72), 35),
    'e': ('E_capital_long_lens', (0.55, -5.6, 1.70), (2.35, -0.3, 9.93), 140),
    'f': ('F_spandrel_long_lens', (-1.2, -9.8, 1.70), (-2.35, -0.85, 11.62), 135),
    'g': ('G_shaft_surface', (-6.72, -1.27, 1.70), (-7.05, 0.0, 1.78), 35),
    'h': ('H_from_the_aisle', (-0.6, 5.2, 1.70), (-4.4, -2.5, 3.6), 18),
}
RAKE = {
    'g': ((-5.9, -1.9, 2.5), 60.0, (1.0, 0.86, 0.68)),
    'd': ((0.3, -1.4, 0.5), 90.0, (1.0, 0.84, 0.62)),
}


def build_blockers():
    """Dark planes that close the views and shape the sunlight: the nave
    beyond, the aisle ceiling and a window wall on the south side whose
    openings let the low sun through.  PreviewOnly, never exported."""
    dark = plain('Blocker', (0.0015, 0.0015, 0.0015), rough=1.0)
    dark.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.0
    mb = MeshB('Blockers', dark, coll='PreviewOnly', export=False)
    q = lambda pts, n: mb.face(pts, [(0, 0)] * len(pts), n)
    xa, xb, zt, zn = -26.0, 26.0, L.PARAPET_Z + 0.3, 27.0
    yn, ys = -10.7, 17.4
    q([(xa, yn, -1), (xb, yn, -1), (xb, yn, zn), (xa, yn, zn)], Y)                      # the nave beyond
    q([(xa, yn, zn), (xb, yn, zn), (xb, L.HT, zn), (xa, L.HT, zn)], -Z)                # high over the nave
    q([(xa, yn, -0.06), (xb, yn, -0.06), (xb, ys + 1, -0.06), (xa, ys + 1, -0.06)], Z)  # ground
    for sg in (-1, 1):
        x = sg * (L.PIER_END_X + 0.02)
        q([(x, yn, -1), (x, ys + 1, -1), (x, ys + 1, zn), (x, yn, zn)], Vector((-sg, 0, 0)))
        # the piers run on south as the aisle's cross walls
        q([(sg * L.PIER_X, L.PIER_AISLE_Y + 0.01, 0), (sg * L.PIER_END_X, L.PIER_AISLE_Y + 0.01, 0), (sg * L.PIER_END_X, L.PIER_AISLE_Y + 0.01, zt), (sg * L.PIER_X, L.PIER_AISLE_Y + 0.01, zt)], Y)
    # aisle ceiling (where the vaults are) from the arcade wall to the window wall
    q([(xa, L.HT - 0.02, L.AISLE_FACE_Z1), (xb, L.HT - 0.02, L.AISLE_FACE_Z1), (xb, ys + 1, L.AISLE_FACE_Z1), (xa, ys + 1, L.AISLE_FACE_Z1)], -Z)
    # the back of the arcade wall and the gallery above the aisle ceiling
    q([(xa, L.HT - 0.02, L.AISLE_FACE_Z1), (xb, L.HT - 0.02, L.AISLE_FACE_Z1), (xb, L.HT - 0.02, zn), (xa, L.HT - 0.02, zn)], -Y)
    mb.build()
    # south window wall: three tall lights in each of three bays
    wallm = plain('PreviewAisleWall', (0.16, 0.13, 0.105), rough=0.9)
    ww = MeshB('Blocker_WindowWall', wallm, coll='PreviewOnly', export=False)
    ww.face([(xa, 6.61, -0.02), (xb, 6.61, -0.02), (xb, ys, -0.02), (xa, ys, -0.02)], [(0, 0)] * 4, Z)      # aisle floor beyond the context paving
    lights = []
    for bx in (-13.0, -6.5, 0.0, 6.5, 13.0, 19.5):
        for dx in (-1.5, 0.0, 1.5):
            lights.append((bx + dx - 0.55, bx + dx + 0.55))
    xs = sorted(set([xa, xb] + [v for l in lights for v in l]))
    for a, b in zip(xs[:-1], xs[1:]):
        m = (a + b) / 2
        if any(l0 < m < l1 for l0, l1 in lights):
            ww.face([(a, ys, -1), (b, ys, -1), (b, ys, 2.2), (a, ys, 2.2)], [(0, 0)] * 4, -Y)
            ww.face([(a, ys, 7.4), (b, ys, 7.4), (b, ys, zt), (a, ys, zt)], [(0, 0)] * 4, -Y)
        else:
            ww.face([(a, ys, -1), (b, ys, -1), (b, ys, zt), (a, ys, zt)], [(0, 0)] * 4, -Y)
    ww.build()
    sky = MeshB('SkyCard', plain('Sky', (1.0, 0.86, 0.66), emit=4.0), coll='PreviewOnly', export=False)
    sky.face([(xa, ys + 0.6, 0), (xb, ys + 0.6, 0), (xb, ys + 0.6, 12), (xa, ys + 0.6, 12)], [(0, 0)] * 4, -Y)
    so = sky.build()
    so.visible_shadow = False


def setup_preview(samples):
    """EEVEE preview: low warm sun from the aisle side through the openings,
    thin haze, dim cool fill from the nave, a warm point at each lamp."""
    sc = bpy.context.scene
    try:
        sc.render.engine = 'BLENDER_EEVEE'
    except TypeError:
        sc.render.engine = 'BLENDER_EEVEE_NEXT'
    ee = sc.eevee
    ee.taa_render_samples = samples
    for attr, val in (('use_raytracing', True), ('use_shadows', True), ('use_volumetric_shadows', True),
                      ('volumetric_tile_size', '4'), ('volumetric_samples', 128), ('volumetric_start', 0.2),
                      ('volumetric_end', 60.0), ('volumetric_shadow_samples', 32), ('use_gtao', True),
                      ('shadow_ray_count', 2), ('shadow_step_count', 8), ('fast_gi_method', 'GLOBAL_ILLUMINATION'),
                      ('use_fast_gi', True)):
        try:
            setattr(ee, attr, val)
        except Exception as e:
            log('eevee setting skipped:', attr, e)
    try:
        ee.ray_tracing_options.resolution_scale = '2'
        ee.ray_tracing_options.trace_max_roughness = 0.6
        ee.ray_tracing_method = 'SCREEN'
    except Exception as e:
        log('raytracing options skipped:', e)
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception:
        pass
    sc.view_settings.exposure = 0.0
    w = bpy.data.worlds.new('World')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.30, 0.38, 0.52, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.05
    sc.world = w
    pc = B.collection('PreviewOnly')

    def light(name, kind, loc, energy, colour, **kw):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = colour
        for k, v in kw.items():
            try:
                setattr(d, k, v)
            except Exception as e:
                log('light setting skipped:', k, e)
        o = bpy.data.objects.new(name, d)
        o.location = loc
        pc.objects.link(o)
        return o
    sun = light('Sun', 'SUN', (0, 20, 15), 55.0, (1.0, 0.80, 0.56), angle=math.radians(1.2))
    # rays travel toward -Y (into the nave), 14.5 degrees below the horizon, raking a little toward +X
    d = Vector((0.34, -1.0, -math.tan(math.radians(14.5)) * math.hypot(0.34, 1.0)))
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    for i, (xc, a, b) in enumerate(L.ARCHES):
        light('LampGlow_%d' % (i + 1), 'POINT', (xc, 0.0, L.LAMP_Z[i] + 0.16), 60.0, (1.0, 0.58, 0.24), shadow_soft_size=0.30, volume_factor=0.3)
    # the nave is the bright room: light falls steeply from the dome windows and rakes the carved face;
    # a weak cool fill keeps the shadows open
    dome = light('NaveDomeLight', 'AREA', (-5.5, -6.6, 22.5), 15000.0, (0.86, 0.90, 1.0), shape='RECTANGLE', size=9.0, size_y=4.0, volume_factor=0.05, specular_factor=0.2)
    dome.rotation_euler = (Vector((0.0, -0.85, 11.6)) - Vector((-5.5, -6.6, 22.5))).to_track_quat('-Z', 'Y').to_euler()
    fill = light('NaveFill', 'AREA', (0.0, -10.2, 5.0), 900.0, (0.62, 0.74, 1.0), shape='RECTANGLE', size=24.0, size_y=8.0, volume_factor=0.0, specular_factor=0.3)
    fill.rotation_euler = (math.radians(90), 0, 0)
    bounce = light('FloorBounce', 'AREA', (0.0, -1.5, 0.12), 900.0, (1.0, 0.82, 0.62), shape='RECTANGLE', size=22.0, size_y=5.0, volume_factor=0.0, specular_factor=0.0)
    bounce.rotation_euler = (math.radians(180), 0, 0)
    aisle = light('AisleFill', 'AREA', (0.0, 9.0, 5.0), 600.0, (1.0, 0.86, 0.70), shape='RECTANGLE', size=22.0, size_y=6.0, volume_factor=0.0, specular_factor=0.2)
    aisle.rotation_euler = (math.radians(-90), 0, 0)
    for o in (bounce, fill, aisle):
        try:
            o.data.use_shadow = False
        except Exception:
            pass
    hz = bpy.data.materials.new('Haze')
    hz.use_nodes = True
    nt = hz.node_tree
    for nd in list(nt.nodes):
        if nd.type != 'OUTPUT_MATERIAL':
            nt.nodes.remove(nd)
    vs = nt.nodes.new('ShaderNodeVolumeScatter')
    vs.inputs['Density'].default_value = 0.011
    vs.inputs['Anisotropy'].default_value = 0.45
    vs.inputs['Color'].default_value = (0.95, 0.93, 0.90, 1)
    nt.links.new(vs.outputs[0], [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs['Volume'])
    hb = MeshB('HazeVolume', hz, coll='PreviewOnly', export=False)
    hb.box((-L.PIER_END_X, -10.6, 0.0), (L.PIER_END_X, 17.3, 16.0))
    ho = hb.build()
    ho.display_type = 'WIRE'
    ho.visible_shadow = False
    try:
        lp = bpy.data.lightprobes.new('ArcadeProbe', 'SPHERE')
        lp.influence_distance = 16.0
        lp.clip_start = 0.3
        lp.clip_end = 40.0
        po = bpy.data.objects.new('ArcadeProbe', lp)
        po.location = (0.0, -3.0, 2.4)
        pc.objects.link(po)
    except Exception as e:
        log('light probe skipped:', e)
    for key, (loc, watts, colour) in RAKE.items():
        ro = light('Rake_' + key.upper(), 'POINT', loc, watts, colour, shadow_soft_size=0.05, volume_factor=0.0)
        ro.hide_render = True
    for key, (name, loc, target, lens) in CAMERAS.items():
        cd = bpy.data.cameras.new(name)
        cd.lens = lens
        cd.sensor_width = 36
        cd.clip_start = 0.05
        cd.clip_end = 90
        co = bpy.data.objects.new('Cam_' + name, cd)
        co.location = loc
        co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        pc.objects.link(co)


def render(keys, res):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 92
    os.makedirs(PREVIEW, exist_ok=True)
    for k in keys:
        name = CAMERAS[k][0]
        sc.camera = bpy.data.objects['Cam_' + name]
        sc.render.filepath = os.path.join(PREVIEW, name + '.jpg')
        for rk in RAKE:
            bpy.data.objects['Rake_' + rk.upper()].hide_render = (rk != k)
        bpy.ops.render.render(write_still=True)
        log('rendered', name)


# ---------------------------------------------------------------- placement
def write_placement(tris):
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    lo2, hi2 = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in EXPORT:
        if o.type != 'MESH':
            continue
        for c in o.bound_box:
            p = o.matrix_world @ Vector(c)
            for i in range(3):
                lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
                if not o.name.startswith('Context_'):
                    lo2[i], hi2[i] = min(lo2[i], p[i]), max(hi2[i], p[i])
    rd = lambda v: [round(float(a), 3) for a in v]
    data = {
        'asset': 'NaveArcade',
        'description': 'Hagia Sophia, south nave arcade at ground level (four verde antico columns, five arches, first cornice) with a strip of nave floor, about AD 1150',
        'units': 'metres',
        'files': {'model': 'NaveArcade.glb', 'collision': 'NaveArcade.collision.glb', 'source_scene': 'NaveArcade.blend'},
        'axes_as_modelled_in_blender': {
            '+X': 'along the arcade toward the WEST end of the church (the narthex); the apse is toward -X',
            '+Y': 'south, into the south aisle (toward the south window wall); the nave is toward -Y',
            '+Z': 'up',
            'handedness': 'right-handed (Blender). The research table calls +X east; with +Y south and Z up a right-handed frame has +X west. The arcade is symmetric about X = 0. Never mirror the mesh: monograms and veining would flip.'},
        'gltf_note': 'The GLB is the normal Blender glTF export with +Y up: glTF X = Blender X, glTF Y = Blender Z, glTF Z = -Blender Y.',
        'local_origin': 'On the nave pavement (Z = 0), on the axis of the colonnade (Y = 0), on the transverse axis of the church (X = 0, the middle of the centre arch)',
        'anchor': {'name': 'dome centre at pavement', 'local_xyz': list(L.DOME_CENTRE)},
        'azimuth_of_local_plus_x_deg_clockwise_from_true_north': 303.5,
        'azimuth_of_local_plus_y_deg_clockwise_from_true_north': 213.5,
        'azimuth_note': 'Agreed working value, approximate. The apse direction (local -X) is 123.5. Same convention as the sister asset SouthAisleBay.',
        'extents_min_xyz': rd(lo), 'extents_max_xyz': rd(hi),
        'extents_without_context_min_xyz': rd(lo2), 'extents_without_context_max_xyz': rd(hi2),
        'nominal_height': {'capital_top_and_arch_springing': L.SPRING, 'arch_crown': round(L.CROWN, 3), 'gallery_floor_top_of_cornice': L.GALLERY_Z, 'top_of_context_parapet': L.PARAPET_Z},
        'walking_camera_start_points': [
            {'name': 'nave side', 'position_xyz': [-6.0, -4.2, 1.70], 'look_direction_xyz': [0.78, 0.55, 0.30], 'tested': 'preview A is rendered from near this point with this kind of view'},
            {'name': 'aisle side', 'position_xyz': [-0.6, 1.6, 1.70], 'look_direction_xyz': [-0.52, -0.82, 0.24], 'tested': 'on the asset floor behind the colonnade; preview H looks the same way from further back on context paving'}],
        'floor': {'walkable_rect_min_xy': [L.FX0, L.FY0], 'walkable_rect_max_xy': [L.FX1, L.FY1], 'note': 'the pier stubs stand on it for |X| > 11.2 and Y > -1.6'},
        'key_numbers_and_uncertainty': [
            {'item': 'column axes X', 'value': L.COL_X, 'uncertainty': '+-0.03 (survey fit, KNOWN)'},
            {'item': 'colonnade axis to church axis', 'value': 17.35, 'uncertainty': '+-0.03 (survey fit, KNOWN)'},
            {'item': 'pier faces X', 'value': [-L.PIER_X, L.PIER_X], 'uncertainty': 'range 10.97 to 11.30 (LIKELY); parameter PIER_X in layout.py'},
            {'item': 'pier nave face Y', 'value': L.PIER_NAVE_Y, 'uncertainty': '-1.0 to -1.6 (LIKELY)'},
            {'item': 'whole column height', 'value': L.CAP_Z1, 'uncertainty': 'KNOWN (Salzenberg 33.5 Prussian ft)'},
            {'item': 'visible white base', 'value': L.BASE_TOP, 'uncertainty': 'photographs 1.0 to 1.1; subtraction gives 1.31, which here is the top of the lower collar'},
            {'item': 'arch crown', 'value': round(L.CROWN, 3), 'uncertainty': 'LIKELY, derived from a semicircle; not measured'},
            {'item': 'wall thickness', 'value': L.WALL_T, 'uncertainty': 'LIKELY, +-0.1'},
            {'item': 'first cornice', 'value': [L.CORNICE_Z0, L.CORNICE_Z1, L.CORNICE_OUT], 'uncertainty': 'CONJECTURE; gallery floor 13.2 to 13.8 in the sources'},
            {'item': 'azimuth', 'value': 303.5, 'uncertainty': 'approximate working value'}],
        'sources': ['Docs/research-nave-arcade-bay.html (Lethaby and Swainson 1894 summarising Salzenberg 1854; survey fit in Constantinople562/Source/bern_controls.json; Wikimedia Commons photographs listed there)'],
        'context_objects_to_drop_on_integration': sorted(o.name for o in EXPORT if o.name.startswith('Context_')),
        'placeholder_objects': ['ScaleFigure_1m70'],
        'triangles': tris,
    }
    with open(os.path.join(ROOT, 'NaveArcade.placement.json'), 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    note('wrote NaveArcade.placement.json; extents', rd(lo), rd(hi))


def main():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    keys, res, samples = [], (1600, 1000), 64
    if '--render' in argv:
        keys = [k for k in argv[argv.index('--render') + 1].split(',') if k in CAMERAS]
    if '--res' in argv:
        i = argv.index('--res')
        res = (int(argv[i + 1]), int(argv[i + 2]))
    if '--samples' in argv:
        samples = int(argv[argv.index('--samples') + 1])
    if '--cam' in argv:
        i = argv.index('--cam')
        v = [float(a) for a in argv[i + 1:i + 8]]
        CAMERAS['z'] = ('Z_test', tuple(v[0:3]), tuple(v[3:6]), v[6])
        keys.append('z')
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    build_floor(); log('floor')
    hmap = B.load_gray('Capital_Height.png')
    for k in range(4):
        build_column(k, hmap)
    log('columns')
    build_wall(B.load_gray('Spandrel_Height.png')); log('wall')
    build_cornice(); log('cornice')
    build_piers(); build_gallery(); log('piers and gallery context')
    sags = build_ties(); build_lamps(sags); build_figure(); log('ties, lamps, figure')
    bpy.context.view_layer.update()
    B.bake_grime(); log('grime vertex colours')
    tris = sum(len(p.vertices) - 2 for o in EXPORT if o.type == 'MESH' for p in o.data.polygons)
    meshes = [o for o in EXPORT if o.type == 'MESH']
    note('TRIANGLES', tris, 'in', len(meshes), 'mesh objects,', len(EXPORT) - len(meshes), 'empties')
    for o in meshes:
        note('   %-34s %7d' % (o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)))
    note('MATERIALS', len({m.name for o in meshes for m in o.data.materials}), sorted({m.name for o in meshes for m in o.data.materials}))
    build_blockers()
    coll = build_collision()
    B.collection('Collision').hide_render = True
    setup_preview(samples)
    write_placement(tris)
    blend = os.path.join(ROOT, 'NaveArcade.blend')
    bpy.ops.wm.save_as_mainfile(filepath=blend)
    bpy.ops.file.make_paths_relative()
    for img in bpy.data.images:
        if img.filepath and not img.filepath.startswith('//'):
            img.filepath = bpy.path.relpath(img.filepath)
    bpy.ops.wm.save_mainfile()
    note('texture paths are relative:', all(i.filepath.startswith('//') for i in bpy.data.images if i.filepath))
    if '--no-export' not in argv:
        B.export_glb(os.path.join(ROOT, 'NaveArcade.glb'), EXPORT)
        B.export_glb(os.path.join(ROOT, 'NaveArcade.collision.glb'), coll)
        for f in ('NaveArcade.glb', 'NaveArcade.collision.glb', 'NaveArcade.blend'):
            note('FILE %-28s %.2f MB' % (f, os.path.getsize(os.path.join(ROOT, f)) / 1e6))
        os.makedirs(PREVIEW, exist_ok=True)
        with open(os.path.join(PREVIEW, 'build_log.txt'), 'w', encoding='utf-8') as f:
            f.write('\n'.join(LOGLINES) + '\n')
    if keys:
        render(keys, res)


main()
