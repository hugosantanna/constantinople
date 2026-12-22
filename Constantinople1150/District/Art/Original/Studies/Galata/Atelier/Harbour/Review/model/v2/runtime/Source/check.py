"""Read the written files back and test them. Nothing here uses the exporter's own arrays.

blender --background --factory-startup --threads 2 --python-exit-code 1 --python runtime/Source/check.py -- [path to the game's District folder]
The District folder is only read. Without it the terrain and Sykai conflict tests are skipped.
"""
import sys, os, json, struct, csv, math, hashlib, collections
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE); IN = os.path.join(OUT, '..', 'inputs'); sys.path.insert(0, HERE)
import frame as fr
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; GAME = A[0] if A else None
VERTEX = np.dtype([('pos', '<3f4'), ('normal', '<3f4'), ('uv', '<2f4'), ('detail', '<2f4'), ('rgba', '4u1')])
rows = lambda n: list(csv.DictReader(open(os.path.join(IN, n), encoding='utf8')))
R = {}
def rec(k, ok, **d): R[k] = dict(result='PASS' if ok else 'FAIL', **d); print(k, R[k]['result'], str(d)[:420], flush=True)
def read(path):
    b = open(path, 'rb').read(); g, nv, nf, nm = struct.unpack_from('<4i', b); assert g == 115023 and len(b) == 16 + 44 * nv + 16 * nf, path
    return b, np.frombuffer(b, VERTEX, nv, 16), np.frombuffer(b, '<i4', nf * 4, 16 + 44 * nv).reshape(-1, 4), nm
W = json.load(open(os.path.join(OUT, 'Scene', 'world.json'), encoding='utf8')); M = W['meshes']; bad = []; data = {}; tot = 0; tiny = 1.; worst = -1.
for n, m in M.items():
    b, V, F, nm = read(os.path.join(OUT, 'Scene', n + '.regia')); data[n] = (V, F); tot += len(F)
    h = hashlib.sha256(json.dumps({k: v for k, v in m.items() if k != 'hash'}, sort_keys=True).encode() + b).hexdigest(); p = V['pos'].astype(float); t = p[F[:, :3]]
    c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(c, axis=1); d = np.einsum('ij,ikj->ik', c / a[:, None], V['normal'][F[:, :3]].astype(float)).max(); worst = max(worst, d); tiny = min(tiny, a.min())
    if h != m['hash'] or nm != len(m['materials']) or len(F) != m['triangles'] or F[:, :3].min() < 0 or F[:, :3].max() >= len(V) or set(np.unique(F[:, 3])) != set(range(nm)) or not all(np.isfinite(V[k]).all() for k in ('pos', 'normal', 'uv', 'detail')) \
       or d >= 0 or np.abs(np.linalg.norm(V['normal'], axis=1) - 1).max() > 1e-3 or np.abs(np.array(m['bbox']) - [p.min(0), p.max(0)]).max() > 1e-3 or not set(m['materials']) <= set(W['materials']) or not n.startswith('GT_P_') or len(n) > 54: bad.append(n)
rec('files_hash_indices_winding', not bad, meshes=len(M), triangles=tot, bad=bad, highest_cross_dot_normal=round(float(worst), 4), smallest_cross_length=float(tiny))
bad = []; size = {}
for n, m in W['materials'].items():
    for k in ('colorMap', 'normalMap', 'armMap'):
        if k in m:
            b = open(os.path.join(OUT, 'Textures', m[k] + '.png'), 'rb').read(32); size[m[k]] = struct.unpack('>2I', b[16:24])
            if b[:4] != b'\x89PNG' or max(size[m[k]]) > 2048: bad.append(m[k])
