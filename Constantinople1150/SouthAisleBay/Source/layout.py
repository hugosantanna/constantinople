"""Shared dimensions and slab layouts for the south aisle bay.

Pure Python (no NumPy, no bpy) so that both the texture generator (system
Python) and the Blender build script read exactly the same numbers.

CORRECTED PLAN (third pass, 18 December 2026; Docs/research-nave-arcade-bay.html).
The asset is the EAST domed compartment of the central division of the
south aisle, the 4.70 m barrel-vaulted middle strip west of it with both
column pairs, and the outer strip to the window wall with its wall piers.

Local frame, metres: X along the aisle toward the apse (east), Y from the
nave side to the outer wall, Z up, floor at 0.  The origin is the foot of
the east column of the nave-side row.
    church X (along the nave, from the transverse axis) = 2.35 + X
    distance from the axis of the nave colonnade       = 3.40 + Y
    distance from the long axis of the church          = 20.75 + Y
"""
import math
import random

# ---------------------------------------------------------------- dimensions
CHURCH_X0 = 2.35                      # church X of the local origin
COLONNADE_Y = 3.40                    # nave colonnade axis to the first aisle row
PAIR_GAP = 4.70                       # east-west distance between the two column pairs
PIER_X = 8.85                         # west face of the main pier (church X 11.2)
BAY_W = 10.20                         # column centre to column centre north-south
ARCH_T = 0.96                         # arch thickness
ARCH_IN = ARCH_T / 2                  # arch face inset from the column line
# The domed compartment runs from the column line (X = 0) to the pier face.
# The vault formula works from arch centre line to arch centre line, so its
# length is taken to a line ARCH_IN beyond the pier face: the vault then
# lands exactly on the pier face.
BAY_L = PIER_X + ARCH_IN              # 9.33
SPRING = 7.72                         # vault springing (24 ft 7 in Prussian; was 7.493)
RAISE = SPRING - 7.493                # everything that hangs off the springing rises by this
SHOULDER = 11.56 + RAISE              # crown of the arch intrados
CROWN = 12.35 + RAISE                 # crown of the vault soffit
TOP = 12.56 + RAISE                   # flat soffits above the vaults (gallery floor is about 13.4)
WALL_Y = 14.00                        # inner face of the window wall (3.8 beyond the outer row)
WALL_PIER_Y = 13.30                   # faces of the wall piers opposite the columns (0.7 deep)
WALL_PIER_W = 1.30                    # width of a wall pier (CONJECTURE)
NAVE_Y = -COLONNADE_Y                 # axis of the nave colonnade
WALL_T = 1.10                         # window wall thickness (Salzenberg)
COL_R = 0.47                          # shaft radius at the foot
ABACUS = 1.41                         # impost block width
SPAN_X = BAY_L - 1.21                 # east-west arch, impost to the respond on the pier (8.12)
SPAN_Y = BAY_W - 2 * COL_R            # north-south arch, clear between shafts: 9.26
BARREL_XC = -PAIR_GAP / 2             # axis of the barrel vault over the middle strip
# index order: east pair first (nave row, outer row), then the west pair
COLUMNS = [(0.0, 0.0), (-PAIR_GAP, 0.0), (0.0, BAY_W), (-PAIR_GAP, BAY_W)]
COLUMN_NAMES = ['EastNave', 'WestNave', 'EastOuter', 'WestOuter']
LAMP = (BAY_L / 2, BAY_W / 2, 3.15 + RAISE)   # centre of the polykandelon ring
# the main pier east of the bay: two masses with the passage between them
PIER_MASSES = [(NAVE_Y - 0.20, 2.12), (8.09, WALL_Y + 0.02)]
RESPOND = 0.40                        # pilasters on the pier that take the east-west arches

