"""Build GalataRise_Planting_v2.blend from the measured set-outs. Deterministic. Writes only this folder."""
import sys, time; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Matrix, Vector
from meadow import *
import materials
T0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); D = bpy.data; SC = bpy.context.scene; SC.unit_settings.system = 'METRIC'; M = materials.make(); TAB.mkdir(exist_ok=True)
def say(*a): print(f'{time.time()-T0:6.1f}', *a, flush=True)
def coll(n, parent=None, hide=False): c = D.collections.new(n); (parent or SC.collection).children.link(c); c.hide_render = c.hide_viewport = hide; return c
ASSET = coll('RISE_ASSET'); C = {k: coll(k, ASSET) for k in ('10_TRACK_AND_GROUND', '20_LOW_TURF', '21_GRASS_CLUMPS', '22_SEED_HEADS', '23_SCRUB_LITTER_STONE', '24_MEADOW_NEAR', '25_MEADOW_MID', '26_MEADOW_FAR', '30_NEAR_OAKS', '40_FAR_SKYLINE_TREES', '50_ORCHARD_COTTAGES', '51_ORCHARD_TREES')}
C['41_FAR_HELD_CONFLICTS'] = coll('41_FAR_HELD_CONFLICTS', ASSET, True); C['90_GUIDES'] = coll('90_GUIDES_DO_NOT_EXPORT', None, True); C['95'] = coll('95_CAMERAS_DO_NOT_EXPORT'); LIB = coll('99_PROTOTYPE_LIBRARY', None, True)
O0 = np.array([-1420., 1460., 0.])     # local origin of the ground sheets, keeps vertex precision under 0.02 mm
WIND = -35.                            # downwind game yaw shared by every blade
# ---- ground sheets on the game triangles ------------------------------------
def sheet(name, tri, n, fn, keep):
    """Subdivide whole game triangles n times. fn(P,z)->(lift, mask rgba, tint rgba)."""
    c = LAND.c[tri]; g = [(i, j) for i in range(n+1) for j in range(n+1-i)]; ix = {q: k for k, q in enumerate(g)}; B = np.array([(n-i-j, i, j) for i, j in g])/n; F = [(ix[i, j], ix[i+1, j], ix[i, j+1]) for i, j in g if i+j < n]+[(ix[i+1, j], ix[i+1, j+1], ix[i, j+1]) for i, j in g if i+j < n-1]
    V = np.einsum('kb,tbc->tkc', B, c).reshape(-1, 3); f = (np.array(F)[None]+(np.arange(len(tri))*len(B))[:, None, None]).reshape(-1, 3); _, first, inv = np.unique(np.round(V*[2000, 2000, 2000]).astype(np.int64), axis=0, return_index=True, return_inverse=True); V = V[first]; f = inv.ravel()[f]
    lift, mask, tint = fn(V); k = keep(V, mask); f = f[k[f].any(1)]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 3); V, lift, mask, tint = V[u], lift[u], mask[u], tint[u]; X = V.copy(); X[:, 2] += lift; X -= O0
    me = D.meshes.new(name); me.vertices.add(len(X)); me.vertices.foreach_set('co', X.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32)); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.materials.append(M['ground'])
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', X[f.ravel(), :2].astype(np.float32).ravel())
    for nm, a in (('Mask', mask), ('Tint', tint)): q = me.color_attributes.new(nm, 'BYTE_COLOR', 'POINT'); q.data.foreach_set('color', np.clip(a, 0, 1).astype(np.float32).ravel())
    me.update(calc_edges=True); o = D.objects.new(name, me); o.location = O0; C['10_TRACK_AND_GROUND'].objects.link(o); o['datum'] = 'actual Sykai.regia triangles plus lift'; say(name, len(V), 'verts', len(f), 'tris'); return o
def shade(P):
    """Litter weight below the three crowns, with a ragged edge."""
    w = np.zeros(len(P))
    for o in OAKS: d = np.hypot(P[:, 0]-o['x']-.4, P[:, 1]+o['y']-.2); w = np.maximum(w, 1-ss(o['crown_radius']*.35, o['crown_radius']*1.12, d+1.5*(fbm(P, .8, 71, 3)-.5)))
    return w
def tone(P):
    dry, vig = patches(P); k = (.80+.28*(fbm(P, .75, 81, 3)))[:, None]; a = np.array([.37, .58, .52]); b = np.array([.80, .78, .92]); c = (a*(1-dry[:, None])+b*dry[:, None])*k; return np.clip(c*(1-.30*shade(P)[:, None]), 0, 1), dry, vig
