"""Column texture sets: four different verde antico shafts in one atlas,
and the carved basket capital (colour, normal, ORM and a height map that
the build script uses to displace the capital mesh)."""
import math
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

import layout as L
import texlib as T
from texlib import F, col, lerp, smooth, fbm, vnoise, blur, rng

SHAFT_H = 5.70 + L.RAISE            # metres of shaft covered by the map (collar to collar)


def gen_shafts():
    """4096 x 2048 atlas: four 1024-wide shafts, each its own block of
    breccia with its own cracks, grease band, dirt and polish."""
    H, W = 2048, 1024
    px = SHAFT_H / H
    parts = dict(base=[], height=[], rough=[], ao=[])
    spec = [(3100, (1.9, 1.0), 0.00), (5200, (1.3, 1.0), 0.02), (2200, (2.4, 1.0), -0.01), (4000, (1.0, 1.25), 0.035)]
    for i, (clasts, stretch, hue) in enumerate(spec):
        seed = 300 + 17 * i
        shape = (H, W)
        r = rng(seed)
        c, vein = T.verde_antico(shape, seed, clasts, tile=True, stretch=stretch, hue=hue)
        c = c * (0.92 + 0.06 * i if i < 2 else 1.0)
        lum = c.mean(-1)
        c = c * lerp(1.0, 0.60, smooth(0.42, 0.80, lum))[..., None]      # quieten the palest fragments
        rows, cols = T.grid(shape)
        z = (H - rows) * px                               # metres above the lower collar
        low = fbm(shape, (8, 4), seed + 1, 4, tile=True)
        mid = fbm(shape, (48, 24), seed + 2, 4, tile=True)
        lines = []
        for k in range(int(r.integers(1, 4))):
            x0 = r.uniform(0.1, 0.9) * W
            y0 = r.uniform(0, 0.5) * H
            for ln in T.crack_path(r, x0, y0, math.pi / 2, r.uniform(0.3, 0.9) * H, wander=0.10, branch=0.01):
                lines.append([(min(max(p[0], 2), W - 3), min(max(p[1], 2), H - 3)) for p in ln])
        crack = np.clip(T.line_mask(shape, lines, 1, 0.6) * 2.5, 0, 1)
        height = -0.0025 * crack - 0.0004 * vein + 0.0004 * fbm(shape, (60, 30), seed + 3, 3, tile=True)
        if i in (0, 2):
            # a small sunk cross about 1.25 m above the collar (1.8 m from the floor)
            cx, cy = W * (0.25 if i == 0 else 0.62), H - 1.22 / px
            dx, dy = (cols - cx) * px * (2 * math.pi * L.COL_R / (W * px)), (rows - cy) * px
            cr = ((np.abs(dx) < 0.012) & (np.abs(dy) < 0.075)) | ((np.abs(dy + 0.02) < 0.012) & (np.abs(dx) < 0.05))
            cr = blur(cr.astype(F), 0.7)
            height -= 0.003 * cr
            c = lerp(c, c * 0.5 + 0.22, cr * 0.8)
        else:
            cr = 0.0
        foot = np.exp(-z / 0.35) * (0.7 + 0.5 * mid)
        top = smooth(SHAFT_H - 1.6, SHAFT_H, z) * (0.6 + 0.4 * low)
        grease = np.exp(-((z - 0.75) / 0.45) ** 2) * smooth(-0.3, 0.5, low)
        dull = smooth(-0.1, 0.6, fbm(shape, (10, 5), seed + 4, 4, tile=True))   # patches that lost their polish
        dirt = np.clip(foot + 0.55 * top + 0.18 * smooth(0, 0.8, mid), 0, 1)
        c = c * lerp(1.0, col(0.55, 0.47, 0.36), dirt * 0.7)
        c = lerp(c, c * 0.8 + col(0.30, 0.32, 0.28) * 0.2, dull * 0.5)        # grey bloom
        c = c * lerp(1.0, col(0.70, 0.62, 0.50), grease * 0.45)
        c = lerp(c, col(0.05, 0.05, 0.045), crack * 0.85)
        rough = 0.10 + 0.34 * dull + 0.45 * dirt + 0.10 * vein - 0.04 * grease + 0.06 * mid + 0.3 * cr
        rough = np.maximum(rough, 0.9 * crack)
        parts['base'].append(c); parts['height'].append(height)
        parts['rough'].append(np.clip(rough, 0.07, 1))
        parts['ao'].append(T.ao_from_height(height, px) * lerp(1.0, 0.6, np.exp(-z / 0.10)))
        print('shaft', i, flush=True)
    base = np.concatenate(parts['base'], 1)
    T.save('Shafts', base, np.concatenate(parts['height'], 1), px, np.concatenate(parts['rough'], 1),
           ao=np.concatenate(parts['ao'], 1))
    T.preview('shafts', base, 1600)


