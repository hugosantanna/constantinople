"""Reopen checks on the saved master. Writes tables/Validation.json. usage: run.sh ../Woodland_Coppice_Master.blend validate.py"""
import sys, json; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *; import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = {}; bad = []
def ck(n, ok, val=None): R[n] = {'pass': bool(ok), 'value': val}; print('PASS' if ok else 'FAIL', n, val, flush=True); ok or bad.append(n)
D = bpy.data; SC = bpy.context.scene
ck('no_linked_libraries', not D.libraries, len(D.libraries)); ck('images_packed_and_sized', all(i.packed_file and i.size[0] for i in D.images if i.type == 'IMAGE'), len(D.images)); ck('image_paths_relative', all(i.filepath.startswith('//') for i in D.images if i.type == 'IMAGE'))
use = [m for m in D.meshes if m.polygons and m.users]; prod = [m for m in use if '_LOD' in m.name or m.name.split('_')[0] in ('FERN', 'BRAMBLE', 'GRASS', 'LITTER', 'ROCK', 'PEBBLE', 'CROP', 'BANK', 'PLOT', 'TERRAIN', 'TURF', 'FLOWER', 'GRIT')]
def co(m): v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', v); return v.reshape(-1, 3)
CO = {m.name: co(m) for m in prod}; ck('finite_vertices', all(np.isfinite(v).all() for v in CO.values()), len(prod)); ck('uv_colour_material_on_every_production_mesh', all(m.uv_layers and m.color_attributes and len(m.materials) and all(m.materials) for m in prod))
def uvrange(m): u = np.empty(len(m.loops) * 2, np.float32); m.uv_layers[0].data.foreach_get('uv', u); return np.isfinite(u).all() and np.ptp(u) > .01
ck('uvs_finite_nonzero', all(uvrange(m) for m in prod)); deg = {}
for m in prod:
    a = np.empty(len(m.polygons), np.float32); m.polygons.foreach_get('area', a); q = int((a < 1e-10).sum()); deg[m.name] = q
ck('degenerate_faces_below_0.1_percent', all(q <= .001 * len(D.meshes[n].polygons) + 1 for n, q in deg.items()), {n: q for n, q in deg.items() if q})
mats = {s for m in prod for s in m.materials}; ck('materials_have_textures_and_viewport_colour', all(any(n.type == 'TEX_IMAGE' and n.image for n in s.node_tree.nodes) for s in mats), sorted(s.name for s in mats))
# normals: bole faces point away from the stem axis, floor faces up
def outward(m):
    n = len(m.polygons); c = np.empty(n * 3, np.float32); k = np.empty(n * 3, np.float32); a = np.empty(n, np.int32); m.polygons.foreach_get('center', c); m.polygons.foreach_get('normal', k); m.polygons.foreach_get('material_index', a); c = c.reshape(-1, 3); k = k.reshape(-1, 3); q = (a == 0) & (c[:, 2] > .9) & (c[:, 2] < 1.6) & (np.hypot(c[:, 0], c[:, 1]) < .9); return float(((c[q, :2] - c[q, :2].mean(0)) * k[q, :2]).sum(1).__gt__(0).mean())