extra = [f for f in os.listdir(os.path.join(OUT, 'Textures')) if f[:-4] not in size] + [f for f in os.listdir(os.path.join(OUT, 'Scene')) if f != 'world.json' and f[:-6] not in M]
rec('textures', not bad and not extra, files=len(size), sizes=dict(collections.Counter('%dx%d' % s for s in size.values())), bad=bad, unlisted=extra)
AC = W['actors']; un = set(M) - {a[0] for a in AC}
rec('actors', not un and all(len(a) == 11 and a[0] in M and min(a[5:8]) > 0 for a in AC), actors=len(AC), unplaced=sorted(un), rows_per_mesh_max=collections.Counter(a[0] for a in AC).most_common(3))
def world(a):
    V, F = data[a[0]]; p = V['pos'].astype(float) * a[5:8]; q = math.radians(a[4]); c, s = math.cos(q), math.sin(q)
    return np.stack([p[:, 0] * c - p[:, 1] * s + a[1], p[:, 0] * s + p[:, 1] * c + a[2], p[:, 2] + a[3]], 1), F[:, :3]
# houses against the drawing schedules, through their bank coordinates, not through the exporter's quay transform
one = {a[0]: a for a in AC}; e = [0, 0, 0]; wall = 0
for b in rows('Buildings.csv'):
    a = one['GT_P_House_' + b['id']]; x, y = fr.bank(float(b['centre_bank_u']), float(b['centre_bank_v'])); e[0] = max(e[0], math.dist((x, y), a[1:3])); e[1] = max(e[1], abs(a[3] - fr.SEA - float(b['ffl']))); e[2] = max(e[2], abs((a[4] - fr.BANK - float(b['bank_cw']) + 180) % 360 - 180))
rec('houses_on_the_drawing', max(e) < .002, count=14, centre_m=round(e[0], 5), floor_m=round(e[1], 5), yaw_deg=round(e[2], 5))
def tree(names, off):                      # in game metres less a local origin, to keep single precision
    P = []; T = []; n = 0; own = []
    for a in AC:
        if names(a[0]): p, f = world(a); P.append(p - off); T.append(f + n); n += len(p); own += [a[0]] * len(f)
    P = np.concatenate(P); T = np.concatenate(T); return BVHTree.FromPolygons(P.tolist(), T.tolist()), P, T, own
O = np.array([*fr.drawing(-60, -20), fr.SEA]); L = lambda x, y, z=0: Vector((*(np.array(fr.drawing(x, y)) - O[:2]), z))
def down(t, x, y, z): h = t[0].ray_cast(L(x, y, z), Vector((0, 0, -1))); return None if h[0] is None else (h[0].z, t[3][h[2]])
gnd = lambda n: n.startswith(('GT_P_Ground_', 'GT_P_Berth', 'GT_P_Slip')); col = lambda n: M[n]['collision']
TG = tree(gnd, O); TC = tree(col, O); TH = tree(lambda n: n.startswith('GT_P_House'), O); TV = tree(lambda n: not M[n]['proxy'] and n != 'GT_P_WeedTuft', O)
# what the player stands on against what the player sees
from collections import Counter
GC = tree(lambda n: n in ('GT_P_Ground_Bank', 'GT_P_Ground_Returns', 'GT_P_Ground_SeaWall', 'GT_P_Slip') or n.startswith('GT_P_Col_') and n[9:] in ('Berth', 'Slip', 'Yards', 'Footpaths', 'MarketStair', 'PackLane', 'QuayPaving', 'Returns', 'WestAisle', 'SeaWall'), O)
off = []; n = 0; holes = []
for x in np.arange(-108, -13, .5):
    for y in np.arange(-60, 9, .5):
        s = down(TG, x + .13, y + .07, 40)
        if s is None: continue
        c = down(GC, x + .13, y + .07, 40); n += 1
        if c is None: holes.append((x, y, s[1]))
        elif abs(c[0] - s[0]) > .08: off.append((round(float(x) + .13, 2), round(float(y) + .07, 2), round(c[0] - s[0], 2), s[1][5:]))
