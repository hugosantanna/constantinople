"""Deterministic botanical prototypes: grown skeletons, skinned limbs and opaque leaf geometry."""
import bpy, math
from common import *
UP = np.array([0, 0, 1.])
def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
class Buf:
    """Accumulates polygons as arrays, then writes one compact mesh."""
    def __init__(s): s.v = []; s.li = []; s.ls = []; s.uv = []; s.mi = []; s.col = []; s.sm = []; s.n = 0; s.tag = []
    def add(s, v, loops, sizes, uv, mat, col, smoothf=True, tag=0):
        """v(n,3), flat vertex indices, corner count per face, uv per corner, col (n,4) or (4,)."""
        v = np.asarray(v, np.float32); s.v.append(v); s.li.append(np.asarray(loops, np.int64) + s.n)
        s.ls.append(np.asarray(sizes, np.int32)); s.uv.append(np.asarray(uv, np.float32))
        s.mi.append(np.full(len(sizes), mat, np.int32)); s.col.append(np.broadcast_to(np.asarray(col, np.float32), (len(v), 4)))
        s.sm.append(np.full(len(sizes), smoothf)); s.tag.append(np.full(len(v), tag, np.int8)); s.n += len(v)
    def verts(s): return np.concatenate(s.v)
    def tags(s): return np.concatenate(s.tag)
    def tris(s): return int((np.concatenate(s.ls) - 2).sum())
    def mesh(s, name, mats):
        me = bpy.data.meshes.new(name); v = np.concatenate(s.v); li = np.concatenate(s.li); ls = np.concatenate(s.ls)
        me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel())
        me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li.astype(np.int32))
        me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(ls)[:-1]].astype(np.int32))
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.concatenate(s.mi)); me.polygons.foreach_set('use_smooth', np.concatenate(s.sm))
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(s.uv).ravel())
        c = me.color_attributes.new('Tint', 'BYTE_COLOR', 'POINT'); c.data.foreach_set('color', np.concatenate(s.col).ravel())
        me.color_attributes.active_color = c; me.update(calc_edges=True); return me

def tube(buf, P, R, sides, mat, tile, col, shape=None, cap=True, tag=0):
    """Skinned polyline. U repeats a whole number of times round the limb; V is metres / tile."""
    P = np.asarray(P, float); R = np.asarray(R, float); n = len(P); T = unit(np.gradient(P, axis=0))
    a = np.cross(T[0], [1, 0, 0] if abs(T[0][0]) < .8 else [0, 1, 0]); a /= np.linalg.norm(a); A = [a]
    for i in range(1, n):
        a = a - T[i] * (a @ T[i]); a /= np.linalg.norm(a); A.append(a)
    A = np.array(A); B = np.cross(T, A); th = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    rr = R[:, None] * (np.ones(sides) if shape is None else shape(L, th))
    v = P[:, None] + rr[..., None] * (A[:, None] * np.cos(th)[None, :, None] + B[:, None] * np.sin(th)[None, :, None]); v = v.reshape(-1, 3)
    i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); i = i.ravel(); j = j.ravel(); k = (j + 1) % sides
    q = np.stack([i * sides + j, i * sides + k, (i + 1) * sides + k, (i + 1) * sides + j], 1)
    rep = max(1, round(2 * math.pi * R.max() / tile)); vt = L / tile
    uv = np.stack([np.stack([j / sides * rep, vt[i]], 1), np.stack([(j + 1) / sides * rep, vt[i]], 1), np.stack([(j + 1) / sides * rep, vt[i + 1]], 1), np.stack([j / sides * rep, vt[i + 1]], 1)], 1).reshape(-1, 2)
    loops = q.ravel(); sizes = np.full(len(q), 4)
    if cap:
        loops = np.r_[loops, (n - 1) * sides + np.arange(sides)]; sizes = np.r_[sizes, sides]
        uv = np.vstack([uv, np.stack([np.cos(th), np.sin(th)], 1) * R[-1] / tile])
    buf.add(v, loops, sizes, uv, mat, col(v) if callable(col) else col, tag=tag)

# ---- leaves -----------------------------------------------------------------
QUAD = {'oak': (0, 0), 'hornbeam': (.5, 0), 'stool': (0, .5), 'fig': (.5, .5)}
OUTLINE = {'oak': [(.20, .13), (.36, .32), (.47, .20), (.66, .43), (.78, .25), (.92, .23)],
           'hornbeam': [(.12, .22), (.42, .34), (.75, .19)], 'stool': [(.10, .26), (.45, .42), (.78, .24)],
           'fig': [(-.05, .20), (.08, .42), (.28, .50), (.38, .27), (.62, .41), (.76, .33), (.78, .16), (.94, .11)]}
