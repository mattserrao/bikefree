"""[chicago, 28 Dec 2026] Land and water: the lake's shore brought near the Drive, the point with the planetarium, the river with its walls, and a level city drawn to the road's own heights (the lake's level is 0). ground(x, y) is what everything stands on."""
import math
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from . import plan as P
from .plan import END, FOOT, FBRIDGE, KINZIE, L, MBRIDGE, MOUTH, OVER, QUAY, RAMP, S, STATE1, UNDER, WACKER2, WBRIDGE, at, height, off
CELL = 5; X0, X1, Y0, Y1 = -3800, 4000, -4400, 4600
ROAD = LineString(L)
def strip(a, b, l, r, step=4): m = np.append(np.arange(a, b, step), b); return Polygon([tuple(off(x, l)) for x in m] + [tuple(off(x, r)) for x in m[::-1]]).buffer(0)

# ---- the shore, south to north (48 m or so east of the Drive's middle, so that the water is seen from the saddle)
SHORE = [(760, -4500), (660, -3200), (560, -2600), (520, -2160), (508, -1990), (468, -1916), (424, -1846), (416, -1760), (428, -1620), (424, -1000), (411, -420), (460, -318), (572, -230), (684, -128), (717, 20), (716, 345)]
SHORE_N = [(718, 430), (724, 740), (735, 745), (735, 803), (720, 808), (704, 930), (634, 1072), (541, 1250), (414, 1518), (300, 1762), (220, 1858), (60, 1912), (-40, 1930), (-96, 1990), (-140, 2110), (-168, 2240), (-260, 2600), (-460, 3300), (-760, 4700)]
CITY_S = Polygon([(-9000, -9000), (900, -9000), *SHORE, (-9000, 345)]); CITY_N = Polygon([(-9000, 345), (738, 345), *SHORE_N, (-9000, 9000)])
POINT = Polygon([(440, -2150), (440, -1985), (560, -2000), (800, -2052), (1180, -2046), (1330, -2020), (1390, -2085), (1330, -2150), (1180, -2114), (800, -2116), (560, -2100)]).buffer(8).buffer(-8)      # the point, the planetarium at its end
PIER = box(735, 742, 1560, 806)      # the long pier with the wheel
MOLE = LineString([(1230, 250), (1240, 560), (1420, 760)]).buffer(5)      # the breakwater with the lighthouse
_bw = lambda m: float(np.interp(m, [STATE1 + 10, STATE1 + 70], [13.4, 10.4]))      # (nearer once the ride is out in the open: the water is seen from the saddle)
_bank = [tuple(off(m, _bw(m))) for m in np.arange(FOOT + 60, WACKER2 + 92, 5)]      # the river's south wall: as far from the lower road as the quay is wide
RIVER = Polygon([(760, 345), (300, 352), (60, 374), *_bank, (-1250, 238), (-1262, 205), (-5000, 205), (-5000, 345), (-1262, 345), (-1250, 322), (-478, 332), (-300, 452), (-215, 474), (0, 456), (760, 430)]).buffer(0)
SOUTHBR = Polygon([(-1262, 210), (-1262, -900), (-1330, -5000), (-1420, -5000), (-1346, -900), (-1346, 210)])      # the river's south arm, seen from the bridges only
LAND = unary_union([CITY_S, CITY_N, POINT, PIER, MOLE]).difference(unary_union([RIVER, SOUTHBR]))
BEACH = Polygon([(300, 1700), (300, 1762), (220, 1858), (60, 1912), (-40, 1930), (-96, 1990), (-140, 2110), (-168, 2240), (-190, 2240), (-160, 2095), (-120, 1960), (-40, 1885), (110, 1866), (200, 1800), (262, 1700)])
# bridges the ride goes over: there the road stands on a model, the ground keeps out of it (plan metres)
def _span(m, away):      # from bank to bank
    a = b = m
    while RIVER.buffer(away).contains(Point(*at(a))): a -= 2
    while RIVER.buffer(away).contains(Point(*at(b))): b += 2
    return a, b
