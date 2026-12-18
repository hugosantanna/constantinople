"""Shafts atlas: four different verde antico monoliths, each 1024 x 2048,
covering Z 1.05 .. 9.31 m.  u runs round the shaft from +X anticlockwise
seen from above, so the nave side (-Y) is at u = 0.75 of each quarter."""
import math
import numpy as np

from texenv import L, T, F, check, normal_aniso
from texlib import col, lerp, smooth, fbm, vnoise, blur, rng


def gen_shafts():
    H, W = 2048, 1024
    pz = (L.SH_Z1 - L.SH_Z0) / H
    parts = dict(base=[], nrm=[], rough=[], ao=[], metal=[])
    spec = [(4300, (1.0, 1.26), 0.00, 1.00), (6800, (1.0, 1.0), 0.018, 0.94), (3000, (1.25, 1.26), -0.012, 1.04), (5400, (0.9, 1.5), 0.03, 0.98)]
    for i, (clasts, stretch, hue, tone) in enumerate(spec):
        seed = 1300 + 23 * i
        shape = (H, W)
        px = 2 * math.pi * L.shaft_r(4.0, i) / W
        r = rng(seed)
        c, vein = T.verde_antico(shape, seed, clasts, tile=True, stretch=stretch, hue=hue)
        c = c * tone
        lum = c.mean(-1)
        c = c * lerp(1.0, 0.62, smooth(0.42, 0.80, lum))[..., None]          # quieten the palest fragments
        rows, cols = T.grid(shape)
        z = L.SH_Z1 - (rows + 0.5) * pz                                      # metres above the floor
        u = (cols + 0.5) / W
        low = fbm(shape, (8, 4), seed + 1, 4, tile=True)
        mid = fbm(shape, (48, 24), seed + 2, 4, tile=True)
        fine = fbm(shape, (400, 200), seed + 5, 2, tile=True)
        lines = []
        ncr = int(r.integers(1, 4)) + (2 if i == L.BANDED_COLUMN else 0)
        for k in range(ncr):
            x0 = r.uniform(0.1, 0.9) * W
            y0 = r.uniform(0.05, 0.55) * H
            ln = r.uniform(0.25, 0.7) * H
            if i == L.BANDED_COLUMN and k == 0:
                # the long fracture that the later band clamps: runs through BAND_Z on the nave side
                x0, y0, ln = 0.70 * W, (L.SH_Z1 - 7.3) / pz, 3.4 / pz
            for pl in T.crack_path(r, x0, y0, math.pi / 2, ln, wander=0.10, branch=0.012):
                lines.append([(min(max(p[0], 2), W - 3), min(max(p[1], 2), H - 3)) for p in pl])
        crack = np.clip(T.line_mask(shape, lines, 1, 0.6) * 2.5, 0, 1)
        height = -0.0028 * crack - 0.0004 * vein + 0.0004 * fbm(shape, (60, 30), seed + 3, 3, tile=True)
        mend = np.zeros(shape, F)
        if i == 1:
            # an old oblique fracture right round the shaft, run with lead (KNOWN: 'mended fractures')
            zc = 6.85 + 0.16 * np.sin(2 * math.pi * u + 0.7) + 0.035 * np.sin(6 * math.pi * u + 2.0) + 0.02 * fbm(shape, (2, 24), seed + 8, 3, tile=True)
            d = np.abs(z - zc)
            mend = smooth(0.011, 0.004, d) * (0.6 + 0.4 * smooth(-0.3, 0.2, fbm(shape, (3, 40), seed + 9, 2, tile=True)))
            c = lerp(c, col(0.30, 0.31, 0.32) * (1 + 0.25 * fine)[..., None], mend * 0.85)
            height += 0.0012 * mend - 0.002 * smooth(0.02, 0.011, d) * (1 - mend)
        cr = np.zeros(shape, F)
        if i in L.CROSS_COLUMNS:
            # small sunk cross about 1.8 m above the floor, on the nave side
            cx, cz = (0.75 + (0.03 if i == 0 else -0.05)), 1.80
            dx, dz = (u - cx) * W * px, z - cz
            cr = ((np.abs(dx) < 0.013) & (np.abs(dz) < 0.078)) | ((np.abs(dz - 0.022) < 0.013) & (np.abs(dx) < 0.050))
            cr = blur(cr.astype(F), 0.75)
            height -= 0.0035 * cr
            c = lerp(c, c * 0.5 + 0.20, cr * 0.8)
        zs = z - L.SHAFT_Z0                                                   # above the lower collar
        foot = np.exp(-np.clip(zs, 0, None) / 0.40) * (0.7 + 0.5 * mid)
        top = smooth(6.6, 9.2, z) * (0.45 + 0.35 * low)                        # lamp soot settles high
        under = np.exp(-np.clip(L.COLLAR_HI[0] - z, 0, None) / 0.12)          # dust under the upper collar
        grease = np.exp(-((z - 1.55) / 0.42) ** 2) * smooth(-0.3, 0.5, low) * (0.55 + 0.45 * np.cos(2 * math.pi * (u - 0.75))) ** 0.5
        dull = smooth(-0.1, 0.6, fbm(shape, (10, 5), seed + 4, 4, tile=True))  # patches that lost their polish
        dull = np.clip(dull + 0.5 * smooth(3.4, 1.4, z), 0, 1)               # the lower two metres are rubbed dull
        dirt = np.clip(foot + 0.55 * top + 0.5 * under + 0.18 * smooth(0, 0.8, mid), 0, 1)
        # runs of verdigris below the upper collar and the later band
        streak = smooth(0.1, 0.8, fbm(shape, (2, 160), seed + 6, 3, tile=True))
        run = np.exp(-np.clip(L.COLLAR_HI[0] - z, 0, None) / (0.25 + 0.9 * streak)) * streak * (z < L.COLLAR_HI[0])
        if i == L.BANDED_COLUMN:
            run = np.maximum(run, np.exp(-np.clip(L.BAND_Z - z, 0, None) / (0.2 + 0.7 * streak)) * streak * (z < L.BAND_Z))
        c = c * lerp(1.0, col(0.62, 0.80, 0.70), np.clip(run, 0, 1) * 0.55)
        c = c * lerp(1.0, col(0.55, 0.47, 0.36), dirt * 0.7)
        c = lerp(c, c * 0.86 + col(0.20, 0.215, 0.19) * 0.14, dull * 0.42)     # grey bloom
        c = c * lerp(1.0, col(0.70, 0.62, 0.50), grease * 0.45)
        c = lerp(c, col(0.05, 0.05, 0.045), crack * 0.85)
        rough = 0.10 + 0.34 * dull + 0.45 * dirt + 0.10 * vein - 0.05 * grease + 0.06 * mid + 0.04 * fine + 0.3 * cr + 0.3 * run
        rough = np.maximum(rough, 0.9 * crack)
        rough = np.where(mend > 0.3, 0.55, rough)
        # pits where small clasts dropped out, mostly low down
        pit = smooth(0.93, 0.97, vnoise(shape, (H // 3, W // 3), seed + 7, True)) * smooth(0.0, 0.6, mid)
        height -= 0.0012 * pit
        c = c * (1 - 0.25 * pit[..., None])
        height = height + 0.00012 * fine
        parts['base'].append(c)
        parts['nrm'].append(normal_aniso(height.astype(F), px, pz, 1.0, wrap_x=True))
        parts['rough'].append(np.clip(rough, 0.07, 1))
        parts['ao'].append(T.ao_from_height(height, pz) * lerp(1.0, 0.6, np.exp(-np.clip(zs, 0, None) / 0.10)) * lerp(1.0, 0.7, under))
        parts['metal'].append(mend * 0.6)
        print('shaft', i, flush=True)
    base = np.concatenate(parts['base'], 1)
    T.save('Shafts', base, None, None, np.concatenate(parts['rough'], 1), metal=np.concatenate(parts['metal'], 1),
           ao=np.concatenate(parts['ao'], 1), normal=np.concatenate(parts['nrm'], 1))
    check('shafts', base, 2000)
    check('shafts_crop', base[1500:2048, 0:1024], 1024)


if __name__ == '__main__':
    gen_shafts()
