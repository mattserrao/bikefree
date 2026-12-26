"""The Pic du Midi de Bigorre, stood 1.2 km nearer the road than in life (the owner's choice, 26 Dec 2026), in the place of the ridge that hides it: a pyramid of grey-brown schist, green on its ledges, a last streak of snow in its gullies, its top levelled for the observatory. One skin (never seen from behind), its edges sunk into the land that ground.py raises under it.
Frame: metres east (x) and north (y) of the summit.      python3 tools/tourmalet/kit.py pic      after ground.py"""
import functools, math, os, sys
import numpy as np
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from stelvio.ortler import noise, rgb
PEAK = (42.9366 - 1200 / (6378137 * math.pi / 180), .1420, 2877)      # (in life 42.9366 N)
BOX = (-1500, 1500, -1350, 700); CELL = 8.; K = 6.; MIDY = 2550.
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
# crests: (x, y, height, how far its top is level)
CRESTS = [[(-125, 6, 2868, 16), (-60, 0, 2876, 26), (60, 0, 2877, 26), (120, 8, 2870, 16)], [(-125, 6, 2868, 16), (-250, 30, 2800, 6), (-330, 40, 2770, 8), (-470, 80, 2662, 5), (-600, 100, 2640, 8), (-800, 160, 2510, 10), (-1100, 210, 2400, 20), (-1400, 260, 2280, 30)],
          [(120, 8, 2870, 16), (230, -40, 2790, 6), (300, -70, 2768, 8), (450, -110, 2640, 5), (540, -120, 2632, 8), (760, -190, 2490, 8), (980, -230, 2440, 14), (1350, -330, 2270, 30)],
          [(-20, -10, 2872, 20), (-40, -150, 2752, 5), (-20, -260, 2700, 6), (-60, -420, 2560, 6), (-110, -640, 2430, 10), (-150, -950, 2280, 24)], [(120, 0, 2860, 8), (200, -230, 2650, 5), (260, -420, 2520, 6), (330, -700, 2350, 18)], [(-250, 30, 2800, 6), (-330, -180, 2640, 5), (-420, -400, 2500, 8), (-500, -700, 2340, 18)], [(0, 0, 2877, 26), (30, 300, 2600, 20), (60, 620, 2380, 40)]]


@functools.lru_cache(None)
def heights():      # → X, Y, height, deep 0–1 (in a gully)
    from relief import ribs
    X, Y = np.meshgrid(np.arange(BOX[0], BOX[1] + 1, CELL), np.arange(BOX[2], BOX[3] + 1, CELL)); s = X.shape; best = np.full(s, -1e9); warp = noise(s, 24, 71) * 34 + noise(s, 9, 72) * 13 + noise(s, 4, 73) * 5
    for line in CRESTS:
        P = np.array(line, float)
        for p, q in zip(P, P[1:]):
            n = max(4, int(np.hypot(*(q - p)[:2]) / 14))
            for t in np.linspace(0, 1, n, endpoint=False): c = p + (q - p) * t; d = np.hypot(X - c[0], Y - c[1]); e = np.maximum(0, d + warp * S(10, 120, d) - c[3]); best = np.maximum(best, c[2] - np.where(e < 170, 1.22 * e, 207 + .80 * (e - 170)))
    H = best.copy(); deep = np.zeros(s); R = np.random.default_rng(11)
    for size, dp in ((210, .22), (100, .28), (48, .30)):
        g = ndimage.gaussian_filter(H, size * .22 / CELL); gz, gx = np.gradient(g, CELL); t = np.hypot(gx, gz); r = ribs(H.astype(np.float32), gz.astype(np.float32), gx.astype(np.float32), size, CELL, R); k = S(.45, 1.0, t) * S(20, 90, np.hypot(np.maximum(0, np.abs(X) - 120), Y)); H = H + np.where(r > 0, r * .55, r * 1.1) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 90 else .28)
    bed = 38.; q = (H + .34 * X + 16 * noise(s, 14, 75)) / bed; H = H + bed * .42 * (S(.2, .84, q % 1) - q % 1) * S(.45, .95, np.hypot(*np.gradient(ndimage.gaussian_filter(H, 2), CELL)))      # (the schist's beds, dipping west)
    return X, Y, H, np.clip(deep, 0, 1)


