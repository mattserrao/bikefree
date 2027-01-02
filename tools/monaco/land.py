"""[monaco, 27 Dec 2026] Land and water: the real shoreline (osm.json), the hills behind as the survey has them with the houses taken off, and the ground beside the road drawn to the road's own heights. ground(x, y) is what everything stands on."""
import json, math, os
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from . import plan
from .plan import ROOT
from .rd import CHICANE, DEVOTE, END, HAIRPIN, LAST, MASSENET, MIRABEAU, PORTIER, POOL, RASCASSE, ROAD, S, L, SQUARE, TABAC, TUN0, TUN1, at, find, height, line, off, strip, way
O = json.load(open(os.path.join(ROOT, 'tools/monaco/osm.json'))); K = plan.GROWN
for _p in O['sea']: _p[:] = [[(x * K, y * K) for x, y in _p[0]], [[(x * K, y * K) for x, y in h] for h in _p[1]]]
O['piers'] = [[(x * K, y * K) for x, y in p] for p in O['piers']]; O['buildings'] = [[b[0] * K, b[1] * K, *b[2:]] for b in O['buildings']]
SEA0 = unary_union([Polygon(p, h).buffer(0) for p, h in O['sea']])
# the shore made plain: small notches gone, and room beside the road for a quay (EDGE m from its middle, on the left)
EDGE = 7.6
QUAYS = [(PORTIER + 20, CHICANE - 30), (CHICANE + 34, TABAC - 14), (TABAC + 18, POOL - 24), (2650, 2715), (2735, RASCASSE - 30)]      # where the water (or the sea) lies on the left
SEA = SEA0.buffer(3).buffer(-6).buffer(3).difference(ROAD.buffer(EDGE)); SEA = unary_union([g for g in getattr(SEA, 'geoms', [SEA]) if g.area > 4000])
SEA = SEA.union(box(453, 380, 700, 556).difference(ROAD.buffer(EDGE)))      # (open sea off Portier, up to a promenade along the north of the bay)
SEA = SEA.union(strip(TUN0 + 6, TUN1 - 6, -130, -9.2).buffer(-4).buffer(4)).buffer(.3).simplify(.4)      # (the sea comes right under the tunnel's open side)
MOLES = [box(100, -100, 210, 80).difference(SEA0), box(170, -330, 640, 60).difference(SEA0)]
LANDS = box(-2600, -2400, 2600, 2600)      # (the survey says where the coast runs beyond the map's edge)

# ---- the ground
CELL = 5; X0, X1, Y0, Y1 = -3400, 3400, -2900, 3900
def _dem():
    f = os.path.join(ROOT, 'tools/monaco/hills.npz')
    if os.path.exists(f): return np.load(f)['h'].astype(float)
    import build_terrain_grid as B      # (once: the survey's heights every 20 m, houses and all)
    n, w = plan.ll(X0, Y1); s, e = plan.ll(X1, Y0); M = B.Mosaic(n, w, s, e); g, h = np.arange(X0, X1 + 1, 20.), np.arange(Y1, Y0 - 1, -20.); X, Y = np.meshgrid(g, h); H = np.round(M.sample(plan.LAT0 + Y / plan.KY, plan.LON0 + X / plan.KX)).astype('i2'); np.savez_compressed(f, h=H); return H.astype(float)
