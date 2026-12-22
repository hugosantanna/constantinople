"""Export the frozen woodland master to the project's .regia format. The master is opened read-only and never saved.
usage: blender --background --factory-startup --disable-autoexec ../../Woodland_Coppice_Master.blend --threads 1 --python-exit-code 1 --python export.py"""
import sys, collections
from pathlib import Path
HERE = Path(__file__).resolve().parent; RT = HERE.parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE), str(RT.parent / 'src')]
from regia import *
import bpy
import common as K
OUT = RT / 'Scene'; TEX = RT / 'Textures'; REP = RT / 'Reports'
for d in (OUT, TEX, REP):
    d.mkdir(exist_ok=True)
    for f in d.iterdir():
        if f.suffix in ('.regia', '.png') and f.name.startswith('GT_W_'): f.unlink()
SHA = hashlib.sha256((RT.parent / 'Woodland_Coppice_Master.blend').read_bytes()).hexdigest()
meshes = {}; materials = {}; actors = []; info = {}; LUM = np.array([.2126, .7152, .0722])
def say(*a): print('EXPORT', *a, flush=True)

# ---- textures and plain materials ------------------------------------------
def raw(n):
    """Stored bytes as 0..1, row 0 at v = 0."""
    im = bpy.data.images[n + '.png']; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h, w, 4)[..., :3]
def save_tex(name, a, normal=False):
    a = a.copy()
    if normal: a[..., 1] = 1 - a[..., 1]   # OpenGL to DirectX green
    png(TEX / (name + '.png'), np.round(np.clip(a, 0, 1)[::-1] * 255).astype(np.uint8)); return name
def mean(n): return dec(raw(n)).mean((0, 1))
MOSS = mean('T_Moss_D'); LEAF = dict(both=True, foliage=True)
SRC = {   # master material: name, diffuse, normal, uv scale, rough, moss mask, extra keys
    'M_Bark_Oak_Furrowed': ('GT_W_BarkOak', 'T_Bark_Oak_D', 'T_Bark_Oak_N', 1., .90, True, {}),
    'M_Bark_Hornbeam_Smooth': ('GT_W_BarkHornbeam', 'T_Bark_Hornbeam_D', 'T_Bark_Hornbeam_N', 1., .78, True, {}),
    'M_Bark_Fig_Pale': ('GT_W_BarkFig', 'T_Bark_Hornbeam_D', 'T_Bark_Hornbeam_N', 1.4, .80, True, {}),
    'M_Wood_Cut_Pale': ('GT_W_CutWood', 'T_Bark_Hornbeam_D', 'T_Bark_Hornbeam_N', 2., .80, False, {}),
    'M_Fieldstone_Lichened': ('GT_W_Fieldstone', 'T_Fieldstone_D', 'T_Fieldstone_N', 1.3, .88, True, {}),
    'M_Soil_Tilled': ('GT_W_Soil', 'T_Earth_Worn_D', 'T_Earth_Worn_N', 1., .95, False, {}),
    'M_Leaf_Oak_Summer': ('GT_W_LeafOak', 'T_Leaf_Atlas_D', None, 1., .52, False, LEAF),
    'M_Leaf_Hornbeam_Summer': ('GT_W_LeafHornbeam', 'T_Leaf_Atlas_D', None, 1., .52, False, LEAF),
    'M_Leaf_Coppice_Young': ('GT_W_LeafYoung', 'T_Leaf_Atlas_D', None, 1., .52, False, LEAF),
    'M_Leaf_Fig_Broad': ('GT_W_LeafFig', 'T_Leaf_Atlas_D', None, 1., .52, False, LEAF),
    'M_Leaf_Dry_Oak': ('GT_W_LeafDry', 'T_Leaf_Dry_D', None, 1., .52, False, dict(both=True)),
    'M_Grass_Straw': ('GT_W_Straw', 'T_Straw_D', None, 1., .52, False, LEAF),
    'M_Petal_Matte': ('GT_W_Petal', 'T_Petal_D', None, 1., .52, False, LEAF)}
done = {}; RATIO = {}; PIG = {}
def tex(n, normal=False):
    if n not in done: done[n] = save_tex('GT_W_' + n[2:], raw(n), normal)
    return done[n]
def material(src):
    n, d, nn, sc, ro, moss, ex = SRC[src]
    if src not in RATIO:
        RATIO[src] = MOSS / mean(d) if moss else np.ones(3); PIG[src] = max(1., float(RATIO[src].max()))
        r = dict(color=[round(PIG[src], 5)] * 3, rough=ro, metal=0.0, metres=[1, 1], colorMap=tex(d))
        if nn: r['normalMap'] = tex(nn, True)
        materials[n] = {**r, **ex}
    return n

