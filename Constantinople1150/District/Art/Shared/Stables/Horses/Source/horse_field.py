"""Imperial horses: implicit anatomical sculpt (numpy only).

Rest space, metres: +Y muzzle, +Z up, x mirrored. Contours were traced from
Drawings/02-Imperial-Horses.png on a metric grid (ground z=0, withers ~1.53 m).
"""
import numpy as np

# ---------------------------------------------------------------- helpers
def pchip(x, y, xi):
    x = np.asarray(x, float); y = np.asarray(y, float)
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros_like(y); m[0], m[-1] = d[0], d[-1]
    if len(x) > 2:
        w1 = 2*h[1:] + h[:-1]; w2 = h[1:] + 2*h[:-1]
        ok = d[1:]*d[:-1] > 0
        with np.errstate(divide='ignore', invalid='ignore'):
            hm = (w1 + w2) / (w1/d[:-1] + w2/d[1:])
        m[1:-1] = np.where(ok, hm, 0)
    i = np.clip(np.searchsorted(x, xi) - 1, 0, len(h) - 1)
    t = (xi - x[i]) / h[i]; t2 = t*t; t3 = t2*t
    return ((2*t3 - 3*t2 + 1)*y[i] + (t3 - 2*t2 + t)*h[i]*m[i]
            + (-2*t3 + 3*t2)*y[i+1] + (t3 - t2)*h[i]*m[i+1])

def smin(a, b, k):
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h*h*k*.25

def smax(a, b, k): return -smin(-a, -b, k)

def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t*t*(3 - 2*t)

def seg_dist(P, pts, amp=None):
    """distance to polyline and interpolated weight"""
    best = np.full(len(P), 1e9); w = np.zeros(len(P))
    pts = np.asarray(pts, float)
    if len(pts) == 1:
        return np.linalg.norm(P - pts[0], axis=1), np.full(len(P), 1. if amp is None else amp[0])
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i+1]; ab = b - a
        t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        d = np.linalg.norm(P - a - t[:, None]*ab, axis=1)
        m = d < best; best[m] = d[m]
        if amp is None: w[m] = 1
        else: w[m] = (amp[i] + (amp[i+1] - amp[i])*t)[m]
    return best, w

class Loft:
    """Egg sections stacked along axis a; h is measured along b, x is lateral."""
    def __init__(s, O, a, b, hi, lo, width, mid=.5, nu=2., nl=2., xc=0., N=500, cap=.004):
        s.cap = cap
        s.O = np.array(O, float); s.a = np.array(a, float); s.b = np.array(b, float)
        def tab(c, inplane):
            c = np.asarray(c, float)
            if inplane:                         # (y,z) contour points
                q = c - s.O; c = np.c_[q @ s.a, q @ s.b]
            return c[np.argsort(c[:, 0], kind='stable')]
        hi, lo = tab(hi, 1), tab(lo, 1)
        s.t0 = max(hi[0, 0], lo[0, 0]); s.t1 = min(hi[-1, 0], lo[-1, 0])
        s.t = np.linspace(s.t0, s.t1, N)
        def ev(c):
            if np.isscalar(c): return np.full(N, float(c))
            c = tab(c, 0); return pchip(c[:, 0], c[:, 1], np.clip(s.t, c[0, 0], c[-1, 0]))
        s.H, s.L = pchip(hi[:, 0], hi[:, 1], s.t), pchip(lo[:, 0], lo[:, 1], s.t)
        s.W, s.M, s.nu, s.nl, s.X = map(ev, (width, mid, nu, nl, xc))
        s.dH, s.dL, s.dW = (np.gradient(q, s.t) for q in (s.H, s.L, s.W))
        s.r = max((s.H - s.L).max(), s.W.max()*2)
    def __call__(s, P):
        q = P[:, 1:] - s.O; t = q @ s.a; h = q @ s.b; I = lambda T: np.interp(t, s.t, T)
        H, L, W = I(s.H), I(s.L), np.maximum(I(s.W), 1e-4)
        hm = L + (H - L)*I(s.M); v = h - hm; u = P[:, 0] - I(s.X); up = v > 0
        A = np.maximum(np.where(up, H - hm, hm - L), 1e-4)
        n = np.where(up, I(s.nu), I(s.nl)); u = np.abs(u); v = np.abs(v)
        f = ((u/W)**n + (v/A)**n)**(1/n)
        r = np.hypot(u, v) + 1e-6; d = r*(1 - 1/np.maximum(f, 1e-4))
        sl = (v/r)**2*np.where(up, I(s.dH), I(s.dL))**2 + (u/r)**2*I(s.dW)**2
        d = d / np.sqrt(1 + np.minimum(sl, 9))
        e = np.maximum(s.t0 - t, t - s.t1)
        d = d + s.cap; e = e + s.cap                     # rounded end cap
        return np.minimum(np.maximum(d, e), 0) + np.hypot(np.maximum(d, 0), np.maximum(e, 0)) - s.cap

