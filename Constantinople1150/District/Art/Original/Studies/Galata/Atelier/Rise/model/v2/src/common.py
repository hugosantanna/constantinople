"""Shared inputs, ground, set-out and noise. Blender frame: X = game X, Y = -game Y, Z = H above game sea. Metres."""
import csv, json, math, sys
from pathlib import Path
import numpy as np
SRC = Path(__file__).resolve().parent; ROOT = SRC.parent; INP = ROOT/'inputs'; TEX = ROOT/'textures'; TAB = ROOT/'tables'
def rows(n):
    with (INP/n).open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def js(n): return json.loads((INP/n).read_text(encoding='utf-8-sig'))
EYE = np.array([[float(r[k]) for k in ('x', 'y', 'h', 'yaw')] for r in rows('RiderSight.csv')])     # game frame, H above sea, 2.30 m eye
OAKS = js('Oaks.json'); VERGE = js('Verge.json')
RIDE = [('Lane', 159., 548.)]                       # one continuous approved track
FADE = 6.5                                                                                         # metres of taper at each end, inside the interval
HALF = 2.0
def ss(a, b, x): t = np.clip((np.asarray(x, float)-a)/(b-a), 0, 1); return t*t*(3-2*t)
def layout(s, t=0.):
    """Approved set-out, Blender XY. Positive offsets go right of the direction of travel."""
    s = np.asarray(s, float); t = np.asarray(t, float); i = np.arange(len(EYE)); th = np.radians(np.interp(s, i, EYE[:, 3])+90)
    return np.stack([np.interp(s, i, EYE[:, 0])+np.cos(th)*t, -(np.interp(s, i, EYE[:, 1])+np.sin(th)*t)], -1)
_S = np.arange(138, 572, .1); _C = layout(_S); _R = layout(_S, 1.)-_C
def station(P):
    """Nearest station, signed offset and distance to the road centre for Blender XY."""
    P = np.asarray(P, float).reshape(-1, 2); ix = np.empty(len(P), int)
    for a in range(0, len(P), 4000):
        q = P[a:a+4000]; ix[a:a+4000] = ((q[:, None, 0]-_C[None, :, 0])**2+(q[:, None, 1]-_C[None, :, 1])**2).argmin(1)
    v = P-_C[ix]; return _S[ix], (v*_R[ix]).sum(1), np.hypot(*v.T)
class Terrain:
    """The actual game bank triangles (Sykai.regia), addressed by barycentric lookup."""
    def __init__(s):
        d = np.load(INP/'BankTerrain.npz'); s.v = d['v']; s.f = d['f'].astype(int); s.rgba = d['rgba']
        a, b, c = (s.v[s.f[:, i]] for i in range(3)); n = np.cross(b-a, c-a)
        if n[:, 2].mean() < 0: s.f = s.f[:, ::-1]; a, b, c = (s.v[s.f[:, i]] for i in range(3)); n = np.cross(b-a, c-a)
        s.n = n/np.linalg.norm(n, axis=1)[:, None]; s.a = a; s.c = s.v[s.f]; s.lo = s.c[..., :2].min(1); s.hi = s.c[..., :2].max(1); s.cell = {}
        for i, (l, h) in enumerate(zip(np.floor(s.lo/4).astype(int), np.floor(s.hi/4).astype(int))):
            for x in range(l[0], h[0]+1):
                for y in range(l[1], h[1]+1): s.cell.setdefault((x, y), []).append(i)
    def at(s, P):
        P = np.asarray(P, float).reshape(-1, 2); z = np.full(len(P), np.nan); fi = np.full(len(P), -1); k = np.floor(P/4).astype(int)
        if not len(P): return z, s.n[fi]
        o = np.lexsort((k[:, 1], k[:, 0]))
        cuts = np.flatnonzero(np.r_[True, np.any(np.diff(k[o], axis=0) != 0, 1), True])
        for a, b in zip(cuts, cuts[1:]):
            idx = o[a:b]; t = np.array(s.cell.get(tuple(k[idx[0]]), []), int)
            if not len(t): continue
            A = s.c[t, 0, :2]; e0 = s.c[t, 1, :2]-A; e1 = s.c[t, 2, :2]-A; den = e0[:, 0]*e1[:, 1]-e0[:, 1]*e1[:, 0]; q = P[idx][:, None]-A[None]
            u = (q[..., 0]*e1[:, 1]-q[..., 1]*e1[:, 0])/den; v = (e0[:, 0]*q[..., 1]-e0[:, 1]*q[..., 0])/den; w = np.minimum(np.minimum(u, v), 1-u-v); j = w.argmax(1); g = np.arange(len(idx))
            u, v, ok = u[g, j], v[g, j], w[g, j] > -1e-6; Z = s.c[t, :, 2][j]; val = Z[:, 0]+u*(Z[:, 1]-Z[:, 0])+v*(Z[:, 2]-Z[:, 0]); z[idx] = np.where(ok, val, np.nan); fi[idx] = np.where(ok, t[j], -1)
        return z, s.n[fi]
