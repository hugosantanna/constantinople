"""Shared coordinates, inputs and ground for the Coppice A woodland. Numpy + bpy only.
Local X = U-201, Y = -688.5-V, Z = Zbank-57.47. Metres, Z up, +Y uphill from the rider at Spring Lane."""
import csv, json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent)); import lane
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
INP = ROOT / 'inputs'
TEX = ROOT / 'textures'
DATUM = 57.47
def table(n): return np.loadtxt(INP / n, delimiter=',', skiprows=1)
def rows(n):
    with (INP / n).open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def js(n): return json.loads((INP / n).read_text(encoding='utf-8-sig'))
def local(uv):
    uv = np.asarray(uv, float)
    return np.stack([uv[..., 0] - 201., -688.5 - uv[..., 1]], -1)
class Natural:
    """Natural cubic spline, matching the drawings' chord-parameter curve."""
    def __init__(s, x, y):
        s.x = np.asarray(x, float); s.y = np.asarray(y, float)
        n = len(s.x); h = np.diff(s.x); A = np.eye(n); b = np.zeros_like(s.y)
        for i in range(1, n - 1):
            A[i, i - 1] = h[i - 1]; A[i, i] = 2 * (h[i - 1] + h[i]); A[i, i + 1] = h[i]
            b[i] = 6 * ((s.y[i + 1] - s.y[i]) / h[i] - (s.y[i] - s.y[i - 1]) / h[i - 1])
        s.m = np.linalg.solve(A, b); s.h = h
    def __call__(s, t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(s.x, t) - 1, 0, len(s.x) - 2)
        h = s.h[i][..., None]; a = (s.x[i + 1] - t)[..., None]; c = (t - s.x[i])[..., None]
        return (s.m[i] * a**3 + s.m[i + 1] * c**3) / (6 * h) + (s.y[i] / h - s.m[i] * h / 6) * a + (s.y[i + 1] / h - s.m[i + 1] * h / 6) * c
SPEC = js('Spec.json'); GROVE = js('Grove.json')
_tr = table('Coppice.csv'); _cs = table('CrossSlopes.csv')
S = _tr[:, 0]; END = float(S[-1]); DS = np.unique(_cs[:, 1])
H = _cs[:, 4].reshape(len(DS), -1)
_fr = (_cs[_cs[:, 1] == 1, 2:4] - _cs[_cs[:, 1] == -1, 2:4]) / 2
_fr /= np.linalg.norm(_fr, axis=1)[:, None]
_uv = Natural(S, _tr[:, 1:3]); _rs = Natural(S, _fr)
def route_uv(st, d=0.):
    r = _rs(st); r = r / np.linalg.norm(r, axis=-1, keepdims=True)
    return _uv(st) + r * np.asarray(d, float)[..., None]
def route_xy(st, d=0.): return local(route_uv(np.asarray(st, float), d))
def route_z(st, d=0.):
    """Campaign level interpolated between station and offset samples (local Z)."""
    st = np.asarray(st, float); d = np.broadcast_to(np.asarray(d, float), st.shape)
    j = np.clip(np.searchsorted(DS, d) - 1, 0, len(DS) - 2); t = (d - DS[j]) / (DS[j + 1] - DS[j])
    lv = np.stack([np.interp(st, S, h) for h in H])
    k = np.arange(st.size).reshape(st.shape)
    lv = lv.reshape(len(DS), -1); k = k.ravel(); jj = j.ravel()
    return ((lv[jj, k] * (1 - t.ravel()) + lv[jj + 1, k] * t.ravel()) - DATUM).reshape(st.shape)
_g = table('WoodsGround.csv')
GU = np.unique(_g[:, 0]); GV = np.unique(_g[:, 1]); GZ = _g[:, 2].reshape(len(GV), len(GU)) - DATUM
def grid_z(xy):
    xy = np.asarray(xy, float); u = xy[..., 0] + 201; v = -688.5 - xy[..., 1]
    a = np.clip((u - GU[0]) / 2, 0, len(GU) - 1.001); b = np.clip((v - GV[0]) / 2, 0, len(GV) - 1.001)
    i = a.astype(int); j = b.astype(int); a = a - i; b = b - j
    return (GZ[j, i] * (1 - a) + GZ[j, i + 1] * a) * (1 - b) + (GZ[j + 1, i] * (1 - a) + GZ[j + 1, i + 1] * a) * b
DENSE = np.linspace(0, END, 5401); DXY = route_xy(DENSE)
def nearest_line(xy, line):
    """Index and distance of the nearest sample on a dense polyline."""
    xy = np.asarray(xy, float).reshape(-1, 2); ix = np.empty(len(xy), int); ds = np.empty(len(xy))
    for a in range(0, len(xy), 2000):
        q = xy[a:a + 2000]; dd = (q[:, None, 0] - line[None, :, 0])**2 + (q[:, None, 1] - line[None, :, 1])**2
        i = dd.argmin(1); ix[a:a + 2000] = i; ds[a:a + 2000] = np.sqrt(dd[np.arange(len(q)), i])
    return ix, ds
