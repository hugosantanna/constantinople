"""The nave face of the arcade wall above the capitals: the hero surface.

White Proconnesian slabs carved all over in flat sharp relief (KNOWN):
an archivolt band of upright leaves between two bead rows round each arch
that turns level over the capitals; in each spandrel a fillet frame shaped
like half a hexagon, a disc of coloured stone in a carved ring, and
scrolling acanthus filling every field (the rinceau itself is designed
here: CONJECTURE in its drawing, KNOWN in kind).

Painted as one strip, X -11.2..11.2 by Z 10.45..12.50 (8192 x 1024, 2.7 by
2.0 mm per pixel) and stored as 4096 x 2048 with the -X half on top.
Spandrel_Height.png (4096 x 512, not stacked) carries the broad relief for
the build script, which displaces the wall mesh with it.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from texenv import L, T, F, check, save_gray, normal_aniso, stack_halves, cut
from texlib import col, lerp, smooth, fbm, vnoise, blur, rng

W, H = L.SP_W, L.SP_H
PX = 2 * L.PIER_X / W
PZ = (L.SP_Z1 - L.SP_Z0) / H
S = 2                                   # supersampling of the drawn carving
GROUND = 0.024                          # depth of the cut ground, metres
H_LO, H_RANGE = -0.030, 0.040           # Spandrel_Height.png: grey 0..255 in metres
FRAME = [(-0.50, 10.90), (-0.70, 11.40), (-1.22, 11.97), (1.22, 11.97), (0.70, 11.40), (0.50, 10.90)]
TOP_FILLET = 12.395


def P(x, z):
    return ((x + L.PIER_X) / PX * S, (L.SP_Z1 - z) / PZ * S)


def poly(d, pts, fill=255, outline=0, width=2):
    d.polygon([P(*p) for p in pts], fill=fill, outline=outline, width=width)


def finger(d, x, z, a, ln, wd, fill=255):
    c, s_ = math.cos(a), math.sin(a)
    pts = []
    for t, w in ((0, 0.45), (0.38, 1.0), (0.74, 0.58), (1.0, 0.0), (0.74, -0.50), (0.38, -0.92), (0, -0.45)):
        pts.append((x + c * ln * t - s_ * wd * w, z + s_ * ln * t + c * wd * w))
    poly(d, pts, fill, 0, 3)


def leaf(d, x, z, a, ln, n=3, spread=0.50, wd=0.26):
    """A flat acanthus leaf of n pointed fingers fanned about direction a."""
    offs = [(k - (n - 1) / 2) * spread for k in range(n)]
    for o in sorted(offs, key=lambda o: -abs(o)):
        finger(d, x, z, a + o, ln * (1.0 - 0.28 * abs(o) / max(spread, 1e-6) * (1 if n > 1 else 0)), ln * wd)


def ribbon(d, pts, w0, w1):
    lft, rgt = [], []
    n = len(pts)
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2
        lft.append((x - math.sin(ang) * w, z + math.cos(ang) * w))
        rgt.append((x + math.sin(ang) * w, z - math.cos(ang) * w))
    poly(d, lft + rgt[::-1], 255, 0, 3)
    d.line([P(*p) for p in pts], fill=120, width=2)             # a cut line down the stem


def rosette(d, x, z, r, n, a0):
    for k in range(n):
        a = a0 + 2 * math.pi * k / n
        pts = [(x + r * 0.18 * math.cos(a - 0.9), z + r * 0.18 * math.sin(a - 0.9))]
        for t, w in ((0.55, 0.36), (0.95, 0.20), (1.0, 0.0), (0.95, -0.20), (0.55, -0.36)):
            pts.append((x + r * t * math.cos(a) - r * w * math.sin(a), z + r * t * math.sin(a) + r * w * math.cos(a)))
        pts.append((x + r * 0.18 * math.cos(a + 0.9), z + r * 0.18 * math.sin(a + 0.9)))
        poly(d, pts, 255, 0, 3)
    q0, q1 = P(x - r * 0.2, z + r * 0.2), P(x + r * 0.2, z - r * 0.2)
    d.ellipse([q0[0], q0[1], q1[0], q1[1]], fill=255, outline=0, width=3)


def spiral(d, c, r, a0, dirn, turns, w, rnd, lead=None):
    """A stem curling in on itself with leaves on its outer side and a
    flower at the heart.  c centre, r outer radius, a0 start angle, dirn
    +1 anticlockwise.  lead: polyline that runs into the start of the curl."""
    n = int(60 * turns)
    pts = []
    for i in range(n + 1):
        t = i / n
        rad = r * (1 - 0.70 * t ** 0.9)
        a = a0 + dirn * 2 * math.pi * turns * t
        pts.append((c[0] + rad * math.cos(a), c[1] + rad * math.sin(a)))
    full = (lead or []) + pts
    # leaves spring from the outside of the stem, pointing on along it
    step = max(3, int(n / (turns * 9.5)))
    for i in range(2, n - 4, step):
        t = i / n
        a, b = pts[i], pts[i + 1]
        tang = math.atan2(b[1] - a[1], b[0] - a[0])
        ln = r * (0.80 - 0.50 * t) * rnd.uniform(0.9, 1.1)
        leaf(d, a[0], a[1], tang - dirn * (0.95 + rnd.normal(0, 0.06)), ln, 5, 0.40, 0.30)
        if t < 0.5:
            leaf(d, a[0], a[1], tang + dirn * 0.95, ln * 0.60, 3, 0.5, 0.30)   # small leaf turned into the curl
    if lead:
        for i in range(1, len(lead) - 1, max(1, len(lead) // 4)):
            a, b = lead[i], lead[i + 1]
            tang = math.atan2(b[1] - a[1], b[0] - a[0])
            for sd in (-1, 1):
                leaf(d, a[0], a[1], tang + sd * 0.9, r * 0.55, 5, 0.40, 0.30)
    ribbon(d, full, w * 1.35, w * 0.6)
    rosette(d, c[0], c[1], r * 0.36, 6, rnd.uniform(0, 1))


def cross(d, x, z, h, arms=4):
    """Small cross with flared ends."""
    for k in range(arms):
        a = math.pi / 2 + 2 * math.pi * k / arms
        ln = h / 2 * (1.0 if arms == 4 and k in (0, 2) else 0.82)
        c, s_ = math.cos(a), math.sin(a)
        w0, w1 = h * 0.055, h * 0.13
        poly(d, [(x - s_ * w0, z + c * w0), (x + c * ln - s_ * w1, z + s_ * ln + c * w1), (x + c * ln + s_ * w1, z + s_ * ln - c * w1), (x + s_ * w0, z - c * w0)], 255, 0, 2)


def draw_carving():
    """Everything that is drawn rather than computed: the scrolls of each
    spandrel and of the strip under the cornice."""
    im = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(im)
    for k, xc in enumerate(L.COL_X):
        r = rng(5370 + k)
        j = lambda s_: float(r.normal(0, s_))
        for sg in (-1, 1):
            # inside the frame: a stem from the wreath at the foot, a large curl, a branch to a second curl
            c1 = (xc + sg * (0.295 + j(0.008)), 11.345 + j(0.008))
            a0 = math.radians(-118) if sg > 0 else math.radians(-62)
            st = (c1[0] + 0.19 * math.cos(a0), c1[1] + 0.19 * math.sin(a0))
            lead = [(xc + sg * 0.085, 11.045), (xc + sg * 0.13, 11.10), ((xc + sg * 0.15 + st[0]) / 2, (11.13 + st[1]) / 2 - 0.01), st]
            spiral(d, c1, 0.19, a0, sg, 1.45, 0.040, r, lead)
            c2 = (xc + sg * (0.745 + j(0.01)), 11.735 + j(0.008))
            b0 = math.radians(205) if sg > 0 else math.radians(-25)
            s2 = (c2[0] + 0.145 * math.cos(b0), c2[1] + 0.145 * math.sin(b0))
            p1 = (c1[0] + sg * 0.19 * math.cos(math.radians(15)), c1[1] + 0.19 * math.sin(math.radians(15)))
            lead2 = [p1, (p1[0] + sg * 0.05, p1[1] + 0.09), ((p1[0] + s2[0]) / 2 + sg * 0.02, (p1[1] + s2[1]) / 2 + 0.03), s2]
            spiral(d, c2, 0.145, b0, -sg, 1.3, 0.032, r, lead2)
            # a leaf that climbs the inner side of the frame under the disc ring
            for t in (0.0, 0.5, 1.0):
                leaf(d, xc + sg * (0.50 + 0.08 * t), 11.60 + 0.10 * t, math.pi / 2 - sg * 0.5, 0.10, 3, 0.5)
            # outside the frame: small leaves up the gap beside the archivolt
            for t in range(9):
                z = 10.97 + 0.105 * t
                fx = 0.50 + (z - 10.90) * 0.40 if z < 11.40 else 0.70 + (z - 11.40) * 0.912
                x = xc + sg * (fx + 0.055)
                if L.extrados(x) + 0.05 < z:
                    leaf(d, x, z, math.pi / 2 - sg * 0.55, min(0.10, 0.04 + 0.5 * abs(abs(x - xc) - fx)) + 0.035, 3, 0.5)
            # under the cornice: a curl beside the disc and a tendril running to the arch crown
            c4 = (xc + sg * (0.80 + j(0.01)), 12.185 + j(0.006))
            e0 = math.radians(215) if sg > 0 else math.radians(-35)
            s4 = (c4[0] + 0.165 * math.cos(e0), c4[1] + 0.165 * math.sin(e0))
            lead4 = [(xc + sg * 0.47, 12.02), (xc + sg * 0.56, 12.035), s4]
            spiral(d, c4, 0.165, e0, -sg, 1.35, 0.034, r, lead4)
            lim = 2.30 if abs(xc + sg * 2.35) < 7 else 2.52            # toward a middle arch or an end arch
            path = []
            for i in range(41):
                dx = 0.97 + (lim - 0.97) * i / 40
                x = xc + sg * dx
                z = max(L.extrados(x) + 0.062, 12.30 - 0.20 * math.exp(-((dx - 0.97) / 0.16) ** 2) + 0.012 * math.sin(dx * 9))
                path.append((x, min(z, TOP_FILLET - 0.05)))
            for i in range(2, 39, 4):
                a, b = path[i], path[i + 1]
                tang = math.atan2(b[1] - a[1], b[0] - a[0])
                room = min(TOP_FILLET - a[1], a[1] - L.extrados(a[0])) - 0.012
                for sd in (-1, 1):
                    leaf(d, a[0], a[1], tang + sd * 0.85, max(0.035, min(0.11, room * 1.25)), 3, 0.48)
            ribbon(d, path, 0.028, 0.012)
            leaf(d, path[-1][0], path[-1][1], 0 if sg > 0 else math.pi, 0.07, 3, 0.5)
        # wreath and cross at the foot of the frame, a palmette rising from it
        for i in range(14):
            a = 2 * math.pi * i / 14
            leaf(d, xc + 0.085 * math.cos(a), 11.045 + 0.085 * math.sin(a), a + 1.35, 0.045, 1, 0.0, 0.34)
        cross(d, xc, 11.045, 0.125)
        for a, ln in ((0.0, 0.33), (-0.42, 0.24), (0.42, 0.24)):
            for t in (0.25, 0.5, 0.75):
                for sd in (-1, 1):
                    leaf(d, xc + math.sin(a) * ln * t, 11.14 + math.cos(a) * ln * t, math.pi / 2 - a + sd * 0.9, 0.05 * (1.3 - t), 1, 0.0, 0.32)
            finger(d, xc, 11.14, math.pi / 2 - a, ln, ln * 0.085)
    # the two half spandrels against the piers: one curl and a tendril
    for sg in (-1, 1):
        r = rng(5390 + sg)
        c = (sg * 10.78, 12.02)
        e0 = math.radians(-60) if sg > 0 else math.radians(240)
        st = (c[0] + 0.21 * math.cos(e0), c[1] + 0.21 * math.sin(e0))
        lead = [(sg * 11.14, 11.60), (sg * 11.08, 11.70), st]
        spiral(d, c, 0.21, e0, -sg, 1.4, 0.038, r, lead)
        path = []
        for i in range(31):
            x = sg * (10.50 - 1.05 * i / 30)
            path.append((x, min(TOP_FILLET - 0.05, max(L.extrados(x) + 0.062, 12.30))))
        for i in range(2, 29, 4):
            a, b = path[i], path[i + 1]
            tang = math.atan2(b[1] - a[1], b[0] - a[0])
            for sd in (-1, 1):
                leaf(d, a[0], a[1], tang + sd * 0.85, max(0.035, min(0.10, (TOP_FILLET - a[1]) * 1.2)), 3, 0.48)
        ribbon(d, path, 0.026, 0.012)
        for z in (11.62, 11.78):
            leaf(d, sg * 11.12, z, math.pi / 2 + sg * 0.5, 0.09, 3, 0.5)
    fill_gaps(im, d)
    im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im, F) / 255


def fill_gaps(im, d):
    """The carving covers the whole surface (KNOWN): wherever the drawn
    scrolls leave bare ground, set a leaf sized to the gap, largest first."""
    cell = 0.008
    nx, nz = int(2 * L.PIER_X / cell), int((L.SP_Z1 - L.SP_Z0) / cell)
    occ = np.asarray(im.resize((nx, nz), Image.BOX), F) > 20
    xs = -L.PIER_X + (np.arange(nx) + 0.5) * cell
    zs = L.SP_Z1 - (np.arange(nz) + 0.5) * cell
    ext = np.array([L.extrados(float(x)) for x in xs])
    Xc, Zc = np.meshgrid(xs, zs)
    allowed = (Zc > ext[None, :] + 0.022) & (Zc < TOP_FILLET - 0.022)
    lim = Image.new('L', (nx, nz), 0)
    ld = ImageDraw.Draw(lim)
    for xc in L.COL_X:
        pts = [((x + xc + L.PIER_X) / cell, (L.SP_Z1 - z) / cell) for x, z in FRAME + [FRAME[0]]]
        ld.line(pts, fill=255, width=7)
        allowed &= np.hypot(Xc - xc, Zc - L.DISC_Z) > L.DISC_R + L.DISC_RING + 0.03
        allowed &= np.hypot(Xc - xc, Zc - 11.045) > 0.14
    allowed &= np.asarray(lim) == 0
    free = allowed & ~ndi.binary_dilation(occ, iterations=1)
    dmain = ndi.gaussian_filter(ndi.distance_transform_edt(~occ).astype(F), 2.0)
    gz, gx = np.gradient(dmain)
    dist = ndi.distance_transform_edt(free) * cell
    r = rng(5399)
    count = 0
    while count < 6000:
        i = int(np.argmax(dist))
        iz, ix = divmod(i, nx)
        rho = float(dist[iz, ix])
        if rho < 0.020:
            break
        rho = min(rho, 0.075)
        x, z = float(xs[ix]), float(zs[iz])
        ang = math.atan2(-float(gz[iz, ix]), float(gx[iz, ix])) + float(r.normal(0, 0.35))      # away from the nearest stem (rows run downward)
        if abs(float(gz[iz, ix])) + abs(float(gx[iz, ix])) < 1e-3:
            ang = math.pi / 2 + float(r.normal(0, 0.6))
        ln = rho * 1.9
        leaf(d, x - math.cos(ang) * ln * 0.55, z - math.sin(ang) * ln * 0.55, ang, ln, 5 if rho > 0.035 else 3, 0.42, 0.30)
        k = int(rho / cell) + 2
        z0, z1, x0, x1 = max(0, iz - k), min(nz, iz + k + 1), max(0, ix - k), min(nx, ix + k + 1)
        zz, xx = np.mgrid[z0:z1, x0:x1]
        free[z0:z1, x0:x1] &= np.hypot((zz - iz), (xx - ix)) * cell > rho * 0.92
        m = 3 * k
        z0, z1, x0, x1 = max(0, iz - m), min(nz, iz + m + 1), max(0, ix - m), min(nx, ix + m + 1)
        sub = np.pad(free[z0:z1, x0:x1], 1, constant_values=False if False else True)
        dist[z0:z1, x0:x1] = np.minimum(dist[z0:z1, x0:x1], ndi.distance_transform_edt(sub)[1:-1, 1:-1] * cell)
        count += 1
    print('gap leaves', count, flush=True)


def seg_dist(X, Z, a, b):
    """Distance to segment ab, the coordinate along it, and the signed side."""
    ax, az = a
    bx, bz = b
    ln = math.hypot(bx - ax, bz - az)
    ux, uz = (bx - ax) / ln, (bz - az) / ln
    t = (X - ax) * ux + (Z - az) * uz
    side = (X - ax) * (-uz) + (Z - az) * ux
    tc = np.clip(t, 0, ln)
    d = np.hypot(X - (ax + ux * tc), Z - (az + uz * tc))
    return d, t, side


def gen_spandrel():
    shape = (H, W)
    rows, cols = T.grid(shape)
    X = (-L.PIER_X + (cols + 0.5) * PX).astype(F)
    Z = (L.SP_Z1 - (rows + 0.5) * PZ).astype(F)
    del rows, cols
    xs = X[0]
    ext = np.array([L.extrados(float(x)) for x in xs], F)[None, :]
    sof = np.array([L.arch_soffit(float(x)) or 0.0 for x in xs], F)[None, :]
    opening = Z < sof
    # ---- archivolt band coordinates: d across (0 at the opening), s along
    d_arch = np.full(shape, 9.0, F)
    s_arch = np.zeros(shape, F)
    for (xc, a, b) in L.ARCHES:
        dx, dz = X - xc, Z - L.SPRING
        rho = np.hypot(dx / a, dz / b)
        g = np.hypot(dx / (a * a), dz / (b * b)) / np.maximum(rho, 1e-6)
        dd = np.where(dz >= 0, (rho - 1) / np.maximum(g, 1e-6), 9.0)
        th = np.arctan2(dz / b, dx / a)
        ss = th * (a + b) / 2 * 1.08 + xc * 3.7
        s_arch = np.where(dd < d_arch, ss, s_arch)
        d_arch = np.minimum(d_arch, dd)
    d_lvl = Z - L.SPRING
    over_cap = np.zeros(shape, bool)
    for xc in L.COL_X:
        over_cap |= np.abs(X - xc) < L.CAP_TOP / 2 + 0.30
    use_lvl = over_cap & (d_lvl < d_arch) & (d_lvl >= 0)
    dband = np.where(use_lvl, d_lvl, d_arch)
    sband = np.where(use_lvl, X, s_arch)
    band = (dband >= 0) & (dband < L.ARCHIVOLT) & ~opening & (Z >= L.SPRING)
    field = (Z >= ext) & (Z < L.SPANDREL_Z1) & ~band
    # ---- the drawn carving, kept clear of the borders
    carve = draw_carving()
    carve = np.where(field & (Z < TOP_FILLET - 0.012) & (Z > ext + 0.016), carve, 0)
    # ---- frames, discs and rings (computed)
    frame = np.zeros(shape, F)            # flat fillet
    teeth = np.zeros(shape, F)            # row of small drilled triangles inside it
    disc = np.zeros(shape, bool)
    ring = np.zeros(shape, F)             # 0..1 radial coordinate across the carved ring, where it exists
    ringm = np.zeros(shape, bool)
    stone_id = np.zeros(shape, np.int8)
    for k, xc in enumerate(L.COL_X):
        c0, c1 = int((xc - 1.5 + L.PIER_X) / PX), int((xc + 1.5 + L.PIER_X) / PX)
        sl = (slice(None), slice(c0, c1))
        Xs, Zs = X[sl] - xc, Z[sl]
        rr = np.hypot(Xs, Zs - L.DISC_Z)
        fr = np.zeros(Xs.shape, F)
        tt = np.zeros(Xs.shape, F)
        pts = FRAME + [FRAME[0]]
        for a, b in zip(pts[:-1], pts[1:]):
            dd, t, side = seg_dist(Xs, Zs, a, b)
            fr = np.maximum(fr, smooth(0.0125, 0.0105, dd))
            inner = side < 0                                          # the polygon is listed clockwise: inside is to the right
            tooth = np.abs((t / 0.024) % 1.0 - 0.5) * 2                # 0 at a tooth tip line, 1 between
            dep = (dd - 0.0125) / 0.016
            tt = np.maximum(tt, ((dep > 0) & (dep < 1 - tooth) & inner & (t > 0.01) & (t < math.hypot(b[0] - a[0], b[1] - a[1]) - 0.01)).astype(F))
        clear = rr > L.DISC_R + L.DISC_RING + 0.012
        frame[sl] = np.maximum(frame[sl], fr * clear)
        teeth[sl] = np.maximum(teeth[sl], tt * clear)
        dk = rr < L.DISC_R
        rk = (rr >= L.DISC_R) & (rr < L.DISC_R + L.DISC_RING)
        disc[sl] |= dk
        ringm[sl] |= rk
        ring[sl] = np.where(rk, (rr - L.DISC_R) / L.DISC_RING, ring[sl])
        stone_id[sl] = np.where(dk, k + 1, stone_id[sl])
        # nothing drawn runs under the ring or the frame
        carve[sl] = np.where((rr < L.DISC_R + L.DISC_RING + 0.014) | (fr > 0.05) | (tt > 0), 0, carve[sl])
        # ring carving: beads inside, a wreath of leaves, a fillet outside
        th = np.arctan2(Zs - L.DISC_Z, Xs)
        q = ring[sl]
        bead = (np.hypot((q - 0.12) * L.DISC_RING, ((th * 40 / (2 * math.pi)) % 1.0 - 0.5) * 2 * math.pi * 0.305 / 40) < 0.0105)
        lf = ((th * 22 / (2 * math.pi) + q * 0.9) % 1.0)
        wre = (q > 0.27) & (q < 0.80) & (np.abs(lf - 0.5) < 0.40 * np.sin(np.clip((q - 0.27) / 0.53, 0, 1) * math.pi) ** 0.5)
        fil = (q > 0.84)
        ring[sl] = np.where(rk, np.where(bead | wre | fil, 1.0, 0.0), ring[sl])
    # ---- relief
    edt = ndi.distance_transform_edt(carve > 0.5, sampling=(PZ * 1000, PX * 1000))       # millimetres
    top = np.clip(edt / 3.2, 0, 1) ** 0.65 * np.clip(carve * 1.25, 0, 1)                 # flat-topped, eased edges
    height = np.where(field, -GROUND + GROUND * top, 0.0).astype(F)
    solid = np.where(field, top, 1.0).astype(F)
    # borders of the field: plain fillets along the archivolt, under the cornice
    brd = field & ((Z <= ext + 0.016) | (Z >= TOP_FILLET))
    height = np.where(brd, 0.0, height); solid = np.where(brd, 1.0, solid)
    beadz = (np.abs(Z - (TOP_FILLET + 0.014)) < 0.009) & (np.abs((X / 0.022) % 1.0 - 0.5) < 0.36)
    height = np.where(field & (Z >= TOP_FILLET), np.where(beadz, 0.004, 0.0) + 0.003 * (Z > TOP_FILLET + 0.028), height)
    fm = np.maximum(frame, teeth)
    height = np.where(fm > 0.05, lerp(height, 0.003, np.clip(fm, 0, 1)), height)
    solid = np.maximum(solid, fm)
    height = np.where(ringm, -0.012 + 0.016 * blur(ring, 0.9), height)
    solid = np.where(ringm, np.clip(blur(ring, 0.9), 0, 1), solid)
    height = np.where(disc, -0.010, height)
    solid = np.where(disc, 1.0, solid)
    # archivolt band: the opening-side roll is geometry; the map cuts the leaves and beads
    q = np.clip(dband / L.ARCHIVOLT, 0, 1)
    lp = (sband / 0.082) % 1.0
    lt = np.clip((q - 0.30) / 0.50, 0, 1)                                                # 0 foot .. 1 tip of the upright leaf
    lw = 0.46 * np.sin(np.clip(lt * 1.12, 0, 1) * math.pi * 0.5 + 0.0) * (1 - lt) ** 0.45 + 0.04
    leafb = (q > 0.30) & (q < 0.80) & (np.abs(lp - 0.5) < lw) & (np.abs(lp - 0.5) > 0.035 * (1 - lt))
    dart = (q > 0.30) & (q < 0.62) & ((lp < 0.035) | (lp > 0.965))
    bp = (sband / 0.024) % 1.0
    beads = ((np.abs(q - 0.245) < 0.034) | (np.abs(q - 0.855) < 0.034)) & (np.abs(bp - 0.5) < 0.38)
    plain = (q <= 0.19) | (q >= 0.91)
    bsolid = (leafb | dart | beads | plain).astype(F)
    bsolid = blur(bsolid, 0.7)
    hb = -0.013 + 0.013 * bsolid + 0.003 * blur(beads.astype(F), 0.8)
    height = np.where(band, hb, height)
    solid = np.where(band, bsolid, solid)
    # crosses on the band at each arch crown (KNOWN by text only): a plain disc with a six-armed cross
    cim = Image.new('L', (W * S, H * S), 0)
    cd = ImageDraw.Draw(cim)
    for (xc, a, b) in L.ARCHES:
        cross(cd, xc, L.CROWN + 0.155, 0.15, 6)
    cm = np.asarray(cim.resize((W, H), Image.LANCZOS), F) / 255
    for (xc, a, b) in L.ARCHES:
        rr = np.hypot(X - xc, Z - (L.CROWN + 0.155))
        pad = (rr < 0.098)
        height = np.where(pad, -0.008 + 0.010 * cm + 0.006 * (rr > 0.084), height)
        solid = np.where(pad, np.maximum(cm, (rr > 0.084).astype(F)), solid)
    del cim, cd
    # ---- slab joints, cracks, losses, the later repair
    joint = np.zeros(shape, F)
    for xj in L.spandrel_joints():
        wob = 0.004 * fbm((H, 1), (40, 1), int(abs(xj) * 100) + 3, 3)
        joint = np.maximum(joint, smooth(0.0034, 0.0012, np.abs(X - xj - wob)) * (Z > ext - 0.31))
    for xc in L.COL_X:                                       # each spandrel slab is also bedded on the level band
        joint = np.maximum(joint, smooth(0.003, 0.001, np.abs(Z - L.ARCHIVOLT_LEVEL)) * (np.abs(X - xc) < 0.62))
    r = rng(5377)
    lines = []
    for (x0, z0, ang, ln) in ((-4.52, 12.28, 1.25, 0.34), (0.35, 12.10, 1.9, 0.5), (2.9, 11.0, 1.2, 1.2), (-7.6, 11.1, 2.0, 1.0),
                              (8.3, 11.3, 1.1, 1.3), (-1.2, 11.3, 1.7, 0.7), (5.1, 12.05, 1.5, 0.45), (-10.3, 11.7, 1.3, 0.9)):
        px0, pz0 = (x0 + L.PIER_X) / PX, (L.SP_Z1 - z0) / PZ
        for pl in T.crack_path(r, px0, pz0, -ang, ln / PZ, wander=0.16, branch=0.02):
            lines.append([(min(max(p[0], 2), W - 3), min(max(p[1], 2), H - 3)) for p in pl])
    crack = np.clip(T.line_mask(shape, lines, 1, 0.55) * 2.3, 0, 1) * ~opening
    nz = fbm(shape, (20, 160), 5378, 3)
    nf = fbm(shape, (170, 1360), 5379, 2)
    loss = np.zeros(shape, F)
    for (lx, lz, lr) in L.LOSSES:
        dd = np.hypot(X - lx, (Z - lz) * 1.15) / lr + 0.30 * nz + 0.08 * nf
        loss = np.maximum(loss, smooth(1.0, 0.90, dd))
    loss = loss * (field | band) * ~disc
    rp = L.REPAIR
    rep = (X > rp['x0']) & (X < rp['x1']) & (Z > rp['z0']) & (Z < rp['z1'])
    repj = rep & ((X < rp['x0'] + 0.006) | (X > rp['x1'] - 0.006) | (Z < rp['z0'] + 0.005) | (Z > rp['z1'] - 0.005))
    tool = np.sin((X * 0.8 + Z) * 260 + 5 * nz) * 0.5 + 0.5                               # claw-chisel strokes left on the patch
    height = np.where(rep, -0.004 + 0.0012 * tool, height)
    solid = np.where(rep, 1.0, solid)
    height = lerp(height, -GROUND + 0.004 + 0.004 * nz + 0.0015 * nf, loss)
    solid = lerp(solid, 0.55, loss)
    height = height - 0.006 * joint - 0.005 * repj - 0.004 * crack
    # ---- colour
    marble, veinm = T.white_marble(shape, 1537)
    low = fbm(shape, (3, 24), 5381, 4)
    mid = fbm(shape, (24, 190), 5382, 4)
    fine = fbm(shape, (250, 2000), 5383, 2)
    hol = 1 - np.clip(solid, 0, 1)
    cav = np.clip(blur(hol, (3.5, 2.6)) * 1.3, 0, 1)
    c = marble * col(0.975, 0.945, 0.875)
    slabtone = np.zeros(shape, F)
    edges = [-L.PIER_X] + L.spandrel_joints() + [L.PIER_X]
    for i, (a, b) in enumerate(zip(edges[:-1], edges[1:])):
        slabtone = np.where((X >= a) & (X < b), [0.0, -0.05, 0.03, -0.02, 0.04, -0.04][i], slabtone)
    c = c * (1 + slabtone)[..., None]
    rc, _ = cut('proc', int((rp['z1'] - rp['z0']) / PZ) + 2, int((rp['x1'] - rp['x0']) / PX) + 2, 5384)
    r0, c0 = int((L.SP_Z1 - rp['z1']) / PZ), int((rp['x0'] + L.PIER_X) / PX)
    patch = c[r0:r0 + rc.shape[0], c0:c0 + rc.shape[1]]
    c[r0:r0 + rc.shape[0], c0:c0 + rc.shape[1]] = np.where(rep[r0:r0 + rc.shape[0], c0:c0 + rc.shape[1], None], rc[:patch.shape[0], :patch.shape[1]] * col(0.93, 0.92, 0.90), patch)
    # dirt of six centuries: brown in every cut, a warm skin on the faces, runs down from the cornice, smoke over the crowns
    streak = smooth(0.0, 0.8, fbm(shape, (2, 520), 5385, 3))
    runs = np.exp(-(L.SPANDREL_Z1 - Z) / (0.25 + 0.9 * streak)) * (0.35 + 0.65 * streak)
    smoke = np.zeros(shape, F)
    for (xc, a, b) in L.ARCHES:
        smoke = np.maximum(smoke, np.exp(-((X - xc) / 0.75) ** 2) * smooth(12.6, 11.9, Z) * smooth(11.6, 12.0, Z))
    skin = np.clip(0.30 * smooth(-0.3, 0.7, low) + 0.22 * smooth(-0.2, 0.8, mid) + 0.55 * runs + 0.45 * smoke * (0.6 + 0.4 * mid), 0, 1)
    c = c * lerp(1.0, col(0.62, 0.54, 0.43), np.clip(cav * 0.85 + skin * 0.75, 0, 1)[..., None])
    # old colour: the ground was red under gold (KNOWN); it lingers in the cuts, best under the cornice and beside the piers
    paint = smooth(0.0, 0.7, fbm(shape, (5, 44), 5386, 4) + 0.5 * smooth(11.7, 12.4, Z) - 0.25)
    flake = fbm(shape, (200, 1600), 5387, 3) * 0.5 + 0.5
    red = smooth(0.35, 0.7, hol) * smooth(0.50, 1.0, paint * 1.1 - 0.45 * flake + 0.10) * (field | band) * (1 - loss)
    shelter = smooth(0.10, 0.5, cav) * (1 - smooth(0.5, 0.9, hol))
    goldm = (flake < 0.55 * paint * (0.03 + 0.97 * shelter)) & (hol < 0.5) & (field | band | ringm) & ~rep & (loss < 0.2)
    bole = smooth(0.0, 0.22, 0.85 * paint * (0.03 + 0.97 * shelter) + 0.05 - flake) * (hol < 0.55) * ~goldm * (field | band | ringm) * ~rep * (1 - loss)
    c = lerp(c, col(0.075, 0.062, 0.052) * (1 + 0.25 * mid)[..., None], smooth(0.35, 0.85, hol)[..., None])   # the cut ground reads dark
    c = lerp(c, col(0.25, 0.095, 0.065) * (1 + 0.25 * fine)[..., None], (red * 0.55)[..., None])
    c = lerp(c, col(0.47, 0.20, 0.13) * (1 + 0.2 * fine)[..., None], (bole * 0.40)[..., None])
    c = np.where(goldm[..., None], col(0.80, 0.60, 0.25) * (0.85 + 0.25 * fine)[..., None], c)
    # dust on the floor of each cut (the lower edge of every hollow)
    ledge = hol * np.clip(blur(np.roll(np.clip(solid, 0, 1), -4, 0), (1.6, 1.6)) * 1.5 - 0.3, 0, 1)
    c = lerp(c, col(0.34, 0.29, 0.235) * (1 + 0.2 * fine)[..., None], (np.clip(ledge * (0.5 + 0.6 * smooth(-0.3, 0.5, mid)), 0, 1) * 0.7)[..., None])
    c = lerp(c, col(0.60, 0.555, 0.48) * (1 + 0.10 * fine + 0.12 * nz)[..., None], (loss * 0.9)[..., None])   # scars: rough, paler
    c = lerp(c, col(0.07, 0.06, 0.05), np.clip(joint + repj * 0.8, 0, 1)[..., None] * 0.9)
    c = lerp(c, col(0.08, 0.07, 0.06), crack[..., None] * 0.8)
    # discs of coloured stone
    rough = 0.40 + 0.13 * fine + 0.30 * cav + 0.45 * smooth(0.35, 0.8, hol) + 0.25 * skin
    for k, xc in enumerate(L.COL_X):
        n = int(2 * L.DISC_R / PX) + 6
        m_ = int(2 * L.DISC_R / PZ) + 6
        kind = L.DISCS[k]
        if kind == 'porphyry':
            st, sm = cut('porphyry2', m_, n, 5390 + k)
        elif kind == 'verde':
            st, sm = cut('verde', m_, n, 5390 + k)
        else:                                               # the pale rose-violet disc seen in one photograph
            st, sm = cut('pavonazzetto', m_, n, 5390 + k)
            st = lerp(st, st * col(0.93, 0.74, 0.80), 0.7)
        st = np.asarray(Image.fromarray((np.clip(st, 0, 1) * 255).astype(np.uint8)).resize((n, m_), Image.BICUBIC), F) / 255
        r0, c0 = int((L.SP_Z1 - L.DISC_Z) / PZ) - m_ // 2, int((xc + L.PIER_X) / PX) - n // 2
        sl = (slice(r0, r0 + m_), slice(c0, c0 + n))
        dk = disc[sl]
        dirt = (0.25 + 0.35 * smooth(-0.3, 0.6, mid[sl]) + 0.5 * runs[sl])
        st = st * lerp(1.0, col(0.66, 0.58, 0.48), np.clip(dirt, 0, 1) * 0.7)
        c[sl] = np.where(dk[..., None], st, c[sl])
        rough[sl] = np.where(dk, 0.52 + 0.25 * np.clip(dirt, 0, 1) + 0.10 * fine[sl], rough[sl])   # polished once, dusty now
    rough = np.where(goldm, 0.30 + 0.15 * fine, rough)
    rough = lerp(rough, 0.86, loss)
    rough = np.where(rep, 0.62 + 0.1 * tool, rough)
    rough = np.maximum(rough, 0.9 * np.maximum(joint, crack))
    c = np.where(opening[..., None], col(0.30, 0.28, 0.25), c)                               # never seen
    height = (height + 0.0004 * fine + 0.0006 * mid * (1 - hol)).astype(F)
    ao = np.clip(1 - 0.80 * smooth(0.2, 0.9, cav), 0.15, 1) * (1 - 0.5 * np.maximum(joint, crack))
    # ---- what the mesh carries (broad) and what the normal map carries
    broad = ndi.gaussian_filter(np.where(band, 0.0, height), (7.0, 5.2), mode='nearest')
    broad = np.where(band, 0.0, broad)
    det = height - 0.80 * broad
    nrm = normal_aniso(det.astype(F), PX, PZ, 0.85)
    metal = goldm.astype(F) * 0.9
    T.save('Spandrel', stack_halves(c), None, None, stack_halves(np.clip(rough, 0.08, 1)), metal=stack_halves(metal),
           ao=stack_halves(ao), normal=stack_halves(nrm))
    hm = np.clip((broad - H_LO) / H_RANGE, 0, 1)
    hm = np.asarray(Image.fromarray(hm.astype(F), 'F').resize((4096, 512), Image.BILINEAR), F)
    save_gray('Spandrel_Height', hm)
    check('spandrel', c, 8192)
    c0 = int((2.35 - 1.9 + L.PIER_X) / PX)
    check('spandrel_one', c[:, c0:c0 + int(3.8 / PX)], 1400)
    check('spandrel_h', np.clip((height - H_LO) / H_RANGE, 0, 1)[:, c0:c0 + int(3.8 / PX)], 1400)


if __name__ == '__main__':
    gen_spandrel()
