"""Understory, litter and fieldstone prototypes. Material slots are given beside each recipe."""
from flora import *
def fern(seed, n, L, fine=True):
    """Slots: 0 stalk, 1 frond."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(n):
        a = i * 2.4 + rng.uniform(-.3, .3); ln = L * rng.uniform(.7, 1.1); m = 15 if fine else 8; t = np.linspace(0, 1, m); el = rng.uniform(.85, 1.2)
        x = ln * (.80 * t * math.cos(el) + .36 * t * t); z = ln * (math.sin(el) * t - .36 * t**2.6); c, s = math.cos(a), math.sin(a); P = np.stack([x * c, x * s, z], 1)
        tube(b, P, np.linspace(.0045, .0012, m), 3, 0, .3, (.55, .6, .35, 0)); T = unit(np.gradient(P, axis=0)); S0 = np.array([-s, c, 0.]); tone = rng.uniform(.8, 1.12)
        for j in range(2, m):
            w = ln * .30 * math.sin(math.pi * min(1, t[j] * .93 + .07)**.75) + .012; wd = ln / m * .60; k = 4 if fine else 1
            for sd in (-1, 1):
                d = unit(S0 * sd + T[j] * .42 + [0, 0, -.12]); up = []; dn = []; q = P[j]; sag = lambda f: np.array([0, 0, -.12 * w * f * f])
                for e in range(k):
                    f = (e + .5) / k; g = (1 - f)**.7; up.append(q + d * w * (f - .06) + T[j] * wd * g * .62 + sag(f)); dn.append(q + d * w * f - T[j] * wd * g * .55 + sag(f))
                    if fine and e < k - 1: up.append(q + d * w * (f + .09) + T[j] * wd * g * .22 + sag(f)); dn.append(q + d * w * (f + .13) - T[j] * wd * g * .18 + sag(f))
                V = np.array([q, *up, q + d * w + sag(1), *dn[::-1]]); u = np.stack([.5 + .4 * np.linspace(-1, 1, len(V)), np.linspace(.1, .9, len(V))], 1) * .5 + [0, .5]; o = np.arange(len(V))
                if sd > 0: o = o[::-1]
                b.add(V, o, [len(V)], u[o], 1, (.56 * tone, .70 * tone, .62 * tone, 0), False)
    return b
def bramble(seed, canes, L):
    """Slots: 0 cane and thorns, 1 leaves."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(canes):
        a = i * 2.4 + rng.uniform(-.5, .5); ln = L * rng.uniform(.6, 1.1); m = 10; t = np.linspace(0, 1, m); c, s = math.cos(a), math.sin(a)
        x = ln * (.25 * t + .72 * t**1.7); z = ln * (1.25 * t - 1.12 * t * t) * rng.uniform(.7, 1); y = .08 * np.sin(t * 5 + i) * ln; P = np.stack([x * c - y * s, x * s + y * c, z], 1)
        tube(b, P, np.linspace(.0065, .002, m), 5, 0, .3, (.75, .5, .42, 0)); T = unit(np.gradient(P, axis=0))
        for j in range(1, m):
            for q in range(2):
                d = rng.normal(0, 1, 3); d = unit(d - T[j] * (d @ T[j])); p = P[j] - T[j] * .05 * q; w = T[j] * .006
                b.add([p - w, p + w, p + d * .017 - T[j] * .005], [0, 1, 2], [3], [[0, 0], [1, 0], [.5, 1]], 0, (.8, .55, .42, 0), False)
            for sd in (-1, 1):
                d = unit(np.array([-s, c, 0]) * sd + T[j] * .4 + [0, 0, rng.uniform(-.1, .45)]); q = P[j] + d * .05; sz = rng.uniform(.065, .10); tone = rng.uniform(.65, 1.02)
                for off in (0, -1.15, 1.15):
                    e = d * math.cos(off) + np.cross(UP, d) * math.sin(off); v, f, sc, uv = leaf('hornbeam', 0, sz * (1 if off == 0 else .8), .25, .2)
                    b.add(v * [1.35, 1, 1] @ frame(e, UP + rng.normal(0, .3, 3)).T + q, f, sc, uv[f], 1, (.85 * tone, .92 * tone, .8 * tone, 0), False)
    return b
