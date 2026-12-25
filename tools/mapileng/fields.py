#!/usr/bin/env python3
"""The plateau's and the valley's fields, painted from above: plots that lie along the road and step away from it, each one crop (js/engine/hagiang.js grows them; js/world/toolbox/materials/land-paint.js reads the picture: colours above, below them how much, whose
value says which crop).   Run after ground.py:   python3 tools/mapileng/fields.py      → textures/land/mapileng.webp"""
import math, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from citylib.grid_edit import Grid
from mapileng import ground, layout, way
OUT = 'textures/land/mapileng.webp'; X0, X1, Z0, Z1, CELL = -2700., 3500., -6400., 6400., 6.
BOX = [way.latlon(0, Z0)[0], way.latlon(0, Z1)[0], way.latlon(X0, 0)[1], way.latlon(X1, 0)[1]]
RED = {'mustard': 179, 'maize': 204, 'rice': 230, 'buckwheat': 255}
COL = {'mustard': ('#b89a1c', '#c4a82a', '#a08f24'), 'maize': ('#8a7a40', '#7c7a3a', '#94824a'), 'rice': ('#6f8a30', '#8f9432', '#5f7f2e', '#a6983a'), 'buckwheat': ('#b0788c', '#a85a78', '#b896a0', '#9c4668', '#b57f94')}
# from, to, which crops (shares), how much of the land that would do, how far from the road
PARTS = [(0, 752, {'maize': .4, 'rice': .4, 'mustard': .2}, .86, 300), (752, 2150, {'maize': .5, 'rice': .32, 'mustard': .18}, .86, 420), (2150, 4380, {'maize': .82, 'buckwheat': .18}, .66, 300), (4380, 8060, {'buckwheat': .84, 'maize': .16}, .94, 340), (8060, 8225, {'buckwheat': 1.}, 1., 90), (15490, 17480, {'rice': .64, 'maize': .24, 'mustard': .12}, .84, 380), (17480, 18420, {'mustard': .86, 'rice': .14}, .9, 320), (18420, 99999, {'rice': .56, 'buckwheat': .26, 'maize': .18}, .86, 380)]
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
h01 = lambda *k: (lambda v: v - np.floor(v))(np.sin(sum(np.asarray(q, float) * c for q, c in zip(k, (127.1, 311.7, 74.7, 53.3)))) * 43758.5453)


