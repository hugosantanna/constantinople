"""Original deterministic tileable textures. Run with system-independent numpy inside Blender."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy, math
from common import *
N = 1024
def fft_noise(seed, beta=1.8, lo=1, hi=400, sx=1., sy=1., n=N):
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((n, n)))
    k = np.fft.fftfreq(n) * n; ky, kx = np.meshgrid(k, k, indexing='ij'); q = np.hypot(kx * sx, ky * sy)
    a = np.where((q >= lo) & (q <= hi), 1 / np.maximum(q, 1)**beta, 0); o = np.fft.ifft2(f * a).real
    return (o - o.mean()) / o.std()
def u01(a): return np.clip(a * .25 + .5, 0, 1)
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
def C(*v): return np.array(v, float)
def save(name, rgb, srgb=True):
    h, w = rgb.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=False)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(rgb, 0, 1); im.pixels.foreach_set(px.ravel())
    im.filepath_raw = str(TEX / (name + '.png')); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def normal(name, h, metres, depth):
    """Tangent normals, +Y up (OpenGL). h is 0..1 over depth metres across a tile of size metres."""
    d = depth * N / metres; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * d; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * d
    n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); save(name + '_N', n * .5 + .5, False)
def stamp(H, RGB, cx, cy, half, fn):
    """Local wrapped window: fn(x,y in px) -> mask, height, colour(3)."""
    g = np.arange(-half, half + 1); ix = (int(cx) + g) % N; iy = (int(cy) + g) % N; X, Y = np.meshgrid(g - cx % 1, g - cy % 1)
    m, h, c = fn(X, Y); J = np.ix_(iy, ix); sub = H[J]; m = m & (h > sub - .06)
    sub[m] = h[m]; H[J] = sub; s = RGB[J]; s[m] = np.broadcast_to(c, s.shape)[m]; RGB[J] = s
def oak_mask(x, y, L, W):
    """Oak leaf silhouette with x along midrib from -L/2..L/2."""
    t = x / L + .5; prof = np.sin(np.clip(t, 0, 1)**.8 * math.pi)**.6 * (.72 + .28 * np.cos(t * 2 * math.pi * 3.6 + .6)); return (t > 0) & (t < 1) & (np.abs(y) < W * .5 * prof), t
def pebble(r, a, b, col):
    th = r.uniform(0, math.pi); c, s = math.cos(th), math.sin(th); p = r.uniform(2, 3.2); top = r.uniform(.55, .95)
    def f(X, Y):
        q = np.abs((X * c + Y * s) / a)**p + np.abs((-X * s + Y * c) / b)**p; h = top * np.clip(1 - q, 0, 1)**.4
        return q < 1, h, col[None, None] * (.72 + .32 * np.clip(1 - q, 0, 1)**.5)[..., None]
    return f
def earth():
    n1 = fft_noise(1, 1.7, 2, 60); n2 = fft_noise(2, 1., 20, 500); n3 = fft_noise(3, 2, 1, 8)
    h = np.clip(.42 + .07 * n1 + .035 * n2, 0, 1); rgb = mix(C(.46, .345, .235), C(.60, .475, .335), u01(n1)); rgb = mix(rgb, C(.40, .31, .22), np.clip(n3 * .3, 0, .5)); rgb *= (1 + .05 * n2)[..., None]
    r = np.random.default_rng(5)
    for _ in range(20):   # soft hoof crescents, never a readable repeat
        cx, cy = r.uniform(0, N, 2); a = r.uniform(26, 34); th = r.uniform(-.5, .5) + math.pi / 2; g = np.arange(-60, 61); X, Y = np.meshgrid(g, g); xx = X * math.cos(th) + Y * math.sin(th); yy = -X * math.sin(th) + Y * math.cos(th)
        q = np.hypot(xx, yy * 1.15); dent = np.exp(-((q - a * .72) / 8)**2) * (xx > -a * .25) * .075 + np.exp(-(q / a)**4) * .035 - np.exp(-((q - a * 1.2) / 7)**2) * .05
        J = np.ix_((int(cy) + g) % N, (int(cx) + g) % N); h[J] -= dent; rgb[J] *= (1 - dent * .75)[..., None]
    for _ in range(900):
        a = r.uniform(2, 7) * (2.2 if r.random() < .04 else 1); k = r.uniform(.75, 1.15); stamp(h, rgb, *r.uniform(0, N, 2), int(a * 1.5 + 3), pebble(r, a, a * r.uniform(.6, .95), C(.58, .51, .42) * k))
    save('T_Earth_Worn_D', rgb); normal('T_Earth_Worn', h, 2.2, .035); return h
def gravel():
    n = fft_noise(11, 1.4, 4, 300); h = np.clip(.12 + .05 * n, 0, .3); rgb = mix(C(.33, .27, .20), C(.45, .37, .28), u01(n)); r = np.random.default_rng(12)
    for i in range(5200):
        a = r.uniform(4, 13) * (1.8 if i < 260 else 1); c = [C(.60, .56, .49), C(.50, .47, .42), C(.62, .52, .40), C(.43, .40, .36)][r.integers(4)] * r.uniform(.8, 1.12)
        stamp(h, rgb, *r.uniform(0, N, 2), int(a * 1.6 + 3), pebble(r, a, a * r.uniform(.55, .95), c))
    save('T_Gravel_D', rgb); normal('T_Gravel', h, 1.6, .03)
def litter():
    n = fft_noise(21, 1.5, 3, 300); h = np.clip(.1 + .05 * n, 0, .3); rgb = mix(C(.20, .145, .10), C(.32, .235, .16), u01(n)); r = np.random.default_rng(22); pal = [C(.50, .355, .22), C(.42, .29, .185), C(.58, .445, .29), C(.36, .265, .185), C(.63, .52, .35), C(.46, .39, .27)]
    for i in range(2600):
        L = r.uniform(40, 66); W = L * r.uniform(.46, .62); th = r.uniform(0, 2 * math.pi); c, s = math.cos(th), math.sin(th); col = pal[r.integers(6)] * r.uniform(.7, 1.15); top = .15 + .65 * i / 2600; tx, ty = r.uniform(-.09, .09, 2); curl = r.uniform(0, .13)
        def f(X, Y):
            x = X * c + Y * s; y = -X * s + Y * c; m, t = oak_mask(x, y, L, W); vein = np.exp(-(y / 1.3)**2) * .22 + .1 * (np.abs(np.sin((x - np.abs(y) * .8) * .5)) > .95)
            hh = top + tx * x / L + ty * y / W + curl * (2 * y / W)**2; return m, hh, col[None, None] * (.88 + .3 * curl * 4 * (y / W)**2 * 4 + vein)[..., None]
        stamp(h, rgb, *r.uniform(0, N, 2), int(L * .55), f)
    for i in range(120):   # twigs
        L = r.uniform(50, 160); th = r.uniform(0, math.pi); c, s = math.cos(th), math.sin(th); w = r.uniform(1.5, 3.5)
        def f(X, Y):
            x = X * c + Y * s; y = -X * s + Y * c + 5 * np.sin(x * .04); m = (np.abs(x) < L / 2) & (np.abs(y) < w); return m, .92 - .1 * (y / w)**2, C(.33, .25, .19)[None, None] * (1.1 - .4 * (y / w)**2)[..., None]
        stamp(h, rgb, *r.uniform(0, N, 2), int(L * .55), f)
    save('T_Litter_Oak_D', rgb); normal('T_Litter_Oak', h, 1.8, .05)
def verge():
    n = fft_noise(31, 1.3, 9, 200); h = np.clip(.15 + .05 * n, 0, .4); rgb = mix(C(.27, .22, .13), C(.36, .31, .18), u01(n)); r = np.random.default_rng(32); pal = [C(.42, .45, .19), C(.33, .39, .15), C(.58, .52, .28), C(.66, .58, .34), C(.27, .34, .13)]
    big = u01(fft_noise(33, 1.2, 9, 40) * .5)
    for i in range(9500):
        cx, cy = r.uniform(0, N, 2); L = r.uniform(24, 62); th = r.uniform(0, math.pi); c, s = math.cos(th), math.sin(th); w = r.uniform(1.0, 2.4); b = r.uniform(-.012, .012); dry = big[int(cy) % N, int(cx) % N] > r.uniform(.3, .8); col = pal[r.integers(2, 4) if dry else [0, 1, 4][r.integers(3)]] * r.uniform(.75, 1.15); top = .2 + .7 * i / 9500
        def f(X, Y):
            x = X * c + Y * s; y = -X * s + Y * c + b * x * x; m = (np.abs(x) < L / 2) & (np.abs(y) < w * (1 - (x / L + .5) * .7)); return m, top - .1 * np.abs(y) / w, col[None, None] * (.75 + .4 * (x / L + .5))[..., None]
        stamp(h, rgb, cx, cy, int(L * .55), f)
    save('T_Verge_Grass_D', rgb); normal('T_Verge_Grass', h, 1.6, .045)
def bark(name, seed, cells, stretch, dark, mid, light, depth, metres, lichen):
    """Plated bark from a periodic warped cell field. V runs up the stem."""
    r = np.random.default_rng(seed); wx = fft_noise(seed + 1, 1.8, 2, 40) * 24; wy = fft_noise(seed + 2, 1.8, 2, 40) * 20
    Y, X = np.mgrid[0:N, 0:N].astype(float); X = X + wx; Y = Y + wy; nx, ny = cells; px = (np.arange(nx) + .5) / nx; pts = []
    for i in range(nx):
        off = r.uniform(0, 1)
        for j in range(ny): pts.append(((px[i] + r.uniform(-.28, .28) / nx) * N, ((j + off + r.uniform(-.25, .25)) / ny) * N))
    d1 = np.full((N, N), 1e9); d2 = d1.copy(); idx = np.zeros((N, N), int)
    for k, (a, b) in enumerate(pts):
        dx = np.abs(X - a) % N; dx = np.minimum(dx, N - dx); dy = np.abs(Y - b) % N; dy = np.minimum(dy, N - dy); q = np.hypot(dx, dy / stretch); near = q < d1
        d2 = np.where(near, d1, np.minimum(d2, q)); d1 = np.where(near, q, d1); idx = np.where(near, k, idx)
    edge = np.clip((d2 - d1) / (N / nx * .55), 0, 1); fine = fft_noise(seed + 3, 1.1, 8, 480, .28, 1); wide = fft_noise(seed + 4, 1.9, 1, 14)
    h = np.clip(edge**.55 * .8 + .055 * fine + .03 * wide, 0, 1); tone = r.uniform(.90, 1.10, len(pts))[idx]
    rgb = mix(dark, mid, np.clip(h * 1.9, 0, 1)); rgb = mix(rgb, light, np.clip((h - .52) * 1.7, 0, 1)); rgb *= (tone * (1 + .07 * fine))[..., None]
    lc = np.clip((fft_noise(seed + 5, 1.5, 3, 90) - 1.15) * 2, 0, 1) * lichen * (h > .35); rgb = mix(rgb, C(.60, .62, .52), lc)
    save(name + '_D', rgb); normal(name, h, metres, depth)
def smooth_bark():
    a = fft_noise(51, 1.7, 2, 90, .2, 1); b = fft_noise(52, 1.6, 2, 120, .25, 1); f = fft_noise(53, 1, 20, 480); h = np.clip(.5 + .13 * a + .05 * b + .02 * f, 0, 1)
    rgb = mix(C(.30, .275, .235), C(.52, .485, .415), h); st = np.clip(fft_noise(54, 1.7, 3, 60, .3, 1.6) - .7, 0, 1); rgb = mix(rgb, C(.64, .61, .53), st * .6); rgb = mix(rgb, C(.42, .44, .30), np.clip(fft_noise(55, 1.8, 1, 20) - .8, 0, 1) * .45)
    r = np.random.default_rng(56)
    for _ in range(150):   # lenticels, level with the ground
        cx, cy = r.uniform(0, N, 2); L = r.uniform(8, 26); w = r.uniform(1.5, 3); g = np.arange(-30, 31); X, Y = np.meshgrid(g, g); m = np.exp(-(X / L)**4 - (Y / w)**2); J = np.ix_((int(cy) + g) % N, (int(cx) + g) % N); rgb[J] *= (1 - .4 * m)[..., None]; h[J] += .08 * m
    save('T_Bark_Hornbeam_D', rgb); normal('T_Bark_Hornbeam', h, .9, .012)
def moss():
    n = fft_noise(61, .9, 12, 480); b = fft_noise(62, 1.7, 2, 40); h = np.clip(.5 + .16 * n + .1 * b, 0, 1); save('T_Moss_D', mix(C(.17, .19, .055), C(.47, .47, .15), h)); normal('T_Moss', h, .6, .012)
def stone():
    a = fft_noise(71, 1.8, 1, 40); f = fft_noise(72, 1.05, 8, 500); h = np.clip(.5 + .13 * a + .055 * f, 0, 1); rgb = mix(C(.42, .385, .32), C(.70, .655, .56), h); rgb = mix(rgb, C(.62, .50, .34), np.clip(fft_noise(73, 1.9, 1, 18) - .6, 0, 1) * .5)
    l = np.clip((fft_noise(74, 1.4, 4, 100) - .95) * 3, 0, 1); rgb = mix(rgb, C(.76, .76, .67), l * .7); rgb = mix(rgb, C(.27, .265, .235), np.clip((fft_noise(75, 1.4, 4, 90) - 1.2) * 2, 0, 1) * .7); save('T_Fieldstone_D', rgb); normal('T_Fieldstone', h, 1., .03)
def leaves():
    """Opaque 2x2 leaf atlas: oak, hornbeam | coppice, fig. The mesh supplies the silhouette, so no alpha is used."""
    Q = N // 2; out = np.zeros((N, N, 3)); hh = np.zeros((N, N)); Y, X = np.mgrid[0:Q, 0:Q]; t = (Y + .5) / Q; s = ((X + .5) / Q - .5) * 2
    for k, (c, lt, nv) in enumerate([(C(.36, .43, .115), C(.62, .63, .25), 8), (C(.33, .425, .14), C(.58, .62, .26), 15), (C(.43, .49, .14), C(.67, .69, .29), 13), (C(.225, .37, .145), C(.56, .62, .33), 6)]):
        nz = fft_noise(80 + k, 1.6, 2, 120, n=Q); ph = (t - np.abs(s) * .42) * nv; v = np.exp(-((ph - np.round(ph)) / .075)**2) * (np.abs(s) < .97) * (1 - .55 * np.abs(s)); mid = np.exp(-(s / .035)**2)
        if k == 3:
            v = np.zeros_like(s)
            for a in (-1.05, -.5, .5, 1.05): v = np.maximum(v, np.exp(-(((s * .5) * math.cos(a) - (t - .12) * math.sin(a)) / .012)**2) * ((s * .5) * math.sin(a) + (t - .12) * math.cos(a) > 0))
        vein = np.maximum(mid, v * .6); rgb = mix(c, lt, vein * .75) * (1 + .08 * nz)[..., None]; rgb = mix(rgb, C(.62, .54, .19), np.clip(nz - 1.5, 0, 1) * .5)
        oy, ox = (k // 2) * Q, (k % 2) * Q; out[oy:oy + Q, ox:ox + Q] = rgb; hh[oy:oy + Q, ox:ox + Q] = .5 + .05 * nz - .3 * vein
    save('T_Leaf_Atlas_D', out); g = out.mean(-1, keepdims=True) / out.mean(); save('T_Leaf_Dry_D', C(.66, .55, .41) * (.45 + .55 * g)); save('T_Straw_D', (C(.82, .74, .50) * (.6 + .4 * g))[::4, ::4]); save('T_Petal_D', (C(.95, .95, .95) * (.75 + .25 * g))[::4, ::4]); normal('T_Leaf_Atlas', np.clip(hh, 0, 1), .15, .002)
if __name__ == '__main__':
    earth(); gravel(); litter(); verge(); bark('T_Bark_Oak', 41, (17, 4), 7.5, C(.13, .10, .075), C(.36, .285, .21), C(.56, .475, .37), .045, .9, .8); smooth_bark(); moss(); stone(); leaves(); print('TEXTURES', len(list(TEX.glob('*.png'))))
