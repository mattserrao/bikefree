"""The Passu Cones: a comb of sharp spires on one ridge, each a fluted needle of rock with teeth down its edges and an apron of scree.
A freedom the owner chose (24 Dec 2026): in truth they stand right of the last kilometre; here the row goes on to the west, so that it also stands straight behind the finish. Every tip is held low enough to stay in the picture.
heights(x, y, cell) → the range over a grid of points, metres east and north of HERE. One surface, sunk into the land all round: nothing can gape."""
import math
import numpy as np

HERE = (36.5380, 74.8900); K = 6378137 * math.pi / 180; KX = K * math.cos(math.radians(HERE[0]))
xy = lambda la, lo: ((np.asarray(lo) - HERE[1]) * KX, (np.asarray(la) - HERE[0]) * K)
latlon = lambda x, y: (HERE[0] + np.asarray(y) / K, HERE[1] + np.asarray(x) / KX)
tri = lambda v: np.abs((v / math.pi) % 2 - 1) * 2 - 1
# the great ones, from west to east: lon, lat, tip, breadth (metres out for each metre down), in groups with gaps between: a family of three behind the finish, a broad pair, then the high ones
GREAT = [(74.8300, 36.5410, 3130, .62), (74.8392, 36.5398, 3360, .50), (74.8437, 36.5388, 3240, .44), (74.8528, 36.5402, 3520, .46), (74.8590, 36.5386, 3790, .43), (74.8632, 36.5398, 3600, .40), (74.8728, 36.5390, 3480, .56), (74.8800, 36.5400, 3740, .45), (74.8841, 36.5386, 3620, .41),
         (74.8942, 36.5396, 3560, .55), (74.9010, 36.5382, 3850, .45), (74.9052, 36.5392, 3700, .40), (74.9135, 36.5374, 3990, .46), (74.9180, 36.5384, 3820, .42), (74.9262, 36.5366, 4080, .50), (74.9325, 36.5372, 3890, .43), (74.9410, 36.5350, 3990, .52), (74.9490, 36.5356, 3680, .60)]
BACK = [(74.8480, 36.5475, 3560, .60), (74.8665, 36.5480, 3830, .56), (74.8770, 36.5468, 3700, .55), (74.8895, 36.5482, 3920, .58), (74.9075, 36.5470, 4120, .56), (74.9220, 36.5466, 4260, .58), (74.9375, 36.5455, 4180, .60)]


def _rocks():
    """[(x, y, tip, faces [(east, north, how steep)], reach, foot: from how far down it eases into its apron)]"""
    R = np.random.default_rng(524); q = []; T = lambda L: [(*(float(v) for v in xy(la, lo)), tip, br) for lo, la, tip, br in L]; G = T(GREAT)
    def faces(steep, n, a0, spread=.24): return [(math.sin(a), math.cos(a), steep * R.uniform(1 - spread, 1 + spread)) for a in (a0 + math.tau * (i + R.uniform(-.2, .2)) / n for i in range(n))]
    for x, y, tip, br in T(BACK): q.append((x, y, tip, faces(1.02 / br, 5, R.uniform(0, 6)), 1700, 620))
    for x, y, tip, br in G:
        n = int(R.integers(4, 6)); a0 = R.uniform(0, math.tau); st = 1.24 / br; F = faces(st, n, a0); q.append((x, y, tip, F, 1500, (tip - 2620) * .68))
        # its edges carry teeth, lower and lower; a lesser head stands at its shoulder
        for i in range(n):
            a = a0 + math.tau * (i + .5) / n + R.uniform(-.12, .12)
            for k in range(1, 6): d = k * R.uniform(50, 80); q.append((x + math.sin(a) * d, y + math.cos(a) * d, tip - d * st * R.uniform(.70, .84) + R.uniform(6, 46), faces(R.uniform(3.0, 4.2), 4, R.uniform(0, 6)), 170, 150))
        a = R.uniform(0, math.tau); d = R.uniform(120, 170); q.append((x + math.sin(a) * d, y + math.cos(a) * d, tip - R.uniform(110, 190), faces(st * 1.25, 5, R.uniform(0, 6)), 500, 300))
    # the saw between the great ones
    for (x0, y0, t0, b0), (x1, y1, t1, b1) in zip(G, G[1:]):
        L = math.hypot(x1 - x0, y1 - y0); n = max(2, int(L / 150))
        for k in range(1, n): f = (k + R.uniform(-.25, .25)) / n; low = max(t0 - f * L / b0 * .9, t1 - (1 - f) * L / b1 * .9, 2620 + (min(t0, t1) - 2620) * .46); q.append((x0 + (x1 - x0) * f + R.uniform(-30, 30), y0 + (y1 - y0) * f + R.uniform(-70, 40), low + R.uniform(20, 150), faces(R.uniform(1.7, 2.4), 5, R.uniform(0, 6)), 700, 260))
    return q


def heights(x, y, cell):
    """The range over a grid (first index east, second north, cell metres apart) → (heights, how deep in a gully 0–1)"""
    from scipy import ndimage; import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); from relief import ribs
    H = np.full(x.shape, -1e9); wx = x + 11 * tri(y / 29 + x / 97) + 4 * tri(y / 11.); wy = y + 11 * tri(x / 33 - y / 89) + 4 * tri(x / 13.)
    for cx, cy, tip, F, reach, foot in _rocks():
        i0, i1, j0, j1 = (int(np.clip(v, 0, n)) for v, n in (((cx - reach - x[0, 0]) / cell, x.shape[0]), ((cx + reach - x[0, 0]) / cell + 1, x.shape[0]), ((cy - reach - y[0, 0]) / cell, x.shape[1]), ((cy + reach - y[0, 0]) / cell + 1, x.shape[1]))); q = (slice(i0, i1), slice(j0, j1)); dx, dy = wx[q] - cx, wy[q] - cy; out = np.full(dx.shape, -1e9)
        for e, n, st in F: out = np.maximum(out, (e * dx + n * dy) * st)
        drop = np.where(out > foot, foot + (out - foot) * .50, out); H[q] = np.maximum(H[q], tip - np.maximum(drop, 0))
    # gullies down every face, great ones and small, each along its own fall line
    R = np.random.default_rng(77); base = H.copy(); deep = np.zeros(H.shape); on = H > 2500; H = np.where(on, H, 2500.)
    for size, dp in ((210, .22), (110, .34), (56, .40)):
        g = ndimage.gaussian_filter(H, size * .22 / cell); gx, gy = np.gradient(g, cell); t = np.hypot(gx, gy); r = ribs(H.astype(np.float32), gx.astype(np.float32), gy.astype(np.float32), size, cell, R); k = np.clip((t - .35) / .7, 0, 1); H = H + np.where(r > 0, r * .55, r * 1.25) * size * dp * .5 * k; deep += np.clip(-r, 0, 1) * k * (.5 if size > 100 else .3)
    return np.where(on, H, -1e9), np.clip(deep, 0, 1)