# ---------------------------------------------------------------- frames
HO = np.array([1.15, 1.83]); HA = np.array([.543, -.84]); HA /= np.linalg.norm(HA)
HB = np.array([-HA[1], HA[0]])                       # dorsal (forehead) direction
def H3(x, s, h):                                     # head frame -> world
    y, z = HO + HA*s + HB*h; return np.array([x, y, z])
def to_head(P):
    q = P[:, 1:] - HO; return P[:, 0], q @ HA, q @ HB
NO = np.array([.63, 1.31]); NA = np.array([.74, .67]); NA /= np.linalg.norm(NA)
NB = np.array([-NA[1], NA[0]])

def zc(rows):  # leg rows (z, y)->(y,z)
    return [(y, z) for z, y in rows]

# ---------------------------------------------------------------- masses
trunk = Loft((0, 0), (1, 0), (0, 1),
    hi=[(-.858,1.21),(-.85,1.28),(-.825,1.36),(-.78,1.435),(-.70,1.492),(-.6,1.53),(-.5,1.549),(-.4,1.548),(-.3,1.528),(-.2,1.50),
        (-.1,1.474),(0,1.457),(.1,1.455),(.2,1.474),(.3,1.512),(.4,1.533),(.5,1.50),(.6,1.42),(.7,1.34),(.77,1.25),(.81,1.17),(.825,1.10)],
    lo=[(-.858,1.17),(-.85,1.09),(-.82,1.03),(-.75,.985),(-.6,.965),(-.45,.972),(-.35,.965),(-.25,.935),(-.15,.893),(-.05,.857),(.05,.835),
        (.15,.826),(.3,.82),(.45,.822),(.6,.845),(.7,.875),(.75,.91),(.80,.98),(.825,1.05)],
    width=[(-.858,.03),(-.84,.085),(-.80,.14),(-.7,.205),(-.6,.243),(-.5,.262),(-.4,.268),(-.3,.268),(-.2,.277),(-.1,.291),(0,.298),(.1,.297),
           (.2,.285),(.3,.264),(.4,.242),(.5,.226),(.6,.212),(.7,.190),(.77,.150),(.81,.100),(.825,.04)],
    mid=[(-.86,.5),(-.6,.5),(-.3,.47),(0,.44),(.3,.42),(.5,.42),(.83,.5)],
    nu=[(-.86,2),(-.5,2.05),(-.2,1.95),(.1,1.9),(.25,1.75),(.4,1.5),(.55,1.6),(.83,2)], nl=[(-.86,2),(-.3,1.9),(.2,2.0),(.45,1.9),(.83,2)])

neck = Loft(NO, NA, NB,
    hi=[(.28,1.36),(.40,1.505),(.5,1.572),(.6,1.632),(.7,1.695),(.8,1.755),(.9,1.808),(1.0,1.85),(1.08,1.872),(1.14,1.872)],
    lo=[(.62,.97),(.75,1.05),(.803,1.13),(.838,1.21),(.890,1.29),(.942,1.37),(.990,1.45),(1.03,1.51),(1.09,1.57),(1.16,1.66),(1.24,1.76)],
    width=[(-.30,.05),(-.2,.125),(-.1,.155),(0,.150),(.1,.134),(.2,.116),(.32,.101),(.45,.090),(.55,.083),(.65,.077),(.74,.065)],
    mid=[(-.2,.45),(.2,.42),(.7,.45)], nu=[(-.2,1.6),(.2,1.45),(.7,1.7)], nl=2.1, cap=.05)

head = Loft(HO, HA, HB,
    hi=[(1.10,1.885),(1.15,1.888),(1.21,1.882),(1.27,1.853),(1.315,1.80),(1.348,1.745),(1.378,1.69),(1.408,1.635),(1.438,1.58),(1.465,1.53),(1.489,1.485),(1.505,1.448),(1.508,1.415),(1.501,1.387),(1.494,1.368)],
    lo=[(1.03,1.82),(1.035,1.74),(1.045,1.66),(1.07,1.585),(1.105,1.535),(1.145,1.508),(1.19,1.492),(1.235,1.467),(1.28,1.437),(1.325,1.411),(1.352,1.392),(1.368,1.365),(1.392,1.344),(1.428,1.329)],
    width=[(-.07,.05),(0,.076),(.05,.090),(.10,.105),(.145,.107),(.19,.096),(.24,.085),(.32,.0735),(.38,.0615),(.44,.0565),(.49,.0595),(.53,.058),(.56,.051),(.59,.042)],
    mid=[(-.05,.55),(.1,.62),(.2,.62),(.3,.55),(.45,.5),(.58,.5)],
    nu=[(-.05,2.),(.05,2.3),(.15,2.9),(.3,2.5),(.45,2.3),(.58,2.)], nl=[(-.05,2),(.1,1.9),(.25,2.0),(.4,2.2),(.58,2.2)], cap=.026)