def leaf(sp, lod, L, fold=.25, bend=.18):
    """Two folded faces with an opaque silhouette. Local +Y is the midrib, +Z the upper face."""
    o = np.array(OUTLINE[sp] if not lod else [(.42, .55 if sp == 'fig' else .40)]); k = len(o)
    R = np.stack([o[:, 1], o[:, 0], fold * o[:, 1]], 1)
    v = np.vstack([[[0, 0, 0], [0, 1, 0]], R, R * [-1, 1, 1]]); v[:, 2] -= bend * v[:, 1]**2; v = v * L
    faces = np.array([0, *range(2, 2 + k), 1, 1, *range(1 + 2 * k, 1 + k, -1), 0])
    uv = np.stack([.5 + v[:, 0] / L * .8, np.clip(v[:, 1] / L, 0, 1) * .96 + .02], 1) * .5 + QUAD[sp]
    return v, faces, np.array([k + 2, k + 2]), uv
def frame(d, n):
    y = unit(d); z = unit(n - (n * y).sum(-1, keepdims=True) * y); return np.stack([np.cross(y, z), y, z], -1)
SIZE = {'oak': .118,   # smaller leaf for these compact, wind-pruned crowns
         'hornbeam': .128, 'stool': .118, 'fig': .24}
def spray(sp, lod, rng, count, length):
    """One leafy twig along +Y with +Z up: leaf block plus twig polylines."""
    V = []; F = []; SZ = []; UV = []; SH = []; n = 0; axes = []
    m = {0: count, 1: max(4, round(count * .30)), 2: 3}[lod]; mul = {0: 1, 1: 1.85, 2: 3.7}[lod]
    for a, g in [(0., 0.)] + ([(.35, -.65), (.55, .6)] if sp != 'fig' else []):
        t = np.linspace(0, 1, 4); ln = length * (1 if not a else .58); base = np.array([0, a * length, -.05 * a * length])
        axes.append(base + np.stack([np.sin(g) * t * ln + .04 * np.sin(t * 4) * ln, np.cos(g) * t * ln, -.10 * t * t * ln], 1))
    for i in range(m):
        ax = axes[0] if sp == 'fig' else axes[i % 3]; t = .35 + .65 * (i + .5) / m if sp == 'fig' else (i + .8) / m
        f = min(t, .999) * 3; j = int(f); p = ax[j] + (ax[j + 1] - ax[j]) * (f - j); d0 = unit(ax[j + 1] - ax[j]); s = 1 if (i // len(axes)) % 2 else -1
        a = s * rng.uniform(.55, 1.15) if t < .93 else rng.uniform(-.3, .3)
        d = np.array([d0[0] * math.cos(a) + d0[1] * math.sin(a), d0[1] * math.cos(a) - d0[0] * math.sin(a), rng.uniform(-.42, .08)])
        if sp == 'fig': g = i * 2.4; d = np.array([math.cos(g), .5 + .5 * math.sin(g), rng.uniform(-.35, .15)])
        L = SIZE[sp] * mul * rng.uniform(.72, 1.18); v, fc, sz, uv = leaf(sp, lod, L, rng.uniform(.12, .42), rng.uniform(.05, .32))
        v = v @ frame(d, np.array([rng.uniform(-.38, .38), rng.uniform(-.38, .38), 1.])).T + p + unit(d) * SIZE[sp] * .12
        V.append(v); F.append(fc + n); SZ.append(sz); UV.append(uv[fc]); SH.append(np.full(len(v), rng.uniform(.78, 1.18))); n += len(v)
    return np.vstack(V), np.concatenate(F), np.concatenate(SZ), np.vstack(UV), np.concatenate(SH), axes
def foliate(buf, sp, lod, pos, dirs, rng, count, length, keep):
    """Merge many oriented sprays into the tree mesh. No per-leaf objects."""
    bank = [spray(sp, lod, rng, count, length) for _ in range(7)]; m0 = len(pos); pick = rng.integers(0, 7, m0)
    nrm = unit(UP + rng.normal(0, .24, (m0, 3))); d = unit(dirs * [1, 1, .62] + rng.normal(0, .16, (m0, 3)) + [0, 0, -.06])
    M = frame(d, nrm); sc = rng.uniform(.8, 1.2, m0); hue = np.clip(rng.normal(0, 1, m0), -2, 2); zmin, zmax = pos[:, 2].min(), pos[:, 2].max()
    for k in range(7):
        V, F, SZ, UV, SH, tw = bank[k]; ix = np.flatnonzero(pick == k)
        if lod == 2: ix = ix[::2]
        if not len(ix): continue
        W = np.einsum('nij,vj->nvi', M[ix] * sc[ix, None, None], V) + pos[ix, None]
        ok = keep(W.reshape(-1, 3)).reshape(W.shape[:2]).all(1); ix = ix[ok]; W = W[ok]; m = len(ix)
        if not m: continue
        lift = .86 + .20 * (pos[ix, 2] - zmin) / max(zmax - zmin, .1); w = hue[ix]
        c = np.stack([lift * (1 + .10 * w), lift * (1 + .02 * w), lift * (1 - .10 * w), 0 * w], 1)[:, None] * np.ones((1, len(V), 1))
        c[..., :3] *= SH[None, :, None] * .84
        buf.add(W.reshape(-1, 3), (F[None] + (np.arange(m) * len(V))[:, None]).ravel(), np.tile(SZ, m), np.tile(UV, (m, 1)), 1, np.clip(c, 0, 1).reshape(-1, 4), False, 2)
        if lod: continue
        for q in tw:   # three-sided shoots
            n = len(q); r = np.linspace(.0055, .002, n) * (1.5 if sp == 'fig' else 1); a = np.arange(3) * 2.0944
            T = (q[:, None] + np.stack([np.cos(a), 0 * a, np.sin(a)], 1)[None] * r[:, None, None]).reshape(-1, 3)
            X = (np.einsum('nij,vj->nvi', M[ix] * sc[ix, None, None], T) + pos[ix, None]).reshape(-1, 3)
            i, j = np.meshgrid(np.arange(n - 1), np.arange(3), indexing='ij'); i = i.ravel(); j = j.ravel()
            f = np.stack([i * 3 + j, i * 3 + (j + 1) % 3, i * 3 + 3 + (j + 1) % 3, i * 3 + 3 + j], 1)
            u = np.stack([np.stack([(j + e) / 3, (i + g) * .2], 1) for e, g in ((0, 0), (1, 0), (1, 1), (0, 1))], 1).reshape(-1, 2)
            buf.add(X, (f.ravel()[None] + (np.arange(m) * len(T))[:, None]).ravel(), np.full(m * len(f), 4), np.tile(u, (m, 1)), 0, (.8, .8, .75, 0), True, 1)

# ---- skeleton ---------------------------------------------------------------
def wander(rng, p, d, L, n, bend, pull, amp):
    """A gnarled limb polyline with a slowly turning direction."""
    P = [np.array(p, float)]; d = unit(np.array(d, float)); w = np.zeros(3)
    for i in range(n):
        w = w * .72 + rng.normal(0, amp, 3); d = unit(d + w * .35 + np.array(pull) * bend / n); P.append(P[-1] + d * L / n)
    return np.array(P)
class Skeleton:
    def __init__(s): s.P = []; s.par = []
    def node(s, p, par): s.P.append(np.asarray(p, float)); s.par.append(par); return len(s.P) - 1
    def chain(s, pts, par):
        ids = []
        for p in pts: par = s.node(p, par); ids.append(par)
        return ids
def colonise(sk, A, rng, step=.30, kill=.55, reach=2.6, iters=90, up=.05, jitter=.16, floor=None):
    """Space colonisation from the scaffold towards leaf-group attractors."""
    P = np.array(sk.P); D = np.linalg.norm(A[:, None] - P[None], axis=2); who = D.argmin(1); near = D[np.arange(len(A)), who]
    alive = near > kill; kids = {}
    for it in range(iters):
        idx = np.flatnonzero(alive & (near < reach * (3 if it < 12 else 1.2)))
        if not len(idx): break
        new = []
        for w in np.unique(who[idx]):
            if kids.get(w, 0) >= 3: continue
            par = sk.par[w]; back = unit(sk.P[w] - sk.P[par]) if par >= 0 else UP
            d = unit(unit(unit(A[idx[who[idx] == w]] - sk.P[w]).sum(0)) + .42 * back + rng.normal(0, jitter, 3) + [0, 0, up])
            q = sk.P[w] + d * step * rng.uniform(.8, 1.2)
            if floor is not None and not floor(q): kids[w] = 3; continue
            kids[w] = kids.get(w, 0) + 1; new.append((q, int(w)))
        if not new:
            if it > 14: break
            continue
        base = len(sk.P)
        for q, w in new: sk.node(q, w)
        Q = np.array([q for q, _ in new]); D = np.linalg.norm(A[:, None] - Q[None], axis=2); i = D.argmin(1); q = D[np.arange(len(A)), i]
        m = q < near; near[m] = q[m]; who[m] = i[m] + base; alive &= near > kill
def radii(sk, trunk_r, at, tip=.007):
    """Pipe-model radii with the exponent solved to give the scheduled bole."""
    n = len(sk.P); kids = [[] for _ in range(n)]
    for i, p in enumerate(sk.par):
        if p >= 0: kids[p].append(i)
    def run(e):
        r = np.zeros(n)
        for i in range(n - 1, -1, -1): r[i] = tip**e if not kids[i] else sum(r[k] for k in kids[i]) + (tip * .35)**e
        return r**(1 / e)
    lo, hi = 1.2, 4.
    for _ in range(26):
        e = (lo + hi) / 2
        if run(e)[at] > trunk_r: lo = e
        else: hi = e
    return run((lo + hi) / 2), kids
def chains(r, kids):
    out = []; todo = [(0, -1)]
    while todo:
        s, par = todo.pop(); c = [par, s] if par >= 0 else [s]; i = s
        while kids[i]:
            o = sorted(kids[i], key=lambda k: -r[k]); todo += [(k, i) for k in o[1:]]; i = o[0]; c.append(i)
        out.append((c, par >= 0))
    return out
def catmull(P, k):
    P = np.asarray(P, float)
    if k < 2 or len(P) < 3: return P, None
    E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); t = np.linspace(0, len(P) - 1, (len(P) - 1) * k + 1)
    i = np.minimum(t.astype(int), len(P) - 2); f = (t - i)[:, None]; a, b, c, d = E[i], E[i + 1], E[i + 2], E[i + 3]
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f**2 + (3 * b - a - 3 * c + d) * f**3), t
def crown_points(rng, r, z0, z1, n, lobes, lean=(0, 0), flat=.8, clip=None, gap=.55):
    """Attractors gathered in unequal overlapping leaf groups, with sky left between them."""
    zc = (z0 + z1) / 2; hz = (z1 - z0) / 2; C0 = []
    for i in range(lobes):
        q = 1 - 1.80 * (i + .5) / lobes; a = i * 2.399963 + rng.uniform(-.45, .45); s = math.sqrt(max(0, 1 - q * q)); rho = rng.uniform(.56, .74)
        C0.append([math.cos(a) * s * rho, math.sin(a) * s * rho, q * rho * flat + .04, rng.uniform(.29, .45)])
    C0 = np.array(C0); P = rng.uniform(-1, 1, (n * 24, 3)); d = np.linalg.norm((P[:, None] - C0[None, :, :3]) * [1, 1, 1.3], axis=2) / C0[None, :, 3]
    ph = np.arctan2(P[:, 1], P[:, 0]); k0, k1 = rng.uniform(0, 6.28, 2); env = 1 - .07 * (1 + np.sin(3 * ph + k0)) - .035 * (1 + np.sin(5 * ph + k1))
    rr = np.hypot(P[:, 0], P[:, 1]) / env
    ok = (d.min(1) < 1) & (rr < 1) & (rr**2.6 + np.abs(P[:, 2])**2.6 < 1) & (np.linalg.norm(P, axis=1) > gap * rng.uniform(.6, 1.15, len(P)))
    P = P[ok] * [r, r, hz] + [lean[0], lean[1], zc]
    if clip is not None: P = P[clip(P)]
    return P[:n]
