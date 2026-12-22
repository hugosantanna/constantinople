"""Raw runtime export of the frozen master. Opens the blend, writes runtime/Scene and runtime/Textures, saves no blend.
usage: blender -b GalataRise_Planting_v2.blend --python runtime/src/export.py -- <game Art/Scene folder, read only, for the existing ground colour>"""
import bpy, sys, json, csv, math, struct, hashlib, shutil, time; from pathlib import Path
HERE = Path(__file__).resolve().parents[1]; ROOT = HERE.parent; sys.path.insert(0, str(ROOT/'src'))
import numpy as np
from common import LAND, FIELD, ORCH, TAB, TEX, fbm, ss
D = bpy.data; GAME = Path(sys.argv[sys.argv.index('--')+1]); OUTS = HERE/'Scene'; OUTT = HERE/'Textures'; T0 = time.time(); SEA = 34.2
for f in [*OUTS.glob('GT_R_*'), *OUTT.glob('GT_R_*')]: f.unlink()
sha = lambda b: hashlib.sha256(b).hexdigest(); MASTER = sha(Path(D.filepath).read_bytes()); MESH = {}; MATS = {}; ACT = []; NOTE = {'dropped': {}, 'variants': {}}
VT = np.dtype([('pos', '<3f'), ('normal', '<3f'), ('uv', '<2f'), ('detail', '<2f'), ('rgba', '4u1')]); assert VT.itemsize == 44
def say(*a): print(f'{time.time()-T0:6.1f}', *a, flush=True)
# ---- textures ----------------------------------------------------------------
def pix(name):
    i = D.images.load(str(TEX/(name+'.png')), check_existing=False); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w*h*4, np.float32); i.pixels.foreach_get(a); D.images.remove(i); return a.reshape(h, w, 4)
def png(name, a):
    h, w = a.shape[:2]; assert max(h, w) <= 2048; i = D.images.new('tmp', w, h, alpha=False); i.colorspace_settings.name = 'Non-Color'; b = np.ones((h, w, 4), np.float32); b[..., :3] = np.clip(a[..., :3], 0, 1); i.pixels.foreach_set(b.ravel()); i.file_format = 'PNG'; i.filepath_raw = str(OUTT/(name+'.png')); i.save(); D.images.remove(i)
lin = lambda v: np.where(v > .04045, ((v+.055)/1.055)**2.4, v/12.92); DONE = {}; MEAN = {}
def colour(src):
    if src not in DONE: a = pix(src); DONE[src] = ('GT_R_Farm_'+src[2:-3] if src.endswith('_BC') else 'GT_R_'+src[2:-2])+'_C'; MEAN[src] = lin(a[..., :3]).reshape(-1, 3).mean(0); png(DONE[src], a)
    return DONE[src]
def normal(src, k=1.):
    """Blender sources are OpenGL. The game importer takes DirectX green."""
    key = (src, k)
    if key not in DONE: a = pix(src)[..., :3]*2-1; a[..., :2] *= k; a[..., 1] *= -1; a /= np.linalg.norm(a, axis=-1, keepdims=True); DONE[key] = 'GT_R_'+('Farm_' if (TEX/(src[:-2]+'_BC.png')).exists() else '')+src[2:]; png(DONE[key], a*.5+.5)
    return DONE[key]
def arm(src, rough_only):
    if ('arm', src) not in DONE:
        a = pix(src)[..., :3]
        if rough_only: a = np.stack([np.ones_like(a[..., 0]), a[..., 0], np.zeros_like(a[..., 0])], -1)
        DONE['arm', src] = 'GT_R_'+('Farm_' if rough_only else '')+src[2:].rsplit('_', 1)[0]+'_M'; png(DONE['arm', src], a)
    return DONE['arm', src]