CAP_W, CAP_H = 1000.0, 840.0     # drawing units (mm): one face of the capital at mid height


def finger(d, S, bx, by, a, ln, wd):
    """One pointed leaf finger, outlined by a cut groove."""
    c, s_ = math.cos(a), math.sin(a)
    pts = []
    for t, w in ((0, 0.40), (0.42, 1.0), (0.78, 0.62), (1.0, 0.0), (0.78, -0.62), (0.42, -1.0), (0, -0.40)):
        x, y = bx + c * ln * t - s_ * wd * w, by + s_ * ln * t + c * wd * w
        pts.append((x * S, (CAP_H - y) * S))
    d.polygon(pts, fill=255, outline=0, width=max(1, int(3.2 * S)))


def acanthus(d, bulge, S, x, y, ang, Lf, Wf, r):
    """A spiky acanthus leaf standing on (x, y): a midrib, four pairs of
    lobes of three fingers each, a three-fingered tip, and drilled eyes
    where the lobes part.  `bulge` gets a soft blob where the tip curls out."""
    ca, sa = math.cos(ang), math.sin(ang)
    M = lambda t: (x + ca * Lf * t, y + sa * Lf * t)
    eyes = []
    # the blade: a solid ovate body behind the fingers, so only the gaps between finger tips are drilled through
    blade = []
    for t, w in ((0.0, 0.30), (0.12, 0.62), (0.35, 0.66), (0.6, 0.50), (0.82, 0.26), (0.97, 0.0)):
        blade.append((t, w))
    pts = [(M(t)[0] - sa * Wf * w, M(t)[1] + ca * Wf * w) for t, w in blade] + [(M(t)[0] + sa * Wf * w, M(t)[1] - ca * Wf * w) for t, w in blade[::-1]]
    d.polygon([(px_ * S, (CAP_H - py_) * S) for px_, py_ in pts], fill=255)
    for t in (0.74, 0.54, 0.32, 0.10):                       # upper lobes first, lower ones overlap them
        for side in (-1, 1):
            bx, by = M(t)
            la = ang + side * (1.12 - 0.50 * t) + r.normal(0, 0.05)
            ln = Wf * (1.05 - 0.50 * t) * r.uniform(0.92, 1.08)
            for off, k in ((0.50, 0.74), (-0.46, 0.80), (0.0, 1.0)):
                finger(d, S, bx, by, la + side * off, ln * k, ln * 0.235)
            eyes.append((bx + math.cos(la - side * 0.72) * ln * 0.46, by + math.sin(la - side * 0.72) * ln * 0.50, ln * 0.062))
    bx, by = M(0.76)
    for off, k in ((0.42, 0.8), (-0.42, 0.8), (0.0, 1.0)):
        finger(d, S, bx, by, ang + off, Lf * 0.27 * k, Wf * 0.20)
    # midrib: a raised stalk with a cut line down it
    w0 = Wf * 0.10
    p = [(x - sa * w0, y + ca * w0), M(0.80), (x + sa * w0, y - ca * w0)]
    d.polygon([(px_ * S, (CAP_H - py_) * S) for px_, py_ in p], fill=255, outline=0, width=max(1, int(2.5 * S)))
    d.line([(x * S, (CAP_H - y) * S), (M(0.7)[0] * S, (CAP_H - M(0.7)[1]) * S)], fill=90, width=max(1, int(2.0 * S)))
    for ex, ey, er in eyes:
        d.ellipse([(ex - er) * S, (CAP_H - ey - er) * S, (ex + er) * S, (CAP_H - ey + er) * S], fill=0)
    tx, ty = M(0.80)
    rr = Wf * 0.62
    bulge.ellipse([(tx - rr) * S, (CAP_H - ty - rr * 0.8) * S, (tx + rr) * S, (CAP_H - ty + rr * 0.8) * S], fill=255)