def grass(seed, blades, H, dry):
    """Slots: 0 green blade, 1 dry blade."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(blades):
        a = rng.uniform(0, 6.28); r0 = rng.uniform(0, .13); h = H * rng.uniform(.45, 1.1); lean = rng.uniform(.12, .75) * h; w = rng.uniform(.0016, .0032)
        g = a + rng.uniform(-.9, .9); d = np.array([math.cos(g), math.sin(g), 0]); n = np.array([-d[1], d[0], 0]) * w; p = np.array([math.cos(a) * r0, math.sin(a) * r0, -.015])
        q1 = p + d * lean * .28 + UP * h * .58; q2 = p + d * lean + UP * h; k = rng.uniform(.75, 1.12); dr = rng.random() < dry; col = (.92 * k, .84 * k, .70 * k, 0) if dr else (.72 * k, .86 * k, .62 * k, 0)
        u = np.array([[.1, .05], [.3, .05], [.3, .6], [.2, .95], [.1, .6]]) * .5 + [0, .5]
        b.add([p - n, p + n, q1 + n * .8, q2, q1 - n * .8], [0, 1, 2, 4, 4, 2, 3], [4, 3], u[[0, 1, 2, 4, 4, 2, 3]], 1 if dr else 0, col, False)   # never one bent n-gon
        if dr and rng.random() < .3: tube(b, [q2 - d * .01, q2 + d * .02 + UP * .02, q2 + d * .045 + UP * .03], [.002, .0055, .001], 4, 1, .3, col)
    return b
def turf(seed, blades, H, rad, dry, splay=1.):
    """Low trampled mat: short blades pressed outward and broken. Slots as grass."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(blades):
        a = rng.uniform(0, 6.28); r0 = rad * math.sqrt(rng.random()) * (1 + .3 * math.sin(3 * a + seed)); h = H * rng.uniform(.35, 1.1) * (1.15 - .6 * r0 / rad); g = a + rng.uniform(-1.3, 1.3); d = np.array([math.cos(g), math.sin(g), 0]); w = rng.uniform(.0016, .0030); n = np.array([-d[1], d[0], 0]) * w; p = np.array([math.cos(a) * r0, math.sin(a) * r0, -.012]); L = h * splay * rng.uniform(.3, 1.5)
        q1 = p + d * L * .4 + UP * h * .8; q2 = p + d * L + UP * h * rng.uniform(.55, 1.05); k = rng.uniform(.65, 1.05); dr = rng.random() < dry; col = (.88 * k, .78 * k, .62 * k, 0) if dr else (.66 * k, .80 * k, .56 * k, 0); u = np.array([[.1, .05], [.3, .05], [.3, .6], [.1, .6], [.3, .6], [.2, .95]]) * .5 + [0, .5]
        b.add([p - n, p + n, q1 + n * .8, q1 - n * .8, q2], [0, 1, 2, 3, 3, 2, 4], [4, 3], u[[0, 1, 2, 3, 3, 4, 5]], 1 if dr else 0, col, False)
    return b