ov = {m.name: round(outward(m), 3) for m in prod if m.name.endswith('LOD0') and m.name[0] in 'OH'}; ck('bole_normals_outward', min(ov.values()) > .85, ov)
T = D.objects['TERRAIN_Woodland_Finished']; tv = CO[T.data.name]; tn = np.empty(len(T.data.polygons) * 3, np.float32); T.data.polygons.foreach_get('normal', tn); ck('terrain_normals_up', tn[2::3].min() > 0, float(tn[2::3].min())); idx = np.empty(len(T.data.loops), np.int32); T.data.loops.foreach_get('vertex_index', idx); BV = BVHTree.FromPolygons([tuple(map(float, v)) for v in tv], idx.reshape(-1, 3).tolist())
def mz(p): h = BV.ray_cast(Vector((float(p[0]), float(p[1]), 60)), Vector((0, 0, -1)))[0]; return np.nan if h is None else h.z
ck('village_rectangle_left_open', np.isnan(mz((16, 14))) and np.isnan(mz((1, 1))) and not np.isnan(mz((16, -.05))))
# ---- schedule ----
TR = [o for c in D.collections['30_TREES'].children for o in c.objects]; S0 = {r['id']: r for r in rows('Planting.csv')}; ck('tree_count_and_unique_ids', len(TR) == 1432 and len({o['schedule_id'] for o in TR}) == 1432, len(TR))
pos = np.array([list(o.location) for o in TR]); want = np.array([[*local([float(S0[o['schedule_id']]['u']), float(S0[o['schedule_id']]['v'])]), float(S0[o['schedule_id']]['z']) - DATUM] for o in TR]); ck('stem_positions_match_schedule', np.abs(pos - want).max() < 2e-4, float(np.abs(pos - want).max()))
gz = np.array([mz(p) for p in pos]); ck('stems_meet_modelled_ground', np.nanmax(np.abs(gz - pos[:, 2])) < .12, {'max_m': float(np.nanmax(np.abs(gz - pos[:, 2]))), 'p99_m': float(np.nanpercentile(np.abs(gz - pos[:, 2]), 99))}); unique = {o.data.name for o in TR}; ck('linked_prototype_meshes', len(unique) <= 57, len(unique))
lines = {'Ride': (DXY, 2., 3.5), 'Straight': (np.stack([np.full(400, 16.), np.linspace(-31.5, 0, 400)], 1), 2., 3.6), 'Pack': (path_line(RIDGE, .1, 5), 2., 3.5), 'Summit': (path_line(GROVE['paths']['Summit'], .1), 2., 3.6)}; lines.update({k: (path_line(v, .1), .8, 2.4) for k, v in GROVE['paths'].items() if k != 'Summit'})
least = {k: 99. for k in lines}; hits = []; over_r = 0; over_h = 0; fence = -99; cache = {}
for o in TR:
    s = S0[o['schedule_id']]; cr = local([float(s['crown_u']), float(s['crown_v'])]); r = float(s['crown_radius_m']); c, q = math.cos(o.rotation_euler.z), math.sin(o.rotation_euler.z); sx, _, sz = o.scale; near = [k for k, (l, hw, n) in lines.items() if np.hypot(*(l - cr).T).min() < r + hw + .5]
    for l in (0, 1, 2):
        v = CO[f"{o['prototype']}_LOD{l}"]; X = np.stack([(v[:, 0] * c - v[:, 1] * q) * sx + o.location.x, (v[:, 0] * q + v[:, 1] * c) * sx + o.location.y], 1); Z = v[:, 2] * sz + o.location.z; over_r = max(over_r, float(np.hypot(*(X[v[:, 2] > .9] - cr).T).max() - r)); over_h = max(over_h, float(v[:, 2].max() * sz - float(s['height_m'])))
        if o['schedule_id'] in ('O008', 'H008'): fence = max(fence, float(X[:, 1].max()))
        for k in near:
            L, hw, need = lines[k]; m = (Z - o.location.z < 6.5) & (Z > o.location.z - .02)
            if not m.any(): continue
            P = X[m]; b0, b1 = P.min(0) - 3, P.max(0) + 3; LL = L[(L > b0).all(1) & (L < b1).all(1)]
            if not len(LL): continue
            i, d = nearest_line(P, LL); w = d < hw
            if w.any(): h = float((Z[m][w] - ground_z(P[w])).min()); least[k] = min(least[k], h); h < need and hits.append((o.name, l, k, round(h, 2)))
