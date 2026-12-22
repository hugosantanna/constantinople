"""Meadow community prototypes, cottages' plinths and stoops. Slots of every community: 0 green blade, 1 straw, 2 stem, 3 herb leaf, 4 petal."""
from plants import *
def merge(parts):
    """parts: (Buf, x, y, yaw, scale, slot map)."""
    o = Buf()
    for b, x, y, a, k, mp in parts:
        c, s = math.cos(a)*k, math.sin(a)*k; R = np.array([[c, s, 0], [-s, c, 0], [0, 0, k]], np.float32)
        for q in b.v: o.v.append((q@R+np.array([x, y, 0], np.float32)).astype(np.float32))
        o.li += [q+o.n for q in b.li]; o.ls += b.ls; o.uv += b.uv; o.col += b.col; o.sm += b.sm; o.tag += b.tag; o.mi += [np.array([mp.get(int(i), int(i)) for i in q], np.int32) if len(q) < 8 else np.vectorize(lambda i: mp.get(int(i), int(i)))(q).astype(np.int32) for q in b.mi]; o.n += b.n
    return o
GR = {0: 0, 1: 1}; FB = {0: 2, 1: 3, 2: 4}; ST = {0: 2, 1: 1}
def spots(rng, n, R):
    """Uneven overlapping centres with one open bite, so that no community reads as a disc."""
    bite = rng.uniform(0, 6.28); P = []
    while len(P) < n:
        a = rng.uniform(0, 6.28); r = R*math.sqrt(rng.random()); p = np.array([math.cos(a)*r, math.sin(a)*r*.82])
        if math.cos(a-bite) > .55 and r > .45*R and rng.random() < .8: continue
        if P and min(np.hypot(*(p-q)) for q in P) < .30*R*math.sqrt(4/n): continue
        P.append(p)
    return P
def community(kind, seed, R, n, blades, bw, lod):
    rng = np.random.default_rng(seed); out = []; far = R > 1.2
    for i, (x, y) in enumerate(spots(rng, n, R)):
        sd = seed*100+i; e = 1-.42*(np.hypot(x, y)/R)**2; q = rng.random(); w = rng.uniform(.42, .80)*(1.35 if far else 1.); a = rng.normal(0, .5); tn = rng.uniform(.80, 1.12); m = max(10, int(blades*rng.uniform(.65, 1.3)))
        t = lambda H, dry, hd, ln, sc=1., bb=1.: out.append((tussock(sd, max(8, int(m*sc)), w, H*e*rng.uniform(.78, 1.), dry, lod, hd, ln, tn, bw*bb), x, y, a, 1., GR))
        f = lambda s, H, wd, L, bl, kk=1: out.append((forb(sd+50, s, H, wd, max(kk, lod), L, tn, bl), x, y, rng.uniform(0, 6.28), 1., FB))
        if kind == 'Green':
            if q < .74: t(.60, .12, 0 if q > .2 else 3, .62)
            elif q < .90: t(.40, .30, 3, .8, .8)
            else: f(9, .34, .26, .062, None)
        elif kind == 'Mixed':
            if q < .52: t(.54, .34, 4, .66)
            elif q < .72: t(.66, .70, 10, .5, .45)
            elif q < .88: f(9, .36, .28, .058, (.95, .90, .80) if q < .80 else None)
            else: out.append((stalks(sd, 5, .52, .20, lod), x, y, a, 1., ST))
        elif kind == 'Straw':
            if q < .48: t(.80, .82, 13, .42, .42, .9)
            elif q < .84: t(.46, .30, 0, .75, .9)
            elif q < .93: out.append((stalks(sd, 6, .74, .24, lod), x, y, a, 1., ST))
            else: f(7, .34, .22, .055, (1., .72, .10))
        elif kind == 'Herb':
            if q < .50: f(12, .25, .34, .050, [(.95, .90, .80), (.80, .42, .74), None, (1., .72, .10)][int(rng.integers(4))])
            elif q < .72: out.append((rosette(sd, 9, .26, lod, .6, tn), x, y, a, 1., {0: 2, 1: 3}))
            else: t(.30, .22, 1, .9, .8)
        else:   # Low: clover, thyme and fine turf
            if q < .58: out.append((mat_(sd, m*2, .13, w*.75, .38, lod, tn), x, y, a, 1., GR)); f(6, .10, .30, .034, (.95, .90, .80) if q < .2 else None)
            elif q < .80: t(.17, .5, 0, .95, .8)
            else: out.append((rosette(sd, 8, .17, lod, .4, tn), x, y, a, 1., {0: 2, 1: 3}))
    return merge(out)
