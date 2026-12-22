"""Build Woodland_Coppice_Master.blend and its schedules. usage: run.sh - build.py"""
import sys, json, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from library import *; import materials, scene
from mathutils.geometry import delaunay_2d_cdt
from mathutils import Matrix, Euler, Vector
T0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; SC.unit_settings.system = 'METRIC'; SC.name = 'Woodland_Coppice'
def say(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
def coll(n, par=None, hide=False):
    c = bpy.data.collections.new(n); (par or SC.collection).children.link(c); c.hide_render = hide; c.hide_viewport = hide; return c
def obj(n, me, c, loc=(0, 0, 0), rz=0., s=1., **props):
    o = bpy.data.objects.new(n, me); c.objects.link(o); o.location = loc; o.rotation_euler = (0, 0, rz) if np.isscalar(rz) else rz; o.scale = (s, s, s) if np.isscalar(s) else s
    for k, v in props.items(): o[k] = v
    return o
def pymesh(n, v, f, mats=(), e=()):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, a)) for a in v], list(e), [tuple(map(int, a)) for a in f]); [me.materials.append(m) for m in mats]; return me
C_ = {n: coll(n, hide=h) for n, h in [('10_TERRAIN', 0), ('20_STONE_BANK', 0), ('30_TREES', 0), ('40_UNDERSTORY', 0), ('50_ROCKY_GAPS', 0), ('60_DOMESTIC_PLOTS', 0), ('80_COLLISION_UCX', 1), ('90_GUIDES_not_for_export', 1), ('95_STAGING_not_for_export', 0), ('99_PROTOTYPES', 1)]}
M = materials.make(); say('materials')
PRO = grow(M); KIT = small(M); say('prototypes')

# ---- shared lines and masks --------------------------------------------------
RIDE = route_xy(np.arange(0, END + .01, .25)); MOUNT = np.vstack([RIDE, PACK, TRAILS['Summit'], STRAIGHT]); FOOT = {k: v for k, v in TRAILS.items() if k != 'Summit'}; WALK = np.vstack(list(FOOT.values()))
plant = rows('Planting.csv')
for p in plant:
    for k in p:
        if k not in ('id', 'kind', 'scope'): p[k] = float(p[k]) if p[k] not in ('', 'None') else None
STEM = local(np.array([[p['u'], p['v']] for p in plant])); CROWN = local(np.array([[p['crown_u'], p['crown_v']] for p in plant])); RAD = np.array([p['crown_radius_m'] for p in plant]); TALL = np.array([p['kind'] in ('oak', 'hornbeam') for p in plant])
GAPS = [local(np.array(g)) for g in js('RockyGaps.json')]; PLOTS = [local(np.array(g, float)) for g in GROVE['plots']]
def inside(P, poly):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)): r ^= ((a[1] > y) != (b[1] > y)) & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return r
def village(P, m=0.): return (P[:, 0] > -m) & (P[:, 0] < 32 + m) & (P[:, 1] > -m) & (P[:, 1] < 29 + m)
def wob(P, k=1.): return (np.sin(P[:, 0] * 1.31 * k + 1.7 * np.sin(P[:, 1] * .53 * k)) + np.sin(P[:, 1] * 1.73 * k + 1.1 * np.sin(P[:, 0] * .71 * k + 2)) + .6 * np.sin(P[:, 0] * 3.1 * k + P[:, 1] * 2.7 * k)) / 2.6
def canopy(P):
    out = np.empty(len(P)); C = CROWN[TALL]; R = RAD[TALL]
    for a in range(0, len(P), 3000): q = P[a:a + 3000]; out[a:a + 3000] = (np.hypot(q[:, None, 0] - C[None, :, 0], q[:, None, 1] - C[None, :, 1]) - R).min(1)
    return out