FZ = [(1.33,.62,.54),(1.24,.68,.49),(1.14,.74,.46),(1.0,.72,.445),(.92,.697,.455),(.87,.694,.468),(.80,.689,.486),(.75,.681,.496),(.70,.673,.504),(.65,.667,.512),(.60,.661,.521),
      (.56,.661,.528),(.53,.663,.530),(.50,.662,.531),(.47,.659,.538),(.44,.652,.548),(.41,.643,.556),(.37,.6395,.560),(.32,.640,.560),(.27,.642,.558),
      (.235,.648,.553),(.20,.6545,.548),(.175,.657,.551),(.15,.663,.564),(.125,.680,.585),(.105,.697,.600),(.088,.711,.603),(.075,.7185,.599),(.05,.7345,.5955),(.02,.754,.602),(-.02,.780,.612)]
fore = Loft((0, 0), (0, 1), (1, 0), hi=[(f, z) for z, f, b in FZ], lo=[(b, z) for z, f, b in FZ],
    width=[(-.02,.073),(.0,.0705),(.03,.0655),(.06,.0605),(.078,.056),(.095,.047),(.115,.039),(.135,.0350),(.16,.041),(.19,.0465),(.22,.0405),(.26,.0320),(.32,.0282),
           (.38,.0292),(.42,.036),(.46,.051),(.50,.0565),(.54,.0575),(.58,.049),(.63,.048),(.70,.057),(.78,.071),(.86,.081),(.95,.080),(1.10,.066),(1.24,.034),(1.33,.008)],
    xc=[(-.02,.140),(.2,.139),(.5,.140),(.7,.143),(.9,.150),(1.10,.150),(1.24,.115),(1.33,.09)],
    mid=[(-.02,.47),(.1,.5),(.3,.58),(.5,.6),(.7,.58),(1.1,.5)],
    nu=[(-.02,2.),(.1,2.),(.3,2.),(.45,2.4),(.55,2.4),(.7,2),(1.1,2)], nl=[(-.02,2.),(.1,2.),(.3,1.8),(.45,1.8),(.55,1.8),(.7,2),(1.1,2)])

HZ = [(1.47,-.50,-.62),(1.40,-.42,-.70),(1.30,-.36,-.785),(1.20,-.340,-.835),(1.10,-.345,-.838),(1.03,-.365,-.822),(.97,-.405,-.80),(.92,-.452,-.78),(.88,-.488,-.766),(.84,-.527,-.76),(.80,-.560,-.764),(.75,-.592,-.778),
      (.70,-.617,-.800),(.66,-.642,-.824),(.63,-.660,-.842),(.60,-.677,-.852),(.56,-.694,-.8525),(.52,-.708,-.849),(.48,-.727,-.847),(.44,-.746,-.848),(.40,-.7535,-.849),(.35,-.758,-.851),
      (.30,-.7615,-.854),(.25,-.760,-.861),(.205,-.7555,-.8695),(.175,-.755,-.868),(.15,-.751,-.857),(.125,-.738,-.836),(.105,-.727,-.824),(.088,-.719,-.823),(.075,-.7125,-.828),(.05,-.699,-.8335),(.02,-.684,-.828),(-.02,-.664,-.818)]
hind = Loft((0, 0), (0, 1), (1, 0), hi=[(f, z) for z, f, b in HZ], lo=[(b, z) for z, f, b in HZ],
    width=[(-.02,.070),(.0,.0675),(.03,.063),(.06,.0585),(.078,.054),(.095,.046),(.115,.039),(.135,.0350),(.16,.041),(.19,.0465),(.22,.0415),(.26,.0330),(.32,.0298),
           (.40,.0322),(.45,.039),(.50,.0475),(.55,.0530),(.60,.0485),(.65,.046),(.70,.053),(.76,.066),(.84,.083),(.92,.095),(1.0,.106),(1.1,.118),(1.2,.112),(1.3,.088),(1.4,.05),(1.47,.012)],
    xc=[(-.02,.165),(.3,.162),(.6,.162),(.8,.165),(1.0,.160),(1.2,.146),(1.3,.128),(1.47,.09)],
    mid=[(-.02,.47),(.1,.5),(.3,.58),(.48,.6),(.6,.66),(.7,.60),(.85,.5),(1.3,.5)],
    nu=[(-.02,2),(.3,2.),(.55,2.1),(.8,2.),(1.3,2)], nl=[(-.02,2),(.3,1.8),(.5,1.8),(.62,1.55),(.72,1.6),(.85,1.9),(1.3,2)])

