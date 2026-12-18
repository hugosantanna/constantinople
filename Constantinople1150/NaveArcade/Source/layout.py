"""Shared dimensions and layouts for the south nave arcade (ground level).

Pure Python (no NumPy, no bpy): the texture scripts (system Python) and the
Blender build script read exactly the same numbers.

Local frame, metres:
    X along the arcade, 0 on the transverse axis of the church
    Y = 0 on the colonnade axis, +Y into the south aisle, -Y into the nave
    HANDEDNESS: Blender's frame is right-handed, so with +Y to the south and Z up,
    +X points WEST (toward the narthex), azimuth 303.5 degrees clockwise from true
    north; the apse is toward -X (123.5).  The arcade is symmetric about X = 0.
    The research page's table calls +X east; only the label differs.  Never mirror
    the mesh (monograms and veining would flip).
    Z up, nave floor at 0
The long axis of the church (dome centre at the pavement) is at (0, -17.35, 0).

Numbers follow Docs/research-nave-arcade-bay.html, section 9.  Where this
file departs from that table the comment says CHANGED and why.
"""
import math
import random

# ---------------------------------------------------------------- plan
COL_X = [-7.05, -2.35, 2.35, 7.05]    # column axes (KNOWN, survey fit)
COL_NAMES = ['E2', 'E1', 'W1', 'W2']   # -X is the east (apse) end, +X the west end
PIER_X = 11.20                        # main pier faces at +-PIER_X (LIKELY; parameter, range 10.97..11.30)
PIER_NAVE_Y = -1.60                   # nave face of the piers (LIKELY)
PIER_AISLE_Y = 2.00                   # where the pier stub is cut off on the aisle side (a choice)
PIER_END_X = 12.80                    # outer end of the pier stubs (a choice)
WALL_T = 1.70                         # arcade wall thickness = soffit width (LIKELY)
HT = WALL_T / 2
DOME_CENTRE = (0.0, -17.35, 0.0)

# ---------------------------------------------------------------- column
PLINTH_W, PLINTH_H = 1.70, 0.34       # CONJECTURE (scaled from a photograph)
TORUS_D = 1.45
# CHANGED: the research stacks 1.31 of white base + 8.00 shaft + 1.20 capital
# and puts the lower collar on the shaft at 1.31..1.545.  Photographs show
# about 1.0..1.1 m of white base.  Here the white marble stops at 1.075 and
# the 0.235 bronze collar fills 1.075..1.31, so the base reads as about 1.1,
# the collar top is at the 1.31 figure and the capital still tops out at 10.51.
BASE_TOP = 1.075
COLLAR_LO = (1.075, 1.31)             # 0.235 high (KNOWN height)
SHAFT_Z0, SHAFT_Z1 = 1.31, 9.31       # 8.00 m monolith (KNOWN); its top 0.30 is inside the upper collar
COLLAR_HI = (9.01, 9.31)              # 0.30 high (KNOWN)
CAP_Z0, CAP_Z1 = 9.31, 10.51          # capital 1.20 (KNOWN)
CAP_TOP = 1.78                        # square top (KNOWN)
CAP_FOOT_R = 0.49                     # 0.96..0.98 across at the foot
ABACUS_H = 0.20                       # CONJECTURE split
SHAFT_R_FOOT, SHAFT_R_TOP = 0.56, 0.48


def shaft_r(z, k=0):
    """Shaft radius at height z for column k: 1.12 at the foot, about 1.03 at
    a third (survey radii 0.50..0.54), 0.96 at the top, each shaft a little
    different (KNOWN: 'differences between similarly situated columns')."""
    t = min(1.0, max(0.0, (z - SHAFT_Z0) / (SHAFT_Z1 - SHAFT_Z0)))
    d = [0.012, -0.010, 0.004, -0.016][k]
    return SHAFT_R_TOP + (SHAFT_R_FOOT - SHAFT_R_TOP) * (1 - t) ** 1.8 + d * (0.4 + 0.6 * (1 - t)) + 0.004 * math.sin(math.pi * t)