# ---- meshes ------------------------------------------------------------------
def write(name, V, F, mats, **fl):
    assert name not in meshes and len(name) < 55, name
    meta, b = pack(V, F, mats, **fl); meshes[name] = meta; (OUT / (name + '.regia')).write_bytes(b); return name
def weld(V, F):
    u, inv = np.unique(V.view(np.dtype((np.void, 44))).ravel(), return_inverse=True); F = F.copy(); F[:, :3] = inv.reshape(-1)[F[:, :3]]
    return np.frombuffer(u.tobytes(), VERTEX).copy(), F
def tidy(V, F):
    """Drop slivers and unused vertices. Every face ends with its cross product against the normal."""
    a, b, c = (V['pos'][F[:, i]].astype(float) for i in range(3)); x = np.cross(b - a, c - a); ok = (x * x).sum(1) > 1e-16; F = F[ok]; x = x[ok]
    flip = (x * V['normal'][F[:, :3]].sum(1)).sum(1) > 0; F[flip] = F[flip][:, [0, 2, 1, 3]]
    used = np.unique(F[:, :3]); m = np.full(len(V), -1); m[used] = np.arange(len(used)); F[:, :3] = m[F[:, :3]]; return V[used].copy(), F, int(flip.sum())
def corners(me):
    """Reflected corner arrays of a Blender mesh, in (x, -y, z)."""
    me.calc_loop_triangles(); nl = len(me.loops); nt = len(me.loop_triangles)
    def get(seq, attr, n, t): a = np.empty(n, t); seq.foreach_get(attr, a); return a
    T = get(me.loop_triangles, 'loops', nt * 3, np.int32).reshape(-1, 3); mi = get(me.loop_triangles, 'material_index', nt, np.int32); vi = get(me.loops, 'vertex_index', nl, np.int32)
    co = get(me.vertices, 'co', len(me.vertices) * 3, np.float32).reshape(-1, 3); nr = get(me.corner_normals, 'vector', nl * 3, np.float32).reshape(-1, 3); uv = get(me.uv_layers['UVMap'].data, 'uv', nl * 2, np.float32).reshape(-1, 2); ti = get(me.color_attributes['Tint'].data, 'color', len(co) * 4, np.float32).reshape(-1, 4)
    return dict(P=co[vi] * [1, -1, 1], N=nr * [1, -1, 1], uv=uv, tint=ti[vi], vi=vi, T=T, mi=mi, src=[m.name for m in me.materials])
def build(d):
    """Material conversion of a corner set into .regia vertices and faces."""
    V = np.zeros(len(d['P']), VERTEX); V['pos'] = d['P']; V['normal'] = d['N'] / np.maximum(np.linalg.norm(d['N'], axis=1), 1e-9)[:, None]; V['rgba'] = 255
    F = np.column_stack([d['T'], np.zeros(len(d['T']), int)]); names = []
    for i, s in enumerate(d['src']):
        q = d['mi'] == i
        if not q.any(): continue
        m = material(s)
        if m not in names: names.append(m)
        F[q, 3] = names.index(m); l = np.unique(d['T'][q]); t = d['tint'][l]; a = t[:, 3:] if SRC[s][5] else 0 * t[:, 3:]
        V['rgba'][l] = tint_bytes(t[:, :3] * (1 - a + a * RATIO[s]) / PIG[s]); w = d['uv'][l] * SRC[s][3]; w = np.column_stack([w[:, 0], 1 - w[:, 1]]); V['uv'][l] = w; V['detail'][l] = w
    V, F, k = tidy(V, F); V, F = weld(V, F); return V, F, names, k
def put(name, xyz, yaw=0., s=(1., 1., 1.), cull=0.):
    actors.append([name, *[round(float(v), 5) for v in (*to_game(xyz), yaw_game(yaw), *s, cull)], True, ''])

# ---- where people go ----------------------------------------------------------
LINES = {'Ride': (K.DXY, 2.), 'Straight': (np.stack([np.full(400, 16.), np.linspace(-31.5, 0, 400)], 1), 2.), 'Pack': (K.PACK, 2.)}
LINES.update({k: (K.path_line(v, .1), 2. if k == 'Summit' else .8) for k, v in K.GROVE['paths'].items()})
def linedist(P, reserve=False):
    P = np.asarray(P, float).reshape(-1, 2); out = np.full(len(P), 1e9)
    for L, hw in LINES.values():
        L = L[::2] if len(L) > 900 else L
        for a in range(0, len(P), 2000):
            out[a:a + 2000] = np.minimum(out[a:a + 2000], np.sqrt(((P[a:a + 2000, None] - L[None])**2).sum(-1).min(1)) - (hw if reserve else 0))
    return out
