"""[philadelphia, 30 Dec 2026, after tools/chicago/land.py] Land and water: a city drawn to the road's own heights, the Delaware brought up to its avenue, the Schuylkill beside Kelly Drive, Lemon Hill and the museum's hill. The tide stands at 0 in both rivers. ground.py writes it into the route's files.
  python3 -m philadelphia.land out.png   (in tools/)     a shaded map of it"""
import math
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from . import plan as P
from .plan import BOATS, DELAWARE, END, FAIRMOUNT, FIRST, FRANKFORD, KELLY, L, LASTSTEP, RAMP0, S, SEDGLEY, SUMMIT, PLAZA, at, height, off
CELL = 5; X0, X1, Y0, Y1 = -3500, 3900, -4200, 4200
ROAD = LineString(L)
def strip(a, b, l, r, step=4): m = np.append(np.arange(a, b, step), b); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)

# ---- the Delaware: its quay stands 27 m right of the avenue's middle, in two stretches 15, so that the water is seen from the saddle
QUAY_D, NEAR_D = 27.0, 15.5
NEAR = ((P.was(4100), P.was(4490)), (P.was(5345), P.was(5655)))      # [31 Dec 2026] where the river comes right up to the avenue: open water at the rider's side
def quay(m): return QUAY_D + (NEAR_D - QUAY_D) * max(float(np.interp(m, [a - 34, a, b, b + 34], [0, 1, 1, 0])) for a, b in NEAR)
_q = [tuple(off(m, quay(m))) for m in np.arange(DELAWARE + 34, FRANKFORD - 60, 6)]
_e = lambda Q: [P.e(*q)[:2] for q in Q]
DELA = Polygon([*_e([(1700, -4400), (1980, -2200), (2050, -900), (2060, -330)]), *_q, *_e([(2720, 1690), (2980, 1900), (3500, 2250), (4300, 2600)]), (4300, 2640), (4300, -4400)]).buffer(0)
JERSEY = Polygon(_e([(2850, -4400), (2900, -1500), (2960, -200), (3080, 700), (3300, 1500), (4300, 2300), (5300, 2300), (5300, -4400)]))      # the far shore
DELA = DELA.difference(JERSEY).buffer(0)
# ---- the Schuylkill: 17 m right of Kelly Drive, behind the boathouses 47 m, then round the foot of the museum's hill
_kd = lambda m: float(np.interp(m, [KELLY, BOATS - 60, BOATS - 10, SEDGLEY + 30], [17, 17, 46, 48]))
_k = [tuple(off(m, _kd(m))) for m in np.arange(KELLY + 34, SEDGLEY + 30, 6)]
SCHU = Polygon([(-2620, 4400), (-2440, 3150), (-2375, 2900), *_k, (-1735, 2040), (-1650, 1900), (-1625, 1700), (-1560, 1420), (-1440, 1000), (-1380, 200), (-1500, -1200), (-1900, -4400), (-2080, -4400), (-1690, -1200), (-1560, 200), (-1640, 1000), (-1770, 1420), (-1850, 1720), (-1960, 1930), (-2180, 2040), (-2330, 2180), (-2350, 2450), (-2440, 2690), (-2570, 2900), (-2640, 3150), (-2820, 4400)]).buffer(0)
WATER = unary_union([DELA, SCHU])
# ---- the hills
_t = math.radians(45); _U = np.array((math.sin(-_t), math.cos(_t))); _V = np.array((_U[1], -_U[0]))      # the museum's axis (north-west) and across it
def onhill(x, y): d = np.stack([x - P.TOP[0], y - P.TOP[1]], -1); return d @ _U, d @ _V      # metres behind the last step, metres right of the axis
HALF_STEPS = 34.0


def raster(geom, shape, x0=X0, y1=Y1, cell=CELL, k=2):
    from PIL import Image, ImageDraw
    im = Image.new('L', (shape[1] * k, shape[0] * k), 0); d = ImageDraw.Draw(im); q = lambda R: [((x - x0) / cell * k + k / 2, (y1 - y) / cell * k + k / 2) for x, y in R]
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(q(g.exterior.coords), fill=255); [d.polygon(q(h.coords), fill=0) for h in g.interiors]
    return np.asarray(im.resize((shape[1], shape[0]), Image.BOX), float) / 255