def bark_tint(rng, mossy, flare):
    ph = rng.uniform(0, 6.28)
    def f(v):
        n = np.sin(v[:, 0] * 5.1 + ph) * np.sin(v[:, 1] * 4.7 + 1.3 * ph) * np.sin(v[:, 2] * 2.9 + ph)
        m = np.clip(mossy * (np.exp(-np.maximum(v[:, 2], 0) / flare) * 1.25 + .38 * n - .18), 0, .9); s = .93 + .10 * n
        return np.clip(np.stack([s * .95, s * .95, s * .93, m], 1), 0, 1)
    return f
def skin(buf, sk, r, kids, sp, lod, rng, flare, flutes, mossy, minr):
    tint = bark_tint(rng, mossy, max(flare, .3)); allP = np.array(sk.P); oak = sp == 'oak'; ph = rng.uniform(0, 6.28, 6)
    for c, attached in chains(r, kids):
        rr = r[c].copy(); P = allP[c]; trunk = not attached
        if attached: rr[0] = min(rr[0] * .82, rr[1] * 1.55)
        if rr[min(1, len(rr) - 1)] < minr: continue
        if lod: q = max(2, int((rr >= minr).sum())); P = P[:q]; rr = rr[:q]
        if len(P) < 2: continue
        big = rr.max()
        if lod == 0:
            sides = (56 if oak else 36 if big > .1 else 14) if trunk else 14 if big > .14 else 9 if big > .06 else 6 if big > .022 else 4
            k = 4 if trunk else 3 if big > .06 else 2 if big > .022 else 1
        elif lod == 1: sides = 14 if trunk else 7 if big > .08 else 4; k = 2 if big > .08 else 1
        else: sides = 7 if trunk else 4; k = 1
        Q, t = catmull(P, k); R = rr if t is None else np.interp(t, np.arange(len(rr)), rr); shp = None
        if trunk:
            z = Q[:, 2][:, None]; amp = np.exp(-np.maximum(z, 0) / (.32 * flare + .12))
            def shp(L, th):
                a = th[None] + .13 * np.sin(z * 1.7 + ph[1]); lobe = (.5 + .5 * np.cos(flutes * a + ph[0] + .7 * np.sin(a + ph[2])))**1.5
                s = 1 + amp * flare * (.22 + 1.15 * lobe) + (.045 if oak else .09) * np.cos(flutes * a + ph[0] + z * .5) + .035 * np.cos(2 * a + ph[3] + z * 1.1)
                if lod == 0 and oak: s = s + .034 * np.abs(np.sin(11 * a + 1.3 * np.sin(z * 2.3 + ph[4]) + ph[5])) + .02 * np.sin(z * 7 + 4 * a) * np.sin(9 * a)
                return s
        tube(buf, Q, R, sides, 0, .9, tint, shp, tag=1)
