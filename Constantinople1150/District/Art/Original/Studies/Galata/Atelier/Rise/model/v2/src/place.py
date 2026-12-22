"""Issue 2 meadow, orchard trees and cottages. Executed by build.py after the retained issue 1 layer."""
SPOTS = np.array([[t['x'], -t['y'], t['radius']] for t in ORCH['trees']]); TI = {n: i for i, n in enumerate(FIELD.names)}
CAPX, CAPY = [2., 2.3, 3.3, 4.6, 6.], [.11, .17, .36, .62, 1.4]      # low growth beside the ride, rising unevenly
def field_grid(cell, seed, sel):
    rng = np.random.default_rng(seed); lo = FIELD.lo; h, w = FIELD.d['inside'].shape; X, Y = np.meshgrid(np.arange(lo[0], lo[0]+w*.25, cell), np.arange(-lo[1]-h*.25, -lo[1], cell)); P = np.column_stack([X.ravel(), Y.ravel()])
    P += rng.uniform(-.62, .62, P.shape)*cell+cell*1.1*np.column_stack([fbm(P, .11, seed, 2)-.5, fbm(P, .11, seed+1, 2)-.5]); P = P[FIELD.at('inside', P) > .12]; s, t, d = station(P); g = sel(d+3.4*(fbm(P, .13, 161, 2)-.5)*(d > 6)); return P[g], s[g], t[g], d[g], rng
def meadow(kind, col, cell, seed, sel, choose, vary=(.68, 1.), wind=.42, least=.42, old=.55, scale=None, jitter=.09):
    """choose(P, ty, dry, flow, d, rng)->(prototype index or -1). Height follows the drawn guide, the lane ramp and the eased outer edge."""
    P, s, t, d, rng = field_grid(cell, seed, sel); ty = FIELD.near('type', P); ex = np.clip(.5+.58*FIELD.at('dry', P), 0, 1); top = FIELD.at('top', P); names, which = choose(P, ty, ex, d, rng); ins = FIELD.at('inside', P); _, w, _ = verge(s, t); tot = 0
    edge = .42+.58*ss(-.5, 5.5, FIELD.at('outer', P)+3.*(fbm(P, .3, 162, 2)-.5)); cap = np.minimum(np.minimum(top*1.04, np.interp(d, CAPX, CAPY)*(.8+.4*fbm(P, .7, 163, 2))), 1.08)*edge; cap *= vary[0]+(vary[1]-vary[0])*rng.random(len(P))**.7
    for x, y, r in SPOTS: cap = np.where(np.hypot(P[:, 0]-x, P[:, 1]-y) < r*.95, np.minimum(cap, .24), cap)
    cap *= 1-.45*shade(P); go = rng.random(len(P)) < np.where(w > .05, old, 1.)
    for j, nm in enumerate(names):
        m = (which == j) & go
        if not m.any(): continue
        pr = PRO[nm]; k = np.minimum(cap[m]/pr['top'], 1.22) if scale is None else np.minimum(scale*rng.uniform(.7, 1.15, m.sum()), cap[m]/pr['top']); fit = np.minimum(ins[m]-.03, d[m]-2.06)/pr['rad']; k = np.minimum(k, fit); q = P[m]; ok = (k > least) & clear(q, pr['rad']*k*.6); n = int(ok.sum()); q = q[ok]
        if not n: continue
        yaw = np.radians(-WIND-gust(q))+rng.normal(0, wind, n); hue = rng.normal(0, 1, n); lum = .93+rng.normal(0, jitter, n)+.24*(fbm(q, .09, 164, 2)-.5); c = np.column_stack([lum*(1+.05*hue+.10*(ex[m][ok]-.5)), lum, lum*(1-.06*hue)]); put(col, nm, q, k[ok], yaw, np.clip(c, .55, 1.2), s[m][ok], t[m][ok], 'issue2'); tot += n
    say(kind, tot, 'of', len(P)); return tot
