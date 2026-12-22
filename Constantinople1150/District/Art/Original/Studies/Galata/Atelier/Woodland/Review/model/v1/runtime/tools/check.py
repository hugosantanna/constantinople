"""Independent check of the runtime folder. Needs Python and numpy only; it does not import the exporter.
usage: python check.py [--city <Constantinople1150 folder>] [--orchard <Rise/drawings/vN folder>]   Both extras are read, never written."""
import csv, hashlib, json, math, struct, sys, collections
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; RT = HERE.parent; V1 = RT.parent; S = RT / 'Scene'; arg = {sys.argv[i][2:]: Path(sys.argv[i + 1]) for i in range(1, len(sys.argv) - 1, 2)}
w = json.loads((S / 'world.json').read_text(encoding='utf-8')); M = w['meshes']; A = w['actors']; res = {}; bad = []
def ck(n, ok, v): res[n] = dict(ok=bool(ok), value=v); print('ok  ' if ok else 'FAIL', n, v if len(str(v)) < 400 else str(v)[:400]); ok or bad.append(n)
VX = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'), ('detail', '<2f'), ('rgba', '4u1')])
def read(f): b = f.read_bytes(); t, n, m, s = struct.unpack('<4i', b[:16]); assert t == 115023 and len(b) == 16 + 44 * n + 16 * m, f; return np.frombuffer(b, VX, n, 16), np.frombuffer(b, '<i4', 4 * m, 16 + 44 * n).reshape(-1, 4), s, b
# ---- package -------------------------------------------------------------------
ck('master_unchanged', w['master'] == hashlib.sha256((V1 / 'Woodland_Coppice_Master.blend').read_bytes()).hexdigest(), w['master'])
files = {f.stem for f in S.glob('*.regia')}; ck('one_file_per_mesh', files == set(M), len(files)); names = [*M, *w['materials'], *(f.stem for f in (RT / 'Textures').glob('*.png'))]; ck('names', all(n.startswith('GT_W_') and n.isascii() and n.replace('_', '').isalnum() and len(n) < 55 for n in names), max(map(len, names)))
geo = {}; err = collections.defaultdict(list); wind = 0.; faces = 0
for n, m in M.items():
    v, f, s, b = read(S / (n + '.regia')); q = dict(m); h = q.pop('hash')
    if hashlib.sha256(json.dumps(q, sort_keys=True).encode() + b).hexdigest() != h: err['hash'].append(n)
    if s != len(m['materials']) or len(f) != m['triangles'] or f[:, 3].min() < 0 or set(f[:, 3]) != set(range(s)): err['slots'].append(n)
    if f[:, :3].min() < 0 or f[:, :3].max() >= len(v): err['index'].append(n)
    if not all(np.isfinite(v[k]).all() for k in ('pos', 'normal', 'uv', 'detail')): err['finite'].append(n)
    if np.abs(np.linalg.norm(v['normal'], axis=1) - 1).max() > 1e-3: err['unit_normals'].append(n)
    p = v['pos'].astype(float); a, b_, c = p[f[:, 0]], p[f[:, 1]], p[f[:, 2]]; x = np.cross(b_ - a, c - a); d = (x * v['normal'][f[:, :3]].sum(1)).sum(1)
    if (d > 1e-12).any(): err['winding'].append(n)
    if ((x * x).sum(1) <= 1e-16).any(): err['degenerate'].append(n)
    if np.abs(np.array(m['bbox']) - [p.min(0), p.max(0)]).max() > 1e-3: err['bbox'].append(n)
    faces += len(f); geo[n] = p[np.unique(f[:, :3])]
