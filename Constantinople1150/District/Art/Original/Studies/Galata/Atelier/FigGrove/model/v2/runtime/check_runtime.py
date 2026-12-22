"""Check the written runtime files. Needs Python 3 and numpy only, and reads nothing from Blender.
  python check_runtime.py [--terrain <current terrain .regia>] [--paths <woodland inputs folder>]
The two options compare with files outside this folder and only read them. Result: CheckReport.json."""
import csv, hashlib, json, math, os, re, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'Source')); sys.dont_write_bytecode = True
import ground as G
opt = lambda k: sys.argv[sys.argv.index(k)+1] if k in sys.argv else None
VERTEX = np.dtype([('p', '<3f4'), ('n', '<3f4'), ('uv', '<2f4'), ('d', '<2f4'), ('c', '4u1')]); W = json.load(open(os.path.join(HERE, 'Scene', 'world.json'), encoding='utf8')); D = G.D
out = []; info = {}
def check(name, ok, **k): out.append(dict(check=name, passed=bool(ok), **k)); print('ok  ' if ok else 'FAIL', name, k if k else '', flush=True)
def load(path):
    b = open(path, 'rb').read(); magic, nv, nf, nm = struct.unpack('<4i', b[:16]); assert magic == 115023 and len(b) == 16+nv*44+nf*16, path
    return b, np.frombuffer(b, VERTEX, nv, 16), np.frombuffer(b, '<i4', nf*4, 16+nv*44).reshape(-1, 4), nm
# Independent inverse of the placement: game -> bank -> plot.
def spin(x, y, a): a = math.radians(a); return x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a)
FX, FY = spin(-293.55, -1565.98, -33.5)
def plot(x, y, z=0.): u, v = spin(np.asarray(x, float)-FX, np.asarray(y, float)-FY, 71.5); return u-201, -688.5-v, np.asarray(z, float)+34.2-57.47
def bank_game(u, v): x, y = spin(u, v, -71.5); return x+FX, y+FY
def worldpts(name, row):
    p = DATA[name][0]['p'].astype(float)*row[5:8]; a = math.radians(row[4]); return np.stack([p[:, 0]*math.cos(a)-p[:, 1]*math.sin(a)+row[1], p[:, 0]*math.sin(a)+p[:, 1]*math.cos(a)+row[2], p[:, 2]+row[3]], 1)

# --- files and records
S = os.path.join(HERE, 'Scene'); T = os.path.join(HERE, 'Textures'); DATA = {}; inward = 0; tris = 0; unit = 0; worst = {}
files = {f[:-6] for f in os.listdir(S) if f.endswith('.regia')}; check('one .regia per mesh record', files == set(W['meshes']), count=len(files))
errs = []; soft = []
for n, m in W['meshes'].items():
    b, V, F, nm = load(os.path.join(S, n+'.regia')); DATA[n] = (V, F); h = dict(m); have = h.pop('hash')
    if hashlib.sha256(json.dumps(h, sort_keys=True).encode()+b).hexdigest() != have: errs.append(n+' hash')
    if nm != len(m['materials']) or set(np.unique(F[:, 3])) != set(range(nm)): errs.append(n+' slots')
    if len(F) != m['triangles'] or F[:, :3].min() < 0 or F[:, :3].max() >= len(V): errs.append(n+' indices')
    if abs(np.array(m['bbox'])-[V['p'].min(0), V['p'].max(0)]).max() > 6e-5: errs.append(n+' bbox')
    if not all(np.isfinite(V[k]).all() for k in ('p', 'n', 'uv', 'd')) or abs(np.linalg.norm(V['n'], axis=1)-1).max() > 1e-3: errs.append(n+' normals')
    P = V['p'].astype(float); c = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); d = np.einsum('ij,ij->i', c, V['n'][F[:, :3]].astype(float).mean(1)); area = np.linalg.norm(c, axis=1)
    if (area**2 <= 1e-16).any(): errs.append(n+' sliver')
    k = float(area[d >= 0].sum()/area.sum()); tris += len(F); inward += int((d >= 0).sum())
    if k > .002: soft.append((n, round(k, 4)))