def pick(tables):
    """tables: type name -> [(prototype, weight)], dry shifts weight from the first half of each list to the second."""
    names = sorted({n for v in tables.values() for n, _ in v if n}); ix = {n: i for i, n in enumerate(names)}
    def f(P, ty, ex, d, rng, keep=None):
        out = np.full(len(P), -1); u = np.clip(.62*vnoise(P, .55, 171)+.38*rng.random(len(P)), 0, .9999); u = np.argsort(np.argsort(u))/max(len(u), 1)
        for k, v in tables.items():
            m = np.flatnonzero(ty == TI[k])
            if not len(m): continue
            w = np.array([q for _, q in v], float); h = np.linspace(-1, 1, len(v)); W = w[None]*np.exp(1.7*(ex[m, None]-.56)*h[None]); cw = np.cumsum(W/W.sum(1, keepdims=True), 1); j = (u[m, None] > cw).sum(1).clip(0, len(v)-1); out[m] = np.array([ix[n] if n else -1 for n, _ in v])[j]
        return names, out
    return f
G_, X_, S_, H_, L_ = (lambda rg: [[n for n in COM[rg, k]] for k in ('Green', 'Mixed', 'Straw', 'Herb', 'Low')])('MID')
def community_table(rg):
    G_, X_, S_, H_, L_ = [COM[rg, k] for k in ('Green', 'Mixed', 'Straw', 'Herb', 'Low')]
    return dict(grass=[(G_[0], 3), (G_[1], 3), (G_[2], 2.4), (X_[0], 1.2), (X_[1], .8)], straw=[(G_[0], 1.8), (G_[1], 1.8), (X_[1], 1.4), (X_[2], 1.2), (S_[0], 1.2), (S_[1], 1.2), (S_[2], 1.1)], thyme=[(L_[0], 2), (L_[1], 2), (H_[1], 1)], clover=[(H_[0], 2), (H_[1], 1.4), (L_[0], 1)], fern=[(H_[1], 1), (G_[1], 1)], leaf=[(H_[0], 1), (L_[1], 1)], worn=[(L_[1], 1), ('', 1.3)], edge=[(L_[0], 1), (L_[1], 1)], scrub=[(H_[0], 1), (X_[0], 1)])
def gaps(f, amount, scale=.62):
    """Opens irregular breaks between the clumps."""
    def g(P, ty, ex, d, rng):
        n, w = f(P, ty, ex, d, rng); h = .7*fbm(P, scale, 181, 2)+.3*rng.random(len(P)); th = np.quantile(h, amount) if len(h) else 0; return n, np.where(h < th, -1, w)
    return g