def bush(seed, twigs, rad, H, lod):
    """Open wind-pruned sage and broom bush with dead twigs. Slots: 0 stem, 1 leaf."""
    rng = np.random.default_rng(seed); b = Buf(); m = {0: twigs, 1: twigs//2, 2: twigs//4}[lod]; k = {0: 15, 1: 9, 2: 5}[lod]; g = {0: 1., 1: 1.6, 2: 2.8}[lod]; lb = rng.uniform(.62, 1.05, 7)
    for i in range(m):
        a = i*2.39996+rng.uniform(-.4, .4); u = math.sqrt((i+.5)/m); q = lb[int(a*7/6.283) % 7]; R = rad*u*q; e = np.array([math.cos(a)*R, math.sin(a)*R*.9, H*(1-.60*u*u)*rng.uniform(.62, 1.)*(.7+.3*q)]); s = e*[.16, .16, 0]-[0, 0, .04]; mid = (s+e)*.5+[0, 0, .16*H]; t = np.linspace(0, 1, 4)[:, None]; P = (1-t)**2*s+2*t*(1-t)*mid+t*t*e
        if lod < 2 or i % 3 == 0: tube(b, P, np.linspace(.0085, .0018, 4)*(1 if lod == 0 else 1.4), 4 if lod == 0 else 3, 0, .3, (.62, .54, .46, 0))
        if rng.random() < .09: continue
        for j in range(k):
            t1 = .34+.66*(j+.5)/k; p = (1-t1)**2*s+2*t1*(1-t1)*mid+t1*t1*e+rng.normal(0, .022, 3); y = rng.uniform(0, 6.28); v, f, sz, uv = leaf('hornbeam', 1, rng.uniform(.034, .062)*g, .3, .25); tn = rng.uniform(.62, 1.)*(.45+.55*p[2]/H); b.add(v@frame(np.array([math.cos(y), math.sin(y), rng.uniform(.1, 1.1)]), UP+rng.normal(0, .45, 3)).T+p, f, sz, uv[f], 1, (.80*tn, .90*tn, .66*tn, .35*t1), False)
    return b
def block(b, lo, hi, tile, col, wob=0., seed=0, step=.45):
    """A closed box with metre UVs and a slightly uneven face, for plinths and doorstones."""
    rng = np.random.default_rng(seed); lo, hi = np.array(lo, float), np.array(hi, float)
    for ax in range(3):
        for sg in (0, 1):
            u, v = [(1, 2), (2, 0), (0, 1)][ax]; nu, nv = (max(1, int(round((hi[q]-lo[q])/step))) for q in (u, v)); I, J = np.meshgrid(np.arange(nu+1), np.arange(nv+1), indexing='ij'); X = np.zeros((I.size, 3)); X[:, ax] = (lo, hi)[sg][ax]; X[:, u] = lo[u]+(hi[u]-lo[u])*I.ravel()/nu; X[:, v] = lo[v]+(hi[v]-lo[v])*J.ravel()/nv; uv = X[:, [u, v]]/tile if ax != 0 else X[:, [1, 2]]/tile
            if ax == 1: uv = X[:, [0, 2]]/tile
            X += wob*np.column_stack([np.sin(X[:, 1]*5.1+X[:, 2]*3.3+seed), np.sin(X[:, 0]*4.7+X[:, 2]*4.1+seed), np.sin(X[:, 0]*3.9+X[:, 1]*4.3+seed)*(X[:, 2] > lo[2]+.01)]); i, j = np.meshgrid(np.arange(nu), np.arange(nv), indexing='ij'); i, j = i.ravel(), j.ravel(); n = nv+1; F = np.stack([i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1], 1); F = F if sg else F[:, ::-1]; b.add(X, F.ravel(), np.full(len(F), 4), uv[F.ravel()], 0, col, False)
    return b