def surface_roots(buf, rng, r0, n, lod, reach, mossy):
    if lod == 2: return
    tint = bark_tint(rng, mossy, .8)
    for i in range(n):
        a = i * 2 * math.pi / n + rng.uniform(-.3, .3); L = reach * rng.uniform(.65, 1.15); d = np.array([math.cos(a), math.sin(a)])
        t = np.linspace(0, 1, 9); s = rng.uniform(-.35, .35) * L * t**2; off = r0 * .55 + t * L
        h = r0 * .78 * np.exp(-t * 4.2) + .02 - .30 * t**1.7 + .025 * np.sin(t * 11 + a)
        tube(buf, np.stack([d[0] * off - d[1] * s, d[1] * off + d[0] * s, h], 1), r0 * (.31 * np.exp(-1.9 * t) + .03), 10 if lod == 0 else 5, 0, .9, tint, tag=1)
def snag(buf, rng, p, d, L, r, lod):
    """A torn oak limb: tapering bark sleeve and long, exposed splinters."""
    P = wander(rng, p, d, L * .72, 4, .1, (0, 0, 1), .05); tube(buf, P, np.linspace(r * 1.25, r * .84, 5), 14 if lod == 0 else 7, 0, .9, (.9, .9, .9, .15), tag=1)
    if lod == 2: return
    D = unit(P[-1] - P[-2]); a = unit(np.cross(D, UP)); b = np.cross(D, a)
    for i in range(13 if lod == 0 else 5):
        g = i * 2.4; s = P[-1] + (a * math.cos(g) + b * math.sin(g)) * r * .72 * math.sqrt((i + .5) / 13); ln = L * rng.uniform(.12, .40) * (1.2 - .5 * math.cos(g))
        e = s + D * ln + rng.normal(0, .02, 3); w = r * rng.uniform(.20, .38); k = rng.uniform(.75, 1)
        tube(buf, [s - D * .12, s + D * ln * .4, e], [w, w * .7, .004], 5, 2, .5, (.95 * k, .93 * k, .9 * k, 0), tag=1)