# Capital_Height.png: grey 0 is CAP_H_LO metres, grey 255 is CAP_H_LO + CAP_H_RANGE
CAP_H_LO, CAP_H_RANGE = -0.050, 0.075
CAP_Z0, CAP_Z1 = SPRING - 0.973, SPRING - 0.133   # foot and top of the capital
VOLUTE_R = 0.108                      # radius of the corner scrolls (92 mm in the capital drawing)
VOLUTE_YM = 740.0                     # height of their centres in the capital drawing, mm

# Hero texture extents
FY0, FY1 = NAVE_Y, WALL_Y             # floor extent along Y: 17.40
EXT = FY1 - FY0                       # the floor map is square: 17.40 m, 4.25 mm per pixel at 4096
FX0 = -6.60                           # west edge: the strip and 1.9 m of the west domed compartment
FX1 = FX0 + EXT                       # 10.80: 1.95 m into the pier passage
WX0, WX1 = FX0, PIER_X                # the wall map stops at the main pier
WEXT = WX1 - WX0                      # 15.45 m: 3.77 mm per pixel at 4096
WMAP_H = WEXT / 2                     # the wall map covers Z 0 .. 7.725
WALL_H = SPRING - 0.133               # top of the marble revetment, under the cornice

# Vault: edge-arch height ratio and the parametrisation shared with the map
VAULT_E = 0.9165                      # edge profile height / crown height
XN_MAX_X = 1 - ARCH_IN / (BAY_L / 2)  # normalised half extent inside arches
XN_MAX_Y = 1 - ARCH_IN / (BAY_W / 2)


def vault_h(xn, yn):
    """Height factor 0..1 of the domical vault at normalised plan position."""
    f, g = 1 - xn * xn, 1 - yn * yn
    return math.sqrt(max(0.0, f * g + VAULT_E ** 2 * (f + g - 2 * f * g)))


def vault_z(x, y):
    """Soffit height at local plan position (x, y)."""
    xn = (x - BAY_L / 2) / (BAY_L / 2)
    yn = (y - BAY_W / 2) / (BAY_W / 2)
    return SPRING + (CROWN - SPRING) * vault_h(xn, yn)


def vault_param(t, xn_max):
    """Map texture coordinate t in 0..1 to normalised plan coordinate.
    Cosine spacing keeps texel density roughly even along the curved soffit."""
    t0 = math.acos(xn_max) / math.pi
    return -math.cos(math.pi * (t0 + t * (1 - 2 * t0)))


def arch_z(s, span, high=SHOULDER):
    """Intrados height of an aisle arch at distance s from its centre."""
    a = span / 2
    if abs(s) >= a:
        return SPRING
    return SPRING + (high - SPRING) * math.sqrt(1 - (s / a) ** 2)


# ---------------------------------------------------------------- floor
GREEN_BAND = (BAY_L / 2 - 0.28, BAY_L / 2 + 0.28)   # verde antico band crossing the aisle under the lamp


def floor_slabs():
    """Individual floor slabs: courses run along X, a green band crosses them."""
    r = random.Random(1150)
    slabs = []
    y = FY0
    course = 0
    while y < FY1 - 1e-6:
        w = r.uniform(1.02, 1.46)
        if FY1 - (y + w) < 0.75:
            w = FY1 - y
        x = FX0 - r.uniform(0.0, 1.2)
        while x < FX1 - 1e-6:
            ln = r.uniform(1.5, 2.9)
            if FX1 - (x + ln) < 0.6:
                ln = FX1 - x
            if x + ln - FX0 < 0.6:
                ln += 0.8
            a, b = max(x, FX0), min(x + ln, FX1)
            x += ln
            for p, q in ((a, min(b, GREEN_BAND[0])), (max(a, GREEN_BAND[1]), b)):
                if q - p > 0.12:
                    slabs.append(dict(x0=p, x1=q, y0=y, y1=y + w, stone='proc',
                                      course=course))
        # the green band is cut into its own short slabs
        slabs.append(dict(x0=GREEN_BAND[0], x1=GREEN_BAND[1], y0=y, y1=y + w,
                          stone='verde', course=course))
        y += w
        course += 1
    # two later repairs in mismatched stone, off the walking line
    done = 0
    for s in slabs:
        cx, cy = (s['x0'] + s['x1']) / 2, (s['y0'] + s['y1']) / 2
        if s['stone'] != 'proc':
            continue
        if done == 0 and 1.4 < cx < 3.6 and 7.3 < cy < 8.8:
            s['stone'] = 'bigio'; done += 1
        elif done == 1 and 5.4 < cx < 8.4 and 1.0 < cy < 3.8:
            s['stone'] = 'bosporus'; done += 1
    for i, s in enumerate(slabs):
        cy = (s['y0'] + s['y1']) / 2
        path = math.exp(-((cy - 5.1) / 1.5) ** 2)
        s['seed'] = 5000 + i
        s['dz'] = r.uniform(-0.003, 0.003) - 0.007 * path
        s['tx'] = r.gauss(0, 0.0022)      # tilt, radians
        s['ty'] = r.gauss(0, 0.0022)
        s['tone'] = r.uniform(0.90, 1.05)
        s['crack'] = r.random() < 0.07
        if s['stone'] in ('bigio', 'bosporus'):
            s['dz'] += 0.004
    return slabs


