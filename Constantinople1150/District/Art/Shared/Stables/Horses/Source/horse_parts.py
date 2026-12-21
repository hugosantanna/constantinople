"""Hair, ears, eyes, tack, colour and pose for the imperial horses (numpy; BVH is passed in)."""
import numpy as np
import horse_field as hf
from horse_field import sstep, seg_dist, H3, to_head

def lin(*c):
    c = np.array(c, float)/255; return np.where(c <= .04045, c/12.92, ((c + .055)/1.055)**2.4)
def nrm(v):
    v = np.asarray(v, float); return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def mix(a, b, t):
    t = np.asarray(t)[..., None]; return a*(1 - t) + b*t

# ---------------------------------------------------------------- noise
_perm = np.random.default_rng(1150).permutation(4096)
def _hash(i, j, k, s=0): return _perm[(_perm[(_perm[(i + s*17) & 4095] + j) & 4095] + k) & 4095]/4095.
def vnoise(P, f, seed=0):
    q = np.asarray(P)*f + 100; i = np.floor(q).astype(int); t = q - i; t = t*t*(3 - 2*t); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (t[:, 0] if a else 1 - t[:, 0])*(t[:, 1] if b else 1 - t[:, 1])*(t[:, 2] if c else 1 - t[:, 2])
                r = r + w*_hash(i[:, 0] + a, i[:, 1] + b, i[:, 2] + c, seed)
    return r*2 - 1
def fbm(P, f, seed=0, o=3): return sum(vnoise(P, f*2.03**k, seed + k)/2**k for k in range(o))/1.6
def cells(P, f, seed=3):
    q = P*f + 100; i = np.floor(q).astype(int); d1 = np.full(len(P), 9.); cid = np.zeros(len(P))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                n = i + (a, b, c); h = [_hash(n[:, 0], n[:, 1], n[:, 2], seed + s) for s in (0, 5, 9)]
                d = np.linalg.norm(n + np.stack(h, 1)*.8 + .1 - q, axis=1)
                m = d < d1; d1 = np.where(m, d, d1); cid = np.where(m, h[0], cid)
    return d1, cid

# ---------------------------------------------------------------- level of detail: same parts, fewer strands and segments
MASTER = dict(ear=(24, 21), earhair=(70, 4), eye=(26, 40), lash=(34, 14, 4), mane=((300, 9), (420, 9), (110, 8)), forelock=(170, 9), tail=((110, 7), (240, 12), (110, 11)), tailw=1.,
              whisk=(22, 4), feather=(30, 5), strap=.007, ring=(36, 10), petal=4, hairw=1., bed=90, stitch_ends=True)
GAME = dict(ear=(13, 11), earhair=(24, 3), eye=(14, 24), lash=(16, 7, 3), mane=((104, 6), (142, 7), (30, 5)), forelock=(64, 6), tail=((46, 5), (92, 9), (34, 7)), tailw=1.55,
            whisk=(16, 3), feather=(11, 4), strap=.013, ring=(22, 6), petal=2, hairw=1.62, bed=36, stitch_ends=False)
LOD = dict(MASTER)