HEAD = 1.25; SLOT = {}    # vertex colour headroom restored by the material colour
def mat(blender, name, col, rough, cmap, nmap=None, amap=None, uv=1., **kw):
    MATS[name] = dict(color=[round(float(c), 5) for c in col], rough=rough, metal=0., metres=[1., 1.], colorMap=colour(cmap), **({'normalMap': normal(nmap)} if nmap else {}), **({'armMap': arm(amap, True)} if amap else {}), **kw)
    if blender: SLOT[blender] = (name, uv, HEAD if kw.get('foliage') or blender.startswith('M_Rise_') and 'Farm' not in blender else 1.)
h = lambda *c: [HEAD*q for q in c]; LEAF = dict(both=True, foliage=True); A = 'T_Leaf_Atlas_D'
mat('M_Rise_Grass_Green', 'GT_R_Grass', h(1.15, 1.38, 2.9), .72, A, wind=True, **LEAF); mat('M_Rise_Grass_Dry', 'GT_R_Straw', h(.80, .82, 1.25), .72, 'T_Straw_D', wind=True, **LEAF); mat('M_Rise_Herb', 'GT_R_Herb', h(1.05, 1.32, 2.5), .68, A, wind=True, **LEAF)
mat('M_Rise_Leaf_Oak', 'GT_R_OakLeaf', h(1, 1, 1), .62, A, **LEAF); mat('M_Rise_Scrub', 'GT_R_Scrub', h(1, 1, 1), .72, A, **LEAF); mat('M_Rise_Petal', 'GT_R_Petal', h(1, 1, 1), .65, 'T_Petal_D', wind=True, **LEAF); mat('M_Rise_Leaf_Dry', 'GT_R_LeafLitter', h(1, 1, 1), .8, 'T_Leaf_Dry_D', **LEAF); mat('M_Rise_Far_Foliage', 'GT_R_FarFoliage', h(1, 1, 1), .8, A, **LEAF)
mat('M_Rise_Bark_Oak', 'GT_R_OakBark', h(1, 1, 1), .92, 'T_Bark_Oak_D', 'T_Bark_Oak_N'); mat('M_Rise_Wood_Weathered', 'GT_R_DeadWood', h(1, 1, 1), .92, 'T_Bark_Hornbeam_D', 'T_Bark_Hornbeam_N', uv=2.); mat('M_Rise_Twig', 'GT_R_Twig', h(1, 1, 1), .92, 'T_Bark_Hornbeam_D', both=True); mat('M_Rise_Limestone', 'GT_R_FieldStone', h(1, 1, 1), .92, 'T_Fieldstone_D', 'T_Fieldstone_N', uv=1.3); mat('M_Rise_Far_Bark', 'GT_R_FarBark', h(1, 1, 1), .95, 'T_Bark_Oak_D')
for m in list(D.materials):
    if m.name.startswith('M_Rise_Farm_') and m.node_tree:
        im = [n.image for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]; f = {q.rsplit('_', 1)[1]: q for q in (i.filepath.replace(chr(92), '/').split('/')[-1][:-4] for i in im)}; k = [n.inputs[7].default_value[:3] for n in m.node_tree.nodes if n.type == 'MIX' and not n.inputs[7].is_linked]; mat(m.name, 'GT_R_Farm_'+m.name[12:].split('.')[0], k[0] if k else (1, 1, 1), 1., f['BC'], f['N'], f['R'])
