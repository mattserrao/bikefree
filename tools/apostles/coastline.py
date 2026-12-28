"""Where the land ends beside the ride (28 Dec 2026, the owner: "bring cliffs and sea to the road"): the road's line, length and climbs are the real ones, the coast comes to it.
EDGE: (metre, metres left of the road's middle, what it is, metres of sand at its foot) one after the other along the shore; c a cliff, d dunes and a beach, m a river's mouth, t the town's bay.
Coves come within twenty-five metres of the road, headlands stand out 150: from one the next one's face is seen. cliffs.py cuts the ground to it, rock_kit.py builds its walls."""
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d

EDGE = [(930, 1500, 'd', 0), (940, 700, 'd', 40), (960, 400, 'd', 40), (1050, 240, 'd', 45), (1180, 165, 'd', 45), (1500, 135, 'd', 45), (1900, 125, 'd', 45), (2400, 118, 'd', 45), (2900, 125, 'd', 45), (3400, 118, 'd', 45), (3800, 122, 'd', 45), (4150, 110, 'd', 40), (4350, 105, 'd', 34),
        (4480, 100, 'c', 30), (4580, 62, 'c', 30), (4680, 41, 'c', 28), (4800, 32, 'c', 26), (4950, 31, 'c', 26), (5060, 37, 'c', 26), (5140, 70, 'c', 20), (5220, 128, 'c', 8), (5300, 150, 'c', 0), (5360, 142, 'c', 0), (5420, 90, 'c', 10), (5480, 47, 'c', 24), (5560, 30, 'c', 28), (5700, 27, 'c', 28), (5850, 29, 'c', 26),
        (6008, 58, 'c', 18), (6034, 118, 'c', 6), (6058, 168, 'c', 0), (6150, 176, 'c', 0), (6200, 130, 'c', 4), (6260, 56, 'c', 14), (6330, 32, 'c', 20), (6480, 27, 'c', 22), (6640, 26, 'c', 22), (6780, 31, 'c', 20), (6898, 52, 'c', 12), (6926, 112, 'c', 0), (6952, 150, 'c', 0), (7050, 120, 'c', 0), (7110, 52, 'c', 12),
        (7190, 30, 'c', 20), (7340, 26, 'c', 22), (7500, 28, 'c', 22), (7640, 50, 'c', 14), (7670, 110, 'c', 0), (7698, 156, 'c', 0), (7810, 132, 'c', 0), (7870, 60, 'c', 10), (7950, 31, 'c', 20), (8100, 26, 'c', 22), (8270, 28, 'c', 20), (8416, 54, 'c', 8), (8446, 118, 'c', 0), (8476, 172, 'c', 0), (8600, 160, 'c', 0),
        (8670, 84, 'c', 6), (8750, 37, 'c', 16), (8880, 28, 'c', 20), (9020, 30, 'c', 20), (9130, 46, 'c', 12), (9230, 118, 'c', 0), (9340, 190, 'c', 0), (9480, 228, 'c', 0), (9640, 236, 'c', 0), (9790, 226, 'c', 0),
        # Loch Ard Gorge: a mouth thirty metres wide, a round pool behind it, its beach below the road
        (9846, 212, 'c', 0), (9862, 176, 'c', 0), (9852, 140, 'c', 0), (9812, 112, 'c', 4), (9790, 78, 'c', 10), (9806, 46, 'c', 22), (9850, 32, 'c', 34), (9915, 26, 'c', 40), (9985, 30, 'c', 34), (10032, 46, 'c', 20), (10044, 80, 'c', 8), (10018, 112, 'c', 2), (9960, 134, 'c', 0), (9908, 152, 'c', 0), (9898, 180, 'c', 0), (9916, 214, 'c', 0),
        (9980, 236, 'c', 0), (10120, 240, 'c', 0), (10240, 214, 'c', 0), (10330, 142, 'c', 0), (10410, 64, 'c', 10), (10500, 35, 'c', 18), (10620, 29, 'c', 22), (10740, 37, 'c', 26), (10830, 62, 'm', 34), (10920, 104, 'm', 46), (11050, 126, 'm', 56), (11180, 116, 'm', 50), (11290, 74, 'm', 36), (11380, 47, 'c', 26), (11480, 32, 'c', 24),
        (11640, 28, 'c', 24), (11820, 29, 'c', 24), (11960, 41, 'c', 20), (12060, 74, 'c', 6), (12150, 122, 'c', 0), (12250, 130, 'c', 0), (12310, 84, 'c', 8), (12370, 44, 'c', 22), (12440, 30, 'c', 30), (12520, 30, 'c', 32), (12590, 46, 'c', 24), (12640, 92, 'c', 6), (12690, 126, 'c', 0), (12750, 104, 'c', 4), (12800, 62, 'c', 18), (12850, 38, 'c', 26), (12940, 37, 'c', 28), (13040, 37, 'c', 28), (13130, 72, 'c', 16), (13220, 126, 'c', 0), (13310, 136, 'c', 0), (13380, 78, 'c', 8), (13440, 34, 'c', 22), (13530, 27, 'c', 26), (13620, 33, 'c', 22), (13680, 80, 'c', 8), (13750, 140, 'c', 0), (13900, 144, 'c', 0),
        (14060, 100, 'c', 4), (14160, 52, 'c', 16), (14250, 37, 'c', 24), (14370, 31, 'c', 26), (14480, 41, 'c', 22), (14570, 90, 'c', 4), (14680, 140, 'c', 0), (14830, 146, 'c', 0), (14930, 90, 'c', 0), (15000, 51, 'c', 12), (15090, 29, 'c', 20), (15240, 26, 'c', 22), (15400, 29, 'c', 20),
        (15480, 62, 'c', 8), (15550, 136, 'c', 0), (15630, 166, 'c', 0), (15700, 118, 'c', 0), (15760, 46, 'c', 10), (15840, 28, 'c', 18), (15990, 25, 'c', 20), (16140, 28, 'c', 18), (16240, 58, 'c', 6), (16320, 134, 'c', 0), (16410, 170, 'c', 0), (16490, 138, 'c', 0), (16560, 58, 'c', 8), (16650, 29, 'c', 18), (16800, 25, 'c', 20),
        (16960, 29, 'c', 18), (17070, 56, 'c', 10), (17180, 130, 'c', 0), (17300, 172, 'c', 0), (17430, 176, 'c', 0), (17540, 190, 'c', 0), (17620, 206, 'c', 0)]