# ---------------------------------------------------------------- outer wall
# Banding follows Lethaby's sequence for the aisles (see the research page):
# skirting, streaked Proconnesian dado, verde antico band, tall upright
# slabs, rosy cipollino band, second tier, opus sectile frieze, cornice.
Z_PLINTH = (0.00, 0.25)
Z_DADO = (0.25, 1.24)
Z_GREEN = (1.24, 1.85)
Z_FIL1 = (1.85, 1.89)
# the 0.227 m gained by the corrected springing is shared between the two tall tiers
Z_TIER_A = (1.89, 4.33)
Z_FIL2 = (4.33, 4.37)
Z_ROSY = (4.37, 4.82)
Z_FIL3 = (4.82, 4.86)
Z_TIER_B = (4.86, 6.887)
Z_FIL4 = (6.887, 6.927)
Z_FRIEZE = (6.927, 7.487)
Z_TOPBAND = (7.487, WALL_H)
CORNICE = (WALL_H, SPRING + 0.03)     # projecting white cornice (geometry)

# Lower window: three round-headed lights divided by marble posts.
# The window wall is cut into stretches by the wall piers: (x0, x1, face Y, kind)
_hp = WALL_PIER_W / 2
WALL_SEGMENTS = [
    (WX0, -PAIR_GAP - _hp, WALL_Y, 'recess'),            # window wall of the west domed compartment (context)
    (-PAIR_GAP - _hp, -PAIR_GAP + _hp, WALL_PIER_Y, 'pier'),
    (-PAIR_GAP + _hp, -_hp, WALL_Y, 'strip'),            # the window that closes the barrel-vaulted strip
    (-_hp, _hp, WALL_PIER_Y, 'pier'),
    (_hp, PIER_X, WALL_Y, 'hero'),                       # window wall of the east domed compartment
]
WIN_XC = (_hp + PIER_X) / 2           # triple window in the middle of the hero stretch: 4.75
LIGHT_W = 1.15
LIGHT_PITCH = 1.40
HERO_LIGHTS = [WIN_XC - LIGHT_PITCH, WIN_XC, WIN_XC + LIGHT_PITCH]
STRIP_LIGHTS = [BARREL_XC - LIGHT_PITCH / 2, BARREL_XC + LIGHT_PITCH / 2]   # two lights under the barrel
LIGHTS = HERO_LIGHTS + STRIP_LIGHTS
WIN_SILL = Z_TIER_B[0]
WIN_SPRING = 6.00 + 0.12
WIN_HEAD = WIN_SPRING + LIGHT_W / 2
WIN_PARAPET = 5.30 + 0.12             # top of the solid slab closing each light
WIN_HALF = LIGHT_PITCH + LIGHT_W / 2 + 0.30   # half width of the hero surround
STRIP_HALF = LIGHT_PITCH / 2 + LIGHT_W / 2 + 0.20
# Upper windows in the mosaic lunette above the cornice: (centre, width)
UP_W, UP_SILL, UP_SPRING = 2.20, 8.25 + RAISE, 9.25 + RAISE
UP_WINDOWS = [(WIN_XC, UP_W), (BARREL_XC, 1.60)]