def seedhead(seed, stems, H):
    """Tall flowering grass with loose panicles over a leafy base. Slots as grass."""
    rng = np.random.default_rng(seed); b = grass(seed + 1, 46, H * .5, .4)
    for i in range(stems):
        a = rng.uniform(0, 6.28); h = H * rng.uniform(.7, 1.1); d = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, 5)[:, None]; k = rng.uniform(.75, 1.05); col = (.95 * k, .82 * k, .60 * k, 0); P = d * (.05 + .30 * h * t**2.2) + UP * h * (t - .06 * t**3); tube(b, P, [.0016, .0014, .0012, .001, .0007], 3, 1, .3, col)
        for j in range(9):
            f = .70 + .30 * j / 8; p = d * (.05 + .30 * h * f**2.2) + UP * h * (f - .06 * f**3); g = j * 2.4 + a; e = unit(np.array([math.cos(g), math.sin(g), .9 + f])); ln = .034 * (1.25 - .8 * (f - .7) / .3); m = np.cross(e, UP); m = unit(m) * .0032; b.add([p, p + e * ln * .5 + m, p + e * ln, p + e * ln * .5 - m], [0, 1, 2, 0, 2, 3], [3, 3], np.array([[.1, .1], [.3, .5], [.2, .9], [.1, .1], [.2, .9], [.1, .5]]) * .5 + [0, .5], 1, col, False)
    return b
def flower(seed, stems, H, petals, R, tint):
    """Small meadow composite or mallow. Slots: 0 leaf/stem, 1 petal, 2 disc."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(stems):
        a = i * 2.4 + rng.uniform(-.4, .4); h = H * rng.uniform(.55, 1.1); d = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, 4)[:, None]; P = d * (.02 + .32 * h * t**1.5) + UP * h * t; tube(b, P, [.0018, .0016, .0013, .001], 3, 0, .3, (.6, .75, .5, 0)); top = P[-1]; nn = unit(UP + d * .5 + rng.normal(0, .2, 3)); X = unit(np.cross(nn, [.3, 1, .2])); Y = np.cross(nn, X)
        for j in range(4): g = j * 2.4 + i; e = np.array([math.cos(g), math.sin(g), .5]); v, f, s, uv = leaf('hornbeam', 0, rng.uniform(.035, .06), .2, .3); b.add(v @ frame(e, UP).T + P[1] * (j + 1) / 3, f, s, uv[f], 0, (.7, .85, .6, 0), False)
        for j in range(petals):
            g = 2 * math.pi * j / petals; e = X * math.cos(g) + Y * math.sin(g) + nn * .18; m = np.cross(nn, e); w = R * 2.6 / petals; b.add([top, top + e * R * .6 + m * w, top + e * R, top + e * R * .6 - m * w], [0, 1, 2, 0, 2, 3], [3, 3], [[.1, .6], [.2, .8], [.1, .95], [.1, .6], [.1, .95], [.05, .8]], 1, (*(np.array(tint) * rng.uniform(.85, 1)), 0), False)
        q = [top + (X * math.cos(c) + Y * math.sin(c)) * R * .26 + nn * .003 for c in np.arange(6) * 1.047]; b.add(q, np.arange(6), [6], [[.1 + .05 * math.cos(c), .8 + .05 * math.sin(c)] for c in range(6)], 1, (1, .62, .10, 0), False)
    return b
def grit(seed, n, rad):
    """Small stones sunk two-thirds into packed earth, as one patch. Slot 0 stone."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(n): s = .012 + .030 * rng.random()**2.4; X, lo, sz, u, c = rock(seed * 50 + i, (s * rng.uniform(1, 1.6), s, s * .8), 6, .10, 0, .85); a = rng.uniform(0, 6.28); r = rad * math.sqrt(rng.random()); b.add(X + [math.cos(a) * r, math.sin(a) * r, -s * .10], lo, sz, u, 0, c)
    return b