# lean toward the aisle (+Y) 0.2..0.6 degrees (CONJECTURE), a little along X, and settlement in metres
LEAN = [  # (rot about X [rad, negative tips the top toward +Y], rot about Y, dz, yaw)
    (-math.radians(0.42), math.radians(0.10), -0.006, 0.02),
    (-math.radians(0.23), -math.radians(0.16), -0.012, -0.035),
    (-math.radians(0.55), math.radians(0.07), -0.003, 0.05),
    (-math.radians(0.31), math.radians(0.21), -0.009, -0.015),
]
BANDED_COLUMN = 2                     # this shaft carries a later plain band over a crack (KNOWN practice)
BAND_Z = 5.62
CROSS_COLUMNS = (0, 3)                # sunk crosses about 1.8 m up (KNOWN for nave columns)

# capital surface: v = 0 at the foot, 1 at the top.  Face 0 looks to the nave
# (-Y), 1 to +X, 2 to the aisle (+Y), 3 to -X.  Shared by tex_capital and build.
CAP_V_ABACUS = 1 - ABACUS_H / (CAP_Z1 - CAP_Z0)       # 0.8333
VOL_R = 0.135                         # scroll radius (about 0.30 across, KNOWN from photographs)
VOL_X = CAP_TOP / 2 - VOL_R - 0.012   # scroll centres, from the column axis along the arcade
VOL_Z = CAP_Z1 - ABACUS_H - VOL_R + 0.012
VOL_Y = CAP_TOP / 2 + 0.006           # scroll faces stand a few millimetres proud of the abacus fillet
CAP_H_LO, CAP_H_RANGE = -0.055, 0.080  # Capital_Height.png: grey 0 .. 255 in metres


CAP_V_BOWL = 0.80                     # the round bowl ends here; above it the underside of the abacus


def cap_half(v):
    """Half width of the capital on the face axes at height fraction v: a
    round bowl swelling from the foot (KNOWN form), the overhanging
    underside of the abacus, then the upright abacus band and its fillet."""
    if v >= CAP_V_ABACUS:
        t = (v - CAP_V_ABACUS) / (1 - CAP_V_ABACUS)
        return 0.865 + 0.025 * (1.0 if t > 0.72 else 0.0)
    if v >= CAP_V_BOWL:
        t = (v - CAP_V_BOWL) / (CAP_V_ABACUS - CAP_V_BOWL)
        return 0.790 + (0.865 - 0.790) * t
    t = v / CAP_V_BOWL
    return CAP_FOOT_R + (0.790 - CAP_FOOT_R) * math.sin(0.5 * math.pi * t ** 0.9) ** 1.2


def cap_square(v):
    """0 = round plan (the bowl), 1 = square plan (the abacus)."""
    t = (v - CAP_V_BOWL) / (CAP_V_ABACUS - CAP_V_BOWL)
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def cap_plan(f, v):
    """Plan position (x, y) of the undisplaced capital surface for face
    coordinate f in 0..4 (0 = left corner of the nave face seen from the nave,
    going anticlockwise seen from above ... see build) and height v.
    Returned for face 0 pointing to -Y; the caller rotates."""
    k = int(math.floor(f)) % 4
    g = f - math.floor(f) - 0.5                      # -0.5 .. 0.5 across the face
    h = cap_half(v)
    s = cap_square(v)
    ang = g * math.pi / 2
    # round: on a circle of radius h; square: on the flat face, corners slightly eased
    cx, cy = h * math.sin(ang), -h * math.cos(ang)
    sx, sy = 2 * g * h, -h
    x, y = cx + (sx - cx) * s, cy + (sy - cy) * s
    for _ in range(k):                               # quarter turns anticlockwise seen from above
        x, y = -y, x
    return x, y


def scroll_relief(rf, th):
    """Relief 0..1 of a scroll face at radius fraction rf (0 centre, 1 rim)
    and angle th: 1 on the raised spiral fillet and the eye, 0 in the
    channel.  Two and a half turns (KNOWN from photographs)."""
    if rf < 0.15:
        return 1.0
    turn = 2.5 * rf ** 1.12 - th / (2 * math.pi)
    fil = abs((turn % 1.0) - 0.5) * 2
    e = min(1.0, max(0.0, (fil - 0.30) / 0.34))
    rim = min(1.0, max(0.0, (rf - 0.90) / 0.06))
    return max(e * e * (3 - 2 * e), rim)


