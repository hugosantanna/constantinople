"""Authoring-space triangle positions for one regular sword and WatchShield."""
from hashlib import sha256
from math import cos, sin, pi

import numpy as np


GEOMETRY = 'f0f7e021d5c89e8eaa168f7a5fbac2d9e9d36da935e18231c93706a15e7bf0ac'
TAU = 2*pi
TIP = 85.6
a = np.asarray

# Compare complete authored regions in the local checkout. Normalise only
# line endings. The compiled editor module may differ from this checkout.
PARTS = {
    "YardForgeTools.h": (),
    "YardForgeTools.cpp": (),
    "YardForge.cpp": (("double Length(", "static void Grip("),
                      ("static void Blade(", "    // The short guards turn")),
    "YardSentinel.cpp": (("static double Sin(", "static void Cuirass("),
                         ("static void WatchShield(", "static void Mace(")),
}


def fingerprint(source):
    digest = sha256()
    for filename, regions in PARTS.items():
        text = (source / filename).read_text(encoding="utf-8-sig")
        try:
            blocks = [text[text.index(start):text.index(stop, text.index(start))]
                      for start, stop in regions] or [text]
        except ValueError as exc:
            raise ValueError(f"Geometry moved in {filename}. Review the mesh reader.") from exc
        digest.update('\0'.join([filename, *blocks]).encode())
    return digest.hexdigest()


def unit(v):
    return v / np.linalg.norm(v)


def ramp(u):
    v = min(1, max(0, u))
    return v*v*(3-2*v)


def board(angle, u, lift=0):
    scar = (max(0, 1-abs(angle-1.22)*9.6)*3.4 +
            max(0, 1-abs(angle-4.61)*6.9)*2.64 +
            max(0, 1-abs(angle-5.01)*8.5)*1.86)
    rim = ramp((u-.73)/.256)
    radius = (43-rim*(scar+.18*sin(31*angle)))*u
    return a([16.3-7*u*u+lift-rim*scar*.71, radius*sin(angle), radius*cos(angle)])


def grid(rows, cols, sample, closed=True):
    # YardForge::FBench::Grid indices A, B, A+1 and B, B+1, A+1.
    points = a([[sample(i, j%cols) for j in range(cols+int(closed))] for i in range(rows)])
    u, v, x, y = points[:-1, :-1], points[1:, :-1], points[:-1, 1:], points[1:, 1:]
    return np.stack((u, v, x, v, y, x), axis=2).reshape(-1, 3, 3)


def rod(path, radius, n):
    path = a(path, float)
    axis = a([1., 0., 0.])
    rings = []
    for i, v in enumerate(path):
        d = unit(path[min(i+1, len(path)-1)]-path[max(i-1, 0)])
        axis = axis-axis.dot(d)*d
        if axis.dot(axis) < 1e-7:
            axis = np.cross([0, 0, 1] if abs(d[2]) < .9 else [0, 1, 0], d)
        axis = unit(axis)
        other = np.cross(d, axis)
        radius_i = radius[i] if not np.isscalar(radius) else radius
        rings.append([v+(other*cos(j*TAU/n)-axis*sin(j*TAU/n))*radius_i for j in range(n)])
    return grid(len(path), n, lambda i, j: rings[i][j])


def rivet(centre, sign, size):
    def sample(i, j):
        u = j*TAU/6
        r = [1, .82, .21][i]
        return centre+size*a([sign*[-.19, .46, .69][i], r*sin(u), -sign*r*cos(u)])
    return grid(3, 6, sample)


def stud(centre, size, n):
    def sample(i, j):
        u = j*TAU/n
        t = (i*.2-.5)*(pi-.015)
        return centre+a(size)*a([-sin(u)*cos(t), cos(u)*cos(t), sin(t)])
    return grid(6, n, sample)


