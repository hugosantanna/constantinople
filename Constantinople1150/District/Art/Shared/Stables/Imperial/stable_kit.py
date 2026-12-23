"""Small geometry kit used by build_imperial.py. Metres, Z up. No external dependencies.

Every primitive is written as real polygons with
  * outward normals (signed volume test per primitive)
  * UVMap      1 UV unit = 1 metre, U runs along the grain / course / strap, random offset per piece
  * Albedo     per-corner colour attribute holding the piece colour (linear when read through .color)
"""
import math
import random
import bpy
from mathutils import Vector as V, noise

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
RNG = random.Random(1150)


def srgb(h):
    h = h.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4)
    return tuple(out)


def vary(col, amt=.12, hue=.03, rng=RNG):
    k = 1 + rng.uniform(-amt, amt)
    return tuple(max(.002, min(1, c * k * (1 + rng.uniform(-hue, hue)))) for c in col)


def collection(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(c)
    return c


class Mesh:
    """Accumulates primitives, then becomes one Blender object."""

    def __init__(self, name, coll, sharp=32):
        self.name, self.coll, self.sharp = name, coll, sharp
        self.v, self.f, self.m, self.c, self.uv, self.mats = [], [], [], [], [], []

    def add(self, vs, fs, mat, col, axes=(X, Y, Z), ref=None, orient=True):
        """ref: point for the volume sign test. Open shells pass a point on their missing face."""
        if not fs:
            return
        if orient:
            r = ref or sum(vs, V()) / len(vs)
            vol = 0.
            for f in fs:
                a = vs[f[0]] - r
                for i in range(1, len(f) - 1):
                    vol += a.dot((vs[f[i]] - r).cross(vs[f[i + 1]] - r))
            if vol < 0:
                fs = [tuple(reversed(f)) for f in fs]
        if mat not in self.mats:
            self.mats.append(mat)
        mi, base = self.mats.index(mat), len(self.v)
        ou, ov = RNG.uniform(0, 7), RNG.uniform(0, 7)
        e = axes
        self.v.extend(vs)
        for f in fs:
            n = V()
            for i in range(len(f)):
                p, q = vs[f[i]], vs[f[(i + 1) % len(f)]]
                n += p.cross(q)
            d = [abs(n.dot(a)) for a in e]
            k = d.index(max(d))
            i, j = ((1, 2), (0, 2), (0, 1))[k]
            for t in f:
                self.uv.extend((vs[t].dot(e[i]) + ou, vs[t].dot(e[j]) + ov))
            self.f.append(tuple(base + t for t in f))
            self.m.append(mi)
            self.c.append(col)

    def done(self, origin=None):
        me = bpy.data.meshes.new(self.name)
        o = origin or V()
        me.from_pydata([tuple(p - o) for p in self.v], [], self.f)
        for m in self.mats:
            me.materials.append(bpy.data.materials[m])
        me.polygons.foreach_set('material_index', self.m)
        me.polygons.foreach_set('use_smooth', [True] * len(self.f))
        uv = me.uv_layers.new(name='UVMap')
        uv.data.foreach_set('uv', self.uv)
        a = me.color_attributes.new('Albedo', 'BYTE_COLOR', 'CORNER')
        cols = []
        for f, c in zip(self.f, self.c):
            cols.extend((c[0], c[1], c[2], 1.) * len(f))
        a.data.foreach_set('color', cols)
        me.color_attributes.active_color = a
        me.set_sharp_from_angle(angle=math.radians(self.sharp))
        me.validate()
        ob = bpy.data.objects.new(self.name, me)
        ob.location = o
        self.coll.objects.link(ob)
        return ob

    # ---- primitives -------------------------------------------------------------------------
    def loft(self, rings, mat, col, axes=(X, Y, Z), caps=True, closed=False, ref=None, orient=True):
        n = len(rings[0])
        vs = [p for r in rings for p in r]
        fs = []
        R = len(rings)
        for i in range(R if closed else R - 1):
            a, b = i * n, ((i + 1) % R) * n
            for j in range(n):
                k = (j + 1) % n
                fs.append((a + j, a + k, b + k, b + j))
        if caps and not closed:
            fs.append(tuple(reversed(range(n))))
            fs.append(tuple(range((R - 1) * n, R * n)))
        self.add(vs, fs, mat, col, axes, ref, orient)

    def beam(self, p0, p1, w, h, mat, col, up=Z, ch=.008, segs=1, jit=0., clip=None, endch=None):
        """Squared member with chamfered arrises and ends. w across, h along up."""
        p0, p1 = V(p0), V(p1)
        d = p1 - p0
        L = d.length
        d.normalize()
        side = d.cross(up).normalized()
        u = side.cross(d).normalized()
        ch = min(ch, w * .45, h * .45)
        ec = min(ch if endch is None else endch, L * .3)

        def ring(s, g):
            a, b = w / 2 - g, h / 2 - g
            c = ch * .55 if g else ch
            pts = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]
            o = p0 + d * s
            if jit and not g:
                o = o + side * RNG.uniform(-jit, jit) + u * RNG.uniform(-jit, jit)
            return [o + side * q[0] + u * q[1] for q in pts]
        S = [ring(0, ec)] + [ring(ec + (L - 2 * ec) * i / segs, 0) for i in range(segs + 1)] + [ring(L, ec)]
        if not clip:
            return self.loft(S, mat, col, (d, side, u))
        tmp = Mesh('tmp', None)
        tmp.add_raw = None
        vs = [p for r in S for p in r]
        n = 8
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(S) - 1) for j in range(n)]
        fs += [tuple(reversed(range(n))), tuple(range((len(S) - 1) * n, len(S) * n))]
        ref = (p0 + p1) / 2
        vs, fs = oriented(vs, fs, ref)
        for pl in clip:
            vs, fs = clip_poly(vs, fs, *pl)
        self.add(vs, fs, mat, col, (d, side, u), orient=False)

    def box(self, lo, hi, mat, col, ch=.006, along=None, **k):
        """Axis box; the grain follows the longest axis unless along=0/1/2."""
        lo, hi = V(lo), V(hi)
        s = hi - lo
        a = along if along is not None else max(range(3), key=lambda i: s[i])
        c = (lo + hi) / 2
        d = V([s[i] / 2 if i == a else 0 for i in range(3)])
        if a == 2:
            self.beam(c - d, c + d, s.x, s.y, mat, col, up=Y, ch=ch, **k)
        elif a == 0:
            self.beam(c - d, c + d, s.y, s.z, mat, col, up=Z, ch=ch, **k)
        else:
            self.beam(c - d, c + d, s.x, s.z, mat, col, up=Z, ch=ch, **k)

    def prism(self, poly, frame, d0, d1, mat, col, ch=0., back=True, axes=None):
        """Extrude a 2D polygon. frame=(origin, eu, ev, en). Face at d1 (outer), root at d0."""
        o, eu, ev, en = frame
        poly = ccw(poly)
        n = len(poly)

        def ring(pp, d):
            return [o + eu * a + ev * b + en * d for a, b in pp]
        rings = [ring(poly, d0)]
        if back and ch:
            rings = [ring(inset(poly, ch), d0), ring(poly, d0 + math.copysign(ch, d1 - d0))]
        if ch:
            rings += [ring(poly, d1 - math.copysign(ch, d1 - d0)), ring(inset(poly, ch), d1)]
        else:
            rings += [ring(poly, d1)]
        vs = [p for r in rings for p in r]
        fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rings) - 1) for j in range(n)]
        fs.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        if back:
            fs.append(tuple(reversed(range(n))))
        self.add(vs, fs, mat, col, axes or (eu, ev, en), ref=sum(rings[0], V()) / n)

    def sweep(self, pts, prof, mat, col, closed=False, up=None, scale=None):
        """Sweep a 2D profile. up: vector or list, gives the profile's second axis."""
        rings = []
        n = len(pts)
        for i, p in enumerate(pts):
            a = pts[(i - 1) % n] if closed or i else p
            b = pts[(i + 1) % n] if closed or i < n - 1 else p
            t = (b - a).normalized()
            u = up[i] if isinstance(up, list) else (up or (Z if abs(t.z) < .9 else X))
            s = t.cross(u)
            if s.length < 1e-5:
                s = t.cross(X + Y * .3)
            s.normalize()
            w = s.cross(t).normalized()
            k = scale[i] if scale else 1.
            rings.append([p + s * (a_ * k) + w * (b_ * k) for a_, b_ in prof])
        # orientation from local tangent, not volume (robust for closed loops)
        vs = [p for r in rings for p in r]
        m = len(prof)
        area = sum(prof[j][0] * prof[(j + 1) % m][1] - prof[(j + 1) % m][0] * prof[j][1] for j in range(m))
        fs = []
        for i in range(n if closed else n - 1):
            q, r = i * m, ((i + 1) % n) * m
            for j in range(m):
                k = (j + 1) % m
                f = (q + j, q + k, r + k, r + j)
                # (s, w, -t) is right handed here because w = s x t
                fs.append(f if area < 0 else tuple(reversed(f)))
        if not closed:
            a, b = tuple(range(m)), tuple(range((n - 1) * m, n * m))
            fs.append(tuple(reversed(a)) if area < 0 else a)
            fs.append(b if area < 0 else tuple(reversed(b)))
        d = pts[min(n - 1, n // 2 + 1)] - pts[n // 2 - 1] if n > 2 else pts[-1] - pts[0]
        d = d.normalized() if d.length > 1e-6 else X
        o = d.orthogonal().normalized()
        self.add(vs, fs, mat, col, (d, o, d.cross(o)), orient=False)

    def tube(self, pts, r, mat, col, n=8, closed=False, scale=None):
        self.sweep([V(p) for p in pts], [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], mat, col, closed, scale=scale)

    def ring(self, c, axis, R, r, mat, col, n=20, m=6, squash=1.):
        axis = V(axis).normalized()
        a = axis.orthogonal().normalized()
        if abs(axis.z) < .5:
            a = Z.copy()
        b = axis.cross(a)
        pts = [V(c) + a * (R * squash * math.cos(2 * math.pi * i / n)) + b * (R * math.sin(2 * math.pi * i / n)) for i in range(n)]
        self.sweep(pts, [(r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m)) for i in range(m)], mat, col, True, up=axis)

    def strap(self, pts, wide, w, th, mat, col, closed=False):
        """Flat leather strap; wide = width direction, or a list of them."""
        prof = [(-th / 2, -w / 2), (th / 2, -w / 2), (th / 2, w / 2), (-th / 2, w / 2)]
        self.sweep(pts, prof, mat, col, closed, up=wide)

    def lathe(self, c, prof, mat, col, n=20, axis=Z, disp=None):
        """prof = [(r, z)...] from bottom to top. Closed at the axis when r = 0."""
        axis = V(axis).normalized()
        a = axis.orthogonal().normalized()
        b = axis.cross(a)
        rings = []
        for k, (r, z) in enumerate(prof):
            rr = []
            for i in range(n):
                t = 2 * math.pi * i / n
                q = max(r, .0004) + (disp(t, k) if disp else 0)
                rr.append(V(c) + axis * z + a * (q * math.cos(t)) + b * (q * math.sin(t)))
            rings.append(rr)
        self.loft(rings, mat, col, (a, b, axis))

    def boss(self, c, axis, r, h, mat, col, n=10, rosette=0):
        """Domed stud. rosette = petal count for a fluted medal."""
        prof = [(r, 0), (r, h * .3), (r * .85, h * .62), (r * .5, h * .9), (0, h)]
        if rosette:
            n = rosette * 4
            prof = [(r, 0), (r, h * .5), (r * .9, h * .62), (r * .82, h * .45), (r * .6, h * .7), (r * .33, h * .62), (r * .3, h * .9), (r * .15, h * 1.1), (0, h * 1.15)]
            amp = [0, 0, 0, .0, .10 * r, .02 * r, 0, 0, 0]
            self.lathe(c, prof, mat, col, n, axis, lambda t, k: amp[k] * math.cos(rosette * t))
        else:
            self.lathe(c, prof, mat, col, n, axis)

    def grid(self, fn, nu, nv, mat, col, axes=(X, Y, Z), up=Z, matfn=None):
        """Open single-sided sheet, normals towards up."""
        vs = [V(fn(i, j)) for j in range(nv + 1) for i in range(nu + 1)]
        w = nu + 1
        a, b = vs[1] - vs[0], vs[w] - vs[0]
        k = w * (nv // 2) + nu // 2
        flip = (vs[k + 1] - vs[k]).cross(vs[k + w] - vs[k]).dot(up) < 0
        groups = {}
        for j in range(nv):
            for i in range(nu):
                f = (j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i)
                key = matfn(i, j) if matfn else (mat, col)
                groups.setdefault(key, []).append(tuple(reversed(f)) if flip else f)
        for (m, c), fs in groups.items():
            used = sorted({t for f in fs for t in f})
            ix = {t: q for q, t in enumerate(used)}
            self.add([vs[t] for t in used], [tuple(ix[t] for t in f) for f in fs], m, c, axes, orient=False)

    def shell(self, P, th, matfn, axes=(X, Y, Z)):
        """Closed cloth or leather sheet from a grid P[j][i]; matfn(i,j)->(mat,col)."""
        nv, nu = len(P) - 1, len(P[0]) - 1
        N = []
        for j in range(nv + 1):
            row = []
            for i in range(nu + 1):
                a = P[j][min(i + 1, nu)] - P[j][max(i - 1, 0)]
                b = P[min(j + 1, nv)][i] - P[max(j - 1, 0)][i]
                row.append(a.cross(b).normalized())
            N.append(row)
        w = nu + 1
        top = [P[j][i] + N[j][i] * (th / 2) for j in range(nv + 1) for i in range(w)]
        bot = [P[j][i] - N[j][i] * (th / 2) for j in range(nv + 1) for i in range(w)]
        vs, o = top + bot, len(top)
        groups = {}
        for j in range(nv):
            for i in range(nu):
                a, b, c, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
                g = groups.setdefault(matfn(i, j), [])
                g += [(a, b, c, d), (o + d, o + c, o + b, o + a)]
                if j == 0:
                    g.append((o + a, o + b, b, a))
                if j == nv - 1:
                    g.append((d, c, o + c, o + d))
                if i == 0:
                    g.append((a, d, o + d, o + a))
                if i == nu - 1:
                    g.append((o + b, o + c, c, b))
        for (m, c), fs in groups.items():
            used = sorted({t for f in fs for t in f})
            ix = {t: q for q, t in enumerate(used)}
            self.add([vs[t] for t in used], [tuple(ix[t] for t in f) for f in fs], m, c, axes, orient=False)
        return N


# ---- polygon helpers --------------------------------------------------------------------------
def oriented(vs, fs, ref):
    vol = 0.
    for f in fs:
        a = vs[f[0]] - ref
        for i in range(1, len(f) - 1):
            vol += a.dot((vs[f[i]] - ref).cross(vs[f[i + 1]] - ref))
    return vs, ([tuple(reversed(f)) for f in fs] if vol < 0 else fs)


def clip_poly(vs, fs, point, normal):
    """Keep the part where (p - point).normal >= 0."""
    if not vs:
        return vs, fs
    d = [(p - point).dot(normal) for p in vs]
    if min(d) >= -1e-7:
        return vs, fs
    if max(d) <= 1e-7:
        return [], []
    nv, keep, cut, out = [], {}, {}, []

    def old(i):
        if i not in keep:
            keep[i] = len(nv)
            nv.append(vs[i])
        return keep[i]

    def new(i, j):
        k = (min(i, j), max(i, j))
        if k not in cut:
            t = d[i] / (d[i] - d[j])
            cut[k] = len(nv)
            nv.append(vs[i].lerp(vs[j], t))
        return cut[k]
    for f in fs:
        g = []
        for a in range(len(f)):
            i, j = f[a], f[(a + 1) % len(f)]
            if d[i] >= 0:
                g.append(old(i))
            if (d[i] >= 0) != (d[j] >= 0):
                g.append(new(i, j))
        if len(g) > 2:
            out.append(tuple(g))
    return nv, out


def ccw(p):
    a = sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))
    return list(p) if a > 0 else list(reversed(p))