def ellipsoid(P, c, r):
    q = P - np.array(c); r = np.array(r)
    k0 = np.linalg.norm(q/r, axis=1); k1 = np.linalg.norm(q/r**2, axis=1) + 1e-9
    return k0*(k0 - 1)/k1

def base(P):
    f = trunk(P)
    f = smin(f, neck(P), .10)
    f = smin(f, hind(P), .075)
    f = smin(f, fore(P), .06)
    f = smin(f, ellipsoid(P, (0, -.315, .965), (.042, .085, .034)), .035)     # sheath, as drawn
    return smin(f, head(P), .05)

def cull(P, pts, R):
    pts = np.atleast_2d(pts); return np.nonzero(np.all((P > pts.min(0) - R) & (P < pts.max(0) + R), axis=1))[0]

def surf_x(y, z, inner=False, xmax=.45, fn=base):
    """lateral x of the surface at (y,z); inner=True gives medial leg face"""
    x = np.linspace(0, xmax, 451); f = fn(np.c_[x, np.full(451, y), np.full(451, z)])
    ins = np.nonzero(f < 0)[0]
    if not len(ins): return x[np.argmin(f)]
    return x[ins[0]] if inner else x[ins[-1]]
def surf_y(x, z, back=False):
    y = np.linspace(-1, 1, 1001); f = base(np.c_[np.full(1001, x), y, np.full(1001, z)])
    ins = np.nonzero(f < 0)[0]; return y[ins[0] if back else ins[-1]]

# ---------------------------------------------------------------- sculpt strokes
STROKES = []
def side(pts, amp, sig, inner=False):
    amps = amp if isinstance(amp, (list, tuple)) else [amp]*len(pts)
    STROKES.append((np.array([(surf_x(y, z, inner), y, z) for y, z in pts]), amps, sig))
def both(pts, amp, sig): side(pts, amp, sig); side(pts, amp, sig, True)
def free(pts, amp, sig):
    amps = amp if isinstance(amp, (list, tuple)) else [amp]*len(pts)
    STROKES.append((np.array(pts, float), amps, sig))
def hd(pts, amp, sig):       # head-frame (s,h), x from surface
    q = [H3(0, s, h) for s, h in pts]; side([(p[1], p[2]) for p in q], amp, sig)

