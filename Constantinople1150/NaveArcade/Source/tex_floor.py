"""Nave floor strip: unique map, X -12.8..12.8, Y -6..2, painted as one
2048 x 8192 strip and stored as 4096 x 4096 (-X half on top)."""
import math
import numpy as np

from texenv import L, T, F, check, normal_aniso, stack_halves, cut
from texlib import col, lerp, smooth, fbm, vnoise, blur, rng, rect_dist, edge_field, blobs


def gen_floor():
    H, W = L.FL_H, L.FL_W
    px, py = (L.FX1 - L.FX0) / W, (L.FY1 - L.FY0) / H
    shape = (H, W)
    base = np.zeros((H, W, 3), F)
    vein = np.zeros(shape, F)
    edge = np.zeros(shape, F)
    r = rng(2111)
    qc, qm = T.quarry('proc')
    QW = qc.shape[1]
    cursor, cracks = {}, []
    for s in L.floor_slabs():
        c0, c1 = round((s['x0'] - L.FX0) / px), round((s['x1'] - L.FX0) / px)
        r0, r1 = round((L.FY1 - s['y1']) / py), round((L.FY1 - s['y0']) / py)
        h, w = r1 - r0, c1 - c0
        if s['stone'] == 'proc':
            # running book-match: each slab is the mirror of its neighbour along the course
            cu = cursor.setdefault(s['course'], dict(p=int(r.integers(500, 1500)), oy=int(r.integers(0, QW - h - 1)), k=0))
            if cu['k'] % 2 == 0:
                idx = cu['p'] + np.arange(w)
                cu['p'] += w
            else:
                idx = cu['p'] - 1 - np.arange(w)
                cu['p'] -= w
            cu['k'] += 1
            idx = np.abs((idx + (QW - 1)) % (2 * (QW - 1)) - (QW - 1))
            oy = min(cu['oy'], QW - h - 1)
            c = qc[oy:oy + h][:, idx]
            m = qm[oy:oy + h][:, idx]
        else:
            c, m = cut(s['stone'], h, w, s['seed'])
        sr = rng(s['seed'])
        tint = np.array([1 + sr.normal(0, 0.012), 1.0, 1 + sr.normal(0, 0.018)], F) * s['tone']
        base[r0:r1, c0:c1] = c * tint
        vein[r0:r1, c0:c1] = m
        edge[r0:r1, c0:c1] = edge_field(h, w)
        if s['crack'] or s['stone'] == 'bigio':
            side = sr.integers(0, 2)
            x = c0 + sr.uniform(0.2, 0.8) * w if side else c0 + 1
            y = r0 + 1 if side else r0 + sr.uniform(0.2, 0.8) * h
            ang = (math.pi / 2 if side else 0) + sr.normal(0, 0.35)
            for ln in T.crack_path(sr, x, y, ang, max(h, w) * sr.uniform(0.4, 0.9), wander=0.22):
                cracks.append([(min(max(p[0], c0 + 1), c1 - 2), min(max(p[1], r0 + 1), r1 - 2)) for p in ln])
    crack = np.clip(T.line_mask(shape, cracks, 1, 0.55) * 2.2, 0, 1)

    # ragged, chipped joints
    chip = smooth(0.35, 0.8, fbm(shape, (170, 680), 21, 3)) * smooth(0.0, 0.5, fbm(shape, (30, 120), 22, 3))
    de = edge + 0.9 * fbm(shape, (600, 2400), 23, 2) - chip * 8.0
    joint = 1 - smooth(0.5, 1.7, de)
    height = -0.0035 * (1 - smooth(0.0, 5.5, de)) ** 2 - 0.006 * joint - 0.004 * crack
    del chip, edge

    rows, cols = T.grid(shape)
    X = L.FX0 + (cols + 0.5) * px
    Y = L.FY1 - (rows + 0.5) * py
    del rows, cols
    low = fbm(shape, (5, 20), 31, 4)
    mid = fbm(shape, (32, 128), 32, 4)
    # polish: the line along the colonnade and a track through each opening (layout.walk_wear, vectorised)
    line = np.exp(-((Y + 2.55 + 0.25 * np.sin(0.45 * X + 0.6)) / 0.95) ** 2)
    through = np.zeros(shape, F)
    for i, (xc, a, b) in enumerate(L.ARCHES):
        k = 0.55 if i in (0, 4) else 1.0
        fy = np.where(Y > -3.2, 1.0, np.exp(-((Y + 3.2) / 0.8) ** 2))
        through = np.maximum(through, k * np.exp(-((X - xc) / 0.80) ** 2) * fy)
    polish = np.clip(np.maximum(line, through * 0.9) * (0.8 + 0.25 * low), 0, 1)
    del line, through
    # dirt against the plinths and the piers, and along the unvisited far edge
    dirt = np.zeros(shape, F)
    contact = np.zeros(shape, F)
    hp = L.PLINTH_W / 2
    for cx in L.COL_X:
        d = rect_dist(X, Y, cx - hp, cx + hp, -hp, hp)
        dirt = np.maximum(dirt, np.exp(-d / 0.32))
        contact = np.maximum(contact, np.exp(-d / 0.07))
    for sg in (-1, 1):
        x0, x1 = (L.PIER_X, 20) if sg > 0 else (-20, -L.PIER_X)
        d = rect_dist(X, Y, x0, x1, L.PIER_NAVE_Y, 9)
        dirt = np.maximum(dirt, np.exp(-d / 0.42))
        contact = np.maximum(contact, np.exp(-d / 0.10))
    dirt = np.clip(dirt * (0.75 + 0.5 * mid) + 0.30 * smooth(0.1, 0.8, low) * (1 - polish)
                   + 0.18 * smooth(0.2, 0.9, mid) * (1 - polish), 0, 1)

    base = lerp(base, col(0.14, 0.12, 0.10) * (1 + 0.3 * mid[..., None]), np.clip(joint * (0.75 + 0.25 * dirt), 0, 1))
    base = lerp(base, col(0.09, 0.08, 0.07), crack * 0.9)
    base *= col(0.93, 0.90, 0.84)
    base *= lerp(1.0, col(0.72, 0.65, 0.55), (smooth(-0.4, 0.6, low) * 0.5 + 0.2)[..., None] * (1 - 0.6 * polish)[..., None])   # the film of centuries
    base *= lerp(1.0, col(0.50, 0.41, 0.31), dirt * 0.78)
    base = lerp(base, base * 0.93 + 0.05, (1 - polish) * 0.5)

    # scratches: short strokes, densest on the walked stone
    lines = []
    for _ in range(5200):
        x, y = r.uniform(0, W), r.uniform(0, H)
        wx, wy = L.FX0 + x * px, L.FY1 - y * py
        if r.random() > 0.25 + 0.75 * L.walk_wear(wx, wy):
            continue
        a = r.normal(0, 0.6) + (math.pi / 2 if abs(wy) < 2.5 and r.random() < 0.5 else 0)
        ln = r.uniform(15, 150)
        lines.append([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln * px / py)])
    scratch = T.line_mask(shape, lines, 1, 0.5)

    rough = (0.44 - 0.30 * polish + 0.40 * dirt + 0.07 * fbm(shape, (300, 1200), 33, 3)
             + 0.09 * smooth(-0.2, 0.6, mid) + 0.06 * vein + 0.16 * scratch)
    rough = np.maximum(rough, 0.95 * joint)
    rough = np.maximum(rough, 0.9 * crack)
    pits = smooth(0.90, 0.96, vnoise(shape, (650, 2600), 34)) * (1 - 0.7 * polish)
    height += (0.0007 * fbm(shape, (36, 144), 35, 3) + 0.00010 * fbm(shape, (700, 2800), 36, 2)
               - 0.0013 * pits - 0.0004 * scratch)
    base *= (1 - 0.15 * pits[..., None])
    del pits, scratch, vein

    # oil spots and wax under each lamp (one per opening, on the arcade axis)
    oil = np.zeros(shape, F)
    wax = np.zeros(shape, F)
    for i, (xc, a, b) in enumerate(L.ARCHES):
        lr, lc = (L.FY1 - 0.0) / py, (xc - L.FX0) / px
        sub = (slice(max(0, int(lr - 380)), min(H, int(lr + 380))), slice(int(lc - 450), int(lc + 450)))
        ss = (sub[0].stop - sub[0].start, sub[1].stop - sub[1].start)
        cen = (lr - sub[0].start, lc - sub[1].start)
        o = blobs(ss, r, cen, 0.26 / py, 8 + i, (0.05, 0.15), py)
        oil[sub] = np.maximum(oil[sub], np.clip(blur(o, 6) * (0.7 + 0.6 * mid[sub]), 0, 1))
        wx_ = np.maximum(blobs(ss, r, cen, 0.20 / py, 22, (0.004, 0.015), py),
                         blobs(ss, r, cen, 0.13 / py, 3, (0.02, 0.035), py) * smooth(-0.3, 0.3, fbm(ss, (190, 225), 37 + i, 2)))
        wax[sub] = np.maximum(wax[sub], wx_)
    base *= lerp(1.0, col(0.58, 0.50, 0.38), oil * 0.7)
    rough = lerp(rough, 0.10, oil * 0.75)
    base = lerp(base, col(0.80, 0.74, 0.56), wax * 0.92)
    rough = lerp(rough, 0.38, wax)
    height += 0.0028 * blur(wax, 0.8)

    ao = T.ao_from_height(height, py) * lerp(1.0, 0.55, contact)
    nrm = normal_aniso(height.astype(F), px, py)
    T.save('Floor', stack_halves(base), None, None, stack_halves(np.clip(rough, 0.07, 1)), ao=stack_halves(ao), normal=stack_halves(nrm))
    check('floor', base, 2400)
    check('floor_rough', rough, 2400)
    check('floor_crop', base[900:1700, 3300:4700], 1400)


if __name__ == '__main__':
    gen_floor()
