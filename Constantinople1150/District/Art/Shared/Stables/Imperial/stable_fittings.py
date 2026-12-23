"""Imperial riding stable: stall rails, mangers, trough, hitch rail and the tack room."""
import math
from mathutils import Vector as V

from stable_shell import *                                 # noqa: F401,F403
from stable_shell import K, Mesh, X, Y, Z, RNG, C, M, COL, POSTS, BAYS, lerp, srgb, vary, smooth, fbm, ubox
from stable_shell import DRESS, RAIL, WALNUT, PALE, TEAL, OCHRE, IRON, BRONZE, LEATHER, LDARK, THREAD, CTEAL, CRED, COCHRE, ROPE, WICKER, STRAW, HAY, GRAIN, CERAMIC, HAIR, WATER


# ================================================================ stalls
def lift_rails():
    for b, name in ((0, 'Stall_1'), (2, 'Stall_3')):
        cx = BAYS[b]
        m = Mesh('Lift_Rails_' + name, COL['Stalls'])
        for s in (-1, 1):
            x = cx + s * 1.48
            m.beam((x, 1.25, 0), (x, 1.25, 1.265), .10, .12, RAIL, C(RAIL, .08), up=Y, ch=.010, segs=4, jit=.0015)
            m.lathe((x, 1.25, 1.262), [(.040, 0), (.030, .008), (.036, .02), (.044, .038), (.036, .056), (0, .064)], RAIL, C(RAIL, .06), 12)
            for z in (.63, 1.13):                          # bronze pin and iron cradle under each rail end
                m.boss((x, 1.191, z), -Y, .020, .012, BRONZE, C(BRONZE, .05), 10)
                xi = x - s * .066
                m.box((xi - .009, 1.186, z - .064), (xi + .009, 1.314, z - .054), IRON, M[IRON], ch=.002)
                for y in (1.190, 1.310):
                    m.box((xi - .009, y - .004, z - .060), (xi + .009, y + .004, z + .030), IRON, M[IRON], ch=.002)
        for z in (.63, 1.13):
            m.beam((cx - 1.465, 1.25, z), (cx + 1.465, 1.25, z), .098, .10, RAIL, C(RAIL, .09), ch=.018, segs=9, jit=.0035)
        x = cx + 1.30                                      # leather keep strap round the upper rail
        pts = smooth([(x, 1.193, 1.13), (x, 1.20, 1.187), (x, 1.25, 1.192), (x, 1.30, 1.187), (x, 1.307, 1.13), (x, 1.30, 1.073), (x, 1.25, 1.068), (x, 1.20, 1.073)], 3, True)
        m.strap(pts, X, .032, .005, LEATHER, C(LEATHER), True)
        m.done()
        for s in (-1, 1):
            ubox('Lift_Post', (cx + s * 1.48 - .05, 1.19, 0), (cx + s * 1.48 + .05, 1.31, 1.30))
        for z in (.63, 1.13):
            ubox('Lift_Rail', (cx - 1.43, 1.20, z - .05), (cx + 1.43, 1.30, z + .05))