def smooth(a, b, v): k = np.clip((v - a) / (b - a), 0, 1); return k * k * (3 - 2 * k)
ROCK = Polygon([(-488, -560), (-462, -507), (-395, -497), (-300, -492), (-200, -500), (-60, -478), (60, -452), (150, -440), (215, -470), (235, -560), (150, -660), (-40, -720), (-300, -700), (-480, -640)])      # the Rock, the palace at its west end
ROCKTOP = 54.0
PALACE = ((-322, -519), (.06, 1))      # its front along the rim, looking at the harbour
# the climb's falling side: down to the harbour street's own level behind a wall WALL m right of the road
WALL = 7.4
LOWER = [(DEVOTE + 22, 655)]
# where the great sights stand: the middle of the front, the way it looks (east, north)
CASINO = ((126, 380), (.72, -.69)); HOTEL = ((266, 270), (-1, .10)); CAFE = ((240, 348), (-.96, .28))      # (the Casino is moved across its square, so that the climb's last bend looks straight at it; in life it stands on the right)
SQ = Polygon([(120, 318), (176, 286), (226, 262), (262, 250), (262, 300), (238, 330), (246, 366), (214, 402), (184, 420), (150, 430), (100, 372)])
def foot(p, f, W, D, grow=0): f = np.array(f, float) / np.hypot(*f); t = np.array((-f[1], f[0])); p = np.array(p, float); return Polygon([p + t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) + f * grow, p - t * (W / 2 + grow) - f * (D + grow), p + t * (W / 2 + grow) - f * (D + grow)])
FLATS = [(foot(*CASINO, 66, 60, 5), 43.6), (foot(*HOTEL, 46, 24, 3), 43.4), (foot(*CAFE, 34, 16, 4), 43.6), (SQ, 43.6)]
_g = {}
def field():
    """the ground on a 5 m grid: H (rows from the north), and how far each cell is from the road"""
    if _g: return _g['H'], _g['d']
    x, y = np.arange(X0, X1 + 1, CELL), np.arange(Y1, Y0 - 1, -CELL); X, Y = np.meshgrid(x, y); D = _dem()
    bare = ndimage.gaussian_filter(ndimage.grey_opening(D, (11, 11)), 2.0); wild = ndimage.gaussian_filter(D, .9); hi = smooth(170, 300, ndimage.gaussian_filter(D, 4)); bare = bare * (1 - hi) + (wild + .9 * (wild - ndimage.gaussian_filter(D, 6))) * hi      # (above the town the survey's own cliffs and gullies, a little sharper)
    bare = ndimage.map_coordinates(bare, [(Y1 - Y) / 20, (X - X0) / 20], order=3, mode='nearest')      # (cubic: straight pieces between the survey's points drew ribs down the mountain)
    far = np.maximum(X ** 2 + Y ** 2, 1) ** .5; wet0 = bare < 1.5
    def ras(geom, grow=0):
        from PIL import Image, ImageDraw
        im = Image.new('L', (X.shape[1], X.shape[0]), 0); d = ImageDraw.Draw(im); q = lambda P: [((a - X0) / CELL, (Y1 - b) / CELL) for a, b in P]; geom = geom.buffer(grow) if grow else geom
        for g in getattr(geom, 'geoms', [geom]):
            if g.geom_type != 'Polygon' or g.is_empty: continue
            d.polygon(q(g.exterior.coords), fill=1); [d.polygon(q(h.coords), fill=0) for h in g.interiors]
        return np.asarray(im) > 0
    known = ras(box(-500, -700, 640, 640)); sea = np.where(known, ras(SEA, 3.4), wet0)      # (the land's edge 3 m inside the walls that stand at the water)
    P = np.c_[X.ravel(), Y.ravel()]; T = cKDTree(L); d, i = T.query(P, distance_upper_bound=400); near = np.isfinite(d); d = np.where(near, d, 400.).reshape(X.shape)
    # between the legs: every metre of road pulls the ground to its own height, the nearer the harder
    M = np.arange(0, END, 12); Q = np.array([at(m) for m in M]); hq = np.array([height(m) for m in M]); R_ = np.full(X.shape, np.nan); k = (d < 330).ravel(); Pk = P[k]; w = 1 / (((Pk[:, None, 0] - Q[None, :, 0]) ** 2 + (Pk[:, None, 1] - Q[None, :, 1]) ** 2) + 9) ** 1.7; R_.ravel()[k] = (w * hq).sum(1) / w.sum(1)
    H = np.maximum(bare - 4, 4.0); t = smooth(18, 210, d); H = np.where(d < 330, np.nan_to_num(R_) * (1 - t) + np.maximum(H, np.nan_to_num(R_) * .5) * t, H)
    # the Rock: a level town; its cliff is sculpted before this slope (rock.py)
    r = ndimage.distance_transform_edt(ras(ROCK)) * CELL; up = smooth(11, 27, r); H = np.where(r > 0, 6 + (ROCKTOP - 6) * up, H); o = ndimage.distance_transform_edt(~ras(ROCK)) * CELL; H = np.where((r <= 0) & (o < 60) & (Y < -380) & (X > -330), np.minimum(H, 5.0), H)
    # flat quays: the harbour side of everything
    flat = ras(unary_union([strip(CHICANE - 40, TABAC, -60, 7.5), strip(TABAC, END + DEVOTE - 40, -80, 60).intersection(box(-330, -480, 40, 40)), *MOLES])); H = np.where(flat, np.minimum(H, np.where(X < -330, 6, 3.0)), H)
    legs = lambda a, b, l, r: ras(strip(a, b, l, r))
    # below the climb: the harbour street's level, from the wall to the houses' feet
    low = ras(Polygon([tuple(off(m, WALL + 1.5)) for m in np.arange(DEVOTE + 24, 660, 4)] + [tuple(off(m, 0)) for m in np.arange(TUN1 + 10, TABAC - 6, 4)])); H = np.where(low, np.minimum(H, 3.4), H)
    # the tunnel: the road runs at the sea's level under a deck; the hill begins behind its inner wall
    tun = legs(TUN0 - 6, TUN1 + 6, -16, 15); H = np.where(tun, 4.0, H); H = np.where(legs(TUN0 - 20, TUN1 + 20, -60, 0), np.minimum(H, 3.2), H)
    # level ground under the great sights
    for g, h in FLATS: k_ = ndimage.distance_transform_edt(~ras(g)) * CELL; H = np.where(k_ < 14, h * (1 - smooth(0, 14, k_)) + H * smooth(0, 14, k_), H)
    # beside every leg its own level, under road and pavement (the lower leg wins where two are close)
    for a, b in ((0, END),):
        for m in np.arange(a, b, 2.5): _set(H, X, Y, *off(m), 9.5, height(m) - .55, d)
    for m in np.arange(HAIRPIN + 18, HAIRPIN + 104, 2.0): i, j = int(round((Y1 - off(m)[1]) / CELL)), int(round((off(m)[0] - X0) / CELL)); q = np.hypot(X[i - 3:i + 4, j - 3:j + 4] - off(m)[0], Y[i - 3:i + 4, j - 3:j + 4] - off(m)[1]); w = H[i - 3:i + 4, j - 3:j + 4]; w[q < 13] = np.minimum(w[q < 13], height(m) - .75)      # (by the hairpin the lower leg wins: the upper one stands on its wall)
    prom = ras(box(446, 552, 704, 594)); H = np.where(prom & (d > 11), np.minimum(H, 3.0), H)      # Portier's promenade: level, its houses' backs to the slope (city.py)
    hl = ndimage.gaussian_filter(H, .7); H = np.where(d > 11, hl, H)
    # the sea's bed, and the beach nobody sees
    e = ndimage.distance_transform_edt(sea) * CELL; sea = sea & (d > 7.2); H = np.where(sea, np.minimum(-1.6, -1.2 - np.minimum(e * .09, 24)), np.maximum(H, 1.2)); H = np.where(flat & (d > 9) & (X > -258), np.minimum(H, 2.9), H); _g.update(H=H, d=d, x=x, y=y, sea=sea); return H, d