def bolster_r(t):
    """Radius of the leaf-covered roll joining the front and back scrolls,
    t = -1 (nave end) .. 1 (aisle end): a waisted baluster with a belt."""
    a = abs(t)
    r = 0.090 + (VOL_R - 0.090) * a ** 1.6
    return r + 0.016 * math.exp(-(a / 0.055) ** 2)


def cap_face_width(v):
    """True width in metres of one face of the capital at height v."""
    h, s = cap_half(v), cap_square(v)
    return (1 - s) * (math.pi / 2) * h + s * 2 * h


# ---------------------------------------------------------------- arcade
SPRING = 10.51                        # LIKELY
RISE = 1.46
CROWN = SPRING + RISE                 # 11.97 (LIKELY)
ARCHIVOLT = 0.30                      # band width (CONJECTURE)
ARCHIVOLT_LEVEL = SPRING + ARCHIVOLT  # the band runs level over each capital to here
_END_C = (COL_X[3] + CAP_TOP / 2 + PIER_X) / 2
_END_A = (PIER_X - (COL_X[3] + CAP_TOP / 2)) / 2
# (centre X, half span, rise).  The end arches are 3.26 wide; equal crowns are
# kept by flattening them slightly (research preference).
ARCHES = [(-_END_C, _END_A, RISE), (-4.70, 1.46, RISE), (0.0, 1.46, RISE), (4.70, 1.46, RISE), (_END_C, _END_A, RISE)]
SPANDREL_Z1 = 12.45                   # CONJECTURE
CORNICE_Z0, CORNICE_Z1, CORNICE_OUT = 12.45, 13.40, 0.60      # CONJECTURE size, KNOWN profile type
GALLERY_Z = 13.40                     # LIKELY
STYLOBATE_Z, PARAPET_Z = 13.87, 15.07  # KNOWN heights (0.47 + 1.20)
GALLERY_COLS = [-8.125, -4.875, -1.625, 1.625, 4.875, 8.125]  # context
DISC_Z, DISC_R, DISC_RING = 11.95, 0.29, 0.12                 # CONJECTURE sizes
# disc stones over the four columns, in order of X (east to west) (CONJECTURE: porphyry and verde alternately, one pale variant)
DISCS = ['porphyry', 'verde', 'rose', 'porphyry']
TIE_Z = 10.06                         # axis of the tie bar (LIKELY 10.06..10.16)
TIE_W = 0.105                         # KNOWN
LAMP_Z = [3.2, 3.9, 4.4, 3.9, 3.2]    # bowl heights, one per opening (CONJECTURE heights)
AISLE_FACE_Z1 = 12.60                 # where the aisle vault would meet the wall (CONJECTURE)


def arch_soffit(x):
    """Height of the arch soffit at x, or None under solid wall."""
    for (xc, a, b) in ARCHES:
        d = (x - xc) / a
        if abs(d) < 1:
            return SPRING + b * math.sqrt(1 - d * d)
    return None


def extrados(x, off=ARCHIVOLT):
    """Height of the outer edge of the archivolt band at x: arcs joined by the
    level run over each capital."""
    z = SPRING + off
    for (xc, a, b) in ARCHES:
        d = (x - xc) / (a + off)
        if abs(d) < 1:
            z = max(z, SPRING + (b + off) * math.sqrt(1 - d * d))
    return z


# ---------------------------------------------------------------- hero map frames
# Spandrel (nave face): world X -11.2..11.2, Z SP_Z0..SP_Z1.  Stored as a
# 4096 x 2048 file: -X half in the top half of the picture, +X half below.
SP_Z0, SP_Z1 = 10.45, 12.50
SP_W, SP_H = 8192, 1024               # working size before the halves are stacked


def uv_spandrel(x, z):
    t = (z - SP_Z0) / (SP_Z1 - SP_Z0)
    if x < 0:
        return ((x + PIER_X) / PIER_X, 0.5 + 0.5 * t)
    return (x / PIER_X, 0.5 * t)


# Aisle face of the arcade wall: one 4096 x 512 strip
AF_Z0, AF_Z1 = 10.45, 13.25


def uv_aisle(x, z):
    return ((x + PIER_X) / (2 * PIER_X), (z - AF_Z0) / (AF_Z1 - AF_Z0))


# Floor: world X FX0..FX1, Y FY0..FY1, stored as 4096 x 4096: -X half on top.
FX0, FX1 = -12.80, 12.80
FY0, FY1 = -6.00, 2.00
FL_W, FL_H = 8192, 2048


