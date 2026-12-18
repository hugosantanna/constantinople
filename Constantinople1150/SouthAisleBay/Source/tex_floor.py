"""Floor texture set of the south aisle bay."""
import math
import numpy as np
from scipy import ndimage as ndi

import layout as L
import texlib as T
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng, rect_dist, edge_field, blobs


# =================================================================== floor
def gen_floor():
    """Unique 4096 map of the Proconnesian pavement: individual slabs cut
    from a quarry block and book-matched end to end, a verde antico band,
    a polished dished walking line, dirty edges, cracks, repairs, wax."""
    N = 4096
    px = L.EXT / N
    shape = (N, N)
    base = np.zeros((N, N, 3), F)
    vein = np.zeros(shape, F)
    edge = np.zeros(shape, F)
    r = rng(11)
    qc, qm = T.quarry('proc')
    W = qc.shape[1]
    cursor, cracks = {}, []
    for s in L.floor_slabs():
        c0, c1 = round((s['x0'] - L.FX0) / px), round((s['x1'] - L.FX0) / px)
        r0, r1 = round((L.FY1 - s['y1']) / px), round((L.FY1 - s['y0']) / px)
        h, w = r1 - r0, c1 - c0
        if s['stone'] == 'proc':
            # running book-match: each slab is the mirror of its neighbour
            cu = cursor.setdefault(s['course'], dict(p=int(r.integers(500, 1500)),
                                                     oy=int(r.integers(0, W - h - 1)), k=0))
            if cu['k'] % 2 == 0:
                idx = cu['p'] + np.arange(w)
                cu['p'] += w
            else:
                idx = cu['p'] - 1 - np.arange(w)
                cu['p'] -= w
            cu['k'] += 1
            idx = np.abs((idx + (W - 1)) % (2 * (W - 1)) - (W - 1))
            c = qc[cu['oy']:cu['oy'] + h][:, idx]
            m = qm[cu['oy']:cu['oy'] + h][:, idx]
        else:
            c, m = T.cut(s['stone'], h, w, s['seed'], vertical=(s['stone'] == 'verde'))
        sr = rng(s['seed'])
        tint = np.array([1 + sr.normal(0, 0.012), 1.0, 1 + sr.normal(0, 0.018)], F) * s['tone']
        base[r0:r1, c0:c1] = c * tint
        vein[r0:r1, c0:c1] = m
        edge[r0:r1, c0:c1] = edge_field(h, w)
        if s['crack'] or s['stone'] == 'bosporus':
            side = sr.integers(0, 2)
            x = c0 + sr.uniform(0.2, 0.8) * w if side else c0 + 1
            y = r0 + 1 if side else r0 + sr.uniform(0.2, 0.8) * h
            ang = (math.pi / 2 if side else 0) + sr.normal(0, 0.35)
            for ln in T.crack_path(sr, x, y, ang, max(h, w) * sr.uniform(0.5, 1.1), wander=0.22):
                cracks.append([(min(max(p[0], c0 + 1), c1 - 2), min(max(p[1], r0 + 1), r1 - 2)) for p in ln])
    crack = T.line_mask(shape, cracks, 1, 0.55)
    crack = np.clip(crack * 2.2, 0, 1)

    # ragged, chipped joints
    chip = smooth(0.35, 0.8, fbm(shape, 170, 21, 3)) * smooth(0.0, 0.5, fbm(shape, 30, 22, 3))
    de = edge + 0.9 * fbm(shape, 600, 23, 2) - chip * 8.0
    joint = 1 - smooth(0.5, 1.7, de)
    height = -0.0035 * (1 - smooth(0.0, 5.5, de)) ** 2 - 0.006 * joint - 0.004 * crack

    # world-space wear fields
    rows, cols = T.grid(shape)
    X = L.FX0 + (cols + 0.5) * px
    Y = L.FY1 - (rows + 0.5) * px
    del rows, cols
    low = fbm(shape, 7, 31, 4)
    mid = fbm(shape, 40, 32, 4)
    yc = 5.1 + 0.55 * np.sin(0.5 * X + 0.8)
    polish = np.exp(-((Y - yc) / 1.45) ** 2) * (0.8 + 0.25 * low)
    polish = np.maximum(polish, 0.55 * np.exp(-((Y + 1.5) / 0.8) ** 2) * (0.8 + 0.3 * low))
    polish = np.clip(polish, 0, 1)
    dirt = np.exp(-(L.WALL_Y - Y) / 0.40)
    contact = np.exp(-(L.WALL_Y - Y) / 0.10)
    # the wall piers and the stretches of window wall between them
    for x0, x1, yw, kind in L.WALL_SEGMENTS:
        d = rect_dist(X, Y, x0, x1, yw, 30)
        dirt = np.maximum(dirt, np.exp(-d / 0.40))
        contact = np.maximum(contact, np.exp(-d / 0.10))
    for row in (0.0, L.BAY_W):
        d = rect_dist(X, Y, L.PIER_X - L.RESPOND, 20, row - L.ABACUS / 2, row + L.ABACUS / 2)
        dirt = np.maximum(dirt, np.exp(-d / 0.30))
        contact = np.maximum(contact, np.exp(-d / 0.08))
    for cx, cy in L.COLUMNS:
        d = rect_dist(X, Y, cx - 0.66, cx + 0.66, cy - 0.66, cy + 0.66)
        dirt = np.maximum(dirt, np.exp(-d / 0.30))
        contact = np.maximum(contact, np.exp(-d / 0.07))
    for y0, y1 in L.PIER_MASSES:
        d = rect_dist(X, Y, L.PIER_X, 20, y0, y1)
        dirt = np.maximum(dirt, np.exp(-d / 0.40))
        contact = np.maximum(contact, np.exp(-d / 0.10))
    del X, Y
    dirt = np.clip(dirt * (0.75 + 0.5 * mid) + 0.30 * smooth(0.1, 0.8, low) * (1 - polish)
                   + 0.18 * smooth(0.2, 0.9, mid) * (1 - polish), 0, 1)

    base = lerp(base, col(0.14, 0.12, 0.10) * (1 + 0.3 * mid[..., None]), np.clip(joint * (0.75 + 0.25 * dirt), 0, 1))
    base = lerp(base, col(0.09, 0.08, 0.07), crack * 0.9)
    base = base * col(0.985, 0.965, 0.92)
    base = base * lerp(1.0, col(0.50, 0.41, 0.31), dirt * 0.78)
    # pale scuffed film where the stone is matt, glossy clean stone on the path
    base = lerp(base, base * 0.93 + 0.05, (1 - polish) * 0.5)

    # scratches: thousands of short random strokes, densest on the path
    lines = []
    for _ in range(2600):
        x, y = r.uniform(0, N), r.normal(N * (L.FY1 - 5.1) / L.EXT, N * 0.16)
        a = r.normal(0, 0.5)
        ln = r.uniform(15, 140)
        lines.append([(x, y), (x + math.cos(a) * ln, y + math.sin(a) * ln)])
    scratch = T.line_mask(shape, lines, 1, 0.5)

    rough = (0.44 - 0.30 * polish + 0.40 * dirt + 0.07 * fbm(shape, 300, 33, 3)
             + 0.09 * smooth(-0.2, 0.6, mid) + 0.06 * vein + 0.16 * scratch)
    rough = np.maximum(rough, 0.95 * joint)
    rough = np.maximum(rough, 0.9 * crack)
    pits = smooth(0.90, 0.96, vnoise(shape, 1300, 34)) * (1 - 0.7 * polish)
    height += (0.0007 * fbm(shape, 36, 35, 3) + 0.00010 * fbm(shape, 1500, 36, 2)
               - 0.0013 * pits - 0.0004 * scratch)
    base = base * (1 - 0.15 * pits[..., None])

    # oil stains and wax drips under the lamp
    lr, lc = (L.FY1 - L.LAMP[1]) / px, (L.LAMP[0] - L.FX0) / px
    oil = blobs(shape, r, (lr, lc), 0.30 / px, 9, (0.05, 0.16), px)
    oil = np.clip(blur(oil, 6) * (0.7 + 0.6 * mid), 0, 1)
    base = base * lerp(1.0, col(0.58, 0.50, 0.38), oil * 0.7)
    rough = lerp(rough, 0.10, oil * 0.75)
    wax = np.maximum(blobs(shape, r, (lr, lc), 0.24 / px, 26, (0.004, 0.016), px),
                     blobs(shape, r, (lr, lc), 0.16 / px, 4, (0.02, 0.04), px)
                     * smooth(-0.3, 0.3, fbm(shape, 500, 37, 2)))
    base = lerp(base, col(0.80, 0.74, 0.56), wax * 0.92)
    rough = lerp(rough, 0.38, wax)
    height += 0.0028 * blur(wax, 0.8)

    ao = T.ao_from_height(height, px) * lerp(1.0, 0.55, contact)
    T.save('Floor', base, height, px, np.clip(rough, 0.07, 1), ao=ao)
    T.preview('floor_base', base)
    T.preview('floor_rough', rough)
    T.preview('floor_crop', base[1500:2300, 1700:2700], 1000)
