"""How the ride wears: two broken wheel channels, crumbling shoulders and a tufted crown. Pure functions of position."""
import math
import numpy as np
def N(s, k, p=0.):
    """Smooth non-repeating 1D noise, about -1..1. k is roughly cycles per 6.3 m."""
    s = np.asarray(s, float); return (np.sin(s * k + p) + .8 * np.sin(s * k * 1.618 + 2.1 * p + 1.3) + .55 * np.sin(s * k * 2.71 + .7 * p + 4.2)) / 1.9
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
GAUGE = .62   # wheel centre each side, shared with the farm lane
def wander(s, side, L, p): return .10 * N(s, .31, p + side) * ss(0, 6, L - s) * ss(0, 6, s)
def amp(s, side, p): return ss(-.45, .45, N(s, .42, p + 3.3 * side) + .35 * N(s, 1.7, p - side))
def channels(s, d, L, p, fade0, fade1):
    """Strength 0..1 and signed level change in metres. Depth reaches zero at each faded end."""
    g = np.zeros_like(d); dz = np.zeros_like(d); live = ss(0, fade0, s) * ss(0, fade1, L - s)
    for side in (-1, 1):
        c = side * GAUGE + wander(s, side, L, p); q = np.exp(-((d - c) / .15)**2); a = amp(s, side, p); g = np.maximum(g, np.exp(-((d - c) / .26)**4) * (.30 + .70 * a)); dz += live * a * (-.030 * q + .006 * np.exp(-((np.abs(d - c) - .27) / .08)**2))
    return g, dz
def half(s, d, L, p, nominal, hold=None):
    """Irregular half-width of bare earth on the side of d. hold: station where W03 fixes 1.50 m."""
    side = np.where(d < 0, -1., 1.); w = nominal * (.96 + .17 * N(s, .55, p + 2 * side) + .09 * N(s, 1.9, p - side) + .05 * N(s, 5.3, p + side))
    if hold is not None: k = np.exp(-((s - hold) / .8)**2); w = w * (1 - k) + 1.5 * k
    return w
def crown(s, d, L, p, shut=()):
    """Tufted centre strip, only on stretches where traffic leaves it alone."""
    w = ss(.0, .75, N(s, .27, p + 5) + .4 * N(s, 1.3, p)) * ss(1, 5, s) * ss(2, 6, L - s)
    for a, b in shut: w = w * (1 - ss(a - 2, a, s) * (1 - ss(b, b + 2, s)))
    return w * np.exp(-((d - .07 * N(s, .8, p)) / (.24 + .07 * N(s, 2.3, p)))**2)
def clump(P, k=1., p=0.):
    """Patch field 0..1 with sharp-ish islands, for sowing."""
    x, y = P[:, 0] * k, P[:, 1] * k; f = np.sin(1.9 * x + 1.4 * np.sin(1.1 * y + p)) + np.sin(2.3 * y + 1.6 * np.sin(.9 * x + 2 * p)) + .7 * np.sin(4.1 * x - 3.3 * y + p); return ss(-.9, 1.5, f)