def uv_floor(x, y):
    t = (y - FY0) / (FY1 - FY0)
    if x < 0:
        return ((x - FX0) / (-FX0), 0.5 + 0.5 * t)
    return (x / FX1, 0.5 * t)


# Soffit strip: u along the curve from the -X springing, v across from the nave edge
def uv_soffit(s_frac, y):
    return (s_frac, (y + HT) / WALL_T)


# Shafts atlas: four 1024-wide shafts; the map covers Z SH_Z0..SH_Z1
SH_Z0, SH_Z1 = 1.05, 9.31

# Cornice strip: repeats every 8 modillion pitches
MOD_PITCH = 0.40
CORNICE_REPEAT = 8 * MOD_PITCH
# developed profile, (distance out from the wall face, z): KNOWN type, CONJECTURE sizes
CORNICE_PROFILE = [
    (0.000, 12.450), (0.028, 12.455), (0.040, 12.478), (0.028, 12.500),      # astragal against the wall
    (0.040, 12.510), (0.270, 12.830),                                        # slanting under-surface, modillion register
    (0.275, 12.845), (0.305, 12.850), (0.318, 12.872), (0.305, 12.894),      # row of beads
    (0.315, 12.905), (0.345, 12.990), (0.420, 13.090), (0.520, 13.170), (0.585, 13.250),   # cymatium, leaning outward
    (0.600, 13.262), (0.600, 13.385), (0.588, 13.400),                       # plain top edge
    (0.000, 13.400)]                                                         # walkway back to the wall
MOD_W = 0.15                          # modillion width


def cornice_v():
    """Texture v (0..1) at each profile point: developed length."""
    acc, out = 0.0, [0.0]
    for (a, b) in zip(CORNICE_PROFILE[:-1], CORNICE_PROFILE[1:]):
        acc += math.hypot(b[0] - a[0], b[1] - a[1])
        out.append(acc)
    return [v / acc for v in out], acc


# Pier map: 2048 x 4096, developed width 7.0 m, height 0..12.45
PIER_DEV = (PIER_END_X - PIER_X) * 2 + (PIER_AISLE_Y - PIER_NAVE_Y) + 0.2     # 7.0 with a margin
PIER_H = CORNICE_Z0
RESPOND_W = 1.00


def pier_u(seg, t):
    """Developed coordinate (metres) on the pier map.  seg 0: aisle-side cut
    face (not built), 1: inner face, t = distance from the aisle corner
    toward the nave; 2: nave face, t = distance from the inner corner."""
    w = PIER_END_X - PIER_X
    return {0: t, 1: w + t, 2: w + (PIER_AISLE_Y - PIER_NAVE_Y) + t}[seg]


# ---------------------------------------------------------------- floor
GREEN_BAND = None      # switch: (9.04, 9.60) continues the aisle bay's band.  Left out: the research
#                        has no source for a band in front of this arcade (section 6, CONJECTURE).