near = lambda a, b: (lambda d: (d > a) & (d < b))
clp = [n for n in TUS]; TG = [TALL[0], TALL[3], TALL[4]]; TSD = [TALL[1], TALL[5], TALL[6]]
near_tab = dict(grass=[(TG[1], 3.4), (TG[0], 2.8), (TG[2], 2.8), (clp[0], 1.6), (clp[2], .7), (TSD[0], .3)], straw=[(TG[1], 1.9), (TG[2], 1.9), (TG[0], 1.4), (TSD[0], 1.3), (TSD[1], 1.2), (TSD[2], .9), (OLD[1], .35)], thyme=[(MATS_[0], 2), (TUF[2], 1), (HER[0], .9), (SCR[1], .30), (MATS_[1], 2), (SCR[0], .3)], clover=[(HER[0], 2), (HER[3], 1), (ROS[0], .9), (MATS_[3], 1)], fern=[(FERN[0], 2), (FERN[1], 2), (HER[3], 1)], leaf=[(LIT[0], 1.4), (MATS_[3], 1), (LIT[1], 1.2), (ROS[1], .8)], worn=[(TUF[1], .6), (CHI[2], .7), (WORN[1], 1.2), ('', 1.2)], edge=[(MATS_[0], 1.6), (WORN[1], 1.), (HER[0], .8), (MATS_[1], 1.4), (ROS[0], .6)], scrub=[(HER[3], 1), (SCR[2], .4), (TG[0], 1)])
meadow('near communities', '24_MEADOW_NEAR', .55, 1000, near(2., 12.5), gaps(pick(near_tab), .20), old=.50, least=.30)
low_tab = {k: [(MATS_[3], 1.2), (MATS_[0], 1.3), (TUS[1], .7), (TUS[4], .7), (MATS_[1], 1.2), (MATS_[2], .9)] for k in FIELD.names if k not in ('worn', 'leaf')}; low_tab['worn'] = [(WORN[0], 1), ('', 1)]; low_tab['leaf'] = [(MATS_[0], 1), (LIT[1], 1)]
meadow('near understory', '24_MEADOW_NEAR', .68, 1010, near(2., 12.), gaps(pick(low_tab), .14, 1.1), vary=(.45, .95), old=.25, least=.45)
meadow('ride edge', '24_MEADOW_NEAR', .43, 1015, near(2., 3.9), gaps(pick({k: [(TUS_[0], 1.6), (TUS_[2], 1.4), (HER[0], .8), (ROS[0], .7), (ROS[2], .4), (MATS_[1], 1.), (TUS_[1], 1.1)] for k in FIELD.names}), .16, 1.3), vary=(.55, 1.1), old=.25, least=.20)
meadow('near flowers', '24_MEADOW_NEAR', 1.15, 1025, near(2.6, 14.), pick(dict(grass=[(FLO[1], 1), ('', 1.6), (FLO[0], 1.2), (HER[2], .6)], clover=[(FLO[1], 1), (HER[2], 1), (HER[1], 1)], thyme=[(FLO[1], .6), ('', 1), (HER[1], .7)], straw=[('', 2), (FLO[0], 1)])), vary=(.8, 1.05), least=.4)
meadow('near loose tufts', '24_MEADOW_NEAR', .95, 1020, near(2.4, 9.), gaps(pick({k: [(TUS_[0], 3), (TUS_[2], 1), (ROS[0], .35), (TUS_[1], 2)] for k in FIELD.names}), .22, .9), vary=(.4, .8), old=.12, least=.45)
meadow('mid communities', '25_MEADOW_MID', .93, 1100, near(11., 31.), gaps(pick(community_table('MID')), .13), least=.36)
meadow('mid crossing', '25_MEADOW_MID', 1.65, 1110, near(5.5, 12.), pick(community_table('MID')), least=.42, old=.2)
acc = dict(grass=[(TG[0], 1), ('', 2.), (TSD[0], .7)], straw=[('', 1.1), (TSD[1], 1), (TSD[2], 1.2), (OLD[0], .3)], thyme=[('', 3), (SCR[1], .15), (OLD[1], .5)], clover=[(FLO[1], 1), ('', 1.4), (FLO[0], 1.2)], scrub=[('', 1), (OLD[1], 1)], fern=[(FERN[0], 1), (FERN[1], 1)])
meadow('mid accents', '25_MEADOW_MID', 1.35, 1120, near(12., 34.), pick(acc), vary=(.86, 1.05), least=.45)
meadow('far communities', '26_MEADOW_FAR', 1.82, 1200, near(30., 400.), gaps(pick(community_table('FAR')), .08, .25), least=.34)
meadow('far fill', '26_MEADOW_FAR', 1.75, 1210, near(30., 400.), pick({k: [(COM['MID', 'Mixed'][0], 1), (COM['MID', 'Green'][1], 1), ('', 2.3), (COM['MID', 'Straw'][0], .9)] for k in FIELD.names if k not in ('worn', 'thyme')}), least=.36)
def bushes(P, ty, ex, d, rng):
    m = (ty == TI['scrub']) & (FIELD.at('near', P) < .75) & (d > 5.2); return BUS, np.where(m, rng.integers(0, 3, len(P)), -1)
