"""Marble revetment texture sets: the outer wall (hero) and the context piers."""
import math
import numpy as np

import layout as L
import texlib as T
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng, edge_field


def frieze_pattern(X, t, seed):
    """Opus sectile frieze: a white running scroll on black stone with
    porphyry and verde antico discs and small yellow leaves.
    X in metres along the wall, t 0..1 across the band."""
    shape = X.shape
    hgt = L.Z_FRIEZE[1] - L.Z_FRIEZE[0]
    z = t * hgt                                   # metres up the band
    per = 0.84
    ground, _ = T.cut('bosporus', shape[0], shape[1], seed)
    c = ground * 0.8
    white = col(0.86, 0.84, 0.79)
    k = np.floor(X / per)
    fx = X / per - k
    zc = hgt * (0.5 + 0.20 * np.sin(2 * math.pi * fx))
    slope = hgt * 0.20 * 2 * math.pi / per * np.cos(2 * math.pi * fx)
    stem = np.abs(z - zc) / np.sqrt(1 + slope * slope) < 0.016
    # discs sit in the hollows of the wave, alternately above and below
    por, _ = T.cut('porphyry', shape[0], shape[1], seed + 1)
    ver, _ = T.cut('verde', shape[0], shape[1], seed + 2)
    gia, _ = T.cut('giallo', shape[0], shape[1], seed + 3)
    piece = np.zeros(shape, F)
    for phase, zz, stone in ((0.75, 0.66, por), (0.25, 0.34, ver)):
        dx = (fx - phase) * per
        d = np.hypot(dx, z - hgt * zz)
        ring = (d < 0.098) & (d >= 0.082)
        disc = d < 0.082
        tone = (0.9 + 0.2 * T.hash01(k, k * 0 + int(phase * 4), seed))[..., None]
        c = np.where(disc[..., None], stone * tone, c)
        c = np.where(ring[..., None], white, c)
        piece = np.maximum(piece, (disc | ring).astype(F))
    # leaves: small yellow lozenges springing from the stem
    for phase, zz in ((0.0, 0.24), (0.5, 0.76)):
        dx = (fx - phase) * per
        dz = z - hgt * zz
        leaf = (np.abs(dx) / 0.075 + np.abs(dz) / 0.035) < 1
        c = np.where(leaf[..., None], gia, c)
        piece = np.maximum(piece, leaf.astype(F))
    c = np.where(stem[..., None], white, c)
    piece = np.maximum(piece, stem.astype(F))
    for lo, hi, cc in ((0.035, 0.085, white), (0.915, 0.965, white),
                       (0.10, 0.135, por[..., :] * 1.0), (0.865, 0.90, por)):
        m = (t >= lo) & (t < hi)
        c = np.where(m[..., None], cc, c)
        piece = np.maximum(piece, m.astype(F))
    return c, piece


def opening_sd(X, Z):
    """Signed distance (metres) to the three lower window lights."""
    sd = np.full(X.shape, 9.0, F)
    hw = L.LIGHT_W / 2
    for xc in L.LIGHTS:
        dx = np.abs(X - xc)
        a = np.maximum(dx - hw, L.WIN_SILL - Z)
        b = np.hypot(dx, Z - L.WIN_SPRING) - hw
        sd = np.minimum(sd, np.where(Z < L.WIN_SPRING, a, b))
    return sd


