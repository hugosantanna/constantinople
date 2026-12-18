"""Openwork plate designs for the lighting kit, as signed distance fields.

Pure NumPy, so the same module runs inside Blender (build_lighting.py) and in
the system Python.  A design is a 2D field f(x, y) in metres, negative where
there is metal.  Shapes are joined with a smooth minimum, which gives the
filleted junctions of a cast plate, and the sampling grid is warped a little
so nothing is truly round or straight.  contours() traces the outline
(marching squares) and simplify() thins it for the triangulator.

    python plates.py <folder>      writes a black-and-white picture of each design
"""
import math
import numpy as np


# ------------------------------------------------------------------ field tools
def grid(R, h, seed=1.0, amp=0.0016):
    """Square sampling grid of half-size R and step h, warped by amp metres."""
    n = int(round(2 * R / h)) + 1
    ax = np.linspace(-R, R, n)
    X, Y = np.meshgrid(ax, ax)
    Xw = X + amp * (np.sin(X * 23 + Y * 17 + seed) + np.sin(X * 47 - Y * 31 + 2.1 * seed)) / 2
    Yw = Y + amp * (np.sin(X * 19 - Y * 27 + 3.3 * seed) + np.sin(X * 43 + Y * 37 + 0.7 * seed)) / 2
    return Xw, Yw, -R, h


def fold(X, Y, n, phase=0.0):
    """Repeat n times round the centre: coordinates in the frame of the nearest repeat."""
    th = np.arctan2(Y, X) - phase
    rho = np.hypot(X, Y)
    w = 2 * math.pi / n
    tm = (th + w / 2) % w - w / 2
    return rho * np.cos(tm), rho * np.sin(tm)


def disc(X, Y, cx, cy, r):
    return np.hypot(X - cx, Y - cy) - r


def ring(X, Y, cx, cy, r, w):
    return np.abs(np.hypot(X - cx, Y - cy) - r) - w / 2


def seg(X, Y, ax, ay, bx, by, w0, w1=None):
    """Bar from a to b, width w0 at a and w1 at b, round ends."""
    w1 = w0 if w1 is None else w1
    dx, dy = bx - ax, by - ay
    t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(X - ax - t * dx, Y - ay - t * dy) - (w0 + (w1 - w0) * t) / 2


def smin(a, b, k=0.004):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def join(parts, k=0.004):
    f = parts[0]
    for p in parts[1:]:
        f = smin(f, p, k)
    return f


def hole(f, X, Y, cx, cy, r):
    return np.maximum(f, r - np.hypot(X - cx, Y - cy))


def raised(parts, amount, soft=0.002):
    """Relief height: `amount` on the listed parts, fading over `soft`."""
    m = np.minimum.reduce(parts)
    return amount * np.clip(-m / soft, 0, 1)


# ------------------------------------------------------------------ designs
HOLE = 0.0265            # radius of a lamp hole
LAMP_RING = (0.034, 0.015)


