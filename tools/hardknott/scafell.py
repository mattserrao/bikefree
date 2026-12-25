"""The Scafells as the road sees them: Slight Side, Scafell, the notch of Mickledore, Scafell Pike and Ill Crag, their crags, ledges, gullies and scree turned to Eskdale, some three kilometres nearer than in life (the owner's choice).
One skin of rock and grass (never seen from behind), its edges sunk into the land that ground.py raises under it.      python3 tools/hardknott/kit.py scafell      after ground.py"""
import math, os, sys
import numpy as np
from scipy import ndimage
from . import way
BACK = 800.      # (moved back along the valley until its tops stay in the rider's picture on the way down)
MID = (-5800., -1720. - BACK); HALF = (1560, 1000); K = 4.      # its middle on the plan (x east, z south), half its width and depth; the model is a quarter of its size
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# (x, z, height, how far its top is level): the ridge, and the spurs that come down from it
RIDGE = [(-7050, -1560, 640, 60), (-6740, -1690, 790, 40), (-6560, -1770, 862, 18), (-6440, -1840, 850, 25), (-6260, -1960, 1002, 14), (-6170, -2010, 1052, 26), (-6085, -2050, 1010, 10), (-6020, -2085, 935, 8), (-5960, -2110, 858, 6), (-5915, -2130, 838, 8), (-5870, -2140, 868, 6), (-5790, -2150, 952, 12), (-5700, -2180, 1052, 20), (-5630, -2190, 1078, 34), (-5540, -2180, 1040, 16), (-5420, -2170, 948, 20), (-5330, -2190, 962, 10), (-5190, -2230, 1012, 22), (-5080, -2270, 930, 20), (-4920, -2330, 850, 30), (-4600, -2460, 760, 60)]
SPURS = [[(-6560, -1770, 862, 14), (-6600, -1480, 660, 22), (-6540, -1080, 440, 40)], [(-6260, -1960, 1002, 10), (-6330, -1720, 800, 12), (-6300, -1440, 640, 20)], [(-6170, -2010, 1052, 14), (-6150, -1800, 880, 10), (-6090, -1560, 690, 16), (-6020, -1200, 480, 40)], [(-6020, -2085, 935, 6), (-5985, -1900, 760, 8)],
         [(-5790, -2150, 952, 8), (-5800, -1930, 760, 10), (-5760, -1660, 580, 20)], [(-5630, -2190, 1078, 16), (-5600, -1960, 900, 12), (-5540, -1720, 800, 34), (-5500, -1560, 742, 40), (-5440, -1250, 520, 40)], [(-5420, -2170, 948, 10), (-5370, -1950, 770, 12), (-5290, -1700, 610, 24)], [(-5190, -2230, 1012, 12), (-5130, -1990, 820, 12), (-5060, -1700, 660, 26), (-5000, -1380, 480, 40)], [(-4920, -2330, 850, 20), (-4800, -2020, 700, 30), (-4700, -1700, 560, 50)]]
_b = lambda L: [(x - .10 * BACK, z - BACK, y, w) for x, z, y, w in L]
RIDGE, SPURS = _b(RIDGE), [_b(q) for q in SPURS]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def noise(shape, cells, seed):
    n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