def station_offset(xy):
    xy = np.asarray(xy, float).reshape(-1, 2); i, d = nearest_line(xy, DXY); st = DENSE[i]
    r = route_xy(st, np.ones(len(st))) - route_xy(st)
    q = xy - DXY[i]; return np.clip(st + (q * np.stack([-r[:, 1], r[:, 0]], 1)).sum(1), 0, END), (q * r).sum(1), d
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def cut_weight(st): return smooth(454, 460, st) * (1 - smooth(498, 504, st))
def finish_z(st, d):
    """Graded section: centreline kept, 3% fall right, swale left. Blends out S454-460 and S498-504."""
    st = np.asarray(st, float); d = np.asarray(d, float); g = route_z(st, d); c = route_z(st, 0 * d)
    lo = route_z(st, 0 * d - 3.05) - c; hi = route_z(st, 0 * d + 3.8) - c
    kn = [-3.05, -2.6, -2.15, 0, 2, 3.8]; kv = [lo, 0 * d - .0755, 0 * d + .0645, 0 * d, 0 * d - .06, hi]
    f = g - c
    for a, b, y0, y1 in zip(kn, kn[1:], kv, kv[1:]):
        f = np.where((d >= a) & (d <= b), y0 + (y1 - y0) * (d - a) / (b - a), f)
    w = cut_weight(st); return c + (g - c) * (1 - w) + f * w
def natural_path(ctrl, step=.25):
    c = np.asarray(ctrl, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]
    return Natural(t, c), t
def path_line(ctrl, step=.25, stop=None):
    sp, t = natural_path(ctrl); e = t[-1] if stop is None else t[stop]
    return local(sp(np.linspace(0, e, math.ceil(e / step) + 1)))
RIDGE = js('RidgeRoad.json')['control']
PACK = path_line(RIDGE, .25, 5)
TRAILS = {k: path_line(v) for k, v in GROVE['paths'].items()}
STRAIGHT = np.stack([np.full(127, 16.), np.linspace(-31.5, 0, 127)], 1)
def ground_z(xy):
    """Finished ground: graded ride section inside 3.8 m, otherwise the campaign samples."""
    xy = np.asarray(xy, float).reshape(-1, 2); z = grid_z(xy); st, d, dist = station_offset(xy)
    m = (dist < 6) & (st > .01) & (st < END - .01)
    if m.any():
        w = 1 - smooth(4.5, 6, np.abs(d[m])); z[m] = finish_z(st[m], d[m]) * w + z[m] * (1 - w)
    return z + wear(xy, (st, d, dist))[1]
def normals_along(p):
    t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return np.stack([t[:, 1], -t[:, 0]], 1)
LANES = {'Ride': dict(L=END, p=0., nom=1.5, f0=3., f1=3., k=1.), 'Pack': dict(line=PACK, p=11., nom=1.45, f0=5., f1=3., k=.8), 'Summit': dict(line=TRAILS['Summit'], p=23., nom=1.5, f0=3., f1=6., k=.6)}
for _n in ('Pack', 'Summit'):
    _l = LANES[_n]['line']; LANES[_n]['cum'] = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_l, axis=0), axis=1))]; LANES[_n]['L'] = LANES[_n]['cum'][-1]; LANES[_n]['nor'] = normals_along(_l)
def lane_coords(P, ride=None):
    """Per lane: arc position, signed offset (right positive), distance."""
    out = {'Ride': ride or station_offset(P)}
    for n in ('Pack', 'Summit'):
        q = LANES[n]; i, _ = nearest_line(P, q['line']); w = q['nor'][i]; v = P - q['line'][i]; s = q['cum'][i] + (v * np.stack([-w[:, 1], w[:, 0]], 1)).sum(1); d = (v * w).sum(1); over = np.maximum(0, np.maximum(-s, s - q['L'])); out[n] = (np.clip(s, 0, q['L']), d, np.hypot(d, over))
    return out
def wear(P, ride=None):
    """(channel strength, level change). Zero depth on the centreline and at the farm boundary."""
    P = np.asarray(P, float).reshape(-1, 2); g = np.zeros(len(P)); dz = np.zeros(len(P))
    for n, (s, d, dist) in lane_coords(P, ride).items():
        q = LANES[n]; a, z = lane.channels(s, d, q['L'], q['p'], q['f0'], q['f1']); near = dist < np.abs(d) + .05; a = np.where(near, a, 0) * q['k']; z = np.where(near, z, 0) * q['k']; z = z * (1 - np.exp(-(d / .12)**2)); m = np.abs(z) > np.abs(dz); dz = np.where(m, z, dz); g = np.maximum(g, a)
    return g, dz
def write_csv(path, head, data):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(head)
        for r in data: w.writerow([f'{a:.4f}' if isinstance(a, (float, np.floating)) else a for a in r])