def wall_face_y(x):
    """Y of the wall face (pier front or window wall) at wall position x."""
    for x0, x1, y, kind in WALL_SEGMENTS:
        if x0 <= x <= x1:
            return y
    return WALL_Y
LATTICE_Y = 0.78                      # lattice set back from the wall face


def light_head(x, margin=0.0):
    """Top of the lower window opening at x (None where the wall is solid)."""
    for xc in LIGHTS:
        r = LIGHT_W / 2 + margin
        d = abs(x - xc)
        if d < r:
            return WIN_SPRING + math.sqrt(r * r - d * d)
    return None


def upper_head(x):
    """Top of the lunette window opening at x (None where solid)."""
    for xc, w in UP_WINDOWS:
        d = abs(x - xc)
        if d < w / 2:
            return UP_SPRING + math.sqrt((w / 2) ** 2 - d * d)
    return None


def revetment(X0, X1, seed, window):
    """Revetment slabs between X0 and X1 as rectangles in (X, Z).

    kind:  plinth, run, fillet, panel, frieze, band, surround
    proud: how far the face stands in front of the wall plane (metres)
    mirror: True for the right-hand leaf of a book-matched pair
    pair:  id shared by the two leaves so both use the same quarry crop
    vv:    True when the veins run vertically
    state: ok, slipped, cracked, missing, broken
    """
    r = random.Random(seed)
    out = []
    pid = [0]

    def add(kind, x0, x1, z0, z1, stone, proud, **kw):
        d = dict(kind=kind, x0=x0, x1=x1, z0=z0, z1=z1, stone=stone,
                 proud=proud, mirror=False, pair=None, state='ok', vv=False,
                 seed=seed * 20 + len(out), tone=r.uniform(0.92, 1.05))
        d.update(kw)
        out.append(d)
        return d

    def run(kind, z, stone, proud, lo, hi):
        """A horizontal course cut into slabs of random length."""
        x = X0
        while x < X1 - 1e-6:
            ln = r.uniform(lo, hi)
            if X1 - (x + ln) < lo * 0.6:
                ln = X1 - x
            add(kind, x, x + ln, z[0], z[1], stone, proud)
            x += ln

    def framed(x0, x1, z0, z1, stone, fw=0.04):
        """A notched white fillet either side of a panel or book-matched pair."""
        add('fillet', x0, x0 + fw, z0, z1, 'white', 0.028, vv=True)
        add('fillet', x1 - fw, x1, z0, z1, 'white', 0.028, vv=True)
        a, b = x0 + fw, x1 - fw
        if stone.endswith('*2'):
            pid[0] += 1
            m = (a + b) / 2
            add('panel', a, m, z0, z1, stone[:-2], 0.016, pair=pid[0], vv=True)
            add('panel', m, b, z0, z1, stone[:-2], 0.016, pair=pid[0],
                mirror=True, vv=True)
        else:
            add('panel', a, b, z0, z1, stone, 0.016, vv=True)

    def fill(x0, x1, z0, z1, units):
        """Lay framed units side by side; unit = (relative width, stone)."""
        tot = sum(u[0] for u in units)
        x = x0
        for w, stone in units:
            xe = x + (x1 - x0) * w / tot
            framed(x, xe, z0, z1, stone)
            x = xe

    n = max(1, round((X1 - X0) / 1.47))
    run('plinth', Z_PLINTH, 'proc', 0.060, 1.7, 2.6)
    run('run', Z_DADO, 'proc', 0.020, 1.5, 2.3)
    run('run', Z_GREEN, 'verde', 0.024, 0.85, 1.5)
    run('fillet', Z_FIL1, 'white', 0.034, 1.6, 2.4)
    # main tier: verde antico pairs alternating with pavonazzetto pairs
    units = []
    for i in range(n):
        units.append((1.0, 'verde*2' if i % 2 == 0 else 'pavonazzetto*2'))
        if i in (2, 6):
            units.append((0.27, 'porphyry'))
    fill(X0, X1, Z_TIER_A[0], Z_TIER_A[1], units)
    run('fillet', Z_FIL2, 'white', 0.034, 1.6, 2.4)
    run('run', Z_ROSY, 'rosso', 0.022, 1.3, 2.1)
    run('fillet', Z_FIL3, 'white', 0.034, 1.6, 2.4)
    if window is True:                                   # the old boolean form still works
        window = (WIN_XC, WIN_HALF)
    if window:
        # second tier, interrupted by the window surround; window = (centre, half width)
        a, b = window[0] - window[1], window[0] + window[1]
        add('surround', a, b, Z_TIER_B[0], Z_TIER_B[1], 'proc', 0.036)
        for lo, hi, flip in ((X0, a, False), (b, X1, True)):
            wd = hi - lo
            if wd < 0.05:
                continue
            if wd < 0.6:
                add('panel', lo, hi, Z_TIER_B[0], Z_TIER_B[1], 'proc_v', 0.016, vv=True)
                continue
            side = [(1.0, 'pavonazzetto*2'), (0.3, 'giallo'), (1.0, 'verde*2')] if wd < 3.2 else \
                [(1.0, 'pavonazzetto*2'), (0.3, 'giallo'), (1.0, 'verde*2'), (1.0, 'pavonazzetto*2')]
            fill(lo, hi, Z_TIER_B[0], Z_TIER_B[1], side[::-1] if flip else side)
    else:
        units = [(1.0, 'pavonazzetto*2' if i % 2 == 0 else 'verde*2') for i in range(n)]
        if n > 3:
            units.insert(3, (0.3, 'giallo'))
        fill(X0, X1, Z_TIER_B[0], Z_TIER_B[1], units)
    run('fillet', Z_FIL4, 'white', 0.034, 1.6, 2.4)
    run('frieze', Z_FRIEZE, 'frieze', 0.020, 1.6, 2.4)
    run('band', Z_TOPBAND, 'proc', 0.045, 1.8, 2.6)
    return out


