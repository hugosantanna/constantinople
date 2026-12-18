"""Great-order capital of the nave arcade: Capital (4096 x 1024, one wrap
round the capital, four faces of 1024) with a height map for the mesh, and
Volute (1024 x 1024: scroll face and leaf-covered bolster).

Each face is drawn in true millimetres on its own canvas (x from the face
centre, y up from the foot, 1200 high) and then warped row by row into the
map, because a face is 0.77 m wide at the foot of the bowl, 1.17 m at its
top and 1.73 m on the abacus (layout.cap_face_width).

Face 0 looks to the nave, 1 along the arcade to +X, 2 to the aisle, 3 to -X.
Scheme (research section 4): a low ring of leaf tips at the foot; on each
face two tall fronds that rise from the middle of the foot and open like
wings toward the corner volutes; fronds up the corners; a monogram
medallion on the nave and aisle faces with a spray beneath it; a cable
moulding; an abacus frieze of small upright leaves.  The ground between
the fingers is cut 45 mm back.  The drawing is procedural and was not
traced from a photograph.
"""
import math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

from texenv import L, T, F, check, save_gray
from texlib import col, lerp, smooth, fbm, vnoise, blur, rng

SS = 2.0                       # canvas pixels per millimetre
CW, CH = 1900.0, 1200.0        # canvas size in millimetres
GROUND = 0.045                 # depth of the drilled ground, metres
Y_RING = 62.0                  # top of the foot ring
Y_BOWL = CH * L.CAP_V_BOWL     # 960: top of the bowl
Y_LACE = 922.0                 # the fronds stop here; a cable moulding closes the bowl
Y_ABACUS = CH * L.CAP_V_ABACUS  # 1000
Y_FILLET = 1146.0
MED_Y, MED_R = 640.0, 125.0


def XY(p):
    return ((p[0] + CW / 2) * SS, (CH - p[1]) * SS)


def finger(d, bx, by, a, ln, wd, g=255):
    """One pointed, slightly hooked leaf finger outlined by a cut groove."""
    c, s_ = math.cos(a), math.sin(a)
    pts = []
    for t, w in ((0, 0.42), (0.36, 1.0), (0.72, 0.60), (1.0, 0.0), (0.74, -0.52), (0.38, -0.95), (0, -0.42)):
        pts.append(XY((bx + c * ln * t - s_ * wd * w, by + s_ * ln * t + c * wd * w)))
    d.polygon(pts, fill=g, outline=0, width=max(1, int(2.6 * SS)))