MATS['GT_R_Collision'] = dict(color=[.7, .1, .1], rough=.9, metal=0., metres=[1., 1.])
# ---- meshes ------------------------------------------------------------------
def read(me, attr='Tint'):
    """Corner stream of a Blender mesh: position, normal, uv, colour, and slot per triangle."""
    me.calc_loop_triangles(); nl = len(me.loops); nt = len(me.loop_triangles); g = lambda c, p, n, t=np.float32: (lambda a: (c.foreach_get(p, a), a)[1])(np.empty(n, t)); co = g(me.vertices, 'co', len(me.vertices)*3).reshape(-1, 3); vi = g(me.loops, 'vertex_index', nl, np.int32); cn = g(me.corner_normals, 'vector', nl*3).reshape(-1, 3); vn = g(me.vertex_normals, 'vector', len(co)*3).reshape(-1, 3); lt = g(me.loop_triangles, 'loops', nt*3, np.int32); mi = g(me.loop_triangles, 'material_index', nt, np.int32)
    uv = g(me.uv_layers[0].data, 'uv', nl*2).reshape(-1, 2) if me.uv_layers else np.zeros((nl, 2), np.float32); c = me.color_attributes.get(attr) or me.color_attributes.get('Col') or me.color_attributes.get('Tint'); col = g(c.data, 'color', len(c.data)*4).reshape(-1, 4) if c else np.ones((len(co), 4), np.float32); col = col[vi] if c is None or c.domain == 'POINT' else col
    T3 = lambda a: a.reshape(nt, 3, -1); return dict(co=T3(co[vi[lt]]), n=T3(cn[lt]), sn=T3(vn[vi[lt]]), uv=T3(uv[lt]), col=T3(col[lt]), mi=mi, mats=[m.name if m else '' for m in me.materials])
def write(name, parts, collision=False, proxy=False, nanite=True, cast=True, df=False):
    """parts: material name -> (pos, normal, uv, rgba 0..1) corner arrays in Blender axes, one row per corner."""
    assert name.isascii() and len(name) < 55 and name not in MESH; V = []; F = []; n0 = 0; lost = 0
    for i, (p, n, uv, c) in enumerate(parts.values()):
        r = np.empty(len(p), VT); r['pos'] = np.round(p*[1, -1, 1], 5); q = n*[1, -1, 1]; r['normal'] = np.round(q/np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None], 4); r['uv'] = np.round(np.column_stack([uv[:, 0], 1-uv[:, 1]]), 5); r['detail'] = r['uv']; r['rgba'] = np.round(np.clip(c, 0, 1)*255); u, inv = np.unique(r.view(np.uint8).reshape(len(r), 44), axis=0, return_inverse=True); v = np.ascontiguousarray(u).view(VT).ravel(); t = inv.reshape(-1, 3); a, b, e = (v['pos'][t[:, k]].astype(float) for k in range(3)); w = np.cross(b-a, e-a); ok = (w*w).sum(1) > 1e-16; lost += int((~ok).sum()); t = t[ok]; V.append(v); F.append(np.column_stack([t+n0, np.full(len(t), i)]).astype('<i4')); n0 += len(v)
    V = np.concatenate(V); F = np.concatenate(F); assert np.isfinite(V['pos']).all() and np.isfinite(V['normal']).all() and np.isfinite(V['uv']).all()
    m = dict(materials=list(parts), nanite=bool(nanite and not proxy and len(F) >= 64), collision=collision, proxy=proxy, cast=bool(cast and not proxy), df=bool(df and not proxy), triangles=len(F), bbox=[np.round(V['pos'].min(0).astype(float), 4).tolist(), np.round(V['pos'].max(0).astype(float), 4).tolist()]); payload = struct.pack('<4i', 115023, len(V), len(F), len(parts))+V.tobytes()+F.tobytes(); m['hash'] = sha(json.dumps(m, sort_keys=True).encode()+payload); MESH[name] = m; (OUTS/(name+'.regia')).write_bytes(payload); NOTE['degenerates_removed'] = NOTE.get('degenerates_removed', 0)+lost; return name