# ---------------------------------------------------------------- coat colour (linear RGB albedo, rest space)
def coat(P, N, kind):
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); x, y, z = Q.T
    _, s, h = to_head(Q); hd = sstep(.36, .60, (P[:, 1:] - hf.NO) @ hf.NA)*sstep(.92, 1.06, y)
    n1 = fbm(P, 5, 1); n2 = fbm(P, 22, 4)
    grain = .5*vnoise(P*np.array([1, 1, .35]), 130, 8) + .5*vnoise(P*np.array([1, .35, 1]), 160, 9)
    fore, hind = y > .3, y < -.3
    legf = sstep(.79, .54, z + .05*n1 + .02*n2)*fore*(1 - hd)
    legh = sstep(.76, .53, z + .05*n1 + .02*n2 - .22*np.clip(-.72 - y, -.1, .12))*hind
    leg = np.maximum(legf, legh)
    eye = np.linalg.norm(Q - hf.EYE_C, axis=1); gap, ec, *_ = hf.lid_gap(Q); eyed = sstep(.030, .004, gap)*sstep(-.012, .002, ec)*(eye < .07); rimd = np.exp(-(np.maximum(gap, 0)/.0042)**2)*(ec > 0)*(eye < .05)
    muz = sstep(.375, .47, s + .02*n2 - .25*np.clip(h, -.1, .1))*hd
    nd, _ = seg_dist(Q, hf.NOSIN); inn = sstep(.021, .012, nd - .004)*(y > 1.3)
    md, _ = seg_dist(Q, hf.MOUTH); mouth = np.exp(-(md/.0042)**2)
    rn, _ = seg_dist(Q, hf.NOSP); nrim = np.exp(-((rn - .0175)/.0055)**2)*(y > 1.3)
    up = np.clip(N[:, 2], -1, 1)
    top = sstep(-.05, .28, z - np.interp(y, hf.trunk.t, .5*(hf.trunk.H + hf.trunk.L)))*(1 - sstep(.42, .80, y))
    under = sstep(-.35, -.9, up)*(z > .8)
    flank = np.exp(-((y + .27)**2/.10**2 + (z - 1.08)**2/.11**2)) + np.exp(-((y - .40)**2/.06**2 + (z - .93)**2/.08**2))
    butt = sstep(-.70, -.84, y)*sstep(1.35, 1.1, z)*(z > .85)
    if kind == 'Bay':
        c = mix(lin(104, 50, 29), lin(122, 63, 34), sstep(-.5, .6, n1))
        c = mix(c, lin(60, 31, 23), np.clip(.70*top + .18*n2 + .12*n1, 0, .85))
        c = mix(c, lin(142, 84, 46), np.clip(.55*flank + .45*under + .35*butt + .1*n2, 0, .7))
        crest = sstep(.20, .0, np.interp(y, [.3, .4, .7, 1.0, 1.1], [1.52, 1.54, 1.695, 1.85, 1.87]) - z)*(y > .3)*(y < 1.12)
        c = mix(c, lin(58, 31, 24), .75*crest)
        c = mix(c, lin(98, 47, 28), .45*hd)
        c = c*(1 + .13*grain + .10*n2)[:, None]
        blk = mix(lin(33, 28, 28), lin(58, 49, 46), np.clip(.35 + .5*n2 + .3*n1, 0, 1))
        c = mix(c, blk, .95*leg)
        c = mix(c, mix(lin(64, 54, 51), lin(84, 71, 65), .5 + .5*n2), .93*muz)
        c = mix(c, lin(50, 34, 28), .72*eyed); c = mix(c, lin(24, 18, 17), .92*rimd)
        X = P[:, 0] + .004*n2; S = s - .118                 # forehead star with a short tail
        w = np.maximum(1 - (np.abs(X)/.021)**.85 - (np.abs(S)/.036)**1.1, 1 - (np.abs(X)/.0065) - (np.abs(S - .035)/.05)**2)
        star = sstep(-.05, .10, w + .16*n2 + .10*grain)*(h > .06)*hd
        c = mix(c, lin(226, 218, 206), star)
    else:
        d1, cid = cells(Q + .010*np.stack([fbm(P, 9, 20 + k, 2) for k in range(3)], 1), 23.)
        spot = sstep(.78, .08, d1 + .16*n2)*(.72 + .28*n1)
        zone = np.clip(.95 - .55*sstep(.45, .85, y) - .9*hd + .25*n1, 0, 1)*sstep(.62, .85, z)
        net = mix(lin(156, 151, 148), lin(122, 119, 121), np.clip(.5 + .9*n1, 0, 1))
        spc = mix(lin(176, 171, 166), lin(200, 194, 187), cid)
        plain = mix(lin(176, 170, 163), lin(142, 138, 136), np.clip(.35 + .7*n1 + .4*n2, 0, 1))
        c = mix(plain, mix(net, spc, spot), zone)
        c = mix(c, lin(196, 186, 172), np.clip(.55*under + .35*flank + .3*butt, 0, .6))
        c = mix(c, mix(lin(196, 189, 180), lin(160, 154, 149), np.clip(.35 + .6*n2, 0, 1)), .8*hd)
        c = c*(1 + .08*grain + .07*n2)[:, None]
        c = mix(c, mix(lin(72, 70, 72), lin(112, 109, 108), np.clip(.4 + .6*n2 + .2*n1, 0, 1)), .88*leg)
        c = mix(c, mix(lin(76, 72, 72), lin(112, 105, 102), .5 + .5*n2), .9*muz)
        c = mix(c, lin(84, 78, 76), .70*eyed); c = mix(c, lin(34, 30, 31), .92*rimd)
    rel = np.clip(hf.relief(P)/.012, -1, 1)
    # hair lies back and down; long narrow streaks follow it, steeper over the shoulder and along the neck
    th = np.radians(np.interp(y, [-.8, -.4, .1, .45, .75, 1.1], [-62, -48, -22, -55, -50, -28])); al_ = y*np.cos(th) - z*np.sin(th)*-1; ac = -y*np.sin(th) + z*np.cos(th)
    fl = np.stack([x*8, al_*8, ac*46], 1); streak_ = .6*vnoise(fl, 1., 61) + .4*vnoise(fl*2.1, 1., 62)
    c = c*(1 + (.30 + .12*hd)*rel + .085*streak_*(1 - .5*leg))[:, None]
    ridge, dip = np.clip(rel, 0, 1)*leg, np.clip(-rel, 0, 1)*leg      # tendon and bone highlights on the dark points
    c = mix(c, lin(96, 82, 75) if kind == 'Bay' else lin(168, 161, 156), .70*ridge); c = c*(1 - .35*dip)[:, None]
    if kind == 'Bay': c = c*np.array([.86, .93, 1.06])
    if kind == 'Grey': c = c*mix(np.array([.62, .60, .575]), np.array([.80, .775, .745]), hd)
    c = mix(c, lin(30, 22, 21), .9*inn); c = mix(c, lin(30, 23, 23), .85*mouth*(y > 1.3)); c = mix(c, lin(118, 104, 98) if kind == 'Bay' else lin(142, 134, 131), .20*nrim*(1 - inn))
    ch = np.linalg.norm((Q - np.array([hf.surf_x(.585, .61, True), .586, .608]))/np.array([1, .7, 1.5]), axis=1)
    c = mix(c, lin(92, 80, 68), .8*sstep(.016, .010, ch))
    b = hf.coronet(Q); hoof = sstep(-.001, .002, b)*(z < .1)  # horn
    ring = np.sin(b*520 + 2*n1)*.5 + .5
    streak = vnoise(np.c_[np.arctan2(P[:, 0] - np.sign(P[:, 0])*.15, y - np.where(fore, .68, -.75))*9, y*0, y*0], 1.6, 31)
    hc = mix(lin(104, 86, 67), lin(68, 57, 48), np.clip(.45 + .35*streak + .15*ring + .2*n2, 0, 1))
    hc = mix(hc, lin(140, 120, 94), .55*np.exp(-((b - .004)/.004)**2)); hc = mix(hc, lin(82, 71, 58), .7*(up < -.6))
    return np.clip(mix(c, hc, hoof), .002, .95), hoof

# ---------------------------------------------------------------- pose (rest -> natural stance)
POSES = {'Bay':  dict(fr=-.115, fl=.015, hr=.205, hl=0., yaw=6., pitch=0., k=1.0, tail=-.02),
         'Grey': dict(fr=.02, fl=-.105, hr=-.005, hl=.185, yaw=-5., pitch=-3.5, k=.99, tail=.025)}