def frond(d, bl, path, wmax, pairs, r, prof=None, mid=True, eye=True, fing=0.185):
    """A spiky acanthus frond along path(t) -> (x, y), t 0..1.  wmax is the
    length of the longest lobe.  Lobes are drawn tip first so that each
    overlaps the one above it; the gaps between finger tips stay black."""
    prof = prof or ((0.0, 0.62), (0.22, 1.0), (0.5, 0.86), (0.78, 0.55), (1.0, 0.25))

    def wid(t):
        for (t0, w0), (t1, w1) in zip(prof[:-1], prof[1:]):
            if t <= t1:
                return wmax * (w0 + (w1 - w0) * (t - t0) / (t1 - t0))
        return wmax * prof[-1][1]

    def tan(t):
        a, b = path(max(0, t - 0.01)), path(min(1, t + 0.01))
        return math.atan2(b[1] - a[1], b[0] - a[0])
    # solid blade behind the fingers
    left, right = [], []
    for k in range(21):
        t = k / 20 * 0.93
        x, y = path(t)
        a = tan(t)
        w = wid(t) * 0.24
        left.append((x - math.sin(a) * w, y + math.cos(a) * w))
        right.append((x + math.sin(a) * w, y - math.cos(a) * w))
    d.polygon([XY(p) for p in left + right[::-1]], fill=255)
    eyes = []
    ts = [0.05 + 0.80 * k / (pairs - 1) for k in range(pairs)]
    for t in ts[::-1]:
        x, y = path(t)
        a = tan(t)
        jl = [(r.normal(0, 0.05), r.uniform(0.92, 1.08)) for _ in range(2)]
        for side, (ja, js) in zip((1, -1), jl):
            la = a + side * (1.08 - 0.42 * t) + ja
            ln = wid(t) * js
            for off, k in ((0.78, 0.60), (-0.62, 0.64), (0.34, 0.86), (-0.20, 0.92), (0.06, 1.0)):
                finger(d, x, y, la + side * off, ln * k, ln * fing)
            eyes.append((x + math.cos(la - side * 0.80) * ln * 0.46, y + math.sin(la - side * 0.80) * ln * 0.46, ln * 0.085))
    x, y = path(0.86)
    a = tan(0.86)
    lt = math.hypot(path(1.0)[0] - x, path(1.0)[1] - y)
    for off, k in ((0.50, 0.75), (-0.50, 0.75), (0.0, 1.0)):
        finger(d, x, y, a + off, lt * 0.95 * k, wid(0.86) * 0.30)
    if mid:
        # midrib: a raised tapering stalk with a cut line down it
        l2, r2 = [], []
        for k in range(17):
            t = k / 16 * 0.84
            x, y = path(t)
            a = tan(t)
            w = wmax * 0.085 * (1 - 0.8 * t)
            l2.append((x - math.sin(a) * w, y + math.cos(a) * w))
            r2.append((x + math.sin(a) * w, y - math.cos(a) * w))
        d.polygon([XY(p) for p in l2 + r2[::-1]], fill=255, outline=0, width=max(1, int(2.2 * SS)))
        d.line([XY(path(k / 16 * 0.78)) for k in range(17)], fill=100, width=max(1, int(1.8 * SS)))
    if eye:
        for ex, ey, er in eyes:
            a, b = XY((ex - er, ey + er)), XY((ex + er, ey - er))
            d.ellipse([a[0], a[1], b[0], b[1]], fill=0)
    tx, ty = path(0.88)
    rr = wmax * 0.55
    a, b = XY((tx - rr, ty + rr * 0.8)), XY((tx + rr, ty - rr * 0.8))
    bl.ellipse([a[0], a[1], b[0], b[1]], fill=255)


def bez(p0, p1, p2):
    return lambda t: ((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0],
                      (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1])


def edge_x(y):
    """Half the true width of a face at height y (mm): where the corner is."""
    return L.cap_face_width(min(max(y / CH, 0.0), 1.0)) * 500.0


def draw_face(k):
    """Leaf mask (255 leaf, 0 ground), curl mask, for face k."""
    im = Image.new('L', (int(CW * SS), int(CH * SS)), 0)
    bl = Image.new('L', (int(CW * SS), int(CH * SS)), 0)
    d, b = ImageDraw.Draw(im), ImageDraw.Draw(bl)
    r = rng(5370 + k)
    front = k in (0, 2)
    j = lambda s_: float(r.normal(0, s_))
    # corner fronds: the same frond is drawn on both faces that share a corner
    for sg, corner in ((-1, k), (1, (k + 1) % 4)):
        rc = rng(5400 + corner)
        frond(d, b, lambda t, sg=sg: (sg * edge_x(70 + 830 * t), 70 + 830 * t), 196, 12, rc)
    # fill between the wings and the corners: a shorter frond leaning outward
    for sg in (-1, 1):
        frond(d, b, bez((sg * (150 + j(6)), 66), (sg * (225 + j(8)), 380), (sg * (edge_x(800) - 150), 790 + j(10))), 152, 10, r)
    if front:
        # small leaves beside the medallion and a three-leaved spray under it
        for sg in (-1, 1):
            frond(d, b, bez((sg * 30, 795), (sg * 150, 850 + j(6)), (sg * 340, 895 + j(8))), 84, 6, r, mid=False)
        frond(d, b, bez((0, 785), (j(3), 850), (j(4), 916)), 72, 5, r)
        for sg in (-1, 1):                                # sprigs that close the gap beside the medallion
            frond(d, b, bez((sg * 150, 440), (sg * (205 + j(5)), 600), (sg * (190 + j(6)), 800)), 96, 7, r, mid=False)
        for a in (-0.62, 0.62, 0.0):
            frond(d, b, lambda t, a=a: (math.sin(a) * 175 * t, 300 + math.cos(a) * 190 * t), 60, 4, r, mid=(a == 0.0))
    else:
        # flank: an upright frond where the fronts have their medallion
        frond(d, b, bez((j(4), 300), (j(6), 560), (j(8), 890)), 160, 9, r)
    # the two wings: from the middle of the foot out to the volutes
    for sg in (-1, 1):
        frond(d, b, bez((sg * (26 + j(3)), 64), (sg * (190 + j(8)), 470 + j(10)), (sg * (edge_x(900) - 135 + j(8)), 916)), 162, 13, r)
    return np.asarray(im, F) / 255, np.asarray(bl, F) / 255