LAND = Terrain()
def vnoise(P, f, seed=0):
    """Smooth value noise 0..1 in world metres, deterministic and portable. f is cycles per metre."""
    q = np.asarray(P, float)*f+np.array([seed*17.31+1000, seed*9.77+2000]); i = np.floor(q).astype(np.int64); u = q-i; u = u*u*(3-2*u)
    def h(a, b): n = (a*374761393+b*668265263+seed*974634777) & 0xffffffff; n = ((n ^ (n >> 13))*1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffffff)/float(0xffffff)
    x, y = i[:, 0], i[:, 1]; return (h(x, y)*(1-u[:, 0])+h(x+1, y)*u[:, 0])*(1-u[:, 1])+(h(x, y+1)*(1-u[:, 0])+h(x+1, y+1)*u[:, 0])*u[:, 1]
def fbm(P, f, seed=0, o=4): return sum(vnoise(P, f*2.03**k, seed+k*7)*.5**k for k in range(o))/sum(.5**k for k in range(o))
def along(s, t): return np.stack([s, t], 1)
def live(s):
    """Track dressing strength along the ride: eased within each approved interval."""
    return ss(159., 170., s)*(1-ss(523., 548., s))
def track(P, st=None):
    """Worn earth 0..1, stone chips 0..1, relief in metres (never below the existing grade), moisture/packing 0..1."""
    s, t, d = st or station(P); q = along(s, t); L = live(s); a = np.abs(t)
    half = 1.66+.62*(fbm(along(s, np.sign(t)*40), .23, 3, 3)-.5)+.55*(fbm(P, 1.1, 5, 3)-.5); body = 1-ss(half-.42, half+.34, a)
    body = body*ss(.02, .55, L*(1.35-.9*fbm(P, .42, 11, 3))+.3*L*(1-ss(.2, 1.5, a)))
    # Three wandering lines of travel. Each comes and goes, so no pair reads as ruled furrows.
    rut = np.zeros(len(s))
    for k, (c, w, sd) in enumerate([(-.82, .27, 21), (.70, .31, 22), (.02, .24, 23)]):
        cc = c+.75*(fbm(along(s, 0*s+k*50), .11, sd, 2)-.5); am = ss(.38, .60, fbm(along(s, 0*s+k*50+20), .13, sd+3, 2)); rut = np.maximum(rut, np.exp(-((t-cc)/w)**2)*(am if k < 2 else am*.55))
    crown = ss(.50, .68, fbm(along(s, 0*s+7), .15, 31, 2))*np.exp(-((t-.05-.4*(fbm(along(s, 0*s), .2, 33, 2)-.5))/.30)**2)*ss(.35, .6, fbm(P, 1.7, 35, 2))
    earth = np.clip(body*(1-.62*crown), 0, 1); chips = np.clip(earth*(.62*ss(.60, .80, fbm(P, .8, 41, 4))*(1-.7*rut)+.30*np.exp(-((a-half+.35)/.22)**2)*ss(.45, .7, fbm(P, .9, 42, 2))), 0, 1)
    lump = fbm(P, 3.1, 51, 3); rel = earth*(.019*(1-rut)+.012*(lump-.5)+.004)+.004*body*ss(.6, .8, lump); return earth, chips, np.clip(rel, 0, .032), rut*earth
def patches(P):
    """Meadow character: dryness 0..1 and vigour 0..1 in connected drifts, 2 to 5 m with a broader swell."""
    dry = ss(.30, .70, .55*fbm(P, .055, 61, 3)+.45*fbm(P, .31, 62, 3)); vig = ss(.30, .66, .35*fbm(P, .09, 63, 2)+.65*fbm(P, .34, 64, 3)); return dry, vig