cent = LAND.c.mean(1)[:, :2]; ts, tt, td = station(cent)
def near_fn(V):
    P = V[:, :2]; st = station(P); s, t, d = st; e, ch, rel, wet = track(P, st); c, dry, vig = tone(P); fi = FIELD.at('inside', P); fo = FIELD.at('outer', P); bare = ss(.55, .82, fbm(P, .62, 91, 3))*.42*(1-e); lit = shade(P)*(1-e)*.95
    pd = path_d(P); hd = house_d(P); n1 = fbm(P, 1.3, 151, 3)-.5; pe = (1-ss(.40, .74, pd+.42*n1))*(.80+.4*fbm(P, .8, 152, 2)); ae = (1-ss(.1, 1.25, hd+.9*n1))*.85; pe = np.clip(np.maximum(pe, ae), 0, 1)
    a = ss(-4.5, 2.5, fo+4.2*(fbm(P, .22, 95, 3)-.5)+1.8*(fbm(P, .9, 96, 2)-.5))*ss(-.5, .7, -FIELD.at('built', P)+.5*n1); a = np.maximum(a, np.maximum(np.minimum(1, e*2.2)*live(s)**.5, np.minimum(1, pe*1.6)))
    brk = (1-cluster(P))*ss(.44, .66, fbm(P, 1.25, 92, 3))*(1-e)*.62; bare = np.maximum(bare, brk); return .009+np.maximum(rel, .012*pe*(fbm(P, 2.7, 153, 2)))+relief(P, s, t), np.column_stack([np.maximum.reduce([e, bare, pe]), np.maximum(ch, pe*.5*ss(.55, .8, fbm(P, .9, 154, 3))), lit, a]), np.column_stack([c, np.maximum(np.maximum(wet, .8*bare*ss(.45, .7, fbm(P, .33, 93, 2))), .35*pe)])
fo_c = FIELD.at('outer', cent); live_c = (ts > 157) & (ts < 550); tk = live_c & (td < 3.4); fld = (fo_c > -6.5) & ~tk; pth = fld & (np.minimum(path_d(cent), house_d(cent)) < 2.4); nr = fld & (td < 18.5) & ~pth; fr = fld & ~nr & ~pth
for i, (a, b) in enumerate([(157, 255), (255, 355), (355, 452), (452, 551)]):
    q = (ts >= a) & (ts < b); sheet(f'RISE_Track_{i+1}', np.flatnonzero(tk & q), 12, near_fn, lambda V, m: m[:, 3] > .015); sheet(f'RISE_MeadowNear_{i+1}', np.flatnonzero(nr & ((ts >= a) | (i == 0)) & ((ts < b) | (i == 3))), 6, near_fn, lambda V, m: m[:, 3] > .015)
sheet('RISE_OrchardPaths', np.flatnonzero(pth), 10, near_fn, lambda V, m: m[:, 3] > .015); sheet('RISE_MeadowFar', np.flatnonzero(fr), 2, near_fn, lambda V, m: m[:, 3] > .015)
# ---- prototypes -------------------------------------------------------------
PRO = {}
def proto(name, mats, bufs, **info):
    me = []
    for l, b in enumerate(bufs): m = b.mesh(f'{name}_LOD{l}', mats); m.use_fake_user = True; o = D.objects.new(m.name, m); o.location = (len(PRO)*12, -200-20*l, 0); LIB.objects.link(o); me.append(m)
    v = bufs[0].verts(); PRO[name] = dict(mesh=me, tris=[b.tris() for b in bufs], top=float(v[:, 2].max()), rad=float(np.hypot(v[:, 0], v[:, 1]).max()), n=0, **info); return name