P, s, t, d, rng = field_grid(1.15, 1300, lambda d: d > 5.2); m = (FIELD.near('type', P) == TI['scrub']) & (FIELD.at('near', P) < .8) & clear(P, .5) & (rng.random(len(P)) < .85)
for j, nm in enumerate(BUS):
    q = np.flatnonzero(m)[j::3]; pr = PRO[nm]; k = np.minimum.reduce([rng.uniform(.6, 1.14, len(q)), 1.33/pr['top']+0*q, np.maximum(FIELD.at('top', P[q])*1.25, .45)/pr['top'], (FIELD.at('inside', P[q])-.05)/pr['rad'], (d[q]-2.4)/pr['rad']]); q = q[k > .3]; k = k[k > .3]; put('23_SCRUB_LITTER_STONE', nm, P[q], k, rng.uniform(0, 6.28, len(q)), np.clip(1+rng.normal(0, .08, (len(q), 3)), .7, 1.15), s[q], t[q], 'issue2'); say(nm, len(q))
# ---- orchard: five fruit trees inside their scheduled cylinders ------------
for i, q in enumerate(ORCH['trees']):
    lim = q['radius']-.10; under = min(1.25, q['height']*.36); res, info = tree('hornbeam', 7300+i*17, h=q['height']-.10, r=q['radius'], db=[.19, .20, .27, .22, .24][i], under=under, n_att=620, lobes=[6, 7, 9, 7, 8][i], fork=under*.72, limbs=[4, 4, 5, 4, 5][i], lean=[(.10, -.12), (-.16, .06), (.12, .10), (-.08, -.14), (.14, .02)][i], sweep=[.16, .22, .18, .26, .14][i], clip=lambda v, lim=lim: np.hypot(v[:, 0], v[:, 1]) < lim, leaves=15, flare=.22, roots=False, gap=.40); nm = f"FRUIT_{q['id']}"; proto(nm, [M['oakbark'], M['oakleaf'], M['cut']], [res[0], res[1], res[2]]); PRO[nm]['n'] = 1; c = [(1.05, 1.02, .92), (.95, 1.06, .90), (1.12, 1.05, .85), (1., 1., 1.), (1.08, 1.10, .86)][i]
    o = D.objects.new('RISE_'+nm, PRO[nm]['mesh'][0]); z = LAND.at([[q['x'], -q['y']]])[0][0]; o.location = (q['x'], -q['y'], z); o.color = (*c, 1); C['51_ORCHARD_TREES'].objects.link(o); o['schedule_id'] = q['id']; st_ = station([[q['x'], -q['y']]]); INST.append([len(INST), nm, '51_ORCHARD_TREES', q['x'], -q['y'], z, 1., 0., 0, 0, 1, float(st_[0][0]), float(st_[1][0]), *c, q['id'], 1, 0, 0, 0]); say(nm, PRO[nm]['tris'], 'top', round(PRO[nm]['top'], 3), 'cap', q['height'], 'rad', round(PRO[nm]['rad'], 3), 'cap', q['radius'], 'ground', round(z, 3), q['ground_H'])
# ---- cottages: the approved Spring Lane C1 and C3, re-stood on this grade --
FARM = ROOT.parents[2]/'FigGrove/model/v2/SpringLane_Farm_v2.blend'; KEEP = {'C1': ('Walls', 'RoofTiles', 'StrawShade', 'Door_Leaf', '21_Shutter_L', '21_Shutter_R', '22_Shutter_L', '22_Shutter_R'), 'C3': ('Walls', 'RoofTiles', 'StrawShade', 'Door_Leaf', '29_Shutter_L', '29_Shutter_R', '30_Shutter_L', '30_Shutter_R')}; want = [f'SM_Cottage_{k}_{n}' for k, v in KEEP.items() for n in v]; HOUSE = []
with D.libraries.load(str(FARM), link=False) as (f, t): t.objects = [n for n in f.objects if n in want or n.startswith(('UCX_SM_Cottage_C1_', 'UCX_SM_Cottage_C3_'))]
got = {o.name: o for o in t.objects}; assert not set(want)-set(got), set(want)-set(got)
import shutil
for n in want:
    for m in got[n].data.materials:
        if m.name.startswith('M_Rise'): continue
        m.name = 'M_Rise_Farm_'+m.name[2:]
        for q in m.node_tree.nodes if m.node_tree else ():
            if q.type == 'TEX_IMAGE' and q.image:
                p = TEX/Path(q.image.filepath.replace('\\', '/').split('//')[-1]).name; p.exists() or shutil.copyfile(bpy.path.abspath(q.image.filepath, start=str(FARM.parent)), p); q.image.filepath = str(p)
