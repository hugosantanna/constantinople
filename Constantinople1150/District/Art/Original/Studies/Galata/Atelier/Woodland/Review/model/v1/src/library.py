"""Prototype recipes. Pivot: stem base on finished ground, +X is the crown's lean towards light."""
from floor import *
from common import *
LEAN = (.45, 0)
RECIPES = {
 # name: (function, kwargs). Dimensions are nominal schedule values in metres.
 'OAK_Veteran_A':  (tree, dict(kind='oak', seed=1101, h=12.8, r=6.5, db=.89, under=4.75, n_att=2100, lobes=21, limbs=5, sweep=.34, broken=3.75, flare=.85, arm=(.18, .80))),
 'OAK_Broad_B':    (tree, dict(kind='oak', seed=1102, h=13.9, r=6.9, db=.80, under=5.35, lean=LEAN, lobes=18, sweep=.2)),
 'OAK_Tall_C':     (tree, dict(kind='oak', seed=1123, h=14.9, r=6.7, db=.90, under=6.2, lean=LEAN, lobes=17, sweep=.16, limbs=6)),
 'OAK_Young_D':    (tree, dict(kind='oak', seed=1104, h=11.6, r=5.0, db=.60, under=3.8, lean=LEAN, n_att=1200, lobes=13, sweep=.14, flare=.45)),
 'OAK_Leaning_E':  (tree, dict(kind='oak', seed=1105, h=13.0, r=7.2, db=.72, under=4.6, lean=(.6, 0), lobes=15, sweep=.45, limbs=4, gap=.46)),
 'OAK_Threshold_O008': (tree, dict(kind='oak', seed=1108, h=14.8, r=7.0, db=.82, under=7.9, lobes=17, sweep=.15, clip='O008')),
 'HORNBEAM_Fluted_A': (tree, dict(kind='hornbeam', seed=2101, h=10.35, r=5.6, db=.44, under=5.05, lobes=17, sweep=.24, n_att=1700)),
 'HORNBEAM_Layered_B': (tree, dict(kind='hornbeam', seed=2102, h=12.4, r=6.2, db=.45, under=5.7, lean=LEAN, lobes=16, sweep=.3)),
 'HORNBEAM_LowFork_C': (tree, dict(kind='hornbeam', seed=2103, h=11.6, r=5.8, db=.48, under=4.2, lean=LEAN, fork=2.1, limbs=6, lobes=15, sweep=.2, n_att=1700)),
 'HORNBEAM_Young_D': (tree, dict(kind='hornbeam', seed=2104, h=10.6, r=4.8, db=.34, under=3.6, lean=LEAN, lobes=12, sweep=.3, n_att=1150)),
 'HORNBEAM_High_E': (tree, dict(kind='hornbeam', seed=2105, h=13.7, r=6.9, db=.46, under=6.55, lean=LEAN, lobes=17, sweep=.2)),
 'HORNBEAM_Threshold_H008': (tree, dict(kind='hornbeam', seed=2108, h=13.4, r=6.65, db=.55, under=7.6, lobes=16, sweep=.15, clip='H008')),
 'STOOL_Spreading_A': (stool, dict(seed=3101, h=4.45, r=2.18, rods=13, stubs=5)),
 'STOOL_TallRods_B': (stool, dict(seed=3102, h=5.5, r=2.65, rods=17, stubs=4)),
 'STOOL_YoungCut_C': (stool, dict(seed=3103, h=3.15, r=1.65, rods=10, stubs=7, leaves=15)),
 'STOOL_Open_D':   (stool, dict(seed=3104, h=4.0, r=1.95, rods=8, stubs=6)),
 'FIG_Spreading_A': (fig, dict(seed=4101, h=4.3, r=2.3, db=.27)),
 'FIG_Low_B':      (fig, dict(seed=4102, h=3.8, r=2.2, db=.30)),
 'FIG_Upright_C':  (fig, dict(seed=4103, h=4.6, r=2.4, db=.24)),
}
CLIP = {'O008': 683.7082, 'H008': 683.8781}
def slots(M, name):
    k = name.split('_')[0]; return {'OAK': [M['oakbark'], M['oakleaf'], M['cut']], 'HORNBEAM': [M['hornbark'], M['hornleaf'], M['cut']], 'STOOL': [M['hornbark'], M['stoolleaf'], M['cut']], 'FIG': [M['figbark'], M['figleaf']]}[k]