def gen_capital():
    """2048 x 1024 map wrapped once round the capital, four faces from
    corner to corner.  Each face: a beaded necking; a lower row of four
    upright acanthus leaves; an upper row with tall leaves at the corners
    under the volutes and two leaves flanking a monogram medallion; a
    palmette; a channelled band joining Ionic volutes; a plain abacus.
    The ground between the leaves is drilled away to a dark hollow."""
    S = 1.5
    r = rng(4040)
    Wc = int(4 * CAP_W * S)
    im = Image.new('L', (Wc, int(CAP_H * S)), 0)
    bl = Image.new('L', (Wc, int(CAP_H * S)), 0)
    d, b = ImageDraw.Draw(im), ImageDraw.Draw(bl)

    leaves = []

    def leafw(x, *a):
        leaves.append((x,) + tuple(a))
        for xx in (x, x - 4 * CAP_W, x + 4 * CAP_W):         # wrap round the capital
            if -300 < xx < 4 * CAP_W + 300:
                st = r.bit_generator.state
                acanthus(d, b, S, xx, *a, r)
                last = r.bit_generator.state
                r.bit_generator.state = st
        r.bit_generator.state = last
    j = lambda s_: r.normal(0, s_)
    for f in range(4):
        xc = (f + 0.5) * CAP_W
        # upper row: corner leaf (shared with the next face), two flanking leaves, palmette
        leafw(f * CAP_W + j(6), 250 + j(8), math.pi / 2 + j(0.03), 440, 158)
        for sg in (-1, 1):
            leafw(xc + sg * 262 + j(8), 285 + j(8), math.pi / 2 - sg * 0.10 + j(0.04), 350, 132)
        leafw(xc + j(4), 574, math.pi / 2 + j(0.03), 122, 78)
        for sg in (-1, 1):                                  # small leaves filling in beside the medallion
            leafw(xc + sg * 128 + j(5), 300 + j(6), math.pi / 2 + sg * 0.30, 150, 62)
        # lower row, in front; drawn wider because the bowl is narrower at its foot
        for k in (-375, -125, 125, 375):
            leafw(xc + k + j(10), 52, math.pi / 2 + j(0.05), 310 * r.uniform(0.94, 1.06), 152)
    H, W = 1024, 2048
    mask = np.asarray(im.resize((W, H), Image.LANCZOS), F) / 255
    bulge = np.asarray(bl.resize((W, H), Image.BILINEAR), F) / 255
    rows, cols = T.grid((H, W))
    ym = (1 - (rows + 0.5) / H) * CAP_H                   # mm up the capital
    xf = np.mod((cols + 0.5) / W * 4, 1.0) * CAP_W - CAP_W / 2   # mm from the face centre
    xcn = CAP_W / 2 - np.abs(xf)                          # mm from the nearest corner
    pxx, pxy = 4 * CAP_W / W, CAP_H / H                   # mm per pixel
    lace = (ym > 58) & (ym < 692)
    mask = np.where(lace, mask, 0)
    edt = ndi.distance_transform_edt(mask > 0.5, sampling=(pxy, pxx))
    hl = np.clip(edt / 5.5, 0, 1) ** 0.6 * np.clip(mask * 1.3, 0, 1)      # rounded fingers
    bulge = np.stack([blur(np.roll(bulge, k, 1), (26 / pxy, 26 / pxx)) for k in (0,)], 0)[0]
    # third pass: the ground is drilled 45 mm back (was 30) so the lace stands against deep shadow
    GROUND = 0.045
    # a few leaf tips have been knocked off over the centuries: where one is
    # gone the curl-over is missing and a pale rough scar is left on the ground
    rb = rng(4047)
    xabs = (cols + 0.5) * pxx
    nz = fbm((H, W), (40, 80), 4048, 3, tile=True)
    tall = [lf for lf in leaves if lf[3] > 250]
    brk = np.zeros((H, W), F)
    for i in rb.choice(len(tall), 6, replace=False):
        lx, ly, la, Lf, Wf = tall[int(i)]
        t0 = rb.uniform(0.66, 0.80)
        cxm, cym = lx + math.cos(la) * Lf * (t0 + 0.17), ly + math.sin(la) * Lf * (t0 + 0.17)
        dxm = np.mod(xabs - cxm + 2 * CAP_W, 4 * CAP_W) - 2 * CAP_W
        dd_ = np.hypot(dxm / (Wf * rb.uniform(0.55, 0.8)), (ym - cym) / (Lf * 0.19)) + 0.22 * nz
        brk = np.maximum(brk, smooth(1.0, 0.90, dd_))
    brk = brk * lace
    hl = hl * (1 - brk)
    bulge = bulge * (1 - brk)
    height = np.where(lace, -GROUND + GROUND * hl + 0.013 * bulge * smooth(0.0, 0.5, hl), 0.0).astype(F)
    # the scar: a fairly flat fracture face, lower than the leaf, with a shallow shell-shaped dish
    height = lerp(height, -GROUND + 0.016 + 0.004 * nz - 0.004 * brk + 0.0012 * fbm((H, W), (160, 320), 4049, 2, tile=True), brk).astype(F)
    solid = np.maximum(hl, 0.72 * brk)
    # monogram medallion: a raised disc with a rim and a cruciform monogram
    my, mr = 468.0, 104.0
    dx, dy = xf, ym - my
    dd = np.hypot(dx, dy)
    disc = dd < mr
    rim = disc & (dd > mr * 0.83)
    arm = ((np.abs(dx) < 7) & (np.abs(dy) < mr * 0.60)) | ((np.abs(dy) < 7) & (np.abs(dx) < mr * 0.60))
    for ex, ey in ((0, -1), (0, 1), (-1, 0), (1, 0)):                 # letter-like terminals
        tx, ty = ex * mr * 0.60, ey * mr * 0.60
        arm |= (np.abs(dx - tx) < (22 if ex == 0 else 7)) & (np.abs(dy - ty) < (7 if ex == 0 else 22))
    arm |= (np.abs(np.hypot(dx - mr * 0.60, dy) - 16) < 5) | ((np.abs(dx + mr * 0.34) < 5) & (np.abs(dy - mr * 0.3) < 18))
    arm = blur((arm & disc).astype(F), 0.8) > 0.4
    hb = np.where(rim | arm, 0.007, -0.002)
    height = np.where(disc, 0.004 + hb, height)
    solid = np.where(disc, np.where(rim | arm, 1.0, 0.62), solid)
    # necking: bead and reel on a roll
    neck = ym <= 58
    per = np.mod(xf + CAP_W / 2, 62.5) / 62.5
    bead = np.where(per < 0.62, np.clip(np.sin(np.clip(per / 0.62, 0, 1) * math.pi), 0, 1) ** 0.5,
                    0.75 * np.abs(np.sin((per - 0.62) / 0.38 * 2 * math.pi)) ** 0.6)
    hn = 0.014 * np.clip(np.sin(np.clip(ym / 58, 0, 1) * math.pi), 0, 1) ** 0.8 * (0.30 + 0.70 * bead)
    height = np.where(neck, hn, height)
    solid = np.where(neck, 0.45 + 0.55 * bead, solid)
    # volute band and abacus
    up = ym >= 692
    t = (ym - 692) / 100
    chan = 0.006 + 0.007 * (smooth(0.0, 0.10, t) * (1 - smooth(0.16, 0.24, t)) + smooth(0.76, 0.84, t) * (1 - smooth(0.92, 1.0, t)))
    hu = np.where(ym < 792, chan, 0.011 - 0.006 * (np.abs(ym - 812) < 4))
    vy, vr = 740.0, 92.0
    ddx, ddy = xcn, ym - vy
    rr = np.hypot(ddx, ddy)
    sx = np.where(xf > 0, xf - CAP_W / 2, xf + CAP_W / 2)        # signed distance from the corner
    th = np.arctan2(ddy, sx)
    turn = rr / (vr * 0.30) - th / (2 * math.pi)
    fil = np.abs(np.mod(turn, 1.0) - 0.5) * 2                    # 0 in the channel, 1 on the fillet
    # the scrolls are real geometry in the third pass (build_bay.volute); the map keeps only a shallow relief
    vol = 0.006 + 0.004 * smooth(0.25, 0.60, fil) + 0.002 * smooth(vr, 0, rr)
    vol = np.where(rr < vr * 0.16, 0.011, vol)                  # the eye
    inv = rr < vr
    hu = np.where(inv, vol, hu)
    height = np.where(up, hu, height)
    solid = np.where(up, np.where(inv, 0.35 + 0.65 * smooth(0.2, 0.6, fil), np.clip(hu / 0.012, 0.5, 1)), solid)
    solid = np.where(up & inv & (rr < vr * 0.16), 1.0, solid)

    shape = height.shape
    marble, band = T.white_marble(shape, 77)
    low = fbm(shape, (6, 12), 4041, 4, tile=True)
    mid = fbm(shape, (30, 60), 4044, 3, tile=True)
    fine = fbm(shape, (120, 240), 4042, 3, tile=True)
    hol = 1 - np.clip(solid, 0, 1)                       # 1 in the drilled hollows
    cav = np.clip(blur(hol, (5.0, 2.2)) * 1.25, 0, 1)
    # chisel wear: knocked finger tips and softened arrises
    worn = smooth(0.35, 0.8, mid) * smooth(0.2, 0.9, hl) * lace
    height = height - 0.004 * worn
    c = marble * col(0.97, 0.94, 0.87)
    c = c * lerp(1.0, col(0.60, 0.52, 0.41), np.clip(cav * 0.75 + 0.30 * smooth(-0.2, 0.7, low), 0, 1)[..., None])
    c = c * lerp(1.0, col(0.72, 0.68, 0.62), smooth(520, 840, ym) * (0.5 + 0.4 * low))   # lamp soot settles high
    c = lerp(c, col(0.13, 0.105, 0.085), smooth(0.40, 0.85, hol)[..., None])
    # dust and old lime wash lie on the floor of each hollow (the lower edge, where a ledge of stone is below)
    ledge = hol * np.clip(blur(np.roll(np.clip(solid, 0, 1), -7, 0), (3.0, 1.5)) * 1.4 - 0.25, 0, 1) * lace
    dust = np.clip(ledge * (0.6 + 0.6 * smooth(-0.3, 0.5, mid)), 0, 1)
    dust = dust * smooth(0.55, 0.95, ledge)                 # a thin drift against the ledge, not a filled hollow
    c = lerp(c, col(0.24, 0.205, 0.165) * (1 + 0.25 * fine + 0.2 * mid)[..., None], dust[..., None] * 0.55)
    # grime gathers unevenly: some hollows are sooty black, some brown
    c = c * lerp(1.0, col(0.80, 0.70, 0.58), (smooth(0.0, 0.6, low) * smooth(0.2, 0.7, cav))[..., None] * 0.6)
    # scars of the broken tips: paler, rough, a little yellow
    c = lerp(c, col(0.50, 0.44, 0.36) * (1 + 0.10 * fine + 0.10 * nz - 0.25 * smooth(0.2, 0.9, cav))[..., None], (brk * 0.85)[..., None])
    # traces of gilding survive low on the leaf flanks, and blue in a few hollows
    gold = (vnoise(shape, (340, 680), 4043, True) > 0.84) & (cav > 0.30) & (hol < 0.5) & (low > -0.1) & (brk < 0.3)
    c = np.where(gold[..., None], col(0.84, 0.64, 0.27), c)
    blue = (vnoise(shape, (200, 400), 4045, True) > 0.90) & (hol > 0.8) & (low < -0.25)
    c = np.where(blue[..., None], col(0.10, 0.16, 0.30), c)
    rough = 0.40 + 0.14 * fine + 0.35 * cav + 0.5 * smooth(0.35, 0.8, hol)
    rough = np.where(gold, 0.35, rough)
    rough = lerp(rough, 0.85, brk)
    height = (height + 0.0005 * fine).astype(F)
    ao = np.clip(1 - 0.85 * smooth(0.2, 0.9, cav), 0.12, 1)
    # the mesh carries the broad forms; the normal map carries what the mesh cannot
    # the blur matches what a 288 x 92 mesh can follow without sawteeth (about 14 x 9 mm quads)
    broad = ndi.gaussian_filter(height, (4.5 / pxy, 7.5 / pxx), mode=('nearest', 'wrap'))
    det = np.pad(height - 0.75 * broad, ((0, 0), (2, 2)), mode='wrap')
    gx = ndi.sobel(det, axis=1, mode='nearest')[:, 2:-2] / (8 * pxx * 0.001)
    gy = ndi.sobel(det, axis=0, mode='nearest')[:, 2:-2] / (8 * pxy * 0.001)
    n = np.stack([-gx * 0.55, gy * 0.55, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    T.save('Capital', c, None, None, np.clip(rough, 0.1, 1), metal=gold.astype(F), ao=ao, normal=n * 0.5 + 0.5)
    # height for the mesh displacement, 8-bit, range in layout.CAP_H_LO / CAP_H_RANGE
    hm = np.clip((broad - L.CAP_H_LO) / L.CAP_H_RANGE, 0, 1)
    Image.fromarray((hm * 255 + 0.5).astype(np.uint8)).save(os.path.join(T.TEX_DIR, 'Capital_Height.png'))
    true = lambda a: np.stack([T.resize(a[:, 256:1280, k], (672, 1600)) for k in range(3)], -1)
    T.preview('capital', true(c), 1600)
    T.preview('capital_h', true(np.repeat(np.clip((height - L.CAP_H_LO) / L.CAP_H_RANGE, 0, 1)[..., None], 3, 2)), 1600)