check('headers, hashes, bounds, indices, slots, unit normals, no slivers', not errs, problems=errs)
check('winding: face cross dot normal is negative', not [s for s in soft if 'Leaves' not in s[0] and 'Growth' not in s[0]], wrong_way_triangles=inward, of=tris, over_0_2_percent_by_area=soft)
used = {k for m in W['meshes'].values() for k in m['materials']}; check('materials all present and used', used == set(W['materials']), count=len(used))
tex = {r[k]: k for r in W['materials'].values() for k in ('colorMap', 'normalMap', 'armMap') if k in r}; pngs = {f[:-4] for f in os.listdir(T) if f.endswith('.png')}; dims = {}
for f in pngs: h = open(os.path.join(T, f+'.png'), 'rb').read(33); dims[f] = struct.unpack('>II', h[16:24]); assert h[:8] == b'\x89PNG\r\n\x1a\n'
check('textures all present and used, 2048 px or less', set(tex) == pngs and max(max(v) for v in dims.values()) <= 2048, count=len(pngs))
names = list(W['meshes'])+list(W['materials'])+list(pngs); check('names start GT_F_, ASCII, under 55 characters', all(k.startswith('GT_F_') and k.isascii() and len(k) < 55 for k in names), longest=max(map(len, names)))
check('actor rows', all(len(r) == 11 and r[0] in W['meshes'] and r[9] is True and r[10] == '' and all(math.isfinite(v) for v in r[1:9]) and min(r[5:8]) > 0 for r in W['actors']) and {r[0] for r in W['actors']} == set(W['meshes']), rows=len(W['actors']))
leak = [f for d, _, fs in os.walk(HERE) for f in fs if f.endswith(('.json', '.py', '.ps1', '.txt')) and f != 'check_runtime.py' and re.search(r'\b[A-Za-z]:[\\/]|[Uu]sers[\\/]', open(os.path.join(d, f), encoding='utf8', errors='replace').read())]; check('no absolute paths in the runtime text files', not leak, files=leak)
check('master unchanged', hashlib.sha256(open(os.path.join(ROOT, 'SpringLane_Farm_v2.blend'), 'rb').read()).hexdigest() == W['master'])
fol = [k for k, r in W['materials'].items() if r.get('foliage')]; check('foliage is two-sided', all(W['materials'][k].get('both') for k in fol), materials=fol)

# --- placement against the drawings
row = {r[0]: r for r in W['actors']}
def at(n): r = row[n]; x, y, z = plot(*r[1:4]); return float(x), float(y), float(z), r[4]
e = {}
for k in ('C1', 'C2', 'C3'):
    f = D['features'][k]; x, y, z, a = at(f'GT_F_Cottage_{k}_Walls'); e[k] = [round(math.dist((x, y, z), f['pivot_v2_XYZ']), 5), round((a+71.5+f['yaw_deg']+180) % 360-180, 4)]
check('cottage pivots and angles match Dimensions.json', all(v[0] < .001 and abs(v[1]) < .001 for v in e.values()), metres_and_degrees_off=e)
P = worldpts('GT_F_Villa_LowerWalls', row['GT_F_Villa_LowerWalls']); x, y, z = plot(*P.T); r = D['features']['house']['xyxy']; got = [float(v) for v in (x.min(), y.min(), x.max(), y.max())]; check('villa walls lie on the drawn rectangle (quoins and plinth project)', max(abs(np.subtract(got, r))) < .09, drawn=r, got=[round(v, 3) for v in got])
P = worldpts('GT_F_Spring_WaterSurface', row['GT_F_Spring_WaterSurface']); x, y, z = plot(*P.T); r = D['features']['trough']['xyxy']; check('water lies inside the drawn trough', x.min() > r[0] and x.max() < r[2] and y.min() > r[1] and y.max() < r[3], z=round(float(z.mean()), 3))
doors = json.load(open(os.path.join(HERE, 'Doors.json')))['leaves']; hinge = {'GT_F_'+l['name'][3:]: l for l in json.load(open(os.path.join(ROOT, 'Export', 'Hinges.json')))['leaves']}; w = max(math.dist([float(v) for v in plot(*l['pin'])], hinge[l['object']]['pin_xyz']) for l in doors)
placed = {(r[0], *[round(v, 3) for v in r[1:4]], round(r[4] % 360, 1)) for r in W['actors']}; check('door, shutter and hurdle pins match the hinge list; all placed open', len(doors) == len(hinge) and w < .001 and all((l['mesh'], *[round(v, 3) for v in l['pin']], round(l['yaw_open'] % 360, 1)) in placed for l in doors), leaves=len(doors), max_off_m=round(w, 5))
info['corners_game_xy'] = {k: [round(float(v), 3) for v in bank_game(*q)] for k, q in dict(front_left=(201, -688.5), front_right=(233, -688.5), rear_left=(201, -717.5), rear_right=(233, -717.5), lane_mouth=(217, -688.5), centre=(217, -703)).items()}