gs = [M['grass'], M['straw']]
MATS_ = [proto(f'TURF_{k}', gs, [mat_(s, n, H, r, dr, l, tn) for l in range(3)]) for k, s, n, H, r, dr, tn in [('Green_A', 11, 420, .115, .46, .22, .9), ('Mixed_B', 12, 400, .095, .50, .50, 1.), ('Dry_C', 13, 380, .110, .44, .80, 1.), ('Green_D', 14, 460, .135, .52, .30, .85)]]
WORN = [proto(f'TURF_Worn_{k}', gs, [mat_(s, n, H, r, dr, l, 1.05) for l in range(3)]) for k, s, n, H, r, dr in [('A', 15, 150, .058, .20, .55), ('B', 16, 210, .062, .25, .40)]]
TUS = [proto(f'CLUMP_{k}', gs, [tussock(s, n, w, H, dr, l, hd, ln, tn, bw) for l in range(3)]) for k, s, n, w, H, dr, hd, ln, tn, bw in [('Lush_A', 21, 330, .58, .305, .10, 0, .62, .90, 1.5), ('Lush_B', 22, 230, .40, .315, .18, 3, .75, 1., 1.75), ('Mixed_C', 23, 380, .74, .300, .38, 5, .60, 1., 1.3), ('Bleached_D', 24, 300, .55, .315, .80, 8, .72, 1.05, 1.25), ('Broad_E', 25, 520, 1.05, .285, .26, 4, .56, .94, 1.45), ('Bleached_F', 26, 200, .36, .320, .92, 7, .85, 1.08, 1.35)]]
TUF = [proto(f'TUFT_{k}', gs, [tussock(s, n, w, H, dr, l, hd, ln, tn, bw) for l in range(3)]) for k, s, n, w, H, dr, hd, ln, tn, bw in [('Green_A', 26, 46, .15, .21, .15, 0, .9, 1., 1.5), ('Dry_B', 27, 40, .13, .25, .75, 2, .9, 1.05, 1.3), ('Fine_C', 28, 60, .20, .16, .40, 0, 1.0, .95, 1.1)]]
def tuftset(seed, n, R, make): rng = np.random.default_rng(seed); return merge([(make(seed*10+i), x, y, rng.normal(0, .8), rng.uniform(.7, 1.), GR) for i, (x, y) in enumerate(spots(rng, n, R))])
TUS_ = [proto(f'TUFTSET_{k}', gs, [tuftset(s, n, R, lambda q, l=l: tussock(q, 42, .16, H, dr, l, hd, .9, tn, 1.4)) for l in range(3)]) for k, s, n, R, H, dr, hd, tn in [('Green_A', 126, 8, .52, .21, .15, 0, 1.), ('Dry_B', 127, 7, .50, .24, .62, 2, 1.05), ('Fine_C', 128, 10, .56, .16, .36, 0, .95)]]
WORNSET = [proto(f'WORNSET_{k}', gs, [tuftset(s, n, .42, lambda q, l=l: mat_(q, 110, .058, .17, dr, l, 1.05)) for l in range(3)]) for k, s, n, dr in [('A', 129, 6, .55), ('B', 130, 5, .36)]]
SEED = [proto(f'SEED_{k}', gs, [tussock(s, n, w, H, dr, l, hd, ln, 1.05) for l in range(3)]) for k, s, n, w, H, dr, hd, ln in [('Fine_A', 31, 70, .40, .268, .7, 26, .5), ('Fine_B', 32, 90, .62, .262, .6, 38, .5), ('Sparse_C', 33, 40, .34, .272, .85, 13, .6)]]
SCR = [proto(f'SCRUB_{k}', [M['twig'], M['scrub']], [scrub(s, n, r, H, l) for l in range(3)]) for k, s, n, r, H in [('Thyme_A', 41, 85, .30, .15), ('Thyme_B', 42, 130, .46, .20), ('Burnet_C', 43, 105, .36, .245)]]
ROS = [proto(f'ROSETTE_{k}', [M['twig'], M['herb']], [rosette(s, n, L, l, r, tn) for l in range(3)]) for k, s, n, L, r, tn in [('Plantain_A', 81, 15, .19, .55, .95), ('Dock_B', 82, 12, .27, .85, .85), ('Thistle_C', 83, 19, .15, .35, 1.05)]]
HER = [proto(f'HERB_{k}', [M['twig'], M['herb'], M['petal']], [forb(s, n, H, w, l, L, tn, bl) for l in range(3)]) for k, s, n, H, w, L, tn, bl in [('Clover_A', 84, 34, .13, .30, .030, .95, (.95, .90, .80)), ('Mallow_B', 85, 22, .25, .30, .050, .88, (.80, .42, .74)), ('Marigold_C', 86, 18, .29, .24, .040, 1.05, (1., .72, .10)), ('Leafy_D', 87, 30, .30, .36, .052, .80, None)]]
OLD = [proto(f'OLDSTALK_{k}', [M['twig'], M['straw']], [stalks(s, n, H, w, l) for l in range(3)]) for k, s, n, H, w in [('A', 88, 9, .32, .18), ('B', 89, 14, .28, .30)]]
TALL = [proto('TALL_Grass_A', gs, [tussock(91, 340, .70, .72, .30, l, 6, .5, .95, 1.6) for l in range(3)]), proto('TALL_Seed_B', gs, [tussock(92, 130, .62, .66, .65, l, 34, .5, 1.05, 1.3) for l in range(3)]), proto('TALL_Forb_C', [M['twig'], M['herb'], M['petal']], [forb(93, 26, .72, .42, l, .075, .85, (1., .72, .10)) for l in range(3)])]   # library only, for the separately approved belt
FLO = [proto('FLOWER_Yellow', [M['grass'], M['petal']], [flower(51, 6, .235, 11, .012, (1, .80, .16))]*3), proto('FLOWER_Mallow', [M['grass'], M['petal']], [flower(52, 5, .24, 5, .015, (.78, .42, .72))]*3)]
LIT = [proto(f'LITTER_{k}', [M['dry'], M['twig']], [litter_patch(s, n, r)]*3) for k, s, n, r in [('A', 61, 44, .55), ('B', 62, 26, .42)]]
CM = [M['grass'], M['straw'], M['twig'], M['herb'], M['petal']]; COM = {}
for kk, nv in (('Green', 3), ('Mixed', 3), ('Straw', 3), ('Herb', 2), ('Low', 2)):
    for rg, R_, n_, bl, bw_ in (('MID', .85, 9, 62, 1.9), ('FAR', 1.75, 17, 46, 3.1)):
        COM[rg, kk] = [proto(f'{rg}_{kk}_{"ABC"[v]}', CM, [community(kk, 900+v*7+sum(map(ord, rg+kk)), R_, n_, bl, bw_, l) for l in range(3)]) for v in range(nv)]