rec('walk_surface_has_collision', len(holes) + len(off) < .02 * n, samples=n, without=Counter(h[2][5:] for h in holes), over_8cm=Counter(o[3] for o in off), worst=[max((o for o in off if o[3] == k), key=lambda o: abs(o[2])) for k in sorted({o[3] for o in off})])
if '--detail' in A: print(sorted(off, key=lambda o: (o[3], o[0], o[1])))
# a 0.30 m wide body, 1.75 m high, from each of the 19 landings through the opening
bad = []
OP = collections.defaultdict(list)
for o in rows('OpeningPositions.csv'): OP[o['id']].append(o)
for r in rows('DoorLandings.csv'):
    s = np.array([float(r['sill_X']), float(r['sill_Y'])]); z = float(r['FFL']); near = min((o for o in OP[r['tag']]), key=lambda o: math.dist(s, ((float(o['left_X']) + float(o['right_X'])) / 2, (float(o['left_Y']) + float(o['right_Y'])) / 2))) if OP[r['tag']] else None
    aim = np.array([float(r['aim_X']), float(r['aim_Y'])])
    if near: q = np.array([float(near['right_X']) - float(near['left_X']), float(near['right_Y']) - float(near['left_Y'])]); q /= np.linalg.norm(q); nrm = np.array([-q[1], q[0]])
    else: nrm = (aim - s) / np.linalg.norm(aim - s); q = np.array([-nrm[1], nrm[0]])
    if nrm @ (aim - s) < 0: nrm = -nrm
    mid = s + q * (q @ (aim - s)); hit = set(); prev = None              # line of the aim point, which passes the factor's porch post
    for v in np.arange(.9, -.91, -.1):
        p = mid + nrm * v; f = down(TC, *p, z + .6)
        if f is None or abs(f[0] - z) > .2 or prev is not None and abs(f[0] - prev) > .2: hit.add(('floor', round(float(v), 1), None if f is None else round(f[0] - z, 2)))
        prev = f and f[0]
        for h in (.45, 1.1, 1.75):
            for k in range(8):
                a = k * math.pi / 4; g = L(*p, z + h); d = L(*(p + np.array([math.cos(a), math.sin(a)])), z + h) - g; b = TC[0].ray_cast(g, d, .30)
                if b[0]: hit.add((TC[3][b[2]][5:], round(float(v), 1)))
    if hit: bad.append((r['tag'], r['type'], sorted(map(str, hit))[:4]))