# ---- terrain -------------------------------------------------------------------
pts = []; cell = set(); H0 = .10
def push(P, sp):
    k = max(1, round(sp / H0))
    for p in P:
        c = (int(p[0] // H0), int(p[1] // H0))
        if any((c[0] + i, c[1] + j) in cell for i in range(-k + 1, k) for j in range(-k + 1, k)): continue
        cell.add(c); pts.append((float(p[0]), float(p[1])))
def edge(a, b, n): return [tuple(np.array(a) + (np.array(b) - a) * i / n) for i in range(n)]
rect = edge((0, 0), (32, 0), 64) + edge((32, 0), (32, 29), 58) + edge((32, 29), (0, 29), 64) + edge((0, 29), (0, 0), 58)
for p in rect: cell.add((int(p[0] // H0), int(p[1] // H0))); pts.append(p)
nr = len(rect); OFF = [0, -.5, .5, -1, 1, -1.5, 1.5, -2.15, 2, -2.6, 2.6, -3.05, 3.2, -3.4, 3.8, -4.2, 4.6, -5, 5.4, -6, 6.2]
hero_s = np.arange(452, END - .2, .5)
WHEEL = [-1.85, -1.68, -1.32, -1.15, -.97, -.86, -.77, -.69, -.62, -.55, -.47, -.38, -.27, -.13, .13, .27, .38, .47, .55, .62, .69, .77, .86, .97, 1.15, 1.32, 1.68, 1.85]   # carries the channel profile
for st in np.arange(440, END - .1, .3): d = np.array([0, -.5, .5, -1, 1, -1.5, 1.5] + WHEEL); push(route_xy(np.full(len(d), st), d), .10)
q = np.linspace(0, len(PACK) - 1, 60).astype(int); n = normals_along(PACK)
for o in [0.] + WHEEL: push(PACK[q] + n[q] * o, .10)
for st in np.r_[np.arange(0, 452, 1.), hero_s]: d = np.array(OFF); push(route_xy(np.full(len(d), st), d), .2)
for st in np.arange(.5, 440, 1.): push(route_xy(np.full(8, st), np.array([-.82, -.62, -.42, -.2, .2, .42, .62, .82])), .2)
for L, w in [(PACK, 2.)] + [(TRAILS['Summit'], 2.)] + [(v, .8) for v in FOOT.values()]:
    q = L[::3]; n = normals_along(L)[::3]
    for o in np.array([0, -.5, .5, -1, 1, -1.5, 1.5, -2, 2]) * w: push(q + n * o, .3)
hx = route_xy(np.arange(452, END, 2.)); gx, gy = np.meshgrid(np.arange(-60, 50, .8), np.arange(-75, 45, .8)); F = np.stack([gx.ravel(), gy.ravel()], 1); F = F + .22 * np.stack([np.sin(F[:, 1] * 7.7), np.sin(F[:, 0] * 6.1)], 1); F = F[nearest_line(F, hx)[1] < 17]; push(F, .5)
gu, gv = np.meshgrid(GU, GV); B2 = local(np.stack([gu.ravel(), gv.ravel()], 1)); push(B2, .85)
P2, _, tri, *_ = delaunay_2d_cdt(pts, [(i, (i + 1) % nr) for i in range(nr)], [], 0, 1e-5); XY = np.array([tuple(p) for p in P2]); TRI = np.array(tri); Z = ground_z(XY); say('terrain', len(XY), len(TRI))
a, b, c = XY[TRI[:, 0]], XY[TRI[:, 1]], XY[TRI[:, 2]]; ar = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); TRI[ar < 0] = TRI[ar < 0][:, ::-1]; TRI = TRI[np.abs(ar) > 1e-6]; cen = XY[TRI].mean(1); inn = village(cen)
SHUT = {'Ride': [(474, 491), (502, 514)], 'Pack': [(-3, 5)], 'Summit': []}
def road(P, ride=None):
    """Nearest-lane description: distance beyond the crumbling edge, crown strip, channel strength."""
    beyond = np.full(len(P), 99.); cr = np.zeros(len(P))
    for n, (s, d, dist) in lane_coords(P, ride).items():
        q = LANES[n]; h = lane.half(s, d, q['L'], q['p'], q['nom'], 480.05 if n == 'Ride' else None); w = lane.ss(6, 0, q['L'] - s) if n == 'Ride' else lane.ss(6, 0, s) if n == 'Summit' else 0 * s; h = h * (1 - w) + 1.9 * w; e = dist - h; near = e < beyond; k = lane.crown(s, d, q['L'], q['p'], SHUT[n]) * (dist < np.abs(d) + .05); cr = np.where(near, k, cr); beyond = np.minimum(beyond, e)
    return beyond, cr, wear(P, ride)[0]
def joinof(P):
    """1 at the two village lane joins, feathering irregularly over 7 to 10 m into the wood."""
    n = 1.5 * wob(P, .8) + .6 * wob(P, 2.6); out = np.zeros(len(P))
    for x0, half_w, dy in ((16., 11., -P[:, 1]), (15., 7., P[:, 1] - 29.)):
        q = np.hypot(np.maximum(0, np.abs(P[:, 0] - x0) - half_w), np.maximum(dy, 0)); near = np.exp(-np.maximum(dy, 0) / 1.2); out = np.maximum(out, (dy > -.01) * (1 - smooth(1.2, 8.6, q + n * (1 - near))))
    return out
def maskof(P):
    R0 = station_offset(P); st, d, dist = R0; n = wob(P); n2 = wob(P, .37); e, cr, g = road(P, R0); jag = .13 * wob(P, 2.3) + .07 * wob(P, 5.1); fi, foot = nearest_line(P, WALK); fh = .42 + .11 * np.sin(fi * .11) + .08 * np.sin(fi * .29 + 1); cl = lane.clump(P, .9, .4)
    earth = np.maximum((1 - smooth(-.16, .34, e + jag)) * (1 - .82 * cr), 1 - smooth(-.08, .40, foot - fh + .8 * jag)); earth = np.maximum(earth, .62 * (1 - smooth(.1, 1.0, e + .3 * n)) * (1 - cl) * (1 - .82 * cr)); w = cut_weight(st); sw = np.exp(-((d + 2.6) / .42)**2) * (dist < 5)
    pocket = np.exp(-((st - 469.5) / 2.1)**4) * np.exp(-((d + 2.55) / .8)**2) * (dist < 5); gr = np.clip(sw * w * .62 + pocket * 1.2 + .5 * earth * np.clip(n2 - .45, 0, 1), 0, 1)
    verge = np.exp(-((e - 1.0 - .6 * n2) / 1.25)**2) * (.42 + .58 * cl) * (1 - .45 * w * (d < 0)); verge = np.maximum(verge, cr * 1.1); verge = np.maximum(verge, .8 * np.exp(-((foot - 1.2) / .65)**2) * (.35 + .65 * cl)); verge = np.maximum(verge, smooth(-1.2, 1.6, canopy(P) + .9 * wob(P, .16)))
    for q in GAPS: verge = np.maximum(verge, inside(P, q) * .85)
    for q in PLOTS:
        i = inside(P, q); earth = np.maximum(earth, i * 1.); verge = np.where(i, 0, verge)
    wet = np.clip(1.0 * g + .7 * sw * w + .8 * pocket + .34 * (e < .3) * smooth(-.75, -.25, e) * lane.clump(P, .33, 2.) * smooth(.2, -1.5, canopy(P)), 0, 1)
    J = joinof(P); gr = gr * (1 - smooth(.02, .6, J)); wet = wet * (1 - smooth(.05, .8, J)); verge = np.maximum(verge, J * (.72 + .28 * cl)); return np.clip(np.stack([earth, gr, verge * (1 - earth * .8), wet], 1), 0, 1)   # no gravel, damp or litter carried to the boundary
MASK = maskof(XY)
def ground_mesh(n, T, c):
    u, inv = np.unique(T, return_inverse=True); me = bpy.data.meshes.new(n); v = np.column_stack([XY, Z])[u].astype(np.float32); f = inv.reshape(T.shape).astype(np.int32); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', v[f.ravel(), :2].ravel()); jj = joinof(v[:, :2].astype(float)); me.uv_layers.new(name='UVJoin').data.foreach_set('uv', np.column_stack([jj, 0 * jj])[f.ravel()].astype(np.float32).ravel()); me.uv_layers.active_index = 0; me.uv_layers[0].active_render = True; a = me.color_attributes.new('GroundMask', 'BYTE_COLOR', 'POINT'); a.data.foreach_set('color', MASK[u].astype(np.float32).ravel()); me.color_attributes.active_color = a; me.materials.append(M['ground']); me.update(calc_edges=True); return obj(n, me, c)
TERR = ground_mesh('TERRAIN_Woodland_Finished', TRI[~inn], C_['10_TERRAIN']); ground_mesh('STAGING_VillageGround', TRI[inn], C_['95_STAGING_not_for_export']); say('ground built')

# ---- tree layout -------------------------------------------------------------
par30 = C_['30_TREES']; sub = {k: coll('TREES_' + k, par30) for k in ('Hero_LastBend', 'Approach', 'Grove', 'Backwood', 'Figs')}; rng = np.random.default_rng(115021)
RES = [(MOUNT[:len(RIDE)], 2., 3.5), (STRAIGHT, 2., 3.6), (PACK, 2., 3.5), (TRAILS['Summit'], 2., 3.6), (WALK, .8, 2.4)]; near_line = [nearest_line(CROWN, l)[1] for l, _, _ in RES]; bend_d = nearest_line(STEM, route_xy(np.arange(455, END, .5)))[1]
def fit(info, stem, crown, r, yaw):
    q = info['hull']; c, s = math.cos(yaw), math.sin(yaw); H = np.stack([q[:, 0] * c - q[:, 1] * s, q[:, 0] * s + q[:, 1] * c], 1); o = crown - stem; A = (H**2).sum(1); B = -2 * H @ o; D = o @ o - r * r; return float(((-B + np.sqrt(np.maximum(0, B * B - 4 * A * D))) / (2 * A)).min())
EXACT = {'O001': 'OAK_Veteran_A', 'H001': 'HORNBEAM_Fluted_A', 'C001': 'STOOL_Spreading_A', 'C002': 'STOOL_YoungCut_C', 'O008': 'OAK_Threshold_O008', 'H008': 'HORNBEAM_Threshold_H008'}
r480 = route_xy(np.array([480.05]), np.array([1.]))[0] - route_xy(np.array([480.05]))[0]; lane_yaw = math.atan2(r480[1], r480[0]); table_rows = []; TREES = []
for i, p in enumerate(plant):
    need = max([under for (l, hw, under), d in zip(RES, near_line) if d[i] < RAD[i] + hw] + [0]); best = None; off = CROWN[i] - STEM[i]; key = p['kind'].upper(); hug = np.hypot(*off)
    for n, info in PRO.items():
        if not n.startswith(key + '_') or 'Threshold' in n and EXACT.get(p['id']) != n or p['id'] in EXACT and EXACT[p['id']] != n: continue
        for t in range(1 if p['id'] in EXACT else 4):
            yaw = lane_yaw if p['id'] in ('O001', 'H001') else 0. if 'Threshold' in n else math.atan2(off[1], off[0]) + rng.normal(0, .3) if hug > .1 else rng.uniform(0, 2 * math.pi)
            s = 1. if 'Threshold' in n else fit(info, STEM[i], CROWN[i], RAD[i], yaw); sz = p['height_m'] / info['top']; low = info['low'] * sz; cost = abs(math.log(s / sz)) + 2.5 * max(0, p['leaf_base_m'] - low) / p['leaf_base_m'] + .5 * max(0, low - p['leaf_base_m'] - .8) / p['leaf_base_m'] + rng.uniform(0, .13) + (.25 if n == 'OAK_Veteran_A' else 0) + (9 if need and low < need + .15 else 0)
            if best is None or cost < best[0]: best = (cost, n, yaw, s, sz, low)
    _, n, yaw, s, sz, low = best; hero = bend_d[i] < 13; back = p['scope'] == 'backwood'; lod = 0 if hero or p['kind'] == 'fig' else 2 if back else 1; col = 'Figs' if p['kind'] == 'fig' else 'Hero_LastBend' if hero else p['scope'].capitalize()
    o = obj(f"{p['id']}_{n}", PRO[n]['mesh'][lod], sub[col], (*STEM[i], p['z'] - DATUM), yaw, (s, s, sz), schedule_id=p['id'], prototype=n); TREES.append(o)
    table_rows.append([p['id'], p['kind'], n, *STEM[i], p['z'] - DATUM, math.degrees(yaw) % 360, s, sz, lod, col, RAD[i], p['height_m'], p['leaf_base_m'], low, p['bole_diameter_m'], PRO[n]['db'] * s, need])
write_csv(ROOT / 'tables/TreeInstances.csv', ['id', 'kind', 'prototype', 'x_m', 'y_m', 'z_m', 'yaw_deg', 'scale_xy', 'scale_z', 'authoring_lod', 'stand', 'crown_radius_allowance_m', 'height_m', 'scheduled_leaf_base_m', 'modelled_leaf_base_m', 'scheduled_bole_m', 'modelled_bole_m', 'headroom_needed_m'], table_rows); say('trees', len(TREES))

# ---- dry stone bank ------------------------------------------------------------
rng = np.random.default_rng(220); ucx = C_['80_COLLISION_UCX']; tumble = []
def place(b, seed, dims, xy, z, yaw, tilt, moss, n=12):
    X, lo, s, u, c = rock(seed, dims, n, .085, moss, .30); R = np.array(Euler((tilt[0], tilt[1], yaw)).to_matrix()); b.add(X @ R.T + [*xy, z], lo, s, u, 0, c)
for k, (s0, s1) in enumerate(SPEC['bank']['runs']):
    b = Buf(); sid = 7000 + k * 1000
    def at(st, d): return route_xy(np.array([st]), np.array([d]))[0]
    def head(st): v = at(st + .1, -3.5) - at(st - .1, -3.5); return math.atan2(v[1], v[0])
    toe = lambda st: float(route_z(np.array([st]), np.array([-3.25]))[0])
    st = s0
    while st < s1 - .1:
        L = min(rng.uniform(.4, .75), s1 - st); sid += 1; place(b, sid, (L, .60, .16), at(st + L / 2, -3.525), toe(st + L / 2) - .065, head(st + L / 2), (0, 0), .2, 10); st += L
    for j in range(4):
        face = -3.25 - .09 * j / 3; back = -3.80 + .08 * j / 3; wy = [(face, face + (back - face) * rng.uniform(.42, .6)), None] if j % 2 == 0 else [(face, back)]
        if j % 2 == 0: wy[1] = (wy[0][1], back)
        for d0, d1 in wy:
            st = s0 + rng.uniform(0, .12) + (0 if j < 2 else .1 * j)
            while st < s1 - .12:
                L = min(rng.uniform(.17, .46) if d1 != back or len(wy) == 1 else rng.uniform(.16, .38), s1 - st + .02); m = st + L / 2; endd = min(m - s0, s1 - m); sid += 1; gone = endd < .42 * j * rng.uniform(.6, 1.25) or (j == 3 and rng.random() < .24 and abs(m - 480.05) > .9)
                if not gone: hh = .145 * rng.uniform(.90, 1.10); hh = .145 if j == 3 and abs(m - 480.05) < .6 else hh; place(b, sid, (L - .006, abs(d0 - d1) * 1.02, hh + .006), at(m, (d0 + d1) / 2 + rng.normal(0, .016)), toe(m) + .145 * (j + .5), head(m) + rng.normal(0, .05), tuple(rng.normal(0, .035, 2)), .22 + .2 * j, 14)
                elif rng.random() < .45: tumble.append((m + rng.uniform(-.4, .4), rng.choice([-3.08, -4.05]) + rng.uniform(-.08, .08), L, sid))
                st += L
    for m, d, L, q in tumble:
        if s0 - 1 < m < s1 + 1: w = at(m, d); place(b, q, (L * .8, .22, .15), w, float(ground_z(w)[0]) + .04, rng.uniform(0, 6), tuple(rng.normal(0, .25, 2)), .6)
    tumble = [t for t in tumble if not s0 - 1 < t[0] < s1 + 1]; obj(f'BANK_DryFieldstone_S{s0}_{s1}', b.mesh(f'BANK_DryFieldstone_S{s0}_{s1}', [M['stone']]), C_['20_STONE_BANK'], station_run=f'{s0}-{s1}')
    n = math.ceil((s1 - s0) / 1.5)
    for i in range(n):
        q0 = s0 + (s1 - s0) * i / n; q1 = s0 + (s1 - s0) * (i + 1) / n; v = [(*at(q, d), toe(q) + z) for z, D in ((-.12, (-3.22, -3.83)), (.58, (-3.32, -3.74))) for q, d in ((q0, D[0]), (q1, D[0]), (q1, D[1]), (q0, D[1]))]; obj(f'UCX_BANK_DryFieldstone_S{s0}_{s1}_{i:02d}', pymesh('UCX', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), ucx)
say('bank')

# ---- understory: one point object per species variant -----------------------
rng = np.random.default_rng(115077); SCAT = {k: [] for k in KIT}; ALLSTEM = STEM; BR = np.array([p['bole_diameter_m'] if p['kind'] in ('oak', 'hornbeam') else .75 if p['kind'] == 'stool' else .4 for p in plant]) * .5
def clearfilter(P, lane, foot, pad=.12):
    P = np.asarray(P).reshape(-1, 2)
    if not len(P): return P
    st, d, dist = station_offset(P); ok = (nearest_line(P, MOUNT)[1] > lane) & (nearest_line(P, WALK)[1] > foot) & ~village(P, .3); wall = np.zeros(len(P), bool)
    for a, b in SPEC['bank']['runs']: wall |= (st > a - .1) & (st < b + .1) & (d > -3.95) & (d < -3.12) & (dist < 6)
    ok &= ~wall
    for g in PLOTS: ok &= ~inside(P, g)
    for a in range(0, len(P), 3000):
        q = P[a:a + 3000]; ok[a:a + 3000] &= ((np.hypot(q[:, None, 0] - ALLSTEM[None, :, 0], q[:, None, 1] - ALLSTEM[None, :, 1]) - BR).min(1) > pad)
    return P[ok]
def strip(n, s0, s1, d0, d1, power=1.):
    s = rng.uniform(s0, s1, n); d = d0 + (d1 - d0) * rng.random(n)**power; return route_xy(s, d * rng.choice([-1, 1], n))
def beside(L, n, d0, d1): i = rng.integers(0, len(L), n); return L[i] + normals_along(L)[i] * (rng.uniform(d0, d1, n) * rng.choice([-1, 1], n))[:, None] + rng.normal(0, .1, (n, 2))
def patchy(P, k, cut): return P[wob(P, k) + rng.normal(0, .25, len(P)) > cut]
def sow(names, P, lo, hi, weights=None):
    P = np.asarray(P).reshape(-1, 2); w = rng.choice(len(names), len(P), p=weights)
    for i, n in enumerate(names): q = P[w == i]; SCAT[n].append(np.column_stack([q, rng.uniform(0, 2 * math.pi, len(q)), rng.uniform(lo, hi, len(q))]))
ss_ = lambda a, b, x: lane.ss(a, b, x)
trail_all = [TRAILS['Summit']] + list(FOOT.values()); HS = (453, END - .5)
# Grass starts as a trampled mat on the crumbling shoulder, rises to loose clumps, then seedheads.
def shoulder(n, s0, s1): return np.vstack([strip(n, s0, s1, 1.0, 4.9)])
cand = lambda k: np.vstack([shoulder(int(34000 * k), 440, END - .3), shoulder(int(36000 * k), 0, 440), beside(PACK, int(6000 * k), 1.0, 4.4), beside(TRAILS['Summit'], int(7000 * k), 1.0, 4.4)])
def keep(P, prob): return P[rng.random(len(P)) < prob]
def verge_sow(names, k, lo, hi, prob, tall, wts=None, foot=.55):
    P = clearfilter(cand(k), tall, foot, .05); e, cr, g = road(P); sow(names, keep(P, prob(P, e)), lo, hi, wts)
verge_sow(['TURF_Trampled_A', 'TURF_Trampled_B'], 1., .65, 1.15, lambda P, e: (e > -.12) * (e < 2.4) * np.exp(-(np.maximum(e - .5, 0) / 1.0)**2) * (.22 + .78 * lane.clump(P, .9, .4)) * np.clip(.35 + e * 1.6, .25, 1), 0., [.6, .4])
verge_sow(['GRASS_Short_A', 'GRASS_Green_B'], .36, .7, 1.1, lambda P, e: ss_(.25, 1.0, e) * np.exp(-(np.maximum(e - 1.6, 0) / 1.1)**2) * (.12 + .88 * lane.clump(P, 1.3, 1.1)), 2.32, [.35, .65], 1.0)
verge_sow(['GRASS_Dry_C', 'GRASS_Seedhead_D'], .25, .7, 1.1, lambda P, e: ss_(.7, 1.8, e) * lane.clump(P, .75, 2.4)**2 * (.45 + .55 * (canopy(P) > -2.5)), 2.62, [.5, .5], 1.35)
q = clearfilter(np.vstack([route_xy(rng.uniform(0, END, 11000), rng.normal(0, .24, 11000)), beside(PACK, 400, 0, .4), beside(TRAILS['Summit'], 1000, 0, .4)]), 0, 1.0); e, cr, g = road(q); sow(['TURF_CrownTuft_C', 'TURF_Trampled_B'], keep(q, cr**1.4 * (.3 + .7 * lane.clump(q, 2.1, .8)) * (g < .45)), .6, 1.1, [.72, .28])
P = np.vstack([beside(WALK, 7500, .35, 1.9)]); f = nearest_line(P, WALK)[1]; P = P[rng.random(len(P)) < ss_(.35, .75, f) * np.exp(-(np.maximum(f - .9, 0) / .55)**2) * (.18 + .82 * lane.clump(P, 1., .4))]; sow(['TURF_Trampled_A', 'TURF_Trampled_B'], clearfilter(P, 1.4, .30, .05), .6, 1.05, [.55, .45])
sow(['GRASS_Green_B', 'GRASS_Dry_C', 'GRASS_Seedhead_D'], (lambda q: keep(q, lane.clump(q, 1.1, 1.7)**1.5))(clearfilter(beside(WALK, 2600, 1.2, 3.0), 2.62, 1.25)), .65, 1.05, [.5, .3, .2])
fl = lambda q, p: keep(q, (lane.clump(q, .5, p) > .86) * .75); q = clearfilter(np.vstack([strip(1500, 440, END - .5, 2.7, 5.2), strip(2200, 0, 440, 2.7, 5.4), beside(WALK, 1100, 1.3, 3.2), beside(PACK, 260, 2.7, 5)]), 2.65, 1.2); sow(['FLOWER_Yellow_A'], fl(q, 3.1), .75, 1.1); sow(['FLOWER_Mallow_B'], fl(q, 5.2)[::2], .75, 1.1)
q = np.vstack([strip(420, 440, END - .3, 0, 1.75), strip(900, 0, 440, 0, 1.8), beside(PACK, 90, 0, 1.7), beside(TRAILS['Summit'], 200, 0, 1.7), beside(WALK, 380, 0, .5)]); q = q[~village(q, .25)]; sow(['GRIT_A', 'GRIT_B'], keep(q, .15 + .85 * lane.clump(q, 1.5, 3.3)**1.5), .7, 1.15)
for g in GAPS: q = rng.uniform(g.min(0), g.max(0), (420, 2)); sow(['GRASS_Dry_C', 'GRASS_Green_B'], clearfilter(q[inside(q, g)], 2.2, 1), .7, 1.2, [.7, .3])
# litter below the crowns
hero_box = lambda n, dmax: strip(n, *HS, 2.2, dmax)
sow(['LITTER_A', 'LITTER_B'], clearfilter(np.vstack([hero_box(2600, 12), strip(1500, 0, 453, 2.3, 7), beside(TRAILS['Summit'], 180, 2.3, 5), beside(WALK, 700, 1.1, 3.5)]), 2.1, 1.0, .02), .8, 1.25)
q = np.vstack([strip(650, *HS, 1.7, 3.6), strip(900, 0, 453, 1.7, 3.4)]); q = q[lane.clump(q, .8, 4.4) > .72]; sow(['LITTER_B', 'LITTER_C'], clearfilter(q, 1.5, 1., .02), .6, 1.05, [.45, .55])   # drifts caught in the shoulder
sow(['LITTER_C'], clearfilter(np.vstack([strip(520, *HS, .75, 2.4, .6), strip(900, 0, 453, .9, 2.4, .6), beside(WALK, 380, .2, 1.1), beside(PACK, 40, .8, 2.2)]), .7, .15, .02), .7, 1.1)
# fern on the shaded toe, thorn along the wood edge
stt = rng.uniform(461, 500, 60); toe_f = route_xy(stt, rng.uniform(-3.10, -2.92, 60)); up = route_xy(rng.uniform(456, 512, 170), rng.uniform(-7.5, -4.05, 170))
sow(['FERN_B'], clearfilter(toe_f, 2.7, 1), .5, .72)
sow(['FERN_A', 'FERN_B', 'FERN_C'], clearfilter(np.vstack([up, patchy(strip(560, *HS, 3.0, 10), .45, .02), patchy(strip(900, 0, 453, 3.0, 8), .3, .3), patchy(beside(WALK, 420, 1.8, 4.5), .4, .1), beside(TRAILS['Summit'], 70, 3.1, 5)]), 2.85, 2.0), .65, 1.15)
sow(['BRAMBLE_A', 'BRAMBLE_B'], clearfilter(np.vstack([patchy(strip(620, *HS, 3.5, 11), .5, -.2), patchy(strip(1500, 0, 453, 3.7, 10), .35, .05), patchy(beside(WALK, 380, 2.4, 6), .4, .05)]), 3.75, 2.55, .3), .6, 1.05)
sow(['BRAMBLE_C'], clearfilter(np.vstack([strip(330, *HS, 5.2, 15), strip(1100, 0, 453, 5.2, 16), beside(WALK, 260, 3.6, 9), beside(PACK, 45, 5.2, 11)]), 4.75, 3.9, .5), .7, 1.15)
# thin thicket and fern through the wider wood so trunks do not stand on a bare floor
q = np.column_stack([rng.uniform(-95, 105, 9000), rng.uniform(-78, 118, 9000)]); q = q[(canopy(q) < -.6)]; q = q[wob(q, .3) + rng.normal(0, .3, len(q)) > .05]
sow(['BRAMBLE_C', 'FERN_C', 'FERN_A', 'BRAMBLE_B'], clearfilter(q[:2600], 5.2, 3.9, .5), .7, 1.2, [.42, .22, .16, .20])
# loose stone, with a dense gravel pocket at S469
pk = route_xy(rng.normal(469.5, 1.0, 150), rng.normal(-2.6, .24, 150)); sow(['PEBBLE_A', 'PEBBLE_B'], np.vstack([pk, clearfilter(np.vstack([route_xy(rng.uniform(461, 497, 170), rng.normal(-2.6, .2, 170)), strip(260, *HS, 1.3, 2.7), strip(900, 0, 453, 1.3, 2.8), beside(WALK, 260, .6, 1.3)]), 1.25, .55)]), .6, 1.4, [.35, .65])
def gn_group(name, src):
    g = bpy.data.node_groups.new('GN_Place_' + name, 'GeometryNodeTree'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); a = g.nodes.new('NodeGroupInput'); z = g.nodes.new('NodeGroupOutput'); i = g.nodes.new('GeometryNodeInstanceOnPoints'); o = g.nodes.new('GeometryNodeObjectInfo'); o.inputs['Object'].default_value = src; o.inputs['As Instance'].default_value = True
    r = g.nodes.new('GeometryNodeInputNamedAttribute'); r.data_type = 'FLOAT_VECTOR'; r.inputs[0].default_value = 'euler'; s = g.nodes.new('GeometryNodeInputNamedAttribute'); s.data_type = 'FLOAT'; s.inputs[0].default_value = 'size'; L = g.links.new; L(a.outputs[0], i.inputs['Points']); L(o.outputs['Geometry'], i.inputs['Instance']); L(r.outputs[0], i.inputs['Rotation']); L(s.outputs[0], i.inputs['Scale']); L(i.outputs[0], z.inputs[0]); return g
lib = C_['99_PROTOTYPES']; kitobj = {n: obj('PROTO_' + n, me, lib, (-90 + 2.5 * i, 420, 0)) for i, (n, (me, t)) in enumerate(KIT.items())}; scat_rows = []
def scatter(n, A):
    if not len(A): return
    P = A[:, :2]; z = ground_z(P); e = .25; sx = (ground_z(P + [e, 0]) - ground_z(P - [e, 0])) / (2 * e); sy = (ground_z(P + [0, e]) - ground_z(P - [0, e])) / (2 * e); lay = 1. if n[:4] in ('LITT', 'PEBB', 'GRIT', 'TURF') else .35
    nrm = unit(np.stack([-sx * lay, -sy * lay, np.ones(len(P))], 1)); eu = np.array([(Vector(v).to_track_quat('Z', 'Y').to_matrix() @ Matrix.Rotation(y, 3, 'Z')).to_euler()[:] for v, y in zip(nrm, A[:, 2])])
    me = bpy.data.meshes.new('POINTS_' + n); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.column_stack([P, z]).astype(np.float32).ravel()); a = me.attributes.new('euler', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', eu.astype(np.float32).ravel()); a = me.attributes.new('size', 'FLOAT', 'POINT'); a.data.foreach_set('value', A[:, 3].astype(np.float32)); me.update()
    o = obj('SCATTER_' + n, me, C_['40_UNDERSTORY'], prototype=n); m = o.modifiers.new('Placement', 'NODES'); m.node_group = gn_group(n, kitobj[n]); scat_rows.extend([n, *p, h, *np.degrees(v), s] for p, h, v, s in zip(P, z, eu, A[:, 3]))
for n, L in SCAT.items():
    if L: scatter(n, np.vstack(L))
write_csv(ROOT / 'tables/UnderstoryInstances.csv', ['prototype', 'x_m', 'y_m', 'z_m', 'rot_x_deg', 'rot_y_deg', 'rot_z_deg', 'scale'], scat_rows); say('understory', len(scat_rows))

# ---- rocky gaps, plots ---------------------------------------------------------
rng = np.random.default_rng(909); rr = []
for k, g in enumerate(GAPS):
    c = g.mean(0); done = []
    for i in range(26):
        q = c + (g[rng.integers(len(g))] - c) * math.sqrt(rng.random()) * .85; n = ['ROCK_A', 'ROCK_B', 'ROCK_C'][min(2, i // 7)]
        if any(np.hypot(*(q - w)) < .9 for w in done): continue
        done.append(q); s = rng.uniform(.75, 1.3); y = rng.uniform(0, 6.28); z = float(ground_z(q)[0]) - .06; obj(f'ROCKYGAP_{k + 1}_{i:02d}_{n}', KIT[n][0], C_['50_ROCKY_GAPS'], (*q, z), y, s, prototype=n); rr.append([f'gap{k + 1}', n, *q, z, math.degrees(y), s])
write_csv(ROOT / 'tables/RockInstances.csv', ['gap', 'prototype', 'x_m', 'y_m', 'z_m', 'yaw_deg', 'scale'], rr)
for k, g in enumerate(PLOTS):
    b = Buf(); a, bb, c, d = g; crops = []
    for i in range(6):
        f = (i + .5) / 6; p = a + (bb - a) * f; q = d + (c - d) * f; e = unit(q - p); p = p + e * .4; q = q - e * .4; t = np.linspace(0, 1, 14)[:, None]; L = p + (q - p) * t; w = np.hypot(*(bb - a)) / 6 * .34; nn = np.array([-e[1], e[0]]); prof = [(-1, -.05), (-.6, .13), (0, .19), (.6, .13), (1, -.05)]; V = np.array([[*(l + nn * o * w * (1 + .06 * math.sin(j * 2.3 + i))), float(ground_z(l)[0]) + (h if 0 < j < 13 else -.05) * (1 + .12 * math.sin(j * 1.7 + 2 * i))] for j, l in enumerate(L) for o, h in prof]); F = [(j * 5 + s, j * 5 + s + 1, j * 5 + s + 6, j * 5 + s + 5) for j in range(13) for s in range(4)]
        if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][3]] - V[F[0][0]])[2] < 0: F = [x[::-1] for x in F]
        lo = np.array(F).ravel(); b.add(V, lo, np.full(len(F), 4), V[lo, :2] / 2.2, 0, (.62, .56, .5, 0)); crops += [(*(p + (q - p) * u), rng.uniform(0, 6.28), rng.uniform(.75, 1.25)) for u in np.arange(.04, 1, .42 / np.hypot(*(q - p))) if rng.random() > .12]
    obj(f'PLOT_{k + 1}_TilledBeds', b.mesh(f'PLOT_{k + 1}_TilledBeds', [M['soil']]), C_['60_DOMESTIC_PLOTS']); cr = np.array(crops); me = bpy.data.meshes.new(f'POINTS_CROP_{k + 1}'); me.vertices.add(len(cr)); me.vertices.foreach_set('co', np.column_stack([cr[:, :2], ground_z(cr[:, :2]) + .17]).astype(np.float32).ravel()); at_ = me.attributes.new('euler', 'FLOAT_VECTOR', 'POINT'); at_.data.foreach_set('vector', np.column_stack([0 * cr[:, 0], 0 * cr[:, 0], cr[:, 2]]).astype(np.float32).ravel()); at_ = me.attributes.new('size', 'FLOAT', 'POINT'); at_.data.foreach_set('value', cr[:, 3].astype(np.float32)); me.update(); o = obj(f'SCATTER_CROP_Plot{k + 1}', me, C_['60_DOMESTIC_PLOTS']); m = o.modifiers.new('Placement', 'NODES'); m.node_group = bpy.data.node_groups.get('GN_Place_CROP_Leafy_A') or gn_group('CROP_Leafy_A', kitobj['CROP_Leafy_A'])

# ---- prototype shelf, LODs and collision -----------------------------------
def outwards(me):
    c = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    for p in me.polygons:
        if p.normal.dot(p.center - c) < 0: p.flip()
    me.update(); return me
def prism(P0, r0, P1, r1, n=8):
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); v = [(P[0] + r * math.cos(a), P[1] + r * math.sin(a), P[2]) for P, r in ((P0, r0), (P1, r1)) for a in t]; return v, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
man = {}; x = -90
for n, info in PRO.items():
    r = info['r']; x += r + 1
    for l in (0, 1, 2): obj(f'PROTO_{n}_LOD{l}', info['mesh'][l], lib, (x, 440 + l * 18, 0))
    v = np.empty(len(info['mesh'][0].vertices) * 3, np.float32); info['mesh'][0].vertices.foreach_get('co', v); v = v.reshape(-1, 3); mi = np.empty(len(info['mesh'][0].polygons), np.int32); k = n.split('_')[0]
    if k in ('OAK', 'HORNBEAM', 'FIG'):   # centre and radius measured on the modelled bole
        H = 2.2 if k != 'FIG' else .45; seg = []
        for z in (.75 * H * .5, H): q = v[(np.abs(v[:, 2] - z) < .22) & (np.hypot(v[:, 0], v[:, 1]) < info['db'] * 1.1)]; c = (q.min(0) + q.max(0)) / 2; seg.append((c, float(np.percentile(np.hypot(*(q[:, :2] - c[:2]).T), 90))))
        (c0, r0), (c1, r1) = seg; c0 = np.array([*c0[:2], -.3]); c1 = np.array([*c1[:2], H + .2]); V, F = prism(c0, r0 * 1.12, c1, r1 * 1.02)
    else: V, F = prism((0, 0, -.2), .38, (0, 0, 1.5), .62)
    obj(f'UCX_{n}_LOD0_00', pymesh(f'UCX_{n}_00', V, F), ucx, (x, 440, 0), prototype=n, note='At shelf pivot; apply the tree instance transform'); x += r + 1
    man[n] = dict(kind=info['kind'], nominal_height_m=info['h'], nominal_crown_radius_m=info['r'], nominal_bole_m=info['db'], measured_top_m=round(info['top'], 3), measured_leaf_base_m=round(info['low'], 3), lean_offset_m=info['lean'], tris=[info['tris0'], info['tris1'], info['tris2']], placed=sum(t[2] == n for t in table_rows), collision=f'UCX_{n}_LOD0_00', suggested_lod_screen=[1., .32, .10])
import bmesh
for n in ('ROCK_A', 'ROCK_B', 'ROCK_C'):
    bm = bmesh.new(); bm.from_mesh(KIT[n][0]); P = [q.co.copy() for q in bm.verts]; bm.clear(); [bm.verts.new(q) for q in P]; h = bmesh.ops.convex_hull(bm, input=bm.verts[:], use_existing_faces=False); bmesh.ops.delete(bm, geom=[q for q in bm.verts if not q.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new('UCX_' + n); bm.to_mesh(me); bm.free(); obj(f'UCX_{n}_00', me, ucx, kitobj[n].location)
for o in ucx.objects: outwards(o.data)
json.dump(dict(trees=man, floor_kit={n: dict(tris=t, placed=sum(r[0] == n for r in scat_rows) or sum(r[1] == n for r in rr)) for n, (m, t) in KIT.items()}, terrain=dict(verts=len(XY), tris=len(TRI)), units='m', pivot='stem base at finished ground', instance_scale='xy,xy,z'), open(ROOT / 'tables/PrototypeManifest.json', 'w'), indent=1); say('collision')

# ---- guides ---------------------------------------------------------------------
gd = C_['90_GUIDES_not_for_export']
def empty(n, xyz, kind='PLAIN_AXES', size=.6, **pr):
    o = obj(n, None, gd, xyz, **pr); o.empty_display_type = kind; o.empty_display_size = size; return o
def line(n, P): return obj(n, pymesh(n, P, [], (), [(i, i + 1) for i in range(len(P) - 1)]), gd)
empty('ANCHOR_SpringLane_Entry_16_0', (16, 0, -.2955), 'ARROWS', 2); empty('ANCHOR_LocalOrigin_U201_V-688.5', (0, 0, 0), 'ARROWS', 2)
for r in rows('Protection.csv'):
    w = local([float(r['u']), float(r['v'])]); k = 'RETAIN' if r['action'] == 'retain' else 'MOVE' if r['action'].startswith('move') else 'REVIEW'; empty(f"GUIDE_{k}_{r['id']}", (*w, float(r['z']) - DATUM), 'CIRCLE' if k == 'RETAIN' else 'SPHERE' if k == 'MOVE' else 'CUBE', .8, action=r['action'], source_type=r['type'])
for n, L in [('Ride', RIDE), ('Pack', PACK), *TRAILS.items()]: line('AXIS_' + n, np.column_stack([L, ground_z(L) + .02]))
for n, L, hw, hh in [('Ride', RIDE, 2, 3.5), ('Straight', STRAIGHT, 2, 3.6), ('Pack', PACK, 2, 3.5), ('Summit', TRAILS['Summit'], 2, 3.6)] + [(k, v, .8, 2.4) for k, v in FOOT.items()]:
    q = L[::4]; m = normals_along(L)[::4]; g = ground_z(q); V = [(*(p + k * o), z + h) for p, k, z in zip(q, m, g) for o, h in ((-hw, 0), (-hw, hh), (hw, hh), (hw, 0))]; line('CLEARANCE_' + n, V)
for i, g in enumerate(GAPS): P = np.vstack([g, g[:1]]); line(f'ROCKYGAP_{i + 1}', np.column_stack([P, ground_z(P) + .1]))

# ---- staging ----------------------------------------------------------------------
sg = C_['95_STAGING_not_for_export']; D = json.loads((INP / 'Village-Dimensions.json').read_text()); wall = materials.flat('STAGING_Wall', (.52, .42, .29), .9); tile = materials.flat('STAGING_Terracotta', (.34, .115, .05), .85); vil = coll('VillageSilhouette_study', sg)
def box(n, r, z0, z1, mat): x0, y0, x1, y1 = r; v = [(a, b, c) for c in (z0, z1) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; obj('STAGING_' + n, pymesh(n, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], [mat]), vil)
def hip(n, r, z, a, b, mat): x0, y0, x1, y1 = r; v = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), a, b]; obj('STAGING_' + n, pymesh(n, v, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)], [mat]), vil)
hp = D['villa']['hip']; box('Villa', D['features']['house']['xyxy'], -.15, 6.3, wall); hip('VillaRoof', hp['drip_xyxy'], hp['drip_Z'], *hp['ridge_endpoints_XYZ'], tile); box('Flue', (22.41, 23.41, 22.99, 23.99), 6.5, 8.36, wall); box('Byre', D['features']['byre']['xyxy'], -.1, 3.3, wall); box('ByreRoof', D['byre']['roof']['drip_xyxy'], 3.3, 4.0, tile)
for i, n in enumerate(('C1', 'C2', 'C3')): r = D['features'][n]['xyxy']; f = D['features'][n]['base_Z']; o = .36; y = (r[1] + r[3]) / 2; box(n, r, f - .3, f + 2.85, wall); rg = f + D['cottages']['ridge_above_floor'][i]; hip(n + 'Roof', (r[0] - o, r[1] - o, r[2] + o, r[3] + o), f + 2.74, (r[0] - o, y, rg), (r[2] + o, y, rg), tile)
q = PRO['OAK_Broad_B']; obj('STAGING_SpringPlane_silhouette', q['mesh'][1], vil, (9.7, 15, .07), 2., (4.7 / 7.3, 4.7 / 7.3, .72))
scene.light(SC); so = bpy.data.objects['STAGING_Sun']; SC.collection.objects.unlink(so); sg.objects.link(so)
def cam(n, st, d, eye, look, fov=62, P=None):
    c = bpy.data.cameras.new('CAM_' + n); c.sensor_width = 36; c.angle = math.radians(fov); c.clip_start = .05; c.clip_end = 1500; w = route_xy(np.array([st]), np.array([d]))[0] if P is None else np.array(P); z = float(ground_z(w)[0]) + eye; o = obj('CAM_' + n, c, sg, (*w, z)); look = np.array(look, float); o.rotation_euler = Vector(look - [*w, z]).to_track_quat('-Z', 'Y').to_euler(); return o
