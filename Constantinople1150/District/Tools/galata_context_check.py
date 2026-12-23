"""Exercise the visible hillside and collision before and after galata_context.apply.

Use galata_stage.py with --check-ground to compare against the original surfaces
from the same assembly. Nothing is read from an earlier installation.
"""
import json
import numpy as np
from galata_context import Surface, TRACK
from galata_route import route, sweep
from galata_stage import SITE, positions, unpack


def check(root, out, w0, src0, w, src):
    out.mkdir(parents=True, exist_ok=True)
    for scene, files in ((w0, src0), (w, src)):
        for name in scene['meshes']:
            files.setdefault(name, root / 'Art/Scene' / (name + '.regia'))
    label, s, road, hd = route(root / SITE)
    side = np.c_[-np.sin(hd), np.cos(hd)]
    VERGE = 'GT_Blend_Walk_Verge'


    def ground(name):
        return name in ('GT_Base_Walk', 'GT_Base_Sykai') or 'Ground_' in name or name.startswith(('GT_Blend_', 'GT_P_Col'))


    def load(scene, files, want):
        top = Surface()
        for r in scene['actors']:
            m = scene['meshes'][r[0]]
            if want(r[0], m):
                v, f = unpack(files[r[0]], m)
                top.add(positions(v['pos'], r), f, r[0])
        return top


    seen, by_mat = Surface(), Surface()
    for r in w['actors']:
        m = w['meshes'][r[0]]
        if not ground(r[0]) or m['proxy']: continue
        v, f = unpack(src[r[0]], m); q = positions(v['pos'], r)
        seen.add(q, f, r[0])
        for i, t in enumerate(m['materials']): by_mat.add(q, f[f[:, 3] == i], t)
    floor0 = load(w0, src0, lambda n, m: ground(n) and m['collision'])
    floor1 = load(w, src, lambda n, m: ground(n) and m['collision'])
    report, bad = {}, []


    def expect(ok, text):
        print('  ok  ' if ok else ' FAIL ', text)
        if not ok: bad.append(text)


    zones = (('uphill 0-176', (label == 'Ridge') & (s <= 176)), ('rise 176-536', (label == 'Ridge') & (s > 176) & (s < 536)),
             ('hill road 536-700', (label == 'Ridge') & (s >= 536)), ('pack lane', label == 'Quay'))
    for zone, use in zones:
        for o in (0., -.8, .8, -1.5, 1.5, -2.5, 2.5, -3., 3., -3.5, 3.5, -4., 4., -5., 5.):
            p = road[use, :2] + side[use] * o
            a, tag = by_mat.drop(p); b0, _ = floor0.drop(p); b, _ = floor1.drop(p)
            e, e0 = a - b, a - b0
            ok = np.isfinite(e) & (abs(e) < 2.)       # a house over the probe is no floor
            q = lambda x, k: round(float(np.quantile(x[ok], k) * 1000))
            report[f'{zone} {o:+}'] = dict(holes=int((~np.isfinite(a)).sum()), median_mm=q(e, .5), low_mm=q(e, 0), p95_mm=q(e, .95),
                                           high_mm=q(e, 1), old_floor_high_mm=q(e0, 1),
                                           floor_change_mm=round(float(np.nanmax(np.where(ok, abs(b - b0), 0)) * 1000)),
                                           soil=round(float(by_mat.among(tag, (TRACK, 'GT_P_Earth')).mean()), 2))
    for k, v in report.items(): print(k, v)
    expect(not any(v['holes'] for v in report.values()), 'no holes in visible ground at any probe')
    for o in np.arange(-2., 2.01, .25):
        p = road[:, :2] + side * o
        a, b = floor0.drop(p)[0], floor1.drop(p)[0]
        same = (a == b) | (abs(np.where(np.isfinite(a), a, 0) - np.where(np.isfinite(b), b, 0)) < .0005) & (np.isfinite(a) == np.isfinite(b))
        if not same.all(): print('   floor differs at', round(o, 2), [(label[i], float(s[i]), round(float(b[i] - a[i]), 3)) for i in np.flatnonzero(~same)[:6]]); bad.append(f'floor changed at {o}')
    expect(not any('floor changed' in x for x in bad), 'floor identical across every road centre, 2 m each side')

    # ---- the added verge floor
    v, f = unpack(src[VERGE], w['meshes'][VERGE]); P, F = v['pos'].astype(float), f[:, :3]
    at = floor0.drop(P[:, :2])[0]; sink = P[:, 2] - at
    weld = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel()
    e = np.sort(weld[np.vstack((F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]))], axis=1)
    u, n = np.unique(e, axis=0, return_counts=True)
    rim = np.isin(weld, u[n == 1])
    cross = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    slope = np.degrees(np.arccos(np.clip(abs(cross[:, 2]) / np.linalg.norm(cross, axis=1), 0, 1)))
    area = .5 * np.linalg.norm(cross, axis=1)
    steep = float(area[slope > 44].sum())
    line = road[label == 'Quay', :2]
    from scipy.spatial import cKDTree
    gap = cKDTree(line).query(P[:, :2])[0]
    over = seen.drop(P[:, :2])[0] - P[:, 2]
    print('verge rim lip mm quantiles 50/90/95/99/100', np.round(np.nanquantile(sink[rim], [.5, .9, .95, .99, 1]) * 1000),
          '| area m2', round(float(area.sum()), 1), '| steeper than 44 deg m2', round(steep, 2), '| slope p99', round(float(np.quantile(slope, .99)), 1))
    big = rim & (sink > .12)
    print('rim lips over 120 mm', int(big.sum()), np.c_[P[big][:12], gap[big][:12], sink[big][:12]].round(2).tolist())
    expect(not ((gap < 2.) & (sink > 0)).any(), 'verge buried wherever it reaches within 2 m of the lane centre')
    # A vertex on an old vertical riser has two true heights. Accept either.
    low = np.flatnonzero(over < -.004)
    beside = np.max([seen.drop(P[low, :2] + [.012 * np.cos(a), .012 * np.sin(a)])[0] for a in np.arange(8) * np.pi / 4], axis=0) if len(low) else np.zeros(0)
    expect(np.all(P[low, 2] - beside < .02), f'verge never above visible ground ({len(low)} vertices on old risers)')
    grid = np.vstack([road[label == 'Quay', :2] + side[label == 'Quay'] * o for o in np.r_[np.arange(-6., -2., .1), np.arange(2.1, 6.05, .1)]])
    top, a, b = seen.drop(grid)[0], floor1.drop(grid)[0], floor0.drop(grid)[0]
    ok = (abs(top - a) < 1.) & (abs(top - b) < 1.)
    print('verge 2-6 m, foot sinks over 30/60/120 mm: before', [int((ok & (top - b > x)).sum()) for x in (.03, .06, .12)],
          'after', [int((ok & (top - a > x)).sum()) for x in (.03, .06, .12)], 'of', int(ok.sum()))
    skin = np.array([n.startswith('GT_Blend_') for n in seen.tags])[seen.drop(grid)[1]]
    paved = ok & ~skin & (top - a > .06)
    print('  approved paving edge stones standing over their own old floor by 60 mm:', int(paved.sum()), 'max mm', round(float((top - a)[paved].max() * 1000)) if paved.any() else 0)
    where = ok & skin & (top - a > .06)
    print('  left', np.unique(np.round(grid[where] / 3) * 3, axis=0, return_counts=True)[1].tolist() if where.any() else 0, grid[where][:8].round(2).tolist())
    expect(not where.any(), 'feet stay within 60 mm of the visible verge everywhere')
    shown = sink[F].mean(1) > 0
    steep, shown_area = float(area[shown & (slope > 44)].sum()), float(area[shown].sum())
    print('verge above the old floor m2', round(shown_area, 1), '| of it steeper than 44 deg', round(steep, 2))
    expect(steep < .02 * shown_area, 'verge walkable slope')

    # ---- crossing steps on foot, every 10 cm across the lane
    worst = 0
    use = label == 'Quay'
    prev = prev0 = prevs = None; jump = jump0 = jump1 = 0
    for o in np.arange(-5., 5.01, .1):
        p = road[use, :2] + side[use] * o
        a, b, top = floor1.drop(p)[0], floor0.drop(p)[0], seen.drop(p)[0]
        if prev is not None:
            ok = (abs(a - road[use, 2]) < 1.5) & (abs(prev - road[use, 2]) < 1.5) & (abs(b - road[use, 2]) < 1.5) & (abs(prev0 - road[use, 2]) < 1.5)
            dz, dz0 = abs(a - prev), abs(b - prev0)
            new = ok & (dz > .18) & (dz > dz0 + .01) & (dz > abs(top - prevs) + .03)    # not a riser in plain sight
            jump += int(new.sum()); jump0 += int((ok & (dz0 > .18)).sum()); jump1 += int((ok & (dz > .18)).sum()); worst = max(worst, float(dz[new].max()) if new.any() else 0)
        if prev is not None and new.any(): print('   step', round(o, 1), p[new][:3].round(2).tolist(), dz[new][:3].round(2).tolist(), dz0[new][:3].round(2).tolist())
        prev, prev0, prevs = a, b, top
    print('10 cm steps over 180 mm: before', jump0, 'after', jump1, '| new or larger and unseen', jump, 'worst', round(worst, 3))
    expect(jump == 0, 'no new step across the lane verges')

    # ---- layers close enough to flicker, uphill
    near = (label == 'Ridge') & (s < 186)
    pts = np.vstack([road[near, :2] + side[near] * o for o in np.arange(-30, 30.1, .5)])


    def layers(scene, files):
        names = [r for r in scene['actors'] if ground(r[0]) and not scene['meshes'][r[0]]['proxy']]
        groups = {}
        for r in names:
            k = ('wood' if r[0].startswith(('GT_W_', 'GT_Blend_Wood')) else 'rise' if r[0].startswith(('GT_R_', 'GT_Blend_Rise'))
                 else 'bank' if r[0].startswith(('GT_Base_', 'GT_Blend_')) else None)
            if k: groups.setdefault(k, Surface())
            if k:
                vv, ff = unpack(files[r[0]], scene['meshes'][r[0]]); groups[k].add(positions(vv['pos'], r), ff, r[0])
        z = {k: g.drop(pts)[0] for k, g in groups.items()}
        count = 0
        for a, b in (('wood', 'bank'), ('rise', 'bank'), ('wood', 'rise')):
            both = np.isfinite(z[a]) & np.isfinite(z[b])
            with np.errstate(invalid='ignore'):
                dz = z[a] - z[b]
            count += int((both & (abs(dz) < .03)).sum())
            print('   ', a, 'over', b, 'mm 1/5/50 %', np.round(np.quantile(dz[both], [.01, .05, .5]) * 1000) if both.any() else '-')
        return count


    c0 = layers(w0, src0); c1 = layers(w, src)
    print('uphill probes with two layers within 30 mm: before', c0, 'after', c1, 'of', len(pts))
    expect(c1 <= .25 * max(c0, 1), 'near coincident layers cut back to the seams uphill')

    # ---- the whole cut area, not only the road
    use = label == 'Ridge'
    lo, hi = road[use & (s < 190), :2].min(0) - 95, road[use & (s < 190), :2].max(0) + 95
    wide = np.stack(np.meshgrid(np.arange(lo[0], hi[0], .37), np.arange(lo[1], hi[1], .37)), -1).reshape(-1, 2)
    wide = wide[cKDTree(road[use & (s < 190), :2]).query(wide)[0] < 92]
    was = load(w0, src0, lambda n, m: ground(n) and not m['proxy']).drop(wide)[0]
    now = seen.drop(wide)[0]
    lost = np.isfinite(was) & ~np.isfinite(now)
    both = np.isfinite(was) & np.isfinite(now)
    shift = (now - was)[both]
    print('uphill area probes', len(wide), 'lost', int(lost.sum()), 'height change mm 0/1/50/99/100 %', np.round(np.quantile(shift, [0, .01, .5, .99, 1]) * 1000))
    expect(not lost.any(), 'no holes within 92 m of the uphill road')
    expect(abs(shift).max() < .2, 'uphill ground moved less than 200 mm anywhere')

    # ---- lane reads as earth through the whole gap
    centre = (label == 'Ridge') & (s >= 0) & (s <= 200)
    cover = np.mean([by_mat.among(by_mat.drop(road[centre, :2] + side[centre] * o)[1], (TRACK,)) for o in (-1.2, -.78, -.4, .4, .78, 1.2)], axis=0)
    for a in range(0, 200, 10):
        k = (s[centre] >= a) & (s[centre] < a + 10)
        top = np.unique([seen.tags[i] for i in seen.drop(road[centre, :2][k])[1]])
        print(f'   s{a:3d}-{a + 10:3d} earth {cover[k].mean():.2f}', ', '.join(top[:4]))
    k = (s[centre] > 20) & (s[centre] < 176)
    expect(np.min(np.convolve(cover[k], np.ones(12) / 12, 'valid')) > .6, 'earth lane unbroken s20-176 (3 m mean)')

    # ---- nothing planted or left standing in the lane
    extra = w['actors'][len(w0['actors']):]
    walks = cKDTree(road[(label != 'Coppice'), :2])
    plants = [r for r in extra if not r[0].startswith('GT_Blend_')]
    box = np.array([np.abs(np.array(w['meshes'][r[0]]['bbox'])[:, 2]).max() * r[7] for r in plants])
    d = walks.query(np.array([r[1:3] for r in plants]))[0]
    for lo, hi in ((0, 1.2), (1.2, 1.7), (1.7, 2.5)):
        k = (d >= lo) & (d < hi)
        print(f'new plants rooted {lo}-{hi} m from the centre: {k.sum()}, tallest {box[k].max(initial=0):.2f} m')
    expect(not ((d < 1.2) & (box > .45)).any(), 'only low growth between the wheel lines')
    hard = [r[0] for r in extra if not w['meshes'][r[0]]['proxy'] and w['meshes'][r[0]]['collision']]
    expect(not hard, 'no visible new row has collision')
    flags0 = sweep(w0, src0, root / SITE, out / 'WalkBefore.json')
    flags1 = sweep(w, src, root / SITE, out / 'WalkAfter.json')
    key = lambda x: (x['check'], x['section'], x['metre'], x['actor'])
    expect({key(x) for x in flags1} <= {key(x) for x in flags0}, f'route sweep: {len(flags1)} flags after, {len(flags0)} before, none new')
    (out / 'Ground.json').write_text(json.dumps(dict(probes=report, failed=bad), indent=1))
    if bad:
        raise ValueError('Galata ground: ' + '; '.join(bad))
    print('ALL GROUND CHECKS PASS')