def pose(P, kind, legs=True, tail=False):
    p = POSES[kind]; P = np.array(P, float); x, y, z = P.T.copy()
    if legs:
        R = sstep(-.06, .06, x)
        w = 1 - np.clip((z - .115)/.86, 0, 1); w = w*(1 + .35*(1 - w)*w)
        F = sstep(.28, .44, y); H = 1 - sstep(-.46, -.30, y)
        P[:, 1] += w*(F*(p['fl']*(1 - R) + p['fr']*R) + H*(p['hl']*(1 - R) + p['hr']*R))
    if tail:
        P[:, 0] += p['tail']*sstep(1.25, .3, z)*(1 + .4*np.sin(z*6))
    else:
        t = (P[:, 1:] - hf.NO) @ hf.NA; w = sstep(.02, .50, t)*(z > .9)
        a = np.radians(p['pitch'])*w; q = P[:, 1:] - hf.NO
        P[:, 1] = hf.NO[0] + np.cos(a)*q[:, 0] - np.sin(a)*q[:, 1]; P[:, 2] = hf.NO[1] + np.sin(a)*q[:, 0] + np.cos(a)*q[:, 1]
        a = np.radians(p['yaw'])*w; X = P[:, 0].copy(); Y = P[:, 1] - .62
        P[:, 0] = np.cos(a)*X - np.sin(a)*Y; P[:, 1] = .62 + np.sin(a)*X + np.cos(a)*Y
    return P*p['k']

# ---------------------------------------------------------------- strands
class Soup:
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def add(s, V, F, C):
        V = np.asarray(V, float).reshape(-1, 3); s.V.append(V)
        s.F += [tuple(int(i) + s.n for i in f) for f in F]
        C = np.asarray(C, float); s.C.append(np.broadcast_to(C, V.shape) if C.ndim == 1 else C.reshape(-1, 3)); s.n += len(V)
    def out(s): return np.concatenate(s.V), s.F, np.concatenate(s.C)

def locks(S, path, side, width, thick, col, taper=None):
    """path (L,N,3), side (L,3), width/thick (L,), col (L,N,3): closed three-sided tapered locks"""
    L, N, _ = path.shape; v = np.linspace(0, 1, N)
    T = nrm(np.gradient(path, axis=1)); W = nrm(side[:, None] - T*np.sum(side[:, None]*T, -1, keepdims=True)); B = np.cross(T, W)
    tp = np.interp(v, [0, .12, .45, .75, 1], [.55, .95, 1, .72, .05]) if taper is None else taper(v)
    w = (width[:, None]*tp)[..., None]; t = (thick[:, None]*tp**.7)[..., None]
    sec = np.stack([path + W*w - B*t*.35, path + B*t, path - W*w - B*t*.35], 2)
    c = np.repeat(col[:, :, None], 3, 2)*np.array([.93, 1.08, .93])[None, None, :, None]
    base = np.arange(L)[:, None]*N*3; i = np.arange(N - 1)[None]*3; F = []
    for k in range(3):
        a = base + i + k; b = base + i + (k + 1) % 3; F.append(np.stack([a, b, b + 3, a + 3], -1).reshape(-1, 4))
    e = np.arange(L)*N*3; o = e + (N - 1)*3
    S.add(sec, np.concatenate(F).tolist() + np.stack([e + 2, e + 1, e], 1).tolist() + np.stack([o, o + 1, o + 2], 1).tolist(), c)

HAIR = {'Bay': dict(root=lin(24, 20, 20), mid=lin(34, 29, 28), tip=lin(62, 48, 40)),
        'Grey': dict(root=lin(94, 91, 93), mid=lin(114, 111, 111), tip=lin(156, 151, 145))}

def hair_col(kind, L, N, rng, tail=False):
    h = HAIR[kind]; v = np.linspace(0, 1, N)[None].repeat(L, 0)
    if tail and kind == 'Grey': c = mix(mix(lin(74, 71, 73), lin(140, 135, 130), sstep(.12, .5, v)), lin(206, 194, 174), sstep(.45, .95, v))
    else: c = mix(mix(h['root'], h['mid'], sstep(0, .4, v)), h['tip'], sstep(.5, 1, v)*.8)
    return np.clip(c*(1 + .28*rng.uniform(-1, 1, (L, 1, 1)) + .34*np.maximum(rng.normal(0, 1, (L, 1, 1)) - .6, 0)*np.array([1.5, 1.0, .75]) + .06*rng.uniform(-1, 1, (L, N, 1))), .003, .9)