def floor_slabs():
    """Proconnesian slabs about 1.2 x 3.05 m (KNOWN), long side along X
    (CONJECTURE), in courses.  The course under the colonnade is as wide as
    the plinths and is cut round them (CONJECTURE)."""
    r = random.Random(2150)
    slabs = []
    edges = [FY0]
    y = FY0
    target = [-0.95, 0.95, FY1]
    # courses in the nave strip, widths 1.10..1.34, ending exactly at -0.95
    widths = []
    while True:
        w = r.uniform(1.10, 1.34)
        if (-0.95 - (y + w)) < 0.9:
            widths.append(-0.95 - y)
            break
        widths.append(w)
        y += w
    y = FY0
    courses = []
    for w in widths:
        courses.append((y, y + w)); y += w
    courses += [(-0.95, 0.95), (0.95, FY1)]
    for ci, (y0, y1) in enumerate(courses):
        x = FX0 - r.uniform(0.0, 2.0)
        colon = abs(y0 + 0.95) < 1e-6
        cuts = []
        if colon:
            # joints fall on the plinth edges so no slab runs under a plinth
            for cx in COL_X:
                cuts += [cx - PLINTH_W / 2 - 0.02, cx + PLINTH_W / 2 + 0.02]
        while x < FX1 - 1e-6:
            ln = r.uniform(2.55, 3.35) if r.random() < 0.8 else r.uniform(1.4, 2.1)
            e = x + ln
            for c in cuts:
                if x + 0.5 < c < e + 0.6:
                    e = c
                    break
            if FX1 - e < 0.7:
                e = FX1
            a, b = max(x, FX0), min(e, FX1)
            x = e
            if b - a < 0.15:
                continue
            under = colon and any(abs((a + b) / 2 - cx) < PLINTH_W / 2 for cx in COL_X)
            parts = [(a, b)]
            if GREEN_BAND and not under:
                parts = [(p, q) for (p, q) in ((a, min(b, GREEN_BAND[0])), (max(a, GREEN_BAND[1]), b)) if q - p > 0.12]
            for (p, q) in parts:
                slabs.append(dict(x0=p, x1=q, y0=y0, y1=y1, stone='proc', course=ci, under=under))
        if GREEN_BAND:
            slabs.append(dict(x0=GREEN_BAND[0], x1=GREEN_BAND[1], y0=y0, y1=y1, stone='verde', course=ci, under=False))
    # two later repairs in mismatched stone, off the walking line
    done = 0
    for s in slabs:
        cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2
        if s['stone'] != 'proc' or s['under']:
            continue
        if done == 0 and -9.5 < cx < -6.5 and -5.6 < cy < -4.2:
            s['stone'] = 'bigio'; done += 1
        elif done == 1 and 4.5 < cx < 7.5 and -4.4 < cy < -3.0:
            s['stone'] = 'cipollino'; done += 1
    for i, s in enumerate(slabs):
        cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2
        s['seed'] = 7000 + i
        s['dz'] = r.uniform(-0.003, 0.003) - 0.006 * walk_wear(cx, cy)
        s['tx'] = r.gauss(0, 0.0018)
        s['ty'] = r.gauss(0, 0.0022)
        s['tone'] = r.uniform(0.90, 1.05)
        s['crack'] = r.random() < 0.09
        if s['stone'] != 'proc':
            s['dz'] += 0.004
    return slabs


def walk_wear(x, y):
    """0..1 polish of the pavement by feet: a line along the colonnade on
    the nave side, and a track through each opening, strongest in the
    middle three (CONJECTURE, art direction)."""
    line = math.exp(-((y + 2.55 + 0.25 * math.sin(0.45 * x + 0.6)) / 0.95) ** 2)
    through = 0.0
    for i, (xc, a, b) in enumerate(ARCHES):
        k = 0.55 if i in (0, 4) else 1.0
        through = max(through, k * math.exp(-((x - xc) / 0.80) ** 2) * (1.0 if -3.2 < y < 2.2 else math.exp(-((y + 3.2) / 0.8) ** 2) if y < 0 else 1.0))
    return min(1.0, max(line, through * 0.9))