def model(land, eyes, k=2):
    """land(x, y) → the ground's height; eyes: places on the road that look at it → (positions, normals, colours) by triangles"""
    X, Y, H, deep = heights(); low = land(X, Y); Z = np.maximum(H, low - 50); gy, gx = np.gradient(ndimage.gaussian_filter(Z, .6), CELL); wide, close = ndimage.gaussian_filter(Z, 130 / CELL), ndimage.gaussian_filter(Z, 32 / CELL); s = H.shape
    at = lambda f, x, y: ndimage.map_coordinates(f, [(y - BOX[2]) / CELL, (x - BOX[0]) / CELL], order=1, mode='nearest'); R = np.random.default_rng(3); a, b = X[::k, ::k].copy(), Y[::k, ::k].copy(); j = .26 * k * CELL; a[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape); b[1:-1, 1:-1] += R.uniform(-j, j, a[1:-1, 1:-1].shape)
    P = np.dstack([a, b, at(Z, a, b)]); keep = at(H, a, b) > at(low, a, b) - 16; I, J = np.nonzero(keep[:-1, :-1] | keep[1:, :-1] | keep[1:, 1:] | keep[:-1, 1:]); A, B, C, D = P[I, J], P[I, J + 1], P[I + 1, J + 1], P[I + 1, J]; T = np.concatenate([np.stack([A, B, C], 1), np.stack([A, C, D], 1)])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); m = T.mean(1); T = T[(((eyes[:, None] - m[None]) * n[None]).sum(2) > 0).any(0)]
    x, y, z = T[..., 0], T[..., 1], T[..., 2]; N = np.stack([-at(gx, x, y), -at(gy, x, y), np.ones(x.shape)], 2); N /= np.linalg.norm(N, axis=2, keepdims=True); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; N = N * .45 + n[:, None] * .55; N /= np.linalg.norm(N, axis=2, keepdims=True)
    steep = np.hypot(at(gx, x, y), at(gy, x, y)); f = at(deep, x, y); hollow = np.clip((at(wide, x, y) - z) / 170, -.6, 1) * .5 + np.clip((at(close, x, y) - z) / 26, -.7, 1) * .5; mx = lambda A, B, k: A + (B - A) * np.clip(k, 0, 1)[..., None]; one = np.ones((*x.shape, 3))
    v = np.sin((z + .34 * x) / 17 + np.sin(y / 240)) * .5 + .5; C = mx(one * rgb('#655f57'), rgb('#8a8175'), v); C = mx(C, rgb('#9a7f62'), np.clip(np.sin((z + .34 * x) / 61 + x / 900) * 1.7 - .9, 0, 1) * .55); C = C * np.clip(1.04 - .40 * hollow - .30 * f, .45, 1.25)[..., None]
    grass = S(1.02, .72, steep + .22 * at(noise(s, 5, 91), x, y)) * S(2830, 2560, z + 90 * at(noise(s, 12, 92), x, y)); C = mx(C, mx(one * rgb('#6f7440'), rgb('#8d8650'), .5 + .5 * at(noise(s, 9, 94), x, y)), grass * .85)
    snow = S(.62, .86, f + .18 * at(noise(s, 7, 95), x, y)) * S(2480, 2620, z) * S(2850, 2800, z); C = mx(C, rgb('#eaf0f4'), S(.45, .62, snow)); C = C * R.uniform(.97, 1.03, (len(T), 1, 1))
    V = np.stack([x, z - MIDY, -y], 2) / K; N = np.stack([N[..., 0], N[..., 2], -N[..., 1]], 2); return V.reshape(-1, 3), N.reshape(-1, 3), C.reshape(-1, 3)
