"""Mangana landing shelter. Run: blender -b -t 2 --factory-startup -P build_landing.py   Writes Landing.blend beside this file."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from civilian_lib import *
rng = random.Random(1150)
A, K = start('Landing')
CH = '6F5540'
# ---- roof frame: u = X, v down the slope from the front drip, n normal (0 = highest tile crown)
SL = math.hypot(4.8, .65); c_, s_ = 4.8/SL, .65/SL
def RM(u=0, v=0, n=0):
    M = np.eye(4); M[:3, 0] = (1, 0, 0); M[:3, 1] = (0, c_, -s_); M[:3, 2] = (0, s_, c_)
    M[:3, 3] = np.array([u, -.4, 3.2])+v*M[:3, 1]+n*M[:3, 2]; return M
ztop = lambda y: 3.2-(y+.4)*.65/4.8

# ================= masonry
H = 2.28/9                                             # nine courses to the wall plate
st = Builder('Masonry limestone', 'Limestone'); br = Builder('Brick repairs', 'Red brick'); lw = Builder('Left wall raked limestone', 'Limestone')
CREAM = [hexl(h) for h in ('CDBC98', 'C2AE88', 'D3C6A8', 'B9A683', 'C9B28A')]
LIME = hexl('E6DDC8')
def stonecol(W, base, sea=False):
    """World space: limewash remnants, damp foot, salt and sun bleaching on the seaward (left outside) face."""
    sea = np.where(W[:, 0] < .22, 1., 0.) if sea else np.zeros(len(W))      # bleaching stops at the arris
    C = np.tile(base*rng.uniform(.86, 1.08), (len(W), 1))*(1+.22*nz(W, 9)+.30*nz(W, 27, 1)+.2*nz(W, 61, 5))[:, None]
    C = mix(C, LIME, 1.5*(nz(W, 1.7, 4)+.45*nz(W, 7, 2)+.35*nz(W, 23, 3)+.02+.2*sea))
    top = np.clip((W[:, 2]-1.9)/.8, 0, 1); C = mix(C, LIME, .45*top)
    damp = np.clip((.42-W[:, 2])/.42+.35*nz(W, 4, 8), 0, 1); C = mix(mix(C, hexl('85795C'), .55*damp*(1-sea)), hexl('EAE6DA'), .7*damp*sea)
    return mix(C, hexl('EFE9DB'), .3*sea)
def stone(b, M, lx, ly, lz, leaf=True, sea=False, amp=.0095):
    g = block(lx, ly, lz, .018, max(3, int(lx/.05)), 4 if not leaf else 1, max(2, int(lz/.045)), rng, amp*(1.3 if sea else 1), leaf, 9)
    W = g[0]@M[:3, :3].T+M[:3, 3]; b.add(g, stonecol(W, rng.choice(CREAM), sea), M, uvo=(rng.random()*3, rng.random()*3))
def bricks(M, x0, x1, z0, z1, d, across=1, full=False):
    n = 4; p = (z1-z0)/n
    for k in range(n):
        cu = [x0]; e = .13 if k % 2 else .26
        while cu[-1]+e < x1-.08: cu.append(cu[-1]+e); e = rng.uniform(.24, .29)
        cu.append(x1)
        for a, b in zip(cu, cu[1:]):
            for q in range(across):
                w = d/across; T = np.eye(4); T[:3, 3] = (a+.007, q*w+(.007 if q else rng.uniform(0, .005)), z0+k*p+.007)
                g = block(b-a-.014, w-.007 if across > 1 else w, p-.014, .007, 2, 1, 1, rng, .004, not full, 14)
                W = g[0]; base = hexl(rng.choice(['A8644C', '965240', 'B57458', 'A36B55', '8B4F40']))
                br.add(g, mix(base*(1+.3*nz(W, 16, k+a))[:, None], LIME, .9*nz(W+a, 6, 3)), M@T)
def cuts(a, b):
    out = [a]
    while b-out[-1] > .82: out.append(out[-1]+rng.uniform(.34, .72))
    if b-out[-1] > .6: out.append((out[-1]+b)/2+rng.uniform(-.06, .06))
    return out+[b]
J = .007
def course(b, M, x0, x1, z0, z1, gaps=(), sea=False):
    xs = x0; segs = []
    for g0, g1 in sorted(gaps):
        if g0 > xs+.01: segs.append((xs, g0))
        xs = max(xs, g1)
    if x1 > xs+.01: segs.append((xs, x1))
    for s0, s1 in segs:
        cc = cuts(s0, s1)
        for a, e in zip(cc, cc[1:]):
            h = z1-z0; cut = [z0, z1]                       # a quarter of the coursed blocks are two thinner stones
            if rng.random() < .27 and h < .3 and e-a > .3: cut = [z0, z0+h*rng.uniform(.36, .62), z1]
            for q0, q1 in zip(cut, cut[1:]):
                T = np.eye(4); T[:3, 3] = (a+J, rng.uniform(0, .004), q0+J); stone(b, M@T, e-a-2*J, .10, q1-q0-2*J, True, sea)
def m2(ax, ay, o):
    M = np.eye(4); M[:3, 0] = ax; M[:3, 1] = ay; M[:3, 3] = o; return M
RI = m2((1, 0, 0), (0, 1, 0), (0, 3.64, 0)); RO = m2((-1, 0, 0), (0, -1, 0), (8, 4, 0))
LO = m2((0, -1, 0), (1, 0, 0), (0, 4, 0)); LI = m2((0, 1, 0), (-1, 0, 0), (.36, 0, 0))
inner = {7: [(.36, 1.14)], 6: [(.36, .62)], 5: [(3.46, 4.57)], 4: [(3.81, 4.22)]}          # matches drawing A
outer = {6: [(2.2, 3.1)], 3: [(5.3, 6.0)]}; louter = {6: [(1.5, 2.2)], 3: [(2.3, 2.95)], 8: [(1.2, 1.7)]}
for k in range(12):
    z0, z1 = k*H, (k+1)*H; zb = -.12 if k == 0 else z0
    low = k < 9; endbrick = k in (2, 7)
    qr = .47 if endbrick else (.52 if k % 2 else .34); qc = .56 if k % 2 else .36
    fy = .365 if k < 2 else .295; qf = .46 if endbrick else (.34 if k % 2 else .5)
    if low:
        if endbrick: bricks(RI, 8-qr, 8, z0, z1, .36, 2, True)
        else: stone(st, m2((1, 0, 0), (0, 1, 0), (8-qr+J, 3.64, zb+J)), qr-J, .36, z1-zb-2*J, False)
        # rear left corner, alternating bond
        if k % 2: stone(st, m2((1, 0, 0), (0, 1, 0), (0, 3.64+J, zb+J)), qc-J, .36-J, z1-zb-2*J, False, True)
        else: stone(st, m2((1, 0, 0), (0, 1, 0), (0, 3.40+J, zb+J)), .36, .60-J, z1-zb-2*J, False, True)
        course(st, RI, qc, 8-qr, zb, z1, inner.get(k, ()))
        for g in inner.get(k, ()): bricks(RI, max(g[0], qc), g[1], z0, z1, .10)
        course(st, RO, qr, 8-qc, zb, z1, outer.get(k, ()))
        for g in outer.get(k, ()): bricks(RO, *g, z0, z1, .10)
    if endbrick: bricks(LI, fy, fy+qf, z0, z1, .36, 2, True)
    else: stone(lw, m2((0, 1, 0), (-1, 0, 0), (.36, fy, zb+J)), qf-J, .36, z1-zb-2*J, False, True)
    yb = 3.64 if (k % 2 or not low) else 3.40
    course(lw, LO, 4-yb, 4-fy-qf, zb, z1, louter.get(k, ()), True); course(lw, LI, fy+qf, yb, zb, z1)
    for g in louter.get(k, ()): bricks(LO, *g, z0, z1, .10)
rake = ((0, 0, ztop(0)-.1295/c_), (0, s_, c_), LIME*.9)
st.finish(A); br.finish(A); lw.finish(A, clip=rake)
mo = Builder('Lime mortar core', 'Lime mortar')
def mbox(lo, hi, top=None):
    g = box(lo, hi); V = g[0]
    if top: V[[1, 3, 5, 7], 2] = [top(V[i, 1]) for i in (1, 3, 5, 7)]
    mo.add(g, hexl('CDBF9F'))
mbox((.022, 3.662, -.118), (7.978, 3.978, 2.2785))
mbox((.024, .386, -.116), (.336, 3.68, .37)); mbox((.0225, .316, .358), (.3375, 3.618, 2), lambda y: ztop(y)-.134/c_)
mbox((.026, 3.60, .34), (.334, 3.69, 2.262))        # corner pocket behind the bond

# ================= timber
tb = Builder('Chestnut frame', 'Chestnut wood'); dk = Builder('Roof deck', 'Chestnut wood'); ir = Builder('Iron straps and tether ring', 'Iron')
def timber(p0, p1, w, h, up=(0, 0, 1), b=tb, grey=.35, **k):
    M, L = frame(p0, p1, up); g = beam(L, w, h, rng, **k)
    b.add(g, wood(g[0], CH, rng, g[3] if k.get('fine', True) else None, grey), M, uvo=(rng.random()*4, rng.random()*4))
PX = (.18, 4.0, 7.82); PEG = hexl('5E3D27')
ft = Builder('Post feet', 'Limestone')
for i, x in enumerate(PX):
    g = block(.36, .36, .47, .024, 8, 8, 10, rng, .013); M = np.eye(4); M[:3, 3] = (x-.18, 0, -.12)
    W = g[0]+M[:3, 3]; ft.add(g, stonecol(W, CREAM[i], i == 0), M)
    timber((x, .18, .335), (x, .18, 2.80), .22, .22, (0, 1, 0), step=.10, cham=.02, wob=.010, crack=.014, grey=.5)
    for z in (.455, 2.06):                              # closed square iron straps
        a = .1125
        R = [[(x+sx*q, .18+sy*q, z+dz) for q, dz in ((a-.012, -.024), (a, -.024), (a, .024), (a-.012, .024))] for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
        g = strip(R, None, True); ir.add(g, hexl('3F3833')*(1+.5*nz(g[0], 25))[:, None])
        for t in (-.06, .06): dowel(ir, (x+t, .18-a-.001, z), (0, -1, 0), .008, .012, hexl('4A403A'))
for a, b in ((-.27, 3.9985), (4.0015, 8.27)): timber((a, .18, 2.8575), (b, .18, 2.8575), .20, .155, step=.13, cham=.013, wob=.007, crack=.010, grey=.5)
for a, b in ((-.27, 4.4985), (4.5015, 8.27)): timber((a, 3.82, 2.36), (b, 3.82, 2.36), .18, .16, step=.25)
def brace(p0, p1, face):
    timber(p0, p1, .085, .095, face, step=.08, crack=.007, wob=.006)
    d = np.array(p1, float)-p0; d /= np.linalg.norm(d)
    for q in (np.array(p0)+d*.10, np.array(p1)-d*.10): dowel(tb, q, face, .011, .104, PEG)
for x, sg in ((.18, 1), (4, -1), (4, 1), (7.82, -1)): brace((x+sg*.095, .17, 2.13), (x+sg*.73, .17, 2.80), (0, -1, 0))
for x in PX[1:]: brace((x, .27, 2.14), (x, .86, 2.835), (1, 0, 0))
for x in PX:                                             # pegs of the post head tenons
    for t in (-.05, .05): dowel(tb, (x+t, .18, 2.735), (0, -1, 0), .012, .232, PEG)
rx = [-.23]+[.46+.59*i for i in range(6)]+[4+3.82/7*i for i in range(8)]+[8.23]
for x in rx:
    M = RM(x, 0, -.1705); p = lambda v: M[:3, 3]+v*M[:3, 1]
    timber(p(.065), p(4.80), .085 if x not in PX else .10, .085, step=.34, fine=False, cham=.01, wob=.006, grey=.3)
    dowel(tb, p(.60)+np.array([0, 0, -.02]), (1, 0, 0), .009, .098 if x not in PX else .112, PEG)
nb = 31; bw = (4.80-.025)/nb                             # close deck, one row per board
for i in range(nb):
    joints = [-.345]+sorted(rng.sample([rx[4], rx[6], rx[8], rx[9], rx[11]], 2))+[8.345]
    for a, b in zip(joints, joints[1:]):
        M = RM(0, .025+(i+.5)*bw, -.117); o = M[:3, 3]; w = bw-rng.uniform(.002, .006)
        timber((a+.0015, o[1], o[2]), (b-.0015, o[1], o[2]), w, .020, M[:3, 2], dk, .22, step=.5, fine=False, cham=.0025, wob=.0012)
for u in (-.36, 8.36):
    M = RM(u, 0, -.150); timber(M[:3, 3]+.05*M[:3, 1], M[:3, 3]+4.80*M[:3, 1], .024, .118, step=.3, fine=False, cham=.004, grey=.7, wob=.003)
ft.finish(A); tb.finish(A, sharp=30); dk.finish(A, sharp=30)

# ================= individually laid covers and pans
TL = .44; TP = (SL-.006-.015-TL)/12; TH = .013
TC = ['BC623C', 'B05533', 'C87449', 'A84E32', 'C98258', 'B86A48', '9C4A33', 'C56C40']
def tile(b, u, row, cover):
    h0, h1 = (.071, .080) if cover else (.079, .070); rise = .062 if cover else .046; na = 7
    lift0 = .018 if row == 0 else 0; base = -.105+(.020 if cover else 0)
    sd = rng.uniform(0, 99); yaw = rng.uniform(-.008, .008); chip = rng.random() < .16; ce = rng.choice((0, 1)); cs = rng.choice((0, 1))
    v0 = .015+row*TP+(rng.uniform(-.006, .003) if 0 < row < 12 else 0); R = []; sc = rng.uniform(.95, 1)
    for t in (0, .5, 1):
        hw = h0+(h1-h0)*t; n0 = base+lift0+(.018-lift0)*t; ring = []
        for q, (w, r) in enumerate(((hw, rise*sc), (hw-TH, rise*sc-TH))):
            for i in (range(na) if q == 0 else range(na-1, -1, -1)):
                a = math.pi*i/(na-1); x = w*math.cos(a); y = r*math.sin(a)
                n = n0+y if cover else n0+rise*sc-y
                v = t*TL
                if t != .5:
                    e = .0035*(1+noise.noise(Vector((x*30, sd, t*9)))); near = i if cs else na-1-i
                    if chip and t == ce and near < 2: e += .022*(2-near)/2+.006
                    v += e if t == 0 else -e
                ring.append((x+yaw*(v-TL/2), v, n))
        R.append(ring)
    g = strip(R, 'C'); M = RM(u, v0, 0); W = g[0]+(u, v0, 0)
    C = np.tile(hexl(rng.choice(TC))*rng.uniform(.8, 1.12), (len(W), 1))*(1+.25*nz(W, 11, 2))[:, None]
    C = mix(C, hexl('D9B48E'), .9*nz(W, 5, 6)-.05); C = mix(C, hexl('6E6249'), 1.3*nz(W, 2.6, 9)-(.25 if cover else .02))
    b.add(g, C, M, uvo=(rng.random()*2, rng.random()*2))
cv = Builder('Roof cover tiles', 'Terracotta tile'); pn = Builder('Roof pan tiles', 'Terracotta tile'); CP = (8.8-.166)/40
for r in range(13):
    for i in range(41):
        u = -.317+i*CP; tile(cv, u+rng.uniform(-.002, .002), r, True)
        if i < 40: tile(pn, u+CP/2+rng.uniform(-.002, .002), r, False)
for i in range(41):                                      # lime bedding closes the high front ends
    u = -.317+i*CP; R = []
    for v, k in ((.030, .90), (.036, .98), (.10, .98)):
        R.append([(u+.056*k*math.cos(a), v+.003*math.sin(5*a+i), -.083+.018+.043*k*math.sin(a)) for a in np.linspace(0, math.pi, 9)])
    g = strip(R); mo.add(g, hexl('DDD2BB')*(1+.2*nz(g[0]+u, 40))[:, None], RM())
cv.finish(A); pn.finish(A); mo.finish(A)

# ================= trough
def rrect(x0, x1, y0, y1, r, z, n=20, sd=0, amp=0, dz=None):
    out = []
    for cx, cy, a0, dx, dy, L in ((x1-r, y1-r, 0, -1, 0, x1-x0-2*r), (x0+r, y1-r, 90, 0, -1, y1-y0-2*r), (x0+r, y0+r, 180, 1, 0, x1-x0-2*r), (x1-r, y0+r, 270, 0, 1, y1-y0-2*r)):
        for a in (0, 45, 90):
            t = math.radians(a0+a); out.append((cx+r*math.cos(t), cy+r*math.sin(t), math.cos(t), math.sin(t)))
        nx, ny = math.cos(math.radians(a0+90)), math.sin(math.radians(a0+90))
        for i in range(1, n): out.append((cx+r*nx+dx*L*i/n, cy+r*ny+dy*L*i/n, nx, ny))
    res = []
    for x, y, nx, ny in out:
        d = amp*(.5+.4*noise.noise(Vector((x*7, y*7, z*7+sd)))+.35*noise.noise(Vector((x*26, y*26, z*26+sd)))); res.append((x-nx*d, y-ny*d, z+(dz(x, y) if dz else 0)))
    return res
tr = Builder('Stone water trough', 'Limestone'); X0, X1, Y0, Y1 = .48, 1.66, .70, 1.28
worn = lambda x, y: -.018*math.exp(-((x-1.12)/.17)**2)*(y < .99)-.003*(1+noise.noise(Vector((x*9, y*9, 0))))-.002*(1+noise.noise(Vector((x*40, y*40, 0))))
R = [rrect(X0, X1, Y0, Y1, .035, z, sd=1, amp=.020) for z in [-.12, -.03]+list(np.linspace(.02, .535, 14))]
def inset(i, r, z, **k): return rrect(X0+i, X1-i, Y0+i, Y1-i, r, z, **k)
R += [inset(.004, .035, .558, sd=1, amp=.018, dz=worn), inset(.018, .035, .570, sd=1, amp=.012, dz=worn), inset(.066, .05, .566, amp=.004, dz=worn), inset(.084, .05, .535)]
R += [inset(.084+i, .05, z) for z, i in ((.49, .002), (.35, .006), (.2, .012), (.15, .035))]
g = strip(R); W = g[0]; C = stonecol(W, CREAM[1])
ins = (np.abs(W[:, 0]-1.07) < .511)&(np.abs(W[:, 1]-.99) < .211)
C = np.where((ins&(W[:, 2] < .52))[:, None], mix(hexl('8A8468'), hexl('4F5A41'), .5+nz(W, 8)), C)
C = mix(C, hexl('77764F'), np.where(ins, 0, 1.2*nz(W, 5, 3)-.1)*np.clip(1-W[:, 2]*2, 0, 1)); tr.add(g, C); tr.finish(A)
wa = Builder('Trough water', 'Water')
P = np.array([[(x, y, .476+.0018*noise.noise(Vector((x*9, y*9, 1)))) for y in np.linspace(Y0+.075, Y1-.075, 8)] for x in np.linspace(X0+.075, X1-.075, 15)])
wa.add(sheet_dir(P, .012, (0, 0, 1)), hexl('46564F')); wa.finish(A)

# ================= willow panniers
wl = Builder('Willow panniers', 'Willow')
def basket(cx, cy, z0, rot, seed):
    q = random.Random(seed); NS = 30; a0, b0, a1, b1 = .185, .165, .272, .235; HH = .41
    ca, sa = math.cos(rot), math.sin(rot); M = np.eye(4); M[:2, :2] = [[ca, -sa], [sa, ca]]; M[:3, 3] = (cx, cy, z0)
    ax = lambda t: (a0+(a1-a0)*t**.75, b0+(b1-b0)*t**.75)
    rows = 27
    for r in range(rows):                                # each row passes alternately before and behind the stakes
        t = (r+.5)/rows; z = .012+t*(HH-.04); a, b = ax(t); path = []
        for k in range(NS*2):
            th = math.pi*k/NS; w = .0065*(0 if k % 2 else (1 if (k//2+r) % 2 else -1)); path.append(((a+w)*math.cos(th), (b+w)*math.sin(th), z+.0012*math.sin(3*th+r)))
        g = tube(path, .0045, 5, True, .0083); base = hexl(q.choice(['B58D4D', 'A67C40', 'C39C5C', '9C7440', 'AD854A']))
        wl.add(g, base*(1+.35*nz(g[0], (14, 14, 40), r+seed))[:, None], M)
    for k in range(NS):
        th = 2*math.pi*k/NS; g = tube([(ax(t)[0]*math.cos(th), ax(t)[1]*math.sin(th), .004+t*(HH-.02)) for t in (0, .33, .66, 1)], .0042, 5); wl.add(g, hexl('8E6A38'), M)
    for ph in (0, 1, 2):                                 # plaited rim
        path = [((a1+.004+.007*math.cos(th*13+ph*2.094))*math.cos(th), (b1+.004+.007*math.cos(th*13+ph*2.094))*math.sin(th), HH+.004+.009*math.sin(th*13+ph*2.094)) for th in np.linspace(0, 2*math.pi, 104, endpoint=False)]
        g = tube(path, .0078, 5, True); wl.add(g, hexl('A47A3E')*(1+.3*nz(g[0], 25, ph))[:, None], M)
    g = strip([[(rr*math.cos(t)*a0, rr*math.sin(t)*b0, z) for t in np.arange(30)*math.pi/15] for rr, z in ((1, 0), (1.02, .008), (1, .016))]); wl.add(g, hexl('80602F'), M)
    for i in range(9):
        y = (i-4)*b0*.21; h = a0*math.sqrt(max(.05, 1-(y/b0)**2))*.96; g = tube([(-h, y, .0165), (0, y, .0205), (h, y, .0165)], .007, 5); wl.add(g, hexl('A98247')*q.uniform(.8, 1.1), M)
basket(2.862, 3.27, -.006, 0, 1); basket(3.458, 3.27, -.006, math.pi, 2); basket(3.16, 3.27, .422, .05, 3)
wl.finish(A)

# ================= trestle and saddle kit
tsl = Builder('Saddle trestle', 'Chestnut wood'); CX, CY = 4.89, 2.54
timber((4.44, CY, .8675), (5.34, CY, .8675), .10, .095, b=tsl, step=.12, cham=.012, grey=.5)
def leg(sx, sy, z): t = z/.85; return (CX+sx*(.478-.123*t), CY+sy*(.226-.181*t), z)
for sx in (-1, 1):
    for sy in (-1, 1): timber(leg(sx, sy, -.12), leg(sx, sy, .85), .056, .056, (0, 1, 0), tsl, .5, step=.14, cham=.008, crack=.003, wob=.003)
    a, b = leg(sx, -1, .30), leg(sx, 1, .30); timber((a[0], a[1]-.025, .30), (b[0], b[1]+.025, .30), .035, .05, b=tsl, step=.12, cham=.006, fine=False)
timber((CX-.435, CY, .336), (CX+.435, CY, .336), .045, .035, b=tsl, step=.15, cham=.006, fine=False)
tsl.finish(A)
PATH = [(-.236, .355), (-.222, .45), (-.178, .62), (-.128, .80), (-.088, .888), (-.05, .922), (0, .929), (.05, .922), (.088, .888), (.128, .80), (.178, .62), (.212, .47), (.222, .41)]
cp = catmull(PATH, 200); cl_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(cp, axis=0), axis=1))]); PL = cl_[-1]
cn = np.gradient(cp, axis=0); cn = np.stack([-cn[:, 1], cn[:, 0]], 1); cn /= np.linalg.norm(cn, axis=1)[:, None]    # outward
def over(s, off): return np.array([np.interp(s, cl_, cp[:, i])+off*np.interp(s, cl_, cn[:, i]) for i in (0, 1)])
pad = Builder('Folded indigo saddle pad', ['Indigo wool', 'Cream wool'])
for lay, (o, h, s0, s1) in enumerate(((0, .012, .018, PL-.03), (.0145, .013, 0, PL))):       # folded double
    S = np.unique(np.round(np.concatenate([np.linspace(s0, s1, 40), [.055, .078, .105, .128]]), 4)); XS = np.linspace(4.55+.006*(1-lay), 5.25-.006*(1-lay), 27); P = []
    for x in XS:
        row = []
        for s in S:
            fall = max(0, 1-min(s, PL-s)/.45); f = .005*fall*(1+math.sin(x*27+1.2*(s > PL/2)))
            y, z = over(s, o+f); row.append((x+.004*math.sin(s*14), CY+y, z+.004*math.sin(x*19)*fall))
        P.append(row)
    g = sheet_dir(P, h, (0, 0, 1))
    stripe = [lay == 1 and (.055 <= (S[j]+S[j+1])/2 <= .078 or .105 <= (S[j]+S[j+1])/2 <= .128) for i, j in g[3]]
    C = mix(hexl('35435F')*(1+.3*nz(g[0], (30, 9, 9))+.25*nz(g[0], 34, 2))[:, None], hexl('74808F'), .9*nz(g[0], 6, 5)+.10)
    pad.add(g, C, mi=[int(v) for v in stripe], fcol={i: hexl('DCCFB0') for i, v in enumerate(stripe) if v})
pad.finish(A)
sdl = Builder('Worn leather saddle', 'Saddle leather'); fl = Builder('Flax stitching and lashings', 'Flax cord'); bz = Builder('Bronze girth rings', 'Bronze')
def leather(V, base='6E3C25'):
    C = hexl(base)*(1+.35*nz(V, 13)+.25*nz(V, 37, 2))[:, None]; return mix(C, hexl('A8704A'), 1.1*nz(V, 7, 4)-.05)
SF = np.linspace(.235, PL-.18, 41); sm, sh = (SF[0]+SF[-1])/2, (SF[-1]-SF[0])/2
edge = lambda s: .20*min(1, (1-min(1, abs((s-sm)/sh))**9)**.5+.45)
P = [[(4.90+u*edge(s), CY+over(s, .042)[0], over(s, .042)[1]) for s in SF] for u in np.linspace(-1, 1, 13)]
g = sheet_dir(P, .006, (0, 0, 1)); sdl.add(g, leather(g[0]))
for sgn in (-1, 1):                                      # saddle stitching, two flap edges
    for s in np.arange(SF[0]+.02, SF[-1]-.02, .022):
        if abs(s-sm) < .13: continue
        a, b = over(s, .0485), over(s+.011, .0485); x = 4.90+sgn*(edge(s)-.014)
        fl.add(tube([(x, CY+a[0], a[1]), (x, CY+b[0], b[1])], .0014, 4), hexl('CDB98A'))
zc = lambda y: np.interp(abs(y), [abs(p[0]) for p in PATH[6:]], [p[1] for p in PATH[6:]])+.049
HT = lambda x: .042+.065*max(0, (x-4.98)/.14)**2+.085*max(0, (4.82-x)/.14)**2
R = []
for x in np.linspace(4.685, 5.115, 15):
    w = .118+.015*math.cos((x-4.8)*6); th = np.linspace(0, math.pi, 13)
    R.append([(x, CY+w*math.cos(t), zc(w*math.cos(t))+.010+HT(x)*max(0, math.sin(t))**.8) for t in th]+[(x, CY+w*math.cos(t), zc(w*math.cos(t))-.002) for t in th[::-1]])
g = strip(R, 'C'); sdl.add(g, leather(g[0], '84492C'))
for x, hh, ra, rb in ((5.108, .118, .021, .030), (4.690, .140, .023, .040)):  # raised pommel and cantle
    th = np.linspace(0, math.pi, 17); sn = np.maximum(0, np.sin(th)); path = [(x+(.008 if x > 5 else -.008)*q, CY+.132*math.cos(t), zc(.132*math.cos(t))+.012+hh*q**.9) for t, q in zip(th, sn)]
    g = tube(path, ra*(.65+.35*sn), 9, rb=rb*(.6+.4*sn)); sdl.add(g, leather(g[0], '5C301E'))
for x in (4.80, 5.0):                                    # girth straps end in small bronze rings above the stripes
    for a, b in ((.16, .36), (PL-.36, PL-.13)):
        P = [[(x+dx, CY+over(s, .0525)[0], over(s, .0525)[1]) for s in np.linspace(a, b, 9)] for dx in (-.016, .016)]
        g = sheet_dir(P, .004, (0, -1 if a < .5 else 1, 0)); sdl.add(g, leather(g[0], '4F2A1A'))
        y, z = over(a if a < .5 else b, .055); bz.add(tube([(x+.021*math.cos(t), CY+y, z-.010+.021*math.sin(t)) for t in np.arange(16)*math.pi/8], .0036, 6, True, up=(0, 1, 0)), hexl('A57B42'))
sdl.finish(A); bz.finish(A)
def cordcol(V): return hexl('B79F6E')*(1+.35*nz(V, 45))[:, None]
for x in (4.475, 5.305):                                 # flax lashing on the ends of the trestle head
    pth = [(x+(t*4+i)*.0022-.012, CY+a*.0525, .8675+b*.050) for t in range(3) for i, (a, b) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)])]
    g = tube(pth, .0045, 6); fl.add(g, cordcol(g[0]))

# ================= tether post, ring on the saddling side (-X)
tp = Builder('Tether post', 'Chestnut wood'); TX, TY = 7.42, .80; R = []
tck = lambda j, z: .013*max(0, min(1, .3+2.6*noise.noise(Vector((z*1.6, j*3.7, 2)))))*(z < 1.0) if j in (4, 13, 18, 27) else 0
TZ = [(-.12, .108), (0, .110), (.15, .109), (.3, .110), (.45, .108), (.6, .107), (.7, .105), (.76, .103), (.82, .106), (.92, .109), (.975, .108), (1.015, .100), (1.045, .083), (1.066, .055), (1.08, .022)]
for z in sorted(set(np.round(np.linspace(-.12, .975, 23), 4)) | {p[0] for p in TZ if p[0] > .97}):
    r = float(np.interp(z, *zip(*TZ)))
    ring = []
    for j, a in enumerate(np.arange(32)*math.pi/16):
        q = r-.004*(.5+.5*noise.noise(Vector((math.cos(a)*3, math.sin(a)*3, z*4))))-tck(j, z); ring.append((z, q*math.cos(a), q*math.sin(a)))
    R.append(ring)
g = strip(R); C = wood(g[0], CH, rng, grey=.45, fx=(1.5, 24, 24)); C = C*np.array([1-45*tck(j % 32, z) for j, z in enumerate(g[0][:, 0])])[:, None]; C = mix(C, hexl('9A7B5A'), np.exp(-((g[0][:, 0]-.86)/.09)**2)*.45)
M = np.eye(4); M[:3, :3] = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]; M[:3, 3] = (TX, TY, 0); tp.add(g, C, M); tp.finish(A)
g = tube([(TX+.107*math.cos(t), TY+.107*math.sin(t), .728+.0098*t/(2*math.pi)) for t in np.linspace(0, 10.8*math.pi, 90)], .0055, 6, twist=.05); fl.add(g, cordcol(g[0])); fl.finish(A)
RC = (7.292, .80, .875)                                  # RING CENTRE
th = np.arange(28)*math.pi/14
g = tube([(RC[0]+.002*math.sin(3*t), RC[1]+(.046+.0012*math.sin(5*t))*math.cos(t), RC[2]+(.046+.001*math.cos(4*t))*math.sin(t)) for t in th], .0062+.0007*np.sin(th*5), 8, True, up=(1, 0, 0)); ir.add(g, hexl('554B44')*(1+.4*nz(g[0], 40))[:, None])
stp = catmull([(TX-.06, TY-.013, .921), (7.315, TY-.013, .921), (7.288, TY-.009, .921), (7.281, TY, .921), (7.288, TY+.009, .921), (7.315, TY+.013, .921), (TX-.06, TY+.013, .921)], 24)
ir.add(tube(stp, .0055, 6), hexl('4A413B'))
pl = strip([[(7.3185-dx, TY+a*k, .921+b*k*1.2) for a, b in ((-.026, -.026), (.026, -.026), (.026, .026), (-.026, .026))] for dx, k in ((-.02, 1), (.006, 1), (.009, .86))]); ir.add(pl, hexl('443B36')); ir.finish(A)

# ================= soft bedding, back corners only
sw = Builder('Straw bedding', 'Straw')
for cx0, cx1, y0, sx in ((.365, 1.55, 2.75, 1), (6.62, 7.93, 2.80, -1)):
    nx, ny = 26, 18; P = np.zeros((nx, ny, 3))
    dist = lambda x, y: max(0, (x-cx0 if sx > 0 else cx1-x)/(cx1-cx0))**2.2+max(0, (3.632-y)/(3.632-y0))**2.2
    hz = lambda x, y: .062*max(-.45, 1-dist(x, y)*1.12+.35*noise.noise(Vector((x*3.3, y*3.3, 2)))-(0 if sx > 0 else 1.6*max(0, (x-7.62)/.36)**2))+.012*noise.noise(Vector((x*13, y*13, 5)))
    for i, x in enumerate(np.linspace(cx0, cx1, nx)):
        for j, y in enumerate(np.linspace(y0, 3.632, ny)):
            rimv = i == (nx-1 if sx > 0 else 0) or j == 0 or dist(x, y) > 1.12
            P[i, j] = (x, y, -.02 if rimv else max(-.02, hz(x, y)))
    lo = P.copy(); lo[..., 2] = -.045
    V = np.concatenate([lo.reshape(-1, 3), P.reshape(-1, 3)]); F = sheet(P, .01)[1]
    sw.add((V, F, boxuv(V, F)), mix(hexl('9A8350')*(1+.5*nz(V, (34, 60, 9)))[:, None], hexl('6E6041'), .8*nz(V, 7, 2)))
    n = 0
    while n < 620:
        x, y, a, L = rng.uniform(cx0, cx1), rng.uniform(y0, 3.6), rng.uniform(0, 6.28), rng.uniform(.07, .24)
        if dist(x, y) > rng.uniform(.75, 1.12) or sx < 0 and x > rng.uniform(7.68, 7.93): continue
        q = []
        for t in (-.5, 0, .5):
            xx = min(max(x+t*L*math.cos(a), cx0+.004), 7.98); yy = min(y+t*L*math.sin(a), 3.63); q.append((xx, yy, max(.001, hz(xx, yy))+.004+(.010 if t else .014)*rng.random()))
        q = np.array(q)
        if min(np.linalg.norm(q[0]-q[1]), np.linalg.norm(q[1]-q[2])) < .025: continue
        sw.add(tube(q, rng.uniform(.0014, .0026), 3), hexl(rng.choice(['CDB67C', 'B89C62', 'DAC794', 'A08655']))); n += 1
sw.finish(A)

# ================= collision
U = 'UCX_Landing_'
for i, x in enumerate(PX, 1):
    hbox(K, f'{U}Foot_{i:02}', (x-.18, 0, -.12), (x+.18, .36, .35)); hbox(K, f'{U}Post_{i:02}', (x-.11, .07, .35), (x+.11, .29, 2.78))
hbox(K, U+'RearWall_01', (0, 3.64, -.12), (8, 4, 2.28))
hbox(K, U+'LeftWallLow_01', (0, .36, -.12), (.36, 3.64, .36)); hull(K, U+'LeftWallHigh_01', [(x, y, z) for x in (0, .36) for y in (.295, 3.64) for z in (.36, ztop(y)-.1295/c_)])
hbox(K, U+'FrontBeam_01', (-.27, .08, 2.78), (8.27, .28, 2.935)); hbox(K, U+'RearPlate_01', (-.27, 3.73, 2.28), (8.27, 3.91, 2.44))
hbox(K, U+'Roof_01', (-.40, .015, -.128), (8.40, SL-.006, 0), RM())
for i, x in enumerate(rx, 1): hbox(K, f'{U}Rafter_{i:02}', (x-.0425, .065, -.213), (x+.0425, 4.80, -.128), RM())
bs = [((x+s*.095, .17, 2.13), (x+s*.73, .17, 2.80)) for x, s in ((.18, 1), (4, -1), (4, 1), (7.82, -1))]+[((x, .27, 2.14), (x, .86, 2.835)) for x in PX[1:]]
for i, (a, b) in enumerate(bs, 1):
    M, L = frame(a, b, (0, -1, 0) if i < 5 else (1, 0, 0)); hbox(K, f'{U}Brace_{i:02}', (0, -.0425, -.0475), (L, .0425, .0475), M)
hbox(K, U+'Trough_01', (X0, Y0, -.12), (X1, Y1, .57))
for i, (x, z) in enumerate(((2.862, 0), (3.458, 0), (3.16, .422)), 1): hcyl(K, f'{U}Pannier_{i:02}', x, 3.27, .20, .285, z, z+.424, 12, .87)
hbox(K, U+'TrestleHead_01', (4.44, 2.49, .82), (5.34, 2.59, .915))
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1)), 1):
    M, L = frame(leg(sx, sy, -.12), leg(sx, sy, .85), (0, 1, 0)); hbox(K, f'{U}TrestleLeg_{i:02}', (0, -.028, -.028), (L, .028, .028), M)
hull(K, U+'SaddlePad_01', [(x, CY+y, z) for x in (4.55, 5.25) for y, z in ((-.285, .35), (.275, .40), (-.13, .95), (.13, .95), (-.06, .985), (.06, .985))])
hull(K, U+'Saddle_01', [(x, CY+y, z) for x, h in ((4.63, 1.19), (5.165, 1.165)) for y, z in ((-.17, .93), (.17, .93), (-.09, h-.02), (.09, h-.02), (0, h))])
hcyl(K, U+'TetherPost_01', TX, TY, .11, .11, -.12, 1.08)
bpy.context.scene['tether_ring_centre_m'] = RC
save(os.path.join(HERE, 'Landing.blend'), K)