def neardist(P, Q): return np.concatenate([np.sqrt(((P[a:a + 2000, None] - Q[None])**2).sum(-1).min(1)) for a in range(0, len(P), 2000)])

# ---- trees ----------------------------------------------------------------------
row = {r['id']: r for r in K.csv.DictReader(open(RT.parent / 'tables/TreeInstances.csv'))}
trees = [o for c in bpy.data.collections['30_TREES'].children for o in c.objects]; dist = linedist([o.location[:2] for o in trees]); lods = collections.Counter(); used = {}
def short(p): return ''.join(w.capitalize() if len(w) > 1 else w for w in p.split('_'))
materials['GT_W_Collision'] = dict(color=[.6, .02, .02], rough=.9, metal=0.0, metres=[1, 1])
def solid(name, obs, origin=(0, 0, 0)):
    V = []; F = []; n = 0
    for o in obs:
        me = o.data; me.calc_loop_triangles(); co = np.array([v.co for v in me.vertices]) - origin
        for t in me.loop_triangles:
            v = np.zeros(3, VERTEX); v['pos'] = co[list(t.vertices)] * [1, -1, 1]; v['normal'] = np.array(t.normal) * [1, -1, 1]; v['rgba'] = 255; V.append(v); F.append([n, n + 1, n + 2, 0]); n += 3
    V, F, _ = tidy(np.concatenate(V), np.array(F)); V, F = weld(V, F); return write(name, V, F, ['GT_W_Collision'], collision=True, proxy=True, cast=False)
for o, d in sorted(zip(trees, dist), key=lambda q: q[0]['schedule_id']):
    p = o['prototype']; r = row[o['schedule_id']]; kind = r['kind']; a = int(r['authoring_lod']); near = 6.5 if kind in ('oak', 'hornbeam') else 7.
    l = 0 if d < near or kind == 'fig' or (a == 0 and d < 12) else 2 if d > 62 else 1; lods[(kind, l)] += 1
    if (p, l) not in used:
        V, F, mt, fl = build(corners(bpy.data.meshes[f'{p}_LOD{l}'])); used[(p, l)] = write(f'GT_W_{short(p)}_L{l}', V, F, mt, nanite=True); say(used[(p, l)], len(V), len(F), 'flipped', fl)
    s = tuple(o.scale); yaw = math.degrees(o.rotation_euler.z); put(used[(p, l)], o.location, yaw, s, {'oak': 0, 'hornbeam': 0, 'fig': 320, 'stool': 260}[kind])
    if ('C', p) not in used: used[('C', p)] = solid(f'GT_W_{short(p)}_Trunk', [bpy.data.objects[f'UCX_{p}_LOD0_00']])
    put(used[('C', p)], o.location, yaw, s)
info['trees'] = {f'{k} L{l}': n for (k, l), n in sorted(lods.items())}

# ---- bank, rocks and plots --------------------------------------------------------
def site(name, o, cull, cen, **fl):
    d = corners(o.data); d['P'] = d['P'] - np.array([cen[0], -cen[1], cen[2]]); V, F, mt, _ = build(d); write(name, V, F, mt, **fl); put(name, cen, 0, cull=cull)
def centre(o): return np.round(np.mean([v.co for v in o.data.vertices], 0), 2)
for o in bpy.data.collections['20_STONE_BANK'].objects:
    c = centre(o); n = 'GT_W_Bank_' + o.name.split('_', 2)[2]; site(n, o, 240, c, nanite=True)
    solid(n + '_Block', [u for u in bpy.data.collections['80_COLLISION_UCX'].objects if u.name.startswith('UCX_' + o.name)], c); put(n + '_Block', c)
for p in ('ROCK_A', 'ROCK_B', 'ROCK_C'):
    V, F, mt, _ = build(corners(bpy.data.objects['PROTO_' + p].data)); write('GT_W_' + short(p), V, F, mt, nanite=True, collision=True)
for o in bpy.data.collections['50_ROCKY_GAPS'].objects: put('GT_W_' + short(o['prototype']), o.location, math.degrees(o.rotation_euler.z), tuple(o.scale), 180)
for k in (1, 2, 3): o = bpy.data.objects[f'PLOT_{k}_TilledBeds']; site(f'GT_W_Plot{k}_Beds', o, 300, centre(o), nanite=True)