def mane(kind, topz, near, sd):
    """three overlapping layers combed over one side: broad under-locks, finer top locks, a few flyaways"""
    S = Soup(); side = -1 if kind == 'Bay' else 1; w_ = LOD['hairw']
    N1 = lambda y, f, s: vnoise(np.c_[y, 0*y, 0*y], f, s)    # coherent waves, so neighbours move together
    yy = np.linspace(.30, 1.14, 120); zz = np.array([topz(0, q) for q in yy])
    # solid hair bed under the locks, so no daylight shows through the crest from the far side
    ny = LOD['bed']; yb = np.linspace(.345, 1.106, ny); sec = [(-.019, -.004), (-.0145, .0045), (-.007, .0105), (.002, .0125), (.012, .0100), (.024, .0055), (.038, .0025), (.052, -.003)]; m_ = len(sec)
    V = np.empty((ny, m_, 3)); fade = np.interp(yb, [.345, .42, 1.08, 1.106], [.15, 1, 1, .5])
    for i, y in enumerate(yb):
        z = np.interp(y, yy, zz)
        for j, (a, h) in enumerate(sec):
            a = a*(.55 + .45*fade[i]); p, m = near([a*side, y, z + .02]); p, m = near([a*side, y, z + .004 - 9*a*a - .25*abs(a)]); V[i, j] = p + m*(h*(fade[i] if h > 0 else 1) + (.0018*N1(np.array([y]), 60, 80 + j)[0] if 0 < j < m_ - 1 else 0))
    F = [(i*m_ + j, i*m_ + j + 1, (i+1)*m_ + j + 1, (i+1)*m_ + j) for i in range(ny - 1) for j in range(m_ - 1)]
    a, b, c_, _d = F[len(F)//2]; W = V.reshape(-1, 3); up = np.cross(W[b] - W[a], W[c_] - W[a])[2]
    S.add(V, F if up > 0 else [f[::-1] for f in F], HAIR[kind]['root']*(1 + .35*vnoise(W*np.array([1, 60, 4]), 3., 90))[:, None])
    for layer, ((n, N), wd, hgt, Lk) in enumerate(zip(LOD['mane'], ((.0060, .0105), (.0028, .0060), (.0009, .0017)), ((.0010, .0040), (.0045, .0115), (.0090, .0220)), (.92, 1.0, 1.06))):
        rng = np.random.default_rng(sd*10 + layer); y0 = .338 + (1.108 - .338)*(np.arange(n) + rng.uniform(0, 1, n))/n
        sg = np.where((layer == 1) & (rng.uniform(0, 1, n) < .30), -side, side)      # a few short locks escape to the other side
        x0 = sg*(-.011 + .024*rng.uniform(0, 1, n))          # roots across the crest
        L = np.interp(y0, [.338, .42, .56, .80, 1.0, 1.108], [.045, .085, .128, .150, .140, .105])*Lk*(1 + .10*N1(y0, 9, 70) + .10*N1(y0, 31, 71) + rng.uniform(-.24, .10, n))*np.where(sg == side, 1, rng.uniform(.26, .60, n))
        lean = .34 + .26*N1(y0, 7, 72) + .18*N1(y0, 24, 73) + rng.normal(0, .07 + .10*(layer == 2), n); curl = .5*N1(y0, 15, 74) + rng.normal(0, .16, n)
        lay = rng.uniform(*hgt, n); arch = np.where(sg == side, 1, .55)*(.010 + .005*N1(y0, 12, 75) + rng.uniform(-.004, .005, n))*np.interp(y0, [.338, .45, 1.05, 1.108], [.35, 1, 1, .6]); tipl = np.abs(rng.normal(0, .0035 + .010*(layer == 2), n))
        v = np.linspace(0, 1, N); P = np.empty((n, N, 3)); K = 14
        for i in range(n):
            p, m = near([x0[i], y0[i], np.interp(y0[i], yy, zz) + .004]); path = [p - m*.004]; ds = L[i]/K; Xs = np.array([sg[i], 0, 0])
            for k in range(1, K + 1):
                t = k/K; g = np.array([0, 0, -1.]) - m*(-m[2]); d = g*min(1., .25 + 2.2*max(0, p[0]*sg[i])/.05) + Xs*max(.15, 1 - 16*max(0, p[0]*sg[i])); d = d - m*(d @ m); d = nrm(d)
                back = nrm(np.array([0, -.74, -.67])); back = back - m*(back @ m); a = lean[i] + curl[i]*(t - .4)
                q = p + nrm(d*np.cos(a) + back*np.sin(a))*ds; p, m = near(q)
                path.append(p + m*(lay[i] + arch[i]*np.sin(np.pi*min(1, t/.62 + .06))*(t < .6) + tipl[i]*t**3))
            path = np.array(path)
            for _ in range(3 + 6*(layer == 2)): path[1:-1] = .5*path[1:-1] + .25*(path[:-2] + path[2:]); u = np.linspace(0, 1, K + 1)
            P[i] = np.stack([np.interp(v, u, path[:, c]) for c in range(3)], 1)
        T = nrm(np.stack([0*y0, -np.ones(n)*.8, -np.ones(n)*.6], 1)); lw = rng.uniform(*wd, n)*(w_ if layer < 2 else 1.1)
        c = hair_col(kind, n, N, rng)*(1 + .16*N1(y0, 20, 76))[:, None, None]*(.80, 1.06, 1.15)[layer]
        locks(S, P, T, lw, np.interp(lw, [.001, .010], [.0006, .0020]), np.clip(c, .003, .9))
    return S.out()

def forelock(kind, near, topz, sd):
    rng = np.random.default_rng(sd + 5); S = Soup(); n, N = LOD['forelock']
    y_ = np.linspace(1.150, 1.42, 200); hi = np.c_[y_, np.array([topz(0, q) for q in y_])]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(hi, axis=0), axis=1))]
    a = rng.uniform(-1, 1, n); s0 = rng.uniform(.0, .050, n); L = (.190 - .050*np.abs(a))*(1 + rng.uniform(-.36, .10, n))
    v = np.linspace(0, 1, N); P = np.empty((n, N, 3)); lift = rng.uniform(.002, .010, n); wob = rng.normal(0, .006, n)
    drift = .010 if kind == 'Bay' else -.012
    for k in range(N):
        s = s0 + L*v[k]; x = a*(.024 + .055*v[k]**.8) + drift*v[k] + wob*np.sin(v[k]*3)
        q = np.stack([x, np.interp(s, arc, hi[:, 0]) + .02, np.interp(s, arc, hi[:, 1]) + .02], 1)
        for i in range(n):
            p, nn = near(q[i]); P[i, k] = p + nn*(-.003 if k == 0 else (.0025 + lift[i]*np.sin(np.pi*min(v[k] + .12, 1))*.9 + .002*v[k]))
    locks(S, P, np.tile([1., 0, 0], (n, 1)), rng.uniform(.0020, .0046, n)*LOD['hairw'], rng.uniform(.0010, .0018, n), hair_col(kind, n, N, rng))
    return S.out()