def pack(s, R=None, t=(0, 0, 0), tint=(1, 1, 1), skirt=0., into=None):
    """Applies a rotation, the instance colour and the root skirt, grouped by game material."""
    out = {} if into is None else into
    for i, bm in enumerate(s['mats']):
        q = s['mi'] == i
        if not q.any(): continue
        nm, us, hd = SLOT[bm]; blade = bm in ('M_Rise_Grass_Green', 'M_Rise_Grass_Dry'); p = s['co'][q].reshape(-1, 3).astype(float); n = (s['sn'] if blade else s['n'])[q].reshape(-1, 3).astype(float); c = s['col'][q].reshape(-1, 4).copy(); c[:, :3] *= np.array(tint, float)/hd
        if skirt and (blade or 'Twig' in bm): g = (p[:, 2] < .004) & (c[:, 3] < .02); p[g, 2] -= skirt*np.hypot(p[g, 0], p[g, 1])+.008
        if R is not None: p = p@R.T; n = n@R.T
        a = (p+t, n, s['uv'][q].reshape(-1, 2)*us, c); out[nm] = tuple(np.concatenate(k) for k in zip(out[nm], a)) if nm in out else a
    return out
def actor(name, x, y, H, yaw, sx, sy, sz, cull): ACT.append([name, round(float(x), 5), round(float(-y), 5), round(float(H)-SEA, 5), round(float((-yaw+180) % 360-180), 4), round(float(sx), 5), round(float(sy), 5), round(float(sz), 5), float(cull), True, ''])
# ---- planting ----------------------------------------------------------------
ROWS = list(csv.DictReader((TAB/'CoverInstances.csv').open(encoding='utf-8'))); num = lambda *k: np.array([[float(r[q]) for q in k] for r in ROWS]); X = num('X', 'Y', 'H'); K = num('scale')[:, 0]; YAW = num('yaw_deg')[:, 0]; U = num('nx', 'ny', 'nz'); TI = num('tint_r', 'tint_g', 'tint_b'); PN = np.array([r['prototype'] for r in ROWS]); LAY = np.array([r['layer'][:2] for r in ROWS]); PJ = json.loads((TAB/'Prototypes.json').read_text()); TOP = np.array([PJ[p]['top_m'] for p in PN])*K; off = np.abs(num('right_m')[:, 0])
CULL = [('WORN', 40), ('TURF_Worn', 40), ('CHIPS', 45), ('LITTER', 60), ('TURF', 60), ('ROSETTE', 55), ('TUFT', 65), ('FLOWER', 60), ('HERB', 75), ('SCRUB', 100), ('OLDSTALK', 85), ('SEED', 90), ('FERN', 100), ('CLUMP', 130), ('TALL', 190), ('MID', 320), ('FAR_', 0), ('BUSH', 0)]
cull = lambda n: next(c for k, c in CULL if n.startswith(k))
# low turf wholly below taller growth, more than nine metres off the ride centre, cannot be seen from the ride
cell = {}
for i in np.flatnonzero((TOP > .27) & np.isin(LAY, ['21', '24', '25'])): cell.setdefault((int(X[i, 0]//1), int(X[i, 1]//1)), []).append(i)
drop = np.zeros(len(ROWS), bool)
for i in np.flatnonzero(np.char.startswith(PN, 'TURF_') & (off > 9.)):
    a, b = int(X[i, 0]//1), int(X[i, 1]//1); q = [j for u in (-1, 0, 1) for v in (-1, 0, 1) for j in cell.get((a+u, b+v), ())]; drop[i] = bool(q) and np.hypot(X[q, 0]-X[i, 0], X[q, 1]-X[i, 1]).min() < .42
NOTE['dropped']['hidden low turf beyond 9 m'] = int(drop.sum())
def tilt(u):
    """Same frame as the master: X keeps its heading on the slope, Z is the ground normal."""
    x = np.array([1., 0, 0]); x = x-u*(x@u); x /= np.linalg.norm(x); return np.column_stack([x, np.cross(u, x), u])
a = np.radians(YAW); G = -U[:, :2]/np.maximum(U[:, 2:], .2); LG = np.column_stack([G[:, 0]*np.cos(a)+G[:, 1]*np.sin(a), -G[:, 0]*np.sin(a)+G[:, 1]*np.cos(a)]); resid = np.zeros(len(ROWS))
for nm in sorted(set(PN[np.isin(LAY, ['20', '21', '22', '23', '24', '25', '26'])])):
    ix = np.flatnonzero((PN == nm) & ~drop); rad = PJ[nm]['radius_m']; need = rad*.11/max(PJ[nm]['top_m'], .05); k = 1 if need < .14 or nm.startswith('BUSH') or len(ix) < 60 else 8 if nm.startswith('FAR_') else 6 if nm.startswith('MID_') or (need > .6 and len(ix) > 700) else 4; src = read(D.meshes[nm+('_LOD1' if nm.startswith('FAR_') else '_LOD0')]); L = LG[ix]; C = L[[0]] if k > 1 else L.mean(0)[None]
    for _ in range(k-1): C = np.vstack([C, L[np.argmax(np.min(((L[:, None]-C[None])**2).sum(-1), 1))]])
    for _ in range(25 if k > 1 else 0): w = ((L[:, None]-C[None])**2).sum(-1).argmin(1); C = np.array([L[w == j].mean(0) if (w == j).any() else C[j] for j in range(k)])
    w = ((L[:, None]-C[None])**2).sum(-1).argmin(1); resid[ix] = np.hypot(*(L-C[w]).T)*rad*K[ix]; NOTE['variants'][nm] = k; j2 = 0
    for j in range(k):
        q = ix[w == j]
        if not len(q): continue
        u = np.array([-C[j, 0], -C[j, 1], 1.]); u /= np.linalg.norm(u); name = f'GT_R_{nm}_{j2}'; j2 += 1; tall = PJ[nm]['top_m'] > .25 and not nm.startswith(('FLOWER', 'OLD')); write(name, pack(src, tilt(u), tint=TI[q].mean(0), skirt=.05), cast=tall)
        for i in q: actor(name, *X[i], YAW[i], K[i], K[i], K[i], cull(nm))
NOTE['ground_residual_m'] = dict(zip(('p50', 'p95', 'max'), [round(float(v), 4) for v in np.percentile(resid[~drop], [50, 95, 100])])); say('cover', len(ACT), 'rows', len(MESH), 'meshes', NOTE['ground_residual_m'], NOTE['dropped'])
for i in np.flatnonzero(np.isin(LAY, ['30', '51'])): nm = 'GT_R_'+PN[i]; write(nm, pack(read(D.meshes[PN[i]+'_LOD0']), tint=TI[i])); actor(nm, *X[i], 0, 1, 1, 1, 0)
FT = [r for r in csv.DictReader((TAB/'FarTreeInstances.csv').open(encoding='utf-8')) if r['status'] != 'held']
for nm in sorted({r['prototype'] for r in FT}):
    q = [r for r in FT if r['prototype'] == nm]; write('GT_R_'+nm.replace('FAR_', 'Skyline_'), pack(read(D.meshes[nm+'_LOD1']), tint=np.mean([[float(r['tint_'+c]) for c in 'rgb'] for r in q], 0)))
    for r in q: actor('GT_R_'+nm.replace('FAR_', 'Skyline_'), float(r['X']), float(r['Y']), float(r['foot_H']), float(r['yaw_deg']), float(r['scale_xy']), float(r['scale_xy']), float(r['scale_z']), 0)
say('trees', len(ACT))
# ---- cottages and simple solids -----------------------------------------------
from mathutils import Matrix
def cube(b, lo, hi):
    c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], float); f = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]; b.append(c[np.array(f)])
def solid(name, tris):
    P = np.concatenate(tris).reshape(-1, 3, 3); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; return write(name, {'GT_R_Collision': (P.reshape(-1, 3), np.repeat(n, 3, 0), np.zeros((len(P)*3, 2)), np.ones((len(P)*3, 4)))}, collision=True, proxy=True)
for h_ in ORCH['houses']:
    N = Matrix.Translation((h_['x'], -h_['y'], h_['floor_H']))@Matrix.Rotation(-math.radians(h_['yaw']), 4, 'Z'); Ni = N.inverted(); parts = {}; hull = []
    for o in D.objects:
        if 'RiseCottage_'+h_['id']+'_' not in o.name or o.type != 'MESH': continue
        M = np.array(Ni@o.matrix_basis); s = read(o.data, 'Col')
        if o.name.startswith('UCX') or o.name.endswith(('Plinth', 'Doorstep')): hull.append((s['co'].reshape(-1, 3)@M[:3, :3].T+M[:3, 3]).reshape(-1, 3, 3))
        if not o.name.startswith('UCX'): pack(s, M[:3, :3], M[:3, 3], into=parts)
    n = 'GT_R_Cottage_'+h_['id']; write(n, parts, df=True); solid(n+'_Solid', hull)
    for q in (n, n+'_Solid'): actor(q, h_['x'], -h_['y'], h_['floor_H'], -h_['yaw'], 1, 1, 1, 0)
b = []; th = np.arange(10)*math.pi/5; ring = np.column_stack([np.cos(th), np.sin(th)]); j = np.roll(np.arange(10), -1); lo = np.column_stack([ring, 0*th]); hi = np.column_stack([ring, 0*th+1]); b += [np.stack([lo, lo[j], hi[j]], 1), np.stack([lo, hi[j], hi], 1), np.stack([0*hi+[0, 0, 1], hi, hi[j]], 1), np.stack([0*lo, lo[j], lo], 1)]; solid('GT_R_Stem_Solid', b)
from common import OAKS
for q in OAKS: actor('GT_R_Stem_Solid', q['x'], -q['y'], q['ground_H']-.3, 0, q['trunk_radius']*1.05, q['trunk_radius']*1.05, q['low_agl']*.8+.3, 0)
for q, db in zip(ORCH['trees'], (.19, .20, .27, .22, .24)): actor('GT_R_Stem_Solid', q['x'], -q['y'], q['ground_H']-.3, 0, db*.55, db*.55, 1.2, 0)
# ---- ground sheets -------------------------------------------------------------
for t in ('T_RiseMeadow_D', 'T_RiseTrack_D', 'T_Litter_Oak_D', 'T_Gravel_D'): MEAN[t] = lin(pix(t)[..., :3]).reshape(-1, 3).mean(0)
W = json.loads((GAME/'world.json').read_bytes()); di = np.load(ROOT/'inputs/BankTerrain.npz'); SM = [W['materials'][k] for k in W['meshes']['Sykai']['materials']]; del W; base = []
for q in SM:
    c = np.array(q['color'])
    if q.get('colorMap'): im = D.images.load(str(GAME.parent/'Textures'/(q['colorMap']+'.png'))); im.colorspace_settings.name = 'Non-Color'; p = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(p); c = c*lin(p.reshape(-1, 4)[:, :3]).mean(0); D.images.remove(im)
    base.append(c)
TC = LAND.rgba[LAND.f][..., :3]/255.*np.array(base)[di['mat']][:, None]; Z = LAND.c[..., 2].copy()
def existing(P):
    o = []
    for k in range(3): LAND.c[..., 2] = TC[..., k]; o.append(LAND.at(P)[0])
    LAND.c[..., 2] = Z; return np.nan_to_num(np.column_stack(o), nan=.08)
def mix(a, b, f): return a+(b-a)*f[:, None]
SHEETS = {}
for o in D.collections['10_TRACK_AND_GROUND'].objects:
    me = o.data; nv = len(me.vertices); g = lambda c, p, n: (lambda a: (c.foreach_get(p, a), a)[1])(np.empty(n, np.float32)); M = g(me.color_attributes['Mask'].data, 'color', nv*4).reshape(-1, 4); T = g(me.color_attributes['Tint'].data, 'color', nv*4).reshape(-1, 4); co = g(me.vertices, 'co', nv*3).reshape(-1, 3); w = co+np.array(o.location); f = lambda v: np.clip((v-.30)*2.7, 0, 1)
    md = MEAN['T_RiseMeadow_D']*T[:, :3]*3; er = MEAN['T_RiseTrack_D']*[1.18, 1.32, 1.60]; er = mix(np.tile(er, (nv, 1)), np.tile(er*[.56, .53, .50], (nv, 1)), T[:, 3]); c = mix(md, np.tile(MEAN['T_Litter_Oak_D'], (nv, 1)), f(M[:, 2])); c = mix(c, er, f(M[:, 0])); c = mix(c, np.tile(MEAN['T_Gravel_D']*[1.55, 1.42, 1.15], (nv, 1)), f(M[:, 1])*.75); al = np.clip((M[:, 3]-.26)*2.1, 0, 1)*np.clip(M[:, 3]*9, 0, 1); al = al*al*(3-2*al); SHEETS[o.name] = (mix(existing(w[:, :2]), c, al), al, f(M[:, 0]))
S = np.percentile(np.concatenate([q[0] for q in SHEETS.values()]), 99.9, axis=0); NOTE['ground_colour_scale'] = S.round(4).tolist()
for nm, t in (('Meadow', 'T_RiseMeadow'), ('Track', 'T_RiseTrack')): MATS['GT_R_Ground_'+nm] = dict(color=[round(float(v), 5) for v in S/MEAN[t+'_D']], rough=1., metal=0., metres=[1., 1.], colorMap=colour(t+'_D'), normalMap=normal(t+'_N', .5), armMap=arm(t+'_ORM', False))
for o in D.collections['10_TRACK_AND_GROUND'].objects:
    C, al, e = SHEETS[o.name]; s = read(o.data); me = o.data; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); lt = np.empty(len(me.loop_triangles)*3, np.int32); me.loop_triangles.foreach_get('loops', lt); v = vi[lt].reshape(-1, 3); keep = al[v].max(1) > .01; isT = e[v].mean(1) > .5; dither = (np.random.default_rng(len(C)).random(C.shape)-.5)/255; rgba = np.column_stack([np.clip(C/S+dither, 0, 1), np.ones(len(C))]); parts = {}
    for nm, m, k in (('GT_R_Ground_Meadow', keep & ~isT, 1/3.6), ('GT_R_Ground_Track', keep & isT, 1/3.2)):
        if m.any(): p = s['co'][m].reshape(-1, 3).astype(float); parts[nm] = (p, s['sn'][m].reshape(-1, 3).astype(float), p[:, :2]*k, rgba[v[m]].reshape(-1, 4))
    n = 'GT_R_Ground_'+o.name[5:]; write(n, parts, nanite=False, cast=False); actor(n, *o.location, 0, 1, 1, 1, 0)
used = {m for q in MESH.values() for m in q['materials']}; MATS = {k: v for k, v in sorted(MATS.items()) if k in used}; tex = {v[k] for v in MATS.values() for k in ('colorMap', 'normalMap', 'armMap') if k in v}
for f in OUTT.glob('*.png'):
    if f.stem not in tex: f.unlink()
J = lambda v: json.dumps(v); (OUTS/'world.json').write_text('{"master":'+J(MASTER)+',\n"meshes":{\n'+',\n'.join(J(k)+':'+J(v) for k, v in MESH.items())+'\n},\n"materials":{\n'+',\n'.join(J(k)+':'+J(v) for k, v in MATS.items())+'\n},\n"actors":[\n'+',\n'.join(J(q) for q in ACT)+'\n]}\n', encoding='utf-8'); (HERE/'ExportNotes.json').write_text(json.dumps(NOTE, indent=1)); say('EXPORTED', len(ACT), 'actors', len(MESH), 'meshes', len(MATS), 'materials', len(tex), 'textures', 'unique tris', sum(q['triangles'] for q in MESH.values()))