def sculpt():
    # neck
    side([(1.035,1.60),(.97,1.47),(.90,1.36),(.82,1.23)], [-.004,-.010,-.011,-.006], .015)      # jugular groove
    side([(1.00,1.50),(.94,1.39),(.87,1.26)], .006, .018)                                       # sternocephalic
    side([(1.05,1.74),(.90,1.58),(.75,1.42),(.66,1.32)], [.004,.009,.010,.004], .034)           # vertebral mass
    side([(1.05,1.80),(.90,1.69),(.72,1.56),(.58,1.48)], [.003,-.005,-.007,-.004], .020)        # splenius edge
    side([(1.02,1.835),(.88,1.77),(.70,1.67),(.55,1.57)], .006, .022)                           # crest
    # shoulder
    side([(.585,1.47),(.66,1.33),(.73,1.21),(.785,1.12)], [-.001,-.008,-.009,-.003], .024)      # neck/shoulder break
    side([(.47,1.45),(.56,1.31),(.66,1.17),(.735,1.06)], [.002,.008,.010,.011], .034)           # supraspinatus
    side([(.44,1.42),(.52,1.27),(.61,1.13)], [-.0005,-.005,-.001], .017)                         # scapular spine
    side([(.40,1.36),(.45,1.22),(.53,1.08)], [.005,.010,.012], .035)                            # infraspinatus
    side([(.45,1.10),(.45,1.0),(.485,.93)], [.012,.018,.012], .045)                             # triceps
    side([(.62,1.05),(.56,.97),(.545,.92)], [-.004,-.009,-.006], .017)                          # triceps/brachialis
    side([(.33,1.34),(.345,1.18),(.365,1.02),(.405,.91),(.44,.865)], [-.001,-.006,-.011,-.011,-.005], .030)
    side([(.755,1.03)], .014, .035)                                                             # point of shoulder
    side([(.70,.95),(.66,.90)], [-.004,-.004], .018)
    free([(0, surf_y(0, z), z) for z in (1.16,1.08,1.0,.93)], [-.003,-.008,-.010,-.007], .018)
    free([(.075, surf_y(.075, z), z) for z in (1.07,1.0,.94)], [.004,.007,.004], .042)          # pectorals
    free([(.135, surf_y(.135, z), z) for z in (1.08,1.0,.93)], [-.002,-.005,-.004], .018)
    side([(.40,1.49),(.32,1.47)], .006, .03)                                                    # wither shoulder pad
    # barrel
    for i in range(8):
        y = .25 - .062*i
        side([(y,1.30),(y-.035,1.15),(y-.03,1.02),(y+.02,.94)], [-.0001,-.0007,-.0009,-.0002], .014)
    side([(.30,.93),(.10,.92),(-.08,.955),(-.2,1.01)], [.004,.005,.004,.002], .03)              # abdominal line
    side([(-.215,1.32),(-.235,1.24)], [-.011,-.009], .05)                                      # flank hollow
    side([(-.13,1.33),(-.15,1.18),(-.12,1.05)], [.005,.006,.003], .03)                          # last rib
    side([(-.24,1.12),(-.31,1.05),(-.38,1.015)], [.004,.009,.008], .024)                        # flank fold
    side([(-.255,1.43),(-.275,1.385)], .0065, .036)                                                            # point of hip
    # quarters
    side([(-.36,1.33),(-.40,1.19),(-.44,1.05)], [-.001,-.006,-.002], .028)
    side([(-.50,1.40),(-.56,1.24),(-.58,1.08)], .008, .06)
    side([(-.64,1.43),(-.705,1.28),(-.725,1.12),(-.715,.96),(-.70,.86)], [-.0005,-.004,-.007,-.006,-.001], .020)
    side([(-.76,1.26),(-.775,1.12),(-.76,.99)], [.006,.009,.006], .025)
    side([(-.425,1.0)], .013, .032)                                                             # stifle
    side([(-.47,.955),(-.55,.86)], [-.005,-.004], .014)
    side([(-.60,.93),(-.64,.82),(-.68,.72)], [.006,.010,.004], .028)                            # gaskin
    free([(0, surf_y(0, z, True), z) for z in (1.36,1.25,1.12,1.0)], [-.004,-.020,-.026,-.02], .017)
    # forearm, knee, cannon
    both([(.60,.86),(.592,.76),(.588,.66)], [-.003,-.0065,-.004], .010)
    side([(.645,.84),(.64,.74)], [.005,.004], .018)
    both([(.555,.555),(.548,.50)], [-.004,-.003], .008)
    both([(.537,.508)], .0062, .011); both([(.628,.552)], .0040, .013); both([(.646,.545),(.646,.478)], .0026, .010)
    both([(.600,.507),(.655,.507)], -.0024, .006); both([(.563,.455)], -.0040, .011); both([(.615,.452)], .0024, .011)
    both([(.592,.42),(.590,.33),(.588,.25)], [-.003,-.0065,-.004], .0075)
    both([(.577,.205)], .0052, .012); both([(.588,.245)], -.0022, .009); both([(.622,.205)], .0020, .012); both([(.60,.145),(.64,.12)], [-.002,-.003], .009)
    free([(surf_x(.585,.62,True), .585, .62), (surf_x(.587,.595,True), .587, .595)], .005, .006)  # chestnut
    # hock and hind cannon
    both([(-.728,.80),(-.752,.74),(-.782,.685),(-.803,.64)], [-.005,-.013,-.015,-.006], .0125)
    both([(-.738,.585)], .0066, .013); both([(-.797,.60),(-.803,.53)], [-.0040,-.0050], .010); both([(-.836,.635),(-.836,.57)], .0026, .010); both([(-.762,.50)], .0036, .012)
    side([(-.715,.545),(-.745,.50)], [.003,.003], .012)
    both([(-.81,.47),(-.812,.37),(-.815,.26)], [-.003,-.0065,-.004], .0075)
    both([(-.842,.202)], .0052, .012); both([(-.828,.245)], -.0022, .009); both([(-.796,.202)], .0020, .012); both([(-.80,.145),(-.765,.12)], [-.002,-.003], .009)
    # head
    hd([(.050,.050),(.090,.062),(.125,.066),(.162,.052)], [.001,.0050,.0075,.0025], .013)      # supraorbital ridge
    hd([(.045,.033),(.072,.032)], [-.0025,-.0044], .013)                                        # temporal hollow
    hd([(.02,-.012),(.070,-.016),(.110,-.016)], [.002,.0050,.0040], .011)                       # zygomatic arch
    hd([(.168,-.012),(.215,-.013),(.262,-.018),(.300,-.024)], [.002,.0100,.0092,.001], .0092)   # facial crest
    hd([(.190,-.040),(.235,-.044),(.280,-.050)], [-.001,-.0040,-.001], .013)                    # under the crest
    hd([(.180,.024),(.225,.026),(.29,.024),(.36,.026),(.42,.034)], [-.002,-.0060,-.0075,-.0060,-.002], .0145)  # nasal concavity
    hd([(.17,.084),(.25,.076),(.34,.067),(.42,.058)], [.001,.0040,.0042,.002], .010)            # nasal bone edge
    hd([(.115,-.080),(.165,-.098),(.205,-.090)], [.005,.0130,.005], .036)                       # masseter
    hd([(.238,-.062),(.250,-.092),(.243,-.124)], [-.001,-.0050,-.002], .012)                    # its front border
    hd([(.075,-.135),(.13,-.165),(.20,-.163),(.26,-.130)], [.002,.0050,.0050,.002], .011)       # jaw rim
    hd([(.33,-.034),(.40,-.034)], [.003,.0045], .016)                                           # buccinator
    hd([(.205,.014),(.25,.010),(.30,.004),(.36,.004),(.42,.018)], [.0005,.0020,.0022,.0018,.0008], .0036)      # face vein
    hd([(.30,.004),(.335,-.018),(.36,-.040)], [.0014,.0014,.0004], .0034)
    free([H3(0, .30, -.17), H3(0, .22, -.20), H3(0, .16, -.21)], [-.006,-.022,-.02], .022)      # intermandibular
    free([H3(0, .10, .135), H3(0, .18, .125)], [.004,.003], .04)
    hd([(.500,-.076),(.528,-.074)], .0070, .015)                                                # chin
    hd([(.478,-.070)], -.0030, .010); hd([(.440,-.038),(.436,-.056)], -.0022, .006)             # chin groove, lip corner
    hd([(.440,.056),(.41,.054),(.38,.049)], [-.004,-.0040,-.001], .009)                         # false nostril
    hd([(.505,-.012),(.535,-.010)], .0030, .014)                                                # upper lip pad
    free([H3(.022, .560, .012), H3(0, .564, .010)], [.003,.0035], .017)
    hd([(.125,.022)], .0075, .030)                                                              # orbit
    hd([(.04,.095),(.10,.105),(.17,.092)], [.001,.004,.002], .014)                              # frontal crest