def monogram(X, Y, kind):
    """Raised strokes of a monogram inside the medallion (X, Y in mm from its centre).
    kind 0: letters hung on a cross; kind 1: letters on a box frame (KNOWN types,
    the letter forms are approximate)."""
    R = MED_R * 0.60
    w = 7.5
    if kind == 0:
        m = ((np.abs(X) < w) & (np.abs(Y) < R)) | ((np.abs(Y) < w) & (np.abs(X) < R))
        m |= (np.abs(np.hypot(X - R + 4, Y) - 19) < w * 0.8) & (X < R + 2)                       # C on the right arm
        m |= (np.abs(X + R) < w) & (np.abs(Y) < 24)                                              # I on the left arm
        m |= (np.abs(np.abs(X) - (Y - R + 26) * 0.55) < w * 0.75) & (Y > R - 26) & (Y < R + 6)   # V on top
        m |= (np.abs(np.abs(X) - (-(Y + R) + 30) * 0.5) < w * 0.75) & (Y < -R + 30) & (Y > -R - 4)  # A below
        m |= (np.abs(Y + R - 12) < w * 0.6) & (np.abs(X) < 11)
    else:
        m = (np.maximum(np.abs(X), np.abs(Y)) < R * 0.62) & (np.maximum(np.abs(X), np.abs(Y)) > R * 0.62 - 2 * w)
        m |= (np.abs(Y) < w) & (np.abs(X) < R)                                                   # bar through the box
        m |= (np.abs(X) < w) & (Y > R * 0.62 - w) & (Y < R + 4)                                  # stem above
        m |= (np.abs(np.hypot(X - 16, Y - R + 12) - 15) < w * 0.75) & (X > 2)                    # loop of a rho
        m |= (np.abs(np.abs(X) - (-(Y + R * 0.62) + 2) * 0.6 - 2) < w * 0.75) & (Y < -R * 0.62 + 4) & (Y > -R - 2)   # lambda below
        m |= (np.abs(X + R) < w) & (np.abs(Y) < 22) | ((np.abs(X - R) < w) & (np.abs(Y) < 22))
    return m