def find_slab(slabs, x, z):
    """The slab (not a fillet) at or just right of a wall position."""
    for k in range(12):
        for s in slabs:
            if s['kind'] != 'fillet' and s['x0'] <= x + 0.03 * k < s['x1'] \
                    and s['z0'] <= z < s['z1']:
                return s


_WALL = []


def wall_slabs():
    """Outer wall revetment with its damage, chosen by position.  Each
    stretch of wall (pier front or window wall) is laid out on its own;
    every slab carries 'wy', the Y of the wall face it hangs on."""
    if _WALL:
        return _WALL
    out = []
    for k, (x0, x1, y, kind) in enumerate(WALL_SEGMENTS):
        win = {'hero': (WIN_XC, WIN_HALF), 'strip': (BARREL_XC, STRIP_HALF)}.get(kind)
        seg = revetment(x0, x1, 562 + 40 * k, win)
        for s in seg:
            s['wy'] = y
            s['seg'] = k
        out += seg
    m = find_slab(out, 3.05, 1.5)
    m['state'] = 'missing'
    find_slab(out, 2.9, 2.5)['state'] = 'broken'           # the right leaf of a pavonazzetto pair
    for x, z in ((7.9, 3.0), (-1.4, 3.0), (6.2, 1.5)):
        find_slab(out, x, z)['state'] = 'slipped'
    for x, z in ((1.2, 0.8), (6.3, 3.0), (8.0, 5.6), (5.4, 0.8), (-3.2, 3.0),
                 (1.4, 5.6), (-2.2, 0.8), (-5.9, 3.0)):
        s = find_slab(out, x, z)
        if s and s['state'] == 'ok':
            s['state'] = 'cracked'
    _WALL.extend(out)
    return _WALL