# ---- understory -----------------------------------------------------------------------
def thin(d, keep, flat, seed, stems=False):
    """Keep a share of the leaf or blade islands and widen the rest to hold cover. With stems, thin the canes instead."""
    if keep >= 1: return d
    leaf = [i for i, s in enumerate(d['src']) if ('Leaf' in s or 'Straw' in s) != stems]; q = np.isin(d['mi'], leaf); E = d['vi'][d['T'][q]]; n = d['vi'].max() + 1; par = np.arange(n)
    while True:
        old = par.copy(); m = par[E].min(1)
        for i in range(3): np.minimum.at(par, E[:, i], m)
        par = par[par]
        if (par == old).all(): break
    ids = np.unique(par[E]); rng = np.random.default_rng(seed); ok = np.zeros(n, bool); ok[ids[rng.permutation(len(ids))[:max(1, int(round(len(ids) * keep)))]]] = True
    g = 1. if stems or seed in PLAIN else keep**-.5; P = d['P'].copy(); ln = np.unique(d['T'][q]); r = par[d['vi'][ln]]; w = np.maximum(np.bincount(r, minlength=n), 1); c = np.stack([np.bincount(r, P[ln, i], n) / w for i in range(3)], 1)
    P[ln] = c[r] + (P[ln] - c[r]) * ([g, g, 1] if flat else [g, g, g]); t = ~q; t[q] = ok[par[E[:, 0]]]; return {**d, 'P': P, 'T': d['T'][t], 'mi': d['mi'][t]}
PLAIN = set()   # seeds whose islands are thinned without widening
KEEP = {'FERN': (.55, False), 'BRAMBLE': (.42, False), 'GRASS': (.6, True), 'TURF': (.8, True), 'LITTER': (.62, False)}; proto = {}
for i, o in enumerate(o for o in bpy.data.collections['99_PROTOTYPES'].objects if '_LOD' not in o.name and 'ROCK' not in o.name):
    n = o.name[6:]
    if n.startswith('LITTER'): PLAIN.add(700 + i)
    proto[n] = thin(corners(o.data), *KEEP.get(n.split('_')[0], (1, False)), 700 + i)
    if n.split('_')[0] in ('FERN', 'BRAMBLE'):   # a lighter plant for the ones more than 9 m from a route
        far = thin(corners(o.data), .2 if n[0] == 'B' else .3, False, 700 + i); proto[n + '_FAR'] = thin(far, .45, False, 760 + i, True) if n[0] == 'B' else far; proto[n] = thin(proto[n], .75, False, 730 + i, True) if n[0] == 'B' else proto[n]
pts = {}
for o in bpy.data.collections['40_UNDERSTORY'].objects:
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', a); e = np.empty(n * 3, np.float32); me.attributes['euler'].data.foreach_get('vector', e); s = np.empty(n, np.float32); me.attributes['size'].data.foreach_get('value', s)
    pts[o['prototype']] = np.column_stack([a.reshape(-1, 3), np.degrees(e.reshape(-1, 3)[:, 2]), s]).astype(float)
def bake(items):
    """Several prototype copies (name, x, y, z, yaw, size) as one corner set."""
    out = []; src = []; k = 0
    for n, x, y, z, yw, s in items:
        d = proto[n]; c, q = math.cos(math.radians(-yw)), math.sin(math.radians(-yw)); R = np.array([[c, -q, 0], [q, c, 0], [0, 0, 1]]); mp = []
        for m in d['src']:
            if m not in src: src.append(m)
            mp.append(src.index(m))
        out.append((d['P'] @ R.T * s + [x, -y, z], d['N'] @ R.T, d['uv'], d['tint'], np.array(mp)[d['mi']], d['T'] + k)); k += len(d['P'])
    return dict(zip(('P', 'N', 'uv', 'tint', 'mi', 'T'), (np.concatenate(z) for z in zip(*out))), src=src)
CULL = {'FERN': 58, 'BRAMBLE': 85, 'GRASS': 50, 'TURF': 34, 'LITTER': 34, 'GRIT': 30, 'PEBBLE': 30, 'FLOWER': 38, 'CROP': 70}; SHADOW = {'FERN', 'BRAMBLE', 'GRASS', 'CROP'}
def single(n):
    m = 'GT_W_' + short(n)
    if m not in meshes: V, F, mt, _ = build(bake([(n, 0, 0, 0, 0, 1)])); write(m, V, F, mt, nanite=len(F) >= 64, cast=n.split('_')[0] in SHADOW)
    return m
gone = {}
for n in pts:   # nothing here can be seen from a route
    d = linedist(pts[n][:, :2]); q = d < CULL[n.split('_')[0]] + 4; gone[n] = int((~q).sum()); pts[n] = np.column_stack([pts[n], d])[q]