def smooth(a, b, v): k = np.clip((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
_g = {}
def field():
    """the ground on a 5 m grid (rows from the north), and how far each cell is from the road"""
    if _g: return _g['H'], _g['d']
    x, y = np.arange(X0, X1 + 1, CELL), np.arange(Y1, Y0 - 1, -CELL); X, Y = np.meshgrid(x, y); shape = X.shape
    T = cKDTree(L); d, _ = T.query(np.c_[X.ravel(), Y.ravel()], distance_upper_bound=520); d = np.where(np.isfinite(d), d, 520.).reshape(shape)
    M = np.array([m for m in np.arange(0, RAMP0 - 20, 18)]); Q = np.array([at(m) for m in M]); hq = np.array([height(m) for m in M]); R_ = np.full(shape, 9.0); idx = np.flatnonzero((d < 500).ravel()); PX = np.c_[X.ravel()[idx], Y.ravel()[idx]]
    for c in range(0, len(idx), 60000): q = PX[c:c + 60000]; w = 1 / (((q[:, None, 0] - Q[None, :, 0]) ** 2 + (q[:, None, 1] - Q[None, :, 1]) ** 2) + 30) ** 1.8; R_.ravel()[idx[c:c + 60000]] = (w * hq).sum(1) / w.sum(1)
    base = 9 + 9 * smooth(1200, 2600, Y) * smooth(1500, 300, X); H = R_ * (1 - smooth(160, 500, d)) + base * smooth(160, 500, d) - .55
    H = np.maximum(H, 28 * np.exp(-(((X + 1870) / 170) ** 2 + ((Y - 2500) / 190) ** 2) ** 1.6) * smooth(14, 80, d) + H * (1 - smooth(14, 80, d)))      # Lemon Hill
    # the museum's hill: level behind the steps, down to the streets all round
    u, v = onhill(X, Y); out = np.hypot(np.maximum(0, np.maximum(-u, u - 215)), np.maximum(0, np.abs(v) - 118)); side = np.maximum(0, np.abs(v) - 118); hill = SUMMIT - .1 - .42 * np.where(u < 0, out * 0 + np.hypot(side, 0), out)
    front = np.interp(u, [-170, -56, -55, 0], [PLAZA - 1.6, PLAZA - .1, PLAZA - .1, SUMMIT - .5]); wing = smooth(HALF_STEPS, HALF_STEPS + 60, np.abs(v)); f_ = front - .10 * np.maximum(0, np.abs(v) - HALF_STEPS) * smooth(-60, -20, u)
    H = np.where(u >= 0, np.maximum(H, np.minimum(hill, SUMMIT - .1)), H); z = (u < 0) & (u > -170) & (np.abs(v) < 150); f_ = np.where((np.abs(v) < HALF_STEPS + 3) & (u > -62), np.interp(u, [-62, -56, 0], [PLAZA - .8, PLAZA - 1.6, SUMMIT - 3.4]), f_); H = np.where(z, f_ * (1 - smooth(110, 150, np.abs(v))) * smooth(-170, -110, u) + H * (1 - (1 - smooth(110, 150, np.abs(v))) * smooth(-170, -110, u)), H)
    for a, b, r in ((0, RAMP0, 11.0),):      # beside every leg its own level
        for m in np.arange(a, b, 2.5):
            px, py = off(m); h = height(m) - .55; i0, j0 = int((Y1 - py - r) / CELL), int((px - r - X0) / CELL); n = int(2 * r / CELL) + 3; s = (slice(i0, i0 + n), slice(j0, j0 + n)); q = np.hypot(X[s] - px, Y[s] - py); w = 1 - smooth(7.5, r, q); H[s] = H[s] * (1 - w) + h * w
    H = np.where((d > 13) & ~((u > -80) & (u < 30) & (np.abs(v) < 60)), ndimage.gaussian_filter(H, .7), H)
    wet = raster(WATER, shape) > .5; e = ndimage.distance_transform_edt(wet) * CELL; o = ndimage.distance_transform_edt(~wet) * CELL
    west = (X < -1900) & (Y > 1900); H = np.where(west & (o > 0) & (d > 40) & (raster(box(-3500, 1500, -2150, 3000).difference(SCHU), shape) > .5) & (X < -2300), np.maximum(H, np.minimum(1.2 + o * .30, 15)), H)      # the far bank, a railway along it
    bank = (X < -1500) & (Y > 1950) & (o < 18) & (X > -2420); H = np.where(bank & (o > 0), np.minimum(H, 1.0 + o * .24), H)      # grass down to the water
    H = np.where(wet, -1.6 - np.minimum(e * .25, 6), H); _g.update(H=H, d=d, x=x, y=y, wet=wet); return H, d
def ground(x, y):
    H, _ = field(); i, j = (Y1 - y) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; return float((H[a, b] * (1 - v) + H[a, b + 1] * v) * (1 - u) + (H[a + 1, b] * (1 - v) + H[a + 1, b + 1] * v) * u)
def hillat(a, b): p = np.array(P.TOP) + a * _U + b * _V; return float(p[0]), float(p[1])      # a metres behind the last step, b right of the axis -> the map


if __name__ == '__main__':
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import LightSource
    H, d = field(); print('shape', H.shape, 'heights', H.min(), H.max()); f, ax = plt.subplots(1, 2, figsize=(24, 13)); ls = LightSource(315, 40); C = ls.shade(np.clip(H, -4, 34), plt.cm.terrain, vmin=-14, vmax=40, vert_exag=5, dx=5, dy=5)
    for a, w in zip(ax, ((X0, X1, Y0, Y1), (-2700, -900, 1300, 3100))): a.imshow(C, extent=(X0, X1, Y0, Y1)); a.plot(*L.T, 'r', lw=.8); a.set_xlim(w[0], w[1]); a.set_ylim(w[2], w[3])
    f.tight_layout(); f.savefig(sys.argv[1], dpi=52)
