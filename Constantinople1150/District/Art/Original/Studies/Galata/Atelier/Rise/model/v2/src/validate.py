"""Reopened-master checks. Run on GalataRise_Planting_v2.blend. Writes tables/Validation.json only."""
import bpy, sys, json, hashlib; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import *
D = bpy.data; R = {}; I = list(csv.DictReader((TAB/'CoverInstances.csv').open(encoding='utf-8'))); O = {o.name: o for o in D.objects}; R['blend_sha256'] = hashlib.sha256(Path(D.filepath).read_bytes()).hexdigest()
ext = {}
for m in D.meshes:
    if m.name.endswith('_LOD0'): v = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', v); ext[m.name[:-5]] = v.reshape(-1, 3)
g = [r for r in I if r['layer'][:2] in ('20', '21', '22', '23', '24', '25', '26')]; miss = [r['id'] for r in g if f"{r['prototype']}_{int(r['id']):05d}" not in O]; R['cover_instances'] = len(g); R['missing_objects'] = len(miss)
P = np.array([[float(r['X']), float(r['Y']), float(r['H'])] for r in g]); s, t, d = station(P[:, :2]); cor = np.array([r['zone'] == 'corridor' for r in g]); new = np.array([r['zone'] == 'issue2' for r in g]); low = []; top = np.zeros(len(g)); inl = np.zeros(len(g)); z, _ = LAND.at(P[:, :2])
for nm in {r['prototype'] for r in g}:
    q = [i for i, r in enumerate(g) if r['prototype'] == nm]; V = ext[nm]; keep = np.unique(np.concatenate([np.argsort(V @ e)[-3:] for e in np.array([[math.cos(a), math.sin(a), h] for a in np.arange(24)*math.pi/12 for h in (0, .5)]+[[0, 0, 1]])])); V = V[keep]
    M = np.array([np.array(O[f"{nm}_{int(g[i]['id']):05d}"].matrix_world)[:3] for i in q]); W = np.einsum('nij,vj->nvi', M[:, :, :3], V)+M[:, None, :, 3]; top[q] = (W[..., 2].max(1)-z[q]); a = station(W[..., :2].reshape(-1, 2))[2].reshape(len(q), -1); inl[q] = 2-a.min(1)
R['max_height_above_grade_m'] = {k: round(float(top[m].max()), 3) for k, m in (('corridor', cor), ('issue1_verges', ~cor & ~new), ('issue2', new))}
R['foliage_past_the_4m_lane_edge'] = {'issue1+2_count_over_20mm': int(((inl > .02) & ~cor).sum()), 'worst_m': round(float(inl[~cor].max()), 3)}; R['roots_vs_grade_m'] = [round(float(v), 4) for v in np.percentile(P[:, 2]-z, [0, 50, 100])]
f = FIELD.at('inside', P[:, :2]); R['issue2_origins_outside_field'] = int((f[new] < 0).sum()); hd = np.minimum(house_d(P[:, :2]), path_d(P[:, :2])-.6); R['issue2_on_paths_or_houses'] = int((hd[new] < 0).sum())
nn = np.array([[float(r[k]) for k in ('nx', 'ny', 'nz')] for r in g]); R['scale_range'] = [min(float(r['scale']) for r in g), max(float(r['scale']) for r in g)]
low = {}
for q in OAKS:
    V = ext['OAK_'+q['id']]+[q['x'], -q['y'], float(O['RISE_OAK_'+q['id']].location.z)]; _, tt, dd = station(V[::7, :2]); m = dd < 2.05; zz = LAND.at(V[::7, :2][m])[0]; low[q['id']] = round(float((V[::7, 2][m]-zz).min()), 3) if m.any() else 'no crown over lane'
R['oak_clear_height_over_lane_m'] = low; R['fruit'] = {q['id']: dict(radius=[round(float(np.hypot(*ext['FRUIT_'+q['id']][:, :2].T).max()), 3), q['radius']], height=[round(float(ext['FRUIT_'+q['id']][:, 2].max()), 3), q['height']]) for q in ORCH['trees']}
bad = 0; nouv = []; deg = {}
for m in D.meshes:
    if not len(m.polygons): continue
    if not m.uv_layers and not m.name.startswith('UCX') and 'GUIDE' not in m.name: nouv.append(m.name)
    a = np.empty(len(m.polygons), np.float32); m.polygons.foreach_get('area', a); k = int((a < 1e-10).sum()); deg.update({m.name: k} if k else {})
R['meshes_without_uv'] = nouv[:20]; R['zero_area_polygons'] = deg; R['images'] = {i.name: [i.filepath, Path(bpy.path.abspath(i.filepath)).exists()] for i in D.images if i.source == 'FILE'}; R['images_all_relative_and_present'] = all(v[0].startswith('//') and v[1] for v in R['images'].values()); R['libraries'] = len(D.libraries); R['far'] = {'placed': len(D.collections['40_FAR_SKYLINE_TREES'].objects), 'held': len(D.collections['41_FAR_HELD_CONFLICTS'].objects)}
tr = lambda me: sum(len(p.vertices)-2 for p in me.polygons); T = {}; cnt = {}
for r in I: cnt[r['prototype']] = cnt.get(r['prototype'], 0)+1
R['unique_LOD_mesh_tris'] = int(sum(tr(m) for m in D.meshes if '_LOD' in m.name)); pj = json.loads((TAB/'Prototypes.json').read_text()); R['placed_LOD0_tris_if_no_LOD'] = int(sum(pj[k]['tris'][0]*v for k, v in cnt.items())); R['placed_LOD2_tris'] = int(sum(pj[k]['tris'][2]*v for k, v in cnt.items()))
(TAB/'Validation.json').write_text(json.dumps(R, indent=1)); print(json.dumps({k: v for k, v in R.items() if k != 'images'}, indent=0))