sculpt()
GAIN = 1.75
STROKES = [(p, [v*(1.45 if p[:, 1].max() > 1.0 else 2.3 if p[:, 2].max() < .86 else GAIN) for v in a], s) for p, a, s in STROKES]

# eye: centre, outward axis, slit axis, up axis
EYE_R = .0262
E3 = np.array([.900, 0, 0]) + np.r_[0, HB]*.42 + np.r_[0, HA]*.05; E3 /= np.linalg.norm(E3)
E1 = np.r_[0, np.array([.93, -.36])]; E1 -= E3*(E1 @ E3); E1 /= np.linalg.norm(E1)
E2 = np.cross(E1, E3); E2 *= np.sign(E2[2])
_ey = H3(0, .134, .021)
EYE_C = np.array([surf_x(_ey[1], _ey[2]) - .0180, _ey[1], _ey[2]])
LID_A, LID_U, LID_L = .0252, .0147, .0114
def lid_curves(a):
    """upper and lower lid margins (metres up from the slit axis): peak of the upper lid sits forward, the lower one back"""
    t = np.clip(a/LID_A, -1.6, 1.6); w = lambda t, s: np.where(t > s, (t - s)/(1 - s), (t - s)/(1 + s))
    return LID_U*(1 - np.abs(w(t, .16))**2.1), -LID_L*(1 - np.abs(w(t, -.14))**1.9)
def lid_gap(P):
    """distance outside the lid opening, and height along the eye axis"""
    q = P - EYE_C; a, b, c = q @ E1, q @ E2, q @ E3; u, l = lid_curves(a); return np.maximum(b - u, l - b)*.78, c, a, b, u, l

def eye_ops(P, f):
    i = np.nonzero(np.sum((P - EYE_C)**2, 1) < .08**2)[0]
    if not len(i): return f
    al, c, a, b, up, lo = lid_gap(P[i]); r = np.linalg.norm(P[i] - EYE_C, axis=1); g = f[i]
    g = smin(g, r - (EYE_R + .0046), .016)
    side_ = np.exp(-(a/.029)**4)*(c > -.005)
    for d, prof in ((b - up, ((.0020, .0012, .0018), (.0072, -.0034, .0025), (.0135, .0046, .0048), (.0215, -.0016, .0030))),
                    (lo - b, ((.0018, .0010, .0016), (.0062, -.0024, .0024), (.0112, .0024, .0034), (.0175, -.0011, .0028)))):
        for h, amp, sg in prof: g = g - amp*np.exp(-((d - h)/sg)**2/2)*side_
    m = np.stack([a - LID_A*1.12, b + .0008, c - .012], 1); g = g + .0030*np.exp(-np.sum((m/np.array([.0055, .0022, .010]))**2, 1)/2)  # tear corner
    g = smax(g, -np.maximum(al, .0065 - c), .0022)
    f = f.copy(); f[i] = g; return f