DOCK = np.array([(-.715, 1.462), (-.77, 1.462), (-.825, 1.440), (-.868, 1.395), (-.898, 1.32), (-.912, 1.23), (-.918, 1.13)])
def tail(kind, sd):
    rng = np.random.default_rng(sd + 9); S = Soup(); X = np.array([1., 0, 0])
    u = np.linspace(0, 1, 7); D = lambda t: np.stack([0*t, hf.pchip(u, DOCK[:, 0], t), hf.pchip(u, DOCK[:, 1], t)], 1)
    rad = lambda t: np.interp(t, [0, .2, .6, 1], [.030, .031, .022, .012])
    def frame(t):
        T = nrm(D(np.minimum(t + .02, 1.02)) - D(t - .02)); B = np.stack([0*t, T[:, 2], -T[:, 1]], 1)   # B points up/back, away from the body
        return T, B
    t = np.linspace(0, 1, 16); c = D(t); T, B = frame(t); ang = np.linspace(0, 2*np.pi, 12, endpoint=False)
    V = c[:, None] + rad(t)[:, None, None]*(np.cos(ang)[None, :, None]*X + np.sin(ang)[None, :, None]*B[:, None])
    F = [(i*12 + j, i*12 + (j+1) % 12, (i+1)*12 + (j+1) % 12, (i+1)*12 + j) for i in range(15) for j in range(12)] + [tuple(range(15*12, 16*12)), tuple(range(11, -1, -1))]
    S.add(V, F, HAIR[kind]['root'])
    zc = np.array([.10, .3, .5, .7, .9, 1.1, 1.25, 1.36, 1.46]); cy = np.array([-.965, -.955, -.945, -.94, -.938, -.940, -.930, -.888, -.80])
    hy = np.array([.030, .058, .078, .090, .092, .080, .062, .045, .035]); hx = np.array([.024, .046, .060, .068, .070, .062, .052, .044, .036])
    def group(n, N, wr, inner, zr):
        r = np.sqrt(rng.uniform(0, 1, n))*inner; th = rng.uniform(0, 2*np.pi, n); a, b = r*np.cos(th), r*np.sin(th)   # b<0 : rearward
        t0 = np.clip(rng.beta(1.0, 1.25, n), .03, 1); T0, B0 = frame(t0)
        root = D(t0) + rad(t0)[:, None]*.8*(a[:, None]*X - b[:, None]*B0)
        ze = rng.uniform(*zr, n) + .10*r**2; v = np.linspace(0, 1, N); P = np.empty((n, N, 3))
        ph = rng.uniform(0, 6.28, (n, 2)); am = rng.uniform(.002, .009, (n, 2)); fq = rng.uniform(4, 9, (n, 2))
        for k in range(N):
            z = root[:, 2] + (ze - root[:, 2])*(v[k]**1.12)
            env = np.stack([a*np.interp(z, zc, hx) + am[:, 0]*np.sin(z*fq[:, 0] + ph[:, 0])*v[k],
                            np.interp(z, zc, cy) + b*np.interp(z, zc, hy) + am[:, 1]*np.sin(z*fq[:, 1] + ph[:, 1])*v[k], z], 1)
            w = sstep(0, .26, v[k]); P[:, k] = root*(1 - w) + env*w
        P[:, 1] = P[:, 1]*.6 + (root + T0*np.linalg.norm(P[:, 1] - root, axis=1, keepdims=True))*.4
        locks(S, P, np.stack([-np.sin(th), np.cos(th), 0*th], 1), rng.uniform(*wr, n), rng.uniform(.0022, .0036, n), hair_col(kind, n, N, rng, True))
    (n, N), T1, T2 = LOD['tail']; tw = LOD['tailw']; t0 = rng.uniform(-.02, .62, n); ph = rng.uniform(-.25, np.pi + .25, n); L = rng.uniform(.55, .95, n); v = np.linspace(0, 1, N); P = np.empty((n, N, 3))
    for k in range(N):                                      # short hair lying along the dock
        tk = t0 + L*v[k]; q = D(np.minimum(tk, 1)); T, Bk = frame(np.minimum(tk, .98)); r_ = rad(np.minimum(tk, 1))*(.93 if k == 0 else 1.08 + .9*v[k]) + (.020*v[k]**2)
        P[:, k] = q + r_[:, None]*(np.cos(ph)[:, None]*X + np.sin(ph)[:, None]*Bk); P[:, k, 2] -= np.maximum(tk - 1, 0)*.42; P[:, k, 1] -= .01*v[k]
    locks(S, P, np.stack([-np.sin(ph), 0*ph, np.cos(ph)], 1) + 1e-4, rng.uniform(.0045, .0080, n)*tw, rng.uniform(.0016, .0026, n), hair_col(kind, n, N, rng))
    group(*T1, (.0046*tw, .0090*tw), 1.0, (.13, .42)); group(*T2, (.0022*tw, .0048*tw), 1.10, (.10, .55))
    return S.out()

