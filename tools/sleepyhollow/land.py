"""[sleepy hollow, 28 Dec 2026] The invented land, drawn by hand: how high it lies at any place of the plan. The road's own height rules beside the road; away from it the hills of the hollow, the brook's valley, the pond's basin, the church's knoll and the river's bed. No survey is read."""
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from .plan import BRIDGE, CHASE, END, H, KNOLL, L, S, TOP, at, height, off, way
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
RIVER = [(-1080, -4600), (-1010, -3400), (-940, -2600), (-925, -2330), (-893, -2060), (-830, -1770), (-893, -1450), (-852, -1160), (-905, -760), (-1010, -420), (-940, 100), (-1020, 900), (-960, 3200)]      # the Hudson's eastern shore, south to north
BROOK = [(1500, 1750), (1290, 1330), (1130, 900), (900, 640), (640, 470), (430, 270), tuple(at(BRIDGE)), (215, -110), (90, -210), (-60, -270)]      # the Pocantico above its pond
OUT = [(-440, -372), (-488, -440), (-560, -452), (-690, -436), (-830, -424), (-1010, -430)]      # and below the mill
POND = [(-470, -330, 60), (-360, -300, 88), (-230, -290, 100), (-90, -290, 74), (10, -250, 42), (-262, -396, 72), (-176, -414, 74), (-86, -412, 78), (-10, -376, 66), (-432, -388, 40)]; POND_Y = 7.6      # its water: rounds joined into one shape
STAND = (2215, -398)      # where the still figure waits, above the road and before the moon
CHURCH_Y = 24.6
def dense(P, step=6): P = np.array(P, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = np.arange(0, d[-1], step); return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], t / d[-1]
def smooth(P, n=2):
    P = np.array(P, float)
    for _ in range(n): Q = np.empty((2 * len(P), 2)); Q[0], Q[-1] = P[0], P[-1]; Q[1:-1:2] = .75 * P[:-1] + .25 * P[1:]; Q[2::2] = .25 * P[:-1] + .75 * P[1:]; P = Q
    return P
def noise(shape, cell, scale, seed):
    """soft hills: random heights every `scale` metres, joined smoothly"""
    r = np.random.default_rng(seed); n = [int(v * cell / scale) + 5 for v in shape]; return ndimage.zoom(r.standard_normal(n), scale / cell, order=3)[:shape[0], :shape[1]]


def heights(X, Y, cell):
    q = np.c_[X.ravel(), Y.ravel()]; T = cKDTree(L[::3]); d, i = T.query(q); d = d.reshape(X.shape); near = H[::3][i].reshape(X.shape)
    # the land at large: the road's heights spread out softly (whichever way of the road is nearer counts more)
    dk, ik = T.query(q, k=48, distance_upper_bound=1e9); base = np.full(X.shape, 0.0); w = 1 / (dk + 60) ** 2; base = ((H[::3][ik] * w).sum(1) / w.sum(1)).reshape(X.shape); base = ndimage.gaussian_filter(base, 90 / cell)
    river, _ = dense(RIVER, 10); side = np.interp(Y, river[:, 1], river[:, 0]); shore = X - ndimage.gaussian_filter(side, 30 / cell)      # metres inland from the river's edge
    east = ss(300, 3200, X); away = 1 - np.exp(-(np.maximum(0, d - 14) / 150) ** 2)
    hills = 9 * noise(X.shape, cell, 420, 11) + 4.5 * noise(X.shape, cell, 170, 12) + 1.3 * noise(X.shape, cell, 60, 13); h = base + away * (hills * (1.05 + .5 * east) * (1 - .72 * ss(-420, -200, X) * ss(2050, 1750, X) * ss(-330, -180, Y) * ss(620, 480, Y)) + 46 * east * ss(150, 900, d) + 10 * ss(200, 800, d))
    h = near * (1 - away) + h * away
    def hump(x, y, r, top, k=1.0, flat=0.0): nonlocal h; e = np.hypot(X - x, Y - y); f = 1 - ss(flat, r, e); h = h + (np.maximum(h, top) - h) * f * k
    hump(0, 0, 84, CHURCH_Y, flat=30); hump(*STAND, 165, 58, flat=7)
    # the brook in its valley, the pond in its basin, the tail water
    def valley(P, y0, y1, half, wide):
        nonlocal h; c, t = dense(smooth(P), 5); e, k = cKDTree(c).query(q); e = e.reshape(X.shape); y = np.interp(t[k], [0, 1], [0, 1]).reshape(X.shape); bed = np.interp(y, y0, y1); h = np.minimum(h, bed + ss(half * .5, half, e) * 1.0 + np.maximum(0, e - half) * wide * (1 + np.maximum(0, e - half) / 60))
    valley(BROOK, [0, .62, .80, 1], [40, 14, 5.4, 6.2], 6, .20); valley(OUT, [0, .3, 1], [4.5, 2, -1.5], 6, .30)
    e = np.min([np.hypot((X - x), (Y - y)) - r for x, y, r in POND], axis=0); h = np.where(e < 0, POND_Y - .4 - np.minimum(2.2, -e * .12), np.minimum(h, POND_Y + .35 + np.maximum(0, e - 3) * .16 + (np.maximum(0, e - 3) / 40) ** 2 * 3)); 
    # the river: a low bank, then its bed
    h = np.where(shore < 0, -np.minimum(6, .4 + -shore * .05), np.minimum(h, .4 + shore * .085 + (shore / 90) ** 2 * 1.2))
    # and beside the road the road's own height, 9 m out, easing over 24
    b = np.abs(S[::3][i].reshape(X.shape) - BRIDGE) < 15; k = (1 - ss(8, 30, d)) * np.where(b, 0, 1); return h * (1 - k) + (near - .25) * k