def brick_courses(s):
    """Brick courses showing behind a lost slab: (z0, z1, [(x0, x1), ...])."""
    r = random.Random(s['seed'] + 77)
    out = []
    z = s['z0'] + r.uniform(0.0, 0.03)
    while z + 0.036 < s['z1']:
        t = r.uniform(0.036, 0.046)
        x = s['x0'] - r.uniform(0.0, 0.3)
        bs = []
        while x < s['x1']:
            ln = r.uniform(0.30, 0.38) if r.random() < 0.8 else r.uniform(0.14, 0.22)
            a, b = max(x, s['x0'] + 0.004), min(x + ln, s['x1'] - 0.004)
            if b - a > 0.03:
                bs.append((a, b))
            x += ln + r.uniform(0.015, 0.035)
        out.append((z, min(z + t, s['z1'] - 0.002), bs))
        z += t + r.uniform(0.040, 0.052)
    return out


_PROFILE = {}


def broken_profile(s):
    """Break line of the panel that lost its lower corner, as (x, height
    above the slab foot) points about 6 mm apart.  Below the line the slab
    is gone.  Marble breaks in shell-shaped (conchoidal) scallops: the line
    runs from knuckle to knuckle, the knuckles are unevenly spaced, and
    between most of them the edge is bitten back into the surviving slab."""
    key = s['seed']
    if key in _PROFILE:
        return _PROFILE[key]
    r = random.Random(s['seed'] + 78)
    w = s['x1'] - s['x0']
    T_END = 0.82

    def trend(t):
        u = t / T_END
        return (0.10 + 0.50 * (1 - u)) * (1 - u ** 5)
    # knuckles: a few long runs, several short ones
    ts = [0.0]
    while True:
        step = r.choice([0.025, 0.04, 0.04, 0.07, 0.11, 0.17]) * r.uniform(0.75, 1.3)
        if ts[-1] + step > T_END - 0.02:
            break
        ts.append(ts[-1] + step)
    ts.append(T_END)
    knots = []
    for k, t in enumerate(ts):
        h = trend(t)
        if 0 < k < len(ts) - 1:
            h += r.uniform(-0.050, 0.050) * (1 - (t / T_END) ** 3)
        knots.append((t * w, max(0.0, h)))
    pts = []
    for (xa, ha), (xb, hb) in zip(knots[:-1], knots[1:]):
        chord = math.hypot(xb - xa, hb - ha)
        kind = r.random()
        sag = chord * r.uniform(0.10, 0.30) if kind < 0.65 else (-chord * r.uniform(0.03, 0.10) if kind < 0.80 else 0.0)
        skew = r.uniform(0.35, 0.65)                       # where the scallop is deepest
        n = max(1, int((xb - xa) / 0.006))
        for j in range(n):
            f = j / n
            g = f / skew if f < skew else (1 - f) / (1 - skew)
            bite = sag * math.sin(g * math.pi / 2) ** 0.8    # round belly, sharp cusps at the knuckles
            pts.append((s['x0'] + xa + (xb - xa) * f,
                        max(0.0, ha + (hb - ha) * f + bite + r.uniform(-0.0015, 0.0015))))
    pts.append((s['x0'] + knots[-1][0], 0.0))
    pts.append((s['x1'], 0.0))
    _PROFILE[key] = pts
    return pts


def broken_h(s, x):
    """Height of the break line above the slab foot at wall position x."""
    pts = broken_profile(s)
    for (xa, ha), (xb, hb) in zip(pts[:-1], pts[1:]):
        if xa <= x <= xb:
            return ha + (hb - ha) * (x - xa) / max(1e-9, xb - xa)
    return 0.0