# ---------------------------------------------------------------- ears
EAR_B = np.array([.055, 1.182, 1.868]); EAR_T = nrm([.14, .30, .95])
def ear(kind, sgn):
    S = Soup(); D = nrm([.52, .85, -.15]); D = nrm(D - EAR_T*(D @ EAR_T)); X = np.cross(EAR_T, D); X = X*np.sign(X[0])
    nu, nt = LOD['ear']; u = np.linspace(-.16, 1, nu); LEN = .148
    w = np.interp(u, [-.16, 0, .12, .28, .45, .62, .78, .90, .97, 1], [.024, .0255, .0285, .0315, .0305, .0255, .0175, .0095, .0045, .0012])
    w = np.convolve(np.pad(w, 1, mode='edge'), [.25, .5, .25], 'valid')
    Th = np.interp(u, [-.16, 0, .15, .35, .6, .85, 1], [2.75, 2.65, 2.25, 1.75, 1.50, 1.30, 1.1])
    c = EAR_B + EAR_T*(u*LEN)[:, None] + D*(.010*np.clip(u, 0, 1)**2.2 - .002)[:, None] - X*(.014*np.clip(u, 0, 1)**2.6)[:, None]
    q = np.linspace(-1, 1, nt); outr, inn, co, ci = [], [], [], []
    base = lin(96, 47, 28) if kind == 'Bay' else lin(152, 146, 139); rim = lin(38, 28, 26) if kind == 'Bay' else lin(88, 84, 84); ins = lin(84, 56, 43) if kind == 'Bay' else lin(136, 126, 119)
    for i in range(nu):
        th = q*Th[i]; r = w[i]; dirs = np.sin(th)[:, None]*X - np.cos(th)[:, None]*D*.86
        flare = 1 + .10*np.abs(q)**3*(u[i] > .1)
        o = c[i] + dirs*(r*flare)[:, None]; tk = (.0042*(1 - np.abs(q)**2.5) + .0009)*min(1, r/.012)
        outr.append(o); inn.append(o - dirs*tk[:, None])
        tip = sstep(.72, 1.0, u[i]); e = np.clip(np.maximum(sstep(.80, 1, np.abs(q))*.85*(u[i] > .02), tip), 0, 1)
        co.append(mix(base*(1 - .10*np.cos(q*9)[:, None]), rim, e)); ci.append(mix(mix(ins, lin(34, 25, 23), .9*sstep(.6, .05, u[i])*(1 - np.abs(q)**2)), rim, e*.7))
    V = np.concatenate([np.array(outr).reshape(-1, 3), np.array(inn).reshape(-1, 3)]); C = np.concatenate([np.array(co).reshape(-1, 3), np.array(ci).reshape(-1, 3)])
    F = []; M = nu*nt
    for i in range(nu - 1):
        for j in range(nt - 1):
            a = i*nt + j; F += [(a, a+1, a+nt+1, a+nt), (M+a, M+a+nt, M+a+nt+1, M+a+1)]
        for j, f in ((0, 0), (nt-1, 1)):
            a = i*nt + j; g = (a, a+nt, M+a+nt, M+a); F.append(g[::-1] if f else g)
    a = (nu - 1)*nt; F += [(a+j, a+j+1, M+a+j+1, M+a+j) for j in range(nt - 1)]
    S.add(V, F, C)
    # fine guard hair along both margins and in the cup
    rng = np.random.default_rng(44); n, N = LOD['earhair']; uu = rng.uniform(.06, .62, n); qq = rng.choice([-1, 1], n)*rng.uniform(.55, .97, n)
    ii = np.clip(np.searchsorted(u, uu), 1, nu - 1); th = qq*Th[ii]; r = w[ii]
    root = c[ii] + (np.sin(th)[:, None]*X - np.cos(th)[:, None]*D*.86)*(r*.90)[:, None]
    d = nrm(-np.sign(qq)[:, None]*X*.75 + D*.55 + EAR_T*rng.uniform(.3, .9, n)[:, None]); L = rng.uniform(.014, .027, n); v = np.linspace(0, 1, N)
    P = root[:, None] + d[:, None]*(L[:, None]*v[None])[..., None] + EAR_T*(.007*v**2)[None, :, None]
    hc = lin(80, 52, 40) if kind == 'Bay' else lin(128, 118, 110)
    locks(S, P, np.tile(EAR_T, (n, 1)), rng.uniform(.0007, .0013, n)*LOD['hairw'], np.full(n, .0004), np.broadcast_to(hc, (n, N, 3))*rng.uniform(.7, 1.2, (n, 1, 1)))
    V, F, C = S.out()
    if kind == 'Grey' and sgn < 0:                          # single natural asymmetry: left ear swivelled out and eased back
        for ax, a in ((EAR_T, np.radians(34)), (np.array([1., 0, 0]), np.radians(11))):
            q = V - EAR_B; V = EAR_B + q*np.cos(a) + np.cross(ax, q)*np.sin(a) + np.outer(q @ ax, ax)*(1 - np.cos(a))
    if sgn > 0: return V, F, C
    return V*[-1, 1, 1], [f[::-1] for f in F], C

# ---------------------------------------------------------------- eyes and lashes
def eye(kind, sgn):
    R = hf.EYE_R; nr, ns = LOD['eye']
    A, B = np.meshgrid(np.linspace(0, 1.75, nr)[1:], np.linspace(0, 2*np.pi, ns, endpoint=False), indexing='ij'); rr = R*(1 + .045*np.exp(-(A/.55)**2))
    q = np.stack([rr*np.sin(A)*np.cos(B), rr*np.sin(A)*np.sin(B), rr*np.cos(A)], -1).reshape(-1, 3); q = np.vstack([[0, 0, R*1.045], q])
    V = hf.EYE_C + q[:, :1]*hf.E1 + q[:, 1:2]*hf.E2 + q[:, 2:]*hf.E3
    A = np.r_[0, A.ravel()]; px, py = q[:, 0]/R, q[:, 1]/R; d, l = ((38, 22, 14), (66, 40, 23)) if kind == 'Bay' else ((34, 22, 16), (60, 41, 28))
    iris = mix(lin(*d), lin(*l), sstep(.35, .62, A) + .15*np.sin(np.arctan2(py, px)*23))
    pup = np.sqrt((px/.45)**2 + (py/.21)**2); C = mix(lin(8, 7, 9), iris, sstep(.92, 1.10, pup))
    C = C*(1 + .9*sstep(-.05, -.42, py)*sstep(.75, .5, A) - .45*sstep(.10, .45, py))[:, None]; C = mix(C, lin(18, 12, 10), sstep(.70, .86, A)); C = mix(C, lin(62, 44, 38), .5*sstep(1.02, 1.2, A))
    F = [(0, 1 + j, 1 + (j+1) % ns) for j in range(ns)] + [(1 + i*ns + j, 1 + (i+1)*ns + j, 1 + (i+1)*ns + (j+1) % ns, 1 + i*ns + (j+1) % ns) for i in range(nr - 2) for j in range(ns)]
    if np.dot(np.cross(hf.E1, hf.E2), hf.E3) < 0: F = [f[::-1] for f in F]
    if sgn < 0: V = V*[-1, 1, 1]; F = [f[::-1] for f in F]
    return V, F, np.clip(C, .002, 1)