NOS = [(.462,.052),(.480,.058),(.500,.055),(.515,.043)]     # comma shaped nostril (s,h)
def surf_s(x, h):
    s = np.linspace(.45, .62, 341); q = np.array([H3(x, a, h) for a in s]); ins = np.nonzero(base(q) < 0)[0]; return H3(x, s[ins[-1]], h)
def nostril_setup():
    out = []
    for s, h in NOS:
        p = H3(0, s, h); out.append((surf_x(p[1], p[2]), p[1], p[2]))
    return np.array(out)
NOSP = nostril_setup()
MOUTH = np.array([(lambda p: (surf_x(p[1], p[2]), p[1], p[2]))(H3(0, s, h)) for s, h in
                  [(.452,-.050),(.475,-.053),(.50,-.050),(.525,-.043),(.545,-.032)]]
                 + [surf_s(x, h) for x, h in ((.036, -.021), (.019, -.014), (0, -.012))])
NOSIN = np.array([H3(.040, .492, .032), H3(.030, .455, .030), H3(.024, .40, .028)])

def muzzle_ops(P, f):
    i = np.nonzero(np.sum((P - H3(0, .5, 0))**2, 1) < .14**2)[0]
    if not len(i): return f
    p = P[i]; g = f[i]
    d, _ = seg_dist(p, NOSP)
    g = g - .0082*np.exp(-(d - .0200)**2/(2*.0065**2))                    # flared rim
    d2, w = seg_dist(p, NOSP, [.0066,.0112,.0128,.0085])
    hole = d2 - w
    d3, w3 = seg_dist(p, NOSIN, [.013,.011,.006]); hole = smin(hole, d3 - w3, .012)
    g = smax(g, -hole, .005)
    d, w = seg_dist(p, MOUTH, [.9,1,1,1,.95,.75,.62,.58])
    lip = np.exp(-(d - .009)**2/(2*.005**2))
    g = g - .0022*lip*w + .0095*w*np.exp(-(d/.0030)**2)
    f = f.copy(); f[i] = g; return f

HOOVES = {'fore': dict(xc=.140, toe=.767, heel=.607, w=.0705), 'hind': dict(xc=.1645, toe=-.674, heel=-.823, w=.0675)}
def coronet(P):
    """>0 on hoof wall; returns signed height below the coronet line and leg mask"""
    y = P[:, 1]; fr = y > 0
    y0 = np.where(fr, .595, -.834); k = (y - y0)/.123
    return (.047 + .033*k) - P[:, 2]

def hoof_ops(P, f):
    i = np.nonzero(P[:, 2] < .10)[0]
    if not len(i): return f
    p = P[i]; g = f[i]; b = coronet(p)
    g = g - .0028*sstep(-.002, .0035, b)*(1 - .5*sstep(.0, .05, b))
    g = g - .0022*np.exp(-((b + .010)/.007)**2)                          # coronary band
    for H in HOOVES.values():
        L = H['toe'] - H['heel']; cy = H['heel'] + L*.485
        u = p[:, 0] - H['xc']; v = p[:, 1] - cy
        r = (np.sqrt((u/(H['w'] - .013))**2 + (v/(L*.5 - .019))**2) - 1)*.055
        t = (p[:, 1] - H['heel'])/L
        frog = np.maximum(np.abs(u) - .030*np.clip(1 - t/.70, 0, 1), -(np.abs(u) - .004*np.clip(1 - t/.4, 0, 1)))
        cup = np.maximum(np.maximum(r, p[:, 2] - .009), -frog)
        g = smax(g, -cup, .003)
    g = smax(g, -p[:, 2], .0035)
    f = f.copy(); f[i] = g; return f

def relief(P):
    """signed sculpt relief (m): used to tint grooves and ridges very slightly"""
    P = np.array(P, float); P[:, 0] = np.abs(P[:, 0]); add = np.zeros(len(P))
    for pts, amps, sig in STROKES:
        i = cull(P, pts, 3.2*sig)
        if len(i):
            d, w = seg_dist(P[i], pts, amps); add[i] += w*np.exp(-d*d/(2*sig*sig))
    return add

def field(P):
    P = np.array(P, float); P[:, 0] = np.abs(P[:, 0])
    f = base(P)
    near = np.nonzero(np.abs(f) < .06)[0]; Q = P[near]; add = np.zeros(len(near))
    for pts, amps, sig in STROKES:
        i = cull(Q, pts, 3.2*sig)
        if len(i):
            d, w = seg_dist(Q[i], pts, amps); add[i] += w*np.exp(-d*d/(2*sig*sig))
    f[near] -= add
    return hoof_ops(P, muzzle_ops(P, eye_ops(P, f)))