# Port Campbell's bay from the finish: (compass, metres, kind, sand): its beach comes up to the lawn below the last bend, its two heads stay
BAY = [(196, 215, 'c', 0), (206, 176, 'c', 6), (218, 142, 't', 24), (234, 116, 't', 34), (252, 108, 't', 36), (268, 122, 't', 34), (280, 170, 't', 26), (283, 250, 't', 14), (277, 330, 'c', 6), (268, 430, 'c', 0), (261, 570, 'c', 0), (251, 740, 'c', 0), (236, 1500, 'c', 0)]


def spot(W, bearing, r): a = math.radians(bearing); x, z = W.xz(W.END); return x + math.sin(a) * r, z - math.cos(a) * r


def points(W): return [(*W.xz(m, -e), k, f, m) for m, e, k, f in EDGE] + [(*spot(W, b, r), k, f, W.END) for b, r, k, f in BAY]


def rough(u, seed=5):
    """a shore's own wander, so many metres in or out"""
    R = np.random.default_rng(seed); n = int(u[-1] / 4) + 8; g = R.standard_normal(n); a = gaussian_filter1d(g, 9); b = gaussian_filter1d(R.standard_normal(n), 3); return np.interp(u, np.arange(n) * 4., a / a.std() * 3.4 + b / b.std() * 1.5)


def line(W, step=2.):
    """The shore as points every two metres: x, z, metres along it, unit normal to the sea (nx, nz), sand at its foot, cliff 0–1, dune 0–1, town 0–1, the road's metre."""
    P = points(W); q = np.array([p[:2] for p in P]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; u = np.arange(0, d[-1], step); g = lambda v, s=9: gaussian_filter1d(np.interp(u, d, v), s)
    x, z = g(q[:, 0], 6), g(q[:, 1], 6); tx, tz = np.gradient(gaussian_filter1d(x, 5)), np.gradient(gaussian_filter1d(z, 5)); L = np.hypot(tx, tz) + 1e-9; nx, nz = tz / L, -tx / L      # (the sea is on the left of the way we go)
    r = rough(u); near = W.tree.query(np.c_[x, z])[0]; r = np.where(near < 40, np.maximum(r, -2) * .6, r); x, z = x + nx * r, z + nz * r; kind = lambda k: g([1. * (p[2] == k) for p in P], 7)
    return dict(x=x, z=z, u=u, nx=nx, nz=nz, foot=g([p[3] for p in P]), cliff=kind('c'), dune=kind('d'), mouth=kind('m'), town=kind('t'), m=np.interp(u, d, [p[4] for p in P]))


def edge_xz(W): L = line(W); return [np.c_[L['x'], L['z']]]


def shore(W, CELL=3.):
    """f(x, z) → metres inland (+) or out to sea (−) of the edge, and the place along it"""
    from scipy.spatial import cKDTree
    from PIL import Image, ImageDraw
    L = line(W); T = cKDTree(np.c_[L['x'], L['z']]); x0, z0 = L['x'].min() - 60, L['z'].min() - 60; w, h = int((L['x'].max() - x0 + 60) / CELL), int((L['z'].max() - z0 + 60) / CELL); im = Image.new('1', (w, h)); ring = np.r_[np.c_[L['x'], L['z']], [(L['x'][-1] - 3000, L['z'][-1] + 2500), (L['x'][0] - 1500, L['z'][0] + 3500)]]
    ImageDraw.Draw(im).polygon([(float((a - x0) / CELL), float((b - z0) / CELL)) for a, b in ring], fill=1); sea_ = np.array(im)
    def f(x, z):      # (close by the way the shore faces tells the two sides apart, further off the filled map)
        x, z = np.ravel(x).astype(float), np.ravel(z).astype(float); d, i = T.query(np.c_[x, z]); a, b = np.clip(((x - x0) / CELL).astype(int), 0, w - 1), np.clip(((z - z0) / CELL).astype(int), 0, h - 1); sea = sea_[b, a]; n = d < 9; sea = np.where(n, (x - L['x'][i]) * L['nx'][i] + (z - L['z'][i]) * L['nz'][i] > 0, sea); return np.where(sea, -d, d), i
    return L, f