def face_height(k):
    """Height (metres, 0 = the leaf surface), 'solid' 0..1 (1 = proud stone,
    0 = drilled hollow) and a broken-tip mask for face k, on the true canvas."""
    mask, bulge = draw_face(k)
    h_, w_ = mask.shape
    yy, xx = np.mgrid[0:h_, 0:w_].astype(F)
    Xm = xx / SS - CW / 2
    Ym = CH - yy / SS
    del xx, yy
    lace = (Ym > Y_RING) & (Ym < Y_LACE)
    mask = np.where(lace, mask, 0)
    edt = ndi.distance_transform_edt(mask > 0.5) / SS                      # mm in from the edge of each finger
    hl = np.clip(edt / 5.5, 0, 1) ** 0.6 * np.clip(mask * 1.3, 0, 1)
    bulge = blur(bulge, 22 * SS)
    # a few leaf tips have been knocked off
    rb = rng(5450 + k)
    nz = fbm(mask.shape, (30, 48), 5460 + k, 3)
    brk = np.zeros(mask.shape, F)
    for _ in range(3):
        bx, by = rb.uniform(-380, 380), rb.uniform(260, 900)
        dd = np.hypot((Xm - bx) / rb.uniform(38, 70), (Ym - by) / rb.uniform(28, 50)) + 0.25 * nz
        brk = np.maximum(brk, smooth(1.0, 0.86, dd))
    brk = brk * lace * (mask > 0.3)
    hl = hl * (1 - brk)
    height = np.where(lace, -GROUND + GROUND * hl + 0.012 * bulge * smooth(0.0, 0.5, hl), 0.0).astype(F)
    height = lerp(height, -GROUND + 0.017 + 0.004 * nz, brk).astype(F)
    solid = np.maximum(hl, 0.72 * brk)
    if k in (0, 2):
        dx, dy = Xm, Ym - MED_Y
        dd = np.hypot(dx, dy)
        gap = (dd < MED_R + 16)
        disc = dd < MED_R
        rim = disc & (dd > MED_R * 0.84)
        rope = rim & (np.sin(np.arctan2(dy, dx) * 26 + dd * 0.25) > -0.2)     # the rim is cut as a cable
        arm = monogram(dx, dy, 0 if k == 0 else 1) & (dd < MED_R * 0.80)
        arm = blur(arm.astype(F), 1.2 * SS) > 0.45
        height = np.where(gap, -GROUND, height)
        solid = np.where(gap, 0.0, solid)
        hb = np.where(rope | arm, 0.008, -0.003) - 0.004 * (dd / MED_R) ** 2
        height = np.where(disc, 0.006 + hb, height)
        solid = np.where(disc, np.where(rope | arm, 1.0, 0.60), solid)
    # foot ring: a roll of small pointed leaf tips curling outward
    ring = Ym <= Y_RING
    pitch = 46.0
    ph = (Xm / pitch + (0.5 if k % 2 else 0.0)) % 1.0
    tip = np.clip(1 - np.abs(ph - 0.5) * 2 / np.clip(1.04 - (Ym / Y_RING) ** 2.2, 0.05, 1), 0, 1)   # round-shouldered leaf tips
    rib = np.abs(ph - 0.5) < 0.035
    leafm = smooth(0.0, 0.28, tip) * (1 - 0.5 * rib)
    hr = 0.017 * np.clip(np.sin(np.clip(Ym / Y_RING, 0, 1) * math.pi), 0, 1) ** 0.7 * (0.25 + 0.75 * leafm) + 0.004
    height = np.where(ring, hr, height)
    solid = np.where(ring, 0.35 + 0.65 * leafm, solid)
    # top of the bowl: a cable moulding, then the plain underside of the abacus
    cab = (Ym >= Y_LACE) & (Ym < Y_BOWL - 2)
    tw = np.sin((Xm + (Ym - Y_LACE) * 0.9) / 15.0 * math.pi) * 0.5 + 0.5
    hc = 0.014 * np.clip(np.sin(np.clip((Ym - Y_LACE) / (Y_BOWL - 2 - Y_LACE), 0, 1) * math.pi), 0, 1) ** 0.7 * (0.45 + 0.55 * smooth(0.15, 0.6, tw))
    height = np.where(cab, hc, height)
    solid = np.where(cab, 0.4 + 0.6 * smooth(0.15, 0.6, tw), solid)
    und = (Ym >= Y_BOWL - 2) & (Ym < Y_ABACUS)
    height = np.where(und, 0.0, height)
    solid = np.where(und, 0.85, solid)
    # abacus: pierced frieze of small upright leaves, palmette and pointed leaf in turn; plain fillet above
    fr = (Ym >= Y_ABACUS) & (Ym < Y_FILLET)
    pf = 86.5
    n = np.floor(Xm / pf + 0.5)
    lx = Xm - n * pf
    ly = (Ym - Y_ABACUS - 8) / (Y_FILLET - Y_ABACUS - 16)                       # 0..1 up the leaf
    odd = (n % 2) != 0
    # pointed leaf: a lancet with a rib
    lan = (np.abs(lx) < 17 * np.abs(np.sin(np.clip(ly, 0, 1) * math.pi)) ** 0.6 * (1.15 - 0.55 * ly)) & (ly > 0) & (ly < 1)
    lan &= np.abs(lx) > 1.6
    # palmette: five lobes fanned from the foot
    pal = np.zeros(mask.shape, bool)
    for a in (-0.95, -0.48, 0.0, 0.48, 0.95):
        ux, uy = math.sin(a), math.cos(a)
        t = (lx * ux + (ly * 130) * uy)
        s_ = (lx * uy - (ly * 130) * ux)
        ln = 118 - 30 * abs(a)
        pal |= (t > 8) & (t < ln) & (np.abs(s_) < 9.5 * np.abs(np.sin(np.clip(t / ln, 0, 1) * math.pi)) ** 0.55)
    leaf = np.where(odd, lan, pal) & fr
    leaf |= fr & ((Ym < Y_ABACUS + 9) | (Ym > Y_FILLET - 9))                    # fillets closing the frieze
    e2 = np.clip(ndi.distance_transform_edt(leaf) / SS / 4.0, 0, 1) ** 0.6
    height = np.where(fr, -0.022 + 0.022 * e2, height)
    solid = np.where(fr, e2, solid)
    top = Ym >= Y_FILLET
    height = np.where(top, 0.0, height)
    solid = np.where(top, 1.0, solid)
    return height.astype(F), np.clip(solid, 0, 1).astype(F), brk.astype(F)


