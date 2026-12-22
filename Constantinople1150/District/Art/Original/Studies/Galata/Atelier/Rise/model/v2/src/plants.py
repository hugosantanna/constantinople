"""Rise planting prototypes. Tint RGB multiplies the atlas; Tint alpha is the wind weight (0 root, 1 tip) on every leaf and blade."""
from floor import *
ATL = np.array([0, .5])
def tussock(seed, blades, wide, H, dry, lod=0, heads=0, lean=.5, tone=1., bw=1.):
    """Wind-combed grass clump. Local +X is downwind. Slots: 0 green, 1 straw."""
    rng = np.random.default_rng(seed); b = Buf(); m = {0: blades, 1: max(16, blades//3), 2: max(7, blades//11)}[lod]; fat = {0: 1., 1: 2.0, 2: 4.4}[lod]
    a = rng.uniform(0, 6.283, m); rr = wide*.5*rng.random(m)**.62; base = np.stack([np.cos(a)*rr*rng.uniform(.75, 1.1, m), np.sin(a)*rr*.82, np.full(m, -.02)], 1); u = rr/(wide*.5)
    h = H*rng.uniform(.42, 1., m)*(1-.45*u**2); g = a*.0+np.where(rng.random(m) < .55, rng.normal(0, .7, m), a+rng.normal(0, .5, m)); d = np.stack([np.cos(g), np.sin(g), 0*g], 1); L = h*(lean*rng.uniform(.5, 1.5, m)+.35*u); w = rng.uniform(.0015, .0031, m)*fat*bw; isdry = rng.random(m) < dry; k = rng.uniform(.68, 1.12, m)*tone
    n = np.stack([-d[:, 1], d[:, 0], 0*g], 1); tw = rng.uniform(-.5, .5, m)[:, None]; T = [0, .45, .8, 1.] if lod == 0 else [0, .62, 1.]; V = []
    for t in T:
        z = h*(1.25*t-.30*t**3)/.95*np.ones(m); p = base+d*(L*t**1.9)[:, None]+UP*z[:, None]; ww = w*(1-.78*t**1.8)
        if t == 1.: V.append(p[:, None])
        else: q = (n*np.cos(tw*t*2)+d*np.sin(tw*t*2))*ww[:, None]; V.append(np.stack([p-q, p+q], 1))
    v = np.concatenate(V, 1); nv = v.shape[1]; seg = len(T)-2; F = []; UVc = []; yy = np.array(T)*.9+.05
    for i in range(seg): F += [2*i, 2*i+1, 2*i+3, 2*i, 2*i+3, 2*i+2]; UVc += [(.10, yy[i]), (.30, yy[i]), (.30, yy[i+1]), (.10, yy[i]), (.30, yy[i+1]), (.10, yy[i+1])]
    F += [2*seg, 2*seg+1, 2*seg+2]; UVc += [(.10, yy[seg]), (.30, yy[seg]), (.20, .95)]; F = np.array(F); UVc = np.array(UVc)*.5+ATL
    flex = np.array([t for t in T[:-1] for _ in (0, 1)]+[1.])
    for s, mat in ((~isdry, 0), (isdry, 1)):
        q = np.flatnonzero(s); M = len(q)
        if not M: continue
        col = np.array([.98, .86, .62] if mat else [.80, .88, .50])*k[q, None]; c = np.concatenate([np.repeat(col[:, None], nv, 1)*(.62+.45*flex)[None, :, None], np.repeat(flex[None, :, None], M, 0)], 2)
        b.add(v[q].reshape(-1, 3), (F[None]+(np.arange(M)*nv)[:, None]).ravel(), np.full(M*len(F)//3, 3), np.tile(UVc, (M, 1)), mat, np.clip(c, 0, 1).reshape(-1, 4), False)
    for i in range(heads if lod == 0 else heads//2 if lod == 1 else heads//5):
        a = rng.uniform(0, 6.28); r0 = wide*.34*math.sqrt(rng.random()); p0 = np.array([math.cos(a)*r0, math.sin(a)*r0, -.01]); hh = H*rng.uniform(.86, 1.22); g = rng.normal(0, .55); d = np.array([math.cos(g), math.sin(g), 0]); k = rng.uniform(.82, 1.1); t = np.linspace(0, 1, 5)[:, None]; P = p0+d*(.30*hh*t**2.4)+UP*hh*(t-.05*t**3); wd = .0009*fat; col = (.96*k, .84*k, .58*k)
        tube(b, P, np.array([1.2, 1.1, 1, .9, .7])*wd, 3, 1, .3, lambda v, hh=hh, col=col: np.column_stack([np.tile(np.array(col)*.95, (len(v), 1)), np.clip(v[:, 2]/hh, 0, 1)]))
        spk = 11 if lod == 0 else 4 if lod == 1 else 2
        for j in range(spk):   # overlapping spikelets, a soft catching edge for the low sun
            f = .74+.25*j/max(spk-1, 1); p = p0+d*(.30*hh*f**2.4)+UP*hh*(f-.05*f**3); q = j*2.4+a; e = unit(np.array([math.cos(q)*.45, math.sin(q)*.45, 1.])+d*.4); ln = (.030-.012*(f-.74)/.25)*(1 if lod == 0 else 1.9 if lod == 1 else 2.8); mm = unit(np.cross(e, [math.cos(q+1), math.sin(q+1), .1]))*.0036*(1 if lod == 0 else 1.7 if lod == 1 else 2.7)
            b.add([p, p+e*ln*.45+mm, p+e*ln, p+e*ln*.45-mm], [0, 1, 2, 0, 2, 3], [3, 3], np.array([[.1, .1], [.3, .5], [.2, .9], [.1, .1], [.2, .9], [.1, .5]])*.5+ATL, 1, (*np.minimum(np.array(col)*1.02, 1), f), False)
    return b
def mat_(seed, blades, H, rad, dry, lod=0, tone=1.):
    """Broken low turf: short bent blades in an irregular lobed footprint."""
    rng = np.random.default_rng(seed); m = {0: blades, 1: max(24, blades//4), 2: max(9, blades//15)}[lod]; fat = {0: 1., 1: 2.2, 2: 5.}[lod]; b = Buf()
    a = rng.uniform(0, 6.283, m); r0 = rad*np.sqrt(rng.random(m))*(.80+.20*np.sin(3*a+seed)*np.cos(2*a-seed)); hole = np.sin(9*np.cos(a)*r0/rad+seed)*np.sin(8*np.sin(a)*r0/rad+2*seed) > .62; keep = ~hole; a, r0 = a[keep], r0[keep]; m = len(a)
    h = H*rng.uniform(.35, 1., m)*(1.05-.5*r0/rad); g = np.where(rng.random(m) < .5, rng.normal(0, .9, m), rng.uniform(0, 6.28, m)); d = np.stack([np.cos(g), np.sin(g), 0*g], 1); n = np.stack([-d[:, 1], d[:, 0], 0*g], 1)*(rng.uniform(.0015, .0030, m)*fat)[:, None]; p = np.stack([np.cos(a)*r0, np.sin(a)*r0, np.full(m, -.015)], 1); L = (h*rng.uniform(.4, 1.5, m))[:, None]
    q1 = p+d*L*.40+UP*(h*.78)[:, None]; q2 = p+d*L+UP*(h*rng.uniform(.6, 1.05, m))[:, None]; v = np.stack([p-n, p+n, q1+n*.8, q1-n*.8, q2], 1); F = np.array([0, 1, 2, 0, 2, 3, 3, 2, 4]); u = np.array([[.1, .05], [.3, .05], [.3, .6], [.1, .05], [.3, .6], [.1, .6], [.1, .6], [.3, .6], [.2, .95]])*.5+ATL; fx = np.array([0, 0, .7, .7, 1.]); dr = rng.random(m) < dry; k = rng.uniform(.62, 1.08, m)*tone
    for s, mt in ((~dr, 0), (dr, 1)):
        q = np.flatnonzero(s); M = len(q)
        if not M: continue
        col = np.array([.94, .82, .60] if mt else [.72, .82, .48])*k[q, None]; c = np.concatenate([np.repeat(col[:, None], 5, 1)*(.60+.45*fx)[None, :, None], np.repeat(fx[None, :, None]*.45, M, 0)], 2); b.add(v[q].reshape(-1, 3), (F[None]+(np.arange(M)*5)[:, None]).ravel(), np.full(M*3, 3), np.tile(u, (M, 1)), mt, np.clip(c, 0, 1).reshape(-1, 4), False)
    return b
def scrub(seed, twigs, rad, H, lod=0):
    """Low grey-green thyme and burnet cushion with dark interior. Slots: 0 stem, 1 leaf."""
    rng = np.random.default_rng(seed); b = Buf(); m = {0: twigs, 1: twigs//2, 2: twigs//5}[lod]
    for i in range(m):
        a = i*2.39996+rng.uniform(-.3, .3); u = math.sqrt((i+.5)/m); R = rad*u*rng.uniform(.8, 1.); top = H*(1-.72*u*u)*rng.uniform(.72, 1.); e = np.array([math.cos(a)*R, math.sin(a)*R, max(top, .03)]); s = e*[.25, .25, 0]+[0, 0, -.02]; mid = (s+e)*.5+[0, 0, .18*H]; P = np.array([s, mid, e])
        if lod < 2: tube(b, P, [.0032, .0024, .0010], 3, 0, .3, (.62, .52, .44, 0))
        k = {0: 13, 1: 7, 2: 4}[lod]
        for j in range(k):
            t = .30+.70*(j+.5)/k; p = (1-t)**2*s+2*t*(1-t)*mid+t*t*e; g = rng.uniform(0, 6.28); d = np.array([math.cos(g), math.sin(g), rng.uniform(.1, .9)]); v, f, sz, uv = leaf('hornbeam', 1, rng.uniform(.018, .034)*{0: 1, 1: 1.7, 2: 3.4}[lod], .3, .2); tn = rng.uniform(.5, .86)*(.55+.45*t)
            b.add(v@frame(d, UP+rng.normal(0, .4, 3)).T+p, f, sz, uv[f], 1, (.66*tn, .76*tn, .66*tn, .3*t), False)
    return b
def fartree(seed, kind, lod):
    """Skyline crown normalised to radius 1 and top 1. Dark connected core, broken sunlit rim, sunk stem. Slots: 0 bark, 1 leaf mass."""
    rng = np.random.default_rng(seed); b = Buf(); cyp = kind.startswith('cyp'); n = {0: 620, 1: 190, 2: 52}[lod] if not cyp else {0: 520, 1: 150, 2: 40}[lod]; big = {0: 1., 1: 1.75, 2: 3.1}[lod]
    if cyp:
        age = {'cyp_slim': (.82, .10, 0), 'cyp_full': (1., .14, 0), 'cyp_split': (.95, .12, 1), 'cyp_old': (.98, .24, 0)}[kind]
        t = rng.random(n)**.86; prof = np.sin(np.clip(t, 0, 1)**.62*math.pi)**.72*(1-.28*t)*age[0]+.02; a = rng.uniform(0, 6.283, n); rr = prof*rng.uniform(.62, 1., n)*(1-age[1]*(vnoise(np.column_stack([a*1.4, t*9]), 1., seed) > .62)); z = .075+t*.90; ox = np.zeros(n)
        if age[2]: up = z > .62; side = np.where(np.cos(a) > 0, 1, -1); ox = np.where(up, side*.24*(z-.62)/.35, 0); rr = np.where(up, rr*.72, rr); z = np.where(up & (side < 0), .62+(z-.62)*.80, z)
        c = np.stack([np.cos(a)*rr+ox, np.sin(a)*rr, z], 1); out = np.stack([np.cos(a), np.sin(a), 0*a+.25], 1); size = np.full(n, .30*big)*rng.uniform(.6, 1.2, n)*(.45+.55*prof); stretch = 1.9; hs = .16
        cores = [(0, 0, .46, .60, .43)]; tr = [(0, 0)]
    else:
        L = {'olive': [(0, 0, .66, .62, .28), (.42, .16, .58, .48, .22), (-.44, -.12, .60, .46, .24), (.05, -.46, .55, .44, .20)], 'round': [(0, .05, .70, .66, .27), (.38, -.2, .56, .50, .22), (-.38, .14, .56, .52, .24), (.02, .42, .52, .48, .20), (-.08, -.42, .54, .46, .20)],
             'spread': [(-.42, 0, .74, .50, .20), (.40, .12, .70, .54, .21), (.02, -.36, .78, .48, .18), (.05, .38, .66, .46, .18), (-.05, 0, .60, .55, .20)], 'gap': [(-.36, .10, .78, .46, .19), (.46, -.08, .62, .42, .19), (-.08, -.40, .54, .42, .17), (.12, .36, .50, .40, .16)], 'twin': [(-.44, .06, .70, .50, .27), (.42, -.10, .62, .50, .25), (0, .2, .48, .42, .18)]}[kind]
        L = np.array(L); L[:, :2] += rng.normal(0, .05, (len(L), 2)); w = L[:, 3]**2; j = rng.choice(len(L), n, p=w/w.sum()); d = unit(rng.normal(0, 1, (n, 3))+[0, 0, .22]); wob = .86+.26*vnoise(d[:, :2]*2.2+L[j, :2]*7, 1., seed)+.0*n
        c = L[j, :3]+d*np.stack([L[j, 3], L[j, 3], L[j, 4]], 1)*(wob*rng.uniform(.80, 1.02, n))[:, None]; out = d; size = np.full(n, .24*big)*rng.uniform(.55, 1.25, n); stretch = 1.; hs = .30; cores = L; tr = [(-.2, .02), (.2, -.04)] if kind == 'twin' else [(0, 0)]
    # connected shade mass
    k = {0: (7, 10), 1: (5, 7), 2: (4, 5)}[lod]
    for (x, y, z, r, hz) in cores:
        ph = np.linspace(-1.5, 1.5, k[0]); th = np.arange(k[1])*2*math.pi/k[1]; V = np.array([[x+math.cos(p)*math.cos(q)*r*.78*(1 if not cyp else (1-.35*math.sin(p))), y+math.cos(p)*math.sin(q)*r*.78*(1 if not cyp else (1-.35*math.sin(p))), z+math.sin(p)*hz*.84] for p in ph for q in th])*1.; V[:, :2] *= (1+.10*np.sin(V[:, 2:3]*21+seed)); i, q = np.meshgrid(np.arange(k[0]-1), np.arange(k[1]), indexing='ij'); i, q = i.ravel(), q.ravel(); q1 = (q+1) % k[1]; F = np.stack([i*k[1]+q, i*k[1]+q1, (i+1)*k[1]+q1, (i+1)*k[1]+q], 1)
        s = .50+.22*(V[:, 2]-V[:, 2].min())/max(np.ptp(V[:, 2]), .01); b.add(V, F.ravel(), np.full(len(F), 4), np.tile(np.array([[.1, .1], [.4, .1], [.4, .4], [.1, .4]]), (len(F), 1)), 1, np.column_stack([s*.62, s*.72, s*.52, 0*s]), True, 2)
    # leaf masses: bent irregular pentagons facing outward
    f = frame(np.cross(out, rng.normal(0, 1, (n, 3))), out+rng.normal(0, .42, (n, 3))); g = np.arange(5)*2*math.pi/5; base = np.stack([np.cos(g)*np.array([1, .72, 1.05, .8, .95]), np.sin(g)*np.array([.9, 1., .75, 1.05, .8]), [.05, -.16, .02, -.12, -.2]], 1)
    zz = (c[:, 2]-c[:, 2].min())/np.ptp(c[:, 2]); shade = (.52+.50*zz)*rng.uniform(.72, 1.14, n); W = np.einsum('nij,vj->nvi', f*size[:, None, None], base)*np.array([1, 1, hs*stretch*1.3])+c[:, None]; hue = rng.normal(0, .05, n); col = np.stack([shade*(.84+hue), shade*(.92+hue*.4), shade*.66, 0*shade], 1); uv = np.stack([np.cos(g)*.2+.25, np.sin(g)*.2+.25], 1)
    b.add(W.reshape(-1, 3), (np.array([0, 1, 2, 0, 2, 3, 0, 3, 4])[None]+(np.arange(n)*5)[:, None]).ravel(), np.full(n*3, 3), np.tile(uv[[0, 1, 2, 0, 2, 3, 0, 3, 4]], (n, 1)), 1, np.repeat(np.clip(col, 0, 1), 5, 0), False, 2)
    allv = np.concatenate([v for v, t in zip(b.v, b.tag) if t[0] == 2]); R = np.hypot(allv[:, 0], allv[:, 1]).max(); T = allv[:, 2].max()
    for v in b.v: v[:, :2] /= R; v[:, 2] /= T
    for x, y in tr:
        r = (.055 if cyp else .062); tube(b, [[x*.5, y*.5, -.16], [x*.55, y*.5, 0], [x*.8+.03, y, .16], [x*1.1, y*1.2+.03, .42]], [r*1.25, r*1.1, r*.85, r*.5], {0: 8, 1: 5, 2: 4}[lod], 0, 3., (.8, .76, .70, 0), tag=1)
    return b

def rosette(seed, n, L, lod=0, rise=.35, tone=1.):
    """Low broadleaf rosette: plantain, dock and sow-thistle habit. Slots: 0 stem, 1 leaf."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(n if lod < 2 else n//2):
        a = i*2.39996+rng.uniform(-.25, .25); ln = L*rng.uniform(.55, 1.)*(1-.35*i/n); el = rise*rng.uniform(.5, 1.6)+.5*i/n; w = rng.uniform(.17, .27)*ln; t = np.linspace(0, 1, 6 if lod == 0 else 4); wd = w*np.sin(np.pi*np.clip(t*.93+.05, 0, 1))**.8*(1+.10*np.sin(t*17+i))+.0012; c, s = math.cos(a), math.sin(a)
        x = ln*(t*math.cos(el)+.10*t*t); z = ln*(math.sin(el)*t-(.55*t**2.4)*(.35+rise))+.012; mid = np.stack([x*c, x*s, z], 1); sd = np.array([-s, c, 0.]); up = (.28*wd)[:, None]*UP; V = np.concatenate([mid, mid+sd*wd[:, None]+up, mid-sd*wd[:, None]+up]); k = len(t); j = np.arange(k-1); F = np.concatenate([np.stack([j+k, j, j+1, j+k+1], 1), np.stack([j, j+2*k, j+2*k+1, j+1], 1)]); F = F[:, ::-1]
        u = np.concatenate([np.stack([np.full(k, .25), t*.46+.52], 1), np.stack([.25+wd/w*.19, t*.46+.52], 1), np.stack([.25-wd/w*.19, t*.46+.52], 1)]); q = tone*rng.uniform(.70, 1.12); dead = rng.random() < .14; col = np.array([1., .72, .40]) if dead else np.array([.78, .92, .62]); b.add(V, F.ravel(), np.full(len(F), 4), u[F.ravel()], 1, np.column_stack([np.outer(np.tile(.66+.34*t, 3), np.minimum(col*q, 1)), np.tile(t*.3, 3)]), True)
    return b
def forb(seed, stems, H, wide, lod=0, L=.045, tone=1., bloom=None):
    """Leafy, upright-to-sprawling herb with layered broad leaves. Slots: 0 stem, 1 leaf, 2 petal."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(stems if lod < 2 else max(3, stems//2)):
        a = i*2.39996+rng.uniform(-.4, .4); u = math.sqrt((i+.5)/stems); h = H*rng.uniform(.62, 1.)*(1-.30*u*u); e = np.array([math.cos(a)*wide*u, math.sin(a)*wide*u, h]); s = e*[.22, .22, 0]-[0, 0, .015]; t = np.linspace(0, 1, 6)[:, None]; P = s+(e-s)*np.concatenate([t**1.3, t**1.3, t**.85], 1); hue = rng.normal(0, .06)
        if lod < 2: tube(b, P, np.linspace(.0030, .0010, 6), 4 if lod == 0 else 3, 0, .3, (.62, .60, .40, 0))
        k = {0: 13, 1: 7, 2: 4}[lod]; sc = {0: 1., 1: 1.45, 2: 2.3}[lod]
        for j in range(k):
            f = .12+.88*(j+.5)/k; q = f*5; g = min(int(q), 4); p = P[g]+(P[g+1]-P[g])*(q-g); y = j*2.4+i; d = np.array([math.cos(y), math.sin(y), rng.uniform(-.05, .75)]); v, fc, sz, uv = leaf('stool', 0 if lod == 0 else 1, L*sc*rng.uniform(.6, 1.25)*(1.2-.6*f), rng.uniform(.10, .35), rng.uniform(.1, .5)); tn = tone*rng.uniform(.68, 1.1)*(.55+.48*f); b.add(v@frame(d, UP+rng.normal(0, .35, 3)).T+p, fc, sz, uv[fc], 1, (min(1, (.82+hue)*tn), .92*tn, .62*tn, .7*f), False)
        if bloom is not None and rng.random() < .7 and lod < 2:
            top = P[-1]
            for j in range(9):
                y = j*.698; r = rng.uniform(.010, .017); d = np.array([math.cos(y), math.sin(y), .35]); m = np.array([-math.sin(y), math.cos(y), 0])*r*.36; b.add([top, top+d*r*.6+m, top+d*r, top+d*r*.6-m], [0, 1, 2, 0, 2, 3], [3, 3], [[.1, .6], [.2, .8], [.1, .95], [.1, .6], [.1, .95], [.05, .8]], 2, (*(np.array(bloom)*rng.uniform(.8, 1)), 1), False)
    return b
def stalks(seed, n, H, wide, lod=0):
    """Last year's bent, broken weed stems with split seed cups. Slots: 0 stem, 1 straw."""
    rng = np.random.default_rng(seed); b = Buf()
    for i in range(n):
        a = rng.uniform(0, 6.28); g = rng.normal(0, 1.1); h = H*rng.uniform(.6, 1.); d = np.array([math.cos(g), math.sin(g), 0]); p = np.array([math.cos(a), math.sin(a), 0])*wide*rng.random()**.5-[0, 0, .02]; k = rng.uniform(.45, .85); br = rng.random() < .45; q = p+UP*h*k+d*h*.12; e = q+d*h*rng.uniform(.3, .6)+UP*h*(1-k)*(rng.uniform(-1.2, .1) if br else 1); e[2] = max(e[2], .015); c = np.array([.95, .74, .52])*rng.uniform(.55, 1.); tube(b, [p, (p+q)/2+d*.01, q, (q+e)/2, e], np.array([.0034, .0030, .0026, .002, .0013])*(1 if lod == 0 else 1.6), 4 if lod == 0 else 3, 0, .4, (*c, 0))
        for j in range(8 if lod == 0 else 3):
            f = rng.uniform(.25, 1); o = q+(e-q)*f; y = rng.uniform(0, 6.28); v, fc, sz, uv = leaf('hornbeam', 1, rng.uniform(.012, .026)*(1 if lod == 0 else 1.8), .5, .5); b.add(v@frame(np.array([math.cos(y), math.sin(y), .9]), UP+rng.normal(0, .5, 3)).T+o, fc, sz, uv[fc], 1, (.80*c[0], .72*c[1]*1.2, .7*c[2], .8), False)
    return b