def litter_patch(seed, n, rad):
    """Curled fallen oak leaves plus twigs, about a metre across. Slots: 0 dead leaf, 1 twig."""
    rng = np.random.default_rng(seed); b = Buf(); pal = [(.95, .58, .32), (.80, .45, .26), (1, .74, .44), (.62, .40, .27), (.95, .85, .52)]
    for i in range(n):
        a = rng.uniform(0, 6.28); r = rad * rng.random()**.62; g = rng.uniform(0, 6.28); v, f, s, uv = leaf('oak', 0, rng.uniform(.075, .12), rng.uniform(-.5, .5), rng.uniform(-.35, .4))
        v = v @ frame(np.array([math.cos(g), math.sin(g), rng.uniform(-.12, .2)]), UP + rng.normal(0, .3, 3)).T; v[:, 2] -= v[:, 2].min() - rng.uniform(.001, .012)
        c = np.array(pal[rng.integers(5)]) * rng.uniform(.7, 1.05); b.add(v + [math.cos(a) * r, math.sin(a) * r, 0], f, s, uv[f], 0, (*np.minimum(c, 1), 0), False)
    for i in range(max(1, n // 14)):
        a = rng.uniform(0, 6.28); p = np.array([*(rng.uniform(-.7, .7, 2) * rad), .008]); L = rng.uniform(.08, .28); d = np.array([math.cos(a), math.sin(a), 0])
        tube(b, [p, p + d * L * .5 + [.01, .01, .006], p + d * L], [.004, .0035, .002], 4, 1, .3, (.8, .75, .7, 0))
    return b
def rock(seed, dims, n=14, rough=.07, moss=.5, e=.72):
    """Weathered fieldstone from a warped super-ellipsoid, box-mapped at 1 m per UV tile. dims are full extents."""
    rng = np.random.default_rng(seed); m = n // 2 + 1; dims = np.array(dims, float); pw = lambda a: np.sign(a) * np.abs(a)**e
    ph, th = np.meshgrid(np.linspace(-math.pi / 2, math.pi / 2, m), np.linspace(0, 2 * math.pi, n, endpoint=False), indexing='ij'); ph = ph.ravel(); th = th.ravel()
    V = np.stack([pw(np.cos(ph)) * pw(np.cos(th)), pw(np.cos(ph)) * pw(np.sin(th)), pw(np.sin(ph))], 1); k = rng.uniform(1.4, 3.4, (5, 3)); q = rng.uniform(0, 6.28, 5)
    w = sum(np.sin(V @ k[i] + q[i]) for i in range(5)) / 5; U = V * (1 + rough * 2.2 * w)[:, None]; U = U + rough * .5 * np.sin(V[:, [1, 2, 0]] * 4 + q[:3]); lo = U.min(0); hi = U.max(0); U = ((U - lo) / (hi - lo) - .5) * dims
    i, j = np.meshgrid(np.arange(1, m - 2), np.arange(n), indexing='ij'); i = i.ravel(); j = j.ravel(); k1 = (j + 1) % n; J = np.arange(n); K = (J + 1) % n
    keep = np.r_[0, np.arange(n, (m - 1) * n), (m - 1) * n]; mp = np.full(m * n, -1); mp[keep] = np.arange(len(keep)); top = len(keep) - 1
    loops = np.r_[mp[np.stack([i * n + j, i * n + k1, (i + 1) * n + k1, (i + 1) * n + j], 1)].ravel(), np.column_stack([0 * J, mp[n + K], mp[n + J]]).ravel(), np.column_stack([mp[(m - 2) * n + J], mp[(m - 2) * n + K], 0 * J + top]).ravel()]
    sizes = np.r_[np.full(len(i), 4), np.full(2 * n, 3)]; X = U[keep]; mo = np.clip((X[:, 2] / dims[2] + .1) * 1.5 * moss + .5 * w[keep] * moss, 0, .85); tn = rng.uniform(.66, 1.0)
    col = np.column_stack([np.full(len(X), tn), np.full(len(X), tn * .98), np.full(len(X), tn * .94), mo]); c = X[loops]; fn = np.repeat(np.arange(len(sizes)), sizes); st = np.r_[0, np.cumsum(sizes)[:-1]]
    ax = np.abs(np.cross(c[st + 1] - c[st], c[st + 2] - c[st])).argmax(1)[fn][:, None]; uv = np.where(ax == 2, c[:, [0, 1]], np.where(ax == 1, c[:, [0, 2]], c[:, [1, 2]])) + rng.uniform(0, 1, 2)
    return X, loops, sizes, uv, col