ck('crowns_inside_plan_allowance', over_r < .01, over_r); ck('heights_inside_schedule', over_h < .01, over_h); ck('threshold_crowns_stay_south_of_village', fence < 0, fence); ck('headroom_all_lods', not hits, {'lowest_m': {k: round(v, 2) for k, v in least.items()}, 'hits': hits[:20]})
# ---- understory in the reserved widths ----
und = {}; inv = []
for r in rows('../tables/UnderstoryInstances.csv'): und.setdefault(r['prototype'], []).append([float(r['x_m']), float(r['y_m']), float(r['z_m']), float(r['rot_z_deg']), float(r['scale'])])
tall = {}
for n, A in und.items():
    A = np.array(A); v = CO[n]; far = float(np.hypot(v[:, 0], v[:, 1]).max())
    for k, (L, hw, need) in lines.items():
        d = nearest_line(A[:, :2], L)[1]
        for a in A[d < hw + far * A[:, 4]]:
            t = math.radians(a[3]); P = np.stack([(v[:, 0] * math.cos(t) - v[:, 1] * math.sin(t)) * a[4] + a[0], (v[:, 0] * math.sin(t) + v[:, 1] * math.cos(t)) * a[4] + a[1]], 1); LL = L[np.hypot(*(L - a[:2]).T) < 6]; w = nearest_line(P, LL)[1] < hw
            if w.any(): tall[(n, k)] = max(tall.get((n, k), 0), float((v[w, 2] * a[4]).max()))
mt = {f'{n}|{k}': round(h, 2) for (n, k), h in tall.items() if h > .2}; ck('nothing_above_0.45m_in_reserved_width', not tall or max(tall.values()) < .45, mt)
# ---- levels ----
sec = table('Section-A.csv'); e = [abs(mz(local([u, v])) - (dz - DATUM)) for d, u, v, g, dz in sec]; ck('section_A_level_error', max(e) < .03, round(max(e), 4)); st = np.arange(1, END - 1, 1.); q = route_xy(st); e = np.array([mz(p) for p in q]) - route_z(st); ck('ride_centreline_level_error', np.abs(e).max() < .03, float(np.abs(e).max()))
bk = rows('Bank.csv'); e = [mz(local([float(b['swale_invert_u']), float(b['swale_invert_v'])])) - (float(b['swale_invert_z']) - DATUM) for b in bk if 460.5 <= float(b['station_m']) <= 497.5]; ck('swale_invert_error', max(map(abs, e)) < .03, round(max(map(abs, e)), 4))
bank = np.vstack([CO[o.data.name] for o in D.collections['20_STONE_BANK'].objects]); s, d, _ = station_offset(bank[:, :2]); m = (np.abs(s - 480.05) < .5) & (d < -3.15) & (d > -3.95); top = bank[m, 2].max() - (float(np.interp(480.05, S, H[list(DS).index(-3)])) - DATUM) ; toe = float(route_z(np.array([480.05]), np.array([-3.25]))[0]); ck('bank_height_at_A', abs(bank[m, 2].max() - toe - .58) < .04, round(float(bank[m, 2].max() - toe), 3)); ck('bank_outside_reserve', d[bank[:, 2] > -9].max() < -2.0, round(float(d.max()), 3))
# ---- worn surface ----
s0 = np.arange(441, 536, .5); ds_ = np.arange(-1.4, 1.41, .1); W0 = np.array([[mz(route_xy(np.array([a]), np.array([b]))[0]) for b in ds_] for a in s0]); BASE = np.array([finish_z(np.full(len(ds_), a), ds_) for a in s0]); dv = W0 - BASE; ck('channel_depth_shallow', -.045 < dv.min() < -.015 and dv.max() < .02, {'deepest_m': float(dv.min()), 'berm_m': float(dv.max())})
lo = {k: ds_[m][dv[:, m].argmin(1)] for k, m in (('left', ds_ < -.3), ('right', ds_ > .3))}; act = {k: dv[:, m].min(1) < -.008 for k, m in (('left', ds_ < -.3), ('right', ds_ > .3))}; ck('two_channels_near_0.62_and_intermittent', all(abs(abs(lo[k][act[k]].mean()) - .62) < .08 and .3 < act[k].mean() < .98 for k in lo), {k: {'mean_offset_m': float(lo[k][act[k]].mean()), 'length_with_channel': float(act[k].mean())} for k in lo})
fx = np.linspace(14.1, 17.9, 39); ck('farm_threshold_level_undisturbed', max(abs(mz((x, -.004)) - float(grid_z([[x, 0.]])[0])) for x in fx) < .006, {'max_m': max(abs(mz((x, -.004)) - float(grid_z([[x, 0.]])[0])) for x in fx), 'centre_z': mz((16, -.004))})
cz = np.array([lane.crown(a, np.zeros_like(a), END, 0., [(474, 491), (502, 514)]) for a in [np.arange(0, END, .5)]][0]); hw = np.stack([lane.half(a, 0 * a + b, END, 0., 1.5, 480.05) for a in [np.arange(0, END, .5)] for b in (-1., 1.)]); ck('edges_and_crown_irregular', .15 < (cz > .3).mean() < .7 and hw.std() > .12, {'crown_tufted_length': float((cz > .3).mean()), 'half_width_min_mean_max': [float(hw.min()), float(hw.mean()), float(hw.max())]})
# ---- collision ----
def convex(o):
    v = co(o.data); c = v.mean(0); w = 0
    for p in o.data.polygons: n = np.array(p.normal); f = n @ (v - np.array(p.center)).T; w = max(w, float(f.max()))
    return w