def lashes(kind, sgn):
    S = Soup(); rng = np.random.default_rng(77); nu_, nl_, N = LOD['lash']; v = np.linspace(0, 1, N)
    for upper, n, L0 in ((1, nu_, .0165), (0, nl_, .0080)):
        a = np.linspace(-.88, .80, n)*hf.LID_A + rng.normal(0, .0004, n); cu, cl = hf.lid_curves(a)
        b = cu + .0006 if upper else cl - .0006; R = hf.EYE_R + .0036
        c = np.sqrt(np.maximum(R*R - a*a - b*b, 1e-6)); root = hf.EYE_C + a[:, None]*hf.E1 + b[:, None]*hf.E2 + c[:, None]*hf.E3
        L = L0*(1 - .35*(a/hf.LID_A)**2)*rng.uniform(.8, 1.1, n); s = 1 if upper else -1
        d0 = nrm(hf.E3 + hf.E2*(-.30*s) + (a/hf.LID_A)[:, None]*hf.E1*.45)
        P = root[:, None] + d0[:, None]*(L[:, None]*v[None])[..., None] + hf.E2*(s*.45*L[:, None]*v[None]**2)[..., None]
        locks(S, P, np.tile(hf.E1, (n, 1)), np.full(n, .00042*LOD['hairw']), np.full(n, .00042), np.broadcast_to(lin(26, 21, 20) if kind == 'Bay' else lin(66, 62, 62), (n, N, 3)))
    V, F, C = S.out()
    if sgn < 0: V = V*[-1, 1, 1]; F = [f[::-1] for f in F]
    return V, F, C

def feathers(kind, near):
    """small tufts behind the fetlocks"""
    S = Soup(); rng = np.random.default_rng(8); nf, N = LOD['feather']; v = np.linspace(0, 1, N); P = []
    for fx, fy in ((.140, .545), (.162, -.872)):
        for g in (-1, 1):
            for _ in range(nf):
                p, nn = near(np.array([g*fx + rng.normal(0, .014), fy - .03, rng.uniform(.148, .205)])); L = rng.uniform(.016, .034)
                d = nrm(np.array([(g*fx - p[0])*6, -.16, -1.]) + rng.normal(0, .07, 3)); P.append(p - nn*.001 + d*(L*v)[:, None] + nn*(.0035*np.sin(v*2.4))[:, None])
    P = np.array(P); n = len(P); locks(S, P, np.tile([1., 0, 0], (n, 1)), rng.uniform(.0013, .0026, n)*LOD['hairw'], np.full(n, .0009), hair_col(kind, n, N, rng)); return S.out()

def whiskers(kind, near):
    S = Soup(); rng = np.random.default_rng(5); n, N = LOD['whisk']; P = np.empty((n, N, 3)); v = np.linspace(0, 1, N)
    for i in range(n):
        s = rng.uniform(.505, .59); h = rng.uniform(-.085, -.045) if i % 4 else rng.uniform(-.03, .0); x = rng.choice([-1, 1])*rng.uniform(.01, .09)
        p, nn = near(H3(x, s + .02, h)); d = nrm(nn + rng.normal(0, .22, 3) + np.array([0, .0, -.25])); L = rng.uniform(.012, .026)
        P[i] = p - nn*.001 + d*(L*v)[:, None] + np.array([0, 0, -.25])*(L*v**2)[:, None]
    locks(S, P, np.tile([1., 0, 0], (n, 1)), np.full(n, .00030), np.full(n, .00030), np.broadcast_to(lin(40, 34, 32) if kind == 'Bay' else lin(120, 115, 112), (n, N, 3)))
    return S.out()