TALL += [proto('TALL_Grass_D', gs, [tussock(94, 260, .52, .60, .14, l, 0, .66, .92, 1.8) for l in range(3)]), proto('TALL_Grass_E', gs, [tussock(95, 300, .86, .56, .24, l, 4, .80, 1., 1.7) for l in range(3)]), proto('TALL_Straw_F', gs, [tussock(96, 105, .46, .78, .80, l, 22, .42, 1.05, 1.35) for l in range(3)]), proto('TALL_Straw_G', gs, [tussock(97, 70, .34, .84, .90, l, 12, .62, 1.05, 1.4) for l in range(3)])]
FERN = [proto(f'FERN_{k}', [M['twig'], M['herb']], [fern(s, n, L, True), fern(s, n, L, False), fern(s, max(4, n//2), L, False)]) for k, s, n, L in [('A', 98, 13, .62), ('B', 99, 9, .48)]]
BUS = [proto(f'BUSH_{k}', [M['twig'], M['scrub']], [bush(s, n, r, H, l) for l in range(3)]) for k, s, n, r, H in [('Sage_A', 46, 150, .62, .92), ('Broom_B', 47, 120, .46, 1.18), ('Low_C', 48, 130, .70, .60)]]
def stones(seed, n, rad, lo, hi):
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(n): s = lo+(hi-lo)*rng.random()**2.6; X, f, sz, u, c = rock(seed*60+i, (s*rng.uniform(1, 1.7), s, s*.62), 6 if s < .05 else 8, .13, .15, .62); a = rng.uniform(0, 6.28); r = rad*math.sqrt(rng.random()); g = rng.uniform(0, 6.28); X = X@np.array([[math.cos(g), math.sin(g), 0], [-math.sin(g), math.cos(g), 0], [0, 0, 1]]); c[:, :3] = np.minimum(c[:, :3]*1.18, 1); b.add(X+[math.cos(a)*r, math.sin(a)*r, s*.10], f, sz, u, 0, c, False)
    return b
CHI = [proto(f'CHIPS_{k}', [M['stone']], [stones(s, n, r, a, b)]*3) for k, s, n, r, a, b in [('Track_A', 71, 18, .42, .010, .034), ('Track_B', 72, 11, .34, .012, .042), ('Rubble_C', 73, 7, .40, .035, .13)]]
say('prototypes', {k: v['tris'] for k, v in PRO.items()})
# ---- placement --------------------------------------------------------------
INST = []; BUSH = [(a[1], -a[2], max(abs(a[8][0][0]), abs(a[8][1][0]), abs(a[8][0][1]), abs(a[8][1][1]))*a[5]) for a in js('NearActors.json') if a[0].startswith('SykaiBush')]; STEM = [(a[1], -a[2]) for a in js('NearActors.json') if a[0].startswith('DistantTree')]
def clear(P, r, soft=.72):
    ok = np.ones(len(P), bool)
    for o in OAKS: ok &= np.hypot(P[:, 0]-o['x'], P[:, 1]+o['y']) > o['trunk_radius']*1.35+r*.55
    for x, y in STEM: ok &= np.hypot(P[:, 0]-x, P[:, 1]-y) > .30+r*.6
    for x, y, q in BUSH: ok &= np.hypot(P[:, 0]-x, P[:, 1]-y) > q*soft+r*.3
    return ok
def put(col, name, P, scale, yaw, tintc, s, t, kind, sink=0.):
    z, n = LAND.at(P); z = z+(relief(P, s, t) if kind != 'corridor' else 0); pr = PRO[name]; pr['n'] += len(P); me = pr['mesh'][0]
    for p, h, u, k, a, c, si, ti in zip(P, z, n, scale, yaw, tintc, s, t):
        X = Vector((math.cos(a), math.sin(a), 0)); U = Vector(u); X = (X-U*X.dot(U)).normalized(); Y = U.cross(X); R = Matrix((X, Y, U)).transposed().to_4x4(); i = len(INST); o = D.objects.new(f'{name}_{i:05d}', me); o.matrix_world = Matrix.Translation((p[0], p[1], h-sink))@R@Matrix.Scale(k, 4); o.color = (*c, 1); C[col].objects.link(o); INST.append([i, name, col, p[0], p[1], h-sink, k, math.degrees(a), *u, si, ti, *c, kind, *R.to_quaternion()])
def grid(cell, seed, a, b, lo, hi):
    rng = np.random.default_rng(seed); S, T = np.meshgrid(np.arange(a, b, cell), np.arange(lo, hi, cell), indexing='ij'); S = S.ravel()+rng.uniform(-.55, .55, S.size)*cell; T = T.ravel()+rng.uniform(-.55, .55, T.size)*cell; return S, T, rng
def sow(kind, col, names, cell, seed, prob, size, frac=.60, wind=.45, colour=.10, spread=None):
    """Fill the five approved polygons. The whole foliage footprint and its height stay within the limits."""
    tot = 0
    for vi, v in enumerate(VERGE):
        lo, hi = sorted((v['inner'], v['outer'])); S, T, rng = grid(cell, seed+vi*13, v['start_m'], v['end_m'], lo, hi); P = layout(S, T); _, w, _ = verge(S, T); dry, vig = patches(P); pk = prob(P, dry, vig, w, S, T, rng); go = rng.random(len(S)) < pk; S, T, P, w, dry, vig = (q[go] for q in (S, T, P, w, dry, vig)); which = spread(dry, vig, rng) if spread else rng.integers(0, len(names), len(S)); sc = size(w, vig, rng)
        for j, nm in enumerate(names):
            pr = PRO[nm]; k = np.minimum(sc, (v['top_limit_agl']-.012-mounds(P, S, T))/pr['top']); r = np.abs(T); a, b = sorted((abs(v['inner']), abs(v['outer']))); fit = np.minimum.reduce([r-a, b-r, S-v['start_m'], v['end_m']-S])/pr['rad']; k = np.minimum(k, np.maximum(fit*.97, 0)); m = (which == j) & (k > frac*.55) & clear(P, pr['rad']*k)
            q = int(m.sum()); yaw = np.radians(-WIND-gust(P[m]))+rng.normal(0, wind, q); c = 1+rng.normal(0, colour, (q, 1))*[1, .7, .5]; put(col, nm, P[m], k[m], yaw, np.clip(c*.92, .55, 1.15), S[m], T[m], v['id']); tot += q
    say(kind, tot); return tot
under = shade
sow('low turf', '20_LOW_TURF', MATS_, .46, 100, lambda P, d, v, w, S, T, r: np.clip(1.1*w**.5*(.40+.85*v)-.25*under(P), 0, .97), lambda w, v, r: (.72+.45*r.random(len(w)))*(.62+.38*w), spread=lambda d, v, r: np.where(d+r.normal(0, .22, len(d)) > .62, 2, np.where(d+r.normal(0, .25, len(d)) > .42, 1, np.where(r.random(len(d)) < .5, 0, 3))))
sow('clumps', '21_GRASS_CLUMPS', TUS, .42, 200, lambda P, d, v, w, S, T, r: np.clip(1.7*w**.8*(.12+cluster(P)*(.50+.65*v))-.50*under(P), 0, .95), lambda w, v, r: (.50+.66*r.random(len(w))**.8)*(.50+.50*w)*(.80+.34*v), spread=lambda d, v, r: np.array([[0, 1, 4], [2, 4, 1], [3, 5, 2]])[np.clip(((d+r.normal(0, .20, len(d)))*3).astype(int), 0, 2), r.integers(0, 3, len(d))])
sow('loose tufts', '21_GRASS_CLUMPS', TUS_, .50, 250, lambda P, d, v, w, S, T, r: np.clip(.12+.75*ss(.02, .45, w)*(1-.55*cluster(P)), 0, .8)*(.35+.65*ss(.40, .60, fbm(P, 1.4, 251, 2))), lambda w, v, r: (.55+.65*r.random(len(w)))*(.62+.38*w), spread=lambda d, v, r: np.where(d+r.normal(0, .25, len(d)) > .55, 1, np.where(r.random(len(d)) < .6, 0, 2)))
sow('seed heads', '22_SEED_HEADS', SEED, .50, 300, lambda P, d, v, w, S, T, r: np.clip(1.25*w*ss(.36, .74, d*.45+v*.40+.35*(fbm(P, .7, 301, 2)-.3))-.55*under(P), 0, .85), lambda w, v, r: (.88+.34*r.random(len(w)))*(.55+.45*w))
sow('rosettes', '23_SCRUB_LITTER_STONE', ROS, .48, 410, lambda P, d, v, w, S, T, r: np.clip(1.4*w**.6*(1-.8*cluster(P))*(.18+.6*ss(.4, .7, fbm(P, .45, 411, 2))), 0, .8), lambda w, v, r: .55+.6*r.random(len(w)), wind=3.)
sow('herbs', '23_SCRUB_LITTER_STONE', HER, .50, 420, lambda P, d, v, w, S, T, r: np.clip(1.6*w**.8*ss(.42, .64, fbm(P, .37, 421, 3))*(1-.45*d)-.2*under(P), 0, .85), lambda w, v, r: (.62+.5*r.random(len(w)))*(.6+.4*w), wind=3., spread=lambda d, v, r: r.choice(4, len(d), p=[.34, .20, .18, .28]))
sow('old stalks', '23_SCRUB_LITTER_STONE', OLD, 1.1, 430, lambda P, d, v, w, S, T, r: .38*w*(.35+d), lambda w, v, r: .75+.35*r.random(len(w)), wind=.9)
sow('scrub', '23_SCRUB_LITTER_STONE', SCR, 1.05, 400, lambda P, d, v, w, S, T, r: .72*w*ss(.52, .70, fbm(P, .21, 401, 3)), lambda w, v, r: .65+.55*r.random(len(w)), wind=3.)
sow('flowers', '23_SCRUB_LITTER_STONE', FLO, 1.7, 500, lambda P, d, v, w, S, T, r: .30*w*ss(.45, .75, fbm(P, .16, 501, 2)), lambda w, v, r: .75+.35*r.random(len(w)), wind=3.)
sow('litter', '23_SCRUB_LITTER_STONE', LIT, .62, 600, lambda P, d, v, w, S, T, r: np.clip(under(P)*.85*(w > 0), 0, .9), lambda w, v, r: .8+.4*r.random(len(w)), wind=3.)
sow('rubble', '23_SCRUB_LITTER_STONE', CHI[2:], 1.9, 700, lambda P, d, v, w, S, T, r: (.10+.5*(1-v))*(w > .02), lambda w, v, r: .6+.6*r.random(len(w)), wind=3.)
n = 0
for vi, (nm, a, b) in enumerate(RIDE):     # inside the four metre corridor: pressed turf at the shoulder and on the crown, and chips
    S, T, rng = grid(.52, 800+vi, a+.5, b-.5, -1.98, 1.98); P = layout(S, T); e, ch, rel, wet = track(P); L = live(S); m = (rng.random(len(S)) < .95*(1-ss(.25, .80, e))*(.35+.65*L)); j = rng.integers(0, 2, len(S))
    for q in (0, 1): g = m & (j == q) & (np.abs(T)+PRO[WORNSET[q]]['rad'] < 2.45) & clear(P, .2); z = int(g.sum()); put('20_LOW_TURF', WORNSET[q], P[g], .75+.35*rng.random(z), rng.uniform(0, 6.28, z), np.clip(1+rng.normal(0, .08, (z, 3)), .7, 1.1), S[g], T[g], 'corridor', -.006); n += z
    m = (rng.random(len(S)) < .42*L*(.3+ch*1.6)) & (np.abs(T) < 1.95)
    for q in (0, 1): g = m & (j == q); z = int(g.sum()); put('23_SCRUB_LITTER_STONE', CHI[q], P[g], .8+.5*rng.random(z), rng.uniform(0, 6.28, z), np.clip(1+rng.normal(0, .06, (z, 3)), .7, 1.1), S[g], T[g], 'corridor', -.014); n += z
say('corridor', n)
# ---- near oaks --------------------------------------------------------------
OAKINFO = {}; HAB = {'O1': dict(seed=7101, lobes=11, limbs=5, lean=(-.35, .30), sweep=.30, gap=.40, spur=2.6), 'O2': dict(seed=7123, lobes=13, limbs=6, lean=(.45, -.10), sweep=.24, gap=.42, spur=-.55), 'O3': dict(seed=7131, lobes=8, limbs=4, lean=(.30, .28), sweep=.42, gap=.44, spur=3.9)}
for q in OAKS:
    r = q['crown_radius']; lim = r-.13; kw = HAB[q['id']]; under_ = q['low_agl']+.17; res, info = tree('oak', h=q['top_agl']-.14, r=r+.10, db=q['trunk_radius']*2, under=under_, n_att=1500, leaves=16, flare=.20, roots=False, clip=lambda v, lim=lim: np.hypot(v[:, 0], v[:, 1]) < lim, fork=q['low_agl']*.66, **kw); nm = f"OAK_{q['id']}"; proto(nm, [M['oakbark'], M['oakleaf'], M['cut']], [res[0], res[1], res[2]]); PRO[nm]['n'] = 1
    o = D.objects.new(f"RISE_{nm}", PRO[nm]['mesh'][0]); z = LAND.at([[q['x'], -q['y']]])[0][0]; o.location = (q['x'], -q['y'], z); C['30_NEAR_OAKS'].objects.link(o); o['schedule_id'] = q['id']; o['collision'] = 'stem only, capsule radius %.2f m, top at %.2f m' % (q['trunk_radius'], q['low_agl']); INST.append([len(INST), nm, '30_NEAR_OAKS', q['x'], -q['y'], z, 1., 0., 0, 0, 1, q['s'], q['right'], 1, 1, 1, q['id'], 1, 0, 0, 0]); say(nm, PRO[nm]['tris'], 'ground', round(z, 4), 'schedule', q['ground_H'])
# ---- far skyline trees ------------------------------------------------------
CY = [proto(f'FAR_Cypress_{k[4:].title()}', [M['farbark'], M['farleaf']], [fartree(8100+i, k, l) for l in range(3)]) for i, k in enumerate(('cyp_slim', 'cyp_full', 'cyp_split', 'cyp_old'))]; BR = [proto(f'FAR_Broad_{k.title()}', [M['farbark'], M['farleaf']], [fartree(8200+i, k, l) for l in range(3)]) for i, k in enumerate(('olive', 'round', 'spread', 'gap', 'twin'))]
PL = {r['key']: r for r in rows('FarPlacement.csv')}; FAR = []; rng = np.random.default_rng(1150)
for i, r in enumerate(rows('FarTrees.csv')):
    p = PL[r['key']]; R = float(r['radius']); foot = float(p['foot_H']); top = float(r['top_H']); h = top-foot; cyp = r['type'] == 'cypress'; age = rng.random(); held = p['status'] == 'held'
    nm = CY[(i*7+int(age*3)) % 4] if cyp else BR[(i*3+int(age*4)) % 5]; f = .985 if not cyp else .985; k = R*f*(1. if cyp else rng.uniform(.90, 1.)); hh = (h-.02)*(1. if age > .3 else rng.uniform(.93, 1.)); c = np.array([.78, .86, .74]) if cyp else np.array([[.95, 1., .80], [1.05, .98, .72], [.92, .97, .92], [.80, .92, .68]][int(rng.integers(4))]); c = c*rng.uniform(.80, 1.12); a = rng.uniform(0, 6.283); col = '41_FAR_HELD_CONFLICTS' if held else '40_FAR_SKYLINE_TREES'
    o = D.objects.new(f"RISE_FAR_{r['key']}", PRO[nm]['mesh'][0]); o.location = (float(r['x']), -float(r['y']), foot); o.rotation_euler = (0, 0, a); o.scale = (k, k, hh); o.color = (*np.clip(c, 0, 1.2), 1); C[col].objects.link(o); o['schedule_key'] = r['key']; o['status'] = p['status']; PRO[nm]['n'] += not held; FAR.append([r['key'], nm, r['type'], p['status'], p['conflict'], float(r['x']), -float(r['y']), foot, k, hh, math.degrees(a), *np.round(c, 4), foot+hh, top, R])
say('far', sum(q[3] != 'held' for q in FAR), 'placed', sum(q[3] == 'held' for q in FAR), 'held')
# ---- guides and cameras -----------------------------------------------------
exec(compile((Path(__file__).parent/'place.py').read_text(encoding='utf-8'), 'place.py', 'exec'))
def line(n, P, close=True):
    me = D.meshes.new(n); k = len(P); me.from_pydata([tuple(map(float, q)) for q in P], [(i, (i+1) % k) for i in range(k if close else k-1)], []); C['90_GUIDES'].objects.link(D.objects.new('GUIDE_'+n, me))
for v in VERGE: line('Limit_'+v['id'], [(x, -y, h+.05) for x, y, h in v['boundary_XYH']])
for q in OAKS:
    for n, h in (('low', q['low_agl']), ('top', q['top_agl'])): line(f"{q['id']}_{n}", [(q['x']+q['crown_radius']*math.cos(a), -q['y']+q['crown_radius']*math.sin(a), q['ground_H']+h) for a in np.arange(48)*math.pi/24])
for s0, a, b in RIDE:
    for t in (-2, 0, 2): p = layout(np.arange(a, b+.1, 1), t); line(f'Lane_{s0}_{t}', np.column_stack([p, LAND.at(p)[0]+(4.2 if t else 0)]), False)
def cam(n, s, pitch=-4., fov=72., dyaw=0., h=0.):
    c = D.cameras.new('CAM_'+n); c.sensor_fit = 'HORIZONTAL'; c.angle = math.radians(fov); c.clip_start = .05; c.clip_end = 40000; o = D.objects.new('CAM_'+n, c); i = int(s); o.location = (EYE[i, 0], -EYE[i, 1], EYE[i, 2]+h); o.rotation_euler = (math.radians(90+pitch), 0, math.radians(-(EYE[i, 3]+dyaw)-90)); C['95'].objects.link(o); return o
for s in (180, 185, 438, 192, 193, 346, 386, 389, 602): cam(f'Saddle{s}', s)
cam('Walk205', 205, -7, 66, 0, -.65); cam('Walk384', 384, -9, 66, 0, -.65); SC.camera = D.objects['CAM_Saddle389']
SC['frame'] = 'X = game X, Y = -game Y, Z = game Z + 34.2 = H above game sea. 1 unit = 1 m. Yaw game to Blender: negate.'
for im in D.images: im.filepath = '//textures/'+Path(im.filepath).name
write = lambda n, h, R: (lambda f: (csv.writer(f).writerow(h), csv.writer(f).writerows([[f'{a:.5f}' if isinstance(a, (float, np.floating)) else a for a in q] for q in R]), f.close()))((TAB/n).open('w', newline='', encoding='utf-8'))
write('CoverInstances.csv', 'id prototype layer X Y H scale yaw_deg nx ny nz station right_m tint_r tint_g tint_b zone qw qx qy qz'.split(), INST); write('FarTreeInstances.csv', 'key prototype type status conflict X Y foot_H scale_xy scale_z yaw_deg tint_r tint_g tint_b top_H cap_H radius_limit'.split(), FAR)
(TAB/'Prototypes.json').write_text(json.dumps({k: dict(tris=v['tris'], placed=v['n'], top_m=round(v['top'], 4), radius_m=round(v['rad'], 4)) for k, v in PRO.items()}, indent=1)); D.use_autopack = False
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'GalataRise_Planting_v2.blend'), compress=True, relative_remap=False); say('SAVED', len(INST), 'instances')