ck('mesh_files', not err, dict(err) or f'{len(M)} meshes, {faces} triangles'); mats = {k for m in M.values() for k in m['materials']}; ck('materials_resolve', mats == set(w['materials']), len(mats)); maps = {r[k] for r in w['materials'].values() for k in ('colorMap', 'normalMap', 'armMap') if k in r}
def dims(f): return struct.unpack('>2I', f.read_bytes()[16:24])
tx = {f.stem: dims(f) for f in (RT / 'Textures').glob('*.png')}; ck('textures_resolve_and_size', maps == set(tx) and max(max(d) for d in tx.values()) <= 2048, dict(collections.Counter(map(str, tx.values()))))
ck('actor_rows', all(len(a) == 11 and a[0] in M and a[9] is True and a[10] == '' and all(math.isfinite(x) for x in a[1:9]) and min(a[5:8]) > 0 for a in A) and {a[0] for a in A} == set(M), len(A)); ck('flags', all(not (m['proxy'] and (m['nanite'] or m['cast'] or not m['collision'])) for m in M.values()), dict(solid_visible=[n for n, m in M.items() if m['collision'] and not m['proxy']]))
txt = [f for f in RT.rglob('*') if f.suffix in ('.json', '.py', '.txt', '.md', '.log', '.ps1')]; ck('no_absolute_paths', not [f.name for f in txt if any(k in f.read_text(encoding='utf-8', errors='ignore') for k in ('E:' + '/', 'E:' + '\\', 'C:' + '/', 'C:' + '\\', 'Users' + '/'))], len(txt))
# ---- coordinates, straight from the drawings' bank frame ---------------------------
def rot(x, y, a): a = math.radians(a); return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
FX, FY = rot(-293.55, -1565.98, -33.5); B = -71.5
def game(u, v): x, y = rot(np.asarray(u, float), np.asarray(v, float), B); return np.stack([FX + x, FY + y], -1)
def bank(x, y): u, v = rot(np.asarray(x, float) - FX, np.asarray(y, float) - FY, -B); return np.stack([u, v], -1)
plan = list(csv.DictReader(open(V1 / 'inputs/Planting.csv', encoding='utf-8-sig'))); k = {c.lower(): c for c in plan[0]}; PU = np.array([[float(r[k['u']]), float(r[k['v']])] for r in plan]); PG = game(PU[:, 0], PU[:, 1]); tree = [a for a in A if a[0][-3:-1] == '_L' and a[0][-1].isdigit()]; TG = np.array([a[1:4] for a in tree])
d = np.array([np.hypot(*(TG[:, :2] - p).T).min() for p in PG]); ck('stems_match_Planting_csv', len(tree) == len(plan) and d.max() < .002, dict(stems=len(tree), max_m=float(d.max())))
def place(n, a, step=1): p = geo[n][::step] * a[5:8]; c, s = math.cos(math.radians(a[4])), math.sin(math.radians(a[4])); return np.column_stack([p[:, 0] * c - p[:, 1] * s + a[1], p[:, 0] * s + p[:, 1] * c + a[2], p[:, 2] + a[3]])
class Field:
    """Height lookup on a triangle soup, by a 4 m bin grid."""
    def __init__(s, P, F, box): q = P[F][:, :, :2]; k = (q[:, :, 0].max(1) > box[0]) & (q[:, :, 0].min(1) < box[2]) & (q[:, :, 1].max(1) > box[1]) & (q[:, :, 1].min(1) < box[3]); s.t = P[F[k]].astype(float); s.b = collections.defaultdict(list); lo = np.floor(s.t[:, :, :2].min(1) / 4).astype(int); hi = np.floor(s.t[:, :, :2].max(1) / 4).astype(int); [s.b[(i, j)].append(n) for n in range(len(s.t)) for i in range(lo[n, 0], hi[n, 0] + 1) for j in range(lo[n, 1], hi[n, 1] + 1)]
    def __call__(s, xy):
        out = np.full(len(xy), np.nan)
        for i, p in enumerate(xy):
            t = s.t[s.b.get((math.floor(p[0] / 4), math.floor(p[1] / 4)), [])]
            if not len(t): continue
            a, b, c = t[:, 0], t[:, 1], t[:, 2]; den = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); den = np.where(den == 0, 1e-30, den); l1 = ((p[0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (p[1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / den; l2 = ((b[:, 0] - a[:, 0]) * (p[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (p[0] - a[:, 0])) / den; ok = (l1 >= -1e-6) & (l2 >= -1e-6) & (l1 + l2 <= 1 + 1e-6)
            if ok.any(): out[i] = (a[:, 2] + l1 * (b[:, 2] - a[:, 2]) + l2 * (c[:, 2] - a[:, 2]))[ok].max()
        return out
P = []; F = []; n0 = 0
for a in A:
    if '_Ground_' in a[0]: v, f, *_ = read(S / (a[0] + '.regia')); c, s = math.cos(math.radians(a[4])), math.sin(math.radians(a[4])); p = v['pos'].astype(float); P.append(np.column_stack([p[:, 0] * c - p[:, 1] * s + a[1], p[:, 0] * s + p[:, 1] * c + a[2], p[:, 2] + a[3]])); F.append(f[:, :3] + n0); n0 += len(p)
P = np.concatenate(P); F = np.concatenate(F); box = (*P[:, :2].min(0), *P[:, :2].max(0)); mine = Field(P, F, box)
cop = np.loadtxt(V1 / 'inputs/Coppice.csv', delimiter=',', skiprows=1); zc = -34.2 + cop[:, 3]; xy = game(cop[:, 1], cop[:, 2]); e = mine(xy) - zc; ck('ride_level_matches_Coppice_csv', np.nanmax(np.abs(e)) < .02 and np.isnan(e).mean() < .02, dict(max_m=round(float(np.nanmax(np.abs(e))), 4), stations=len(e), off_mesh=int(np.isnan(e).sum())))
e = TG[:, 2] - mine(TG[:, :2]); ck('stems_on_exported_ground', np.nanmax(np.abs(e)) < .02 and not np.isnan(e).any(), round(float(np.nanmax(np.abs(e))), 4)); ent = game(217., -688.5); ck('farm_entry', abs(float(mine(ent[None] + game(0, .02) - game(0, 0))[0]) - (-34.2 + 57.1745)) < .02, dict(x=round(float(ent[0]), 3), y=round(float(ent[1]), 3), z=round(-34.2 + 57.1745, 4)))
# ---- the way stays open: placed vertices against every reserved width --------------------
sys.path.insert(0, str(V1 / 'src')); import common as K
def g(L): return game(L[:, 0] + 201., -688.5 - L[:, 1])
LN = {'Ride': (g(K.DXY), 2., 3.5), 'Straight': (g(np.stack([np.full(400, 16.), np.linspace(-31.5, 0, 400)], 1)), 2., 3.6), 'Pack': (g(K.PACK), 2., 3.5)}; LN.update({n: (g(K.path_line(v, .1)), 2. if n == 'Summit' else .8, 3.6 if n == 'Summit' else 2.4) for n, v in K.GROVE['paths'].items()}); low = {}; tall = {}
for n, (L, hw, need) in LN.items():
    zl = mine(L[::5]); lv = L[::5]; bn = collections.defaultdict(list); [bn[tuple(q)].append(i) for i, q in enumerate(np.floor(lv / 8).astype(int))]
    for a in A:
        if '_Ground' in a[0]: continue
        r = max(np.hypot(geo[a[0]][:, 0], geo[a[0]][:, 1]).max() * a[5], .1) if a[0] not in low else low[a[0]] * a[5]; low.setdefault(a[0], r / a[5]); c = math.floor(a[1] / 8), math.floor(a[2] / 8); R = int((r + hw) // 8 + 1); J = [i for i_ in range(c[0] - R, c[0] + R + 1) for j_ in range(c[1] - R, c[1] + R + 1) for i in bn.get((i_, j_), ())]
        if not J: continue
        Q = lv[J]; dd = np.hypot(*(Q - a[1:3]).T)
        if dd.min() > r + hw: continue
        near = dd < r + hw + 1; Q = Q[near]; z = zl[J][near]; p = place(a[0], a); p = p[p[:, 2] < np.nanmax(z) + need + .5]
        if not len(p): continue
        for s in range(0, len(p), 4000): q = p[s:s + 4000]; D = ((q[:, None, :2] - Q[None])**2).sum(-1); j = D.argmin(1); ok = D[np.arange(len(q)), j] < hw * hw; h = q[ok, 2] - z[j[ok]]; h = h[(h > .45) & (h < need)]; (len(h) and tall.setdefault(f'{n}|{a[0]}', []).append(round(float(h.min()), 2)))
ck('reserved_widths_open', not tall, {k_: v[:3] for k_, v in list(tall.items())[:8]} or 'nothing between 0.45 m and the clear height, on 8 routes')
lim = sorted((min(np.hypot(*(LN[n][0] - a[1:3]).T).min() for n in LN), a[0]) for a in A if a[0].endswith('_Trunk')); ck('nearest_trunk_to_a_route', lim[0][0] > .8, [round(lim[0][0], 2), lim[0][1]])
# ---- neighbours, read only -----------------------------------------------------------------
foot = json.loads((RT / 'Reports/GroundFootprint.json').read_text()); outer = np.array(max((l for l in foot['loops'] if l['kind'] == 'outer'), key=lambda l: l['area_m2'])['points'])
def inside(p, poly): a = poly; b = np.roll(poly, -1, 0); return (((a[None, :, 1] > p[:, None, 1]) != (b[None, :, 1] > p[:, None, 1])) & (p[:, None, 0] < (b - a)[None, :, 0] * (p[:, None, 1] - a[None, :, 1]) / np.where((b - a)[None, :, 1] == 0, 1e-30, (b - a)[None, :, 1]) + a[None, :, 0])).sum(1) % 2 == 1
if 'city' in arg:
    D = arg['city'] / 'District/Art/Scene'; v, f, *_ = read(D / 'Sykai.regia'); sk = Field(v['pos'].astype(float), f[:, :3], box); e = outer[::2, 2] - sk(outer[::2, :2]); s = P[np.random.default_rng(1).permutation(len(P))[:6000]]; i = s[:, 2] - sk(s[:, :2])
    res['existing_Sykai_surface'] = dict(edge_step_m=dict(min=round(float(np.nanmin(e)), 3), max=round(float(np.nanmax(e)), 3), mean_abs=round(float(np.nanmean(np.abs(e))), 4)), inside_m=dict(min=round(float(np.nanmin(i)), 3), max=round(float(np.nanmax(i)), 3), within_2cm=round(float((np.abs(i) < .02).mean()), 3))); print('note existing_Sykai_surface', res['existing_Sykai_surface'])
    ow = json.loads((D / 'world.json').read_text(encoding='utf-8')); hit = collections.defaultdict(list); cand = [a for a in ow['actors'] if box[0] < a[1] < box[2] and box[1] < a[2] < box[3] and not ow['meshes'][a[0]]['proxy']]; q = inside(np.array([a[1:3] for a in cand]), outer[:, :2])
    for a, z in zip(cand, q):
        if z: t = [min(np.hypot(*(LN[n][0] - a[1:3]).T).min() - LN[n][1] for n in LN), float(np.hypot(*(TG[:, :2] - a[1:3]).T).min())]; b = bank(a[1], a[2]); hit[a[0]].append(dict(u=round(float(b[0]), 2), v=round(float(b[1]), 2), game=[round(x, 3) for x in a[1:4]], beyond_reserve_m=round(t[0], 2), nearest_new_stem_m=round(t[1], 2)))
    (RT / 'Reports/ExistingInside.json').write_text(json.dumps(hit, indent=1)); res['existing_actors_inside'] = {n: len(v) for n, v in hit.items()}; print('note existing actors inside', res['existing_actors_inside']); print('note bushes in a reserve', [(n, x['u'], x['v'], x['beyond_reserve_m']) for n, v in hit.items() if 'Bush' in n for x in v if x['beyond_reserve_m'] < 0]); print('note tight stems', sorted((x['nearest_new_stem_m'], n) for n, v in hit.items() for x in v)[:6]); ck('no_name_clash_with_city', not (set(M) & set(ow['meshes'])) and not (set(w['materials']) & set(ow['materials'])), 0)
if 'orchard' in arg:
    o = json.loads((arg['orchard'] / 'Orchard.json').read_text()); q = [(h['id'], [h['x'], h['y']]) for h in o['houses']] + [(t['id'], [t['x'], t['y']]) for t in o['trees']]; e = {n: round(float(np.hypot(*(TG[:, :2] - p).T).min()), 1) for n, p in q}; e2 = {t['name']: round(min(float(np.hypot(*(outer[:, :2] - p[:2]).T).min()) for p in t['xyz'][::5]), 1) for t in o['paths']}; ck('orchard_clear', min(e.values()) > 30 and not inside(np.array([p for _, p in q]), outer[:, :2]).any(), dict(nearest_woodland_stem_m=e, path_to_woodland_ground_m=e2))
    lim = json.loads((arg['orchard'] / 'FieldLimits.json').read_text()); area = 0.; gap = 1e9; step = .5
    for poly in lim['active_polygons']:
        s = np.array(poly['shell']); gap = min(gap, min(float(np.hypot(*(outer[:, :2] - p).T).min()) for p in s[::4])); lo = np.maximum(s.min(0), outer[:, :2].min(0)); hi = np.minimum(s.max(0), outer[:, :2].max(0))
        if (hi > lo).all(): X, Y = np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)); p = np.column_stack([X.ravel(), Y.ravel()]); area += sum(int((inside(c, s) & inside(c, outer[:, :2])).sum()) for c in np.array_split(p, max(1, len(p) // 2000))) * step * step
    ck('meadow_overlap', area == 0, dict(overlap_m2=area, nearest_edge_m=round(gap, 2)))
(RT / 'Reports/Check.json').write_text(json.dumps(dict(failed=bad, results=res), indent=1)); print('SUMMARY', dict(passed=sum(r.get('ok', False) for r in res.values() if 'ok' in r), failed=bad)); sys.exit(bool(bad))
