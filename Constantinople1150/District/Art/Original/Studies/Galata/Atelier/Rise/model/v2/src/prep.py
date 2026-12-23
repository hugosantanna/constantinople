"""System Python (numpy, scipy, Pillow). Freezes the issue 2 set-out into inputs/: wider Sykai crop, field distance map, cover guide map, orchard. args: <game Scene folder>"""
import json, struct, sys, csv, hashlib
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
from scipy.spatial import cKDTree
ROOT = Path(__file__).resolve().parents[1]; DR = ROOT.parents[1]/'drawings/v2'; SRC = Path(sys.argv[1]); INP = ROOT/'inputs'
F = json.loads((DR/'FieldLimits.json').read_text()); C = np.load(DR/'Cover.npz'); U = np.load(DR/'UseMask.npy'); (INP/'Orchard.json').write_bytes((DR/'Orchard.json').read_bytes())
eye = np.array([[float(r[k]) for k in ('x', 'y')] for r in csv.DictReader((INP/'RiderSight.csv').open(encoding='utf-8-sig'))])
sh = np.concatenate([np.array(p['shell']) for p in F['active_polygons']]+[eye[138:572]]); lo = np.floor(sh.min(0)-14); hi = np.ceil(sh.max(0)+14); c = .25; W, H = ((hi-lo)/c).astype(int)
def ras(polys, holes=True):
    q = 4; im = Image.new('1', (W*q, H*q)); d = ImageDraw.Draw(im); f = lambda r: [tuple(v) for v in (np.array(r)-lo)/c*q]
    for p in polys:
        one = Image.new('1', (W*q, H*q)); e = ImageDraw.Draw(one); e.polygon(f(p['shell']), fill=1)
        if holes: [e.polygon(f(h), fill=0) for h in p['holes']]
        im = Image.fromarray(np.asarray(im) | np.asarray(one))
    return np.asarray(im).reshape(H, q, W, q).mean((1, 3)) >= .5
sd = lambda m: ((edt(m)-edt(~m))*c-np.where(m, 1, -1)*c*.5).astype(np.float32)
A = ras(F['active_polygons']); N = ras(F['active_polygons'], False); E = ras(F['retained_exclusions']) ; XY = C['XYH'][U, :2]; t = cKDTree(XY); g = np.stack(np.meshgrid(lo[0]+(np.arange(W)+.5)*c, lo[1]+(np.arange(H)+.5)*c), -1).reshape(-1, 2); d, i = t.query(g, workers=2)
names = ['grass', 'straw', 'thyme', 'clover', 'fern', 'leaf', 'worn', 'edge', 'scrub']; code = np.array([names.index(q) for q in C['type'][U]], np.uint8); top = C['top_agl'][U][i].reshape(H, W); ex = C['exposure'][U][i].reshape(H, W); fl = C['flow'][U][i].reshape(H, W)
np.savez_compressed(INP/'Field.npz', lo=lo, cell=c, inside=sd(A), outer=sd(N), built=sd(E), type=code[i].reshape(H, W), top=gf(top, 1.).astype(np.float32), dry=gf(ex, 2.).astype(np.float32), flow=gf(fl, 2.).astype(np.float32), near=d.reshape(H, W).astype(np.float32), names=np.array(names))
print('field m2', A.sum()*c*c, 'scheduled', F['net_m2'], 'dry', np.percentile(ex, [5, 50, 95]), 'spacing', np.median(t.query(XY, 2)[0][:, 1]))
dt = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'), ('detail', '<2f'), ('rgba', '4u1')])
with (SRC/'Sykai.regia').open('rb') as f: m, nv, nf, _ = struct.unpack('<4i', f.read(16)); v = np.fromfile(f, dt, nv); T = np.fromfile(f, '<i4', nf*4).reshape(-1, 4)
P = v['pos'].astype(float); k = P[T[:, :3]]; m = (k[:, :, 0].max(1) > lo[0]) & (k[:, :, 0].min(1) < hi[0]) & (k[:, :, 1].max(1) > lo[1]) & (k[:, :, 1].min(1) < hi[1]); u, inv = np.unique(T[m, :3].ravel(), return_inverse=True); Q = P[u].copy(); Q[:, 1] *= -1; Q[:, 2] += 34.2
np.savez_compressed(INP/'BankTerrain.npz', v=Q, f=inv.reshape(-1, 3)[:, ::-1], mat=T[m, 3], rgba=v['rgba'][u], uv=v['uv'][u]); print('terrain tris', m.sum())
doc = json.loads((SRC/'world.json').read_bytes()); near = []; cnt = {}
for a in doc['actors']:
    if doc['meshes'][a[0]]['proxy'] or a[0] in ('Sykai', 'Slopes'): continue
    x, y = ((np.array(a[1:3])-lo)/c).astype(int)
    if 0 <= x < W and 0 <= y < H: near.append(a[:8]+[doc['meshes'][a[0]]['bbox'], False]); cnt[a[0]] = cnt.get(a[0], 0)+1
json.dump(near, (INP/'NearActors.json').open('w')); print(cnt)