def broken_cracks(s):
    """Two cracks that run on from the break into the surviving slab, as
    polylines of (x, z) wall coordinates with z strictly increasing."""
    r = random.Random(s['seed'] + 79)
    w = s['x1'] - s['x0']
    out = []
    for t0, lean, ln in ((0.20, -0.16, 0.62), (0.56, 0.30, 0.44)):
        x = s['x0'] + w * t0
        z = s['z0'] + broken_h(s, x)
        ang = lean
        pl = [(x, z)]
        n = int(ln / 0.012)
        for k in range(n):
            ang += r.gauss(0, 0.05)
            loc = ang + r.gauss(0, 0.45)
            x += math.sin(loc) * 0.012
            z += max(0.004, math.cos(loc) * 0.012)
            x = min(max(x, s['x0'] + 0.01), s['x1'] - 0.01)
            if z > s['z1'] - 0.02:
                break
            pl.append((x, z))
        out.append(pl)
    return out


def _crack_x(pl, z):
    for (xa, za), (xb, zb) in zip(pl[:-1], pl[1:]):
        if za <= z <= zb:
            return xa + (xb - xa) * (z - za) / max(1e-9, zb - za)
    return None


def broken_offset(s, x, z):
    """How far (metres) the face of the broken panel stands out at (x, z):
    the wedge between the two cracks has worked loose by a couple of
    millimetres, most at the break, nothing where the shorter crack ends."""
    ca, cb = broken_cracks(s)
    xa, xb = _crack_x(ca, z), _crack_x(cb, z)
    if xa is None or xb is None or not (min(xa, xb) < x < max(xa, xb)):
        return 0.0
    zlo = min(ca[0][1], cb[0][1])
    ztop = min(ca[-1][1], cb[-1][1])
    return 0.0028 * max(0.0, 1 - (z - zlo) / max(1e-6, ztop - zlo)) ** 0.7


def mortar_dabs(s):
    """Dabs of bedding mortar left standing on the brick where a slab is
    lost: (x, z, half width, half height, thickness, seed).  The masons set
    each slab on fat dabs near its corners and middle."""
    r = random.Random(s['seed'] + 80)
    w, h = s['x1'] - s['x0'], s['z1'] - s['z0']
    out = []
    if s['state'] == 'missing':
        nx, nz = max(2, round(w / 0.24)), 2
        for i in range(nx):
            for j in range(nz):
                if r.random() < 0.35:
                    continue                                   # this one fell with the slab
                x = s['x0'] + w * (i + 0.5 + r.uniform(-0.25, 0.25)) / nx
                z = s['z0'] + h * (0.27 + 0.46 * j + r.uniform(-0.09, 0.09))
                k = r.uniform(0.6, 1.25)
                out.append((x, z, k * r.uniform(0.05, 0.08), k * r.uniform(0.035, 0.06), r.uniform(0.008, 0.016), r.randrange(1 << 16)))
    elif s['state'] == 'broken':
        for t, f in ((0.16, 0.30), (0.42, 0.45), (0.27, 0.72)):
            x = s['x0'] + w * t
            z = s['z0'] + broken_h(s, x) * f
            out.append((x, z, r.uniform(0.04, 0.07), r.uniform(0.035, 0.055), r.uniform(0.010, 0.017), r.randrange(1 << 16)))
    return out


def dab_radius(dab, ang):
    """Outline of a dab: relative radius 0.75..1.2 at polar angle ang."""
    sd = dab[5]
    return 1.0 + 0.20 * math.sin(2 * ang + sd * 0.37) + 0.13 * math.sin(3 * ang + sd * 0.91) + 0.07 * math.sin(5 * ang + sd * 1.7)


PIER_MAP_W = WMAP_H                    # the pier map is 7.725 m square, same texel size as the wall


def pier_slabs():
    """Revetment for the context piers: same banding, no window."""
    out = revetment(0.0, PIER_MAP_W, 989, None)
    find_slab(out, 2.0, 3.0)['state'] = 'cracked'
    find_slab(out, 5.0, 3.0)['state'] = 'slipped'
    find_slab(out, 3.4, 0.8)['state'] = 'cracked'
    return out


if __name__ == '__main__':
    print(len(floor_slabs()), 'floor slabs;', len(wall_slabs()), 'wall slabs;',
          len(pier_slabs()), 'pier slabs')