def area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def inset(p, c):
    n, out = len(p), []
    for i in range(n):
        a, b, d = p[i - 1], p[i], p[(i + 1) % n]
        e1, e2 = (b[0] - a[0], b[1] - a[1]), (d[0] - b[0], d[1] - b[1])
        l1, l2 = math.hypot(*e1) or 1, math.hypot(*e2) or 1
        n1, n2 = (-e1[1] / l1, e1[0] / l1), (-e2[1] / l2, e2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1])
        k = max(.35, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((b[0] + m[0] * c / k, b[1] + m[1] * c / k))
    return out


def smooth(pts, n=6, closed=False):
    """Catmull-Rom through points."""
    pts = [V(p) for p in pts]
    N, out = len(pts), []
    for i in range(N if closed else N - 1):
        if closed:
            a, b, c, d = pts[i - 1], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        else:
            a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, N - 1)]
        for k in range(n):
            t = k / n
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(pts[-1])
    return out


# ---- materials ---------------------------------------------------------------------------------
def material(name, hexcol, kind, rough=.8, metal=0.):
    """Principled material. Albedo comes from the mesh attribute; the procedural grain is only a
    stand-in for the PBR maps applied downstream."""
    m = bpy.data.materials.new(name)
    c = srgb(hexcol)
    m.diffuse_color = (*c, 1)
    m.roughness, m.metallic = rough, metal
    m['finish'] = kind
    if not m.node_tree:
        m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value = rough
    bs.inputs['Metallic'].default_value = metal
    at = N.new('ShaderNodeAttribute')
    at.attribute_name = 'Albedo'
    uv = N.new('ShaderNodeUVMap')
    uv.uv_map = 'UVMap'
    mp = N.new('ShaderNodeMapping')
    L.new(uv.outputs[0], mp.inputs[0])
    sc, det, lo, hi, bump = {
        'wood': ((3.2, 62, 1), 6, .50, 1.32, .35), 'stone': ((9, 9, 1), 9, .80, 1.12, .35), 'mortar': ((40, 40, 1), 5, .82, 1.1, .5),
        'brick': ((26, 26, 1), 6, .72, 1.18, .45), 'tile': ((14, 14, 1), 7, .62, 1.24, .3), 'metal': ((30, 30, 1), 4, .75, 1.15, .1),
        'leather': ((55, 55, 1), 5, .75, 1.15, .2), 'cloth': ((260, 260, 1), 2, .78, 1.14, .35), 'straw': ((6, 90, 1), 3, .7, 1.2, .2),
        'wicker': ((20, 70, 1), 3, .7, 1.2, .2), 'smooth': ((8, 8, 1), 3, .92, 1.05, .05)}[kind]
    mp.inputs['Scale'].default_value = sc
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 1
    nz.inputs['Detail'].default_value = det
    nz.inputs['Roughness'].default_value = .62
    L.new(mp.outputs[0], nz.inputs['Vector'])
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = .3, .7
    mr.inputs['To Min'].default_value, mr.inputs['To Max'].default_value = lo, hi
    L.new(nz.outputs[0], mr.inputs['Value'])
    sm = N.new('ShaderNodeVectorMath')
    sm.operation = 'SCALE'
    L.new(at.outputs['Color'], sm.inputs[0])
    L.new(mr.outputs[0], sm.inputs['Scale'])
    L.new(sm.outputs[0], bs.inputs['Base Color'])
    bp = N.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = bump
    bp.inputs['Distance'].default_value = .004
    L.new(nz.outputs[0], bp.inputs['Height'])
    L.new(bp.outputs[0], bs.inputs['Normal'])
    return c


def fbm(x, y, s=1., seed=0.):
    return noise.noise(V((x * s, y * s, seed))) * .65 + noise.noise(V((x * s * 2.3, y * s * 2.3, seed + 9))) * .35