def main():
    G = Grid(ground.PATH); A = ground.full(G); H = G.H; ny, nx = A.shape; w, h = int((X1 - X0) / CELL), int((Z1 - Z0) / CELL); x, z = np.meshgrid(X0 + (np.arange(w) + .5) * CELL, Z0 + (np.arange(h) + .5) * CELL)
    from scipy.ndimage import gaussian_filter, map_coordinates
    from scipy.spatial import cKDTree
    y = map_coordinates(A, [(H['north'] - (way.LA - z / way.K)) / (H['north'] - H['south']) * (ny - 1), (way.LO + x / way.KX - H['west']) / (H['east'] - H['west']) * (nx - 1)], order=1); gz, gx = np.gradient(gaussian_filter(y, .8), CELL); slope = np.hypot(gx, gz); d, m, side, own = way.near(x, z)
    crop = np.zeros((h, w), object); crop[:] = ''; tone = np.zeros((h, w))
    # by the road: plots 30–62 m along it, 17–30 m deep; further off a turned grid of its own
    wob = lambda q, s: (map_coordinates(np.random.default_rng(s).random((64, 64)), [np.mod(z / q, 63), np.mod(x / q, 63)], order=1) - .5) * 2
    dl = d + 3.0 * wob(46, 1); L = 60.; row = np.floor((dl - 6) / 27.); al = m + 7 * h01(row, side) * 6 + 4 * wob(38, 2); col = np.floor(al / L); edge = np.minimum(np.minimum(np.mod(al, L), L - np.mod(al, L)), np.minimum(np.mod(dl - 6, 27.), 27. - np.mod(dl - 6, 27.)))
    c, s = math.cos(.5), math.sin(.5); u, v = (c * x + s * z) + 9 * wob(90, 3), (-s * x + c * z) + 9 * wob(90, 4); cu, cv = np.floor(u / 58), np.floor(v / 36); e2 = np.minimum(np.minimum(np.mod(u, 58), 58 - np.mod(u, 58)), np.minimum(np.mod(v, 36), 36 - np.mod(v, 36))); far = d > 118
    k1, k2, k3 = (np.where(far, h01(cu, cv, q), h01(col, row, side, q + 7)) for q in (1, 2, 3)); e = np.where(far, e2, edge)
    for a, b, mix, share, reach in PARTS:
        on = (m >= a) & (m < b) & (d < reach) & (k1 < np.where(d < 74, .97, share * np.where(d > 150, .72, 1))) & (slope < np.where(d < 34, 1.35, .62)); t = 0
        for name, q in mix.items(): pick = on & (k2 >= t) & (k2 < t + q); crop[pick] = name; t += q
    # terraces down by the river, east of the bend and under the ledge
    C, lev = ground.course(); r = cKDTree(C).query(np.c_[x.ravel(), z.ravel()])[0].reshape(x.shape); low = (r > 56) & (r < 900) & (z > -1900) & (slope < .42) & (y < 760) & (d > 260) & (k1 < .74); crop[low] = np.where(k2[low] < .6, 'rice', np.where(k2[low] < .82, 'buckwheat', 'maize'))
    # what stands in the way: houses and their yards, streams, towers, towns
    off = e < 1.5
    for a, mm, sd, lat, rot, more in layout.HOUSES:
        cx, cz = way.plan(mm, sd * (lat + layout.DEEP[a[:3]] / 2)); off |= np.hypot(x - cx, z - cz) < 9.5
    for path in layout.STREAMS.values():
        P = np.array([way.plan(*p) for p in path]); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, s_[-1], 3.); off |= cKDTree(np.stack([np.interp(q, s_, P[:, i]) for i in (0, 1)], 1)).query(np.c_[x.ravel(), z.ravel()])[0].reshape(x.shape) < 7.5
    for t in layout.towers(): cx, cz = way.plan(t['atM'], t['side']); off |= np.hypot(x - cx, z - cz) < t['w'] * .56 + 2
    for q in layout.LANES: off |= cKDTree(np.array(layout.lane(*q, step=2.) + layout.lane(*q))).query(np.c_[x.ravel(), z.ravel()])[0].reshape(x.shape) < 3.4
    for a, b, wide in layout.TOWN: off |= (m > a - 20) & (m < b + 20) & (d < wide + 14)
    ex, ez = way.X[-3] + way.FX[-3] * 36, way.Z[-3] + way.FZ[-3] * 36; off |= np.hypot(x - ex, z - ez) < 62      # (the market place behind the finish)
    crop[off] = ''; P = np.zeros((h * 2, w, 3), np.uint8); P[:h] = rgb('#6d6a3a')
    for name, cols in COL.items():
        q = crop == name; i = np.minimum((k3 * len(cols)).astype(int), len(cols) - 1); K = np.array([rgb(v) for v in cols]); P[:h][q] = np.clip(K[i[q]] * (.9 + .2 * h01(k3[q], k1[q]))[:, None], 0, 255); P[h:, :, 0][q] = RED[name]
    # (an edge between crop and grass keeps the crop's colour, so that no brown line runs round a field)
    from scipy.ndimage import distance_transform_edt
    has = P[h:, :, 0] > 0; dist, (jj, ii) = distance_transform_edt(~has, return_indices=True); P[:h] = np.where((dist < 4)[..., None], P[:h][jj, ii], P[:h]); os.makedirs(os.path.dirname(os.path.join(way.ROOT, OUT)), exist_ok=True); Image.fromarray(P).save(os.path.join(way.ROOT, OUT), lossless=True, quality=100, method=6)
    print(OUT, os.path.getsize(os.path.join(way.ROOT, OUT)) // 1024, 'KB', {n: int((crop == n).sum() * CELL * CELL / 1e4) for n in COL}, 'ha')


if __name__ == '__main__': main()
