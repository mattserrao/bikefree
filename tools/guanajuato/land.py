"""[guanajuato, 28 Dec 2026] The land: the real hills with the houses taken off (the survey has the roofs in it), the road's own height beside the road, the two sunk streets cut open (their roofs are models: ways.py), the fall below the lookout, the old dam and its water. ground(x, y) is what everything stands on; surface(x, y) the same with the sunk streets closed: the street level above them."""
import math, os
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import Polygon
from . import plan
from .plan import ROOT
from .rd import BORES, CANDLE0, CANDLE1, DAM, END, GARDENS, L, LOOKOUT, MID0, MID1, PASEO, RAVINE, RIDGE, ROOF, S, SUNK, UNDER0, UNDER1, Y as RY, at, height, off, over, way, within
CELL = 5; X0, X1, Y0, Y1 = -3300, 3500, -4000, 2800
WATER = 2089.6
from .rd import strip as _strip
LAKE = _strip(5205, 5610, -80, -15.5, 8).buffer(9).buffer(-9).union(Polygon([(858, -1436), (905, -1428), (980, -1440), (1045, -1455), (1074, -1486), (1068, -1530), (1030, -1553), (960, -1542), (890, -1516), (850, -1488)])).buffer(12).buffer(-20).buffer(8)
DAMWALL = ((846, -1432), (838, -1494))      # the crest of the old dam, north to south; the park lies below it
BIG = 1.32      # the basilica, so many times as large as its model
BASILICA = ((-18, 86), (-.90, .44)); THEATRE_ = ((-58, -62), (.68, .73)); MARKETHALL = ((-692, 240), (.36, .93))      # where the great sights stand: the middle of the front, the way it looks (east, north)
N8 = lambda v: np.array(v, float) / np.hypot(*v)
def foot(p, f, W, D, grow=0): f = N8(f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
SQUARE = Polygon([(-182, 188), (-150, 184), (-104, 172), (-62, 150), (-34, 124), (-18, 78), (-44, 30), (-60, 40), (-100, 98), (-140, 140), (-172, 168)])      # the Plaza de la Paz
GARDEN = Polygon([(-6, 6), (34, -14), (52, -46), (8, -30), (-14, -8)]).buffer(2)      # the Jardín de la Unión
FLATS = [(foot(*BASILICA, 40, 69, 4), 2021.0), (foot(*THEATRE_, 34, 40, 4), 2020.8), (foot(*MARKETHALL, 62, 26, 5), 2006.7), (SQUARE, 2019.9), (GARDEN, 2020.6)]


def _dem():
    f = os.path.join(ROOT, 'tools/guanajuato/hills.npz')
    if os.path.exists(f): return np.load(f)['h'].astype(float)
    import build_terrain_grid as B      # (once: the survey's heights every 20 m, houses and all)
    n, w = plan.ll(X0, Y1); s, e = plan.ll(X1, Y0); M = B.Mosaic(n, w, s, e); g, h = np.arange(X0, X1 + 1, 20.), np.arange(Y1, Y0 - 1, -20.); X, Y = np.meshgrid(g, h); H = np.round(M.sample(plan.LAT0 + Y / plan.KY, plan.LON0 + X / plan.KX)).astype('i2'); np.savez_compressed(f, h=H); return H.astype(float)
def smooth(a, b, v): k = np.clip((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
_g = {}
def ras(geom, shape, grow=0):
    from PIL import Image, ImageDraw
    im = Image.new('L', (shape[1], shape[0]), 0); d = ImageDraw.Draw(im); q = lambda P: [((a - X0) / CELL, (Y1 - b) / CELL) for a, b in P]; geom = geom.buffer(grow) if grow else geom
    for g in getattr(geom, 'geoms', [geom]):
        if g.geom_type != 'Polygon' or g.is_empty: continue
        d.polygon(q(g.exterior.coords), fill=1); [d.polygon(q(h.coords), fill=0) for h in g.interiors]
    return np.asarray(im) > 0


def field():
    """the ground on a 5 m grid (rows from the north): H as drawn, T with the sunk streets closed; d: how far each cell is from the road"""
    if _g: return _g['H'], _g['d']
    x, y = np.arange(X0, X1 + 1, CELL), np.arange(Y1, Y0 - 1, -CELL); X, Y = np.meshgrid(x, y); D = _dem(); sh = X.shape
    bare = ndimage.gaussian_filter(ndimage.grey_opening(D, (7, 7)), 1.6); wild = ndimage.gaussian_filter(D, .9); hi = smooth(2150, 2210, ndimage.gaussian_filter(D, 4)); bare = bare * (1 - hi) + ndimage.gaussian_filter(D, 1.9) * hi      # (the survey's heights are whole metres: any sharper and they comb the mountains)
    bare = ndimage.map_coordinates(bare, [(Y1 - Y) / 20, (X - X0) / 20], order=3, mode='nearest')
    P = np.c_[X.ravel(), Y.ravel()]; d, i = cKDTree(L).query(P, distance_upper_bound=420); near = np.isfinite(d); i = np.where(near, i, 0); d = np.where(near, d, 420.).reshape(sh); im = np.where(near, S[np.minimum(i, len(S) - 1)], -1).reshape(sh)
    # every metre of road pulls the ground to its own height, the nearer the harder; the sunk streets pull it to the street above them
    M = np.arange(0, END, 12); Q = np.array([at(m) for m in M]); hq = np.array([height(m) + over(m) for m in M]); R = np.full(sh, np.nan); k = (d < 330).ravel(); Pk = P[k]; out = np.empty(len(Pk))
    for a in range(0, len(Pk), 20000): q = Pk[a:a + 20000]; w = 1 / (((q[:, None, 0] - Q[None, :, 0]) ** 2 + (q[:, None, 1] - Q[None, :, 1]) ** 2) + 9) ** 1.7; out[a:a + 20000] = (w * hq).sum(1) / w.sum(1)
    R.ravel()[k] = out; t = smooth(14, 150, d); H = np.where(d < 330, np.nan_to_num(R) * (1 - t) + bare * t, bare)
    # below the lookout the slope falls at once behind the parapet: the whole town lies open to the rider
    for a, b, deep in ((LOOKOUT - 430, LOOKOUT + 40, 15),):
        for m in np.arange(a, b, 2.5):
            e = float(smooth(a, a + 90, m) * (1 - smooth(b - 30, b, m)))
            for r in np.arange(8, 74, 2.5): p = off(m, -r); i_, j_ = int(round((Y1 - p[1]) / CELL)), int(round((p[0] - X0) / CELL)); H[i_, j_] = min(H[i_, j_], height(m) - e * min(deep + (r - 8) * .34, (r - 5.5) * 2.4) + (1 - e) * 40)
    # the dam: water to the brim, its wall, the park a few metres below it
    lk = ras(LAKE, sh); e = ndimage.distance_transform_edt(lk) * CELL; o = ndimage.distance_transform_edt(~lk) * CELL; low = np.minimum(1, smooth(0, 14, 846 - X)) * (X > 740) * (Y < -1416) * (Y > -1510); H = np.where(low > 0, H * (1 - low) + np.minimum(H, 2080 + (846 - X) * -.03) * low, H); H = np.where((o < 26) & (d > 9) & (X > 846), np.clip(H, WATER + .5, WATER + 3.4), H)
    for g, h in FLATS: k_ = ndimage.distance_transform_edt(~ras(g, sh)) * CELL; H = np.where(k_ < 16, h * (1 - smooth(0, 16, k_)) + H * smooth(0, 16, k_), H)
    H = np.where(d > 12, ndimage.gaussian_filter(H, .8), H); T = H.copy()
    # beside every leg its own level under road and pavement
    j = np.clip(im, 0, None); hr = np.interp(j, S, RY); up = np.interp(j, S, [over(m) for m in S]); sunk = up > .05
    T = np.where((d < 9.5) & ~sunk, hr - .55, T); T = np.where((d < 17) & sunk, hr + up - .25, T); H = np.where((d < 9.5) & ~sunk, hr - .55, H); H = np.where((d < 14.6) & sunk, np.minimum(T, hr - 1.0), np.where((d < 17) & sunk, T, H))      # (under the pavement behind the walls the ground stays low: its cells are 5 m wide)
    H = np.where(lk & (d > 8), np.minimum(H, WATER - 1.6 - np.minimum(e * .12, 6)), H); _g.update(H=H, T=T, d=d, im=im, x=x, y=y, lake=lk); return H, d
def _at(A, x, y): i, j = (Y1 - y) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; return float((A[a, b] * (1 - v) + A[a, b + 1] * v) * (1 - u) + (A[a + 1, b] * (1 - v) + A[a + 1, b + 1] * v) * u)
def ground(x, y): return _at(field() and _g['H'], x, y)
def surface(x, y): return _at(field() and _g['T'], x, y)


if __name__ == '__main__':
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import LightSource
    H, d = field(); x, y = _g['x'], _g['y']; f, ax = plt.subplots(1, 2, figsize=(26, 13)); i = (y > -1950) & (y < 800); j = (x > -1300) & (x < 1500); q = H[np.ix_(i, j)]; ls = LightSource(315, 40); e = (-1300, 1500, -1950, 800)
    ax[0].imshow(ls.shade(q, plt.cm.terrain, vmin=1960, vmax=2220, blend_mode='soft', dx=5, dy=5), extent=e); ax[0].contour(x[j], y[i], q, levels=np.arange(1980, 2260, 20), colors='k', linewidths=.4); ax[0].plot(*np.r_[L, L[:1]].T, 'r', lw=1); [ax[0].text(*at(m), str(m), fontsize=7) for m in range(0, int(END), 200)]
    ax[1].imshow(ls.shade(H, plt.cm.terrain, vmin=1900, vmax=2600, dx=5, dy=5), extent=(X0, X1, Y0, Y1)); f.tight_layout(); f.savefig(sys.argv[1], dpi=52)
    s = np.hypot(*np.gradient(H)) / CELL; print('steep cells within 60 m of the road', int(((s > 1.2) & (d < 60)).sum()), 'heights', H.min().round(), H.max().round())