rec('entries_19_open_in_collision', not bad, blocked=bad, body='0.60 m wide, 1.75 m high')
if GAME:
    S = lambda n: read(os.path.join(GAME, 'Art', 'Scene', n + '.regia')); GW = json.load(open(os.path.join(GAME, 'Art', 'Scene', 'world.json'), encoding='utf8'))
    lim = json.load(open(os.path.join(IN, 'WorkLimits.json'), encoding='utf8'))['mask'][0]; loops = [np.array(lim['outside'])] + [np.array(h) for h in lim['holes']]
    def inside(p, u, v):
        r = np.zeros(np.shape(u), bool); q = np.roll(p, 1, 0)
        for (a, b), (c, d) in zip(q, p):
            if b != d: r ^= ((b > v) != (d > v)) & (u < (c - a) * (v - b) / (d - b) + a)
        return r
    inlim = lambda u, v: inside(loops[0], u, v) & ~np.any([inside(h, u, v) for h in loops[1:]], axis=0)
    def tobank(xy): d = np.asarray(xy, float) - fr.FORT; c, s = math.cos(math.radians(fr.BANK)), math.sin(math.radians(fr.BANK)); return d[..., 0] * c + d[..., 1] * s, -d[..., 0] * s + d[..., 1] * c
    b_, V, F, _ = S('Sykai'); p = V['pos'].astype(float) - O; t = F[:, :3]; keep = (np.abs(p[t][:, :, :2]) < 260).all(2).any(1); TT = BVHTree.FromPolygons(p.tolist(), t[keep].tolist())
    def land(x, y): h = TT.ray_cast(Vector((x, y, 90)), Vector((0, 0, -1))); return None if h[0] is None else h[0].z
    # the terrain survey used by the drawings against the mesh in the game
    d = []
    for r in list(csv.DictReader(open(os.path.join(IN, 'PortGround.csv'), encoding='utf8')))[::7]:
        q = np.array(fr.bank(float(r['bank_u_right']), float(r['bank_v_seaward']))) - O[:2]
        if np.abs(q).max() < 150:
            z = land(*q)
            if z is not None: d.append(abs(z - float(r['Z_above_model_sea_m'])))
    rec('survey_matches_game_terrain', np.quantile(d, .99) < .05, samples=len(d), max_m=round(max(d), 3), p99_m=round(float(np.quantile(d, .99)), 3))
    # the outer edge of the new bank against the old terrain it must meet
    _, V, F, _ = S_ = read(os.path.join(OUT, 'Scene', 'GT_P_Ground_Bank.regia')); bw, bf = world(one['GT_P_Ground_Bank']); key = np.round(bw, 3); _, idx = np.unique(key, axis=0, return_inverse=True); idx = idx.reshape(-1); E = Counter()
    for a, b in ((0, 1), (1, 2), (2, 0)): E.update(map(tuple, np.sort(idx[bf[:, [a, b]]], 1).tolist()))
    rim = np.unique([k for k, c in E.items() if c == 1]); pos = np.zeros((idx.max() + 1, 3)); pos[idx] = bw; pos = pos[rim]; u, v = tobank(pos[:, :2]); out = ~inlim(u, v); g = [(q[2] - O[2] - z, q) for q in pos[out] if (z := land(*(q[:2] - O[:2]))) is not None and q[2] - O[2] > .1]
    a = np.array([k[0] for k in g]); rec('bank_edge_meets_terrain', np.quantile(np.abs(a), .95) < .05, points=len(a), p95_m=round(float(np.quantile(np.abs(a), .95)), 3), max_m=round(float(np.abs(a).max()), 3), note='Rim vertices beyond the work limit and above water')
    # old terrain that would show through the new surfaces
    U = np.arange(loops[0][:, 0].min() - 4, loops[0][:, 0].max() + 4, .5); Vv = np.arange(loops[0][:, 1].min() - 4, loops[0][:, 1].max() + 4, .5); uu, vv = np.meshgrid(U, Vv, indexing='ij'); m = inlim(uu, vv); over = Counter(); hi = 0; spill = []; bare = 0
    for i, j in np.ndindex(uu.shape):
        x, y = np.array(fr.bank(uu[i, j], vv[i, j])) - O[:2]; h = TG[0].ray_cast(Vector((x, y, 90)), Vector((0, 0, -1))); z = land(x, y)
        if z is None: continue
        if h[0] is None: bare += m[i, j] and TH[0].ray_cast(Vector((x, y, 90)), Vector((0, 0, -1)))[0] is None; continue
        if z > h[0].z + .02:
            over['inside limit' if m[i, j] else 'outside limit'] += .25
            if m[i, j]: hi = max(hi, z - h[0].z)
            else: spill.append((round(z - h[0].z, 2), round(float(uu[i, j]), 1), round(float(vv[i, j]), 1), TG[3][h[2]][5:]))
    rec('terrain_to_cut', True, area_inside_limit_m2=round(float(m.sum() * .25), 1), old_terrain_above_new_m2=dict(over), highest_m=round(float(hi), 2), inside_limit_without_new_ground_m2=round(float(bare * .25), 2), outside_worst=sorted(spill)[::-1][:6])
    # Sykai pieces that share space with the new quarter
    conf = {}; TA = TV
    for n in ('SykaiStages', 'SykaiStones', 'SykaiGardens', 'SykaiPlots'):
        _, V, F, _ = S(n); p = V['pos'].astype(float) - O; t = F[:, :3]; _, k = np.unique(np.round(p, 3), axis=0, return_inverse=True); k = k.reshape(-1); lab = np.arange(k.max() + 1); e = k[t]
        while True:
            mn = lab[e].min(1); new = lab.copy()
            for c in range(3): np.minimum.at(new, e[:, c], mn)
            new = new[new]
            if (new == lab).all(): break
            lab = new
        cl = lab[k[t[:, 0]]]; near = (np.abs(p[t][:, :, :2]).max(2) < 130).any(1); L_ = []
        for c in np.unique(cl[near]):
            q = t[cl == c]; pv = p[np.unique(q)]; u, v = tobank(pv[:, :2] + O[:2]); ins = inlim(u, v); cen = (pv.min(0) + pv.max(0)) / 2; r = BVHTree.FromPolygons(p.tolist(), q.tolist()) if len(p) < 2000 else BVHTree.FromPolygons(*(lambda w: (p[w].tolist(), np.searchsorted(w, q).tolist()))(np.unique(q)))
            hit = Counter(TA[3][b] for _, b in r.overlap(TA[0])); solidhit = {h[5:]: c_ for h, c_ in hit.items() if h != 'GT_P_Ground_Bank'}
            if ins.any() or hit: L_.append(dict(game=[round(float(x), 2) for x in cen + O], size=[round(float(x), 2) for x in np.ptp(pv, axis=0)], bank=[round(float(u.mean()), 2), round(float(v.mean()), 2)], inside_limit=round(float(ins.mean()), 2), cuts_built_work=sorted(solidhit), cuts_bank='GT_P_Ground_Bank' in hit, first_triangle=int(np.nonzero(cl == c)[0][0]), triangles=int((cl == c).sum())))
        conf[n] = L_
    plants = []; keepers = []; TB = tree(lambda n: n.startswith(('GT_P_House', 'GT_P_Ground', 'GT_P_Slip', 'GT_P_Berth')) and n != 'GT_P_Ground_Bank', O); OW = {'Sykai', 'SykaiStages', 'SykaiStones', 'SykaiGardens', 'SykaiPlots'}
    for i, a in enumerate(GW['actors']):
        if a[0] in OW or a[0] not in GW['meshes']: continue
        u, v = tobank(a[1:3])
        if not (-170 < u < 20 and -190 < v < 0): continue
        bb = np.array(GW['meshes'][a[0]]['bbox']); r = float(np.abs(bb[:, :2]).max() * max(a[5:7])); q = np.array(a[1:4]) - O; near = TB[0].find_nearest(Vector(q)); ins = bool(inlim(np.array(u), np.array(v)))
        if near[0] is None: continue
        h = math.hypot(near[0].x - q[0], near[0].y - q[1])
        if ins or h < r and a[0].startswith(('SykaiBush', 'DistantTree', 'Prospect')): (plants if ins or h < .45 * r else keepers).append(dict(actor=i, mesh=a[0], game=[round(float(x), 2) for x in a[1:4]], bank=[round(float(u), 2), round(float(v), 2)], inside_limit=ins, plan_gap=round(h, 2), radius=round(r, 2)))
    json.dump(dict(source='Art/Scene/world.json sha256 ' + hashlib.sha256(open(os.path.join(GAME, 'Art', 'Scene', 'world.json'), 'rb').read()).hexdigest(), note='Game metres. first_triangle and triangles locate each connected piece in the current .regia file; actor is the row in the current world.json. Compare the source hash before using them.', terrain_cut=dict(mesh='Sykai', outside=[[round(c, 3) for c in fr.bank(*p)] for p in loops[0]], keep_inside=[[[round(c, 3) for c in fr.bank(*p)] for p in h] for h in loops[1:]]), pieces=conf, placed=plants, touching_crown_only=keepers), open(os.path.join(OUT, 'Conflicts.json'), 'w', encoding='utf8', newline='\n'), indent=1)
    rec('sykai_conflicts_listed', True, pieces={k: dict(listed=len(v), cut_built_work=sum(bool(q['cuts_built_work']) for q in v)) for k, v in conf.items()}, placed=Counter(q['mesh'] for q in plants), crown_only=Counter(q['mesh'] for q in keepers))
json.dump(dict(summary=dict(checks=len(R), failed=[k for k, v in R.items() if v['result'] != 'PASS']), checks=R), open(os.path.join(OUT, 'Checks.json'), 'w', encoding='utf8', newline='\n'), indent=1)
print('CHECKS', len(R), 'failed', [k for k, v in R.items() if v['result'] != 'PASS'])