def heights(cell=8.):
    """→ (x0, z0, heights over a grid (rows south), how deep in a gully)"""
    from relief import ribs
    x0, z0 = MID[0] - HALF[0], MID[1] - HALF[1]; nx, nz = int(2 * HALF[0] / cell), int(2 * HALF[1] / cell); X, Z = np.meshgrid(x0 + np.arange(nx) * cell, z0 + np.arange(nz) * cell); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 26, 71) * 42 + noise(s, 9, 72) * 17 + noise(s, 4, 73) * 6
    for line, spur in [(RIDGE, 0)] + [(q, 1) for q in SPURS]:
        P = np.array(line, float)
        for p, q in zip(P, P[1:]):
            n = max(6, int(np.hypot(*(q - p)[:2]) / 14))
            for t in np.linspace(0, 1, n, endpoint=False):
                c = p + (q - p) * t; d = np.hypot(X - c[0], Z - c[1]); near = d < 1100
                if not near.any(): continue
                e = np.maximum(0, d + warp * S(8, 130, d) - c[3]); fall = (np.where(e < 70, 1.55 * e, 108 + 1.05 * np.minimum(e - 70, 120) + .50 * np.maximum(0, e - 190)) if spur else np.where(Z > c[1], np.where(e < 110, 1.75 * e, 192 + 1.0 * np.minimum(e - 110, 160) + .46 * np.maximum(0, e - 270)), .95 * e)); best = np.where(near, np.maximum(best, c[2] - fall), best)
    H = best.copy(); deep = np.zeros(s); R = np.random.default_rng(7)
    for size, dp in ((170, .26), (84, .36), (40, .42)):
        g = ndimage.gaussian_filter(H, size * .22 / cell); gz, gx = np.gradient(g, cell); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, cell, R); k = S(.45, 1.05, t) * S(380, 520, H); H = H + np.where(r > 0, r * .55, r * 1.2) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 80 else .28)
    bed = 34.; q = (H + .10 * (X - MID[0]) + 16 * noise(s, 12, 75)) / bed; H = H + bed * .42 * (S(.22, .80, q % 1) - q % 1) * S(420, 560, H) * S(.35, .8, np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), cell)))      # (ledges: grass on top, a wall below)
    return x0, z0, H, np.clip(deep, 0, 1), cell


def model(land, eyes, k=2):
    """land(x, z) → the ground's height; eyes: places on the road that look at it → (positions, normals, colours) by triangles"""
    x0, z0, H, deep, cell = heights(); s = H.shape; X, Z = np.meshgrid(x0 + np.arange(s[1]) * cell, z0 + np.arange(s[0]) * cell); low = land(X.ravel(), Z.ravel()).reshape(s); Y = np.maximum(H, low - 40); gz, gx = np.gradient(ndimage.gaussian_filter(Y, .6), cell); wide, close = ndimage.gaussian_filter(Y, 150 / cell), ndimage.gaussian_filter(Y, 36 / cell)
    at = lambda f, x, z: ndimage.map_coordinates(f, [(z - z0) / cell, (x - x0) / cell], order=1, mode='nearest'); R = np.random.default_rng(3); a, b = X[::k, ::k].copy(), Z[::k, ::k].copy(); j = .26 * k * cell; a[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape); b[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape)
    P = np.dstack([a, at(Y, a, b), b]); keep = at(H, a, b) > at(low, a, b) - 12; I, J = np.nonzero(keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]); A, B, C, D = P[I, J], P[I + 1, J], P[I + 1, J + 1], P[I, J + 1]; T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    def seen(T): n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1); return (((eyes[:, None] - m[None]) * n[None]).sum(2) > 0).any(0)
    T = T[seen(T)]; x, y, z = T[..., 0], T[..., 1], T[..., 2]; N = np.stack([-at(gx, x, z), np.ones(x.shape), -at(gz, x, z)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; N = N * .68 + n[:, None] * .32; N /= np.linalg.norm(N, axis=2, keepdims=True)
    steep = np.hypot(at(gx, x, z), at(gz, x, z)); f = at(deep, x, z); hollow = np.clip((at(wide, x, z) - y) / 200, -.6, 1) * .5 + np.clip((at(close, x, z) - y) / 30, -.7, 1) * .5; m = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]
    v = np.sin(y / 31 + x / 640 + np.sin(z / 260)) * .5 + .5; C = m(np.ones((*x.shape, 3)) * rgb('#565c5f'), rgb('#6f7473'), v); C = m(C, rgb('#7b6f66'), np.clip(np.sin(y / 87 + x / 900) * 1.7 - 1.0, 0, 1) * .5)
    scree = S(1.05, .8, steep) * S(.50, .66, steep) * S(.10, .30, f + .22 * S(620, 760, y)); C = m(C, rgb('#8b8d8a'), scree * .85); grass = S(.86, .52, steep + .25 * (at(noise(s, 7, 91), x, z))) * (1 - scree * .8); C = m(C, m(np.ones((*x.shape, 3)) * rgb('#5a6a34'), rgb('#7d7a4a'), S(560, 860, y)), grass * S(1040, 900, y + 40 * v))
    C = C * np.clip(1. - .46 * hollow - .30 * f, .40, 1.28)[..., None] * R.uniform(.965, 1.035, (len(T), 1, 1)); V = np.stack([x - MID[0], y, z - MID[1]], 2) / K; return V.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3)