def grow(M, only=None):
    """Build every tree prototype. Returns {name: {meshes, info, hull, ...}}."""
    out = {}
    for name, (fn, kw) in RECIPES.items():
        if only and name not in only: continue
        kw = dict(kw)
        if 'clip' in kw: lim = 688.5 - CLIP[kw['clip']] - .04; kw['clip'] = lambda v, lim=lim: v[:, 1] < lim
        res, info = fn(**kw); me = {}; hull = []; low = 99; top = 0
        for l, b in res.items():
            me[l] = b.mesh(f'{name}_LOD{l}', slots(M, name)); v = b.verts(); tg = b.tags(); up = v[v[:, 2] > .9]; hull.append(hull2(up[:, :2])); low = min(low, float(v[tg == 2][:, 2].min())); top = max(top, float(v[:, 2].max())); info[f'tris{l}'] = b.tris()
        info.update(hull=hull2(np.vstack(hull)), low=low, top=top); info['mesh'] = me; out[name] = info
        print(f"PROTO {name} tris {info['tris0']}/{info['tris1']}/{info['tris2']} nodes {info['nodes']} sprays {info['sprays']} reach {np.linalg.norm(info['hull'] - np.array(info['lean']), axis=1).max():.2f}/{info['r']} low {low:.2f}/{info['under']} top {top:.2f}/{info['h']}", flush=True)
    return out
def small(M):
    """Floor kit: {name: (mesh, tris)}."""
    items = {}
    def put(n, b, mats): items[n] = (b.mesh(n, mats), b.tris())
    for i, (n, L) in enumerate([(10, .88), (8, .62), (12, 1.05)]): put(f'FERN_{"ABC"[i]}', fern(5101 + i, n, L, True), [M['hornbark'], M['stoolleaf']])
    for i, (n, L) in enumerate([(9, 1.25), (13, 1.75), (20, 2.5)]): put(f'BRAMBLE_{"ABC"[i]}', bramble(5201 + i, n, L), [M['hornbark'], M['hornleaf']])
    for n, s, c, h, d in [('GRASS_Short_A', 5301, 70, .12, .5), ('GRASS_Green_B', 5302, 105, .27, .25), ('GRASS_Dry_C', 5303, 95, .40, .85)]: put(n, grass(s, c, h, d), [M['stoolleaf'], M['straw']])
    for n, s, c, h, r, d, sp in [('TURF_Trampled_A', 5311, 120, .085, .24, .35, 1.2), ('TURF_Trampled_B', 5312, 95, .060, .20, .6, 1.6), ('TURF_CrownTuft_C', 5313, 70, .105, .13, .4, 1.1)]: put(n, turf(s, c, h, r, d, sp), [M['stoolleaf'], M['straw']])
    put('GRASS_Seedhead_D', seedhead(5321, 15, .72), [M['stoolleaf'], M['straw']])
    put('FLOWER_Yellow_A', flower(5331, 6, .30, 11, .017, (1, .80, .16)), [M['stoolleaf'], M['petal']]); put('FLOWER_Mallow_B', flower(5332, 5, .40, 5, .021, (.78, .42, .72)), [M['stoolleaf'], M['petal']])
    for i, (n, r) in enumerate([(16, .22), (9, .16)]): put(f'GRIT_{"AB"[i]}', grit(5341 + i, n, r), [M['stone']])
    for i, (n, r) in enumerate([(40, .55), (30, .5), (11, .6)]): put(f'LITTER_{"ABC"[i]}', litter_patch(5401 + i, n, r), [M['dry'], M['hornbark']])
    for i, (d, n) in enumerate([((1.5, 1.05, .8), 18), ((.95, .75, .55), 16), ((.55, .42, .30), 12)]):
        b = Buf(); X, lo, s, u, c = rock(5501 + i, d, n, .11, .45, .75); b.add(X + [0, 0, d[2] * .22], lo, s, u, 0, c); put(f'ROCK_{"ABC"[i]}', b, [M['stone']])
    for i, d in enumerate([(.12, .085, .06), (.07, .055, .04)]):
        b = Buf(); X, lo, s, u, c = rock(5601 + i, d, 8, .09, .1, .8); b.add(X + [0, 0, d[2] * .2], lo, s, u, 0, c); put(f'PEBBLE_{"AB"[i]}', b, [M['stone']])
    b = Buf(); rng = np.random.default_rng(5701)
    for i in range(12):
        a = i * 2.4; v, f, s, uv = leaf('fig', 0, .10 + .012 * i, .3, .4); v = v * [.9, 1, 1] @ frame(np.array([math.cos(a), math.sin(a), 1.2 - .08 * i]), UP).T; b.add(v, f, s, uv[f], 0, (.8, .95, .85, 0), False)
    put('CROP_Leafy_A', b, [M['stoolleaf']]); return items