# --- height sampler
class Heights:
    """Highest surface under (x, y) in plot metres, optionally below a ceiling."""
    def __init__(s, tri, cell=.25):
        c = np.cross(tri[:, 1]-tri[:, 0], tri[:, 2]-tri[:, 0]); s.t = tri[abs(c[:, 2]) > 1e-9]; s.cell = cell; s.b = {}
        lo = np.floor(s.t[:, :, :2].min(1)/cell).astype(int); hi = np.floor(s.t[:, :, :2].max(1)/cell).astype(int)
        for i, (a, b) in enumerate(zip(lo, hi)):
            for u in range(max(a[0], -8), min(b[0], 140)+1):
                for v in range(max(a[1], -8), min(b[1], 130)+1): s.b.setdefault((u, v), []).append(i)
    def __call__(s, x, y, top=99.):
        k = s.b.get((math.floor(x/s.cell), math.floor(y/s.cell)))
        if not k: return math.nan
        t = s.t[k]; a, b, c = t[:, 0], t[:, 1], t[:, 2]; d = (b[:, 1]-c[:, 1])*(a[:, 0]-c[:, 0])+(c[:, 0]-b[:, 0])*(a[:, 1]-c[:, 1]); u = ((b[:, 1]-c[:, 1])*(x-c[:, 0])+(c[:, 0]-b[:, 0])*(y-c[:, 1]))/d; v = ((c[:, 1]-a[:, 1])*(x-c[:, 0])+(a[:, 0]-c[:, 0])*(y-c[:, 1]))/d
        q = (u > -1e-5) & (v > -1e-5) & (u+v < 1+1e-5); z = (u*a[:, 2]+v*b[:, 2]+(1-u-v)*c[:, 2])[q]; z = z[z < top]; return float(z.max()) if len(z) else math.nan
def tri(name):
    r = row[name]; x, y, z = plot(*worldpts(name, r).T); return np.stack([x, y, z], 1)[DATA[name][1][:, :3]]
grd = Heights(np.concatenate([tri(n) for n in W['meshes'] if n.startswith('GT_F_Ground_')])); hull = tri('GT_F_Collision'); col = Heights(np.concatenate([hull, tri('GT_F_EavesDrains')]+[tri(n) for n in W['meshes'] if n.startswith('GT_F_Ground_')]))
edge = [(x, y) for x in np.arange(.0, 32.01, .5) for y in (0., 29.)]+[(x, y) for y in np.arange(.5, 28.6, .5) for x in (0., 32.)]; d = [grd(min(max(x, .001), 31.999), min(max(y, .001), 28.999))-float(G.raw(x, y)) for x, y in edge]; check('ground edge equals the shared farm datum', np.nanmax(np.abs(d)) < .002 and not np.isnan(d).any(), samples=len(d), max_mm=round(float(np.max(np.abs(d)))*1000, 2))
q = np.random.default_rng(3).uniform((.1, .1), (31.9, 28.9), (4000, 2)); d = np.array([grd(*p) for p in q])-G.meshed(q[:, 0], q[:, 1]); cut = np.isnan(d); under = np.minimum(G.dwalls(q[:, 0], q[:, 1]), G.drect(q[:, 0], q[:, 1], D['features']['stair foot landing']['xyxy'])) < .02; nofloor = [tuple(round(float(v), 2) for v in p) for p in q[cut] if math.isnan(col(*p, top=1.))]
check('ground follows the finished grade; it is cut only under buildings, terrace and stair landing, where a collision floor exists', not (cut & ~under).any() and not nofloor and np.nanquantile(abs(d), .99) < .012, p99_mm=round(float(np.nanquantile(abs(d), .99))*1000, 1), cut_samples=int(cut.sum()), outside=int((cut & ~under).sum()), without_floor=nofloor[:8])