UC = D.collections['80_COLLISION_UCX'].objects; cv = {o.name: convex(o) for o in UC}; ck('ucx_convex_and_outward', max(cv.values()) < .012, {'count': len(cv), 'worst_m': round(max(cv.values()), 4), 'which': max(cv, key=cv.get)})
# ---- sightlines through actual leaves ----
dg = bpy.context.evaluated_depsgraph_get(); targets = {'ridge': [(23.2, 21.7 + .11 * i, 7.80) for i in range(11)], 'near_right_eave': [(26.9 - .15 * i, 18.02, 6.3) for i in range(11)]}; sight = {}
for sta in [470, 475, 480, 485, 488, 491, 493.25, 495, 497.5, 500, 503, 506, 510, 515, 522, 532.32]:
    p = route_xy(np.array([sta]))[0]; eye = Vector((*p, float(ground_z(p)[0]) + 2.30)); row = {}
    for k, tg in targets.items():
        n = 0; tot = 0
        for t in tg:
            for j in (-.12, 0, .12):
                a = eye + Vector((j, 0, 0)); v = Vector(t) - a; L = v.length; ok, loc, _, _, o, _ = SC.ray_cast(dg, a, v.normalized(), distance=L + .5); tot += 1; n += (not ok) or (loc - Vector(t)).length < .7 or o.name.startswith('STAGING_VillaRoof')
        row[k] = round(n / tot, 2)
    sight[str(sta)] = row
print('SIGHT', json.dumps(sight)); R['sightline_clear_fraction_authoring_lods'] = sight
R['budget'] = {'objects': len(D.objects), 'meshes': len(D.meshes), 'file_MB': round(Path(D.filepath).stat().st_size / 1e6, 1)}
tr = {m.name: int(len(m.loops) - 2 * len(m.polygons)) for m in prod}; R['budget']['tree_tris_if_all_LOD0'] = sum(tr[f"{o['prototype']}_LOD0"] for o in TR); R['budget']['tree_tris_authoring_lods'] = sum(tr[o.data.name] for o in TR); R['budget']['tree_tris_if_all_LOD2'] = sum(tr[f"{o['prototype']}_LOD2"] for o in TR); R['budget']['unique_production_tris'] = sum(tr.values()); print(R['budget'])
R['summary'] = {'passed': sum(v.get('pass', False) for v in R.values() if isinstance(v, dict)), 'failed': bad}; (ROOT / 'tables/Validation.json').write_text(json.dumps(R, indent=1, default=float)); print('SUMMARY', R['summary'])
if bad: sys.exit(1)