farm = lambda k: next(m for m in D.materials if m.name.startswith('M_Rise_Farm_'+k)); COLL = coll('55_COTTAGE_COLLISION_UCX', ASSET, True)
for h in ORCH['houses']:
    k = h['kit']; base = got[f'SM_Cottage_{k}_Walls'].matrix_basis.copy(); N = Matrix.Translation((h['x'], -h['y'], h['floor_H']))@Matrix.Rotation(-math.radians(h['yaw']), 4, 'Z')
    for n, o in got.items():
        if f'Cottage_{k}_' not in n: continue
        W = N@base.inverted()@o.matrix_basis; o.parent = None; o.matrix_world = W; o.name = n.replace('Cottage_'+k, 'RiseCottage_'+h['id']); (COLL if n.startswith('UCX') else C['50_ORCHARD_COTTAGES']).objects.link(o); q = W.to_quaternion(); HOUSE.append([o.name, h['id'], n, *W.translation, *q, len(o.data.polygons)])
    w = got[f'SM_Cottage_{k}_Walls']; z0 = min(v.co.z for v in w.data.vertices); hx, hy = h['width']/2, h['depth']/2; foot = h['foot_H']-h['floor_H']-.12; pl = Buf(); g = .055
    for lo, hi in (((-hx-g, -hy-g, foot), (hx+g, -hy+.30, -.035)), ((-hx-g, hy-.30, foot), (hx+g, hy+g, -.035)), ((-hx-g, -hy+.30, foot), (-hx+.30, hy-.30, -.035)), ((hx-.30, -hy+.30, foot), (hx+g, hy-.30, -.035))): block(pl, lo, hi, 1., (.9, .88, .82, 0), .012, len(HOUSE))
    dz = LAND.at([[h['x']+math.cos(math.radians(h['yaw']))*(hx+1.2), -(h['y']+math.sin(math.radians(h['yaw']))*(hx+1.2))]])[0][0]-h['floor_H']; sp = Buf(); block(sp, (hx-.02, -.62, dz-.35), (hx+.82, .60, -.03), 1., (1, 1, 1, 0), .010, 5); n_ = max(1, int(math.ceil((-.03-dz)/.17))-1)
    for i in range(n_): z = -.03-(-.03-dz)*(i+1)/(n_+1); block(sp, (hx+.80+.33*i, -.58+.04*i, dz-.35), (hx+1.15+.33*i, .56-.05*i, z), 1., (1, 1, 1, 0), .012, 7+i)
    for nm, b, mt in (('Plinth', pl, farm('Limestone_Rubble')), ('Doorstep', sp, farm('Flagstone_Worn'))):
        o = D.objects.new(f"SM_RiseCottage_{h['id']}_{nm}", b.mesh(f"SM_RiseCottage_{h['id']}_{nm}", [mt])); o.matrix_world = N; C['50_ORCHARD_COTTAGES'].objects.link(o); HOUSE.append([o.name, h['id'], 'new', *N.translation, *N.to_quaternion(), len(o.data.polygons)])
    top_ = max((N@base.inverted()@v.co).z for v in got[f'SM_Cottage_{k}_RoofTiles'].data.vertices) if False else max((got[f'SM_Cottage_{k}_RoofTiles'].matrix_world@v.co).z for v in got[f'SM_Cottage_{k}_RoofTiles'].data.vertices); dl = got[f'SM_Cottage_{k}_Door_Leaf'].matrix_world.translation; say(h['id'], 'walls start', round(z0, 3), 'roof top H', round(top_, 3), 'ridge', h['ridge_H'], 'door leaf', [round(v, 2) for v in dl], 'grade at step', round(dz, 3))
(TAB/'Cottages.csv').write_text('object,house,source,X,Y,H,qw,qx,qy,qz,polygons\n'+'\n'.join(','.join(f'{v:.6f}' if isinstance(v, float) else str(v) for v in r) for r in HOUSE)+'\n', encoding='utf-8')