FAM = {'Turf': (['TURF_Trampled_A', 'TURF_Trampled_B', 'TURF_CrownTuft_C'], 5, .75, .045), 'Grass': (['GRASS_Short_A', 'GRASS_Green_B', 'GRASS_Dry_C', 'GRASS_Seedhead_D'], 5, .95, .07), 'Litter': (['LITTER_A', 'LITTER_B', 'LITTER_C'], 5, 1.05, .035),
       'Stones': (['GRIT_A', 'GRIT_B', 'PEBBLE_A', 'PEBBLE_B'], 5, 1.1, .03), 'Flowers': (['FLOWER_Yellow_A', 'FLOWER_Mallow_B'], 4, .9, .06)}   # members, clump size, reach, level tolerance
stats = {}
for fi, (fam, (names, size0, R, flat)) in enumerate(FAM.items()):
    A = np.vstack([np.column_stack([pts[n][:, :5], np.full(len(pts[n]), i)]) for i, n in enumerate(names)]); A = A[np.lexsort((A[:, 1], np.floor(A[:, 0] / .8), np.floor(A[:, 1] / 6)))]; P = A[:, :2]; free = np.ones(len(A), bool); cell = collections.defaultdict(list)
    for i, c in enumerate(np.floor(P / R).astype(int)): cell[tuple(c)].append(i)
    lim = linedist(P, True); claims = []; lone = []
    for i in range(len(A)):
        if not free[i]: continue
        c = np.floor(P[i] / R).astype(int); near = np.array([j for a in (-1, 0, 1) for b in (-1, 0, 1) for j in cell.get((c[0] + a, c[1] + b), ()) if free[j]]); d = np.hypot(*(P[near] - P[i]).T); k = np.argsort(d, kind='stable'); near = near[k][d[k] < R]; got = None
        for n in (size0, 3):
            if len(near) >= n and np.abs(A[near[:n], 2] - A[near[:n], 2].mean()).max() <= flat: got = near[:n]; break
        if got is None: lone.append(i); free[i] = False
        else: claims.append(got); free[got] = False
    rng = np.random.default_rng(4100 + fi); cnt = 0; ang = np.radians(np.arange(0, 360, 15)); rots = np.stack([np.stack([np.cos(ang), -np.sin(ang)], -1), np.stack([np.sin(ang), np.cos(ang)], -1)], -2)
    for size in sorted({len(c) for c in claims}, reverse=True):
        G = [c for c in claims if len(c) == size]; T = []
        for v, g in enumerate(rng.permutation(len(G))[:9 if size > 3 else 5]):   # each clump mesh is a real neighbourhood from the master
            c = A[G[g]].copy(); c[:, :2] -= c[:, :2].mean(0); c[:, 2] = 0; nm = f'GT_W_{fam}Clump{size}_{v}'; V, F, mt, _ = build(bake([(names[int(r[5])], *r[:5]) for r in c])); write(nm, V, F, mt, nanite=True, cast=fam == 'Grass'); T.append((nm, c[:, :2]))
        for q in G:
            c = P[q].mean(0); best = []
            for nm, off in T:
                W = np.einsum('aij,kj->aki', rots, off); D = np.sqrt(((W[:, :, None] - (P[q] - c)[None, None])**2).sum(-1)); e = np.maximum(D.min(2).max(1), D.min(1).max(1)); a = int(e.argmin()); best.append((e[a], nm, a, W[a]))
            for e, nm, a, W in sorted(best, key=lambda b: b[0]):
                if e < .62 * R and (linedist(c + W, True) >= (.72 if fam == 'Grass' else min(lim[q].min(), .55) - .03)).all(): put(nm, (*c, A[q, 2].mean() - (.022 if fam == 'Litter' else .008)), math.degrees(ang[a]), cull=CULL[names[0].split('_')[0]]); cnt += 1; break
            else: lone.extend(int(i) for i in q)
    for i in lone: n = names[int(A[i, 5])]; put(single(n), A[i, :3] - [0, 0, .018 if fam == 'Litter' else 0], A[i, 3], (A[i, 4],) * 3, CULL[n.split('_')[0]])
    stats[fam] = dict(source=len(A), clumps=cnt, singles=len(lone)); say(fam, stats[fam])
for n in pts:
    if n.split('_')[0] in ('FERN', 'BRAMBLE'):
        for r in pts[n]: put(single(n + '_FAR' if r[5] > 9 else n), r[:3], r[3], (r[4],) * 3, CULL[n.split('_')[0]])
        stats[n] = len(pts[n])