def hull2(P):
    P = sorted(set(map(tuple, np.round(P, 4))))
    def half(P):
        o = []
        for p in P:
            while len(o) > 1 and (o[-1][0] - o[-2][0]) * (p[1] - o[-2][1]) - (o[-1][1] - o[-2][1]) * (p[0] - o[-2][0]) <= 0: o.pop()
            o.append(p)
        return o
    a = half(P); b = half(P[::-1]); return np.array(a[:-1] + b[:-1])

# ---- species recipes --------------------------------------------------------
def tree(kind, seed, h, r, db, under, n_att=1900, lobes=19, fork=None, limbs=5, lean=(0, 0), sweep=.22, clip=None, broken=None, leaves=17, flare=None, arm=None, gap=.42, roots=True, spur=None):
    """Broadleaf at nominal schedule dimensions. Returns {lod: Buf} and measurements."""
    rng = np.random.default_rng(seed); oak = kind == 'oak'; sk = Skeleton(); f = min(fork or under * (.72 if oak else .80), h * .5)
    t = np.linspace(0, 1, 10)[1:]; ang = rng.uniform(0, 6.28); bend = sweep * np.sin(t * math.pi * 1.25)
    tl = np.stack([bend * math.cos(ang) + lean[0] * .35 * t**2, bend * math.sin(ang) + lean[1] * .35 * t**2, f * t], 1)
    sk.node([0, 0, -.45], -1); sk.node([0, 0, 0], 0); ids = sk.chain(tl, 1); top = ids[-1]; keep_z = under + .42
    A = crown_points(rng, r - .42, under + .35, h - .22, n_att, lobes, lean, clip=clip, gap=gap)
    def limb(s, a, rho, z1, el, m=9, amp=.10):
        """Sinuous limb: leaves the bole outward, then lifts into its own leaf group."""
        p0 = sk.P[s]; p3 = np.array([lean[0] + math.cos(a) * r * rho, lean[1] + math.sin(a) * r * rho, z1]); L = np.linalg.norm(p3 - p0); g = a + rng.uniform(-.35, .35)
        p1 = p0 + np.array([math.cos(g) * math.cos(el), math.sin(g) * math.cos(el), math.sin(el)]) * L * .42; p2 = p3 - np.array([math.cos(a) * .45, math.sin(a) * .45, .55 if el < 1 else .8]) * L * .33
        t = np.linspace(0, 1, m + 1)[1:, None]; ph = rng.uniform(0, 6.28, 3); w = np.sin(t * [7.5, 6.3, 8.6] + ph) * np.sin(t * math.pi) * amp * L * .55
        return sk.chain((1 - t)**3 * p0 + 3 * t * (1 - t)**2 * p1 + 3 * t * t * (1 - t) * p2 + t**3 * p3 + w, s)
    for i in range(limbs):   # scaffold limbs at staggered heights
        a = i * 2 * math.pi / limbs + rng.uniform(-.38, .38); lo = i % 2; rho = rng.uniform(.50, .72) if lo else rng.uniform(.30, .5)
        if clip is not None and not clip(np.array([[math.cos(a) * r * .8, math.sin(a) * r * .8, h * .6]]))[0]: a += math.pi; rho *= .8
        limb(ids[-1 - (i % 3)], a, rho, under + (h - under) * (rng.uniform(.20, .38) if lo else rng.uniform(.45, .68)), rng.uniform(.45, .8) if lo else rng.uniform(.95, 1.25), amp=.13 if oak else .08)
    if arm is not None:   # the low oak arm above the lane, with foliage hung along it
        q = limb(ids[-2], arm[0], arm[1], under + 1.15, .42, 13, .15); Q = np.array(sk.P)[q[4:]]
        A = np.vstack([A, np.repeat(Q, 26, 0) + rng.normal(0, .55, (len(Q) * 26, 3)) + [0, 0, .25]]); A = A[(A[:, 2] > under + .35) & (np.hypot(A[:, 0], A[:, 1]) < r - .3)]
    sk.chain(wander(rng, sk.P[top], [rng.uniform(-.3, .3), rng.uniform(-.3, .3), 1], (h - f) * .62, 7, .2, (0, 0, 1), .13)[1:], top)
    sk.scaffold = len(sk.P); colonise(sk, A, rng, step=.29, kill=.44, floor=lambda q: q[2] > keep_z - .12 and (clip is None or clip(q[None])[0]), up=.03 if oak else .06, jitter=.2 if oak else .13)
    n = len(sk.P); live = np.zeros(n, bool); has = np.zeros(n, bool)   # drop leafless whips
    for q in sk.par:
        if q >= 0: has[q] = True
    nsc = sk.scaffold
    for i in range(n - 1, -1, -1):
        if (not has[i] and i >= nsc) or i <= top: live[i] = True
        if live[i] and sk.par[i] >= 0: live[sk.par[i]] = True
    mp = np.cumsum(live) - 1; sk.par = [int(mp[q]) if q >= 0 else -1 for q, k in zip(sk.par, live) if k]; sk.P = [q for q, k in zip(sk.P, live) if k]
    R, kids = radii(sk, db * .5, ids[2]); P = np.array(sk.P); R[:4] = R[4]; par = np.array(sk.par)
    tips = np.flatnonzero((R < (.024 if oak else .021)) & (P[:, 2] > under + .22)); D = unit(P[tips] - P[np.maximum(par[tips], 0)])
    out = unit((P[tips] - [lean[0], lean[1], under + (h - under) * .35]) / [r, r, h - under]); D = unit(D * .7 + out * .6 + rng.normal(0, .22, (len(tips), 3)))
    def env(v): return (v[:, 2] > under + .02) & (v[:, 2] < h) & (np.hypot(v[:, 0] - lean[0], v[:, 1] - lean[1]) < r) & (True if clip is None else clip(v))
    res = {}; fl = flare if flare is not None else (.62 if oak else .38)
    for l in (0, 1, 2):
        b = Buf(); skin(b, sk, R, kids, kind, l, np.random.default_rng(seed + 100), fl, 5 if oak else 4, .55 if oak else .3, (0, .021, .075)[l])
        if roots: surface_roots(b, np.random.default_rng(seed + 200), db * .5, 7 if oak else 5, l, 1.55 if oak else .95, .65 if oak else .4)
        if spur is not None:   # a dead, wind-broken limb end that leaves the crown well above low_agl
            e = np.array([math.cos(spur), math.sin(spur)]); c = P[(P[:, 2] > under + .5) & (R > .03)]; q = c[np.argmin(np.abs(c[:, :2] @ e - r * .42) + .8 * np.abs(c[:, :2] @ [-e[1], e[0]]) + .3 * np.abs(c[:, 2] - under - 1.2))]
            snag(b, np.random.default_rng(seed + 7), q, [e[0] * .8, e[1] * .8, .38], 1.05, .042, l)
        if broken is not None: snag(b, np.random.default_rng(seed + 7), sk.P[ids[4]] + np.array([math.cos(broken), math.sin(broken), 0]) * db * .33, [math.cos(broken) * .75, math.sin(broken) * .75, .62], 1.0, .19, l)
        foliate(b, kind, l, P[tips], D, np.random.default_rng(seed + 300), leaves, .62 if oak else .56, env); res[l] = b
    return res, dict(kind=kind, h=h, r=r, db=db, under=under, lean=list(lean), nodes=len(P), sprays=len(tips))