def disc_plate(h=0.0015):
    """Round polykandelon, 1.0 m across, 25 lamps: after Met 1999.519.2 and
    2002.483.7 (toothed rim, spokes, rings for the lamps, a cross in the
    middle), enlarged to the size the research proposes for the Great Church."""
    X, Y, x0, h = grid(0.52, h, 1.0)
    rho = np.hypot(X, Y)
    rim = np.abs(rho - 0.468) - 0.019
    xt, yt = fold(X, Y, 45)
    teeth = disc(xt, yt, 0.4905, 0, 0.0115)
    x16, y16 = fold(X, Y, 16)
    outer = ring(x16, y16, 0.405, 0, *LAMP_RING)
    xa, ya = fold(X, Y, 16, math.pi / 16)
    ya = np.abs(ya)
    dart = join([seg(xa, ya, 0.452, 0, 0.372, 0, 0.013, 0.006), disc(xa, ya, 0.366, 0, 0.0085),
                 seg(xa, ya, 0.412, 0, 0.398, 0.017, 0.007, 0.005)], 0.003)        # barbed dart between the lamps
    band = np.abs(rho - 0.302) - 0.0075
    neck = seg(x16, y16, 0.302, 0, 0.372, 0, 0.011)
    x8, y8 = fold(X, Y, 8)
    inner = ring(x8, y8, 0.238, 0, *LAMP_RING)
    stem = join([seg(x8, y8, 0.270, 0, 0.302, 0, 0.012), seg(x8, y8, 0.120, 0, 0.206, 0, 0.0085)])
    xs, ys = fold(X, Y, 8, math.pi / 8)
    ys = np.abs(ys)
    spoke = seg(xs, ys, 0.116, 0, 0.302, 0, 0.017, 0.011)
    curl = join([ring(xs, ys, 0.205, 0.0265, 0.0165, 0.0075), disc(xs, ys, 0.255, 0, 0.0125)], 0.003)   # a pair of scroll eyes and a boss on each spoke
    med = np.abs(rho - 0.118) - 0.010
    x4, y4 = fold(X, Y, 4)
    cross = seg(x4, y4, 0.030, 0, 0.106, 0, 0.020, 0.052)                           # cross with flared arms in the medallion
    hub = ring(X, Y, 0, 0, 0.035, 0.017)
    f = join([rim, teeth, outer, dart, band, neck, inner, stem, spoke, curl, med, cross, hub])
    lamps = [(0.0, 0.0)]
    lamps += [(0.238 * math.cos(2 * math.pi * k / 8), 0.238 * math.sin(2 * math.pi * k / 8)) for k in range(8)]
    lamps += [(0.405 * math.cos(2 * math.pi * k / 16), 0.405 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
    for (cx, cy) in lamps:
        f = hole(f, X, Y, cx, cy, HOLE)
    lugs = [(0.468 * math.cos(a), 0.468 * math.sin(a)) for a in (math.radians(92 + 120 * k) for k in range(3))]   # three chains, between teeth
    for (cx, cy) in lugs:
        f = hole(f, X, Y, cx, cy, 0.006)
    rel = raised([rim, outer, inner, med, hub], 0.0022)
    out = [(x / 0.468, y / 0.468) for (x, y) in lugs]       # the chain ring goes round the rim
    return dict(f=f, rel=rel, x0=x0, h=h, t=0.0095, bev=0.0028, lamps=lamps, lugs=lugs, lug_out=out, lug_off=0.0105, lug_ring=(0.016, 0.0045))


def cross_plate(h=0.0015):
    """Cross-shaped polykandelon, 1.14 m across, 21 lamps: the form of Met
    65.25.1a (a 14th-century piece, used for its form) with flaring arms,
    a pierced roundel and a pair of rings at each arm end, enlarged."""
    X, Y, x0, h = grid(0.60, h, 2.0)
    rho = np.hypot(X, Y)
    xa, ya = fold(X, Y, 4)
    yb = np.abs(ya)
    med = np.abs(rho - 0.118) - 0.011
    hub = ring(X, Y, 0, 0, 0.035, 0.017)
    x8, y8 = fold(X, Y, 8, math.pi / 8)
    wheel = seg(x8, np.abs(y8), 0.040, 0, 0.112, 0, 0.008, 0.016)                    # eight short spokes in the medallion
    bars = seg(xa, yb, 0.112, 0.034, 0.405, 0.052, 0.015, 0.014)                     # the two edges of a flaring arm
    r1 = ring(xa, ya, 0.205, 0, *LAMP_RING)
    r2 = ring(xa, ya, 0.330, 0, *LAMP_RING)
    lug = disc(xa, ya, 0.2675, 0, 0.019)
    term = ring(xa, ya, 0.478, 0, 0.064, 0.017)
    tl = ring(xa, ya, 0.478, 0, *LAMP_RING)
    x6, y6 = fold(xa - 0.478, ya, 6, math.pi / 6)
    tspoke = seg(x6, y6, 0.038, 0, 0.058, 0, 0.008)
    flank = ring(xa, yb, 0.409, 0.096, *LAMP_RING)
    knob = join([seg(xa, ya, 0.545, 0, 0.560, 0, 0.012), disc(xa, ya, 0.566, 0, 0.0125)], 0.002)
    leaf = join([seg(xa, yb, 0.150, 0.0, 0.150, 0.036, 0.007), seg(xa, yb, 0.384, 0.0, 0.384, 0.05, 0.008)], 0.002)                # cross-ties between the arm edges
    f = join([med, hub, wheel, bars, r1, r2, lug, term, tl, tspoke, flank, knob, leaf])
    lamps = [(0.0, 0.0)]
    lugs = []
    for k in range(4):
        c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2)
        for (px, py) in ((0.205, 0), (0.330, 0), (0.478, 0), (0.409, 0.096), (0.409, -0.096)):
            lamps.append((px * c - py * s, px * s + py * c))
        lugs.append((0.2675 * c, 0.2675 * s))
    for (cx, cy) in lamps:
        f = hole(f, X, Y, cx, cy, HOLE)
    for (cx, cy) in lugs:
        f = hole(f, X, Y, cx, cy, 0.006)
    rel = raised([med, hub, r1, r2, term, tl, flank], 0.0022)
    out = [(-y / 0.2675, x / 0.2675) for (x, y) in lugs]    # the chain ring goes round the side of the lug
    return dict(f=f, rel=rel, x0=x0, h=h, t=0.0095, bev=0.0028, lamps=lamps, lugs=lugs, lug_out=out, lug_off=0.0095, lug_ring=(0.016, 0.0045))


def wheel_plate(h=0.0005):
    """Pierced suspension plate: a cross in a ring with an eye above and below,
    after the roundels of Met 33.66.1 (10th to 12th century) and 1999.519.10."""
    X, Y, x0, h = grid(0.115, h, 3.0, amp=0.0008)
    rho = np.hypot(X, Y)
    rim = np.abs(rho - 0.062) - 0.0085
    x4, y4 = fold(X, Y, 4)
    arms = seg(x4, y4, 0.0, 0, 0.058, 0, 0.007, 0.034)
    boss = disc(X, Y, 0, 0, 0.012)
    eyes = np.minimum(ring(X, Y, 0, 0.083, 0.0115, 0.009), ring(X, Y, 0, -0.083, 0.0115, 0.009))
    f = join([rim, arms, boss, eyes], 0.003)
    f = hole(f, X, Y, 0, 0, 0.0045)
    f = hole(f, X, Y, 0, 0.083, 0.007)
    f = hole(f, X, Y, 0, -0.083, 0.007)
    rel = raised([rim, boss], 0.0015, 0.001)
    return dict(f=f, rel=rel, x0=x0, h=h, t=0.007, bev=0.0018, lamps=[], lugs=[(0, 0.083), (0, -0.083)])


def spacer_plate(h=0.0005):
    """Small disc set into a chain as a spacer (Met 2002.483.7, 1999.519.10)."""
    X, Y, x0, h = grid(0.04, h, 4.0, amp=0.0006)
    f = disc(X, Y, 0, 0, 0.030)
    f = hole(f, X, Y, 0, 0.0215, 0.0042)
    f = hole(f, X, Y, 0, -0.0215, 0.0042)
    rel = raised([ring(X, Y, 0, 0, 0.013, 0.004), disc(X, Y, 0, 0, 0.004)], 0.0012, 0.001)
    return dict(f=f, rel=rel, x0=x0, h=h, t=0.003, bev=0.0012, lamps=[], lugs=[(0, 0.0215), (0, -0.0215)])


def holder_plate(h=0.0005):
    """Ring holder for one glass lamp, with three eyes for its chains."""
    X, Y, x0, h = grid(0.075, h, 5.0, amp=0.0007)
    x3, y3 = fold(X, Y, 3, math.pi / 2)
    body = ring(X, Y, 0, 0, 0.0355, 0.018)
    eye = ring(x3, y3, 0.052, 0, 0.0075, 0.0065)
    x12, y12 = fold(X, Y, 12)
    bead = disc(x12, y12, 0.0455, 0, 0.0042)
    f = join([body, eye, bead], 0.002)
    f = hole(f, X, Y, 0, 0, HOLE)
    lugs = [(0.052 * math.cos(math.pi / 2 + 2 * math.pi * k / 3), 0.052 * math.sin(math.pi / 2 + 2 * math.pi * k / 3)) for k in range(3)]
    for (cx, cy) in lugs:
        f = hole(f, X, Y, cx, cy, 0.0042)
    rel = raised([ring(X, Y, 0, 0, 0.030, 0.006)], 0.0015, 0.001)
    out = [(x / 0.052, y / 0.052) for (x, y) in lugs]
    return dict(f=f, rel=rel, x0=x0, h=h, t=0.005, bev=0.0015, lamps=[(0.0, 0.0)], lugs=lugs, lug_out=out, lug_off=0.0075, lug_ring=(0.0068, 0.0022))


DESIGNS = {'disc': disc_plate, 'cross': cross_plate, 'wheel': wheel_plate, 'spacer': spacer_plate, 'holder': holder_plate}


# ------------------------------------------------------------------ outline tracing
_CASES = {1: [(3, 0)], 2: [(0, 1)], 3: [(3, 1)], 4: [(1, 2)], 5: [(3, 0), (1, 2)], 6: [(0, 2)], 7: [(3, 2)],
          8: [(2, 3)], 9: [(0, 2)], 10: [(0, 1), (2, 3)], 11: [(1, 2)], 12: [(1, 3)], 13: [(0, 1)], 14: [(3, 0)]}


def contours(f, x0, h, level=0.0):
    """Closed outlines of f = level as lists of (x, y), by marching squares."""
    g = f - level
    ny, nx = g.shape
    b = g < 0
    case = (b[:-1, :-1] * 1 + b[:-1, 1:] * 2 + b[1:, 1:] * 4 + b[1:, :-1] * 8)
    adj = {}
    for cs, pairs in _CASES.items():
        ii, jj = np.nonzero(case == cs)
        if not len(ii):
            continue
        eid = [2 * (ii * nx + jj), 2 * (ii * nx + jj + 1) + 1, 2 * ((ii + 1) * nx + jj), 2 * (ii * nx + jj) + 1]
        for (ea, eb) in pairs:
            for a, c in zip(eid[ea].tolist(), eid[eb].tolist()):
                adj.setdefault(a, []).append(c)
                adj.setdefault(c, []).append(a)

    def pos(e):
        k, vert = divmod(e, 2)
        i, j = divmod(k, nx)
        if vert:
            t = g[i, j] / (g[i, j] - g[i + 1, j])
            return (x0 + j * h, x0 + (i + t) * h)
        t = g[i, j] / (g[i, j] - g[i, j + 1])
        return (x0 + (j + t) * h, x0 + i * h)
    loops, seen = [], set()
    for start in sorted(adj):
        if start in seen or len(adj[start]) != 2:
            continue
        loop, prev, cur = [start], None, start
        seen.add(start)
        while True:
            nb = [n for n in adj[cur] if n != prev]
            nxt = nb[0] if nb else None
            if nxt is None or nxt == start or nxt in seen:
                break
            loop.append(nxt)
            seen.add(nxt)
            prev, cur = cur, nxt
        if len(loop) >= 6:
            loops.append([pos(e) for e in loop])
    return loops


def _dp(pts, tol):
    """Douglas-Peucker on an open run of points; returns kept indices."""
    keep = [0, len(pts) - 1]
    stack = [(0, len(pts) - 1)]
    P = np.asarray(pts)
    while stack:
        a, b = stack.pop()
        if b <= a + 1:
            continue
        d = P[b] - P[a]
        L = math.hypot(d[0], d[1])
        q = P[a + 1:b] - P[a]
        dist = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / L if L > 1e-12 else np.hypot(q[:, 0], q[:, 1])
        k = int(np.argmax(dist))
        if dist[k] > tol:
            m = a + 1 + k
            keep.append(m)
            stack += [(a, m), (m, b)]
    return sorted(keep)


def simplify(loop, tol):
    """Thin a closed outline to within tol metres."""
    P = np.asarray(loop)
    far = int(np.argmax(np.hypot(P[:, 0] - P[0, 0], P[:, 1] - P[0, 1])))
    if far < 2 or len(loop) - far < 2:
        return loop
    a = _dp(loop[:far + 1], tol)
    b = _dp(loop[far:] + [loop[0]], tol)
    out = [loop[i] for i in a[:-1]] + [(loop[far:] + [loop[0]])[i] for i in b[:-1]]
    return out if len(out) >= 3 else loop


def sample(arr, x0, h, x, y):
    """Bilinear lookup of a field at (x, y)."""
    fx, fy = (x - x0) / h, (y - x0) / h
    j = int(min(max(math.floor(fx), 0), arr.shape[1] - 2))
    i = int(min(max(math.floor(fy), 0), arr.shape[0] - 2))
    tx, ty = fx - j, fy - i
    return ((arr[i, j] * (1 - tx) + arr[i, j + 1] * tx) * (1 - ty) + (arr[i + 1, j] * (1 - tx) + arr[i + 1, j + 1] * tx) * ty)


if __name__ == '__main__':
    import os
    import sys
    from PIL import Image
    out = sys.argv[1]
    for name, fun in DESIGNS.items():
        d = fun()
        im = Image.fromarray(((d['f'][::-1] < 0) * 215 + (d['rel'][::-1] > 0.0005) * 40).astype(np.uint8))
        im.thumbnail((1000, 1000))
        im.save(os.path.join(out, 'plate_%s.png' % name))
        loops = contours(d['f'], d['x0'], d['h'])
        s = [simplify(l, 0.0005) for l in loops]
        print(name, d['f'].shape, 'loops', len(loops), 'points', sum(map(len, loops)), '->', sum(map(len, s)))