stats['Crops'] = 0
for k in (1, 2, 3):
    me = bpy.data.objects[f'SCATTER_CROP_Plot{k}'].data
    for i, v in enumerate(me.vertices): put(single('CROP_Leafy_A'), v.co, math.degrees(me.attributes['euler'].data[i].vector[2]), (me.attributes['size'].data[i].value,) * 3, CULL['CROP']); stats['Crops'] += 1
info['understory'] = stats; info['unseen_plants_dropped'] = {k: v for k, v in gone.items() if v}

# ---- ground ------------------------------------------------------------------------------
# The project material has no layered blend. The master's four-layer recipe is evaluated at fixed mask levels into aligned
# 3.6 m tiles, and the mesh is cut along those levels. Macro tone, damp and the farm join go to vertex colour.
TILE = 3.6; LV = dict(R=([.27, .39, .50, .60, .73], [0, .33, .445, .55, .665, 1.]), B=([.30, .50, .72], [0, .40, .61, 1.]), G=([.32, .60], [0, .46, .85]))
def tile2(n, octave):
    a = dec(np.tile(raw(n), (2, 2, 1)))
    if octave: b = dec(raw(n)); b = np.repeat(np.repeat(b, 2, 0), 2, 1); b = (b + np.roll(b, 1, 0) + np.roll(b, 1, 1) + np.roll(b, (1, 1), (0, 1))) / 4; a = a * .58 + b * .42
    return a.astype(np.float32)
LAY = dict(L=('Litter_Oak', True), B=('Verge_Grass', True), R=('Earth_Worn', False), G=('Gravel', False)); GD = {k: tile2(f'T_{n}_D', o) for k, (n, o) in LAY.items()}; GN = {k: np.tile(raw(f'T_{n}_N'), (2, 2, 1)) for k, (n, o) in LAY.items()}; BW = GD['L'] @ LUM.astype(np.float32); BWM = float(BW.mean())
def half(a): return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
def ground_mat(r, b, g):
    n = f'GT_W_Ground_R{r}B{b}G{g}'
    if n not in materials:
        c = GD['L']; m = GN['L']
        for k, i in (('B', b), ('R', r), ('G', g)):
            if i: f = np.clip((LV[k][1][i] - 1.6 * (BW - .13) - .36) * 3.6, 0, 1)[..., None]; c = c * (1 - f) + GD[k] * f; m = m * (1 - f) + GN[k] * f
        m = half(m) * 2 - 1; m[..., :2] *= .9; m = m / np.linalg.norm(m, axis=-1, keepdims=True); save_tex(n + '_C', enc(c if (r, b, g) in ((5, 0, 0), (0, 3, 0), (0, 0, 0)) else half(c))); save_tex(n + '_N', m * .5 + .5, True)
        materials[n] = dict(color=[GP] * 3, rough=.93, metal=0.0, metres=[1, 1], colorMap=n + '_C', normalMap=n + '_N')
    return n
me = bpy.data.objects['TERRAIN_Woodland_Finished'].data; nv = len(me.vertices)
def grab(seq, attr, n, k): a = np.empty(n * k, np.float32); seq.foreach_get(attr, a); return a.reshape(-1, k).astype(float)
co = grab(me.vertices, 'co', nv, 3); nr = grab(me.vertex_normals, 'vector', nv, 3); mk = grab(me.color_attributes['GroundMask'].data, 'color', nv, 4); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); J = np.zeros(nv); J[vi] = grab(me.uv_layers['UVJoin'].data, 'uv', len(vi), 2)[:, 0]; T = vi.reshape(-1, 3)
# Footprint: the wood, its routes, the plots and a skirt. Everything beyond stays with the existing hillside.
cs = 2.; lo = co[:, :2].min(0); dim = np.ceil((co[:, :2].max(0) - lo) / cs).astype(int); cc = lo + (np.stack(np.meshgrid(np.arange(dim[0]), np.arange(dim[1]), indexing='ij'), -1).reshape(-1, 2) + .5) * cs; stems = np.array([t.location[:2] for t in trees]); plots = np.array([v.co[:2] for k in (1, 2, 3) for v in bpy.data.objects[f'PLOT_{k}_TilledBeds'].data.vertices])
village = np.hypot(np.maximum(np.abs(cc[:, 0] - 16) - 16, 0), np.maximum(np.abs(cc[:, 1] - 14.5) - 14.5, 0)); M = ((neardist(cc, stems) < 9) | (linedist(cc) < 9) | (neardist(cc, plots) < 6) | (village < 8)).reshape(dim); out = np.zeros_like(M); out[0] = out[-1] = True; out[:, 0] = out[:, -1] = True; out &= ~M
while True:   # fill clearings that open hillside cannot reach
    n = out.copy(); n[1:] |= out[:-1]; n[:-1] |= out[1:]; n[:, 1:] |= out[:, :-1]; n[:, :-1] |= out[:, 1:]; n &= ~M
    if (n == out).all(): break
    out = n