# --- walking: collision floor and clearance
sizes = json.load(open(os.path.join(HERE, 'ExportReport.json')))['collision_hull_triangles_in_order']; ends = np.cumsum(list(sizes.values())); hulls = []; check('collision hulls accounted for', ends[-1] == len(hull), hulls=len(sizes))
for name, g1, k in zip(sizes, ends, sizes.values()):
    t = hull[g1-k:g1]; n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; cen = t.reshape(-1, 3).mean(0); n *= np.where(np.einsum('ij,ij->i', n, t[:, 0]-cen) < 0, -1, 1)[:, None]; hulls.append((name, n, np.einsum('ij,ij->i', n, t[:, 0])))
def blocked(x, y, z0, z1, rad):
    p = np.array([(x+rad*math.cos(a), y+rad*math.sin(a), z) for a in np.arange(8)*math.pi/4 for z in np.arange(z0, z1+.01, .1)]+[(x, y, z) for z in np.arange(z0, z1+.01, .1)]); return [h for h, n, o in hulls if (p@n.T < o-1e-4).all(1).any()]
def line(P, s=.2):
    P = [np.array(p[:2], float) for p in P]; return [tuple(a+(b-a)*t) for a, b in zip(P, P[1:]) for t in np.arange(0, 1, s/max(np.linalg.norm(b-a), s))]+[tuple(P[-1])]
inside = lambda L: [p for p in L if .01 < p[0] < 31.99 and .01 < p[1] < 28.99]
routes = {'through lane, 3.6 m wide and high': (inside(line(G.THROUGH)), 1.8, 3.6), 'foot lane, 1.44 m (the plane tree hull is wider than the bark)': (inside(line(G.FOOT, .05)), .72, 2.2), 'branch, horse': (line(G.BRANCH), .9, 2.6), 'led horse': (line(G.LEAD), .55, 2.3), 'turning circle, horse': ([(G.TURN[0]+3.4*math.cos(a), G.TURN[1]+3.4*math.sin(a)) for a in np.arange(0, 6.28, .06)], 1.05, 2.7), 'trough spur, up to the trough': ([p for p in line(G.SPUR) if G.drect(*p, D['features']['trough']['xyxy']) > .36], .35, 1.9)}
for k, L in G.CLINK: routes['threshold link '+k] = (line(L), .35, 1.9)
for n, (L, rad, high) in routes.items():
    zs = [col(*p, top=float(G.surface(*p))+.5) for p in L]; hit = [(*[round(float(v), 2) for v in p], *b) for p, z in zip(L, zs) if (b := blocked(*p, z+.35, z+high, rad))]; st = max([abs(b-a) for a, b in zip(zs, zs[1:])] or [0]); check('clear: '+n, not hit and not np.isnan(zs).any() and st < .2, points=len(L), largest_step_m=round(st, 3), hits=hit[:4])
v = tri('GT_F_PlaneTree_Wood').reshape(-1, 3); z = v[:, 2]-G.surface(v[:, 0], v[:, 1]); v = v[(z > .1) & (z < 2.2)]; near = float(G.dline(v[:, 0], v[:, 1], G.FOOT).min()); check('visible trunk stays outside the 1.60 m foot lane', near >= .8, from_centreline_m=round(near, 3))
# Through each doorway: 0.7 m outside to 0.7 m inside at the opening centre, person 0.44 m wide.
sched = {l['schedule_index']: l for l in json.load(open(os.path.join(ROOT, 'Export', 'Hinges.json')))['leaves'] if l['kind'] == 'door'}; info['doorways'] = {}
def through(name, c, d, floor):
    L = [(c[0]+d[0]*t, c[1]+d[1]*t) for t in np.arange(-.7, .75, .05)]; zs = [col(*p, top=floor+.45) for p in L]; hit = [(round(-.7+.05*i, 2), *b) for i, (p, z) in enumerate(zip(L, zs)) if (b := blocked(*p, z+.35, z+1.7, .22))]; st = max(abs(b-a) for a, b in zip(zs, zs[1:])); info['doorways'][name] = dict(largest_step_m=round(st, 3), floor_inside_m=round(zs[-1]-floor, 3)); check('doorway open: '+name, not hit and st < .25 and abs(zs[-1]-floor) < .05, largest_step_m=round(st, 3), hits=hit)