# ---------------------------------------------------------------- pier revetment
def pier_slabs():
    """Nave-side sequence from Salzenberg (research section 5, KNOWN order):
    skirting; verde antico band 1.20; notched fillet; yellow band 0.46;
    upright slabs 2.46 of pavonazzetto alternating with a yellowish brown
    marble; yellow band; a tier of framed panels; two more yellow bands with
    upright slabs between, up to the first cornice.  Heights above the
    second yellow band are fitted to the 12.45 cornice (CONJECTURE).
    Rectangles in (u, z), u = developed metres on the pier map."""
    r = random.Random(1989)
    W = PIER_DEV
    out = []
    pid = [0]

    def add(kind, x0, x1, z0, z1, stone, proud, **kw):
        d = dict(kind=kind, x0=x0, x1=x1, z0=z0, z1=z1, stone=stone, proud=proud, mirror=False, pair=None,
                 state='ok', vv=False, seed=41000 + len(out), tone=r.uniform(0.92, 1.05))
        d.update(kw)
        out.append(d)
        return d
    # vertical breaks at the two corners of the stub so no slab wraps a corner
    w = PIER_END_X - PIER_X
    corners = [0.0, w, w + (PIER_AISLE_Y - PIER_NAVE_Y), W]
    # the respond occupies the inner face round Y = 0
    ry = w + PIER_AISLE_Y                 # developed position of Y = 0
    resp = (ry - RESPOND_W / 2 - 0.04, ry + RESPOND_W / 2 + 0.04)

    def spans(skip_respond, z0, z1):
        sp = []
        for a, b in zip(corners[:-1], corners[1:]):
            if skip_respond and a < resp[0] and b > resp[1] and z0 < SHAFT_Z1 + 1.2:
                sp += [(a, resp[0]), (resp[1], b)]
            else:
                sp.append((a, b))
        return sp

    def run(kind, z, stone, proud, lo, hi, skip=True):
        for a, b in spans(skip, *z):
            x = a
            while x < b - 1e-6:
                ln = r.uniform(lo, hi)
                if b - (x + ln) < lo * 0.7:
                    ln = b - x
                add(kind, x, x + ln, z[0], z[1], stone, proud)
                x += ln

    def tier(z, stones, unit, skip=True, fw=0.04):
        for a, b in spans(skip, *z):
            n = max(1, round((b - a) / unit))
            for i in range(n):
                x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
                stone = stones[(i + int(a * 3)) % len(stones)]
                add('fillet', x0, x0 + fw, z[0], z[1], 'white', 0.028, vv=True)
                add('fillet', x1 - fw, x1, z[0], z[1], 'white', 0.028, vv=True)
                p, q = x0 + fw, x1 - fw
                if stone.endswith('*2'):
                    pid[0] += 1
                    m = (p + q) / 2
                    add('panel', p, m, z[0], z[1], stone[:-2], 0.016, pair=pid[0], vv=True)
                    add('panel', m, q, z[0], z[1], stone[:-2], 0.016, pair=pid[0], mirror=True, vv=True)
                else:
                    add('panel', p, q, z[0], z[1], stone, 0.016, vv=True)

    def fil(z):
        run('fillet', (z, z + 0.04), 'white', 0.034, 1.2, 2.0)
    run('plinth', (0.00, 0.32), 'proc', 0.060, 1.2, 1.9)
    run('run', (0.32, 1.52), 'verde', 0.024, 0.8, 1.3)
    fil(1.52)
    run('run', (1.56, 2.02), 'giallo2', 0.022, 0.9, 1.5)
    fil(2.02)
    tier((2.06, 4.52), ['pavonazzetto*2', 'onyx'], 0.78)
    fil(4.52)
    run('run', (4.56, 5.02), 'giallo2', 0.022, 0.9, 1.5)
    fil(5.02)
    tier((5.06, 7.30), ['framed_porphyry', 'cipollino*2', 'framed_verde'], 0.80)
    fil(7.30)
    run('run', (7.34, 7.80), 'giallo2', 0.022, 0.9, 1.5)
    fil(7.80)
    tier((7.84, 10.90), ['verde*2', 'pavonazzetto*2'], 0.80)
    fil(10.90)
    run('run', (10.94, 11.40), 'giallo2', 0.022, 0.9, 1.5, skip=False)
    fil(11.40)
    run('run', (11.44, 11.62), 'bosporus2', 0.020, 0.7, 1.2, skip=False)
    run('band', (11.62, PIER_H), 'proc', 0.030, 1.0, 1.6, skip=False)
    # the respond: flat base slab, verde antico strip in a notched fillet, flat carved capital slab
    a, b = resp
    add('respond_base', a, b, 0.0, SHAFT_Z0, 'white', 0.050)
    zz = SHAFT_Z0
    for h in (2.9, 2.6, 2.5):                         # the strip and its fillets are pieced from three lengths
        z1 = min(SHAFT_Z1, zz + h)
        add('fillet', a, a + 0.04, zz, z1, 'white', 0.030, vv=True)
        add('fillet', b - 0.04, b, zz, z1, 'white', 0.030, vv=True)
        add('panel', a + 0.04, b - 0.04, zz, z1, 'verde', 0.018, vv=True)
        zz = z1
    add('respond_cap', a, b, SHAFT_Z1, SPRING, 'white', 0.050)
    # damage, chosen by position
    def find(u, z):
        for s in out:
            if s['kind'] in ('panel', 'run') and s['x0'] <= u < s['x1'] and s['z0'] <= z < s['z1']:
                return s
    for (u, z, st) in ((pier_u(2, 0.9), 3.2, 'cracked'), (pier_u(1, 2.9), 3.0, 'slipped'), (pier_u(2, 0.4), 0.9, 'cracked'),
                       (pier_u(1, 0.6), 6.0, 'cracked'), (pier_u(2, 1.2), 8.8, 'slipped'), (pier_u(1, 3.2), 9.0, 'cracked')):
        s = find(u, z)
        if s:
            s['state'] = st
    return out