def warp(canvas, order=1):
    """True canvas (mm) -> one 1024 x 1024 face of the map."""
    H = W = 1024
    j = np.arange(H, dtype=F)
    v = 1 - (j + 0.5) / H
    wid = np.array([L.cap_face_width(float(a)) for a in v], F) * 1000.0          # mm
    g = (np.arange(W, dtype=F) + 0.5) / W - 0.5
    xs = (g[None, :] * wid[:, None] + CW / 2) * SS
    ys = np.broadcast_to(((CH - v * CH) * SS)[:, None], xs.shape)
    return ndi.map_coordinates(blur(canvas, 0.6 * SS), [ys, xs], order=order, mode='nearest').astype(F)


def gen_capital():
    faces = [face_height(k) for k in range(4)]
    height = np.concatenate([warp(f[0]) for f in faces], 1)
    solid = np.concatenate([warp(f[1]) for f in faces], 1)
    brk = np.concatenate([warp(f[2]) for f in faces], 1)
    del faces
    H, W = height.shape
    shape = (H, W)
    rows, cols = T.grid(shape)
    v = 1 - (rows + 0.5) / H
    ym = v * CH
    wid = np.array([L.cap_face_width(float(a)) for a in v[:, 0]], F)
    pxx = (wid / 1024.0)[:, None]                                               # metres per pixel along each row
    pxy = (L.CAP_Z1 - L.CAP_Z0) / H
    lace = (ym > Y_RING) & (ym < Y_LACE)
    marble, band = T.white_marble(shape, 1771, tile=True)
    low = fbm(shape, (6, 24), 5041, 4, tile=True)
    mid = fbm(shape, (30, 120), 5044, 3, tile=True)
    fine = fbm(shape, (120, 480), 5042, 3, tile=True)
    hol = 1 - solid
    cav = np.clip(blur(hol, (5.0, 5.0)) * 1.25, 0, 1)
    worn = smooth(0.35, 0.8, mid) * smooth(0.2, 0.9, solid) * lace              # softened arrises
    height = height - 0.004 * worn
    c = marble * col(0.97, 0.935, 0.86)
    # six centuries: a warm skin on the stone, brown in the cuts, soot settling high
    c = c * lerp(1.0, col(0.62, 0.53, 0.41), np.clip(cav * 0.8 + 0.28 * smooth(-0.2, 0.7, low), 0, 1)[..., None])
    c = c * lerp(1.0, col(0.70, 0.66, 0.60), smooth(600, 1200, ym) * (0.5 + 0.4 * low))
    # gilding: once all over (KNOWN), now thin; it lasts on the flanks of the leaves next to the cuts
    # and low on sheltered faces, with the red-brown ground showing where it has gone
    shelter = smooth(0.12, 0.50, cav) * (1 - smooth(0.55, 0.9, hol))
    patch = smooth(0.05, 0.75, fbm(shape, (9, 36), 5047, 4, tile=True))          # where any gilding survives at all
    flake = fbm(shape, (150, 600), 5043, 3, tile=True) * 0.5 + 0.5              # its ragged edge
    keep = patch * (0.05 + 0.95 * shelter) * (ym > Y_RING * 0.4) * (brk < 0.3)
    med = np.zeros(shape, bool)
    for fc in (512.0, 2560.0):
        med |= np.hypot((cols - fc) * pxx * 1000.0, ym - MED_Y) < MED_R * 0.84
    keep = np.where(med, keep * 0.25, keep)
    gold = (flake < 0.92 * keep) & (hol < 0.5)
    bole = smooth(0.0, 0.25, 1.25 * keep + 0.10 - flake) * (hol < 0.6) * ~gold
    c = lerp(c, col(0.47, 0.20, 0.13) * (1 + 0.2 * fine)[..., None], bole[..., None] * 0.45)
    c = np.where(gold[..., None], col(0.80, 0.60, 0.25) * (0.85 + 0.25 * fine)[..., None], c)
    c = lerp(c, col(0.034, 0.029, 0.025), smooth(0.35, 0.80, hol)[..., None])    # black in the drilled ground
    # dust lies on the floor of each hollow
    ledge = hol * np.clip(blur(np.roll(solid, -6, 0), (2.5, 2.5)) * 1.4 - 0.25, 0, 1) * (ym > Y_RING)
    dust = np.clip(ledge * (0.6 + 0.6 * smooth(-0.3, 0.5, mid)), 0, 1)
    c = lerp(c, col(0.33, 0.285, 0.23) * (1 + 0.2 * fine)[..., None], dust[..., None] * 0.7)
    c = lerp(c, col(0.52, 0.46, 0.38) * (1 + 0.10 * fine - 0.25 * smooth(0.2, 0.9, cav))[..., None], (brk * 0.85)[..., None])
    # runs of soot and damp down from the abacus
    streak = smooth(0.2, 0.9, fbm(shape, (2, 200), 5048, 3, tile=True))
    c = c * lerp(1.0, col(0.70, 0.64, 0.56), (streak * smooth(1200, 700, ym) * smooth(500, 800, ym))[..., None] * 0.5)
    rough = 0.42 + 0.14 * fine + 0.33 * cav + 0.5 * smooth(0.35, 0.8, hol)
    rough = np.where(gold, 0.30 + 0.15 * fine, rough)
    rough = lerp(rough, 0.85, brk)
    height = (height + 0.0005 * fine).astype(F)
    ao = np.clip(1 - 0.85 * smooth(0.2, 0.9, cav), 0.12, 1)
    # the mesh carries the broad forms (blurred height); the normal map carries the rest
    broad = ndi.gaussian_filter(height, (6.0, 7.5), mode=('nearest', 'wrap'))
    det = np.pad(height - 0.72 * broad, ((0, 0), (2, 2)), mode='wrap')
    gx = ndi.sobel(det, axis=1, mode='nearest')[:, 2:-2] / (8 * pxx)
    gy = ndi.sobel(det, axis=0, mode='nearest')[:, 2:-2] / (8 * pxy)
    n = np.stack([-gx * 0.6, gy * 0.6, np.ones_like(gx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    T.save('Capital', c, None, None, np.clip(rough, 0.1, 1), metal=gold.astype(F) * 0.9, ao=ao, normal=n * 0.5 + 0.5)
    save_gray('Capital_Height', np.clip((broad - L.CAP_H_LO) / L.CAP_H_RANGE, 0, 1))
    check('capital', c, 4096)
    check('capital_face0', c[:, :1024], 1024)
    check('capital_h', np.clip((height - L.CAP_H_LO) / L.CAP_H_RANGE, 0, 1)[:, :2048], 2048)


def gen_volute():
    """1024 x 1024.  Top-left quarter: one scroll face (0.32 m square).
    Right half: the bolster unrolled, 512 round by 1024 along (1.81 m).
    Bottom-left quarter: plain stone for the rims."""
    N = 1024
    shape = (N, N)
    rows, cols = T.grid(shape)
    marble, band = T.white_marble(shape, 1777)
    fine = fbm(shape, 200, 5601, 3)
    mid = fbm(shape, 30, 5602, 3)
    low = fbm(shape, 5, 5603, 3)
    height = np.zeros(shape, F)
    solid = np.ones(shape, F)
    # scroll face
    q = (rows < 512) & (cols < 512)
    sx, sy = (cols - 256) / 256 * 1.06, (256 - rows) / 256 * 1.06               # -1.06..1.06 across the quarter
    rf = np.hypot(sx, sy)
    th = np.arctan2(sy, sx)
    turn = 2.5 * rf ** 1.12 - th / (2 * math.pi)
    fil = np.abs(np.mod(turn, 1.0) - 0.5) * 2
    rel = np.maximum(smooth(0.30, 0.64, fil), smooth(0.90, 0.96, rf))
    rel = np.where(rf < 0.15, 1.0, rel)
    rel = np.where(rf > 1.0, 1.0, rel)
    # the mesh carries the channel; the map adds a bead down the middle of the fillet and a rosette on the eye
    bead = smooth(0.80, 0.90, fil) * (rf > 0.15) * (rf < 0.9)
    ros = (rf < 0.13) & (np.cos(th * 6) * 0.5 + 0.5 > rf / 0.13)
    height = np.where(q, 0.0015 * bead + 0.002 * ros - 0.0015 * (1 - rel), height)
    solid = np.where(q, rel, solid)
    # bolster: rows of pointed scale leaves, tips toward the belt in the middle
    b = cols >= 512
    uu = (cols - 512) / 512.0                                                    # round the roll
    tt = (rows + 0.5) / N * 2 - 1                                                # -1..1 along it
    a = np.abs(tt)
    nrow = 9
    k = np.floor((1 - a) * nrow)
    fr = (1 - a) * nrow - k                                                      # 0 at a leaf foot, 1 at its tip
    ncol = 10
    pu = (uu * ncol + 0.5 * (k % 2)) % 1.0
    wleaf = np.sin(np.clip(1 - fr, 0, 1) * math.pi * 0.5) ** 0.45 * 0.5
    leaf = np.abs(pu - 0.5) < wleaf
    rib = np.abs(pu - 0.5) < 0.035
    le = np.clip((wleaf - np.abs(pu - 0.5)) / 0.07, 0, 1) ** 0.6 * leaf
    le = np.maximum(le, 0.55 * smooth(0.10, 0.30, fr))                          # the leaf above lies over the gap: only its foot is dark
    belt = a < 0.06
    hb = np.where(belt, 0.003 * (np.sin(uu * 2 * math.pi * 26) > 0), -0.006 + 0.006 * le * (1 - 0.5 * rib) + 0.004 * fr)
    height = np.where(b, hb, height)
    solid = np.where(b, np.where(belt, 0.8, le), solid)
    hol = 1 - np.clip(solid, 0, 1)
    cav = np.clip(blur(hol, 3.5) * 1.3, 0, 1)
    c = marble * col(0.97, 0.935, 0.86)
    c = c * lerp(1.0, col(0.62, 0.53, 0.41), np.clip(cav * 0.85 + 0.3 * smooth(-0.2, 0.7, low), 0, 1)[..., None])
    c = c * col(0.80, 0.77, 0.72)                                                # high up: sooted
    gn = vnoise(shape, 300, 5604) * 0.6 + 0.4 * (0.5 + 0.5 * fbm(shape, 12, 5605, 3))
    gold = (gn > 0.86 - 0.3 * cav) & (hol < 0.5) & (cav > 0.2)
    bole = (gn > 0.78 - 0.3 * cav) & (hol < 0.6) & ~gold & (cav > 0.15)
    c = lerp(c, col(0.47, 0.20, 0.13), bole[..., None] * 0.5)
    c = np.where(gold[..., None], col(0.86, 0.66, 0.28) * (0.9 + 0.2 * fine)[..., None], c)
    c = lerp(c, col(0.05, 0.042, 0.035), smooth(0.45, 0.9, hol)[..., None] * 0.92)
    rough = 0.42 + 0.14 * fine + 0.33 * cav + 0.5 * smooth(0.35, 0.8, hol)
    rough = np.where(gold, 0.32, rough)
    height = height + 0.0004 * fine
    ao = np.clip(1 - 0.8 * smooth(0.2, 0.9, cav), 0.15, 1)
    T.save('Volute', c, height.astype(F), 0.00125, np.clip(rough, 0.1, 1), metal=gold.astype(F) * 0.9, ao=ao, strength=1.0)
    check('volute', c, 1024)


if __name__ == '__main__':
    import sys
    if 'draft' in sys.argv:
        hgt, sol, _ = face_height(0)
        check('cap_draft', warp(sol), 1024)
        sys.exit()
    gen_capital()
    gen_volute()
