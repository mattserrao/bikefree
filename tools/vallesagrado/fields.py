#!/usr/bin/env python3
"""The valley's fields, painted from above: plots that lie along the road and step away from it, each one crop (js/engine/sacred-crops.js grows them; js/world/toolbox/materials/land-paint.js reads the picture: colours above, below them how much, whose value says which crop).
Run after ground.py:   python3 tools/vallesagrado/fields.py      → textures/land/vallesagrado.webp"""
import gzip, json, math, os, struct, sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from vallesagrado import ground, land, layout, way
OUT = 'textures/land/vallesagrado.webp'; PAD, CELL = 420., 6.; X0, X1, Z0, Z1 = float(way.X.min()) - PAD, float(way.X.max()) + PAD, float(way.Z.min()) - PAD, float(way.Z.max()) + PAD
BOX = [way.latlon(0, Z0)[0], way.latlon(0, Z1)[0], way.latlon(X0, 0)[1], way.latlon(X1, 0)[1]]
RED = {'red': 163, 'gold': 181, 'orange': 197, 'maize': 212, 'barley': 232}      # (.64 .71 .77 .83 .91)
COL = {'red': ('#a02a26', '#b03a2c', '#8c2228'), 'gold': ('#c8962c', '#d6a63a', '#b98a26'), 'orange': ('#c0602a', '#cc7430', '#b25426'), 'maize': ('#5f8a2c', '#6f9634', '#547c2a', '#7d9a3c'), 'barley': ('#cdab5e', '#c09c4e', '#d6b86e')}
# from, to, which crops (shares), how much of the land that would do, how far from the road
PARTS = [(880, 2380, {'maize': .72, 'barley': .16, 'gold': .12}, .88, 330), (2380, 2960, {'maize': .7, 'gold': .3}, .7, 240), (2960, 4680, {'maize': .78, 'barley': .22}, .9, 340), (4680, 5480, {'barley': .6, 'maize': .4}, .6, 240), (5960, 6560, {'barley': .7, 'gold': .3}, .7, 200),
         (6560, 8760, {'red': .36, 'gold': .34, 'orange': .30}, .97, 380), (9300, 10460, {'maize': .5, 'orange': .25, 'gold': .25}, .9, 300), (10460, 13000, {'maize': .6, 'barley': .4}, .7, 260), (13000, 14350, {'maize': .6, 'red': .4}, .6, 200), (14350, 17080, {'maize': .5, 'barley': .3, 'gold': .2}, .85, 300), (17480, 18290, {'red': .4, 'gold': .35, 'maize': .25}, .95, 280)]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
h01 = lambda *k: (lambda v: np.round(v - np.floor(v), 6))(np.sin(sum(np.asarray(q, float) * c for q, c in zip(k, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453)


def houses():
    raw = gzip.decompress(open(os.path.join(way.ROOT, 'routes/scenes/vallesagrado-places.bin.gz'), 'rb').read()); n = struct.unpack('<I', raw[4:8])[0]; return np.array([way.xz(b[0], b[1]) for b in json.loads(raw[8:8 + n])['buildings']])


def main():
    G = Grid(ground.PATH); A = ground.full(G); w, h = int((X1 - X0) / CELL), int((Z1 - Z0) / CELL); XX, ZZ = np.meshgrid(X0 + (np.arange(w) + .5) * CELL, Z0 + (np.arange(h) + .5) * CELL); Y = ground.sample(A, G.H, XX, ZZ); gz, gx = np.gradient(gaussian_filter(Y, .8), CELL)
    d0, _ = cKDTree(np.c_[way.X[::10], way.Z[::10]]).query(np.c_[XX.ravel(), ZZ.ravel()], distance_upper_bound=400, workers=-1); I = np.isfinite(d0).reshape(XX.shape); x, z, slope = XX[I], ZZ[I], np.hypot(gx, gz)[I]; d, m, side, own = way.near(x, z)      # (only what lies near the road is worked out)
    crop = np.zeros(x.shape, object); crop[:] = ''; wob = lambda q, s: (np.sin(x / q + s * 1.7 + 1.3 * np.sin(z / (q * .8) + s)) + np.cos(z / (q * 1.1) - s * 2.1 + x / (q * 2.3))) * .5
    # by the road: plots 55–90 m along it, 26–34 m deep; further off a turned grid of its own
    dl = d + 2.6 * wob(19, 1); row = np.floor((dl - 6) / 31.); L = 58. + 34 * h01(row, side, 5); al = m + 90 * h01(row, side) + 4 * wob(17, 2); col = np.floor(al / L); edge = np.minimum(np.minimum(np.mod(al, L), L - np.mod(al, L)), np.minimum(np.mod(dl - 6, 31.), 31. - np.mod(dl - 6, 31.)))
    c, s = math.cos(.35), math.sin(.35); u, v = (c * x + s * z) + 7 * wob(41, 3), (-s * x + c * z) + 7 * wob(41, 4); cu, cv = np.floor(u / 74), np.floor(v / 40); e2 = np.minimum(np.minimum(np.mod(u, 74), 74 - np.mod(u, 74)), np.minimum(np.mod(v, 40), 40 - np.mod(v, 40))); far = d > 106
    k1, k2, k3 = (np.where(far, h01(cu, cv, q), h01(col, row, side, q + 7)) for q in (1, 2, 3)); e = np.where(far, e2, edge)
    for a, b, mix, share, reach in PARTS:
        on = (m >= a) & (m < b) & (d < reach) & (k1 < np.where(d < 74, min(1, share + .06), share * np.where(d > 170, .8, 1))) & (slope < np.where(d < 34, .75, .42)); t = 0
        for name, q in mix.items(): pick = on & (k2 >= t) & (k2 < t + q); crop[pick] = name; t += q
    # what stands in the way: houses and yards, the river and its banks, the shaped places
    off = e < 1.6; H = houses(); off |= cKDTree(H).query(np.c_[x, z])[0] < 13.5; off |= cKDTree(ground.river()).query(np.c_[x, z])[0] < 30
    for a, b in ground.RIVER: off |= (side < 0) & (m > a - 10) & (m < b + 10) & (d < 140)
    for n in land.FLIGHTS: off |= land.flight(n, x, z)[1] > -9
    for a, sd, lat, r in layout.clear(): cx, cz = way.plan(a, sd * lat); off |= np.hypot(x - cx, z - cz) < r
    crop[off] = ''; P = np.zeros((h * 2, w, 3), np.uint8); P[:h] = rgb('#7c7a42'); J = np.nonzero(I)
    for name, cols in COL.items():
        q = crop == name; i = np.minimum((k3 * len(cols)).astype(int), len(cols) - 1); K = np.array([rgb(v) for v in cols]); P[J[0][q], J[1][q]] = np.clip(np.round(K[i[q]] * (.92 + .16 * h01(k3[q], k1[q]))[:, None]), 0, 255); P[h + J[0][q], J[1][q], 0] = RED[name]
    has = P[h:, :, 0] > 0; dist, (jj, ii) = distance_transform_edt(~has, return_indices=True); P[:h] = np.where((dist < 4)[..., None], P[:h][jj, ii], P[:h]); os.makedirs(os.path.dirname(os.path.join(way.ROOT, OUT)), exist_ok=True); Image.fromarray(P).save(os.path.join(way.ROOT, OUT), lossless=True, quality=100, method=4)
    print(OUT, P.shape, os.path.getsize(os.path.join(way.ROOT, OUT)) // 1024, 'KB', {n: int((crop == n).sum() * CELL * CELL / 1e4) for n in COL}, 'ha', BOX)


if __name__ == '__main__': main()