def shield():
    # WatchShield in YardSentinel.cpp, including hardware on the back.
    front = grid(12, 80, lambda i, j: board(TAU*j/80, .001+i*.0908))
    rear = grid(7, 80, lambda i, j: board(TAU*j/80, 1-i*.16664, -2.32))
    r = [.926, .984, 1., 1.008, 1., .981, .931]
    x = [-2.86, -2.77, -2.45, -1., .26, .75, .62]
    rim = grid(7, 80, lambda i, j: board(TAU*j/80, r[i], x[i]))
    extras = []
    petals = []
    for start, end, lift in [(.919, .94, .7), (.761, .786, .19), (.717, .725, .24), (.354, .385, .26)]:
        extras.append(grid(3, 80, lambda i, j: board(
            TAU*j/80, start+(end-start)*.5*i, lift+(.21 if i == 1 else 0))))
    for k in range(16):
        th = TAU*k/16
        extras += [rivet(board(th, .963, .65), 1, 1.01), rivet(board(th, .848, .28), 1, .72)]

        def petal(i, j):
            v = (j-2)*.5
            angle = th+v*[.087, .15, .07, .046, .01][i]
            return board(angle, .302+(.26 if k == 12 else .392)*.25*i, .55+.44*(1-v*v))
        petals.append(grid(5, 5, petal, False))
        for sign in [-1, 1]:
            extras.append(rod([board(th+sign*(.065+.082*u), .788+.077*sin(u*2.63), .56)
                               for u in np.arange(6)*.2], .44, 5))
    r0 = [.006, 4., 7., 8., 10.5, 12.2, 13.8, 14.]
    x0 = [9.1, 8.82, 8., 6.31, 5.46, 2.15, 1.75, .48]
    boss = [grid(8, 36, lambda i, j: [16.13+x0[i], r0[i]*sin(j*TAU/36), r0[i]*cos(j*TAU/36)])]
    for s in [-1, 1]:
        boss.append(rod([[26-6.28*u*u, 13.91*u, s*6.3*(1-u*u)] for u in np.arange(-10, 11)*.1], 1.18, 7))
    boss += [stud([25.75, 0, 0], [2.5, 4.86, 5.72], 12), stud([27.6, 0, 0], [1.54, 1.39, 4.03], 9)]
    for i in range(5):
        th = 4.71+.078*i if i < 3 else 1.27+.034*(i-4)
        extras.append(rod([board(th-u*.59, .957-u*(.45-.047*i), 1.15-.54*u) for u in np.arange(6)*.2],
                          [.31, .48, .28, .36, .19, .03], 4))
    straps = []
    for s in [-1, 1]:
        brace = [a([13.25-7*(y*y+14.8**2)/43**2, y, s*14.8]) for y in np.arange(-7, 8)*4.7]
        straps.append(rod(brace, 1.08, 7))
        straps.extend(rivet(brace[i]-a([1.09, 0, 0]), -1, 1.09) for i in [1, 5, 9, 13])
        straps.append(rod([[0, 0, s*8.7], [1, 0, s*12.4], [7, 0, s*14.1], [13, 0, s*14.8]], 1.91, 11))
    radius = [1.86, 2, 2, 1.86]
    grip = [grid(4, 20, lambda i, j: [-radius[i]*sin(j*TAU/20), radius[i]*cos(j*TAU/20),
                                      [-9.3, -8.9, 8.9, 9.3][i]])]
    grip.append(rod([[2*cos(i*TAU/16), 2*sin(i*TAU/16), -9.12+18.24*i/80] for i in range(81)], .096, 5))
    return {'enamel': front, 'timber': rear, 'rim': rim, 'detail': np.concatenate(extras),
            'petal': np.concatenate(petals),
            'boss': np.concatenate(boss), 'braces': np.concatenate(straps), 'grip': np.concatenate(grip)}


def sword():
    # YardForge::Blade for Id=sword. The guard, pommel and hand are excluded.
    bevel = a([[-1, 0], [-.884, .35], [-.575, .967], [-.49, 1], [-.37, .57], [0, .495],
               [.37, .57], [.49, 1], [.575, .967], [.884, .35]])
    z = [6.75, 10.4, 13, 16.5, TIP*.29, TIP*.43, TIP*.61, TIP*.72, TIP*.825, TIP*.933, TIP]
    w = [1, 1, .985, .978, .953, .9, .799, .708, .616, .406, .006]
    depth = [1, 1, 1, .969, .914, .867, .812, .75, .63, .466, .012]
    fuller = [0, 0, .14, .65, 1, 1, 1, .73, .2, 0, 0]

    def sample(i, j):
        s = 1 if j < 10 else -1
        t, r = bevel[j%10]
        x = (1-abs(t))*(1-fuller[i])+r*fuller[i]
        return [s*.57*x*depth[i], s*2.7*w[i]*t, z[i]]
    out = [grid(11, 20, sample)]
    for s in [-1, 1]:
        for y in [-1, 1]:
            out.append(rod([[s*.606, 0, 10.1], [s*.47, y*.72, 12.4], [s*.47, y*.7, 13.8],
                            [s*.386, 0, 16.74]], .087, 6))
        out.append(rod([[s*.337, 0, 16.8], [s*.275, 0, 26], [s*.246, 0, 37], [s*.24, 0, 52]],
                       [.114, .084, .061, .014], 5))
    return np.concatenate(out)