# ---------------------------------------------------------------- halter
LEATHER, LEDGE = lin(74, 41, 26), lin(46, 27, 19); GILT = lin(196, 146, 62)
def crom(P, step):
    P = np.asarray(P, float); Q = np.vstack([2*P[0] - P[1], P, 2*P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i-1:i+3]; t = np.linspace(0, 1, 24, endpoint=False)[:, None]
        out.append(.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3))
    q = np.vstack(out + [Q[-2][None]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    g = np.linspace(0, s[-1], max(4, int(s[-1]/step))); return np.stack([np.interp(g, s, q[:, k]) for k in range(3)], 1)

def strap(L, St, pts, near, width=.021, th=.0038, ends=(0, 0), step=None):
    step = step or LOD['strap']
    P = crom(pts, step); n = len(P); off = np.full(n, .0008); sd = np.arange(n)*step
    for e, d in ((ends[0], sd), (ends[1], sd[::-1])):
        if e: off = np.maximum(off, .0008 + e*(1 - sstep(.004, .035, d)))
    def push(P):
        q = np.array([np.r_[near(p)] for p in P]).reshape(n, 2, 3); return q[:, 0], q[:, 1]
    B, Nn = push(P); P = B + Nn*off[:, None]
    for _ in range(14):                                     # taut leather bridges small hollows
        P[1:-1] = .5*P[1:-1] + .25*(P[:-2] + P[2:]); B, Nn = push(P); d = np.sum((P - B)*Nn, 1)
        P += Nn*np.maximum(off - d, 0)[:, None]
    for _ in range(8): Nn[1:-1] = nrm(Nn[1:-1]*.5 + .25*(Nn[:-2] + Nn[2:]))
    T = nrm(np.gradient(P, axis=0)); Nn = nrm(Nn - T*np.sum(T*Nn, 1, keepdims=True)); W = np.cross(T, Nn)
    for k in (-1, 1):                                       # keep strap edges clear of the skin
        q, m = push(P + W*k*width*.5); d = np.sum((P + W*k*width*.5 - q)*m, 1); P = P + Nn*np.clip(.0008 - d, 0, .004)[:, None]
    P[1:-1] = .5*P[1:-1] + .25*(P[:-2] + P[2:])
    sec = np.array([(-.5, -.35), (-.5, .55), (-.43, .92), (-.30, 1.), (.30, 1.), (.43, .92), (.5, .55), (.5, -.35)])*[width, th]; m = len(sec)
    V = P[:, None] + W[:, None]*sec[None, :, :1] + Nn[:, None]*sec[None, :, 1:]
    F = [(i*m + j, (i+1)*m + j, (i+1)*m + (j+1) % m, i*m + (j+1) % m) for i in range(n-1) for j in range(m)] + [tuple(range(m)), tuple(range((n-1)*m, n*m))[::-1]]
    q = V.reshape(-1, 3); wear = 1 + .22*vnoise(q, 60, 50) + .12*vnoise(q, 210, 51)
    C = np.tile(np.stack([LEDGE, LEDGE, mix(LEATHER, LEDGE, .5), LEATHER, LEATHER, mix(LEATHER, LEDGE, .5), LEDGE, LEDGE]), (n, 1))*wear[:, None]
    L.add(V, [f[::-1] for f in F], C)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda a: np.array([np.interp(a, s, P[:, c]) for c in range(3)])
    for k in (-1, 1):                                       # raised linen stitches
        for a in np.arange(.006, s[-1] - .009, .0085):
            j = min(np.searchsorted(s, a), n-1); o = W[j]*k*(width*.5 - .0042) + Nn[j]*(th*.98); w_ = W[j]*.00065; h = Nn[j]*.0008
            p, q = at(a) + o, at(a + .005) + o; e = (q - p)*.2
            St.add([p - w_, q - w_, q + w_, p + w_, p + e + h, q - e + h], [(4, 5, 1, 0), (5, 4, 3, 2), (5, 2, 1), (4, 0, 3)][:4 if LOD['stitch_ends'] else 2], lin(186, 160, 118))

def ring_mesh(S, c, n, up, R, r, sx=1., seg=None, rs=None, sq=2.):
    seg, rs = LOD['ring']
    n = nrm(n); up = nrm(up - n*(up @ n)); x = np.cross(up, n); a = np.linspace(0, 2*np.pi, seg, endpoint=False); b = np.linspace(0, 2*np.pi, rs, endpoint=False)
    ca, sa = np.cos(a), np.sin(a); f = (np.abs(ca)**sq + np.abs(sa)**sq)**(-1/sq); rad = np.stack([ca*f*sx, sa*f], 1)
    ctr = c + rad[:, :1]*R*x + rad[:, 1:]*R*up; o = nrm(rad[:, :1]*x + rad[:, 1:]*up)
    V = ctr[:, None] + r*(np.cos(b)[None, :, None]*o[:, None] + np.sin(b)[None, :, None]*n)
    F = [(i*rs + j, ((i+1) % seg)*rs + j, ((i+1) % seg)*rs + (j+1) % rs, i*rs + (j+1) % rs) for i in range(seg) for j in range(rs)]
    q = V.reshape(-1, 3); S.add(q, F, GILT*(1 + .18*vnoise(q, 120, 60))[:, None])

def rosette(S, c, n, R=.0135, petals=12):
    n = nrm(n); u = nrm(np.cross(n, [0, 0, 1.])); w = np.cross(n, u); seg = petals*LOD['petal']; V, C = [], []
    rows = [(1, 0), (1, .0022), (.93, .0034), (.86, .0026), (.80, .0036), (.55, .0050), (.36, .0046), (.30, .0058), (.16, .0068)]
    for k, (r, h) in enumerate(rows):
        for j in range(seg):
            a = 2*np.pi*j/seg; fl = (.0011*abs(np.cos(a*petals/2)) if 3 < k < 6 else 0)
            V.append(c + R*r*(np.cos(a)*u + np.sin(a)*w) + n*(h + fl)); C.append(GILT*(.72 + 260*fl if 3 < k < 6 else (.7 if k == 3 else 1)))
    V.append(c + n*.0071); C.append(GILT*1.05); m = len(rows)
    F = [(k*seg + j, k*seg + (j+1) % seg, (k+1)*seg + (j+1) % seg, (k+1)*seg + j) for k in range(m-1) for j in range(seg)] + [((m-1)*seg + j, (m-1)*seg + (j+1) % seg, m*seg) for j in range(seg)]
    S.add(V, F, np.array(C))

def halter(near, ray):
    L, St, B = Soup(), Soup(), Soup(); J = (1.105, 1.762); nr = lambda *p: near(np.array(p))[0]
    def loop(half, mid):                                    # mirrored half path joined over the midline
        a = [ray(-1, *q) for q in half]; b = [ray(1, *q) for q in half]; return a + mid + b[::-1]
    strap(L, St, loop([J, (1.106, 1.80), (1.109, 1.835)], [nr(-.045, 1.112, 1.90), nr(0, 1.113, 1.93), nr(.045, 1.112, 1.90)]), near, .024)                  # crown piece
    strap(L, St, loop([J, (1.090, 1.71), (1.080, 1.65), (1.082, 1.59)], [nr(-.055, 1.100, 1.525), nr(0, 1.105, 1.50), nr(.055, 1.100, 1.525)]), near, .017)     # throat strap
    strap(L, St, loop([(1.280, 1.519), (1.315, 1.546), (1.355, 1.572), (1.392, 1.594)], [nr(-.035, 1.445, 1.625), nr(0, 1.46, 1.632), nr(.035, 1.445, 1.625)]), near, .024, ends=(.0065, .0065))
    strap(L, St, loop([(1.258, 1.482), (1.256, 1.468)], [nr(-.045, 1.250, 1.435), nr(0, 1.248, 1.43), nr(.045, 1.250, 1.435)]), near, .016, ends=(.0065, .0065))   # chin strap
    for g in (-1, 1):
        strap(L, St, [ray(g, *q) for q in [J, (1.135, 1.705), (1.170, 1.640), (1.210, 1.578), (1.250, 1.524)]], near, .021, ends=(.003, .0065))
        c, n = near(ray(g, 1.262, 1.503)); n = nrm(np.r_[n[0], n[1:]*.4]); ring_mesh(B, c + n*.0062, n, np.array([0, .3, 1.]), .0245, .0036)
        c, n = near(ray(g, *J)); rosette(B, c + n*.0058, n)
    # one buckle on the near-side crown piece
    c, n = near(ray(-1, 1.108, 1.822)); up = np.array([0, .04, 1.]); up = nrm(up - n*(up @ n)); c = c + n*.0062
    ring_mesh(B, c, n, up, .0135, .0021, sx=1.15, sq=6.)
    x = np.cross(up, n); t = np.linspace(-1, 1, 6); path = (c + np.outer(t*.0135, up) + n*(.0012 + .0016*(1 - t**2))[:, None])[None]
    locks(B, path, x[None], np.array([.0016]), np.array([.0016]), np.broadcast_to(GILT, (1, 6, 3)), taper=lambda v: np.ones_like(v))
    return L.out(), St.out(), B.out()