def dab_mask(Xs, Zs, dabs, seed):
    """Coverage 0..1 and dome height 0..1 of the mortar dabs of one slab."""
    cov = np.zeros(Xs.shape, F)
    dome = np.zeros(Xs.shape, F)
    if not dabs:
        return cov, dome
    wob = 0.16 * fbm(Xs.shape, (max(2, Xs.shape[0] // 12), max(2, Xs.shape[1] // 12)), seed + 21, 3) + 0.10 * fbm(Xs.shape, (max(2, Xs.shape[0] // 3), max(2, Xs.shape[1] // 3)), seed + 22, 2)
    for dab in dabs:
        x, z, rx, rz = dab[:4]
        ang = np.arctan2((Zs - z) / rz, (Xs - x) / rx)
        sd = dab[5]
        rad = 1.0 + 0.20 * np.sin(2 * ang + sd * 0.37) + 0.13 * np.sin(3 * ang + sd * 0.91) + 0.07 * np.sin(5 * ang + sd * 1.7)
        d = np.hypot((Xs - x) / rx, (Zs - z) / rz) / rad + wob
        cov = np.maximum(cov, smooth(1.20, 0.92, d))
        dome = np.maximum(dome, smooth(1.05, 0.55, d))
    return cov, dome


def paint_revetment(name, slabs, shape, X0, seed, window):
    """Paint a list of slabs into colour, height, roughness and metal maps
    and add six centuries of wear.  Returns nothing; saves the set."""
    H, W = shape
    px = L.WEXT / 4096
    ztop = H * px
    base = np.zeros((H, W, 3), F)
    vein = np.zeros(shape, F)
    edge = np.zeros(shape, F)
    hadd = np.zeros(shape, F)          # carved relief, metres
    radd = np.zeros(shape, F)          # extra roughness for carved stone
    metal = np.zeros(shape, F)
    brickm = np.zeros(shape, F)
    gap = np.zeros(shape, F)
    r = rng(seed)
    cracks, stains = [], []
    rows, cols = T.grid(shape)
    Xw = X0 + (cols + 0.5) * px
    Zw = ztop - (rows + 0.5) * px
    del rows, cols
    for s in slabs:
        c0 = max(0, round((s['x0'] - X0) / px)); c1 = min(W, round((s['x1'] - X0) / px))
        r0 = max(0, round((ztop - s['z1']) / px)); r1 = min(H, round((ztop - s['z0']) / px))
        h, w = r1 - r0, c1 - c0
        if h <= 0 or w <= 0:
            continue
        sl = (slice(r0, r1), slice(c0, c1))
        sr = rng(s['seed'])
        kind, stone = s['kind'], s['stone']
        if kind == 'frieze':
            t = (Zw[sl] - L.Z_FRIEZE[0]) / (L.Z_FRIEZE[1] - L.Z_FRIEZE[0])
            c, m = frieze_pattern(Xw[sl], t, s['seed'])
            hadd[sl] = 0.0006 * m
        elif s['pair']:
            c, m = T.cut(stone, h, w, seed * 31 + s['pair'], vertical=True)
            if s['mirror']:
                c, m = c[:, ::-1], m[:, ::-1]
        else:
            c, m = T.cut(stone, h, w, s['seed'], vertical=s['vv'])
        c = c * (np.array([1 + sr.normal(0, 0.012), 1.0, 1 + sr.normal(0, 0.015)], F) * s['tone'])
        e = edge_field(h, w)
        if kind == 'fillet':
            # notched fillet: square teeth, red ground and specks of gold left
            n = max(h, w)
            tooth = ((np.arange(n) + sr.integers(0, 11)) % 11) < 6
            tooth = tooth[:, None] if h > w else tooth[None, :]
            notch = (~tooth) & (e > 1.2)
            notch = np.broadcast_to(notch, (h, w)) & (e > 1.2)
            nz = vnoise((h, w), (max(1, h // 3), max(1, w // 3)), s['seed'])
            red = lerp(c * 0.45, col(0.50, 0.13, 0.08), smooth(0.35, 0.75, nz)[..., None])
            gold = nz > 0.84
            red = np.where(gold[..., None], col(0.85, 0.63, 0.25), red)
            c = np.where(notch[..., None], red, c)
            hadd[sl] = np.where(notch, -0.006, 0.0)
            metal[sl] = (notch & gold).astype(F)
            radd[sl] = 0.14
        if kind in ('plinth', 'band'):
            # simple mouldings: a rounded roll along the upper edge
            zz = np.linspace(1, 0, h, dtype=F)[:, None]
            roll = np.sin(np.clip((zz - 0.55) / 0.45, 0, 1) * math.pi)
            hadd[sl] = 0.010 * roll - 0.006 * smooth(0.50, 0.56, zz) * (1 - smooth(0.56, 0.62, zz))
            radd[sl] = 0.10
        if kind == 'surround':
            sd = opening_sd(Xw[sl], Zw[sl])
            hadd[sl] = 0.007 * smooth(0.025, 0.045, sd) * (1 - smooth(0.11, 0.13, sd))
            inside = sd < 0
            # carved slab closing the foot of each light: a cross in a ring
            rel = np.zeros((h, w), F)
            for xc in L.LIGHTS:
                dx = Xw[sl] - xc
                dz = Zw[sl] - (L.WIN_SILL + L.WIN_PARAPET) / 2
                d = np.hypot(dx, dz)
                ring = (np.abs(d - 0.215) < 0.02)
                arm = ((np.abs(dx) < 0.025 + 0.05 * np.abs(dz)) & (np.abs(dz) < 0.155)) | \
                      ((np.abs(dz) < 0.025 + 0.05 * np.abs(dx)) & (np.abs(dx) < 0.155))
                rel = np.maximum(rel, (ring | arm).astype(F))
            rel = blur(rel, 0.8) * (Zw[sl] < L.WIN_PARAPET)
            hadd[sl] += np.where(inside, 0.008 * rel - 0.002, 0)
            c = np.where((inside & (rel < 0.3))[..., None], c * 0.90, c)
            radd[sl] = 0.12
        if s['state'] == 'slipped':
            # dropped slab: content moves down, a dark gap opens above it
            d = int(sr.integers(3, 6))
            c = np.concatenate([c[:d] * 0, c[:-d]], 0)
            m = np.concatenate([m[:d] * 0, m[:-d]], 0)
            e = np.concatenate([np.zeros((d, w), F), edge_field(h - d, w)], 0)
            gap[r0:r0 + d, c0:c1] = 1
        if s['state'] in ('missing', 'broken'):
            crs = [(s['z1'] - zb, s['z1'] - za, [(xa - s['x0'], xb - s['x0']) for xa, xb in bs])
                   for za, zb, bs in L.brick_courses(s)]
            bc, bh, _ = T.brick((h, w), px, s['seed'], crs)
            dab, dome = dab_mask(Xw[sl], Zw[sl], L.mortar_dabs(s), s['seed'])
            mort = lerp(col(0.58, 0.52, 0.45), col(0.62, 0.48, 0.40), smooth(-0.4, 0.5, fbm((h, w), 9, s['seed'] + 4, 3))[..., None])
            mort = mort * (0.80 + 0.16 * fbm((h, w), 60, s['seed'] + 2, 3) + 0.10 * vnoise((h, w), (max(1, h // 2), max(1, w // 2)), s['seed'] + 3)
                           - 0.22 * smooth(0.0, 0.6, fbm((h, w), 14, s['seed'] + 5, 3)))[..., None]
            if s['state'] == 'missing':
                lost = np.ones((h, w), bool)
                # a thin skin of the lime bedding still clings to the brick here and there
                bed = smooth(0.30, 0.65, fbm((h, w), 5, s['seed'] + 1, 4)) * 0.55
            else:
                # the slab above has lost its lower corner along a scalloped break
                pts = L.broken_profile(s)
                prof = np.interp(s['x0'] + (np.arange(w) + 0.5) * px, [p[0] for p in pts], [p[1] for p in pts])[None, :]
                lost = np.linspace(h * px, 0, h, dtype=F)[:, None] < prof
                bed = smooth(0.35, 0.7, fbm((h, w), 5, s['seed'] + 1, 4)) * 0.4
            # fat dabs of bedding mortar stand where the slab was stuck on (real geometry in the build)
            bed = np.maximum(bed, dab)
            bc = lerp(bc, mort, bed[..., None] * 0.88)
            bc = lerp(bc, bc * 0.72, (smooth(0.15, 0.5, dab) * (1 - smooth(0.5, 0.9, dab)))[..., None] * 0.5)   # dirt caught round each dab
            bh = bh * (1 - bed) + 0.004 * bed + 0.010 * dome
            c = np.where(lost[..., None], bc, c)
            m = np.where(lost, 0, m)
            brickm[sl] = lost
            hadd[sl] = np.where(lost, bh, hadd[sl])
            e = np.where(lost, 9, e)
            if s['state'] == 'broken':
                d_in = T.ndi.distance_transform_edt(~lost)
                # bruised pale stone along the break, wider in the bellies of the scallops
                fresh = smooth(5.0 + 6.0 * vnoise((h, w), (max(1, h // 40), max(1, w // 40)), s['seed'] + 8), 0.0, d_in) * (~lost)
                c = lerp(c, col(0.80, 0.77, 0.70) * (0.9 + 0.1 * vnoise((h, w), (h // 3, w // 3), s['seed'] + 9))[..., None], fresh * 0.8)
                hadd[sl] -= 0.0012 * smooth(4.0, 0.0, d_in) * (~lost)
                # two cracks run on from the break into the surviving slab
                for pl in L.broken_cracks(s):
                    ln = [((x - X0) / px, (ztop - z) / px) for x, z in pl]
                    cracks.append(ln)
                    for k in (len(ln) // 3, 2 * len(ln) // 3):          # short side branches
                        if k < len(ln) - 2:
                            a0 = math.atan2(ln[k + 1][1] - ln[k][1], ln[k + 1][0] - ln[k][0]) + sr.choice([-1, 1]) * sr.uniform(0.5, 0.9)
                            for br in T.crack_path(sr, ln[k][0], ln[k][1], a0, sr.uniform(12, 30), wander=0.2, branch=0):
                                cracks.append([(min(max(q[0], c0 + 1), c1 - 2), min(max(q[1], r0 + 1), r1 - 2)) for q in br])
        if s['state'] == 'cracked':
            x = c0 + sr.uniform(0.25, 0.75) * w
            ang = math.pi / 2 + sr.normal(0, 0.25)
            for ln in T.crack_path(sr, x, r0 + 1, ang, h * sr.uniform(0.6, 1.2), wander=0.18):
                cracks.append([(min(max(p[0], c0 + 1), c1 - 2), min(max(p[1], r0 + 1), r1 - 2)) for p in ln])
        base[sl], vein[sl], edge[sl] = c, m, e
        # metal cramps at the head of the larger slabs leave runs of rust or verdigris
        if kind in ('panel', 'run') and sr.random() < 0.20 and h > 100:
            stains.append((c0 + sr.uniform(0.15, 0.85) * w, r0, sr.uniform(0.25, 1.0) / px,
                           sr.uniform(0.012, 0.03) / px, sr.random() < 0.3))

    crack = np.clip(T.line_mask(shape, cracks, 1, 0.5) * 2.2, 0, 1)
    low = fbm(shape, (4, 8), seed + 1, 4)
    mid = fbm(shape, (24, 48), seed + 2, 4)
    fine = fbm(shape, (300, 600), seed + 3, 3)
    streak = smooth(-0.1, 0.7, fbm(shape, (3, 260), seed + 4, 3))     # vertical runs

    # chipped and worn slab edges, worst at hand and foot height
    reach = 0.35 + 0.65 * smooth(2.1, 0.2, Zw)
    chip = smooth(0.40, 0.8, fbm(shape, (90, 180), seed + 5, 3)) * smooth(0.0, 0.5, fbm(shape, (16, 32), seed + 6, 3))
    de = edge + 0.7 * fbm(shape, (400, 800), seed + 7, 2) - chip * 7.0 * reach
    joint = 1 - smooth(0.35, 1.25, de)
    chipm = smooth(0.2, 1.0, chip * reach) * (1 - smooth(1.0, 6.0, de)) * (1 - joint)
    height = hadd - 0.003 * (1 - smooth(0.0, 4.5, de)) ** 2 - 0.008 * joint - 0.03 * gap - 0.003 * crack

    # ---- dirt layers
    foot = np.exp(-Zw / 0.30) * (0.75 + 0.5 * mid)
    ledge = np.zeros(shape, F)                      # dust lying under each moulding
    for z in (L.Z_FIL1[0], L.Z_FIL2[0], L.Z_FIL3[0], L.Z_FIL4[0], L.Z_PLINTH[1]):
        ledge += np.exp(-np.clip(z - Zw, 0, 9) / (0.10 + 0.5 * streak)) * (Zw < z) * 0.5
    soot = smooth(3.8, 7.4, Zw) * (0.35 + 0.3 * low)
    film = 0.30 * smooth(-0.3, 0.7, low) + 0.20 * smooth(-0.2, 0.8, mid)
    dirt = np.clip(foot + ledge * (0.5 + 0.5 * streak) + soot + film, 0, 1)
    grease = np.exp(-((Zw - 1.25) / 0.38) ** 2) * smooth(0.0, 0.7, fbm(shape, (10, 20), seed + 8, 3))

    base = base * col(0.985, 0.96, 0.915)
    base = lerp(base, lerp(base, col(0.80, 0.78, 0.72), 0.75), chipm)        # bruised pale stone
    base = lerp(base, col(0.12, 0.105, 0.09), np.clip(joint, 0, 1) * (1 - brickm))
    base = lerp(base, col(0.03, 0.03, 0.03), gap)
    base = lerp(base, col(0.10, 0.09, 0.08), crack * 0.75)
    base = base * lerp(1.0, col(0.50, 0.42, 0.33), dirt * 0.72)
    base = base * lerp(1.0, col(0.72, 0.62, 0.50), grease * 0.5)

    rough = (0.17 + radd + 0.10 * smooth(-0.3, 0.6, mid) + 0.06 * fine + 0.05 * vein
             + 0.50 * dirt - 0.07 * grease + 0.25 * chipm)
    rough = np.where(brickm > 0, 0.93, rough)
    rough = np.maximum(rough, 0.95 * joint)
    rough = np.maximum(rough, 0.9 * crack)

    # ---- runs of rust (iron cramps) and verdigris (bronze cramps)
    for (cx, cy, ln, wd, green) in stains:
        x0, x1 = int(max(0, cx - 4 * wd)), int(min(W, cx + 4 * wd))
        y0, y1 = int(cy), int(min(H, cy + ln))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(F)
        t = (yy - y0) / ln
        m = np.exp(-((xx - cx) / (wd * (0.6 + 1.6 * t))) ** 2) * (1 - t) ** 1.2
        m *= 0.55 + 0.45 * streak[y0:y1, x0:x1]
        m *= 0.75
        tint = col(0.30, 0.50, 0.40) if green else col(0.50, 0.25, 0.10)
        base[y0:y1, x0:x1] = lerp(base[y0:y1, x0:x1], base[y0:y1, x0:x1] * 0.5 + tint * 0.5, m)
        rough[y0:y1, x0:x1] += 0.35 * m

    if window:
        # ---- damp below the window: grey runs, whitish salt bloom, dark algae
        inx = smooth(L.WIN_XC - L.WIN_HALF - 0.5, L.WIN_XC - L.WIN_HALF + 0.4, Xw) * \
            smooth(L.WIN_XC + L.WIN_HALF + 0.5, L.WIN_XC + L.WIN_HALF - 0.4, Xw)
        reach = 2.9 + 1.3 * fbm(shape, (1, 14), seed + 9, 3) - 0.9 * streak
        below = (Zw < L.WIN_SILL + 0.05)
        wet = inx * below * smooth(reach - 0.5, reach + 0.6, Zw) * (0.45 + 0.55 * streak)
        bloom = inx * below * np.exp(-((Zw - reach - 0.25) / 0.22) ** 2) * smooth(-0.2, 0.5, mid)
        algae = np.zeros(shape, F)
        for xc in L.LIGHTS:
            for sgn in (-1, 1):
                xa = xc + sgn * (L.LIGHT_W / 2 - 0.03)
                run_len = 0.6 + 0.9 * abs(math.sin(xa * 7.1))
                algae += np.exp(-((Xw - xa + 0.03 * fbm(shape, (30, 2), seed + 10, 2)) / 0.035) ** 2) * below * \
                    smooth(L.WIN_SILL - run_len, L.WIN_SILL - 0.05, Zw)
        algae = np.clip(algae, 0, 1) * (0.5 + 0.5 * streak)
        base = lerp(base, base * 0.55 + col(0.25, 0.26, 0.24) * 0.45, np.clip(wet, 0, 1) * 0.85)
        base = lerp(base, col(0.80, 0.80, 0.76), np.clip(bloom, 0, 1) * 0.55)
        base = lerp(base, col(0.10, 0.13, 0.09), algae * 0.75)
        rough = rough + 0.45 * wet + 0.4 * bloom + 0.3 * algae
        # pilgrims' scratched crosses on the dado
        lines = []
        for gx, gz, sz in ((1.72, 1.02, 0.07), (7.6, 0.95, 0.05), (4.4, 1.08, 0.06)):
            cx, cy = (gx - X0) / px, (ztop - gz) / px
            k = sz / px
            lines += [[(cx, cy - k), (cx + 1, cy + 1.4 * k)], [(cx - 0.7 * k, cy - 0.3 * k), (cx + 0.7 * k, cy - 0.25 * k)]]
        graf = T.line_mask(shape, lines, 2, 0.5)
        base = lerp(base, col(0.78, 0.76, 0.70), graf * 0.6)
        height -= 0.0012 * graf
        rough += 0.3 * graf

    height += 0.0005 * fbm(shape, (20, 40), seed + 11, 3) + 0.00008 * fbm(shape, (700, 1400), seed + 12, 2)
    ao = T.ao_from_height(height, px) * lerp(1.0, 0.6, np.exp(-Zw / 0.08))
    T.save(name, base, height, px, np.clip(rough, 0.07, 1), metal=metal, ao=ao)
    T.preview(name.lower() + '_base', base, 1600)
    T.preview(name.lower() + '_rough', np.clip(rough, 0, 1), 1000)
    return base


def gen_wall():
    """Hero map of the outer wall, 14.72 m x 7.36 m at 3.6 mm per pixel."""
    base = paint_revetment('Wall', L.wall_slabs(), (2048, 4096), L.WX0, 562, True)
    px = L.WEXT / 4096
    c = int((3.2 - L.WX0) / px)
    r = int((L.WMAP_H - 1.9) / px)
    T.preview('wall_crop', base[r - 600:r + 400, c - 700:c + 700], 1400)


def gen_pier():
    """Revetment for the context piers, 7.36 m square at 3.6 mm per pixel."""
    paint_revetment('Pier', L.pier_slabs(), (2048, 2048), 0.0, 989, False)
