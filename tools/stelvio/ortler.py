"""The Ortler, stood at the head of the Trafoi valley and turned: its ice cap hangs toward the road, breaks off in a blue cliff over a wall of dark limestone, and a torn glacier runs out below, between ribs. One skin (never seen from behind), its edges sunk into the land that ground.py raises under it.
Frame: metres east (x) and north (y) of the summit.      python3 tools/stelvio/kit.py ortler      after ground.py"""
import functools, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PEAK = (46.5098, 10.4993, 3990)      # really 46.5089 N 10.5430 E, 3,905 m
BOX = (-2500, 2100, -900, 2900); CELL = 10.; K = 8.; MIDY = 2600.      # west, east, south, north of what is drawn; the model is an eighth of its size, its middle at this height
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
# crests: (x, y, height, how far its top is level)
CRESTS = [[(-40, -160, 3930, 80), (0, 0, 3990, 60), (190, 120, 3900, 40), (330, 290, 3790, 16), (430, 480, 3560, 8), (520, 690, 3410, 8), (590, 860, 3440, 6), (640, 1010, 3270, 8), (700, 1230, 3170, 6), (735, 1330, 3215, 5), (800, 1520, 2990, 8), (930, 1840, 2700, 20), (1080, 2220, 2350, 40)],
          [(0, 0, 3990, 60), (-330, -90, 3880, 60), (-640, -60, 3760, 24), (-900, 40, 3560, 10), (-1130, 130, 3590, 8), (-1300, 210, 3400, 10), (-1560, 380, 3330, 8), (-1800, 640, 3080, 14), (-2000, 980, 2760, 30), (-2150, 1400, 2380, 40)],
          [(-560, 420, 3480, 14), (-620, 700, 3230, 8), (-600, 900, 3260, 6), (-640, 1130, 2990, 10), (-700, 1450, 2680, 20), (-740, 1850, 2300, 40)],
          [(150, 620, 3380, 8), (170, 860, 3120, 8), (150, 1080, 2900, 14), (120, 1380, 2560, 24)],
          [(190, 120, 3900, 40), (520, 60, 3720, 24), (860, 60, 3560, 14), (1120, 160, 3300, 10), (1330, 330, 3330, 6), (1560, 620, 2990, 14), (1780, 1050, 2600, 30)],
          [(-262, 560, 3540, 230), (-262, 640, 3530, 210), (-250, 700, 3440, 120), (-235, 760, 3330, 60)],      # (the wall under the hanging ice)
          [(-40, -160, 3930, 80), (-60, -520, 3600, 40), (-100, -1000, 3200, 60)]]
# ice: (x, y, height of its middle, half its width)
CAP = [(-30, -40, 3984, 260), (-110, 180, 3872, 300), (-190, 370, 3760, 310), (-240, 520, 3668, 300), (-262, 600, 3618, 280)]
FLOW = [(-215, 830, 3070, 150), (-225, 1020, 2965, 210), (-245, 1250, 2830, 250), (-275, 1500, 2660, 230), (-300, 1760, 2470, 180), (-330, 2010, 2290, 130), (-345, 2180, 2170, 80)]
SIDE = [(480, 1010, 2960, 90), (440, 1250, 2790, 150), (430, 1500, 2600, 130), (455, 1740, 2430, 70)]
WEST = [(-1080, 520, 3190, 120), (-1120, 760, 3010, 190), (-1180, 1050, 2810, 190), (-1230, 1350, 2590, 130), (-1260, 1560, 2440, 70)]


def noise(shape, cells, seed):
    n = ndimage.gaussian_filter(np.random.default_rng(seed).standard_normal(shape), cells / 2.6, mode='wrap'); return n / (2.1 * n.std())


def _along(P, X, Y):      # (how far from a line of points, its values at the nearest place, how far along 0–1, on which side)
    P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; s = np.linspace(0, d[-1], 90); L = np.stack([np.interp(s, d, P[:, k]) for k in range(P.shape[1])], 1); L = ndimage.gaussian_filter1d(L, 3, axis=0, mode='nearest'); from scipy.spatial import cKDTree
    r, i = cKDTree(L[:, :2]).query(np.c_[X.ravel(), Y.ravel()], workers=-1); return r.reshape(X.shape), L[i].reshape(*X.shape, -1), (i / 89.).reshape(X.shape)