def tgt(st, d, h): w = route_xy(np.array([st]), np.array([d]))[0]; return (*w, float(ground_z(w)[0]) + h)
cam('Saddle_ShadedBend_S471', 469.8, .45, 2.30, tgt(485, -1.0, 2.25), 66); cam('Saddle_FirstRoof_S493', 493.25, 0, 2.30, (23.2, 22.25, 5.2), 62); cam('Saddle_PackFork_S501', 501.5, 0, 2.30, (17.6, -24, .9), 70); cam('Saddle_Arrival_S522', 522, 0, 2.30, (17, 8, 1.6), 66); cam('Walker_Bank_S476', 476.2, .9, 1.62, tgt(481.5, -4.3, 1.15), 62); cam('Saddle_Ride_S118', 118, 0, 2.30, tgt(136, 0, 1.6), 66); cam('Saddle_Ride_S318', 318, 0, 2.30, tgt(336, 0, 1.8), 66)
f = TRAILS['Foot']; g = TRAILS['Fig']; i = 250; cam('Walker_Footpath_Hornbeam', 0, 0, 1.62, (*f[i + 32], float(ground_z(f[i + 32])[0]) + 1.4), 64, f[i]); cam('Walker_FigPath', 0, 0, 1.62, (*(g[62] * .55 + np.array([-7.5, 27.]) * .45), .9), 64, g[14]); cam('Oblique_BendAndFarm', 0, 0, 34, (13, -14, 2), 48, (-22, -78)); cam('Saddle_Verge_S488', 487.5, .55, 2.30, tgt(499, .35, .35), 60); cam('Low_Verge_S488', 487.5, 1.75, .42, tgt(496, .25, .22), 60); cam('Wear_CrownAndRuts', 331, .1, 1.35, tgt(340, 0, .1), 60); cam('Detail_RootBankFern', 481.6 - 4.2, -1.2, 1.05, tgt(480.2, -4.2, .55), 50)
SC.camera = bpy.data.objects['CAM_Saddle_ShadedBend_S471']; scene.settings(SC, 1536, 1024, 96); SC.render.filepath = '//renders/preview.png'
for im in bpy.data.images: im.pack(); im.filepath = '//textures/' + Path(im.filepath_raw).name
SC['coordinate_contract'] = 'X=U-201; Y=-688.5-V; Z=Zbank-57.47; metres; +Y uphill'; bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / 'Woodland_Coppice_Master.blend'), compress=True, relative_remap=True); say('SAVED', round((ROOT / 'Woodland_Coppice_Master.blend').stat().st_size / 1e6, 1), 'MB')