def grad(P, e=6e-4):
    g = np.empty_like(P)
    for k in range(3):
        d = np.zeros(3); d[k] = e; g[:, k] = field(P + d) - field(P - d)
    return g/(2*e)
def project(P, it=3, mx=.004):
    P = P.copy()
    for _ in range(it):
        g = grad(P); f = field(P); st = f/np.maximum((g*g).sum(1), .15)
        P -= np.clip(st, -mx, mx)[:, None]*g
    return P

# ---------------------------------------------------------------- polygonise (surface nets on a graded grid)
def axis(segs):
    v = [segs[0][0]]
    for a, b, h in segs:
        n = max(1, round((b - a)/h)); v += list(np.linspace(a, b, n + 1)[1:])
    return np.array(v)
def polygonise(q=1.0):
    X = axis([(.0016, .076, .0032*q), (.076, .122, .0020*q), (.122, .135, .0032*q), (.135, .205, .0050*q), (.205, .36, .0075*q)])
    Y = axis([(-.90, -.69, .0052*q), (-.69, .50, .0075*q), (.50, .72, .0052*q), (.72, .85, .0075*q), (.85, 1.05, .006*q), (1.05, 1.19, .0032*q), (1.19, 1.295, .0021*q), (1.295, 1.55, .0032*q)])
    Z = axis([(-.0045, .024, .0032*q), (.024, .110, .0040*q), (.110, 1.32, .0075*q), (1.32, 1.67, .0034*q), (1.67, 1.785, .0021*q), (1.785, 1.92, .0034*q)])
    n = [len(X), len(Y), len(Z)]; B = 6
    F = np.empty(n, np.float32)
    c = [np.r_[np.arange(0, m, B)] for m in n]
    for i in c[0]:
        sx = slice(i, i + B); bl = []
        for j in c[1]:
            for k in c[2]: bl.append((j, k))
        ctr = np.array([(X[min(i + B//2, n[0]-1)], Y[min(j + B//2, n[1]-1)], Z[min(k + B//2, n[2]-1)]) for j, k in bl])
        fc = base(ctr); pts = []; loc = []
        for (j, k), v in zip(bl, fc):
            sy, sz = slice(j, j + B), slice(k, k + B)
            if abs(v) > .11: F[sx, sy, sz] = v; continue
            g = np.meshgrid(X[sx], Y[sy], Z[sz], indexing='ij'); pts.append(np.stack([a.ravel() for a in g], 1)); loc.append((sy, sz, g[0].shape))
        if pts:
            v = field(np.concatenate(pts)); o = 0
            for sy, sz, sh in loc:
                m = int(np.prod(sh)); F[sx, sy, sz] = v[o:o+m].reshape(sh); o += m
    F = np.concatenate([F[::-1], F]); X = np.r_[-X[::-1], X]
    S = F < 0; A = (X, Y, Z)
    acc = np.zeros(tuple(m - 1 for m in F.shape) + (3,), np.float32); cnt = np.zeros(acc.shape[:3], np.int16)
    quads = []
    for ax in range(3):
        o1, o2 = [a for a in range(3) if a != ax]
        s0 = [slice(None)]*3; s1 = [slice(None)]*3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None)
        e = np.nonzero(S[tuple(s0)] != S[tuple(s1)])
        e = np.array(e); f0 = F[tuple(e)]; e1 = e.copy(); e1[ax] += 1; f1 = F[tuple(e1)]
        t = f0/(f0 - f1); p = np.stack([A[a][e[a]] for a in range(3)], 1).astype(np.float32)
        p[:, ax] += t*(A[ax][e1[ax]] - A[ax][e[ax]])
        ring = []
        for d1, d2 in ((0,0),(1,0),(1,1),(0,1)):
            c_ = e.copy(); c_[o1] -= d1; c_[o2] -= d2
            np.add.at(acc, tuple(c_), p); np.add.at(cnt, tuple(c_), 1); ring.append(c_)
        flip = (S[tuple(e)]) ^ (ax == 1)
        quads.append((ring, flip))
    idx = np.full(cnt.shape, -1, np.int64); m = cnt > 0; idx[m] = np.arange(m.sum())
    V = acc[m]/cnt[m][:, None]; Q = []
    for ring, flip in quads:
        q_ = np.stack([idx[tuple(r)] for r in ring], 1); q_[~flip] = q_[~flip][:, ::-1]; Q.append(q_)
    return V.astype(float), np.concatenate(Q)