def stool(seed, h, r, rods, stubs=5, leaves=17):
    """Multi-stem regrowth springing from an old cut base."""
    rng = np.random.default_rng(seed); tp = []; td = []; rods_ = []
    for i in range(rods):
        a = i * 2.39996 + rng.uniform(-.3, .3); u = math.sqrt((i + .6) / rods); H = h * rng.uniform(.70, .97) * (1 - .22 * u); out = r * u * rng.uniform(.50, .80)
        m = 11; t = np.linspace(0, 1, m)[:, None]; c = np.array([math.cos(a), math.sin(a)])
        off = c * .30 * u + t**1.35 * out * c + np.sin(t * [5, 6.1] + rng.uniform(0, 6, 2)) * .055 * t + t**2 * rng.normal(0, .06, 2)
        P = np.column_stack([off, -.12 + t[:, 0] * H]); rr = np.linspace(rng.uniform(.026, .052), .007, m); rods_.append((P, rr, 1))
        for j in range(3, m):
            for q in range(2 if j < m - 1 else 1):
                g = rng.uniform(0, 6.28); L = rng.uniform(.38, .78) * r * .5 * (1.15 - .5 * t[j, 0]); d = [math.cos(g) + c[0] * .5, math.sin(g) + c[1] * .5, rng.uniform(.15, .85)]
                Q = wander(rng, P[j], d, L, 4, .3, (0, 0, -.2), .12)
                if Q[:, 2].min() < .62: continue
                rods_.append((Q, np.linspace(rr[j] * .55, .005, 5), 0))
                for k in (2, 3, 4): tp.append(Q[k]); td.append(Q[k] - Q[k - 1] + rng.normal(0, .3 * L / 4, 3))
        tp.append(P[-1]); td.append(UP + rng.normal(0, .3, 3))
    tp = np.array(tp); td = unit(np.array(td)); res = {}
    env = lambda v: (np.hypot(v[:, 0], v[:, 1]) < r) & (v[:, 2] < h) & (v[:, 2] > .5)
    for l in (0, 1, 2):
        b = Buf(); q = np.random.default_rng(seed + 5); tint = bark_tint(q, .75, .25)
        for P, rr, main in rods_:
            if (l == 2 and not main) or (l == 1 and not main and rr[0] < .014): continue
            Q, t = catmull(P, 2 if l == 0 and main else 1); R = rr if t is None else np.interp(t, np.arange(len(rr)), rr)
            if l == 2: Q = Q[::3]; R = R[::3]
            tube(b, Q, R, (9 if main else 4) if l == 0 else (5 if main else 3) if l == 1 else 3, 0, .9, tint, tag=1)
        tube(b, [[0, 0, -.3], [0, 0, 0], [.02, 0, .10], [.01, .02, .19], [0, 0, .24]], [.40, .36, .30, .23, .08], 9 if l else 20, 0, .9, bark_tint(q, 1.1, .5),
             lambda L, th: 1 + .20 * np.cos(4 * th + seed) + .11 * np.cos(7 * th + 2 * seed + L[:, None] * 9), tag=1)
        for i in range(0 if l == 2 else stubs):   # old billhook cuts with pale faces
            g = i * 2.1 + .4; c = np.array([math.cos(g), math.sin(g)]) * q.uniform(.16, .34); hh = q.uniform(.26, .46); rad = q.uniform(.032, .062)
            lo = np.array([*(c * 1.1), hh * .6]); top = np.array([*(c * 1.2), hh]); D = unit(top - lo)
            tube(b, [[*c, -.05], lo, top], [rad * 1.25, rad * 1.05, rad], 9, 0, .9, tint, cap=False, tag=1); tube(b, [top - D * .004, top + D * .006], [rad, rad * .97], 9, 2, .5, (1, .96, .88, 0), tag=1)
        foliate(b, 'stool', l, tp, td, np.random.default_rng(seed + 9), leaves, .46, env); res[l] = b
    return res, dict(kind='stool', h=h, r=r, db=.16, under=.5, lean=[0, 0], nodes=0, sprays=len(tp))