ij = np.minimum(((co[T, :2].mean(1) - lo) / cs).astype(int), dim - 1); total = len(T); T = T[~out[ij[:, 0], ij[:, 1]]]; TK = T.copy(); say('ground kept', len(T), 'of', total)
D = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); u, first, c = np.unique(np.sort(D, 1), axis=0, return_index=True, return_counts=True); nxt = collections.defaultdict(list); loops = []
for a, b in D[first[c == 1]]: nxt[int(a)].append(int(b))
while nxt:
    s = k = next(iter(nxt)); L = [s]
    while True:
        e = nxt[k].pop()
        if not nxt[k]: nxt.pop(k)
        if e == s: break
        L.append(e); k = e
    loops.append(L)
def area(L): p = co[L, :2]; return .5 * float((p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum())
note = 'Boundary loops of the exported ground in game metres (x, y, z). Remove or hide other ground inside outer loops and outside holes. The 32 x 29 m hole is the farm.'
(REP / 'GroundFootprint.json').write_text(json.dumps(dict(note=note, loops=[dict(area_m2=round(abs(area(L)), 1), kind='outer' if area(L) > 0 else 'hole', points=np.round(to_game(co[L]), 3).tolist()) for L in sorted(loops, key=lambda L: -abs(area(L)))]), separators=(',', ':')))
att = np.column_stack([co, nr, mk, J])   # 0-2 position, 3-5 normal, 6-9 mask, 10 join
def cut(att, T, ch, t):
    """Split faces along mask = t. Shared edges get one shared vertex, so the surface stays closed."""
    s = att[T][:, :, ch] - t; pos = s > 0; k = pos.sum(1); keep = T[(k == 0) | (k == 3)]; q = np.where((k == 1) | (k == 2))[0]
    if not len(q): return att, T
    odd = np.where(k[q] == 1, pos[q].argmax(1), (~pos[q]).argmax(1)); a, b, c = T[q, odd], T[q, (odd + 1) % 3], T[q, (odd + 2) % 3]; e = np.sort(np.concatenate([np.stack([a, b], 1), np.stack([a, c], 1)]), 1); u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(-1) + len(att); x, y = att[u[:, 0]], att[u[:, 1]]
    f = np.clip((t - x[:, ch]) / (y[:, ch] - x[:, ch]), .02, .98)[:, None]; new = x + (y - x) * f; new[:, ch] = t; p, r = inv[:len(q)], inv[len(q):]; return np.vstack([att, new]), np.vstack([keep, np.stack([a, p, r], 1), np.stack([p, b, c], 1), np.stack([p, c, r], 1)])
for ch, k in ((6, 'R'), (8, 'B'), (7, 'G')):
    for t in LV[k][0]: att, T = cut(att, T, ch, t)
m3 = att[T].mean(1); r = np.searchsorted(LV['R'][0], m3[:, 6]); b = np.searchsorted(LV['B'][0], m3[:, 8]); g = np.searchsorted(LV['G'][0], m3[:, 7]); b[r == 5] = 0; q = g > 0; r[q] = np.where(r[q] >= 3, 5, 0); b[q] = 0; g[r == 5] = 0; b[(r == 1) | (r == 2)] = np.minimum(b[(r == 1) | (r == 2)], 2); b[r >= 3] = np.minimum(b[r >= 3], 1)   # merge the rare steps
ar = np.linalg.norm(np.cross(att[T[:, 1], :3] - att[T[:, 0], :3], att[T[:, 2], :3] - att[T[:, 0], :3]), axis=1) / 2; key = np.stack([r, b, g], 1)
eb = dec(raw('T_Earth_Worn_D')) @ LUM; w = 24; q = np.pad(np.pad(eb, w, 'wrap').cumsum(0).cumsum(1), ((1, 0), (1, 0))); w = 2 * w + 1; eb = (q[w:, w:] - q[:-w, w:] - q[w:, :-w] + q[:-w, :-w]) / w**2; h, wd = eb.shape   # soft macro tone
X, Y = att[:, 0], att[:, 1]; Jv = att[:, 10]; macro = eb[np.floor(Y / 17 * h).astype(int) % h, np.floor(X / 17 * wd).astype(int) % wd] * 1.9 + .62; macro = macro + Jv * (1 - macro)
def cover(m): return np.clip((m - 1.6 * (BWM - .13) - .36) * 3.6, 0, 1)[:, None]
wE = cover(att[:, 6]); wV = (1 - wE) * cover(att[:, 8]); lift = 1 + Jv[:, None] * (wE * (np.array([1.58, 1.75, 1.72]) - 1) + wV * (np.array([1.95, 1.65, 2.17]) - 1)); tone = macro[:, None] * lift * (1 - att[:, 9:10] * (1 - np.array([.40, .355, .325]))); GP = round(float(tone.max()), 4)
G = np.zeros(len(att), VERTEX); n = att[:, 3:6] * [1, -1, 1]; G['normal'] = n / np.linalg.norm(n, axis=1)[:, None]; G['uv'] = np.column_stack([X / TILE, 1 - Y / TILE]); G['detail'] = np.column_stack([X, -Y]); G['rgba'] = tint_bytes(tone / GP); use = collections.Counter(); ck = np.floor(att[T, :2].mean(1) / 72).astype(int); gt = 0
def tag(c): return ''.join(('N' if x < 0 else 'P') + str(abs(int(x))) for x in c)
def chunk(F, o_, src):
    u, inv = np.unique(F[:, :3], return_inverse=True); W = src[u].copy(); W['pos'] = (att[u, :3] - o_) * [1, -1, 1]; F = np.column_stack([inv.reshape(-1, 3), F[:, 3]]); return tidy(W, F)[:2]
for c in sorted({tuple(x) for x in ck}):
    q = (ck == c).all(1); kk = key[q]; slot = np.zeros(len(kk), int); mats = []
    for z in sorted({tuple(x) for x in kk}): z_ = (kk == z).all(1); m = ground_mat(*map(int, z)); mats.append(m); slot[z_] = len(mats) - 1; use[m] += float(ar[q][z_].sum())
    o_ = np.array([(c[0] + .5) * 72, (c[1] + .5) * 72, 0.]); W, F = chunk(np.column_stack([T[q], slot]), o_, G); live = np.unique(F[:, 3]); mp = np.zeros(len(mats), int); mp[live] = np.arange(len(live)); F[:, 3] = mp[F[:, 3]]; nm = 'GT_W_Ground_' + tag(c); write(nm, W, F, [mats[i] for i in live], nanite=True); put(nm, o_); gt += len(F)
C = TK[linedist(co[TK, :2].mean(1)) < 14]; ck = np.floor(co[C, :2].mean(1) / 144).astype(int); G['uv'] = 0; G['detail'] = 0; G['rgba'] = 255
for c in sorted({tuple(x) for x in ck}):
    F = C[(ck == c).all(1)]; o_ = np.array([(c[0] + .5) * 144, (c[1] + .5) * 144, 0.]); W, F = chunk(np.column_stack([F, np.zeros(len(F), int)]), o_, G); nm = 'GT_W_GroundWalk_' + tag(c); write(nm, W, F, ['GT_W_Collision'], collision=True, proxy=True, cast=False); put(nm, o_)
info['ground'] = dict(triangles=gt, area_m2=round(float(ar.sum())), pigment=GP, tile_m=TILE, materials_area_m2={k: round(v, 1) for k, v in use.most_common()})

# ---- publish --------------------------------------------------------------------------------
actors.sort(key=lambda a: (a[0], a[1], a[2])); (OUT / 'world.json').write_text(json.dumps(dict(master=SHA, meshes={k: meshes[k] for k in sorted(meshes)}, materials={k: materials[k] for k in sorted(materials)}, actors=actors), separators=(',', ':')), encoding='utf-8')
n = collections.Counter(a[0] for a in actors); tris = collections.Counter(); rowsf = collections.Counter()
for k, v in n.items():
    t = 'collision proxies' if meshes[k]['proxy'] else 'ground' if '_Ground_' in k else 'bank, rocks, plots' if any(s in k for s in ('_Bank', '_Rock', '_Plot')) else 'canopy, stools, figs' if k[-3:-1] == '_L' else 'understory'; tris[t] += v * meshes[k]['triangles']; rowsf[t] += v
def size(d, p): return round(sum(f.stat().st_size for f in d.glob(p)) / 1e6, 1)
info.update(master=SHA, meshes=len(meshes), materials=len(materials), textures=len(list(TEX.glob('*.png'))), actors=len(actors), placed_triangles=dict(tris), placed_rows=dict(rowsf), unique_triangles=sum(m['triangles'] for m in meshes.values()), MB=dict(regia=size(OUT, '*.regia'), textures=size(TEX, '*.png'), world=size(OUT, 'world.json')))
(REP / 'Export.json').write_text(json.dumps(info, indent=1)); say(json.dumps(info))