def verge(s, t, pad=0.):
    """(index or -1, 0..1 interior ease, height cap) for the five approved polygons."""
    s = np.asarray(s, float); t = np.asarray(t, float); ix = np.full(len(s), -1); w = np.zeros(len(s)); cap = np.zeros(len(s))
    for i, v in enumerate(VERGE):
        a, b = sorted((abs(v['inner']), abs(v['outer']))); r = t*np.sign(v['inner']); m = (s >= v['start_m']+pad) & (s <= v['end_m']-pad) & (r >= a+pad) & (r <= b-pad)
        q = along(s, r+i*40); big = fbm(q, .24, 88, 2); fine = fbm(q, 1.15, 89, 2); lng = np.minimum(s-v['start_m'], v['end_m']-s)
        e = ss(0, v['taper_m'], lng+1.6*(big-.45))*ss(-.42, .28, r-a+.75*(fine-.5))*ss(.1, 1.7, b-r-3.4*ss(.40, .74, big)-1.1*(fine-.5)); e = np.maximum(e, .34*ss(.50, .70, fbm(q, .72, 90, 2))*ss(0, .5, np.minimum(np.minimum(r-a, b-r), lng))); ix[m] = i; w[m] = e[m]; cap[m] = v['top_limit_agl']
    return ix, w, cap



def mounds(P, s=None, t=None):
    """Visual relief of the verge finish, 0 to 45 mm above the unchanged grade. Zero in the corridor and at every limit."""
    if s is None: s, t, _ = station(P)
    _, w, _ = verge(s, t); return np.clip(w, 0, 1)*(.034*ss(.42, .78, fbm(P, .75, 111, 2))+.011*ss(.45, .75, fbm(P, 2.6, 112, 2)))
def cluster(P): return ss(.31, .53, .62*fbm(P, .85, 121, 2)+.38*fbm(P, .27, 122, 2))
def gust(P): return 62*(fbm(P, .21, 131, 2)-.5)*2
class Field:
    """Issue 2 set-out on a 0.25 m grid. inside/outer/built are signed distances in metres, positive inside."""
    def __init__(s):
        d = np.load(INP/'Field.npz'); s.d = {k: d[k] for k in d.files}; s.lo = d['lo']; s.c = float(d['cell']); s.names = [str(q) for q in d['names']]
    def near(s, k, P):
        a = s.d[k]; x = np.floor((P[:, 0]-s.lo[0])/s.c).astype(int); y = np.floor((-P[:, 1]-s.lo[1])/s.c).astype(int); return a[np.clip(y, 0, a.shape[0]-1), np.clip(x, 0, a.shape[1]-1)]
    def at(s, k, P):
        a = s.d[k]; x = np.clip((P[:, 0]-s.lo[0])/s.c-.5, 0, a.shape[1]-1.001); y = np.clip((-P[:, 1]-s.lo[1])/s.c-.5, 0, a.shape[0]-1.001); i = x.astype(int); j = y.astype(int); u = x-i; v = y-j
        return (a[j, i]*(1-u)+a[j, i+1]*u)*(1-v)+(a[j+1, i]*(1-u)+a[j+1, i+1]*u)*v
FIELD = Field(); ORCH = js('Orchard.json')
def path_d(P):
    """Distance to the two orchard footpath centre lines."""
    r = np.full(len(P), 99.)
    for p in ORCH['paths']:
        q = np.array(p['xyz'])[:, :2]*[1, -1]; m = (P[:, 0] > q[:, 0].min()-4) & (P[:, 0] < q[:, 0].max()+4) & (P[:, 1] > q[:, 1].min()-4) & (P[:, 1] < q[:, 1].max()+4)
        if m.any():
            X = P[m]; best = np.full(len(X), 99.)
            for a, b in zip(q, q[1:]): e = b-a; t = np.clip(((X-a)@e)/max(e@e, 1e-9), 0, 1); best = np.minimum(best, np.hypot(*(X-a-t[:, None]*e).T))
            r[m] = np.minimum(r[m], best)
    return r
def house_d(P):
    """Distance outside the two cottage wall rectangles, negative within."""
    r = np.full(len(P), 99.)
    for h in ORCH['houses']: a = -math.radians(h['yaw']); v = P-[h['x'], -h['y']]; x = np.abs(v[:, 0]*math.cos(a)+v[:, 1]*math.sin(a))-h['width']/2; y = np.abs(-v[:, 0]*math.sin(a)+v[:, 1]*math.cos(a))-h['depth']/2; r = np.minimum(r, np.hypot(np.maximum(x, 0), np.maximum(y, 0))+np.minimum(np.maximum(x, y), 0))
    return r
def relief(P, s=None, t=None):
    """Visual ground swell, 0 to 45 mm, zero in the ride, at paths, walls and limits."""
    if s is None: s, t, _ = station(P)
    d = np.abs(t); f = .045*ss(.40, .74, fbm(P, .42, 113, 2))*ss(2.7, 4.6, d)*(1-ss(13.5, 17.5, d))*ss(.4, 2.4, FIELD.at('inside', P)); return np.maximum(mounds(P, s, t), f)