def fig(seed, h, r, db):
    """Low, spreading fig with thick smooth limbs and broad lobed leaves."""
    rng = np.random.default_rng(seed); sk = Skeleton(); sk.node([0, 0, -.35], -1); sk.node([0, 0, 0], 0); ids = sk.chain([[.03, .02, .22], [.05, -.03, .48], [.09, .02, .74]], 1)
    for i in range(5):
        a = i * 1.2566 + rng.uniform(-.3, .3); el = rng.uniform(.45, .95); s = ids[-1 - i % 2]
        sk.chain(wander(rng, sk.P[s], [math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)], r * .8, 7, .7, (0, 0, .7), .19)[1:], s)
    A = crown_points(rng, r - .2, 1.18, h - .15, 210, 11, gap=.42); colonise(sk, A, rng, .24, .42, 2., 50, .16, .16, lambda q: q[2] > 1.1)
    R, kids = radii(sk, db * .5, ids[0], .013); R[:2] = R[2]; P = np.array(sk.P); par = np.array(sk.par)
    tips = np.flatnonzero((R < .026) & (P[:, 2] > 1.2)); D = unit(P[tips] - P[par[tips]] + rng.normal(0, .08, (len(tips), 3)) + [0, 0, .04]); res = {}
    env = lambda v: (v[:, 2] > 1.06) & (v[:, 2] < h) & (np.hypot(v[:, 0], v[:, 1]) < r)
    for l in (0, 1, 2):
        b = Buf(); skin(b, sk, R, kids, 'fig', l, np.random.default_rng(seed + 1), .3, 3, .25, (0, .016, .04)[l])
        surface_roots(b, np.random.default_rng(seed + 3), db * .5, 4, l, .5, .3); foliate(b, 'fig', l, P[tips], D, np.random.default_rng(seed + 2), 9, .30, env); res[l] = b
    return res, dict(kind='fig', h=h, r=r, db=db, under=1.05, lean=[0, 0], nodes=len(P), sprays=len(tips))
