"""Market rest stop. Run: blender -b -t 2 --factory-startup -P build_market.py   Writes Market.blend beside this file."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from civilian_lib import *
rng = random.Random(1151); A, K = start('Market'); PW = '7C6650'; GB = -.10
CORN = [(.13, .13), (3.07, .13), (3.07, 3.07), (.13, 3.07)]
UP = np.eye(4); UP[:3, :3] = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]       # local X becomes world Z
Z3 = lambda z: np.array([0, 0, z])
# ---- worked stone pads
pd = Builder('Worked stone pads', 'Limestone')
for x, y in CORN:
    g = block(.26, .26, .30, .018, 7, 7, 8, rng, .012); M = np.eye(4); M[:3, 3] = (x-.13, y-.13, GB); W = g[0]+M[:3, 3]
    C = hexl(rng.choice(['CDBC98', 'C2AE88', 'D3C6A8']))*(1+.25*nz(W, 10)+.3*nz(W, 29, 2)+.2*nz(W, 63, 4))[:, None]; C = mix(C, hexl('E6DDC8'), 1.2*nz(W, 5, 4)); C = mix(C, hexl('85795C'), .6*np.clip(1-W[:, 2]/.12+.5*nz(W, 8), 0, 1)); pd.add(g, C, M)
pd.finish(A)
# ---- slender poles: wander under a centimetre, true at both ends
wd = Builder('Canopy poles and hitch rail', 'Peeled pole wood')
def pole(M, L, r, seed, sides=24, step=.07, wander=.009, taper=.06, dome=.012, knots=4):
    q = random.Random(seed); kn = [(q.uniform(.25, L-.35), q.uniform(0, 6.28)) for _ in range(knots)]; R = []; ck = []; sel = {q.randrange(sides) for _ in range(4)}
    chk = lambda j, x: .13*max(0, min(1, 3*noise.noise(Vector((x*1.6, j*2.9, seed*1.7)))))*(.02 < x < L-.03) if j in sel else 0   # drying checks
    xs = [0]+list(np.linspace(.01, L-dome, int(L/step)))+[L]
    for i, x in enumerate(xs):
        e = math.sin(math.pi*x/L); cx, cy = [wander*1.6*e*noise.noise(Vector((x*1.1, seed*3.3+o, .4))) for o in (0, 7)]; rr = r*(1-taper*x/L)*(1 if 0 < i < len(xs)-1 else .80); ring = []
        for j in range(sides):
            a = 2*math.pi*j/sides; b = 1-.05*(.5+.5*noise.noise(Vector((math.cos(a)*2, math.sin(a)*2+seed, x*2.3))))
            for kx, ka in kn: b += .10*math.exp(-((x-kx)/.045)**2)*max(0, math.cos(a-ka))**6
            k_ = chk(j, x); b = min(b, 1.03)-k_; ck.append(k_); ring.append((x, cx+rr*b*math.cos(a), cy+rr*b*math.sin(a)))
        R.append(ring)
    g = strip(R); C = wood(g[0], PW, q, grey=.4, fx=(1.3, 30, 30)); C = C*(1-4.6*np.array(ck))[:, None]
    for kx, ka in kn:
        d = ((g[0][:, 0]-kx)/.028)**2+((g[0][:, 1]-r*math.cos(ka))/.02)**2+((g[0][:, 2]-r*math.sin(ka))/.02)**2; C = C*(1-.6*np.exp(-d))[:, None]
    wd.add(g, C, M, uvo=(q.random()*3, q.random()*3))
def at(x, y, z): M = UP.copy(); M[:3, 3] = (x, y, z); return M
for i, (x, y) in enumerate(CORN): pole(at(x, y, .185), 2.85-.185, .0485, i+1)
# ---- hitch rail
for i, y in enumerate((.64, 2.56)): pole(at(.48, y, GB), 1.08-GB, .077, i+11, 24, .06, .003, .03, .018, 2)
M, L = frame((.48, .60, 1.0), (.48, 2.60, 1.0)); pole(M, L, .0485, 21, 24, .06, .006, .02)
for y in (.64, 2.56): dowel(wd, (.48, y, 1.0), (1, 0, 0), .011, .172, hexl('5E4228'))
fl = Builder('Flax lashings and bolt rope', 'Flax cord')
def cord(path, r=.006, loop=False, twist=.045): g = tube(path, r, 6, loop, twist=twist); fl.add(g, hexl('B79F6E')*(1+.35*nz(g[0], 45))[:, None])
for y in (.745, 2.455): cord([(.48+.0535*math.cos(t), y+.0115*t/6.283-.025, 1+.0535*math.sin(t)) for t in np.linspace(0, 4.4*2*math.pi, 62)], .0055)
# ---- canopy: closed 4 mm flax sheet, warped between four ties
C0, C1 = .205, 2.995; SPAN = C1-C0
def flex(s, t):
    a, b = 4*s*(1-s), 4*t*(1-t); bow = .085
    x = C0+SPAN*s+bow*b*(1-2*s); y = C0+SPAN*t+bow*a*(1-2*t)
    z = 2.74-(.378*a*(1-b)+.31*b*(1-a)+.352*a*b); f = min(a, b)
    for cx, cy in ((0, 0), (1, 0), (1, 1), (0, 1)):                  # tension creases radiating from the ties
        dx, dy = abs(s-cx), abs(t-cy); d = math.hypot(dx, dy); z += .009*math.sin(math.atan2(dy, dx)*11+cx*2+cy)*min(1, d*4)*math.exp(-(d/.33)**2)
    z += .012*noise.noise(Vector((x*1.2, y*1.2, 3.0)))*min(1, f*4)
    e = min(s, 1-s, t, 1-t); along = x if min(t, 1-t) < min(s, 1-s) else y
    z += .0075*math.sin(along*21+1.3*math.sin(along*5))*math.exp(-e/.035)*min(1, max(0, max(a, b)-.12)*2)   # stilled flutter at the hem
    return np.array([x, y, max(z, 2.346)])
SB = [.024, .040, .053, .069]; XT = SB+[1-v for v in SB]+[.011, .989]
def grid(extra): return np.array(sorted([v for v in np.linspace(0, 1, 57) if all(abs(v-e) > .005 for e in extra)]+extra))
GS, GT = grid(XT), grid([.011, .989])
P = np.array([[flex(s, t) for t in GT] for s in GS]); cl = Builder('Flax canopy', ['Flax cloth', 'Madder flax']); g = sheet_dir(P, .004, (0, 0, 1))
def striped(i):
    m = (GS[i]+GS[i+1])/2; m = min(m, 1-m); return SB[0] < m < SB[1] or SB[2] < m < SB[3]
mi = [int(striped(i)) for i, j in g[3]]; V = g[0]
C = hexl('D3C096')*(1+.12*nz(V, (55, 3, 3))+.12*nz(V, (3, 55, 3), 2))[:, None]; C = mix(C, hexl('A98D5C'), .8*nz(V, 1.9, 5)-.08); C = mix(C, hexl('EADFC2'), .8*nz(V, 2.4, 9))
fc = {k: hexl('963829')*(1+.35*noise.noise(Vector(V[g[1][k][0]]*6))) for k, v in enumerate(mi) if v}; cl.add(g, C, mi=mi, fcol=fc)
# turned selvedges: a second narrow layer above and below the hem, with visible hand stitches
def rim(q, d, off):
    k = int(q) % 4; f = min(max(q-int(q), d), 1-d); s, t = [(f, d), (1-d, f), (1-f, 1-d), (d, 1-f)][k]
    e = 1e-3; s0, t0 = min(s, 1-e), min(t, 1-e); n = np.cross(flex(s0+e, t0)-flex(s0, t0), flex(s0, t0+e)-flex(s0, t0)); return flex(s, t)+n/np.linalg.norm(n)*off
for side in range(4):
    Q = [side+f for f in (GT if side % 2 else GS) if .010 < f < .990]       # same rows as the cloth, so the layers stay parallel
    for o, up in ((.0045, 1), (-.0008, -1)):
        H_ = [[rim(q, d, o) for d in (.0004, .0055, .0109)] for q in Q]; gg = sheet_dir(H_, .0025, (0, 0, up)); cl.add(gg, hexl('C2AB7C')*(1+.25*nz(gg[0], 14, o))[:, None])
        zz = .0076 if up > 0 else -.0039
        for q in np.arange(side+.014, side+.982, .0125): fl.add(tube([rim(q, .0076, zz), rim(q+.0055, .0088, zz)], .0013, 4), hexl('8D6E42'))
    cord([rim(q, 0, .002) for q in np.linspace(side, side+1-1e-5, 110)], .0058, twist=.05)                 # bolt rope
cl.finish(A)
# ---- lashings, corner loops and toggle pins
pins = Builder('Canopy toggle pins', 'Peeled pole wood')
for i, (px, py) in enumerate(CORN):
    d = np.array([1.6-px, 1.6-py, 0]); d /= np.linalg.norm(d); sd = np.array([-d[1], d[0], 0]); base = math.atan2(d[1], d[0]); c = np.array([px, py, 0])
    cord([c+np.array([.0535*math.cos(base+t), .0535*math.sin(base+t), 2.712+.0118*t/6.283]) for t in np.linspace(0, 5*2*math.pi, 74)], .006)
    s, t = [(0, 0), (1, 0), (1, 1), (0, 1)][i]; tip = flex(s, t); eye = flex(abs(s-.013), abs(t-.013))
    a, b = c+d*.050+Z3(2.765), c+d*.050+Z3(2.722)
    for k in (-1, 1): cord(catmull([a+sd*.012*k, tip+sd*.014*k+Z3(.014), eye+sd*.013*k+Z3(.016)], 12), .005)
    cord([eye+sd*.013*math.cos(q)+Z3(.017*math.sin(q)+.002) for q in np.arange(16)*math.pi/8], .005, True)
    cord(catmull([b, tip*.5+b*.5+Z3(-.012), eye+Z3(-.013)], 10), .005)
    m = eye+Z3(.024); g = tube([m-sd*.045, m-sd*.02, m+sd*.02, m+sd*.045], [.006, .009, .009, .006], 7); pins.add(g, hexl('6B4B2E'))
    o = np.array([math.cos(base+2.4), math.sin(base+2.4), 0]); e = c+.056*o
    cord(catmull([e+Z3(2.74), e+o*.016+Z3(2.715), e+o*.012+Z3(2.66), e+o*.018+Z3(2.60)], 14), .0045)     # knot tail on the outside of the pole
for q in (.05, .07, .93, 1.06, 2.05, 2.94, 3.07, 3.95):               # loose hem threads near the raised corners only
    p = rim(q, 0, 0); fl.add(tube(catmull([p, p+(.008, -.004, -.02), p+(.003, .006, -.045)], 6), .0011, 4), hexl('CDB98A'))
fl.finish(A); wd.finish(A); pins.finish(A)
# ---- glazed bowl: foot is carried below grade for the slight slope
bw = Builder('Earthenware water bowl', ['Glazed earthenware', 'Raw earthenware']); BX, BY = .48, 1.60; N = 48; AN = np.arange(N)*2*math.pi/N
prof = [(.115, GB), (.120, 0), (.128, .012), (.124, .026), (.150, .045), (.197, .080), (.236, .125), (.259, .170), (.269, .215), (.270, .252), (.279, .270), (.2885, .284), (.286, .297), (.274, .300), (.257, .288), (.252, .262), (.250, .220), (.240, .170), (.218, .125), (.180, .080), (.130, .055), (.06, .046)]
dip = lambda a: .55*math.sin(a*2+1)+.35*math.sin(a*5)      # hand-dipped glaze line follows ring 6
def pr(i, a):
    r, z = prof[i]
    if i == 6:
        w = dip(a)*.7; r1, z1 = prof[7 if w > 0 else 5]; r += (r1-r)*abs(w); z += (z1-z)*abs(w)
    return r, z
g = strip([[(BX+r*(1+.005*math.sin(2*a+.7))*math.cos(a), BY+r*(1-.004*math.sin(3*a))*math.sin(a), z) for a in AN for r, z in [pr(i, a)]] for i in range(len(prof))]); mi = []; cols = {}
for k, f in enumerate(g[1]):
    c = g[0][list(f)].mean(0); i = f[0]//N if len(f) == 4 else 99
    glazed = c[2] > 0 and i > 5; mi.append(0 if glazed else 1)
    if not glazed: cols[k] = hexl('A8745A')*(.7 if c[2] < .04 else 1)
W = g[0]; C = mix(hexl('86492C')*(1+.3*nz(W, 12)+.2*nz(W, 40, 1))[:, None], hexl('54381F'), .9*nz(W, (9, 9, 2.5), 3)+.1); bw.add(g, C, mi=mi, fcol=cols); bw.finish(A)
wa = Builder('Bowl water', 'Water')
wa.add(strip([[(BX+r*math.cos(a), BY+r*math.sin(a), z+(.0012*math.sin(r*60+a) if z > .235 else 0)) for a in AN] for r, z in ((.06, .228), (.2495, .228), (.2525, .240), (.20, .240), (.13, .240), (.05, .240))]), hexl('46564F')); wa.finish(A)
# ---- collision
U = 'UCX_Market_'
for i, (x, y) in enumerate(CORN, 1):
    hbox(K, f'{U}Pad_{i:02}', (x-.13, y-.13, GB), (x+.13, y+.13, .20)); hcyl(K, f'{U}Pole_{i:02}', x, y, .05, .05, .20, 2.85, 8)
for i, y in enumerate((.64, 2.56), 1): hcyl(K, f'{U}HitchPost_{i:02}', .48, y, .08, .08, GB, 1.08, 10)
hull(K, U+'HitchRail_01', [(.48+.05*math.cos(a), y, 1+.05*math.sin(a)) for y in (.70, 2.50) for a in np.arange(8)*math.pi/4])
hcyl(K, U+'Bowl_01', BX, BY, .125, .285, GB, .30, 16)
for i in range(4):
    for j in range(4): hull(K, f'{U}Canopy_{i*4+j+1:02}', [flex(s, t)+Z3(h) for s in np.linspace(i/4, (i+1)/4, 4) for t in np.linspace(j/4, (j+1)/4, 4) for h in (0, .01)])
save(os.path.join(HERE, 'Market.blend'), K)