for k in ('C1', 'C2', 'C3'): f = D['features'][k]; n = np.array(f['world_normal_XY']); through(k, np.array(f['door_XYZ'][:2]), -n, f['base_Z'])
through('villa store arch', np.array((21.45, 18.5)), (0, 1), .26); through('villa service door', np.array((25.35, 18.5)), (0, 1), .26)
L = line([(19., 15.6), (19., 21.9)], .1); zs = [col(*p, top=.8+max(0, p[1]-16.2)*.85) for p in L]; check('stair reaches the gallery', abs(zs[-1]-3.32) < .08 and max(abs(b-a) for a, b in zip(zs, zs[1:])) < .25, top_z=round(zs[-1], 3), largest_step_m=round(max(abs(b-a) for a, b in zip(zs, zs[1:])), 3))

# --- neighbours (optional, read only)
if opt('--terrain'):
    _, V, F, _ = load(opt('--terrain')); x, y, z = plot(*V['p'].astype(float).T); t = np.stack([x, y, z], 1)[F[:, :3]]; lo, hi = t[:, :, :2].min(1), t[:, :, :2].max(1); t = t[(hi[:, 0] > -8) & (lo[:, 0] < 40) & (hi[:, 1] > -8) & (lo[:, 1] < 37)]; ter = Heights(t, 1.)
    g = [(x, y) for x in np.arange(.01, 32, .5) for y in np.arange(.01, 29, .5)]; e = np.array([ter(*p) for p in g]); r = np.array([float(G.raw(*p)) for p in g]); f = np.array([grd(*p) for p in g]); check('existing terrain agrees with the shared farm datum', np.nanmax(abs(e-r)) < .05 and not np.isnan(e).any(), samples=len(g), min_mm=round(float((e-r).min())*1000, 1), max_mm=round(float((e-r).max())*1000, 1), mean_mm=round(float((e-r).mean())*1000, 1))
    k = np.array([p[0] < .1 or p[0] > 31.4 or p[1] < .1 or p[1] > 28.4 for p in g]); info['existing_terrain_vs_finished_ground'] = dict(note='Existing terrain must be cut or hidden inside the 32 x 29 m plot', existing_above_percent=round(float((e > f+.002)[~np.isnan(f)].mean()*100), 1), existing_highest_above_mm=round(float(np.nanmax(e-f))*1000), finished_highest_above_mm=round(float(np.nanmax(f-e))*1000)); info['existing_terrain_vs_ground_edge_mm'] = [round(float(v)*1000, 1) for v in ((e-f)[k].min(), (e-f)[k].max())]
if opt('--paths'):
    P = opt('--paths'); s = [(r['name'], float(r['u']), float(r['v']), float(r['z'])) for r in csv.DictReader(open(os.path.join(P, 'GrovePaths.csv')))]; near = [(n, u-201, -688.5-v, z-57.47) for n, u, v, z in s if 200.9 < u < 233.1 and -717.6 < v < -688.4]; e = [(n, round(x, 2), round(y, 2), round((z-grd(min(max(x, .01), 31.99), min(max(y, .01), 28.99)))*1000, 1)) for n, x, y, z in near]
    info['woodland_path_points_on_plot__name_X_Y_and_mm_above_farm'] = e; exit_ = G.THROUGH[-1]; top = [q for q in near if q[2] > 28.9]; check('north lane exit meets the woodland path', bool(top) and min(math.dist(q[1:3], exit_) for q in top) < .3, farm_exit=exit_, woodland=[(q[0], round(q[1], 2), round(q[2], 2)) for q in top])
    R = [[float(v) for v in r] for r in list(csv.reader(open(os.path.join(P, 'RidgeRoad.csv'))))[1:]]; info['ridge_road_start_bank_uvh'] = R[0][1:4]; check('ridge road starts on the axis of the south lane mouth', abs(R[0][1]-(201+G.THROUGH[0][0])) < .3, road_u=R[0][1], lane_u=201+G.THROUGH[0][0], gap_m=round(R[0][2]+688.5, 2))
ok = all(c['passed'] for c in out); json.dump(dict(all_passed=ok, passed=sum(c['passed'] for c in out), total=len(out), checks=out, information=info), open(os.path.join(HERE, 'CheckReport.json'), 'w', newline='\n'), indent=1, default=lambda v: v.item() if hasattr(v, 'item') else str(v)); print(json.dumps(info, default=str)[:3000]); print('ALL PASSED' if ok else 'SOME FAILED', len(out)); sys.exit(not ok)