DECKS = {'drive': _span(MOUTH, 6), 'wells': _span(WBRIDGE, 3), 'franklin': _span(FBRIDGE, 3), 'michigan': (_span(MBRIDGE, 3)[0], OVER + 32)}      # (Michigan Avenue goes on over the lower road)
LOW = (RAMP + 40, STATE1 + 40)      # here the ride runs on the lower road, under the street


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
    T = cKDTree(L); d, i = T.query(np.c_[X.ravel(), Y.ravel()], distance_upper_bound=420); near = np.isfinite(d); d = np.where(near, d, 420.).reshape(shape)
    # the city's own level between the legs: each metre of street pulls the ground to its height (the lower road and the decks do not)
    M = np.array([m for m in np.arange(0, END, 14) if not LOW[0] < m < LOW[1] and not any(a - 4 < m < b + 4 for a, b in DECKS.values())]); Q = np.array([at(m) for m in M]); hq = np.array([height(m) for m in M])
    R_ = np.full(shape, 5.0); k = (d < 400).ravel(); idx = np.flatnonzero(k); PX = np.c_[X.ravel()[idx], Y.ravel()[idx]]
    for c in range(0, len(idx), 60000): q = PX[c:c + 60000]; w = 1 / (((q[:, None, 0] - Q[None, :, 0]) ** 2 + (q[:, None, 1] - Q[None, :, 1]) ** 2) + 30) ** 1.8; R_.ravel()[idx[c:c + 60000]] = (w * hq).sum(1) / w.sum(1)
    H = R_ * (1 - smooth(120, 400, d)) + 5.0 * smooth(120, 400, d) - .55
    shore = ndimage.distance_transform_edt(raster(LAND, shape) > .5) * CELL; east = X > 380      # beside the lake the lawn falls to the water's wall
    H = np.where((X > 330) & (Y < 1700) & (Y > -2000) & (shore < 46), np.minimum(H, np.interp(shore, [0, 10, 46], [1.6, 1.9, 3.6])), H)
    H = np.where(raster(POINT, shape) > .5, np.minimum(H, np.interp(shore, [0, 8, 30], [1.6, 2.4, 3.9])), H); H = np.where(raster(PIER.union(MOLE), shape) > .5, 2.2, H)
    b = raster(BEACH, shape) > .5; H = np.where(b, np.interp(ndimage.distance_transform_edt(b) * 0 + shore, [0, 12, 60], [-.25, .55, 2.6]), H)
    # beside every leg its own level; the lower road last, so that it wins under Michigan Avenue
    def bed(a, b, r, dn):
        for m in np.arange(a, b, 2.5):
            px, py = off(m); h = height(m) - dn; i0, j0 = int((Y1 - py - r) / CELL), int((px - r - X0) / CELL); n = int(2 * r / CELL) + 3; s = (slice(i0, i0 + n), slice(j0, j0 + n)); q = np.hypot(X[s] - px, Y[s] - py); w = H[s]; own = np.abs(q - d[s]) < 1.4; w[(q < r) & own] = h
    cut = [0, *[v for a, b in sorted(DECKS.values()) for v in (a, b)], END]
    for a, b in zip(cut[::2], cut[1::2]): bed(a, b, 11, .55)
    under = raster(strip(LOW[0] + 60, STATE1 + 14, -16, 14), shape) > .3; H = np.where(under, np.minimum(H, P.LOWER - .6), H); bed(*LOW, 13, .6)
    for m in np.arange(LOW[0], LOW[1], 2.5):      # (right across, whatever lies over it)
        px, py = off(m); i0, j0 = int((Y1 - py - 12) / CELL), int((px - 12 - X0) / CELL); s = (slice(i0, i0 + 7), slice(j0, j0 + 7)); q = np.hypot(X[s] - px, Y[s] - py); H[s] = np.where(q < 12, np.minimum(H[s], height(m) - .6), H[s])
    H = np.where(d > 12, ndimage.gaussian_filter(H, .6), H)
    sea = raster(LAND.buffer(-1.5).difference(unary_union([RIVER, SOUTHBR]).buffer(7.5).difference(ROAD.buffer(6.5))), shape) < .5; e = ndimage.distance_transform_edt(sea) * CELL; H = np.where(sea, -1.6 - np.minimum(e * .05, 9), H)
    _g.update(H=H, d=d, x=x, y=y, sea=sea); return H, d
def ground(x, y):
    H, _ = field(); i, j = (Y1 - y) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; return float((H[a, b] * (1 - v) + H[a, b + 1] * v) * (1 - u) + (H[a + 1, b] * (1 - v) + H[a + 1, b + 1] * v) * u)


if __name__ == '__main__':
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    H, d = field(); print('decks', {k: (round(a), round(b)) for k, (a, b) in DECKS.items()}, 'shape', H.shape); f, ax = plt.subplots(1, 2, figsize=(20, 13)); ax[0].imshow(np.clip(H, -4, 11), extent=(X0, X1, Y0, Y1), cmap='terrain'); ax[0].plot(*L.T, 'r', lw=.8); ax[1].imshow(np.clip(H, -4, 11), extent=(X0, X1, Y0, Y1), cmap='terrain'); ax[1].plot(*L.T, 'r', lw=.8); ax[1].set_xlim(-1400, 900); ax[1].set_ylim(-200, 900); f.tight_layout(); f.savefig(sys.argv[1], dpi=60)