def dividers():
    for i, x in enumerate(POSTS[1:4]):
        m = Mesh('Divider_%d' % (i + 1), COL['Stalls'])
        ys = [1.25, 2.98, 4.71, 6.525]
        for y in ys:
            c = C(RAIL, .08)
            m.beam((x, y, 0), (x, y, 1.262), .14, .14, RAIL, c, up=Y, ch=.012, segs=4, jit=.0015)
            m.loft([[V((x + a * q, y + b * q, z)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, q in ((1.258, .060), (1.264, .069), (1.276, .069), (1.30, .012))], RAIL, c, (Z, X, Y))
        for a, b in zip(ys, ys[1:]):
            for z in (.55, 1.05):
                m.beam((x, a + .05, z), (x, b - .05, z), .085, .115, RAIL, C(RAIL, .1), ch=.018, segs=6, jit=.0035)
        for s in (-1, 1):
            for y in ys:
                for z in (.55, 1.05):
                    m.boss((x + s * .069, y, z), X * s, .012, .009, IRON, M[IRON], 8)
            m.boss((x + s * .069, 2.98, 1.17), X * s, .022, .02, BRONZE, M[BRONZE], 10)      # tether ring
            m.ring((x + s * .094, 2.98, 1.135), X, .040, .006, BRONZE, C(BRONZE), 20, 6)
        m.done()
        for y in ys:
            ubox('Divider_Post', (x - .07, y - .07, 0), (x + .07, min(y + .07, 6.6), 1.30))
        for z in (.55, 1.05):
            ubox('Divider_Rail', (x - .045, 1.32, z - .058), (x + .045, 6.46, z + .058))


def stems(m, n, fn, mat, base, lmin, lmax, tip):
    """Loose curved stalks. fn() -> (point, lift)."""
    for _ in range(n):
        p, lift = fn()
        L, a = RNG.uniform(lmin, lmax), RNG.uniform(0, 2 * math.pi)
        d = V((math.cos(a), math.sin(a), RNG.uniform(-.1, lift))).normalized()
        q = p + d * L
        mid = (p + q) / 2 + V((RNG.uniform(-.02, .02), RNG.uniform(-.02, .02), RNG.uniform(.0, .025)))
        s = d.cross(Z).normalized() * RNG.uniform(.0018, .0032)
        u = V((0, 0, s.length * 1.4))
        vs = [p - s, p + u, p + s, mid - s, mid + u, mid + s, q]
        m.add(vs, [(0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5), (3, 4, 6), (4, 5, 6), (5, 3, 6)], mat, vary(lerp(base, tip, RNG.random() * .7), .15), (d, s.normalized(), Z), ref=(p + mid) / 2)


def mangers():
    for b, cx in enumerate(BAYS):
        m = Mesh('Manger_%d' % (b + 1), COL['Stalls'])
        x0, x1 = cx - 1.16, cx + 1.16
        cw = C(RAIL, .06)
        fr = (V((0, 0, 0)), Y, Z, X)

        def fy(z):                                         # front leans out towards the horse
            return 6.19 - .13 * (z - .03) / .63
        for k in range(3):
            z0, z1 = .035 + .21 * k, .035 + .21 * (k + 1) - .003
            m.prism([(fy(z0), z0), (fy(z0) + .032, z0), (fy(z1) + .032, z1), (fy(z1), z1)], fr, x0 + .03, x1 - .03, RAIL, C(RAIL, .12), ch=.003, axes=(X, Y, Z))
        for x in (x0 + .025, x1 - .065):
            m.prism([(fy(0) - .02, 0), (6.595, 0), (6.595, .655), (fy(.655) - .02, .655)], fr, x, x + .04, RAIL, cw, ch=.004)
        m.prism([(fy(0) - .02, 0), (fy(0) + .04, 0), (fy(.655) + .04, .655), (fy(.655) - .02, .655)], fr, cx - .02, cx + .02, RAIL, cw, ch=.004)
        m.box((x0 + .05, 6.17, .10), (x1 - .05, 6.59, .13), RAIL, cw, ch=.003)
        m.box((x0 + .05, 6.565, .10), (x1 - .05, 6.592, .66), RAIL, cw, ch=.003)
        # rim, smoothed by teeth and halters
        m.beam((x0 - .04, 6.045, .68), (x1 + .04, 6.045, .68), .09, .08, RAIL, lerp(C(RAIL, .05), srgb('#A27C55'), .35), ch=.02, segs=12, jit=.004)
        m.beam((x0 - .04, 6.57, .68), (x1 + .04, 6.57, .68), .055, .08, RAIL, cw, ch=.006)
        for x in (x0 - .005, x1 + .005):
            m.beam((x, 6.085, .68), (x, 6.545, .68), .07, .077, RAIL, cw, ch=.008)
        # hinged board lid over the grain end, hay in the open length
        lid = -1 if b % 2 else 1
        div = cx + lid * .43
        m.box((div - .014, 6.09, .13), (div + .014, 6.565, .712), RAIL, cw, ch=.003)
        a0, a1 = sorted((div + lid * .004, cx + lid * 1.20))
        for q in range(3):
            y0 = 6.012 + q * .178
            m.box((a0, y0, .723), (a1, y0 + .174, .745), RAIL, C(RAIL, .12), ch=.004)
        for x in (a0 + .13, a1 - .13):
            m.box((x - .025, 6.05, .7445), (x + .025, 6.52, .765), RAIL, C(RAIL), ch=.004)
            m.ring((x, 6.555, .752), X, .013, .005, IRON, M[IRON], 10, 5)
        m.ring((cx + lid * .80, 6.055, .748), V((0, .2, 1)), .030, .005, IRON, M[IRON], 16, 6)
        h0, h1 = sorted((div - lid * .013, cx - lid * 1.095))

        def top(x, y):
            t = min(1, max(0, (x - h0) / (h1 - h0)))
            return .60 + .10 * max(0, math.sin(math.pi * t)) ** .6 * (.7 + .6 * fbm(x, y, 4, b)) + .035 * fbm(x, y, 13, b)

        def gp(i, j):
            x, y = h0 + (h1 - h0) * i / 26, 6.075 + .49 * j / 8
            return x, y, top(x, y)
        m.grid(gp, 26, 8, HAY, lerp(M[HAY], srgb('#6E6A38'), .4))

        def pt():
            x, y = RNG.uniform(h0 + .08, h1 - .08), RNG.uniform(6.13, 6.50)
            return V((x, y, top(x, y) - .004)), .35
        stems(m, 420, pt, HAY, M[HAY], .06, .15, srgb('#CDBB78'))
        m.boss((cx, 6.603, 1.32), -Y, .035, .012, IRON, M[IRON], 12)                         # tether ring in the wall above
        m.boss((cx, 6.592, 1.32), -Y, .012, .026, IRON, M[IRON], 8)
        m.ring((cx, 6.572, 1.285), Y, .048, .007, IRON, M[IRON], 22, 6)
        m.done()
        ubox('Manger', (x0, 6.00, 0), (x1, 6.60, .76))


def trough():
    x0, x1, y0, y1 = 5.62, 6.90, .50, 1.10
    m = Mesh('Limestone_Trough', COL['Stalls'])

    def rect(i, z, r=.02, wob=0.):
        a, b, c, d = x0 + i, x1 - i, y0 + i, y1 - i
        P = []
        for cx, cy, t0 in ((b - r, d - r, 0), (a + r, d - r, 90), (a + r, c + r, 180), (b - r, c + r, 270)):
            for k in range(4):
                t = math.radians(t0 + 30 * k)
                P.append(V((cx + r * math.cos(t), cy + r * math.sin(t), z)))
        out = []                                           # intermediate points let the rim carry worn dips
        for p, q in zip(P, P[1:] + P[:1]):
            n = 6 if (q - p).length > .1 else 1
            out += [p.lerp(q, k / n) - V((0, 0, RNG.uniform(0, wob))) for k in range(n)]
        return out
    rings = [rect(.012, -.01), rect(.012, .07), rect(.022, .085), rect(.022, .50), rect(.012, .52), rect(.0, .535), rect(0, .602, .025, .003), rect(.012, .620, .02, .005), rect(.075, .620, .04, .005), rect(.088, .606, .05, .003), rect(.100, .40, .06), rect(.13, .17, .06)]
    m.loft(rings, DRESS, lerp(C(DRESS, .03), srgb('#A89C82'), .3), (X, Y, Z))
    for s, y in ((-1, y0 + .022), (1, y1 - .022)):         # sunk panels and a plain relief disc, front and back
        for a, b in ((5.70, 6.15), (6.37, 6.82)):
            for lo, hi in (((a, .14), (b, .165)), ((a, .425), (b, .45)), ((a, .165), (a + .025, .425)), ((b - .025, .165), (b, .425))):
                m.box((lo[0], y - (.012 if s < 0 else .004), lo[1]), (hi[0], y + (.004 if s < 0 else .012), hi[1]), DRESS, C(DRESS, .04), ch=.004)
        m.lathe((6.26, y - s * .004, .295), [(.085, 0), (.085, .012), (.074, .016), (.066, .010), (.030, .010), (.022, .017), (0, .019)], DRESS, C(DRESS, .03), 24, Y * s)
    m.done()
    w = Mesh('Trough_Water', COL['Stalls'])
    w.grid(lambda i, j: (x0 + .085 + (x1 - x0 - .17) * i / 16, y0 + .085 + (y1 - y0 - .17) * j / 8, .562 + .0012 * fbm(i, j, .35)), 16, 8, WATER, M[WATER])
    w.done()
    ubox('Trough', (x0, y0, 0), (x1, y1, .62))


def hitch():
    m = Mesh('Hitch_Rail', COL['Stalls'])
    for x in (12.61, 13.83):
        m.beam((x, .83, 0), (x, .83, 1.18), .12, .12, RAIL, C(RAIL, .06), up=Y, ch=.012, segs=4, jit=.0015)
        m.boss((x, .771, 1.08), -Y, .014, .010, IRON, M[IRON], 8)
    m.beam((12.50, .83, 1.08), (13.94, .83, 1.08), .09, .10, RAIL, lerp(C(RAIL, .05), srgb('#A27C55'), .25), ch=.024, segs=8, jit=.003)
    for x in (12.90, 13.50):
        m.boss((x, .787, 1.075), -Y, .022, .012, BRONZE, M[BRONZE], 10)
        m.ring((x, .772, 1.075), X, .013, .005, BRONZE, M[BRONZE], 12, 6)
        m.ring((x, .765, 1.022), Y, .044, .0065, BRONZE, C(BRONZE), 24, 7)
    a = V((13.50, .760, .978))                             # one hemp lead left on the ring, clear of the floor
    q = [(-.004, .012, .03), (-.03, -.012, -.05), (-.075, -.010, -.22), (-.05, -.012, -.40), (.02, -.014, -.45), (.075, -.012, -.36), (.065, -.012, -.17), (.018, -.016, -.03), (.0, -.020, .012), (-.018, -.018, -.03), (-.024, -.022, -.20), (-.02, -.022, -.56)]
    m.tube(smooth([a + V(p) for p in q], 6), .008, ROPE, C(ROPE), 7)
    m.tube([a + V((-.02, -.022, -.555)), a + V((-.02, -.022, -.60))], .012, ROPE, C(ROPE), 8)
    m.done()
    ubox('Hitch_Rail', (12.50, .78, 1.02), (13.94, .88, 1.13))
    for x in (12.61, 13.83):
        ubox('Hitch_Post', (x - .06, .77, 0), (x + .06, .89, 1.18))


# ================================================================ small wares
def basket(m, c, r0, r1, h, fill=None):
    col = C(WICKER, .1)
    n, rows = 40, max(8, int(h / .018))
    prof = [(r0 + (r1 - r0) * math.sin(math.pi / 2 * k / rows) ** .8, h * k / rows) for k in range(rows + 1)]
    m.lathe(c, prof + [(r1 - .012, h), (r1 - .014, h * .55), (0, h * .5)], WICKER, col, n, disp=lambda t, k: .0042 * math.cos(n / 4 * t + math.pi * (k % 2)) if k <= rows else 0)
    for z in (h, h - .012):
        m.ring((c[0], c[1], c[2] + z), Z, r1 - .003, .009, WICKER, C(WICKER, .1), 28, 6)
    m.ring((c[0], c[1], c[2] + .010), Z, r0 + .002, .009, WICKER, col, 24, 6)
    if fill:
        q = [r0 + (r1 - r0) * math.sin(math.pi / 2 * t) ** .8 - .013 for t in (.55, .80)]
        m.lathe((c[0], c[1], c[2] + h * .55), [(q[0], 0), (q[1], h * .25), (r1 * .55, h * .39), (0, h * .44)], fill, C(fill), 24)


def chest(m, x0, x1, y0, y1, h, mat, feet=.05, boards=3):
    m.box((x0 + .012, y0 + .012, feet + .01), (x1 - .012, y1 - .012, feet + .03), mat, C(mat), ch=.002)
    bh = (h - feet) / boards
    for k in range(boards):
        z0, z1 = feet + bh * k, feet + bh * (k + 1) - .002
        c = C(mat, .12)
        for y in (y0 + .012, y1 - .034):
            m.box((x0 + .02, y, z0), (x1 - .02, y + .022, z1), mat, c, ch=.003)
        for x in (x0 + .012, x1 - .034):
            m.box((x, y0 + .034, z0), (x + .022, y1 - .034, z1), mat, C(mat, .12), ch=.003, along=1)
    for x in (x0, x1 - .055):
        for y in (y0, y1 - .055):
            m.box((x, y, 0), (x + .055, y + .055, h), mat, C(mat, .08), ch=.005)


def folded(m, c, w, d, t, mat):
    """Folded blanket: rounded fold on the room side, two layers behind."""
    n = 6
    for k in (0, 1):
        z0, rr = c.z + t * k / 2, []
        for x in (-w / 2, -w / 2 + .006, w / 2 - .006, w / 2):
            r = t / 4 - .0007 - (.003 if abs(x) == w / 2 else 0)
            P = [V((c.x + x, c.y - d / 2 + r - r * math.sin(math.pi * i / n), z0 + t / 4 - r * math.cos(math.pi * i / n))) for i in range(n + 1)]
            P += [V((c.x + x, c.y + d / 2 - .004 * k, z0 + t / 4 + r)), V((c.x + x, c.y + d / 2 - .004 * k, z0 + t / 4 - r))]
            rr.append(P)
        m.loft(rr, mat, C(mat, .08), (X, Y, Z))


def brush(m, p, d):
    s = d.orthogonal().normalized()
    if abs(d.z) < .3:
        s = V((0, 0, -1))
    m.beam(p - d * .075, p + d * .075, .045, .022, PALE, C(PALE), up=s, ch=.008)
    m.beam(p - d * .068 + s * .021, p + d * .068 + s * .021, .038, .024, HAIR, C(HAIR), up=s, ch=.003)


def jar(m, c, r, h):
    m.lathe(c, [(r * .5, 0), (r * .62, h * .06), (r * .95, h * .38), (r, h * .55), (r * .82, h * .76), (r * .45, h * .88), (r * .43, h * .94), (r * .56, h), (r * .48, h), (r * .36, h * .93), (r * .36, h * .80), (0, h * .78)], CERAMIC, C(CERAMIC, .12), 22)
    for z in (.52, .60):
        m.ring((c[0], c[1], c[2] + h * z), Z, r * .985, .0022, CERAMIC, lerp(C(CERAMIC), srgb('#6A3A26'), .5), 22, 5)


def ewer(m, c):
    m.lathe(c, [(.045, 0), (.047, .010), (.028, .022), (.052, .05), (.074, .10), (.066, .15), (.030, .19), (.025, .225), (.037, .25), (.032, .25), (.020, .225), (0, .22)], BRONZE, C(BRONZE, .05), 24)
    c = V(c)
    m.tube(smooth([c + V(q) for q in ((0, .030, .238), (0, .075, .235), (0, .095, .18), (0, .066, .12))], 5), .006, BRONZE, C(BRONZE), 8)


def lamp(m, c):
    c = V(c)
    m.lathe(c, [(.050, 0), (.052, .008), (.016, .020), (.011, .06), (.018, .068), (.011, .076), (.011, .12), (.040, .135), (.052, .15), (.046, .168), (.018, .174), (0, .175)], BRONZE, C(BRONZE, .06), 20)
    m.tube(smooth([c + V(q) for q in ((-.03, 0, .150), (-.07, 0, .150), (-.095, 0, .162))], 4), .013, BRONZE, C(BRONZE), 8, scale=[1, .95, .9, .85, .8, .78, .78, .8, .85])
    m.ring(c + V((.066, 0, .158)), Y, .020, .004, BRONZE, C(BRONZE), 14, 6)


def leather_roll(m, c, L):
    m.tube([c - Y * L / 2, c + Y * L / 2], .024, LEATHER, C(LEATHER, .14), 12)
    for s in (-.3, .3):
        m.ring(c + Y * L * s, Y, .025, .0035, LDARK, M[LDARK], 12, 5)


def bucket(m, c, k):
    n, mt = 28, BRONZE if k else IRON
    m.lathe(c, [(.105, 0), (.112, .10), (.128, .27), (.116, .27), (.100, .10), (.096, .03), (0, .03)], PALE, C(PALE, .08), n, disp=lambda t, q: .0015 * math.cos(n / 2 * t))
    for z in (.055, .215):
        r = .107 + .021 * z / .27
        m.lathe((c[0], c[1], c[2] + z), [(r + .002, 0), (r + .006, .002), (r + .007, .024), (r + .003, .026)], mt, M[mt], n)
    p = V(c)
    m.tube(smooth([p + V((.126 * math.cos(a), -.135 * math.sin(a), .262 + .012 * math.sin(a))) for a in [math.pi * q / 8 for q in range(9)]], 2), .0055, IRON, M[IRON], 7)
    for s in (-1, 1):
        m.box(p + V((s * .122 - .008, -.016, .235)), p + V((s * .122 + .008, .016, .285)), IRON, M[IRON], ch=.002)


# ================================================================ tack room: rear storage row
def rear_storage():
    y0, y1 = 5.95, 6.50
    # 1 tall grain ark with a sloping lid
    m = Mesh('Tack_Grain_Ark', COL['Tack_Room'])
    x0, x1 = 14.52, 15.17
    chest(m, x0, x1, y0, y1, .78, WALNUT, .08, 4)
    for x in (x0, x1 - .055):
        m.prism([(y0, .775), (y1, .775), (y1, .915)], (V((0, 0, 0)), Y, Z, X), x, x + .055, WALNUT, C(WALNUT), ch=.003)
    m.box((x0 + .03, y1 - .034, .78), (x1 - .03, y1 - .012, .91), WALNUT, C(WALNUT), ch=.003)
    a, b = V((0, y0 - .03, .782)), V((0, y1 + .005, .925))
    d = (b - a).normalized()
    nn = X.cross(d)
    for q in range(3):
        p = a.lerp(b, (q + .5) / 3)
        m.beam((x0 - .015, p.y, p.z + .010), (x1 + .015, p.y, p.z + .010), (b - a).length / 3 - .002, .024, WALNUT, C(WALNUT, .1), up=nn, ch=.004)
    for x in (x0 + .14, x1 - .14):
        o = V((x, 0, .0245))
        m.beam(o + a, o + a.lerp(b, .82), .035, .006, IRON, M[IRON], up=nn, ch=.0015)
        m.box((x - .017, y0 - .037, .70), (x + .017, y0 - .031, .806), IRON, M[IRON], ch=.0015)
    m.boss(((x0 + x1) / 2, y0 + .013, .70), -Y, .028, .012, BRONZE, M[BRONZE], rosette=6)
    m.done()
    ubox('Tack_Ark', (x0, y0 - .03, 0), (x1, y1, .92))
    # 2 open bin with barley and a scoop
    m = Mesh('Tack_Open_Grain_Bin', COL['Tack_Room'])
    x0, x1 = 15.22, 15.87
    chest(m, x0, x1, y0, y1, .56, PALE, .05, 3)

    def gp(i, j):
        x, y = x0 + .03 + .59 * i / 16, y0 + .03 + .49 * j / 14
        return x, y, .43 + .05 * math.exp(-((x - 15.6) ** 2 + (y - 6.28) ** 2) / .03) + .008 * fbm(x, y, 9)
    m.grid(gp, 16, 14, GRAIN, M[GRAIN])
    for q in range(3):                                     # lid thrown back against the wall
        c = V((0, 6.51, .575)) + V((0, .07, .998)) * (.09 + .178 * q)
        m.beam((x0, c.y, c.z), (x1, c.y, c.z), .174, .022, PALE, C(PALE, .12), up=V((0, -.998, .07)), ch=.004)
    for x in (x0 + .12, x1 - .12):
        m.box((x - .016, y1 - .013, .47), (x + .016, y1 - .006, .57), IRON, M[IRON], ch=.0015)
        m.beam((x, 6.499, .60), (x, 6.532, 1.09), .032, .006, IRON, M[IRON], up=Y, ch=.0015)
    m.sweep([V((15.40, 6.10, .485)), V((15.47, 6.14, .51)), V((15.60, 6.21, .57))], [(-.010, -.008), (.010, -.008), (.010, .008), (-.010, .008)], WALNUT, C(WALNUT))
    m.lathe((15.375, 6.085, .465), [(.02, -.012), (.050, .0), (.064, .035), (.058, .036), (.045, .008), (0, .0)], WALNUT, C(WALNUT), 16, V((-.4, -.25, 1)))
    m.done()
    ubox('Tack_Bin', (x0, y0, 0), (x1, y1, .58))
    # 3 painted tack chest with bronze
    m = Mesh('Tack_Painted_Chest', COL['Tack_Room'])
    x0, x1 = 15.92, 16.57
    chest(m, x0, x1, y0, y1, .44, WALNUT, .05, 2)
    mid = (x0 + x1) / 2
    for a, b in ((x0 + .075, mid - .045), (mid + .045, x1 - .075)):
        m.box((a, y0 + .006, .12), (b, y0 + .014, .38), TEAL, C(TEAL, .05), ch=.002)
        cx = (a + b) / 2
        m.prism([(cx - .07, .25), (cx, .17), (cx + .07, .25), (cx, .33)], (V((0, y0 + .006, 0)), X, Z, -Y), -.004, .003, OCHRE, C(OCHRE), ch=.0015)
        m.boss((cx, y0 + .003, .25), -Y, .017, .008, BRONZE, M[BRONZE], rosette=6)
    nl = 12

    def lid(x, g):
        return [V((x, (y0 + y1) / 2 - (.290 + g) * math.cos(math.pi * i / nl), .445 + (.13 + g) * math.sin(math.pi * i / nl) ** .8)) for i in range(nl + 1)]
    m.loft([lid(x0 - .012, 0), lid(x1 + .012, 0)], WALNUT, C(WALNUT), (X, Y, Z))
    for x in (x0 + .13, x1 - .13):
        m.strap(lid(x, .002), X, .034, .006, BRONZE, C(BRONZE))
    m.box((mid - .025, y0 - .022, .37), (mid + .025, y0 - .008, .47), BRONZE, M[BRONZE], ch=.002)
    m.ring((mid, y0 - .026, .365), Y, .022, .004, BRONZE, M[BRONZE], 16, 6)
    m.done()
    ubox('Tack_Chest', (x0, y0, 0), (x1, y1, .57))
    # 4 low locker with folded cloths and a basket of brushes
    m = Mesh('Tack_Low_Locker', COL['Tack_Room'])
    x0, x1 = 16.62, 17.27
    chest(m, x0, x1, y0, y1, .36, PALE, .06, 2)
    for q in range(4):
        m.box((x0 - .01 + q * .1675, y0 - .015, .361), (x0 - .01 + (q + 1) * .1675 - .002, y1 + .01, .385), PALE, C(PALE, .12), ch=.004, along=1)
    z = .386
    for t, mat, dx in ((.045, CRED, 0), (.04, COCHRE, .012), (.05, CTEAL, -.008), (.04, CRED, .006)):
        folded(m, V((16.80 + dx, 6.24, z)), .30, .40, t, mat)
        z += t
    basket(m, (17.11, 6.25, .386), .09, .125, .15)
    for q in range(4):
        brush(m, V((17.065 + .03 * q, 6.22 + .025 * (q % 2), .51 + .01 * q)), V((.2 * (q - 1.5), .3, 1)).normalized())
    m.done()
    ubox('Tack_Locker', (x0, y0, 0), (x1, y1, .56))


# ================================================================ hero cloth from plate 01
def saddle_cloth():
    m = Mesh('Tack_Saddle_Trestle', COL['Tack_Room'])
    cy, x0, x1, zr, R = 3.02, 16.70, 17.42, .98, .125
    m.loft([[V((x, cy + R * math.cos(t), zr - R + R * math.sin(t))) for t in [math.pi * i / 10 for i in range(11)]] for x in (x0, x1)], PALE, C(PALE), (X, Y, Z))
    for x in (x0 + .09, x1 - .09):                         # T stands: posts stay inside the cloth, feet spread below it
        m.beam((x, cy, .05), (x, cy, zr - .02), .06, .13, PALE, C(PALE), up=Y, ch=.008)
        m.beam((x, cy - .29, .035), (x, cy + .29, .035), .08, .07, PALE, C(PALE), ch=.012)
    m.beam((x0 + .09, cy, .30), (x1 - .09, cy, .30), .035, .09, PALE, C(PALE), ch=.006)
    m.done()
    c = Mesh('Tack_Saddle_Cloth_Teal', COL['Tack_Room'], 60)
    W, H, r = .86, 1.42, R + .008

    def cuts(L, step):
        zones = [0, .012, .026, .036, .063, .091, .118, .128]
        n = round((L - 2 * zones[-1]) / step)
        return zones + [zones[-1] + (L - 2 * zones[-1]) * i / n for i in range(1, n)] + [L - q for q in reversed(zones)]
    us, vs_ = cuts(W, .026), cuts(H, .024)
    q0 = math.pi / 2 * r

    def pos(u, v, lift=0.):
        x = (x0 + x1) / 2 - W / 2 + u
        t = v - H / 2 + .04                                # hangs a little longer on one side
        s, a = (1 if t > 0 else -1), abs(t)
        if a < q0:
            return V((x, cy - s * (r + lift) * math.sin(a / r), zr - R + (r + lift) * math.cos(a / r)))
        h = a - q0
        k = min(1, h / .5)
        fold = .030 * k * math.sin(u * 15.5 + s * 1.1 + h * 1.4) + .012 * k * math.sin(u * 34 + 1.3 + s)
        return V((x + .010 * k * math.sin(h * 7 + u * 5), cy - s * (r + lift + .012 * h + .024 * k + fold), zr - R - h * .985 - .010 * k * math.sin(u * 9)))
    red, och, teal = M[CRED], M[COCHRE], M[CTEAL]

    def mf(i, j):
        u, v = (us[i] + us[i + 1]) / 2, (vs_[j] + vs_[j + 1]) / 2
        d = min(u, W - u, v, H - v)
        return (CRED, red) if d < .026 or .036 < d < .118 else (COCHRE, och) if d < .128 else (CTEAL, teal)
    c.shell([[pos(u, v) for u in us] for v in vs_], .007, mf)

    def loz(u, v):                                         # woven ochre lozenge seated on the border
        a, b, e = .017, .021, .0052
        vs = [pos(*q, e) for q in ((u - a, v), (u, v - b), (u + a, v), (u, v + b))] + [pos(u, v, e + .0006)]
        fs = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]
        if (vs[1] - vs[0]).cross(vs[4] - vs[0]).dot(vs[4] - V((vs[4].x, cy, zr - R - .1))) < 0:
            fs = [tuple(reversed(f)) for f in fs]
        c.add(vs, fs, COCHRE, och, orient=False)
    dd = .077
    for i in range(10):
        for v in (dd, H - dd):
            loz(dd + (W - 2 * dd) * i / 9, v)
    for i in range(1, 16):
        for u in (dd, W - dd):
            loz(u, dd + (H - 2 * dd) * i / 16)
    c.done()
    ubox('Tack_Trestle', (x0 - .07, cy - .30, 0), (x1 + .07, cy + .30, 1.0))


# ================================================================ right wall
def saddle(m, c, col):
    """Wood-framed saddle with high pommel and cantle, leather covered. Axis runs along X."""
    ns, nt, P = 16, 18, []
    for j in range(ns + 1):
        s, row = -1 + 2 * j / ns, []
        for i in range(nt + 1):
            t = -1 + 2 * i / nt
            a = abs(t)
            top = .115 * abs(s) ** 3.2 * (1.0 if s < 0 else .85) * max(0, 1 - (a / .62) ** 2)
            width = .125 + .03 * (1 - s * s) + .10 * max(0, a - .35)
            y = math.copysign(width * math.sin(min(a / .55, 1) * math.pi / 2) + max(0, a - .55) * .10, t)
            z = .05 - .115 * min(a / .55, 1) ** 2 - max(0, a - .55) * (.46 + .30 * (1 - s * s))
            row.append(V((c[0] + s * (.235 - .05 * max(0, a - .55)), c[1] + y, c[2] + z + top)))
        P.append(row)
    m.shell(P, .018, lambda i, j: (LEATHER, col) if 5 <= i < nt - 5 else (LDARK, M[LDARK]))
    for row, mt in ((P[0], BRONZE), (P[-1], LDARK)):       # bound pommel and cantle edges
        m.tube(smooth(row[4:nt - 3], 2), .013, mt, C(mt), 8)
    for sy in (-1, 1):                                     # stirrup leather and iron
        a = V((c[0] - .04, c[1] + sy * .222, c[2] - .10))
        m.strap([a, a + V((0, sy * .012, -.12)), a + V((0, sy * .008, -.27))], X, .026, .005, LDARK, C(LDARK))
        b = a + V((0, sy * .008, -.31))
        m.tube(smooth([b + V(q) for q in ((-.052, 0, -.062), (-.050, 0, -.02), (-.028, 0, .025), (0, 0, .040), (.028, 0, .025), (.050, 0, -.02), (.052, 0, -.062))], 4), .0055, IRON, M[IRON], 7)
        m.box(b + V((-.060, -.020, -.070)), b + V((.060, .020, -.060)), IRON, M[IRON], ch=.002)


def right_wall():
    z = 1.08
    for i, y in enumerate((4.08, 5.10)):
        m = Mesh('Tack_Saddle_Rack_%d' % (i + 1), COL['Tack_Room'])
        m.beam((17.59, y, z - .13), (16.93, y, z - .13), .11, .12, WALNUT, C(WALNUT), ch=.018)
        m.beam((17.58, y, z - .50), (17.12, y, z - .18), .07, .07, WALNUT, C(WALNUT), ch=.008)
        m.box((17.565, y - .08, z - .60), (17.598, y + .08, z + .04), WALNUT, C(WALNUT), ch=.005)
        saddle(m, (17.22, y, z), C(LEATHER, .12) if i else lerp(M[LEATHER], M[LDARK], .35))
        m.done()
        ubox('Tack_Saddle_Rack', (16.93, y - .24, z - .20), (17.60, y + .24, z + .18))
    m = Mesh('Tack_Wall_Shelves', COL['Tack_Room'])        # two shelves nearer the door
    for z in (1.10, 1.58):
        for q in range(2):
            m.box((17.28 + q * .16, .92, z - .030), (17.28 + q * .16 + .158, 2.42, z), PALE, C(PALE, .1), ch=.004)
        for y in (1.12, 2.22):
            m.beam((17.592, y, z - .055), (17.31, y, z - .055), .05, .05, PALE, C(PALE), ch=.005)
            m.beam((17.585, y, z - .30), (17.36, y, z - .075), .045, .045, PALE, C(PALE), ch=.005)
    jar(m, (17.45, 1.08, 1.10), .085, .24)
    jar(m, (17.42, 1.31, 1.10), .062, .17)
    ewer(m, (17.44, 1.60, 1.10))
    basket(m, (17.43, 2.02, 1.10), .10, .13, .15)
    for q in range(3):
        leather_roll(m, V((17.37 + .055 * (q % 2), 2.02, 1.21 + .035 * q)), .16)
    z = 1.58
    for t, mat in ((.05, CTEAL), (.045, CRED), (.05, CTEAL)):
        folded(m, V((17.43, 2.16, z)), .28, .36, t, mat)
        z += t
    basket(m, (17.43, 1.70, 1.58), .11, .15, .19, GRAIN)
    lamp(m, (17.42, 1.36, 1.58))
    jar(m, (17.45, 1.10, 1.58), .07, .20)
    m.done()
    for z in (1.10, 1.58):
        ubox('Tack_Shelf', (17.28, .92, z - .03), (17.60, 2.42, z))
    m = Mesh('Tack_Buckets_And_Baskets', COL['Tack_Room'])
    bucket(m, (17.33, 1.30, 0), 0)
    bucket(m, (17.30, 1.72, 0), 1)
    basket(m, (17.32, 2.16, 0), .15, .215, .34, HAY)
    m.done()
    ubox('Tack_Floor_Baskets', (17.10, 1.10, 0), (17.60, 2.38, .36))
    # hay fork and besom in the corner by the door
    m = Mesh('Tack_Stable_Tools', COL['Tack_Room'])
    a, b = V((17.22, .72, .02)), V((17.55, .50, 1.80))
    d = (b - a).normalized()
    m.tube(smooth([a + d * .36, a + d * 1.1 + V((.006, .004, 0)), b], 4), .015, PALE, C(PALE), 8)
    sd = V((.55, .83, 0)).normalized()
    for s in (-1, 0, 1):
        m.tube(smooth([a + d * .40, a + d * .33 + sd * .07 * s, a + d * .20 + sd * .095 * s, a + sd * .085 * s], 4), .010, PALE, C(PALE), 7, scale=[1 - .5 * i / 12 for i in range(13)])
    a, b = V((17.40, .80, 0)), V((17.56, .70, 1.45))
    d = (b - a).normalized()
    m.tube([a + d * .30, b], .013, WALNUT, C(WALNUT), 8)
    for i in range(46):
        t, rr = RNG.uniform(0, 6.28), math.sqrt(RNG.random())
        o = V((math.cos(t), math.sin(t), 0))
        m.tube([a + d * .42 + o * .014 * rr, a + d * .25 + o * .032 * rr, a + V((0, 0, .006)) + o * .085 * rr], .0032, STRAW, C(STRAW, .2), 4)
    for q in (.30, .36):
        m.ring(a + d * q, d, .027, .005, ROPE, C(ROPE), 14, 6)
    m.done()
    ubox('Tack_Tools', (17.18, .45, 0), (17.60, .86, 1.5))


# ================================================================ harness wall
def halter(m, o, k=1., hero=False, col=None):
    """Stitched headstall hanging on a peg against the partition. o = top of the crown, room side is +X."""
    col = col or C(LEATHER, .1)
    w, th = .030 * k, .0055 * k

    def at(a, b, d=0.):
        return V((o[0] + d * k, o[1] + a * k, o[2] + b * k))

    def st(pts, wide, ww=w):
        pts = smooth(pts, 6)
        W = []
        for i in range(len(pts)):
            if len(wide) == 1:
                W.append(wide[0])
                continue
            f = i / (len(pts) - 1) * (len(wide) - 1)
            a = min(int(f), len(wide) - 2)
            W.append(wide[a].lerp(wide[a + 1], f - a).normalized())
        m.strap(pts, W, ww, th, LEATHER, col)
        if not hero:
            return
        for p, q, wv in zip(pts, pts[1:], W):              # linen saddle stitch, both edges, both faces
            t = q - p
            cnt = max(1, int(t.length / .012))
            t.normalize()
            nn = t.cross(wv).normalized()
            wv = nn.cross(t)
            for j in range(cnt):
                for e in (-1, 1):
                    for side in (-1, 1):
                        c = p.lerp(q, (j + .5) / cnt) + wv * e * (ww / 2 - .0045) + nn * side * (th / 2 + .0005)
                        m.add([c - t * .0035, c - wv * .0009, c + t * .0035, c + wv * .0009], [(0, 1, 2, 3)], THREAD, M[THREAD], (t, wv, nn), ref=c - nn * side)
    # crown over the peg, twisting to lie flat on both cheeks
    st([at(-.088, -.37, .02), at(-.084, -.20, .022), at(-.055, -.055, .03), at(0, .0, .035), at(.055, -.055, .03), at(.084, -.20, .022), at(.088, -.37, .02)],
       [Y, Y, V((.8, .6, 0)), X, V((.8, -.6, 0)), -Y, -Y])
    st([at(-.095, -.375, .026), at(-.045, -.345, .055), at(.045, -.345, .055), at(.095, -.375, .026)], [Z])       # nose band front
    st([at(-.095, -.385, .012), at(-.04, -.43, -.005), at(.04, -.43, -.005), at(.095, -.385, .012)], [V((.3, 0, 1)).normalized()])
    st([at(-.086, -.15, .020), at(-.05, -.27, .006), at(.05, -.27, .006), at(.086, -.15, .020)], [Z], w * .8)     # throat lash
    st([at(0, -.352, .050), at(.004, -.41, .046), at(0, -.455, .030)], [Y])
    for s in (-1, 1):
        m.ring(at(s * .092, -.385, .032), X, .026 * k, .0042 * k, BRONZE, C(BRONZE, .05), 22, 7)
        m.boss(at(s * .086, -.350, .024), X, .025 * k, .012 * k, BRONZE, C(BRONZE, .04), rosette=8 if hero else 6)
        m.boss(at(s * .085, -.155, .026), X, .017 * k, .009 * k, BRONZE, C(BRONZE, .04), rosette=6)
    m.boss(at(0, -.345, .057), X, .020 * k, .010 * k, BRONZE, C(BRONZE, .04), rosette=8 if hero else 6)
    m.ring(at(0, -.485, .032), X, .031 * k, .0046 * k, BRONZE, C(BRONZE, .05), 24, 7)
    c = at(.0855, -.250, .027)                             # squared buckle on the cheek
    m.tube([c + V((0, a * k, b * k)) for a, b in ((-.021, -.022), (.021, -.022), (.024, -.018), (.024, .018), (.021, .022), (-.021, .022), (-.024, .018), (-.024, -.018))], .0032 * k, BRONZE, C(BRONZE), 6, True)
    m.tube([c + V((.002, 0, -.021 * k)), c + V((.005, 0, .023 * k))], .002 * k, BRONZE, M[BRONZE], 6)


def coil(m, c, r, turns, th):
    """Hanging rope coil: separate loops of slightly different length, tied in the middle."""
    for i in range(turns):
        q = r * RNG.uniform(.88, 1.1)
        o = V(c) + V((.012 + .013 * (i % 3), RNG.uniform(-.012, .012), 0))
        m.tube([o + V((.004 * math.sin(3 * t + i), q * .62 * math.sin(t) * (1 - .25 * math.cos(t)), -q * 1.25 * (1 - math.cos(t)))) for t in [2 * math.pi * j / 26 for j in range(26)]], th, ROPE, C(ROPE, .12), 6, True)


def harness_wall():
    m = Mesh('Tack_Peg_Rail', COL['Tack_Room'])
    y0, y1, z = 2.10, 5.60, 1.80
    for a, b in ((y0, 3.86), (3.86, y1)):
        m.beam((14.415, a + .001, z), (14.415, b - .001, z), .030, .14, WALNUT, C(WALNUT, .08), ch=.005)
    for y in (2.30, 2.72, 3.14, 3.56, 3.98, 4.40, 4.82, 5.24):
        m.tube([(14.425, y, z), (14.52, y, z + .012), (14.555, y, z + .026)], .014, PALE, C(PALE), 10, scale=[1.1, .9, 1.15])
    m.done()
    ubox('Tack_Peg_Rail', (14.40, y0, z - .75), (14.60, y1, z + .07))
    top = z + .014
    h = Mesh('Tack_Hung_Harness', COL['Tack_Room'], 40)
    halter(h, (14.475, 2.72, top + .008), 1.12, True, M[LEATHER])
    halter(h, (14.475, 4.40, top + .008), 1.0, False, lerp(M[LEATHER], M[LDARK], .6))
    coil(h, (14.47, 2.30, top + .012), .19, 7, .0085)
    coil(h, (14.47, 5.24, top + .012), .16, 5, .0095)
    for i, e in enumerate((-.03, .0, .03)):                # paired reins with bronze ends
        L, x, y, mt = .62 - .07 * i, 14.478 + .016 * i, 3.14, LEATHER if i % 2 else LDARK
        h.strap(smooth([(x, y + e - .05, top - L), (x + .004, y + e - .045, top - L * .4), (x + .008, y - .012, top - .02), (x + .008, y, top + .010), (x + .008, y + .012, top - .02), (x + .004, y + e + .05, top - L * .45), (x, y + e + .055, top - L * .93)], 5), X, .020, .004, mt, C(mt, .1))
        h.ring((x, y + e - .05, top - L - .018), X, .018, .0035, BRONZE, C(BRONZE), 16, 6)
    # breast collar with bronze medals
    y = 3.98
    pts = smooth([(14.49, y - .17, top - .50), (14.50, y - .16, top - .25), (14.505, y - .05, top - .03), (14.505, y, top + .012), (14.505, y + .05, top - .03), (14.50, y + .16, top - .25), (14.49, y + .17, top - .50), (14.495, y + .09, top - .62), (14.50, y, top - .66), (14.495, y - .09, top - .62)], 5, True)
    cen = V((14.45, y, top - .36))
    h.strap(pts, [V((.25, p.y - cen.y, p.z - cen.z)).normalized() for p in pts], .046, .007, LEATHER, C(LEATHER, .08), True)
    for i in range(0, len(pts), 5):
        if abs(i - 15) > 7:
            h.boss(pts[i] + X * .004, X, .019, .010, BRONZE, C(BRONZE, .05), rosette=8)
    h.ring((14.51, y, top - .705), X, .026, .0045, BRONZE, C(BRONZE), 20, 7)
    # satchel with flap
    y = 4.82
    h.strap(smooth([(14.47, y - .13, top - .33), (14.485, y - .06, top - .10), (14.485, y, top + .010), (14.485, y + .06, top - .10), (14.47, y + .13, top - .33)], 6), X, .026, .004, LDARK, C(LDARK))
    h.box((14.438, y - .155, top - .58), (14.520, y + .155, top - .30), LEATHER, C(LEATHER), ch=.022)
    h.prism([(y - .150, top - .325), (y - .150, top - .42), (y - .06, top - .485), (y + .06, top - .485), (y + .150, top - .42), (y + .150, top - .325)], (V((14.518, 0, 0)), Y, Z, X), 0, .007, LDARK, C(LDARK), ch=.002)
    h.boss((14.525, y, top - .455), X, .016, .010, BRONZE, M[BRONZE], rosette=6)
    # woven girth
    h.strap(smooth([(14.485, 3.54, top - .78), (14.488, 3.545, top - .3), (14.488, 3.56, top + .012), (14.488, 3.578, top - .3), (14.485, 3.585, top - .66)], 6), X, .062, .005, THREAD, lerp(M[THREAD], srgb('#8C6B45'), .5))
    h.done()
    b = Mesh('Tack_Bench', COL['Tack_Room'])
    y0, y1 = 2.35, 4.75
    for q in range(2):
        b.box((14.46 + q * .19, y0, .435), (14.46 + q * .19 + .187, y1, .48), PALE, C(PALE, .1), ch=.007, along=1)
    for y in (y0 + .22, (y0 + y1) / 2, y1 - .22):
        for s in (-1, 1):
            b.beam((14.65 + s * .16, y, 0), (14.65 + s * .11, y, .437), .06, .06, PALE, C(PALE), up=Y, ch=.006)
        b.beam((14.50, y, .40), (14.80, y, .40), .07, .06, PALE, C(PALE), ch=.005)
    b.beam((14.65, y0 + .2, .15), (14.65, y1 - .2, .15), .045, .06, PALE, C(PALE), ch=.005)
    for y in (y0 + .22, (y0 + y1) / 2, y1 - .22):          # stretchers carrying the long rail
        b.beam((14.50, y, .15), (14.80, y, .15), .035, .045, PALE, C(PALE), ch=.004)
    b.lathe((14.62, 2.72, .48), [(.055, 0), (.058, .008), (.04, .016), (.095, .045), (.118, .085), (.112, .086), (.088, .05), (0, .028)], BRONZE, C(BRONZE, .06), 26)
    brush(b, V((14.66, 3.02, .515)), V((.25, 1, 0)).normalized())
    brush(b, V((14.58, 3.22, .515)), V((-.5, 1, 0)).normalized())
    for p, L in (((14.60, 3.62, .504), .30), ((14.655, 3.66, .504), .26), ((14.628, 3.64, .546), .24)):
        leather_roll(b, V(p), L)
    folded(b, V((14.64, 4.35, .480)), .26, .44, .055, CTEAL)
    folded(b, V((14.64, 4.35, .535)), .25, .42, .040, CRED)
    b.done()
    ubox('Tack_Bench', (14.45, y0, 0), (14.86, y1, .50))
    f = Mesh('Tack_Floor_Hampers', COL['Tack_Room'])
    basket(f, (14.74, 5.30, 0), .16, .22, .38, GRAIN)
    basket(f, (14.66, 2.05, 0), .13, .17, .26)
    c = V((14.66, 2.05, .25))
    f.tube(smooth([c + V(q) for q in ((-.165, 0, 0), (-.14, 0, .12), (0, 0, .20), (.14, 0, .12), (.165, 0, 0))], 5), .009, WICKER, C(WICKER), 7)
    for q in range(3):
        leather_roll(f, V((14.62 + .05 * q, 2.05, .20 + .02 * (q % 2))), .18)
    f.done()
    ubox('Tack_Hamper', (14.52, 5.08, 0), (14.96, 5.52, .42))
    ubox('Tack_Hamper', (14.48, 1.88, 0), (14.84, 2.22, .27))


def build():
    for f in (lift_rails, dividers, mangers, trough, hitch, rear_storage, saddle_cloth, right_wall, harness_wall):
        f()