# ---------------------------------------------------------------- spandrel slabs
def spandrel_joints():
    """Vertical joints of the carved spandrel slabs (X positions).  One slab
    per spandrel, jointed over each arch crown a little off centre, plus the
    two half spandrels against the piers (CONJECTURE: jointing not recorded)."""
    r = random.Random(537)
    return [xc + r.uniform(-0.12, 0.12) for (xc, a, b) in ARCHES]


# the later repair: a plain block let into the carving (CONJECTURE, art direction)
REPAIR = dict(x0=5.52, x1=6.18, z0=11.22, z1=11.66)
# shallow losses of the carved face (x, z, radius): spalls where the relief is gone
LOSSES = [(-6.25, 11.52, 0.16), (-1.72, 12.18, 0.12), (3.05, 11.20, 0.10), (8.05, 11.78, 0.19), (-8.60, 12.30, 0.09)]


if __name__ == '__main__':
    print('NAVE ARCADE LAYOUT, metres')
    rows = [
        ('column axes X', COL_X), ('pier faces X', (-PIER_X, PIER_X)), ('pier nave face Y', PIER_NAVE_Y),
        ('plinth', (PLINTH_W, PLINTH_H)), ('white base top', BASE_TOP), ('lower collar', COLLAR_LO),
        ('shaft (monolith)', (SHAFT_Z0, SHAFT_Z1)), ('upper collar', COLLAR_HI), ('capital', (CAP_Z0, CAP_Z1)),
        ('shaft dia foot/third/top col0', tuple(round(2 * shaft_r(z, 0), 3) for z in (1.31, 3.98, 9.31))),
        ('shaft dia foot/third/top col1', tuple(round(2 * shaft_r(z, 1), 3) for z in (1.31, 3.98, 9.31))),
        ('capital half width v=0, .4, .8, .9, 1', tuple(round(cap_half(v), 3) for v in (0, .4, .8, .9, 1))),
        ('capital face width v=0, .4, .8', tuple(round(cap_face_width(v), 3) for v in (0, .4, .8))),
        ('volute centre x, z, r', (round(VOL_X, 3), round(VOL_Z, 3), VOL_R)),
        ('springing / crown', (SPRING, CROWN)),
        ('arches (centre, half span, rise)', [(round(a, 3), round(b, 3), c) for a, b, c in ARCHES]),
        ('arch spans', [round(2 * a, 3) for _, a, _ in ARCHES]),
        ('wall thickness', WALL_T), ('archivolt', ARCHIVOLT),
        ('extrados at column axis / crown', (round(extrados(2.35), 3), round(extrados(0), 3))),
        ('cornice', (CORNICE_Z0, CORNICE_Z1, CORNICE_OUT)), ('gallery / stylobate / parapet', (GALLERY_Z, STYLOBATE_Z, PARAPET_Z)),
        ('tie bar Z', TIE_Z), ('lamp bowls Z', LAMP_Z), ('floor extent', (FX0, FX1, FY0, FY1)),
        ('pier map developed width / height', (round(PIER_DEV, 2), PIER_H)),
        ('cornice developed length', round(cornice_v()[1], 3)),
    ]
    for k, v in rows:
        print('  %-42s %s' % (k, v))
    fs = floor_slabs()
    print('  floor slabs', len(fs), '(under plinths:', sum(s['under'] for s in fs), ') pier slabs', len(pier_slabs()))
    print('  spandrel joints', [round(x, 2) for x in spandrel_joints()])
    print('  mm per pixel: spandrel %.2f x %.2f, floor %.2f x %.2f, shafts %.2f x %.2f' % (
        2 * PIER_X / SP_W * 1000, (SP_Z1 - SP_Z0) / SP_H * 1000, (FX1 - FX0) / FL_W * 1000, (FY1 - FY0) / FL_H * 1000,
        2 * math.pi * 0.52 / 1024 * 1000, (SH_Z1 - SH_Z0) / 2048 * 1000))
