"""Original tiling ground textures for the rise, extending the project's Woodland generators. Deterministic."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, math
import numpy as np
from common import TEX
N = 2048
def noise(seed, beta, lo, hi):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((N, N))); k = np.fft.fftfreq(N)*N; q = np.hypot(k[:, None], k[None]); o = np.fft.ifft2(f*np.where((q >= lo) & (q <= hi), 1/np.maximum(q, 1)**beta, 0)).real; return (o-o.mean())/o.std()
def u01(a): return np.clip(a*.25+.5, 0, 1)
def C(*v): return np.array(v, float)
def mix(a, b, t): return a*(1-t[..., None])+b*t[..., None]
def save(name, rgb, srgb):
    im = bpy.data.images.new(name, N, N, alpha=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; px = np.ones((N, N, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(px.ravel()); im.filepath_raw = str(TEX/(name+'.png')); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def finish(name, rgb, h, metres, depth, rough):
    save(name+'_D', rgb, True); d = depth*N/metres; n = np.stack([-(np.roll(h, -1, 1)-np.roll(h, 1, 1))*.5*d, -(np.roll(h, -1, 0)-np.roll(h, 1, 0))*.5*d, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); save(name+'_N', n*.5+.5, False)
    f = np.fft.fft2(h); k = np.fft.fftfreq(N)*N; low = np.fft.ifft2(f*np.exp(-(k[:, None]**2+k[None]**2)/(2*40.**2))).real; ao = np.clip(1-2.2*np.clip(low-h, 0, 1), .35, 1); save(name+'_ORM', np.stack([ao, np.clip(rough, 0, 1), 0*h], -1), False)
def stamp(H, RGB, cx, cy, half, fn):
    g = np.arange(-half, half+1); X, Y = np.meshgrid(g-cx % 1, g-cy % 1); m, h, c = fn(X, Y); J = np.ix_((int(cy)+g) % N, (int(cx)+g) % N); s = H[J]; m = m & (h > s-.06); s[m] = h[m]; H[J] = s; q = RGB[J]; q[m] = np.broadcast_to(c, q.shape)[m]; RGB[J] = q
def chip(r, a, b, col):
    th = r.uniform(0, math.pi); c, s = math.cos(th), math.sin(th); p = r.uniform(1.5, 3.4); top = r.uniform(.55, .92)
    def f(X, Y): q = np.abs((X*c+Y*s)/a)**p+np.abs((-X*s+Y*c)/b)**p; k = np.clip(1-q, 0, 1); return q < 1, top*k**.4, col[None, None]*(.72+.32*k**.5)[..., None]
    return f
def track():   # 3.2 m tile
    a = noise(901, 1.7, 2, 60); f = noise(902, 1.05, 30, 900); w = noise(903, 2, 1, 7); h = np.clip(.42+.065*a+.03*f, 0, 1)
    rgb = mix(C(.555, .405, .255), C(.725, .575, .385), u01(a)); rgb = mix(rgb, C(.47, .335, .215), np.clip(w*.28, 0, .45)); rgb *= (1+.045*f)[..., None]; r = np.random.default_rng(905)
    for i in range(95):   # shod and unshod prints, old ones half filled
        cx, cy = r.uniform(0, N, 2); q = r.uniform(34, 44); th = r.uniform(-.7, .7)+(math.pi/2 if i % 5 else 0); old = r.uniform(.25, 1); g = np.arange(-80, 81); X, Y = np.meshgrid(g, g); x = X*math.cos(th)+Y*math.sin(th); y = -X*math.sin(th)+Y*math.cos(th); d = np.hypot(x, y*1.13)
        dent = old*(np.exp(-((d-q*.74)/7)**2)*(x > -q*.3)*.11+np.exp(-(d/q)**4)*.045-np.exp(-((d-q*1.2)/9)**2)*.055); J = np.ix_((int(cy)+g) % N, (int(cx)+g) % N); h[J] -= dent; rgb[J] *= (1-dent*1.15)[..., None]
    for i in range(3000):
        a_ = r.uniform(2, 6)*(3. if r.random() < .035 else 1); stamp(h, rgb, *r.uniform(0, N, 2), int(a_*1.6+3), chip(r, a_, a_*r.uniform(.5, .95), [C(.80, .74, .62), C(.68, .58, .44), C(.60, .50, .38)][r.integers(3)]*r.uniform(.8, 1.08)))
    for i in range(900):   # straw trodden into the surface
        L = r.uniform(16, 60); th = r.uniform(0, math.pi); c, s = math.cos(th), math.sin(th); wd = r.uniform(.9, 1.9)
        def g(X, Y): x = X*c+Y*s; y = -X*s+Y*c; return (np.abs(x) < L/2) & (np.abs(y) < wd), .60-.05*np.abs(y), C(.76, .66, .42)[None, None]*np.ones_like(X)[..., None]
        stamp(h, rgb, *r.uniform(0, N, 2), int(L*.55), g)
    finish('T_RiseTrack', rgb, h, 3.2, .035, .93-.12*np.clip(h-.4, 0, .4))
def meadow():   # 3.6 m tile
    n = noise(911, 1.3, 8, 300); big = noise(912, 1.5, 2, 16); mid = noise(913, 1.2, 14, 60); h = np.clip(.14+.05*n, 0, .4); rgb = mix(C(.33, .255, .155), C(.47, .375, .235), u01(n)); r = np.random.default_rng(914)
    pal = [C(.39, .43, .17), C(.30, .37, .13), C(.235, .30, .115), C(.70, .61, .37), C(.60, .52, .28), C(.50, .47, .22)]; K = 34000
    for i in range(K):
        cx, cy = r.uniform(0, N, 2); m0 = mid[int(cy), int(cx)]
        if m0 < -.75 and r.random() < .8: continue
        L = r.uniform(26, 78); base = 1.0*big[int(cy), int(cx)]*.35+math.pi*.25; th = base+r.normal(0, .8); c, s = math.cos(th), math.sin(th); wd = r.uniform(1.1, 2.5); b = r.uniform(-.010, .010); dry = big[int(cy), int(cx)]*.22+.42 > r.random(); col = pal[r.integers(3, 6) if dry else r.integers(0, 3)]*r.uniform(.72, 1.14); top = .16+.55*i/K+.10*np.clip(m0, -1, 1.5)
        def g(X, Y): x = X*c+Y*s; y = -X*s+Y*c+b*x*x; return (np.abs(x) < L/2) & (np.abs(y) < wd*(1-(x/L+.5)*.75)), top-.08*np.abs(y)/wd+.10*(x/L), col[None, None]*(.68+.48*(x/L+.5))[..., None]
        stamp(h, rgb, cx, cy, int(L*.56), g)
    rgb *= (1+.10*np.clip(mid, -1.5, 1.5))[..., None]; finish('T_RiseMeadow', rgb, h, 3.6, .075, .86+.08*(1-h))
if __name__ == '__main__': track(); meadow(); print('TEXTURES ok')