def _set(H, X, Y, px, py, r, h, d):
    i0, i1 = int((Y1 - py - r) / CELL), int((Y1 - py + r) / CELL) + 2; j0, j1 = int((px - r - X0) / CELL), int((px + r - X0) / CELL) + 2; q = np.hypot(X[i0:i1, j0:j1] - px, Y[i0:i1, j0:j1] - py); w = H[i0:i1, j0:j1]; own = np.abs(q - d[i0:i1, j0:j1]) < 1.3; w[(q < r) & own] = h
def ground(x, y):
    H, _ = field(); i, j = (Y1 - y) / CELL, (x - X0) / CELL; a, b = int(i), int(j); u, v = i - a, j - b; return float((H[a, b] * (1 - v) + H[a, b + 1] * v) * (1 - u) + (H[a + 1, b] * (1 - v) + H[a + 1, b + 1] * v) * u)

def stand(x, y):
    """where a thing stands: on the quays' paving (ways.floors), else on the ground"""
    g = ground(x, y); return max(g, 3.41) if 2.2 < g < 3.41 and -330 < x < 640 and -480 < y < 150 else g


if __name__ == '__main__':
    import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib.colors import LightSource
    H, d = field(); x, y = _g['x'], _g['y']; f, ax = plt.subplots(1, 2, figsize=(24, 13)); i = (y > -760) & (y < 760); j = (x > -620) & (x < 760); q = H[np.ix_(i, j)]; ls = LightSource(315, 40); ax[0].imshow(ls.shade(q, plt.cm.terrain, vmin=-30, vmax=110, vert_exag=1.0, blend_mode='soft', dx=5, dy=5), extent=(-615, 755, -755, 755)); c = ax[0].contour(x[j], y[i], q, levels=[0, 5, 10, 20, 30, 40, 50, 70, 100], colors='k', linewidths=.4); ax[0].clabel(c, fontsize=6)
    ax[0].plot(*np.r_[L, L[:1]].T, 'r', lw=1); [ax[0].text(*at(m), str(m), fontsize=7) for m in range(0, 3340, 100)]; ax[1].imshow(ls.shade(H, plt.cm.terrain, vmin=-60, vmax=1000, dx=5, dy=5), extent=(X0, X1, Y0, Y1)); f.tight_layout(); f.savefig(sys.argv[1], dpi=58)