@functools.lru_cache(None)
def heights():
    """→ X, Y, height, ice 0–1 (how much of it is glacier), cliff 0–1 (a broken wall of ice), deep 0–1 (in a gully)"""
    from relief import ribs
    x = np.arange(BOX[0], BOX[1] + 1, CELL); y = np.arange(BOX[2], BOX[3] + 1, CELL); X, Y = np.meshgrid(x, y); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 24, 71) * 46 + noise(s, 9, 72) * 18 + noise(s, 4, 73) * 7
    for line in CRESTS:
        P = np.array(line, float)
        for p, q in zip(P, P[1:]):
            n = max(5, int(np.hypot(*(q - p)[:2]) / 18))
            for t in np.linspace(0, 1, n, endpoint=False):
                c = p + (q - p) * t; d = np.hypot(X - c[0], Y - c[1]); e = np.maximum(0, d + warp * S(10, 150, d) - c[3]); fall = np.where(e < 130, 1.75 * e, 227 + 1.42 * np.minimum(e - 130, 330) + .80 * np.maximum(0, e - 460)); near = d < 1700; best = np.where(near, np.maximum(best, c[2] - fall), best)
    H = best.copy(); deep = np.zeros(s); R = np.random.default_rng(7)
    for size, dp in ((250, .20), (120, .30), (56, .38)):
        g = ndimage.gaussian_filter(H, size * .22 / CELL); gz, gx = np.gradient(g, CELL); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.55, 1.15, t); H = H + np.where(r > 0, r * .55, r * 1.2) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 100 else .28)
    bed = 62.; q = (H + .16 * X + 24 * noise(s, 14, 75)) / bed; H = H + bed * .50 * (S(.18, .84, q % 1) - q % 1) * S(.45, .95, np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), CELL)))      # (beds of limestone: a face, a ledge with snow on it, a face)
    ice, cliff = np.zeros(s), np.zeros(s)
    for P, thick in ((CAP, 0), (FLOW, 1), (SIDE, 1), (WEST, 1)):
        d, v, u = _along(P, X, Y); half = v[..., 3] * (1 + .16 * noise(s, 12, 81)); m = S(1.10, .92, d / half) * (1 if thick else S(668, 640, Y + 26 * noise(s, 7, 89))); top = v[..., 2] - 34 * (d / half) ** 2 + 5 * noise(s, 8, 83) + (0 if thick else 7 * noise(s, 5, 84))
        if thick: top = top + 7 * np.abs(noise(s, 2.2, 85)) * S(.25, .6, u) + 4 * np.sin(u * 260 + 3 * (d / half) ** 2)      # (crevasses across it)
        if thick: H = np.maximum(H, np.where(d > half * .9, v[..., 2] - 26 - .62 * (d - half) + 9 * noise(s, 6, 88) - 900 * S(1.2, 2.6, d / half) - 60 * S(.8, 1., u), -1e9))      # (its moraines: no sheer sides)
        H = H + (top - H) * m; ice = np.maximum(ice, m)
        if not thick: cliff = np.maximum(cliff, S(1.25, 1.05, d / half) * S(560, 610, Y) * S(-135, -105, H - v[..., 2]))
        else: cliff = np.maximum(cliff, m * S(.93, 1., u) * .7)
    return X, Y, H, ice, cliff, np.clip(deep, 0, 1)


def surface(x, y):      # the mountain's height (−1e9 beyond its box)        x, y: arrays
    X, Y, H, *_ = heights(); return ndimage.map_coordinates(H, [(np.asarray(y, float) - BOX[2]) / CELL, (np.asarray(x, float) - BOX[0]) / CELL], order=1, cval=-1e9)


def model(land, eyes, k=2):
    """land(x, y) → the ground's height; eyes: places on the road that look at it → (positions, normals, colours) by triangles"""
    X, Y, H, ice, cliff, deep = heights(); s = H.shape; low = land(X, Y); Z = np.maximum(H, low - 60); gy, gx = np.gradient(ndimage.gaussian_filter(Z, .6), CELL); wide, close = ndimage.gaussian_filter(Z, 170 / CELL), ndimage.gaussian_filter(Z, 40 / CELL)
    at = lambda f, x, y: ndimage.map_coordinates(f, [(y - BOX[2]) / CELL, (x - BOX[0]) / CELL], order=1, mode='nearest'); R = np.random.default_rng(3); a, b = X[::k, ::k].copy(), Y[::k, ::k].copy(); j = .26 * k * CELL; a[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape); b[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape)
    P = np.dstack([a, b, at(Z, a, b)]); keep = at(H, a, b) > at(low, a, b) - 20; I, J = np.nonzero(keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]); A, B, C, D = P[I, J], P[I, J + 1], P[I + 1, J + 1], P[I + 1, J]; T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1); T = T[(((eyes[:, None] - m[None]) * n[None]).sum(2) > 0).any(0)]
    x, y, z = T[..., 0], T[..., 1], T[..., 2]; N = np.stack([-at(gx, x, y), -at(gy, x, y), np.ones(x.shape)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; N = N * .42 + n[:, None] * .58; N /= np.linalg.norm(N, axis=2, keepdims=True)
    steep = np.hypot(at(gx, x, y), at(gy, x, y)); f = at(deep, x, y); hollow = np.clip((at(wide, x, y) - z) / 220, -.6, 1) * .5 + np.clip((at(close, x, y) - z) / 34, -.7, 1) * .5; mx = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones((*x.shape, 3))
    v = np.sin(z / 27 + x / 700 + np.sin(y / 300)) * .5 + .5; C = mx(one * rgb('#57534f'), rgb('#77706a'), v); C = mx(C, rgb('#8d7d6a'), np.clip(np.sin(z / 93 + x / 1000) * 1.7 - .9, 0, 1) * .6); C = C * np.clip(1. - .42 * hollow - .34 * f, .42, 1.25)[..., None]
    lie = S(1.42, 1.02, steep + .26 * at(noise(s, 5, 91), x, y)) * S(1880, 2200, z + 160 * at(noise(s, 12, 92), x, y)); lie = np.maximum(lie, .8 * S(.45, .8, f) * S(2.1, 1.4, steep) * S(2300, 2700, z)); white = one * rgb('#eef3f8'); white = mx(white, rgb('#b9cce0'), np.clip(.25 + hollow, 0, .8)); lie = S(.30, .55, lie + .35 * S(2800, 2450, z) * S(1.7, 1.2, steep) * S(1950, 2150, z)); C = mx(C, white, lie)
    i, c = at(ice, x, y), at(cliff, x, y); blue = mx(one * rgb('#e9f0f7'), rgb('#b4d3e8'), np.clip(.10 + hollow * 1.4 + .5 * S(.5, 1., steep), 0, .85)); C = mx(C, blue, i); C = mx(C, mx(one * rgb('#cfe6f4'), rgb('#8fc0de'), .5 + .5 * np.sin(x / 9 + z / 14)), c * S(.7, 1.1, steep)); C = C * R.uniform(.975, 1.025, (len(T), 1, 1))
    V = np.stack([x, z - MIDY, -y], 2) / K; N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], 2); return V.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3)
