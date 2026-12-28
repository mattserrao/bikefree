"""Where the land ends beside the ride, km 0 to 17 (the owner, 28 Dec 2026: "sea, cliffs, fishing village"): the road keeps its line and its climbs, the sea comes to it.
EDGE: (metre, metres left of the road, what it is, metres of shelf or sand at its foot): c a cliff, s worn slabs that go down into the water, b a beach. One list, and ground, cliffs, slabs, foam and things all come from it.
Coves come within thirty metres of the road, heads stand out 120 to 190: from one cove the next head's face is seen."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

EDGE = [(-900, 900, 's', 8), (-420, 420, 's', 8), (-40, 150, 's', 8), (120, 88, 's', 9), (300, 62, 's', 10), (520, 44, 's', 10), (700, 62, 's', 9), (860, 116, 's', 7), (980, 122, 's', 7), (1100, 70, 's', 9), (1240, 46, 's', 12), (1420, 48, 'b', 24), (1560, 50, 'b', 30), (1720, 48, 'b', 30), (1880, 46, 'b', 24), (2020, 56, 's', 10), (2160, 60, 's', 9), (2330, 46, 's', 9), (2480, 44, 's', 9), (2700, 52, 's', 10), (2850, 66, 's', 9),
        (2990, 118, 'c', 0), (3090, 126, 'c', 0), (3180, 70, 'c', 6), (3270, 30, 'c', 12), (3400, 25, 'c', 14), (3540, 40, 'c', 10), (3640, 94, 'c', 0), (3730, 124, 'c', 0), (3830, 96, 'c', 0), (3920, 44, 'c', 8), (4040, 24, 'c', 12), (4190, 22, 'c', 14), (4330, 38, 'c', 10), (4420, 92, 'c', 0), (4500, 156, 'c', 0), (4620, 170, 'c', 0), (4710, 110, 'c', 0), (4800, 44, 'c', 8), (4930, 24, 'c', 14), (5080, 22, 'c', 14), (5230, 40, 'c', 10), (5330, 104, 'c', 0), (5440, 132, 'c', 0), (5550, 80, 'c', 0), (5650, 30, 'c', 12), (5800, 23, 'c', 16), (5960, 28, 'c', 14), (6080, 72, 'c', 4), (6200, 120, 'c', 0), (6330, 112, 'c', 0),
        # the great beach under the mountain
        (6470, 70, 'c', 12), (6600, 60, 'b', 34), (6800, 62, 'b', 44), (7050, 64, 'b', 48), (7300, 62, 'b', 48), (7550, 62, 'b', 48), (7800, 60, 'b', 44), (8000, 58, 'b', 34), (8140, 74, 'c', 10),
        (8260, 134, 'c', 0), (8370, 160, 'c', 0), (8500, 120, 'c', 0), (8620, 50, 'c', 8), (8760, 25, 'c', 12), (8920, 23, 'c', 14), (9060, 44, 'c', 8), (9160, 110, 'c', 0), (9260, 186, 'c', 0), (9400, 204, 'c', 0), (9530, 160, 'c', 0), (9640, 60, 'c', 6), (9780, 26, 'c', 12), (9950, 24, 'c', 12), (10120, 40, 'c', 10), (10230, 96, 'c', 0), (10320, 118, 'c', 0),
        # the harbour below the road
        (10400, 96, 's', 8), (10470, 62, 's', 8), (10580, 50, 's', 9), (10700, 50, 's', 9), (10800, 64, 's', 8), (10880, 110, 'c', 0), (10970, 134, 'c', 0), (11080, 84, 'c', 0), (11180, 38, 'c', 10), (11330, 23, 'c', 14), (11500, 24, 'c', 12), (11650, 46, 'c', 8), (11750, 112, 'c', 0), (11860, 146, 'c', 0), (11980, 118, 'c', 0), (12080, 52, 'c', 6), (12200, 24, 'c', 10), (12350, 22, 'c', 12), (12480, 44, 'c', 8), (12580, 116, 'c', 0), (12700, 168, 'c', 0), (12830, 140, 'c', 0), (12930, 60, 'c', 8), (13060, 26, 'c', 18), (13210, 24, 'c', 24), (13350, 30, 'c', 18), (13460, 88, 'c', 0), (13570, 150, 'c', 0), (13700, 142, 'c', 0), (13800, 66, 'c', 6), (13920, 25, 'c', 12), (14080, 22, 'c', 14), (14240, 27, 'c', 12), (14350, 86, 'c', 0),
        (14450, 158, 'c', 0), (14580, 172, 'c', 0), (14700, 112, 'c', 0), (14800, 44, 'c', 8), (14940, 23, 'c', 12), (15100, 24, 'c', 12), (15230, 46, 'c', 8), (15330, 92, 'c', 0), (15430, 96, 's', 7),
        # the fishing village, its houses out over the water
        (15530, 44, 's', 8), (15590, 22, 's', 7), (15780, 19, 's', 7), (15950, 18, 's', 7), (16100, 18, 's', 7), (16230, 19, 's', 7), (16330, 28, 's', 7), (16390, 60, 's', 8), (16460, 76, 's', 7), (16580, 62, 's', 7), (16700, 40, 's', 7), (16800, 26, 's', 7), (16850, 14, 's', 5)]
FROM, TO = 40, 16830      # (the metres of road whose left side is this shore's)


def rough(u, seed=7):
    R = np.random.default_rng(seed); n = int(u[-1] / 4) + 8; g = R.standard_normal(n); a = gaussian_filter1d(g, 8); b = gaussian_filter1d(R.standard_normal(n), 2.5); return np.interp(u, np.arange(n) * 4., a / a.std() * 3.6 + b / b.std() * 1.7)


def line(W, step=2.):
    """The shore as points every two metres: x, z, metres along it (u), unit normal to the sea (nx, nz), shelf at its foot, cliff, beach and slab 0–1, the road's metre."""
    def pt(m, e): return W.xz(m, -e) if m >= 0 else tuple(np.array(W.xz(0, -e)) + m * W.d[0])
    q = np.array([pt(m, e) for m, e, *_ in EDGE]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.arange(0, d[-1], step); g = lambda v, s=8: gaussian_filter1d(np.interp(u, d, v), s)
    x, z = g(q[:, 0], 6), g(q[:, 1], 6); tx, tz = np.gradient(gaussian_filter1d(x, 5)), np.gradient(gaussian_filter1d(z, 5)); L = np.hypot(tx, tz) + 1e-9; nx, nz = tz / L, -tx / L
    r = rough(u); near = W.tree.query(np.c_[x, z])[0]; r = np.where(near < 40, np.maximum(r, -1.5) * .55, r); x, z = x + nx * r, z + nz * r; kind = lambda k: g([1. * (p[2] == k) for p in EDGE], 6)
    return dict(x=x, z=z, u=u, nx=nx, nz=nz, foot=g([p[3] for p in EDGE]), cliff=kind('c'), beach=kind('b'), slab=kind('s'), m=np.interp(u, d, [p[0] for p in EDGE]))


def shore(W, CELL=3.):
    """f(x, z) → (metres inland (+) or out to sea (−) of the edge, the place along it)"""
    from PIL import Image, ImageDraw
    L = line(W); T = cKDTree(np.c_[L['x'], L['z']]); x0, z0 = L['x'].min() - 60, L['z'].min() - 60; w, h = int((L['x'].max() - x0 + 60) / CELL), int((L['z'].max() - z0 + 3000) / CELL); im = Image.new('1', (w, h)); far = z0 + h * CELL
    ImageDraw.Draw(im).polygon([(float((a - x0) / CELL), float((b - z0) / CELL)) for a, b in np.r_[np.c_[L['x'], L['z']], [(L['x'][-1], far), (L['x'][0], far)]]], fill=1); land = np.array(im)
    def f(x, z):
        x, z = np.ravel(x).astype(float), np.ravel(z).astype(float); d, i = T.query(np.c_[x, z]); a, b = np.clip(((x - x0) / CELL).astype(int), 0, w - 1), np.clip(((z - z0) / CELL).astype(int), 0, h - 1); sea = ~land[b, a] | (x < x0) & (z < L['z'][0]) | (z < z0); n = d < 9; sea = np.where(n, (x - L['x'][i]) * L['nx'][i] + (z - L['z'][i]) * L['nz'][i] > 0, sea); return np.where(sea, -d, d), i
    return L, f
